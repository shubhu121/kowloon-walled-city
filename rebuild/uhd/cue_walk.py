from pathlib import Path
import os
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view

root = Path(__file__).resolve().parents[1]
source = root / 'delivery/kowloon-motion-study.blend'
out = Path(os.environ.get('CUE_OUTPUT', root / 'delivery/kowloon-motion-walk.blend')).resolve()
bpy.ops.wm.open_mainfile(filepath=str(source))
s = bpy.context.scene
rig = bpy.data.objects['Ming · armature']
inst = bpy.data.objects['Ming • passing the stalls']
action = rig.animation_data.action
track = action.fcurves
original = [np.array([c.evaluate(j) for j in range(1,1441)]) for c in track]


def cue(f):
    if f < 944 or f > 1175:
        return f
    if f < 1046:
        x = (f - 944) / 102.
        return f + 30*x*x*(3 - 2*x)
    if f <= 1134:
        return f + 30
    return 1164 + (f - 1134)*11/41


for c in track:
    if len(c.keyframe_points) < 2:
        continue
    points = [(p.co.x,p.co.y) for p in c.keyframe_points if p.co.x < 943 or p.co.x > 1176]
    points.extend((f,c.evaluate(cue(f))) for f in range(943,1177))
    points.sort()
    c.keyframe_points.clear()
    c.keyframe_points.add(len(points))
    c.keyframe_points.foreach_set('co',np.float32(points).ravel())
    for p in c.keyframe_points:
        p.interpolation = 'LINEAR'
    c.update()

for c, orig in zip(track,original):
    for j in [1,720,936,943,1176,1177,1200,1440]:
        assert abs(c.evaluate(j)-orig[j-1]) < .00001
    for j in range(1046,1135):
        assert abs(c.evaluate(j)-orig[j+29]) < .00001

results=[]
dg=bpy.context.evaluated_depsgraph_get()
for f in range(1037,1166):
    s.frame_set(f)
    ar=rig.evaluated_get(dg)
    mm=inst.matrix_world@ar.matrix_world
    coords=[mm@ar.pose.bones[bone].head for bone in ['head','root','foot.L','foot.R']]
    pixels=[world_to_camera_view(s,s.camera,p) for p in coords]
    visible=[z>0 and .001<x<.999 and .001<y<.999 for x,y,z in pixels]
    distance=10.
    for ob in inst.instance_collection.objects:
        if ob.type!='MESH':
            continue
        ev=ob.evaluated_get(dg)
        data=np.empty((len(ev.data.vertices),3),np.float32)
        ev.data.vertices.foreach_get('co',data.ravel())
        mat=np.array(inst.matrix_world@ev.matrix_world)
        offset=data@mat[:3,:3].T+mat[:3,3]-np.asarray(s.camera.location)
        torso=offset[(offset[:,2] > -1.20) & (offset[:,2] < .3)]
        if len(torso):
            distance=min(distance,float(np.linalg.norm(torso[:,:2],axis=1).min()))
    results.append([f,*coords[1],distance,*visible])
result=np.array(results)
print('Root movement m',np.linalg.norm(result[1134-1037,1:4]-result[1046-1037,1:4]))
print('Minimum horizontal separation m',result[:,4].min())
print('Frames with both ankles and head in shot',result[result[:,5:].all(axis=1),0][[0,-1]])
assert result[:,4].min() > .28
np.savetxt(out.with_suffix('.csv'),result,fmt='%.6f',delimiter=',',header='frame,x,y,z,clearance,head,root,left_ankle,right_ankle',comments='')
s.frame_set(1)
s['Walk cue']='Customer departs 30 frames earlier, keeping the stride at 1x and the original camera unchanged.'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
