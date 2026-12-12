import bpy,os,sys
from mathutils import Vector as V
import numpy as np
from pathlib import Path
wd=Path(__file__).resolve().parent
lib=wd/'library'/'residents.blend'
bpy.ops.wm.open_mainfile(filepath=str(lib))
assert len(bpy.data.scenes)==5
assert len(bpy.data.collections)==5
assert len(bpy.data.shape_keys)==0
assert len(bpy.data.libraries)==0
assert len(bpy.data.cameras)==len(bpy.data.lights)==0
assert len(bpy.data.images)==47
assert all(img.packed_file and img.packed_file.size>0 and img.size[0]>0 for img in bpy.data.images)
assert not (lib.parent/'maps').exists()
assert all(len(sc.collection.children)==1 and sc.frame_start==1 and sc.frame_end==1440 and sc.render.fps==24 and sc.unit_settings.system=='METRIC' for sc in bpy.data.scenes)
assert 'READ ME · Placement and CC0 credits' in bpy.data.texts
print('packed',len(bpy.data.images),'maps, version',bpy.app.version_string)
print('armatures',[(r.name,len(r.bones))for r in bpy.data.armatures])
print('actions',[(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
for a in bpy.data.actions:
    assert tuple(a.frame_range)==(1,1440)
    for group in a.groups:
        if len(group.channels)!=4:continue
        pts=np.array([[pt.co.y for pt in fc.keyframe_points]for fc in group.channels],dtype=float).T
        assert np.isfinite(pts).all()
        if len(pts)<2:continue
        co=np.clip((pts[1:]*pts[:-1]).sum(axis=1),-1,1)
        delta=np.degrees(2*np.arccos(co))
        if delta.max()>18:print(a.name,group.name,'largest adjacent rotation',round(delta.max(),3),int(group.channels[0].keyframe_points[int(delta.argmax())].co.x))
        assert delta.max()<45

bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.frame_start=1;s.frame_end=1440;s.render.fps=24
order=['Chau','Yan','Ming','Lam','Wai']
with bpy.data.libraries.load(str(lib),link=True) as (source,linked):
    assert set(source.collections)=={'WK_'+name for name in order}
    linked.collections=['WK_'+name for name in order]
offsets={}
for n,c in enumerate(linked.collections):
    ob=bpy.data.objects.new('test '+c.name,None)
    ob.instance_type='COLLECTION'
    ob.instance_collection=c
    ob.location.x=(n-2)*.833
    offsets[c.name[3:]]=ob.location.x
    s.collection.objects.link(ob)
    print(c.name,'objects',len(c.objects),'local offset',tuple(c.instance_offset))

motion={name:[] for name in order}
shoe_min=[]
bounds={name:[] for name in order}
def sample():
    frames=[1,28,111,228,397,529,666,812,991,1107,1288,1380,1440]
    for f in frames:
        s.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        skins=0
        observed=set()
        for instance in dg.object_instances:
            if not instance.is_instance:continue
            ob=instance.object
            name=ob.name.split(' · ')[0]
            if name not in offsets:continue
            observed.add(name)
            if ob.type!='MESH':continue
            mat=np.array(instance.matrix_world)
            mat[0,3]-=offsets[name]
            co=np.empty(3*len(ob.data.vertices),dtype=np.float32)
            ob.data.vertices.foreach_get('co',co)
            xyz=co.reshape((-1,3))@mat[:3,:3].T+mat[:3,3]
            assert np.isfinite(xyz).all()
            bounds[name].append((xyz.min(axis=0),xyz.max(axis=0)))
            if ob.name.endswith('Shoes'):
                shoe_min.extend([xyz[xyz[:,0]*k>0,2].min() for k in (-1,1)])
            if ob.name.endswith('Skin'):
                skins+=1
                motion[name].append(xyz)
        assert observed==set(order) and skins==5,(f,observed,skins)
    for name in order:
        delta=np.ptp(np.array(motion[name]),axis=0)
        assert np.linalg.norm(delta,axis=1).max()>.035
        span=np.asarray(bounds[name])
        print(name,'mesh displacement range max',round(np.linalg.norm(delta,axis=1).max(),3),'body + props bounds',np.round(span[:,0].min(axis=0),3),np.round(span[:,1].max(axis=0),3))
    print('sampled frames',frames,'shoes',len(shoe_min),'sole Z range mm',min(shoe_min)*1000,max(shoe_min)*1000)
    assert max(np.abs(shoe_min))<.0001
sample()
for i,name in enumerate(order):
    if name in ('Chau','Yan','Wai'):
        bpy.ops.mesh.primitive_cube_add(size=1,location=((i-2)*.833,-.423,.808))
        t=bpy.context.object
        t.dimensions=(.82,.42,.064)
        mat=bpy.data.materials.new('Worktop')
        mat.diffuse_color=(.21,.167,.123,1)
        t.data.materials.append(mat)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        t.modifiers.new('Edge','BEVEL').width=.003
s.frame_set(int(os.getenv('FRAME','666')))
s.render.engine='CYCLES'
s.cycles.samples=int(os.getenv('SAMPLES','10'))
s.cycles.use_denoising=True
s.cycles.transparent_max_bounces=24
s.cycles.max_bounces=4
s.cycles.diffuse_bounces=1
s.render.resolution_y=int(os.getenv('H','760'))
s.render.resolution_x=round(s.render.resolution_y*2.28)
s.render.resolution_percentage=100
s.world=bpy.data.worlds.new('Temporary studio')
s.world.color=(.16,.18,.21)
def aim(ob,target):ob.rotation_euler=(V(target)-ob.location).to_track_quat('-Z','Y').to_euler()
for pos,energy,col,sz in [((-2.67,-2.34,3.49),258,(1,.88,.74),2.08),((2.39,-2.97,2.2),99,(.8,.85,1),2.35),((1.9,1.4,2.69),271,(1,.97,.85),1.6)]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    l=bpy.context.object
    l.data.energy=energy
    l.data.color=col
    l.data.shape='DISK'
    l.data.size=sz
    aim(l,(0,0,1))
bpy.ops.object.camera_add(location=(.1,-5,1.71))
cam=bpy.context.object
cam.data.type='ORTHO';cam.data.ortho_scale=4.32
aim(cam,(0,-.11,.886))
s.camera=cam
bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,-.001))
floor=bpy.context.object
mat=bpy.data.materials.new('Floor')
mat.diffuse_color=(.18,.191,.187,1)
floor.data.materials.append(mat)
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.render.filepath=str(lib.parent/f'link-check-{s.frame_current}.png')
bpy.ops.render.render(write_still=True)
