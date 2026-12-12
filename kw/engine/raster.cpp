#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
#include <omp.h>

using namespace std;
using byte4=unsigned char;
struct P {float x,y,z;};
struct F {float b,g,r,a;};
struct V {float x,y,z; F f; float dx,dy;};
struct Tri {int a,b,c;};
struct C {float z,dx,dy;};
struct Rect {int l,t,r,b;};
static int W,H;
static vector<C> Z;
static vector<F> film;
static inline float clamp1(float a){return max(0.f,min(a,1.f));}
static inline F add(F a,F b){return {a.b+b.b,a.g+b.g,a.r+b.r,a.a+b.a};}
static inline F mul(F a,float t){return {a.b*t,a.g*t,a.r*t,a.a*t};}
static inline F blend(F a,F b,float x){return add(mul(a,1-x),mul(b,x));}
static inline F pix(const uint8_t* d){return {float(d[0]),float(d[1]),float(d[2]),float(d[3])};}
static inline F sample(const uint8_t *tex,int w,int h,float u,float v){
    float x=max(0.f,min(w-1.01f,u*w-.5f)),y=max(0.f,min(h-1.01f,(1.f-v)*h-.5f));
    int ix=x,iy=y;
    const uint8_t *r=tex+4*(iy*w+ix);
    return blend(blend(pix(r),pix(r+4),x-ix),blend(pix(r+4*w),pix(r+4*w+4),x-ix),y-iy);
}
static inline V project(P a,float* m){
    float x=m[0]*a.x+m[1]*a.y+m[2]*a.z+m[3];
    float y=m[4]*a.x+m[5]*a.y+m[6]*a.z+m[7];
    float z=-(m[8]*a.x+m[9]*a.y+m[10]*a.z+m[11]);
    float inv=1.f/max(.0001f,z);
    return {W*(.5f+x*m[12]*inv),H*.5f-W*y*m[12]*inv,inv};
}
extern "C" void begin_image(int width,int height,int threads){
    omp_set_num_threads(threads);
    W=width;H=height;
    Z.resize(W*H);film.resize(W*H);
    #pragma omp parallel for
    for(int i=0;i<W*H;i++){Z[i]={};film[i]={0,0,0,255};}
}
extern "C" int gaps(){
    int missed=0;
    #pragma omp parallel for reduction(+:missed)
    for(int i=0;i<W*H;i++)missed+=Z[i].z==0;
    return missed;
}
extern "C" void draw(P *verts,P *last,F *attrs,int nv,Tri *faces,int nf,float* m,float* old,uint8_t* tex,int w,int h,int kind){
    vector<V> v(nv);
    #pragma omp parallel for
    for(int i=0;i<nv;i++){
        auto pt=project(verts[i],m),prior=project(last[i],old);
        pt.f=mul(attrs[i],pt.z);
        pt.dx=pt.x-prior.x;
        pt.dy=pt.y-prior.y;
        v[i]=pt;
    }
    const int chunk=24;
    vector<vector<int>> bins((H+chunk-1)/chunk);
    vector<Rect> box(nf);
    for(int i=0;i<nf;i++){
        V a=v[faces[i].a],b=v[faces[i].b],c=v[faces[i].c];
        if(max(a.z,max(b.z,c.z))>45)continue;
        Rect rb={int(max(0.f,min({a.x,b.x,c.x}))),int(max(0.f,min({a.y,b.y,c.y}))),
                 int(min(W-1.f,max({a.x,b.x,c.x}))),int(min(H-1.f,max({a.y,b.y,c.y})))};
        if(rb.r<rb.l||rb.b<rb.t)continue;
        box[i]=rb;
        for(int u=rb.t/chunk;u<=rb.b/chunk;u++)bins[u].push_back(i);
    }
    #pragma omp parallel for schedule(dynamic,1)
    for(int t=0;t<(int)bins.size();t++){
        for(int i:bins[t]){
            const Rect r=box[i];
            const V a=v[faces[i].a],b=v[faces[i].b],c=v[faces[i].c];
            float ux=b.x-a.x,uy=b.y-a.y,vx=c.x-a.x,vy=c.y-a.y;
            float det=ux*vy-uy*vx;
            if(fabs(det)<1.e-6f)continue;
            float k=1.f/det;
            const float bx=vy*k,by=-vx*k,cx=-uy*k,cy=ux*k;
            for(int y=max(t*chunk,r.t);y<=min(t*chunk+chunk-1,r.b);y++){
                float top=y+.5f-a.y;
                for(int x=r.l;x<=r.r;x++){
                    float left=x+.5f-a.x;
                    float b1=left*bx+top*by,c1=left*cx+top*cy,a1=1-b1-c1;
                    if(min({a1,b1,c1})<-.000021f)continue;
                    int off=y*W+x;
                    float z=a.z*a1+b.z*b1+c.z*c1;
                    if(z<=Z[off].z)continue;
                    F val=mul(add(mul(a.f,a1),add(mul(b.f,b1),mul(c.f,c1))),1.f/z);
                    F col=kind==2?val:sample(tex,w,h,val.b,val.g);
                    if(kind==1){
                        if(col.a<3)continue;
                        col=blend(film[off],col,col.a/255.f);
                    }
                    film[off]=col;
                    if(kind==1 && col.a<80) continue;
                    Z[off]={z,a.dx*a1+b.dx*b1+c.dx*c1,a.dy*a1+b.dy*b1+c.dy*c1};
                }
            }
        }
    }
}
static inline uint32_t hash32(uint32_t v){
    v^=v>>16;v*=0x7feb352dU;v^=v>>15;v*=0x846ca68bU;v^=v>>16;return v;
}
static inline float rnd(int x,int y){return ((hash32(x*83881u+y*33779u)>>8)/16777216.f);}
static inline float ease(float a){return a*a*(3-2*a);}
static inline float lerp(float a,float b,float q){return a+(b-a)*q;}
static inline float noise(float x,float y){
    int a=floor(x),b=floor(y);
    float tx=ease(x-a),ty=ease(y-b);
    return lerp(lerp(rnd(a,b),rnd(a+1,b),tx),lerp(rnd(a,b+1),rnd(a+1,b+1),tx),ty);
}
static inline F filmSample(float x,float y){
    x=max(0.f,min(W-1.01f,x));y=max(0.f,min(H-1.01f,y));
    int a=x,b=y;
    F *row=film.data()+a+b*W;
    return blend(blend(row[0],row[1],x-a),blend(row[W],row[W+1],x-a),y-b);
}
static float table[3][1024];
extern "C" void resolve(uint8_t *rgb,float brightness,float tint,int frame,float grain){
    for(int i=0;i<1024;i++){
        float x=i/4.f/255;
        float curve=(x*.994f+.01f)+.115f*(x-.46f)*(1-x)*x*4;
        float shadows=(1-x)*(1-x);
        table[0][i]=(curve+.019f*shadows-.025f*x*x+.009f*tint)*255;
        table[1][i]=(curve+.01f*shadows+.004f*tint)*255;
        table[2][i]=(curve+.004f*(1-x)+.009f*x*x-.007f*tint)*255;
    }
    #pragma omp parallel for schedule(dynamic,8)
    for(int y=0;y<H;y++){
        float y1=y/(float)H-.5f;
        for(int x=0;x<W;x++){
            int o=x+y*W;
            C motion=Z[o];
            float x1=x/(float)W-.5f;
            F color=film[o];
            float xx=motion.dx,yy=motion.dy;
            float speed2=xx*xx+yy*yy;
            if(speed2>1.5f){
                float step=min(.137f,3.6f/sqrt(speed2));
                F d=add(filmSample(x+xx*step,y+yy*step),filmSample(x-xx*step,y-yy*step));
                color=add(mul(color,.418f),mul(d,.291f));
            }
            float r2=x1*x1+y1*y1*.62f;
            float light=brightness*(1.051f-.32f*r2-.45f*r2*r2);
            float gn=grain*(rnd(o,frame)-.5f+rnd(o,frame+2001)-.5f)+.5f;
            float av=(color.r*.26f+color.g*.60f+color.b*.14f);
            float cols[3]={color.b,color.g,color.r};
            for(int n=0;n<3;n++){
                float val=(cols[n]*.964f+av*.036f)*light;
                if(val>225) val=225+(val-225)*30/(25+val-225);
                rgb[o*3+n]=uint8_t(max(0.f,min(255.f,table[n][min(1023,int(val*4))]+gn)));
            }
        }
    }
}
extern "C" void vapor(uint8_t* tex,int w,int h,float x0,float y0,float width,float height,float time,float thick){
    int l=max(0,int((x0-1.6f*width)*w)),r=min(w,int((x0+1.6f*width)*w));
    int t=max(0,int((y0-height)*h)),b=min(h,int((y0+.08f*height)*h));
    #pragma omp parallel for
    for(int j=t;j<b;j++){
        float y=(y0-j/(float)h)/height;
        float sy=sin(y*8-time*3);
        for(int i=l;i<r;i++){
            float x=(i/(float)w-x0)/width;
            float py=y-0.51f*time,px=x-.16f*sy;
            float warp=noise(px*1.4f+time*.53f,py*3.9f);
            float fx=px+.84f*(warp-.5f);
            float a=clamp1(.86f-fabs(fx)/(.44f+.94f*y))*clamp1(1-y)*clamp1(9*(y+.04f));
            if(a<=0)continue;
            float billow=.48f*noise(fx*2.8f+1,py*5.2f+warp)+.29f*noise(fx*5.4f,py*12.f)+.17f*noise(fx*14,py*30)+.06f*noise(px*45,py*63);
            float z=clamp1((billow-.32f)*3)*a*thick;
            uint8_t *p=tex+4*(j*w+i);
            for(int k=0;k<3;k++)p[k]=lerp(p[k],227.f+k*5.f,z);
        }
    }
}
