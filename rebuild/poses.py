from pathlib import Path
import bpy as b
import numpy as np
import os,csv
from mathutils import Vector
from walk import local,world
os.chdir(Path(__file__).parent)
b.ops.wm.open_mainfile(filepath=os.path.abspath('delivery/kowloon-south-walk.blend'))
s=b.context.scene
people={a.instance_collection.name[3:]:a for a in s.objects if a.instance_collection and a.instance_collection.name.startswith('WK_')}
names=list(people)
rows=[]
for a,b1,name in [(1,116,'Lam'),(752,943,'Chau'),(886,1070,'Wai'),(922,1197,'Ming'),(991,1197,'Yan')]:
    for frame in range(a,b1+1):
        s.frame_set(frame)
        dg=b.context.evaluated_depsgraph_get()
        cam=s.camera.matrix_world.translation
        minimum=20.;maxheight=0
        contact=10.
        actor=people[name]
        for ob in actor.instance_collection.all_objects:
            if ob.type!='MESH':continue
            v=ob.evaluated_get(dg)
            xyz=np.empty((len(v.data.vertices),3),np.float32)
            v.data.vertices.foreach_get('co',xyz.ravel())
            m=np.array(actor.matrix_world@v.matrix_world)
            xyz=xyz@m[:3,:3].T+m[:3,3]
            if 'Shoes' in ob.name:
                sole=np.argmin(xyz[:,2])
                contact=xyz[sole,2]-.03-{'Lam':8.36,'Ming':0}.get(name,.0275)
            maxheight=max(maxheight,float(xyz[:,2].max()))
            diff=xyz-np.array(cam)
            torso=diff[(diff[:,2]>-1.20)&(diff[:,2]<.30)]
            if len(torso):minimum=min(minimum,float(np.min(np.hypot(torso[:,0],torso[:,1]))))
        rows.append((name,frame,minimum,contact,maxheight))
    section=[r for r in rows if r[0]==name]
    print('Moving body checks',name,'frames',len(section),'min xy',min(r[2] for r in section),'ankle bounds',min(r[3] for r in section),max(r[3] for r in section),flush=True)
with open('audit/poses.csv','w') as f:
    w=csv.writer(f)
    w.writerow(('actor','frame','min_horizontal_distance_m','sole_offset_from_nominal_m','highest_vertex_world_m'))
    w.writerows(rows)
