from pathlib import Path
from math import sin,cos,pi,exp,radians
import sys,os,math
import bpy as b
import bmesh
from mathutils import Vector,Matrix
import numpy as np
from scipy.ndimage import gaussian_filter1d
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from walk import world,ang,R,off
root=Path(__file__).resolve().parent
os.chdir(root)
b.ops.wm.open_mainfile(filepath=str(root.parent/'delivery/kowloon-south-walk.blend'))
s=b.context.scene
s.frame_set(1)
rng=np.random.default_rng(129)

def reads(ob):
    out=np.empty((len(ob.data.vertices),3),np.float32)
    ob.data.vertices.foreach_get('co',out.ravel())
    return out

def spatial_key(ob,title,delta,amplitude,step=4):
    if not ob.data.shape_keys:ob.shape_key_add(name='At rest')
    shape=ob.shape_key_add(name=title,from_mix=False)
    shape.slider_min=-2.
    shape.slider_max=2.
    shape.data.foreach_set('co',np.ascontiguousarray(reads(ob)+delta,dtype=np.float32).ravel())
    for f in range(-2,1449,step):
        shape.value=amplitude((f-1)/24)
        shape.keyframe_insert('value',frame=f)
    return shape

def gust(t):
    return .23+.12*sin(2.73*t)+.14*cos(5.3*t+1.3)+.66*exp(-((t-.66)/.47)**2)-.33*exp(-((t-1.58)/.42)**2)+.36*exp(-((t-2.5)/.44)**2)+.09*sin(1.21*t)

def fabric(ob,i):
    ob.shape_key_clear()
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000035)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(ob.data);bm.free()
    for f in ob.data.polygons:f.use_smooth=True
    ob.data.update()
    p=reads(ob)
    q=(p+np.array(ob.location)-off)@R
    along=1 if q[:,1].ptp()>q[:,0].ptp() else 0
    u=(q[:,along]-q[:,along].mean())/q[:,along].ptp()
    v=(q[:,2].max()-q[:,2])/q[:,2].ptp()
    v=np.clip((v-.083)/.917,0,1)
    normal=R[:,1-along]*(-1 if along==1 else 1)
    across=R[:,along]
    lift=R[:,2]
    phi=rng.uniform(0,2*pi)
    lag=-(q[:,1].mean()+15)*.073+rng.normal(0,.075)
    strength=rng.uniform(.12,.215)*(.85 if 'pants' in ob.name else 1.)
    def delta(a,c,z):
        return np.outer(a,normal)+np.outer(c,across)+np.outer(z,lift)
    h=v**1.27
    spatial_key(ob,'Wind • broad lift',delta(strength*h,.024*h,.046*v**2),lambda t:gust(t+lag)+.24*sin(4.81*t+phi))
    for mode in (0,1):
        curve=.052*v**1.52*np.cos(5.85*v+2.7*u+phi+mode*pi*.5)
        spatial_key(ob,'Wind • travelling fold',delta(curve,curve*.085,curve*.24),lambda t:sin(6.79*(t+lag)-mode*pi*.5)*(.53+.64*gust(t+lag)))
    edge=np.sin(7.46*u+1.96*v+phi)*v**2
    spatial_key(ob,'Wind • corners',delta(.052*edge,.011*h,.026*edge),lambda t:.68*cos(9.34*t+phi)+.31*sin(4.8*t+phi))
    mod=ob.modifiers.new('Continuous seams','SUBSURF')
    mod.render_levels=1;mod.levels=1
    ob.modifiers.move(len(ob.modifiers)-1,0)

def leaves(ob):
    p=reads(ob)
    mask=np.zeros(len(p),bool)
    for f in ob.data.polygons:
        if ob.data.materials[f.material_index].name.split('.')[0] in ('Fern','Bottle','Olive','Lichen'):
            mask[list(f.vertices)]=True
    u=(p+np.array(ob.location)-off)@R
    x,y,z=u.T
    if 'banyans' in ob.name:
        k=np.clip((z-1)/4.,.18,.96)*.103
    else:
        k=(np.clip((z-(8.58 if 'Roof' in ob.name else .21))/.61,0,1)*.062)
    for j in range(2):
        f=k*mask*np.sin(x*3.14-y*1.462+z*3.15+pi*j*.5)
        a=np.column_stack((f,f*.62,f*.29))
        spatial_key(ob,'Leaf motion',a,lambda t:.44*sin(3.37*t+j*pi*.5)+.24*cos(7.11*t+j*pi*.5)+.30*gust(t+.66))

def animate_prop(ob,factor,base,name):
    q=reads(ob)
    sel=np.zeros(len(q),bool)
    for f in ob.data.polygons:
        if any(k in ob.data.materials[f.material_index].name for k in name):
            sel[list(f.vertices)]=True
    if not sel.any():return
    x,y,z=q.T
    v=np.clip((z[sel].max()-z)/base,0,1)
    for j in range(2):
        d=factor*sel*v**1.63*np.cos(x*5.1+y*4.02+z*7.24+pi*.5*j)
        a=np.column_stack([d,d*.97,.283*d])
        spatial_key(ob,'Household draught',a,lambda t:.46*sin(3.93*t+j*pi*.5)+.34*sin(2.05*t+1.77*j)+.15*cos(t*8.44))

def spin(collection,ob,polys,axis,hub,rate):
    mesh=ob.data
    verts=list({v for p in polys for v in p.vertices})
    if not verts:return
    points=[mesh.vertices[v].co.copy() for v in verts]
    if not hub:hub=np.mean([v[:] for v in points],axis=0)
    m=Vector(hub)
    idx={v:i for i,v in enumerate(verts)}
    fan=b.data.meshes.new('Moving impeller')
    fan.from_pydata([v-m for v in points],[],[[idx[v] for v in p.vertices] for p in polys])
    fan.materials.append(mesh.materials[polys[0].material_index])
    for p in fan.polygons:p.use_smooth=True
    rotor=b.data.objects.new(collection.name+' • impeller',fan)
    collection.objects.link(rotor)
    rotor.location=m
    rotor.rotation_mode='AXIS_ANGLE'
    for frame in [1,1440]:
        rotor.rotation_axis_angle=(rate*(frame-1)/24.,*axis)
        rotor.keyframe_insert(data_path='rotation_axis_angle',frame=frame)
    for c in rotor.animation_data.action.fcurves:
        for key in c.keyframe_points:key.interpolation='LINEAR'
    faceset={p.index for p in polys}
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.index in faceset],context='FACES')
    bm.to_mesh(mesh);bm.free();mesh.update()
    print('Rotating fan:',ob.name,len(polys),list(hub))

def ventilate():
    for cname,key,hub,w in [('KWC_Grocery','後牆 • grocery',(1.326,3.429,2.121),31.2),('KWC_Radio','牆身 • electrical',(1.223,3.417,2.139),25.4),('KWC_Produce','木架 • vegetable',(-1.207,3.442,2.156),26.9),('KWC_Noodles','煮食爐 • kitchen',(-1.142,3.446,2.194),35.95)]:
        col=b.data.collections[cname]
        ob=next(x for x in col.objects if x.name.startswith(key))
        faces=[f for f in ob.data.polygons if ob.data.materials[f.material_index].name=='KWC • graphite']
        spin(col,ob,faces,(0,1,0),hub,w)
    for name,key,axis,w in [('Flat_A','32 • Cupboard.001',(1,0,0),19.6),('Flat_B','42 • Oscillator',(.31457,.94922,0),25.75)]:
        ob=b.data.objects[key]
        faces=[f for f in ob.data.polygons if f.loop_total==16]
        spin(b.data.collections[name],ob,faces,axis,None,w)

def work():
    with b.data.libraries.load(str(root/'anim/study.blend'),link=False) as (src,dst):
        original=list(src.actions)
        dst.actions=original[:]
    actions=dict(zip(original,dst.actions))
    for name in ('Chau','Lam','Wai','Yan'):
        col=b.data.collections['WK_'+name]
        for ob in col.objects:
            anim=ob.animation_data
            if not anim or not anim.action:continue
            action=anim.action.name
            act=actions[action]
            anim.action=act
            print('Replacing',ob.name,act.name)
    with b.data.libraries.load(str(root/'anim/ming-departure.blend'),link=False) as (src,dst):
        dst.actions=list(src.actions)
    b.data.objects['Ming · armature'].animation_data.action=dst.actions[0]
    customer=b.data.objects['Talking across the lane']
    customer.location=world(.475,13.362,0.0005)
    customer.rotation_euler.z=ang-.009
    customer.name='Ming • passing the stalls'
    rag=b.data.objects['Chau · counter rag']
    p=reads(rag);x,y,z=p.T
    w=np.clip((np.hypot(x,y)-.033)/.086,0,1)
    for k in range(2):
        f=w*np.sin(x*28+y*39+pi*k*.5)
        spatial_key(rag,'Loose edge',np.column_stack((.013*f,-.017*f,.003*f)),lambda t:.8*sin(t*3.61+.92*k))

def drape(x0,y0,z0,a,width,length,tag,material,phase):
    nx,ny=23,28
    u,v=np.meshgrid(np.linspace(-.5,.5,nx),np.linspace(0,1,ny))
    u=u.ravel();v=v.ravel()
    x=u*width
    y=(.026*np.sin(u*6*pi+np.sin(v*3))+.009*np.cos(11*u*pi+v))*(.35+v)
    z=-v*length-.03*np.cos(pi*u)*(1-v)-.009*np.sin(22*u)*v
    idx=np.arange(len(u)).reshape(ny,nx)[:-1,:-1].ravel()
    me=b.data.meshes.new(tag)
    me.from_pydata(np.column_stack([x,y,z]).tolist(),[],(idx[:,None]+[0,nx,nx+1,1]).tolist())
    ob=b.data.objects.new(tag,me);b.data.collections['08  •  Washing'].objects.link(ob)
    ob.location=world(x0,y0,z0);ob.rotation_euler.z=a+ang
    me.materials.append(b.data.materials[material]);me.materials.append(b.data.materials['Laundry 00'])
    for p in me.polygons:
        p.use_smooth=True
        if p.index//(nx-1) in (22,24):p.material_index=1
    for j in range(2):
        swing=v**1.38*np.sin(4.5*v+u*2.9+pi*j*.5)
        spatial_key(ob,'Hem lag',np.column_stack([.007*swing,.079*swing,.013*swing]),lambda t:sin(3.97*t+phase-.5*pi*j)*(.62+.34*sin(.97*t)))
    o=ob.modifiers.new('Cotton hem','SOLIDIFY');o.thickness=.0012
    return ob

def setline(x,y,z,a,length):
    mesh=b.data.curves.new('Hanging rail','CURVE');mesh.dimensions='3D';mesh.bevel_depth=.014;mesh.bevel_resolution=3
    curve=mesh.splines.new('POLY');curve.points.add(3)
    for p,pos in zip(curve.points,[(-length/2,.102,-.06),(-length/2,0,0),(length/2,0,0),(length/2,.102,-.06)]):p.co=(*pos,1.)
    mesh.materials.append(b.data.materials['Old steel'])
    ob=b.data.objects.new('Rail',mesh);b.data.collections['08  •  Washing'].objects.link(ob)
    ob.location=world(x,y,z);ob.rotation_euler.z=a+ang

def finish():
    for i,ob in enumerate([ob for ob in s.objects if ob.type=='MESH' and ob.name.startswith('Washing •')]):
        fabric(ob,i)
    for ob in list(s.objects):
        if ob.type=='MESH' and ob.name.startswith(('Courtyard life','Roof • potable','Potted cuttings')):leaves(ob)
    for ob in list(b.data.objects):
        if ob.type=='MESH' and ob.name.startswith('34 • Indoor laundry'):animate_prop(ob,.064,.668,['Cotton'])
    ventilate()
    work()
    for x,y,z,a,w,h,k,phi in [(-5.254,-5.772,7.54,0,.324,.664,'Laundry 05',1.97),(-.676,-4.903,4.952,pi/2,.427,.709,'Laundry 03',.646),(-.993,19.32,1.89,pi/2,.398,.95,'Laundry 11',1.11)]:
        setline(x,y,z,a,w+.147)
        drape(x,y,z,a,w,h,'Drying towel',k,phi)
    s.frame_set(1);b.context.view_layer.update()
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(root/'motion-rebake.blend'),compress=True)

if __name__=='__main__':finish()
