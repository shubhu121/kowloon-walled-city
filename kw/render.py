import os,sys,time,subprocess,ctypes as c
import numpy as np,cv2 as cv
from pathlib import Path
import bpy as b
from blocking import *
os.chdir(Path(__file__).parent)
cv.setNumThreads(6)
W=int(os.getenv('WIDTH','3840')); H=W*9//16
mode=os.getenv('MODE','sheet')
T=int(os.getenv('THREADS','10'))
engine=c.CDLL(str(Path('engine/raster.so').absolute()))
ptr=lambda arr:c.c_void_p(arr.ctypes.data)
flt=c.c_float
b.ops.wm.open_mainfile(filepath=str(Path('output/kowloon-film.blend').absolute()))
s=b.context.scene
s.render.resolution_x=W
s.render.resolution_y=H
begin=int(sys.argv[1]) if len(sys.argv)>1 else 1
endshot=int(sys.argv[2]) if len(sys.argv)>2 else 13
images=Path('frames')
images.mkdir(exist_ok=True)
decor=[
[],[],[],[],[],
[(.50,.267,.142,.036,(218,246,236),.083),(.361,.445,.058,.085,(53,69,255),.23)],
[(.5,.283,.135,.068,(242,254,209),.19),(.47,.46,.044,.095,(103,157,255),.16)],
[(.557,.399,.064,.095,(98,188,252),.15),(.437,.60,.071,.112,(255,201,100),.138)],
[(.233,.31,.218,.073,(189,245,244),.11),(.51,.302,.047,.103,(64,151,245),.19)],
[(.71,.376,.155,.1,(73,113,240),.075),(.26,.42,.12,.11,(72,104,240),.08)],
[(.505,.144,.065,.096,(81,146,247),.12)],
[(.289,.285,.108,.144,(49,59,254),.152),(.82,.355,.063,.112,(118,185,255),.105)],
[(.661,.376,.121,.35,(166,207,253),.138)],
[(.448,.231,.175,.269,(155,205,247),.11)]
]
vapor={7:[(.594,.635,.039,.36,.44)],8:[(.271,.634,.088,.37,.18)],9:[(.253,.68,.089,.52,.095)],10:[(.626,.748,.136,.65,.51),(.546,.739,.082,.46,.33)],11:[(.294,.606,.065,.33,.26)]}

def glow(tex,i):
    h,w=tex.shape[:2]
    tiny=cv.resize(tex[:,:,:3],(680,382),interpolation=cv.INTER_AREA)
    high=np.maximum(tiny.astype('f')-170,0)
    blur=.21*cv.GaussianBlur(high,(0,0),4)+.24*cv.GaussianBlur(high,(0,0),15)
    x,y=np.meshgrid(np.linspace(0,1,680),np.linspace(0,1,382))
    for u,v,l,t,col,k in decor[i]:
        spot=np.exp(-((x-u)/l)**2-((y-v)/t)**2)
        blur+=spot[:,:,None]*(np.array(col)*k)
    filtermap=np.zeros((382,680,4),np.uint8)
    filtermap[:,:,:3]=np.clip(blur,0,255)
    cv.add(tex,cv.resize(filtermap,(w,h)),dst=tex)

def slice_box(tex,x,y,x2,y2):
    h,w=tex.shape[:2]
    return np.s_[round(h*y/1125):round(h*y2/1125),round(w*x/2000):round(w*x2/2000)]

class Stage:
    def __init__(self,obj):
        self.obj=obj
        self.kind={'scenery':0,'subject':1,'details':2}[obj['layer']]
        mesh=obj.data
        mesh.calc_loop_triangles()
        self.tri=np.empty((len(mesh.loop_triangles),3),'i')
        mesh.loop_triangles.foreach_get('vertices',self.tri.ravel())
        self.coords=np.empty((len(mesh.vertices),3),'f')
        a=np.zeros((len(mesh.vertices),4),'f')
        self.prev=None
        if self.kind<2:
            idx=np.empty(len(mesh.loops),'i')
            mesh.loops.foreach_get('vertex_index',idx)
            uv=np.empty((len(mesh.loops),2),'f')
            mesh.uv_layers[0].data.foreach_get('uv',uv.ravel())
            a[idx,:2]=uv
            image=mesh.materials[0].node_tree.nodes.get('Image Texture').image
            raw=np.frombuffer(image.packed_file.data,np.uint8)
            tex=cv.imdecode(raw,cv.IMREAD_UNCHANGED)
            if tex.shape[2]==3:
                tex=cv.cvtColor(tex,cv.COLOR_BGR2BGRA)
            if W<=1600:
                tex=cv.resize(tex,None,fx=.4,fy=.4,interpolation=cv.INTER_AREA)
            if self.kind==0:glow(tex,i)
            self.tex=tex
            self.effects=[]
            if self.kind==0:
                h,w=tex.shape[:2]
                for u,v,width,height,mag in vapor.get(i,[]):
                    box=np.s_[max(0,int(h*(v-height)-1)):int(h*(v+.08*height)+1),max(0,int(w*(u-1.6*width)-1)):int(w*(u+1.6*width)+1)]
                    self.effects.append((box,tex[box].copy(),(u,v,width,height,mag)))
                if i in [7,11]:
                    self.window=slice_box(tex,*((816,614,927,730) if i==7 else (357,120,812,493)))
                    self.source=tex[self.window].copy()
                if i in (5,6,8,9,11,12):
                    left,top,right,bottom={5:(907,498,1080,772),6:(755,831,1089,1120),8:(890,749,1121,1120),9:(668,914,931,1120),11:(684,784,1016,1120),12:(958,959,1194,1120)}[i]
                    self.water=slice_box(tex,left,top,right,bottom)
                    self.spill=tex[self.water].copy()
                    yy,xx=self.spill.shape[:2]
                    sy,sx=np.mgrid[0:yy,0:xx].astype('f')
                    self.sw,self.sh=sx,sy
                    self.falloff=(np.sin(sx*pi/xx)*np.sin(sy*pi/yy))**2
            if obj.name=='noodles':
                self.lit=tex.copy()
        else:
            mesh.color_attributes['Pigment'].data.foreach_get('color',a.ravel())
            a[:,:3]=np.where(a[:,:3]<.0031308,a[:,:3]*12.92,a[:,:3]**(1/2.4)*1.055-.055)[:,::-1]*255
            a[:,3]=255
            self.tex=np.zeros((1,1,4),np.uint8)
        self.attr=np.ascontiguousarray(a)
    def draw(self,dg,cam,j):
        ob=self.obj.evaluated_get(dg)
        ob.data.vertices.foreach_get('co',self.coords.ravel())
        matrix=np.r_[np.array(cam.matrix_world.inverted()@ob.matrix_world,dtype='f')[:3].ravel(),np.float32(cam.data.lens/36)].astype('f')
        if self.prev is None:
            self.prev=self.coords.copy()
            self.mat=matrix
        tex=self.tex
        h,w=tex.shape[:2]
        sec=j/24.
        if self.kind==0:
            if hasattr(self,'spill'):
                disp=.0023*tex.shape[0]*self.falloff*(np.sin(self.sh*2380/h+sec*5+self.sw*182/w)+.52*np.cos(self.sh*1430/h+sec*9))
                tex[self.water]=cv.remap(self.spill,self.sw,self.sh+disp,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
            for box,raw,params in self.effects:
                tex[box]=raw
            for box,raw,params in self.effects:
                engine.vapor(ptr(tex),w,h,*map(flt,[*params[:4],sec,params[-1]]))
            if i==7:
                rows,cols=self.source.shape[:2]
                rng=np.random.default_rng(j)
                snow=rng.normal(0,14,(rows,cols,1)).astype('f')
                scan=np.arange(rows)[:,None,None]/rows
                band=8*np.sin(scan*122+j*2)+19*np.sin(scan*6.28+j*.68)
                tex[self.window]=np.clip(self.source+snow+band,0,255)
        if hasattr(self,'lit'):
            val=1.052+.02*sin(21*sec)-.29*max(0,1-abs(32-j)/2)-.17*(j==36)
            cv.convertScaleAbs(self.lit,dst=tex,alpha=val)
        engine.draw(ptr(self.coords),ptr(self.prev),ptr(self.attr),len(self.attr),ptr(self.tri),len(self.tri),ptr(matrix),ptr(self.mat),ptr(tex),w,h,self.kind)
        self.prev[:]=self.coords
        self.mat=matrix

frame=np.empty((H,W,3),np.uint8)
def render(dg):
    global received
    cam=dg.scene_eval.camera
    assert cam['shot']==i
    engine.begin_image(W,H,T)
    for item in items:item.draw(dg,cam,j)
    gaps=engine.gaps()
    if gaps>6:print('GAP',i,j,gaps,flush=True)
    k=j/(dur[i]-1)
    brightness=[0,.987,.99,.997-.14*k,.89,.89-.14*k,.735,.908,.89,.95,.995,.935,.92+.12*k,.951][i]
    if i in (5,6,7,8,11):
        brightness+=.004*sin(j*2.12)+.004*sin(j*.33)
    if i==6:brightness-=.045*(j in [38,39,43])
    if i==13:brightness*=1.11-.11*min(k*5,1)
    tint=1.15 if i in (3,4,5,6,8,11) else .12
    engine.resolve(ptr(frame),flt(brightness),flt(tint),int(cuts[i-1])+j,flt(2.56))
    if i==13 and dur[i]-j<=19 and mode=='film':
        cv.convertScaleAbs(frame,dst=frame,alpha=.5-.5*cos(pi*(dur[i]-1-j)/18))
    received=True

class PrintEngine(b.types.RenderEngine):
    bl_idname='KOWLOON_OPTICAL'
    bl_label='Optical Printer • Kowloon'
    def render(self,depsgraph):
        render(depsgraph)
b.utils.register_class(PrintEngine)
s.render.engine=PrintEngine.bl_idname
for i in range(begin,endshot+1):
    group=[obj for obj in s.objects if obj.type=='MESH' and obj.get('shot')==i]
    items=sorted([Stage(o) for o in group],key=lambda e:e.kind)
    outfile=images/f'{i:02d}.mp4'
    if mode=='film':
        ff=['ffmpeg','-nostdin','-hide_banner','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-framerate','24','-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-c:v','libx264','-threads','8','-preset','veryfast','-crf','16','-maxrate','64M','-bufsize','112M','-g','48','-profile:v','high','-level:v','5.1',str(outfile)]
        pipe=subprocess.Popen(ff,stdin=subprocess.PIPE)
    count=dur[i]
    js=range(count) if mode=='film' else [0,count//2,count-1]
    if mode=='speed':js=range(18)
    if mode=='proof':js=range(0,count,5)
    starttime=time.time()
    for n,j in enumerate(js):
        s.frame_set(int(cuts[i-1]+1+j))
        if mode=='film' or mode=='speed':
            received=False
            b.ops.render.render()
            assert received
        else:
            for it in items:it.prev=None
            render(b.context.evaluated_depsgraph_get())
        if mode=='film':
            pipe.stdin.write(memoryview(frame))
        if j in [0,count//2,count-1]:
            cv.imwrite(str(images/f'{i:02d}-{j:03d}.jpg'),frame,[cv.IMWRITE_JPEG_QUALITY,96])
        if n%24==0 or n==len(js)-1:print('SHOT',i,'frame',j,'avg %.3f'%((time.time()-starttime)/(n+1)),flush=True)
    if mode=='film':
        pipe.stdin.close()
        assert pipe.wait()==0
    del items
s.render.engine='CYCLES'
b.utils.unregister_class(PrintEngine)
