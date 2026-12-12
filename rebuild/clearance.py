import bpy as b,numpy as np,os,sys,collections,json
from pathlib import Path
from mathutils import Vector
from walk import FRAMES,local
root=Path(__file__).resolve().parent
os.chdir(root)
b.ops.wm.open_mainfile(filepath=str(root/'world'/sys.argv[1]))
s=b.context.scene
dg=b.context.evaluated_depsgraph_get()
cam=s.camera
record={}
for curve in cam.animation_data.action.fcurves:
    record[curve.data_path,curve.array_index]=np.array([curve.evaluate(j+1) for j in range(FRAMES)])
coords=np.vstack([record['location',j] for j in range(3)]).T
rot=np.vstack([record['rotation_euler',j] for j in range(3)]).T
speed=np.linalg.norm(np.diff(coords,axis=0),axis=1)*24
accel=np.linalg.norm(np.diff(coords,axis=0,n=2),axis=1)*576
ang=np.degrees(np.linalg.norm(np.diff(rot,axis=0),axis=1)*24)
print('Path m / m/s / m/s² / deg/s',speed.sum()/24,np.percentile(speed,[0,50,95,100]),np.percentile(accel,[50,95,100]),np.percentile(ang,[50,95,100]),flush=True)
dist=[]
blame=collections.Counter()
gaps=[]
def ray(p,d):
    hit,where,n,face,ob,m=s.ray_cast(dg,Vector(p),d,distance=3.2)
    if not hit:return 3.2,'air'
    return (where-Vector(p)).length,ob.name
for n,xyz in enumerate(coords):
    head,op=ray(xyz,(0,0,1))
    feet,under=ray(xyz,(0,0,-1))
    nearest=(3.2,'air')
    for k in range(12):
        a=k*np.pi/6
        for z in (-.94,-.49,.0,.16):
            dx,dy=np.cos(a),np.sin(a)
            length,ob=ray(xyz+(0,0,z),(dx,dy,0))
            if length<nearest[0]:nearest=length,ob
    dist.append((feet,head,*nearest[:1]))
    if head<.28 or feet<1.38 or feet>1.79 or nearest[0]<.272:
        gaps.append([n+1,[round(float(f),2) for f in local(*xyz)],(round(feet,3),under),(round(head,3),op),nearest])
        blame[op if head<.28 else under if feet<1.38 or feet>1.79 else nearest[1]]+=1
ds=np.array(dist)
print('Minimum and maximum eye height / overhead / radial free distance',ds.min(axis=0),ds.max(axis=0),'issues',len(gaps),blame,flush=True)
for t in range(0,60,5):
    slice0=ds[t*24:(t+5)*24]
    print(t,np.round([*slice0.min(axis=0),slice0[:,0].max(),np.max(speed[t*24:(t+5)*24]),np.max(ang[t*24:(t+5)*24])],3))
print(gaps[:2],gaps[-2:])
Path('audit/path_issues.json').write_text(json.dumps(gaps))
np.savetxt('audit/body.csv',np.column_stack([coords,rot,ds]),header='X,Y,Z,Rx,Ry,Rz,feet,head,radial',delimiter=',',comments='')
