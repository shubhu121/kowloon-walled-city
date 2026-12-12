import os,sys,bpy,numpy as np,cv2,collections
from pathlib import Path
from shapely import Polygon,Point,box,unary_union
dir=Path(__file__).resolve().parent
root=dir.parent
sys.path.insert(0,str(root/'base'))
import layout
cv2.setNumThreads(2)
bpy.ops.wm.open_mainfile(filepath=str(root/'world/district.blend'))
obs=bpy.data.objects
storeys={o.get('Site ID'):o['Storeys'] for o in obs if o.get('Site ID')}
print('Buildings',len(storeys),'storeys',collections.Counter(storeys.values()),'height',np.percentile([o.dimensions.z for o in obs if o.get('Building')],[0,50,100]),'site',layout.site.area,layout.site.bounds)
S=36
offset=np.array([116.,84.])
shape=(168*S,232*S)
def pix(xy):
    return np.round((xy*np.array([1,-1])+offset)*S).astype(np.int32)
def value(img,xy):
    ij=pix(xy)
    return img[ij[...,1],ij[...,0]]
def verts(o):
    m=o.data
    v=np.empty((len(m.vertices),3),np.float32)
    m.vertices.foreach_get('co',v.ravel())
    v+=np.asarray(o.location)
    ids=np.empty(len(m.loops),np.int32)
    m.loops.foreach_get('vertex_index',ids)
    return v[ids.reshape(-1,4)]
field=np.full(shape,255,np.uint8)
stairs={};doors={};sides={};walls={};intersections=[]
for o in obs:
    if o.type!='MESH':continue
    v=verts(o)
    mask=(v[:,:,2].min(axis=1)<1.82)&(v[:,:,2].max(axis=1)>.14)
    polys=pix(v[mask,:,:2])
    for q in polys:cv2.fillConvexPoly(field,q,0)
    if o.get('Building'):
        n=o['Building']
        iron=[p.index for p in o.data.polygons if abs(p.center.z-2.182)<1e-3 and p.normal.z>.99]
        if len(iron)==1:
            p=v[iron[0],:,:2]
            d=p[1]-p[0];d=d/np.linalg.norm(d)
            doors[n]=p.mean(axis=0);sides[n]=np.array([d[1],-d[0]])
        else:print('door issue',n,len(iron))
        walls[n]=[Polygon(v[p.index,:,:2]) for p in o.data.polygons if p.normal.z<-.99 and p.center.z<.01 and o.data.materials[p.material_index].name.startswith('Limewash')]
        if o.get('Stair'):
            f=v[1,:,:2];d=f[1]-f[0];d=d/np.linalg.norm(d)
            stairs[n]=f.mean(axis=0)-d*.485
    if o.name.startswith(('Annex','Yamen')):
        for p in o.data.polygons:
            if p.normal.z<-.99 and p.center.z<.01 and p.area>10:
                intersections.append((o.name[:6],p.index,Polygon(v[p.index,:,:2])))
print('wall annex intersections',[(k,i,n,round(sum(w.intersection(q).area for w in ww),2)) for k,i,q in intersections for n,ww in walls.items() if any(w.intersects(q) for w in ww)])
print('stairs',len(stairs),'doors',len(doors),'no stair',sorted(set(storeys)-set(stairs)))
print('annexes',[(k,i,round(q.area,1)) for k,i,q in intersections])
print('yamen intrusions',[(k,i,l,j,round(q.intersection(w).area,3)) for k,i,q in intersections for l,j,w in intersections if j>i and q.intersects(w)])
dist=cv2.distanceTransform(field,cv2.DIST_L2,5)/S
for radius in [.21,.255,.30]:
    img=(dist>=radius).astype(np.uint8)
    cv2.floodFill(img,None,(10,10),2)
    missing=[k for k,p in stairs.items() if value(img,p)!=2]
    bad=[k for k,p in doors.items() if value(img,p)!=2]
    out=[k for k,p in doors.items() if value(img,p+sides[k]*.36)!=2]
    print('radius',radius,'missing doors',len(bad),bad,'missing outward',len(out),out,'missing first treads',len(missing),missing)
    for n in missing:
        if radius==.255:print(n,'stairs',np.round(stairs[n],2),'door',np.round(doors[n],2),'nearest obstacle door, outside,stair',np.round([value(dist,p) for p in (doors[n],doors[n]+sides[n]*.36,stairs[n])],3))
    if radius==.255:
        import csv
        with (dir/'access.csv').open('w') as f:
            c=csv.writer(f)
            c.writerow(('building','storeys','door_x','door_y','door_ok','stair_ground_approach'))
            for n in sorted(doors):
                if n in missing or n in bad or n not in stairs:
                    c.writerow((n,storeys[n],*np.round(doors[n],3),n not in bad,'no stairs' if n not in stairs else 'unreachable' if n in missing else 'OK'))
        a=np.deg2rad(-12)
        print('Yamen centers, reachable=2',[(y,value(img,np.array([6-np.sin(a)*y,-6+np.cos(a)*y]))) for y in [-14,1,14]])
        for i,l in enumerate(layout.routes+layout.minor):
            samples=np.array([l.interpolate(float(d)).coords[0] for d in np.arange(0,l.length,.1)])
            m=value(img,samples)!=2
            if m.sum()>0:print('routes',i,'blocked m',round(.1*m.sum(),1),'location',np.round(samples[m][0],2),np.round(samples[m][-1],2),'minimum radius',value(dist,samples).min())
        cv2.imwrite(str(dir/'plan.png'),cv2.resize(np.where(img==2,90,field).astype(np.uint8),(2320,1680),interpolation=cv2.INTER_AREA))
print('first few doors',[(k,p,sides[k]) for k,p in list(doors.items())[:3]])
print('camera, lights,world',bpy.context.scene.camera,len(bpy.data.lights),bpy.context.scene.world)
