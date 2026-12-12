from pathlib import Path
import bpy as b
import numpy as np
import os,cv2 as cv,random,math
from blocking import *
os.chdir(Path(__file__).parent)
cv.setNumThreads(4)
root=Path.cwd()
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.name='KOWLOON   /   One morning, 1989'
s.render.resolution_x=3840
s.render.resolution_y=2160
s.render.resolution_percentage=100
s.render.fps=24
s.frame_end=int(cuts[-1])
s.render.engine='CYCLES'
s.render.use_persistent_data=True
s.cycles.samples=4
s.cycles.max_bounces=0
s.cycles.transparent_max_bounces=6
s.cycles.use_denoising=False
s.view_settings.view_transform='Standard'
s.render.image_settings.file_format='PNG'
s.render.filepath='//Frames/Kowloon_'
s.world=b.data.worlds.new('Charcoal')
s.world.color=(.012,.010,.009)

def create_mesh(label,xyz,faces):
    mesh=b.data.meshes.new(label)
    mesh.vertices.add(len(xyz))
    mesh.vertices.foreach_set('co',np.ascontiguousarray(xyz,dtype='f').ravel())
    mesh.loops.add(faces.size)
    mesh.loops.foreach_set('vertex_index',np.ascontiguousarray(faces,dtype='i').ravel())
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set('loop_start',np.arange(len(faces),dtype='i')*faces.shape[1])
    mesh.update()
    obj=b.data.objects.new(label,mesh)
    group.objects.link(obj)
    obj.location.x=i*450.
    obj['shot']=i
    return obj

def material(name,path=None,cut=False):
    m=b.data.materials.new(name)
    m.use_nodes=True
    tree=m.node_tree
    tree.nodes.clear()
    node=tree.nodes.new
    link=tree.links.new
    output=node('ShaderNodeOutputMaterial')
    output.location=(650,0)
    emitter=node('ShaderNodeEmission')
    emitter.location=(105,120)
    if path:
        img=node('ShaderNodeTexImage')
        img.location=(-300,120)
        img.image=b.data.images.load(str(root/path))
        img.image.pack()
        img.image.filepath='//Textures/'+path.name
        img.extension='EXTEND'
        link(img.outputs[0],emitter.inputs[0])
    else:
        attr=node('ShaderNodeVertexColor')
        attr.layer_name='Pigment'
        attr.location=(-200,110)
        link(attr.outputs[0],emitter.inputs[0])
    if cut:
        trans=node('ShaderNodeBsdfTransparent')
        trans.location=(100,-80)
        mix=node('ShaderNodeMixShader')
        mix.location=(410,30)
        link(img.outputs[1],mix.inputs[0])
        link(trans.outputs[0],mix.inputs[1])
        link(emitter.outputs[0],mix.inputs[2])
        link(mix.outputs[0],output.inputs[0])
    else:
        link(emitter.outputs[0],output.inputs[0])
    return m

def depthmap(i,u,v):
    orig=np.load(f'depth/{i}.npy').astype('f')
    p=np.percentile(orig,99.6)
    f=far[i]
    d=np.clip(orig/p,0,1)
    if Path(f'depth/mask{i}.png').exists():
        m=cv.imread(f'depth/mask{i}.png',0)
        bg=cv.inpaint(d,m,5,cv.INPAINT_NS)
        d=np.where(m,np.minimum(d*.92,bg),d)
    dd=cv.GaussianBlur(d,(0,0),2.6)
    smooth=cv.GaussianBlur(dd,(0,0),13.)
    a={1:.37,2:.87,3:.67,4:.37,5:.74,6:.77,7:.75,8:.58,9:.72,10:.83,11:.58,12:.38,13:.64}[i]
    inv=cv.resize(dd*(1-a)+smooth*a,(u.shape[1],u.shape[0]),interpolation=cv.INTER_AREA)
    if i==1:
        inv=.24*inv+.76*(.077+.786*v)
    if i==2:
        inv=.21*inv+.79*np.maximum(.26,.83*v)
        inv=np.minimum(inv,.694)
    if i==3:
        inv=.17*inv+.83*np.abs(u-.50)*1.9
    if i==4:
        inv=.38*inv+.62*inv.mean(axis=0,keepdims=True)
    if i==5:
        inv=np.maximum.reduce([np.abs(u-.5)*1.60+.073, (v-.46)*.899, (.42-v)*.71, .194+v*.004])
    if i==6:
        inv=.059*inv+.941*np.maximum.reduce([np.abs(u-.503)*1.94,(v-.496)*.908,(.496-v)*1.04])
    if i==7:
        inv=np.where((u>.55)&(u<.83),np.minimum(inv,.226),inv)
    if i==8:
        inv=.139*inv+.861*np.maximum.reduce([np.abs(u-.511)*1.37,(v-.509)*.864,(.509-v)*.723])
        inv=np.minimum(inv,np.maximum(.219,(.128-u)*4+.232)+np.maximum(u-.271,0)*2+np.maximum(.30-v,0)*1.3+np.maximum(v-.891,0)*1.13)
    if i==9:
        inv=inv*.12+.88*np.maximum.reduce([np.abs(u-.48)*1.58,(v-.475)*1.13,(.46-v)*.81])
        inv=np.minimum(inv,.255+np.maximum(0,v-.742)*1.1+np.maximum(0,np.abs(u-.468)-.050)*3.3)
    if i==10:
        inv=.36*inv+.64*np.maximum.reduce([np.abs(u-.48)*1.26,(v-.46)*1.58,v*0+.18])
        inv=np.minimum(inv,.576)
    if i==11:
        inv=.08*inv+.92*np.maximum.reduce([np.abs(u-.444)*1.53,(v-.53)*1.33,(.53-v)*.81])
        inv=np.minimum(inv,.136+np.maximum(0,v-.7)*1.81+np.maximum(0,np.abs(u-.443)-.03)*2.21)
    if i==12:
        return near[i]/np.maximum.reduce([np.abs(u-.499)*.675,(v-.772)*.76+.139,u*0+.139])
    if i==13:
        inv=.42*inv+.58*np.maximum.reduce([np.abs(u-.426)*1.02,(v-.76)*1.42,u*0+.196])
    return near[i]/(f+(1-f)*np.clip(inv,0,1.02))

def surface(i,person=False):
    nx,ny=(385,217) if not person else (113,165)
    U,V=np.meshgrid(np.linspace(0,1,nx,dtype='f'),np.linspace(0,1,ny,dtype='f'))
    if person:
        L,T,R,B,W,H=np.load(f'depth/bounds{i}.npy')
        u,v=(L+U*(R-L))/W,(T+V*(B-T))/H
        rel={2:.734,7:.327,8:.133,9:.354,10:.673,11:.235,12:.155}[i]
        d=near[i]/(rel+np.zeros_like(v))
        path=Path(f'plates/person{i}.png')
    else:
        u,v=U,V
        d=depthmap(i,u,v)
        path=Path(f'plates/set{i}.jpg')
        if not path.exists():path=Path(f'plates/{i}.jpg')
        if i==12:path=Path('plates/yard.jpg')
        if i==11:path=Path('plates/grocer.jpg')
    d=d.ravel()
    x,y=u.ravel()*2000,v.ravel()*1125
    co=np.stack([(x-1000)*d/focal[i]/2000,d,(562.5-y)*d/focal[i]/2000],axis=1)
    idx=np.arange(nx*ny,dtype='i').reshape(ny,nx)[:-1,:-1].ravel()
    q=idx[:,None]+np.array([0,nx,nx+1,1])
    name=('Residents' if person else 'Architecture')+f'   {i:02d}'
    obj=create_mesh(name,co,q)
    obj['layer']='subject' if person else 'scenery'
    uv=np.column_stack((U.ravel(),1-V.ravel()))
    obj.data.uv_layers.new().data.foreach_set('uv',uv[q].astype('f').ravel())
    obj.data.materials.append(material(name,path,person))
    obj['image']=path.name
    for k,(title,dx,dy,anim) in enumerate(waves(i,x,y,person)):
        if k==0:obj.shape_key_add(name='Rest')
        key=obj.shape_key_add(name=title,from_mix=False)
        key.slider_min=-2
        key.slider_max=2
        xyz=co.copy()
        xyz[:,0]+=dx*d/(2000*focal[i])
        xyz[:,2]-=dy*d/(2000*focal[i])
        key.data.foreach_set('co',np.ascontiguousarray(xyz,dtype='f').ravel())
        for j in range(0,dur[i]+4,3):
            key.value=anim(j/24)
            key.keyframe_insert('value',frame=int(cuts[i-1]+j+1))
    return obj

def planes(i,tag):
    if tag=='threshold':
        u,v=np.meshgrid(np.linspace(0,1,241),np.linspace(0,1,136))
        U,V=u,v
        d=near[i]/np.maximum.reduce([np.abs(u-.50)*2.05,(v-.55)*1.04,(.55-v)*1.02])
        d=np.minimum(d,near[i]*2.65)
    else:
        x,y,r,t,w,h=np.load(f'depth/{tag}.npy')
        U,V=np.meshgrid([0.,1.],[0.,1.])
        u,v=(x+U*(r-x))/w,(y+V*(t-y))/h
        d=np.full_like(u,near[i]*(2.03 if tag=='noodles' else 1.929))
    xyz=np.stack([(u-.5)*d/focal[i],d,(.5-v)*d*.5625/focal[i]],axis=-1).reshape(-1,3)
    idx=np.arange(u.size,dtype='i').reshape(u.shape)[:-1,:-1].ravel()
    q=idx[:,None]+np.array([0,u.shape[1],u.shape[1]+1,1])
    ob=create_mesh(tag,xyz,q)
    ob['layer']='subject'
    uv=np.column_stack((U.ravel(),1-V.ravel()))
    ob.data.uv_layers.new().data.foreach_set('uv',uv[q].astype('f').ravel())
    ob.data.materials.append(material(tag,Path(f'plates/{tag}.png'),True))
    ob['image']=f'{tag}.png'

def decorate(i):
    rand=random.Random(7128+i)
    r=rand.uniform
    pts,faces,cols=[],[],[]
    def point(u,v,d):
        return np.array([(u-.5)*d/focal[i],d,(.5-v)*d*.5625/focal[i]])*near[i]
    def tube(p,q,rad,c,n=10,noise=.067):
        p,q=np.array(p),np.array(q)
        t=q-p
        t/=np.linalg.norm(t)
        side=np.cross(t,[0,1.,0] if abs(t[1])<.92 else [1.,0,0])
        side/=np.linalg.norm(side)
        up=np.cross(t,side)
        k=len(pts)
        for pt in (p,q):
            for j in range(n):
                theta=j*2*pi/n
                nm=side*cos(theta)+up*sin(theta)
                pts.append(pt+nm*rad)
                lum=.49+.35*max(0,nm[2])+.26*max(0,-nm[0])+.42*max(0,np.dot(nm,[-.56,-.4,.72]))**18
                cols.append(np.clip(np.array(c)*lum*r(1-noise,1+noise),0,255))
        for j in range(n):
            a=k+j;h=k+(j+1)%n
            faces.append([a,h,h+n,a+n])
    def cable(y1,y2,d,sag,rad,col,jitter=0.):
        offset=r(0,6)
        def pos(u):
            v=y1*(1-u)+y2*u+4*u*(1-u)*sag+jitter*sin(14*u+offset)
            return point(u,v,d*(1+.115*(u-.5)))
        for a in range(-4,35):
            tube(pos(a/31),pos((a+1)/31),rad,col,7)
    def bundle(y1,y2,d,sag,N):
        for a in range(N):
            cable(y1+r(-.024,.024),y2+r(-.025,.025),d+r(-.014,.014),sag+r(-.025,.03),
                r(.002,.005)*max(.7,near[i]/2.8),rand.choice([(46,42,40),(34,36,33),(61,48,39),(38,34,29)]),r(0,.006))
    if i==1:
        for u,v,d in [(.162,.362,.508),(.862,.437,.79),(.813,.695,.62)]:
            p=point(u,v,d)
            tube(p+[0,0,-5],p+[.045,0,.14],.021,[139,115,94],12)
            axis=np.array([1,r(-.65,.68),.06])
            tube(p-.65*axis,p+.83*axis,.014,[171,154,126])
            for j in range(9):
                c=p+(-.59+j*.17)*axis
                length=.37-j*.016
                cross=np.array([-axis[1],1.,.04])*length
                tube(c-cross,c+cross,.007,[199,179,155])
            for n in range(3):
                a=p-[0,0,n*.073]
                tube(a-[0,0,.014],a+[0,0,.017],.034,[76,59,40])
            tube(p,p+[1.6,-.85,-4.5],.006,[51,43,33])
    if i==3:
        bundle(.149,.40,.56,.044,4)
        bundle(.73,.61,.91,.068,3)
        cable(.58,.285,.71,.10,.007,[72,59,47])
        cable(.27,.46,.935,.16,.004,[42,39,39])
    if i==4:
        bundle(.704,.844,.58,.098,4)
        bundle(.26,.155,.91,.067,3)
        cable(.54,.76,.53,.072,.006,[58,55,49])
    if i in [5,6,8,11,12]:
        dat={5:(.06,.04,.86,.075,4),6:(.05,.025,1.46,.148,6),
             8:(.08,.04,1.06,.096,3),11:(.015,.082,.86,.129,4),12:(.03,.06,1.46,.069,4)}
        bundle(*dat[i])
        if i==6:
            bundle(.13,.15,2.82,.084,5)
            cable(.16,.31,4.2,.069,.005,[33,29,24])
    if i==7:
        cable(-.20,.055,.79,.185,.003,[53,44,33])
    if i==11:
        for x in [.257,.346,.636,.687]:
            y,d=(.227,2.03) if x<.4 else (.36,1.929)
            tube(point(x,y,d),point(x,-.12,d),.0036,[42,37,33])
            tube(point(x-.003,y,d),point(x+.003,y,d),.0065,[75,60,50])
    if i==13:
        cable(.09,.47,.96,.108,.009,[39,33,28])
        cable(.071,.448,.96,.121,.006,[43,37,29])
        cable(.32,.058,1.41,.127,.005,[45,42,39])
    if i==9:
        for u in [.136,.864]:
            a=point(u,.015,1.09)
            tube(a+[0,0,1],a-[0,0,.20],.0025,[37,26,23])
    if pts:
        obj=create_mesh(f'Infrastructure   {i:02d}',np.array(pts),np.array(faces))
        obj['layer']='details'
        c=obj.data.color_attributes.new('Pigment','FLOAT_COLOR','POINT')
        rgb=np.float32(cols)/255
        rgba=np.column_stack((np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4),np.ones(len(rgb)))).astype('f')
        c.data.foreach_set('color',rgba.ravel())
        obj.data.materials.append(material('Enamel & rust'))

for i in range(1,14):
    title=f'{i:02}   {names[i]}'
    print(title,flush=True)
    group=b.data.collections.new(title)
    s.collection.children.link(group)
    cam=b.data.objects.new(title,b.data.cameras.new(title))
    cam.data.clip_start=.02
    cam.data.clip_end=310
    cam.data.passepartout_alpha=1
    group.objects.link(cam)
    cam['shot']=i
    if i==1:s.camera=cam
    s.timeline_markers.new(title,frame=int(cuts[i-1]+1)).camera=cam
    for j in range(dur[i]):
        frame=int(cuts[i-1]+1+j)
        cam.location,cam.rotation_euler,cam.data.lens=move(i,j/(dur[i]-1))
        cam.keyframe_insert('location',frame=frame)
        cam.keyframe_insert('rotation_euler',frame=frame)
        cam.data.keyframe_insert('lens',frame=frame)
    surface(i)
    if Path(f'plates/person{i}.png').exists():surface(i,True)
    if i==11:
        planes(i,'noodles')
        planes(i,'dentist')
    if i==12:planes(i,'threshold')
    decorate(i)

s.frame_set(1)
for scr in b.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_perspective='CAMERA'
            space.clip_end=11000
            space.overlay.show_overlays=False
            space.shading.type='SOLID'
            space.shading.light='FLAT'
            space.shading.color_type='TEXTURE'
            space.region_3d.view_camera_zoom=7
txt=b.data.texts.new('Start here')
txt.write('''KOWLOON / ONE MORNING, 1989

This is the camera-specific film project, not a free-roaming digital twin. The accompanying site model gives the wider context. These are thirteen separate perspective sets: view from the bound cameras. Each collection holds an animated lens, sculpted projection geometry and, where needed, additional cables, hand-animated residents and deformation channels. Image textures contain the practical lighting. All textures are packed.

24 frames/sec, 1–1440. F12 in Cycles gives a clean pre-grade frame. Use a rendered viewport to see alpha; solid mode cannot display the cut-out edges correctly. The master uses a custom CPU raster pass on the Blender geometry, with steam, exposure, motion filtering, grain, audio and colour added in finishing. The film is an artistic reconstruction; the imagery is not archive footage.
''')
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'output/kowloon-film.blend'),compress=True)
