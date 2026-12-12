import os
from pathlib import Path
import bpy as b
import numpy as np
from mathutils import Vector
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from walk import local,world,R,off
os.chdir(Path(__file__).parent)
b.ops.wm.open_mainfile(filepath=os.path.abspath('../delivery/kowloon-motion-study.blend'))
s=b.context.scene
dg=b.context.evaluated_depsgraph_get()
person=b.data.objects['Ming • passing the stalls']
arm=b.data.objects['Ming · armature']
results=[]
for f in range(992,1190):
    s.frame_set(f)
    pos=s.camera.matrix_world.translation
    root=person.matrix_world@arm.matrix_world@arm.pose.bones['root'].head
    loc=local(*root)
    radius=10
    reach=-10
    for ob in person.instance_collection.objects:
        if ob.type!='MESH':continue
        o=ob.evaluated_get(dg)
        pts=np.empty((len(o.data.vertices),3),'f')
        o.data.vertices.foreach_get('co',pts.ravel())
        m=np.array(person.matrix_world@o.matrix_world)
        xyz=pts@m[:3,:3].T+m[:3,3]
        lane=(xyz-off)@R
        if 'Shoes' in ob.name:
            bottom=lane[lane[:,2].argmin()]
            p=world(*bottom)
            h,where,_,_,src,_=s.ray_cast(dg,p-(0,0,.00015),(0,0,-1),distance=.1)
            gap=bottom[2]-local(*where)[2] if h else np.nan
        reach=max(reach,float(lane[:,0].max()))
        ds=xyz-pos[:]
        torso=ds[(ds[:,2]>-1.24)&(ds[:,2]<.34)]
        if len(torso)>0:radius=min(radius,float(np.linalg.norm(torso[:,:2],axis=1).min()))
    results.append((f,*loc,radius,reach,gap,bottom[2]))
arr=np.array(results)
np.savetxt('bodycheck.csv',arr,delimiter=',',header='frame,x,y,z,body-distance,max-x,floor-gap,sole-z')
print('begin pose, standing pose',arr[1076-992],arr[1164-992])
print('camera minimum',arr[np.argmin(arr[:,4])],'maximum x extent',np.max(arr[:,5]),'sole z min/max',np.min(arr[:,7]),np.max(arr[:,7]))
print('nominal height variation',np.ptp(arr[86:174,3]))
print('files',len(b.data.images),'not packed',[im.name for im in b.data.images if not im.packed_file])
