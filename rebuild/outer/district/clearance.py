import sys,collections
from pathlib import Path
import bpy,cv2,numpy as np,shapely
from mathutils.bvhtree import BVHTree

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
import area
from walk import R,off

lots=area.prepare()
bpy.ops.wm.open_mainfile(filepath=str(root/'world/district.blend'))
deps=bpy.context.evaluated_depsgraph_get()
obs=[o for o in bpy.data.objects if o.type=='MESH']
shells={o.get('Building'):o for o in obs if o.get('Building')}
roofs={o.name.split(' / ')[-1]:o for o in obs if o.name.startswith('Open stairhead / ')}
facades={o.get('Site ID'):o for o in obs if o.get('Site ID')}
cv2.setNumThreads(2)

def vertices(o):
    v=np.empty((len(o.data.vertices),3),np.float32)
    o.data.vertices.foreach_get('co',v.ravel())
    return v+np.array(o.location,dtype=np.float32)

def quads(o):
    idx=np.empty(len(o.data.loops),np.int32)
    o.data.loops.foreach_get('vertex_index',idx)
    return vertices(o)[idx.reshape(-1,4)]

def survey(s):
    o=shells[s.id]
    shell=BVHTree.FromObject(o,deps)
    roof=BVHTree.FromObject(roofs[s.id],deps)
    slab=quads(o)[1]
    xaxis=slab[1,:2]-slab[0,:2]
    w=np.linalg.norm(xaxis)/.259
    xaxis=xaxis/(.259*w)
    yaxis=np.array([-xaxis[1],xaxis[0]])
    a=slab[:,:2].mean(axis=0)+w*(.9065*xaxis-.455*yaxis)
    pos=o.location
    def point(u,v,z):
        p=a+w*(u*xaxis+v*yaxis)
        return (float(p[0]-pos.x),float(p[1]-pos.y),z+.015)
    def ray(u,v,z,kind):
        p=point(u,v,z)
        floor=shell.ray_cast(p,(0,0,-1),.03)[3]
        if floor is None or abs(floor-.015)>.001:bad.append((s.id,kind,'floor',u,v,z))
        heights=[t.ray_cast(p,(0,0,1),5)[3] for t in (shell,roof)]
        h=min([x+.015 for x in heights if x is not None]+[5.0])
        head[kind].append(h)
        if h<2.0:bad.append((s.id,kind,'ceiling',u,v,z,h))
    for n in range(facades[s.id]['Storeys']):
        base=0 if not n else 3.2+(n-1)*o['Rise']
        h=o['Rise'] if n else 3.2
        for side in (-.54,0,.54):ray(1.463,side,base+h*.5,'turns')
        for i in range(16):
            sign=1 if i<8 else -1
            ray(sign*(i%8-3.5)*.259,sign*.455,base+h*(i+1)/16,'treads')
        for side in (-.455,.455):ray(-1.42,side,base+h,'floor landings')
    return a-w*1.42*xaxis-w*.455*yaxis

head=collections.defaultdict(list)
bad=[]
arrivals={s.id:survey(s) for s in lots if shells[s.id]['Stair']}
print('Saved mesh: cores',len(arrivals),'vertical probes (count, minimum headroom m)',[(k,len(h),round(min(h),4)) for k,h in head.items()],'failures',len(bad),bad[:12],flush=True)

def slabs():
    open_edges=wrong=soffits=0
    for o in shells.values():
        me=o.data
        indices=np.empty(len(me.loops),np.int32)
        me.loops.foreach_get('edge_index',indices)
        count=np.bincount(indices)
        mats=np.empty(len(me.polygons),np.int32)
        me.polygons.foreach_get('material_index',mats)
        solid=np.isin(mats,[m for m,k in enumerate(me.materials) if k.name in ('Chalk','Kurb','Lane')])
        open_edges+=np.count_nonzero(count[indices.reshape(-1,4)[solid]]!=2)
        normals=np.empty((len(me.polygons),3),np.float32)
        me.polygons.foreach_get('normal',normals.ravel())
        underside=mats==me.materials.find('Chalk')
        wrong+=np.count_nonzero(normals[underside,2]>-.999)
        soffits+=int(underside.sum())
    print('Soffit faces',soffits,'wrong-facing',wrong,'unpaired concrete edges',open_edges,flush=True)

slabs()

def intrusion():
    res={}
    zone=area.mask
    shapely.prepare(zone)
    x1,y1,x2,y2=zone.bounds
    for o in obs:
        pos=(quads(o)-off)@R
        lo=pos.min(axis=1);hi=pos.max(axis=1)
        m=(hi[:,2]>.01)&(hi[:,0]>=x1)&(hi[:,1]>=y1)&(lo[:,0]<=x2)&(lo[:,1]<=y2)
        if not m.any():continue
        hit=shapely.intersects(zone,shapely.convex_hull(shapely.multipoints(pos[m,:,:2])))
        if hit.any():res[o.name]=int(hit.sum())
    print('Reserved area intersecting faces above grade',res,flush=True)

intrusion()

def loft(s):
    o=shells[s.id]
    q=quads(o)
    a=np.linalg.norm(q[:,1]-q[:,0],axis=1)
    b=np.linalg.norm(q[:,2]-q[:,1],axis=1)
    faces=q[(abs(a-.25)<.001)&(abs(b-.96)<.001)]
    assert len(faces)==14,s.id
    line=faces.mean(axis=1)
    direction=(line[-1]-line[0])[:2]/3.25
    shell=BVHTree.FromObject(o,deps)
    for p in line:
        ray=shell.ray_cast(p-np.array(o.location)+[0,0,.015],(0,0,1),2)[3]
        assert ray is None,(s.id,p,ray)
    p=line[-1].copy()
    p[:2]+=.55*direction
    distance=shell.ray_cast(p-np.array(o.location)+[0,0,.02],(0,0,-1),.03)[3]
    assert distance is not None,(s.id,'roof landing')
    return line[0,:2]-.57*direction

lofts={s.id:loft(s) for s in lots if s.donor and s.f>s.donor.f}
print('Supplementary roof flights: treads and top landings clear',list(lofts),flush=True)

def bridge(s):
    root=s.donor
    while root.donor:root=root.donor
    group=[s,root] if root==s.donor else [s,s.donor,root]
    pts=np.array([p for b in group for p in b.p.exterior.coords])
    low=pts.min(axis=0)-1.25
    high=pts.max(axis=0)+1.25
    S=60
    size=np.ceil((high-low)*S).astype(int)
    def pix(xy):return np.rint((xy-low)*S).astype(np.int32)
    vicinity=[]
    for t in lots:
        if not t.p.intersects(shapely.box(*(low-3),*(high+3))):continue
        for d in [shells,roofs,facades]:
            if t.id in d:vicinity.append(quads(d[t.id]))
    v=np.concatenate(vicinity)
    bot=v.min(axis=1)
    top=v.max(axis=1)
    idx=np.all((bot[:,:2]<high)&(top[:,:2]>low),axis=1)
    v=v[idx]
    bot=bot[idx,2]
    top=top[idx,2]
    u,x,vv,y,levels,target=s.links[0]
    probes=[u.at(x,l,0)[:2] for l in (.43,0)]
    probes+=[vv.at(y,l,0)[:2] for l in (0,.43)]
    probes.append(arrivals[root.id])
    for n in levels:
        z=area.level(s,n)
        field=np.zeros(size[::-1],np.uint8)
        support=(abs(top-z)<.01)&(abs(bot-z)<.01)
        for q in pix(v[support,:,:2]):cv2.fillConvexPoly(field,q,255)
        obstacle=(bot<z+1.98)&(top>z+.12)
        for q in pix(v[obstacle,:,:2]):cv2.fillConvexPoly(field,q,0)
        dist=cv2.distanceTransform(field,cv2.DIST_L2,5)/S
        sample=pix(([lofts[s.id]] if s.id in lofts and n==levels[-1] else [])+probes)
        for radius in (.255,.3):
            img=(dist>=radius).astype(np.uint8)
            if img[tuple(sample[-1,::-1])]:cv2.floodFill(img,None,tuple(sample[-1]),2)
            ok=np.all(img[sample[:,1],sample[:,0]]==2)
            if not ok:
                if not failures[(s.id,radius)]:
                    print('Crossing',s.id,'n',n,'station clearances',np.round(dist[sample[:,1],sample[:,0]],3),flush=True)
                    cv2.imwrite(str(rootdir/(s.id+'.png')),np.where(img==2,91,field).astype('uint8')[::-1])
                failures[(s.id,radius)].append(n)
            totals[radius]+=1

rootdir=root.parent
totals=collections.Counter()
failures=collections.defaultdict(list)
for s in lots:
    if s.donor:bridge(s)
print('Walkable upper links tested:',dict(totals),'unreachable',dict(failures))
