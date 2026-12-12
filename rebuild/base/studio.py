from pathlib import Path
import math as m, random as rng, os, bpy, numpy as np
from mathutils import Vector, geometry
from math import sin,cos,pi,atan2,hypot,sqrt
from random import choice as pick,uniform as U,randint as R,random as rand
from collections import Counter

base=Path(__file__).resolve().parent
os.chdir(base)
os.environ["OMP_NUM_THREADS"]="4"
rng.seed(198901)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='九龍城寨   •   Kowloon Walled City    /    1989'
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=1
sc.render.engine='CYCLES'
sc.cycles.device='CPU'
sc.cycles.max_bounces=4
sc.cycles.diffuse_bounces=2
sc.cycles.glossy_bounces=2
sc.cycles.samples=16
sc.cycles.use_denoising=True
sc.cycles.use_adaptive_sampling=True
sc.cycles.adaptive_threshold=.055
sc.cycles.sample_clamp_indirect=3.0
sc.render.resolution_percentage=100
sc.render.resolution_x=2880
sc.render.resolution_y=1944
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.color_depth='8'
sc.render.filepath='//Overview.png'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=.22

def link(ob,col):
    col.objects.link(ob)
    return ob
def collection(name,parent=sc.collection):
    c=bpy.data.collections.new(name)
    parent.children.link(c)
    return c
rig=collection('00     /     Views & light')
roads=collection('01     /     Site • Tung Tau Tsuen Road')
houses=collection('02     /     Shophouses & tenements')
services=collection('03     /     Alley connections')
yamen=collection('04     /     Yamen precinct')
roofs=collection('05     /     Rooftop additions')
stats=Counter()
def camera(name,pos,target,lens,axis=0):
    d=bpy.data.cameras.new(name)
    d.lens=lens
    d.clip_start=.055
    d.clip_end=3000
    d.display_size=1
    d.passepartout_alpha=1
    ob=link(bpy.data.objects.new(name,d),rig)
    ob.location=pos
    ob.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    if axis:
        d.type='ORTHO'
        d.ortho_scale=axis
    return ob
def illumination(a=-2.35,alt=.72):
    d=bpy.data.lights.new('Pearl River afternoon • sun','SUN')
    d.energy=5.0
    d.angle=m.radians(3.47)
    d.color=(1,.827,.65)
    ob=link(bpy.data.objects.new(d.name,d),rig)
    ob.location=(100*cos(a),100*sin(a),100*m.tan(alt))
    ob.rotation_euler=(-ob.location).to_track_quat('-Z','Y').to_euler()
    sc.world=bpy.data.worlds.new('Sky • marine haze')
    sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.52,.72,1,1)
    bg.inputs[1].default_value=.71
    nt=sc.world.node_tree
    direct=nt.nodes.new("ShaderNodeLightPath")
    direct.location=(-640,-140)
    air=nt.nodes.new("ShaderNodeMixRGB")
    air.location=(-300,120)
    air.inputs[1].default_value=(.52,.72,1,1)
    air.inputs[2].default_value=(1.93,2.24,2.55,1)
    nt.links.new(direct.outputs["Is Camera Ray"],air.inputs[0])
    nt.links.new(air.outputs[0],bg.inputs[0])
    return ob
def rgb(hex):
    return tuple((int(hex[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
M={}
scale={}
ims={}
for s in ['patina','cement','zinc','atlas']:
    im=bpy.data.images.load(str(base/(s+'.jpg')))
    im.pack()
    im.filepath='//'+s+'.jpg'
    ims[s]=im
def mat(k,color,tex=None,size=6,rough=.72,metal=.0,emit=0):
    ma=bpy.data.materials.new(k)
    M[k]=ma
    ma.use_nodes=True
    scale[k]=size
    ma.diffuse_color=rgb(color)
    nt=ma.node_tree
    bs=nt.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=rgb(color)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Specular IOR Level'].default_value=.32
    if tex:
        t=nt.nodes.new("ShaderNodeTexImage")
        t.location=(-760,230)
        t.image=ims[tex]
        out=t.outputs['Color']
        if tex!='atlas':
            mult=nt.nodes.new("ShaderNodeMixRGB")
            mult.location=(-380,280)
            mult.blend_type='MULTIPLY'
            mult.inputs[0].default_value=1
            mult.inputs[2].default_value=rgb(color)
            nt.links.new(out,mult.inputs[1])
            out=mult.outputs[0]
        nt.links.new(out,bs.inputs['Base Color'])
    if emit:
        bs.inputs['Emission Color'].default_value=rgb(color)
        if tex:nt.links.new(out,bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=emit
    return k
walls=[mat('Limewash %02d'%(i+1),c,'patina',8.1) for i,c in enumerate('dad2bf b9baba f0dec2 abaaa3 e3dfce ebd7b2 b2c7bf a9b5b8 c3b093 dddaca bfb8a6 bcae9c c8a995 f1efe3'.split())]
sheets=[mat('Sheet metal %02d'%i,c,'zinc',3.2,.54,.25) for i,c in enumerate('c3c4bb b97154 f0e6d4 93604e 97acaf 647b7b fdedce b2a18d a28876 c29f85'.split())]
slabs=[mat('Bitumen %02d'%i,c,'cement',5.7) for i,c in enumerate('9d9d96 a2998d d2cabc bdb3a5 8d8a80'.split())]
linen=[mat('Laundry %02d'%i,c) for i,c in enumerate('f5e9dc b8c8d0 ffefd8 fcf2ee 9b3349 d23130 51646a c28b79 324853 ebcece f8edd9 439591 cfcab9'.split())]
mat('Interior','463e3a','atlas',rough=.60,emit=.055)
mat('Letterpress','b03d24','atlas',rough=.54,emit=.23)
mat('Warm window','fdac57',emit=1.35)
mat('Cold window','d1e8c6',emit=.46)
mat('Fluorescent','e4ffe9',emit=7)
mat('Amber','ffb15f',emit=7)
mat('Oxide','80503b','patina',3.1,.68,.32)
mat('Copper','ac7959','patina',3.1,.67,.39)
mat('Pipe','87776a','patina',3.6,.61,.23)
mat('Iron','473e37',rough=.5,metal=.38)
mat('Cable','23211e',rough=.55)
mat('Wood','785843','patina',2.4)
mat('Chalk','d6cebe','patina',3.4)
mat('Glass','283733',rough=.28,metal=.23)
mat('Green','44675b','patina',3)
mat('Jade','75ad99','patina',4)
mat('Red','c53e2d','patina',3)
mat('Mustard','cc8a39','patina',2)
mat('Asphalt','747473','cement',12,.81)
mat('Kurb','c8c2b4','cement',5)
mat('Lane','958e85','cement',4,.51)
mat('Wall','bdb8a7','patina',9)
mat('Inlay','dad5bd','patina',3)
mat('Ochre','efa940')
mat('Tile','585650','patina',2)
mat('Ceramic','88837b','patina',3.1)
mat('Glaze','83a5a8',rough=.19,metal=.5)
mat('White','eeeeea',rough=.38)
mat('Bus','c3b599','patina',3.2,.45,.05)
mat('Taxi','b9201c',rough=.34,metal=.1)
mat('Flesh','ca8d64')
mat('Coral','e35736')
mat('Fern','51643d')
mat('Olive','727a38')
mat('Bottle','233c29')
mat('Lichen','899359')
mat('Trunk','49372a')
mat('Step','40464a')
mat('Paper','c9c8be')
def backdrop():
    nt=M['Paper'].node_tree
    tex=nt.nodes.new('ShaderNodeTexCoord');tex.location=(-960,280)
    dist=nt.nodes.new('ShaderNodeVectorMath');dist.operation='DISTANCE';dist.location=(-690,280)
    dist.inputs[1].default_value=(.42,.54,0)
    shade=nt.nodes.new('ShaderNodeValToRGB');shade.location=(-410,280)
    shade.color_ramp.elements[0].color=rgb('e2dfd5')
    shade.color_ramp.elements[1].color=rgb('a7afb0')
    shade.color_ramp.elements[1].position=.88
    shade.color_ramp.interpolation='EASE'
    nt.links.new(tex.outputs['Window'],dist.inputs[0])
    nt.links.new(dist.outputs['Value'],shade.inputs[0])
    nt.links.new(shade.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color'])
backdrop()

uvs={}
for i in range(64):
    u=(i%8+.005)/8
    v=1-(i//8+.995)/8
    w=.99/8
    uvs[i]=[u,v,u+w,v,u+w,v+w,u,v+w]
cube=(0,3,2,1,4,5,6,7,0,1,5,4,1,2,6,5,2,3,7,6,3,0,4,7)
zeros=[0.,0.,1.,0.,1.,1.,0.,1.]
def uv(w,h,u=0,v=0):
    return [u,v,u+w,v,u+w,v+h,u,v+h]
class Mesh:
    def __init__(self):
        self.v=[];self.f=[];self.t=[];self.mm=[]
        self.mt={}
        self.frame()
    def frame(self,x=0,y=0,a=0):
        self.x=x;self.y=y;self.c=cos(a);self.s=sin(a)
        self.a=a
        return self
    def side(self,p,q):
        self.frame(*p,atan2(q[1]-p[1],q[0]-p[0]))
        return m.dist(p,q)
    def at(self,x,y,z):
        return (self.x+self.c*x-self.s*y,self.y+self.s*x+self.c*y,z)
    def slot(self,k):
        if k not in self.mt:self.mt[k]=len(self.mt)
        return self.mt[k]
    def quad(self,k,a,b,c,d,w=1,h=1,u=0,v=0,world=False):
        i=len(self.v)//3
        self.f.extend((i,i+1,i+2,i+3))
        if world:self.v.extend((*a,*b,*c,*d))
        else:self.v.extend((*self.at(*a),*self.at(*b),*self.at(*c),*self.at(*d)))
        if isinstance(k,int):
            self.t.extend(uvs[k])
            k='Letterpress' if 32<=k<56 else 'Interior'
        else:self.t.extend(uv(w/scale[k],h/scale[k],u,v))
        self.mm.append(self.slot(k))
    def card(self,k,x,y,z,w,h):
        l=x-w*.5;r=l+w;b=z-h*.5;t=b+h
        self.quad(k,(l,y,b),(r,y,b),(r,y,t),(l,y,t),w,h)
    def box(self,k,x,y,z,w,d,h):
        X,Y,_=self.at(x-w*.5,y-d*.5,z)
        c=self.c*w;s=self.s*w;c1=self.c*d;s1=self.s*d
        a=z-h*.5;b=a+h
        L=len(self.v)//3
        self.v.extend([X,Y,a,X+c,Y+s,a,X+c-s1,Y+s+c1,a,X-s1,Y+c1,a,
                       X,Y,b,X+c,Y+s,b,X+c-s1,Y+s+c1,b,X-s1,Y+c1,b])
        self.f.extend([L+j for j in cube])
        self.mm.extend([self.slot(k)]*6)
        su=scale[k];uu=(z*.32+X*.26)%1;vv=(Y*.41+z*.12)%1
        self.t.extend((uv(w/su,d/su,uu,vv)*2+(uv(w/su,h/su,uu,vv)+uv(d/su,h/su,uu,vv))*2))
    def rod(self,k,a,b,w):
        p=self.at(*a);q=self.at(*b)
        dx=q[0]-p[0];dy=q[1]-p[1];dz=q[2]-p[2]
        l=hypot(dx,dy)
        if l<.00001:
            self.box(k,a[0],a[1],(a[2]+b[2])/2,w,w,abs(dz))
            return
        r=.5*w/l
        x=r*dy;y=-r*dx
        t=r/hypot(l,dz)
        u=dx*dz*t;v=dy*dz*t;z=-l*l*t
        i=len(self.v)//3
        for X,Y,Z in (p,q):
            self.v.extend([X+x+u,Y+y+v,Z+z,X-x+u,Y-y+v,Z+z,X-x-u,Y-y-v,Z-z,X+x-u,Y+y-v,Z-z])
        self.f.extend([i+n for n in cube[8:]])
        self.t.extend(zeros*4)
        self.mm.extend([self.slot(k)]*4)
    def wire(self,k,a,b,dip=.3,w=.025,n=6):
        u=a
        for j in range(1,n+1):
            t=j/n
            v=(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t-4*dip*t*(1-t))
            self.rod(k,u,v,w)
            u=v
    def drum(self,k,x,y,z,r,h,n=10,axis=0):
        a=(x,y,z-h/2) if not axis else (x,y-h/2,z)
        b=(x,y,z+h/2) if not axis else (x,y+h/2,z)
        for j in range(n):
            def ring(p,i):
                t=i*2*pi/n
                return (p[0]+r*cos(t),p[1]+r*sin(t),p[2]) if not axis else (p[0]+r*cos(t),p[1],p[2]-r*sin(t))
            A=ring(a,j);B=ring(a,j+1);C=ring(b,j+1);D=ring(b,j)
            self.quad(k,A,B,C,D,2*pi*r/n,h)
            if j%2==0:
                self.quad(k,b,D,C,ring(b,j+2),r,r)
                if axis:self.quad(k,a,ring(a,j+2),B,A,r,r)
    def mass(self,k,pts,z,h,top=None):
        coords=[self.at(*p,z) for p in pts]
        for (x,y,_),(X,Y,_) in zip(coords,coords[1:]+coords[:1]):
            self.quad(k,(x,y,z),(X,Y,z),(X,Y,z+h),(x,y,z+h),hypot(X-x,Y-y),h,(x+y)%1,z%1,True)
        vec=[Vector(p) for p in coords]
        for s in geometry.tessellate_polygon([vec]):
            a,b,c=[vec[i] for i in s]
            a.z=b.z=c.z=z+h
            p=(c+a)*.5
            self.quad(top or k,tuple(a),tuple(b),tuple(c),tuple(p),(a-b).length,(b-c).length,world=True)
            self.t[-8:]=[v[i]/scale[top or k] for v in (a,b,c,p) for i in (0,1)]
    def bake(self,name,col,origin=None,props=None):
        if not self.mm:return
        me=bpy.data.meshes.new(name)
        nv=len(self.v)//3;nf=len(self.mm)
        me.vertices.add(nv)
        verts=np.array(self.v,dtype='f')
        if origin:verts.reshape(-1,3)[:]-=origin
        me.vertices.foreach_set('co',verts)
        me.loops.add(4*nf)
        me.loops.foreach_set('vertex_index',np.asarray(self.f,dtype='i'))
        me.polygons.add(nf)
        me.polygons.foreach_set('loop_start',np.arange(nf,dtype='i')*4)
        for k in self.mt:me.materials.append(M[k])
        me.polygons.foreach_set('material_index',np.array(self.mm,dtype='i'))
        me.uv_layers.new(name='Surface').data.foreach_set('uv',np.array(self.t,dtype='f'))
        me.update(calc_edges=True)
        ob=link(bpy.data.objects.new(name,me),col)
        if origin:ob.location=origin
        if props:
            for k,v in props.items(): ob[k]=v
        stats['Quads']+=nf
        stats['Vertices']+=nv
        return ob
def bulb(name,pos,watts,color,size=.3,col=services):
    d=bpy.data.lights.new(name,'POINT')
    d.energy=watts;d.color=color;d.shadow_soft_size=size
    d.use_custom_distance=True;d.cutoff_distance=8
    ob=link(bpy.data.objects.new(name,d),col)
    ob.location=pos
def finish(camera):
    sc.camera=camera
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active
                sp.clip_end=3000
                sp.clip_start=.1
                sp.overlay.show_overlays=False
                sp.shading.light='STUDIO'
                sp.shading.color_type='MATERIAL'
                sp.shading.show_cavity=True
                sp.shading.cavity_type='WORLD'
                sp.shading.curvature_ridge_factor=1.4
                sp.shading.cavity_ridge_factor=1
                sp.shading.cavity_valley_factor=2
                sp.region_3d.view_distance=190
                sp.region_3d.view_location=(0,0,15)
                sp.region_3d.view_rotation=camera.rotation_euler.to_quaternion()
                sp.region_3d.view_perspective='CAMERA'
                sp.region_3d.view_camera_zoom=7
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(base/'Kowloon_1989.blend'),compress=True)
    print(stats,flush=True)
if __name__=='__main__':
    a=Mesh();a.mass('Wall',[(0,0),(2,0),(2,2),(0,2)],0,3,'Oxide')
    a.card(0,1,-.01,1.5,1,1.5);a.rod('Green',(1,0,3),(0,2,4),.1)
    ob=a.bake('Test',roads)
    print(ob.data.validate(verbose=True),stats)
