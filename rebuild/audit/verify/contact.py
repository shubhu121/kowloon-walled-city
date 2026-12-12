from geo import *
from mathutils.bvhtree import BVHTree
def tree(ob,a):
 return BVHTree.FromPolygons(a,[p.vertices[:] for p in ob.data.polygons])
statics={}
for parent,ob,m in allobj():
 if parent.startswith(('KWC_Radio','KWC_Noodles','KWC_Produce')) and ob.name.startswith(('櫃台','元件','舊收','熟食','煮食','調味','新鮮','木架','磅秤','裝配台')):
    a=vert(ob,m)
    statics[ob.name]=(parent,tree(ob,a))
def inspect(f,name):
 s.frame_set(f)
 cam=w.local(*s.camera.matrix_world.translation)
 om=s.camera.matrix_world.to_3x3()
 for parent,ob,m in allobj():
    if not ob.name.startswith(name+' · '):continue
    k=ob.name.split(' · ')[1]
    if k in ('Eyebrows','Eyelashes','Eyes','Teeth','Hair','fine groom'):continue
    a=vert(ob,m)
    if name=='Ming':
        if k=='Shoes' and f!=1120:continue
        g=a[(a[:,2]>.50)&(a[:,2]<1.85)]
        if len(g)>0:
            d=np.linalg.norm(g[:,:2]-cam[:2],axis=1);p=g[d.argmin()]
            print(f,k,br(cam),br(p),'min',round(d.min(),4),'real lens',round(np.linalg.norm(g-cam,axis=1).min(),4),'leftmost',round(g[:,0].min(),3))
        else:
            loc=a[a[:,2].argmin()];print('sole',br(loc),ray(loc[0],loc[1],loc[2]-.0001))
        continue
    t=tree(ob,a)
    for obj,(shop,st) in statics.items():
        if shop not in parent:continue
        pairs=t.overlap(st)
        if not pairs:continue
        indices=np.unique([v for i,j in pairs for v in ob.data.polygons[i].vertices])
        q=a[indices]
        print(f,name,k,obj,'hits',len(pairs),'from',br(q.min(0)),'to',br(q.max(0)))
    if k not in ('Clothes','Shoes'):
        if k=='Skin':
            a=a[(a[:,2]>.78)&(a[:,2]<1.126)&(np.abs(a[:,0])<1.825)]
        if not len(a):continue
        v0=np.linalg.inv(np.array(om))@w.R
        counts=collections.Counter()
        for p in a[::max(1,len(a)//80)]:
            d=p-cam
            u=v0@d
            if abs(u[0])>-.8*u[2] or abs(u[1])>-.45*u[2]:counts['offscreen']+=1;continue
            hit,where,_=ray(*cam,d/np.linalg.norm(d),np.linalg.norm(d)+.01)
            counts[hit]+=1
        print(f,name,k,br(a.min(0)),br(a.max(0)),counts)
for f,n in [(836,'Chau'),(868,'Chau'),(889,'Chau'),(988,'Wai'),(1002,'Wai'),(1014,'Wai'),(1105,'Yan'),(1133,'Yan'),(1152,'Yan')]:
 inspect(f,n)
for f in range(1110,1133):inspect(f,'Ming')
