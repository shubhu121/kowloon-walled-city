import bpy, os,sys,json
from mathutils import Vector as V
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from collections import defaultdict
wd=Path(__file__).resolve().parent
os.chdir(wd)
file=sys.argv[1] if len(sys.argv)>1 else 'study'
bpy.ops.wm.open_mainfile(filepath=str(wd/(file+'.blend')))
s=bpy.context.scene
samples=defaultdict(lambda:defaultdict(list))

def xyz(ob):
    verts=ob.data.vertices
    co=np.empty(len(verts)*3,np.float32)
    verts.foreach_get('co',co)
    transform=np.array(ob.matrix_world)
    return co.reshape((-1,3))@transform[:3,:3].T+transform[:3,3]

actors=[c for c in bpy.data.collections if c.name.startswith('WK_')]
for c in actors:
    if c.name in bpy.context.view_layer.layer_collection.children:
        bpy.context.view_layer.layer_collection.children[c.name].exclude=False

for frame in [*range(1,1441,int(os.getenv('STEP','63'))),1440]:
    s.frame_set(frame)
    dg=bpy.context.evaluated_depsgraph_get()
    for c in actors:
        name=c.name[3:]
        r=bpy.data.objects[name+' · armature'].evaluated_get(dg)
        h=lambda bone:np.array(r.matrix_world@r.pose.bones[bone].head)
        data=samples[name]
        feet=xyz(bpy.data.objects[name+' · Shoes'].evaluated_get(dg))
        skin=xyz(bpy.data.objects[name+' · Skin'].evaluated_get(dg))
        data['head'].append(h('head').tolist())
        data['nose'].append(h('levator06.L').tolist())
        for side,num in [('L',1),('R',-1)]:
            foot=feet[feet[:,0]*num>0]
            data[side+' sole'].append(float(foot[:,2].min()))
            data[side+' ankle'].append(h('foot.'+side).tolist())
            data[side+' wrist'].append(h('wrist.'+side).tolist())
            knuckle=h('finger3-1.'+side)
            data[side+' palm'].append(knuckle.tolist())
            section=skin[np.linalg.norm(skin-knuckle,axis=1)<.090]
            data[side+' palm min z'].append(float(section[:,2].min()))
            data[side+' fingertip'].append(h('finger3-3.'+side).tolist())
        for ob in c.objects:
            if ob.parent or ob.type!='MESH':continue
            vertices=xyz(ob.evaluated_get(dg))
            data[ob.name+' lo'].append(vertices.min(axis=0).tolist())
            data[ob.name+' hi'].append(vertices.max(axis=0).tolist())
            if ob.animation_data:
                for side in ('R','L'):
                    knuckle=h('finger3-1.'+side)
                    section=skin[np.linalg.norm(skin-knuckle,axis=1)<.095]
                    tree=cKDTree(vertices)
                    dist=tree.query(section)[0].min()
                    data[side+' object gap'].append(float(dist))
    print('evaluated',frame)
print('files',[(im.name,len(im.packed_files))for im in bpy.data.images if not im.packed_files])
for name,data in samples.items():
    print(name)
    for k,v in data.items():
        a=np.array(v)
        print(k, np.round(a.min(0),4),np.round(a.max(0),4))
with open(wd/(file+'-samples.json'),'w') as f:json.dump(samples,f)
