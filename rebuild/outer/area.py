from pathlib import Path
import sys,os
root=Path(__file__).parent.resolve()
sys.path.insert(0,str(root/'base'))
from walk import world,local
from precinct import *
import blocks as B,precinct as P
from shapely import box,unary_union,constrained_delaunay_triangles
import shapely.affinity as A
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from circulation import plan,place,frame

mask=unary_union([box(-11.64,-19.45,-1.92,-7.10),box(-11.64,-8.95,5.96,1.3),box(-6.4,.9,6.35,14.74)])
def transform(p):
    return A.rotate(A.translate(p,world(0,0,0)[0],world(0,0,0)[1]),-12,origin=tuple(world(0,0,0)[:2]))
cut=transform(mask)
def tolocal(p):return A.translate(A.rotate(A.translate(p,-6,6),12,origin=(0,0)),4.58,39.48)
def grid(k):
    if k in (6,7,8):return 'Green'
    return 'Glass'
def panel(g,k,x,y,z,w,h):
    if type(k)!=int:return g.quad(k,(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2),w,h)
    if 32<=k<56:
        return g.quad(k,(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2),w,h)
    if k in (28,29,30,31,56,57,58,59):
        g.box('Jade' if k%2 else 'Iron',x,y,z,w,.04,h)
        for n in range(11):
            if n%2==0:g.box('Pipe',x,y-.043,z-h*.48+n*h*.093,w,.031,.025)
        return
    g.box(grid(k),x,y,z,w,.038,h)
    g.box('Pipe',x,y-.027,z+h*.19,w,.043,.035)
    for xx in (-w*.46,0,w*.46):
        g.box('Green' if k%2 else 'Iron',x+xx,y-.025,z,.04,.042,h)
Mesh.card=panel
oldquad=Mesh.quad
def plain(g,k,*args,**kwargs):
    if type(k)==int and not 32<=k<56:k='Glass'
    return oldquad(g,k,*args,**kwargs)
Mesh.quad=plain

def plates(poly):
    def middle(a,b):return ((a[0]+b[0])/2,(a[1]+b[1])/2)
    faces=[]
    sides=[]
    triangles=[list(orient(t).exterior.coords)[:3] for t in constrained_delaunay_triangles(poly).geoms]
    owners={}
    for i,t in enumerate(triangles):
        for a,b in zip(t,t[1:]+t[:1]):
            owners[a,b]=i
    divided=set()
    seen=set()
    def split(i,parent):
        seen.add(i)
        t=triangles[i]
        for a,b in zip(t,t[1:]+t[:1]):
            n=owners.get((b,a))
            if n is not None and n not in seen:split(n,(a,b))
        if sum((p,q) in divided for p,q in zip(t,t[1:]+t[:1]))%2==0:
            divided.add(parent)
            divided.add(parent[::-1])
    for edge,i in owners.items():
        if edge[::-1] not in owners and i not in seen:split(i,edge)
    for t in triangles:
        ring=[]
        for a,b in zip(t,t[1:]+t[:1]):
            ring.append(a)
            if (a,b) in divided:ring.append(middle(a,b))
            if (b,a) not in owners:
                if (a,b) in divided:sides.extend([(a,middle(a,b)),(middle(a,b),b)])
                else:sides.append((a,b))
        if len(ring)==4:faces.append(ring)
        else:
            assert len(ring)==6
            centre=tuple(sum(p[i] for p in t)/3 for i in (0,1))
            for i in (0,2,4):faces.append([ring[i-1],ring[i],ring[i+1],centre])
    return faces,sides

def cover(g,profile,z,mat):
    faces,sides=profile
    indices={}
    def vertex(p,h):
        key=(p,h)
        if key not in indices:
            indices[key]=len(g.v)//3
            g.v.extend((*p,h))
        return indices[key]
    for ring in faces:
        for pts,k,h in [(ring,mat,z),(ring[::-1],'Chalk',z-.11)]:
            g.f.extend(vertex(p,h) for p in pts)
            g.t.extend(v/scale[k] for p in pts for v in p)
            g.mm.append(g.slot(k))
    for a,b in sides:
        g.f.extend((vertex(a,z-.11),vertex(b,z-.11),vertex(b,z),vertex(a,z)))
        g.t.extend(uv(m.dist(a,b)/scale['Kurb'],.11/scale['Kurb']))
        g.mm.append(g.slot('Kurb'))

def level(s,n):return 0 if n==0 else 3.2+(n-1)*s.h

def walls_with_openings(s,g):
    for j,(a,b) in enumerate(s.boundary):
        L=g.side(a,b)
        thickness=.058 if s.id in ('K276','K292') else .095
        def fill(x1,x2,z1,z2):
            if x2-x1>1e-5 and z2-z1>1e-5:
                g.box(s.wall,(x1+x2)/2,thickness*.5,(z1+z2)/2,x2-x1,thickness,z2-z1)
        for lo,hi,holes in ((0,3.2,[]),(3.2,s.H,list(s.windows[j]))):
            for x,levels in s.passages[j]:
                for n in levels:
                    z=level(s,n)
                    if lo<=z<hi:
                        holes.append((x,1.04,z,z+2.14))
                        if n==0 and s.door==(j,x):
                            g.box('Iron',x,.018,2.14,1.18,.12,.084)
                        else:
                            g.box('Iron',x,.041,z+2.14,1.13,.123,.065)
                        for side in (-1,1):
                            g.box('Green',x+side*.507,.044,z+1.065,.04,.117,2.13)
            left=0
            last=None
            for x,w,base,top in sorted(holes):
                if (x,w)!=last:
                    if last:fill(l,r,ceiling,hi)
                    l=x-w/2;r=x+w/2
                    assert l>=left-1e-6 and r<=L,(s.id,l,r,left,L)
                    fill(left,l,lo,hi)
                    left=r
                    ceiling=lo
                    last=(x,w)
                fill(l,r,ceiling,base)
                ceiling=top
            if last:fill(l,r,ceiling,hi)
            fill(left,L,lo,hi)
        stats['Recessed openings']+=len(s.windows[j])

def crossings(s,g):
    for u,x,v,y,levels,dest in s.links:
        for n in levels:
            z=level(s,n)
            deck=orient(Polygon([u.at(x-.585,.01,0)[:2],u.at(x+.585,.01,0)[:2],
                                 v.at(y-.585,.01,0)[:2],v.at(y+.585,.01,0)[:2]]))
            assert deck.is_valid and deck.intersection(cut).area<1e-6
            cover(g,plates(deck),z if n else .024,'Kurb')
            for sign in (-1,1):
                length=g.side(u.at(x+sign*.557,0,0)[:2],v.at(y-sign*.557,0,0)[:2])
                if n:
                    g.box('Wall',length/2,0,z+.368,length,.059,.745)
                    g.box('Iron',length/2,0,z+.961,length,.054,.055)
                    for f in (.09,.91):
                        g.box('Iron',length*f,0,z+.841,.042,.042,.24)
                else:g.box('Wall',length/2,0,1.12,length,.075,2.24)
            stats['Upper links' if n else 'Linked lobbies']+=1

def loft(s,g):
    f=frame(s,0)
    if s.id=='K322':
        start=f.at(5.7,.84,0)
        angle=f.a+pi
    else:
        start=f.at(1.42,1.15,0)
        angle=f.a+pi/2
    g.frame(*start[:2],angle)
    slot=place(g,box(0,-.48,3.5,.48))
    assert s.p.contains(slot.buffer(.13))
    z=s.H-s.h
    for i in range(14):
        g.box('Kurb',.25*(i+.5),0,z+s.h*(i+1)/14-.115,.25,.96,.23)
    for side in (-1,1):
        g.rod('Red',(0,side*.45,z+.91),(3.5,side*.45,s.H+.91),.045)
        for i in (0,4,9,13):
            g.box('Iron',.25*(i+.5),side*.45,z+s.h*(i+1)/14+.426,.048,.048,.86)
        g.box('Wall',1.75,side*.51,s.H+.48,3.54,.064,.96)
    g.box('Wall',-.03,0,s.H+.48,.06,1.08,.96)
    stats['Roof flights']+=1
    return slot

def shell(s):
    g=Mesh()
    core=s.core
    profile=s.p
    if core:
        x,y,angle,w=core
        g.frame(x,y,angle)
        port=place(g,box(-1.036*w,-.91*w,1.89*w,.91*w))
        profile=profile.difference(port)
        for n in range(s.f):
            floor=level(s,n)
            hh=3.2 if n==0 else s.h
            for j in range(2):
                sign=(-1)**j
                for l in range(8):
                    g.box('Kurb',sign*(l-3.5)*.259*w,sign*.455*w,floor+(8*j+l+1)*hh/16-.115,.259*w,.91*w,.23)
                g.rod('Red',(-sign*.9065*w,sign*.026,floor+.87+hh*(8*j+1)/16),(sign*.9065*w,sign*.026,floor+.87+hh*(j+1)*.5),.039)
                for l in (0,3,7):
                    g.box('Iron',sign*(l-3.5)*.259*w,sign*.026,floor+(8*j+l+1)*hh/16+.435,.038,.038,.87)
            g.box('Kurb',1.463*w,0,floor+hh*.5-.065,.854*w,1.82*w,.13)
        for side in [-1,1]:
            g.box('Wall',.427*w,.94*w*side,s.H*.5,2.926*w,.06*w,s.H)
        g.box('Wall',1.92*w,0,s.H*.5,.06*w,1.94*w,s.H)
        g.frame()
        stats['Stair cores']+=1
        stats['Served floors']+=s.f
    regular=plates(profile)
    for n in range(1,s.f+1):
        section=regular
        if n==s.f and s.donor and s.f>s.donor.f:
            section=plates(profile.difference(loft(s,g)))
        cover(g,section,level(s,n),'Kurb' if n<s.f else 'Lane')
    crossings(s,g)
    walls_with_openings(s,g)
    props={'Building':s.id,'Rise':s.h,'Stair':bool(core)}
    if s.donor:props['Stair via']=s.donor.id
    if s.links:props['Passages']='; '.join(f'{k} / levels {ls[0]}–{ls[-1]}' for *_,ls,k in s.links)
    g.bake('Floor plates & service stair / '+s.id,sectors[s.sector][0],s.origin,props)

def prepare():
    setback=cut.buffer(.095,join_style=2)
    for s in structures:
        if s.p.intersects(cut):
            rem=s.p.difference(setback)
            if s.id=='K312':rem=rem.difference(transform(box(5.9,-3.96,8.1,.25)))
            if any(p.geom_type=='Polygon' and p.area>9 for p in getattr(rem,'geoms',[rem])):
                s.p=orient(max((p for p in getattr(rem,'geoms',[rem]) if p.geom_type=='Polygon'),key=lambda p:p.area))
                s.anchor=polylabel(s.p,tolerance=.13)
                s.x=s.anchor.x;s.y=s.anchor.y;s.width=s.anchor.distance(s.p.exterior)*2
                s.origin=s.x,s.y,0
                s.wall='Limewash 04' if s.n%2 else 'Limewash 07'
                s.band='Wall'
            else:
                s.p=Polygon()
    B.tree=STRtree([s.p for s in structures])
    return plan(cut,B.tree)

def surround():
    (root/'world').mkdir(exist_ok=True)
    oldmass=Mesh.mass
    active=prepare()
    Mesh.mass=lambda *a,**k:None
    for s in active:
        B.facade(s)
        shell(s)
        if s.core:
            x,y,ar,w=s.core
            g=Mesh().frame(x,y,ar)
            g.box('Kurb',.34*w,0,s.H+2.16,3.39*w,2.035*w,.125)
            g.box('Wall',1.92*w,0,s.H+1.06,.06*w,1.94*w,2.12)
            for side in [-1,1]:
                g.box('Wall',.427*w,side*.94*w,s.H+1.06,2.926*w,.06*w,2.12)
            g.box('Iron',-1.036*w,.455*w,s.H+.915,.045,.91*w,.052)
            for u in (.024,.87):
                g.box('Iron',-1.036*w,u*w,s.H+.455,.045,.045,.91)
            if s.cistern:B.tank(g,.75,-.21,s.H+2.24,1.19)
            B.yagi(g,.2,.6,s.H+2.21)
            if rand()<.76:B.textiles(g,.2,-.84,s.H+4.35,2.96,6)
            g.bake('Open stairhead / '+s.id,sectors[s.sector][1],s.origin)
    Mesh.mass=oldmass
    B.spanlinks.clear()
    P.person=lambda *a,**k:None
    P.routes=[];P.minor=[]
    P.yamen_quarter()
    P.street()
    for ob in list(rig.objects):
        if ob.type=='LIGHT':bpy.data.objects.remove(ob,do_unlink=True)
    for ob in list(yamen.objects):
        if ob.type=='LIGHT':bpy.data.objects.remove(ob,do_unlink=True)
    for ob in list(services.objects):
        if ob.type=='LIGHT':bpy.data.objects.remove(ob,do_unlink=True)
    print(stats,flush=True)
    sc['Through stair cores']=stats['Stair cores']
    sc['Paired upper landings']=stats['Upper links']
    sc['Lobbies with shared ground access']=stats['Linked lobbies']
    sc['Supplementary roof flights']=stats['Roof flights']
    sc['Scale']='metres'
    sc['Surrounds']='Working contextual envelopes. Stair / floor geometry where measured footprint permits; no claim to surveyed occupancy or all-unit access.'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'world/district.blend'),compress=True)
if __name__=='__main__':surround()
