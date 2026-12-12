import bpy as b,numpy as np,sys
from pathlib import Path
import os
b.ops.wm.open_mainfile(filepath=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else str(Path(__file__).resolve().parents[1]/'delivery/kowloon-south-walk.blend'))
s=b.context.scene
dg=b.context.evaluated_depsgraph_get()
def xyz(ob):
    ev=ob.evaluated_get(dg)
    a=np.empty((len(ev.data.vertices),3),'f')
    ev.data.vertices.foreach_get('co',a.ravel())
    return a
garments=[ob for ob in b.data.objects if ob.type=='MESH' and ob.name.startswith('Washing •')]
a=garments[0];pos=xyz(a)
print('Garment',a.name,'base',len(a.data.vertices),'distinct',len(np.unique(np.round(np.array([v.co[:] for v in a.data.vertices]),5),axis=0)),'evaluated',len(pos),[m.name for m in a.modifiers])
print('Camera timing fps',s.render.fps/s.render.fps_base,'remap',s.render.frame_map_old,s.render.frame_map_new)
print('Animated materials',sum(1 for m in b.data.materials if m.node_tree and m.node_tree.animation_data))
print('Geometry',[(o.name,len(o.data.vertices),[m.name for m in o.data.materials if m.name in ['Fern','Bottle','Lichen','Olive','Cable']]) for o in s.objects if o.type=='MESH' and o.name.startswith(('Courtyard','Roof •','Potted cuttings','Aerial','Washing line','Separate feeds'))])
print('flat',[(col.name,[x.name for x in col.objects if x.type=='MESH' and x.animation_data]) for col in b.data.collections if col.name.startswith(('KWC','Flat_'))])
samples=[('Lam',1,53),('Chau',801,890),('Ming',942,1110),('Yan',1107,1143),('Wai',965,1041)]
for name,a,z in samples:
    positions=[]
    t=[]
    for f in range(a,z+1,2):
        s.frame_set(f)
        arm=b.data.objects[name+' · armature'].evaluated_get(dg)
        camera=s.camera.matrix_world.translation
        p=np.array([arm.pose.bones[bone].head[:] for bone in ['root','foot.L','foot.R','wrist.R','wrist.L','head']]+[camera[:]])
        positions.append(p)
        if name=='Lam':t.append(np.vstack([xyz(o) for o in garments]))
    m=np.stack(positions)
    ranges=np.linalg.norm(m.max(axis=0)-m.min(axis=0),axis=1)
    print(name,a,z,'ranges cm (root feet wrists head camera)',(ranges*100).round(4),flush=True)
    if t:
        q=np.stack(t)
        d=np.linalg.norm(q.max(axis=0)-q.min(axis=0),axis=1)
        print('cloth range mm',np.percentile(d,[25,50,90,99,100])*1000,flush=True)
