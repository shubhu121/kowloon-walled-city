import os,math,sys,csv,bpy,numpy as np
from pathlib import Path
wd=Path(__file__).resolve().parent
os.chdir(wd)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.threads=1
s.render.threads_mode='FIXED'
def link(path,x):
    with bpy.data.libraries.load(str(path),link=True) as (a,b):
        b.collections=['WK_Ming']
    c=b.collections[0]
    instance=bpy.data.objects.new('Instance',None)
    instance.instance_type='COLLECTION';instance.instance_collection=c
    instance.location.x=x;s.collection.objects.link(instance)
    return c
col=link(wd/'ming-departure.blend',0.)
orig=link(wd.parents[1]/'library/residents.blend',4.)
r=next(o for o in col.objects if o.type=='ARMATURE')
r0=next(o for o in orig.objects if o.type=='ARMATURE')
print(col.name,len(col.objects),len(r.data.bones),len(bpy.data.images),[im.name for im in bpy.data.images if not im.packed_file])
print('rig constant matrix check:',r.matrix_world)
assert not r.animation_data.action.fcurves.find('location')
assert len(col.objects)==10 and not col.instance_offset.length
for f in (1,135,347,799,1073,1074,1075,1076):
    s.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    a=r.evaluated_get(dg);b=r0.evaluated_get(dg)
    print('idle',f,max((pb.head-b.pose.bones[pb.name].head).length for pb in a.pose.bones))
data={}
for row in csv.reader(open('trajectory.csv')):
    t,side,mode,*rest=row
    data[(int(t),side)]=(mode,*map(float,rest))

last={}
drifts=[];heights=[];speed=[];gaps=[];poses=[]
shoes=next(o for o in col.objects if o.name.endswith('Shoes'))
skin=next(o for o in col.objects if o.name.endswith('Skin'))
def verts(ob):
    co=np.empty(len(ob.data.vertices)*3,np.float32);ob.data.vertices.foreach_get('co',co)
    return co.reshape((-1,3))@np.asarray(ob.matrix_world)[:3,:3].T+np.asarray(ob.matrix_world)[:3,3]
for f in range(1076,1170):
    s.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    a=r.evaluated_get(dg)
    shoe=verts(shoes.evaluated_get(dg))
    point=lambda bone:np.asarray(a.matrix_world@a.pose.bones[bone].head)
    hip=point('spine05');head=point('head')
    poses.append([*hip,*head,*point('wrist.L'),*point('wrist.R')])
    msg=f'{f}: g{hip[1]:6.3f} z{hip[2]:6.3f}'
    for side,k in [('R',-1),('L',1)]:
        mode,angle,lift,*p=data[(f,side)]
        ankle=point('foot.'+side)
        gaps.append(np.linalg.norm(ankle-np.array(p[:3])))
        foot=shoe[shoe[:,0]*k>0]
        z=foot[:,2].min()
        if mode!='swing':heights.append((z,f,side))
        drift=0
        if side in last and mode=='flat' and last[side][0]=='flat':
            older=last[side][1]
            low=older[:,2]<.014
            drift=np.max(np.linalg.norm(older[low]-foot[low],axis=1))
            drifts.append((drift,f,side))
        last[side]=(mode,foot)
        msg+=f' | {side} {mode:5} {ankle[1]:6.3f} z{z*1e3:5.1f} a{angle:5.1f} d{drift*1e3:.2f}'
    print(msg)
print('max flat drift mm',np.round(max(drifts)[0]*1000,4),max(drifts)[1:])
print('sole height m range',min(heights),max(heights))
print('target ankle error m',max(gaps))
for i,name in enumerate(('hip','head','left wrist','right wrist')):
    p=np.asarray(poses)[:,i*3:i*3+3]
    speed=np.linalg.norm(np.diff(p,axis=0),axis=1)*24.
    acc=np.linalg.norm(np.diff(p,axis=0,n=2),axis=1)*24**2
    print(name,'speed max',speed.max(),'f',1076+np.argmax(speed),'acc max',acc.max(),'f',1076+np.argmax(acc))
for f in (1164,1217,1330,1440):
    s.frame_set(f);a=r.evaluated_get(bpy.context.evaluated_depsgraph_get())
    print(f,'spine',point('spine05'),'ankles',point('foot.L'),point('foot.R'))
for g in r.animation_data.action.groups:
    if len(g.channels)!=4:continue
    x=np.array([[p.co.y for p in fc.keyframe_points] for fc in g.channels]).T
    deg=np.degrees(2*np.arccos(np.clip(abs((x[1:]*x[:-1]).sum(axis=1)),0,1)))
    if len(deg) and deg.max()>10:print('high rot',g.name,round(deg.max(),2),g.channels[0].keyframe_points[int(deg.argmax())].co.x)
