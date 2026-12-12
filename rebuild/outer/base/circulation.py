from collections import defaultdict
from shapely import box,Point,Polygon,LineString,get_parts
from shapely.affinity import affine_transform
from blocks import Mesh,structures,edges,sight
from math import pi,cos,sin

upper=[
    (113,2,5.4,83,2),
    (155,1,10,159,None),
    (193,0,1.65,190,0),
    (255,2,3.0,256,2),
    (279,0,1.2,276,5),
    (291,1,1.68,296,1),
    (292,1,7.9,295,0),
    (293,0,1.42,292,2),
    (312,5,2.15,311,0),
    (322,0,6.88,323,1),
    (325,3,10.15,324,3),
    (329,2,1.4,256,5),
]
ground=[
    (63,3,3.9,61,0),
    (65,3,4.2,68,0),
    (119,1,1.36,116,1),
    (121,1,2.2,117,1),
    (122,2,4.7,123,1),
    (177,3,1.74,178,1),
]

def frame(s,j):
    g=Mesh()
    g.L=g.side(*s.boundary[j])
    return g

def place(g,shape):
    return affine_transform(shape,[g.c,-g.s,g.s,g.c,g.x,g.y])

def pair(n,j,x,m,i,at_grade):
    s=structures[n-1];t=structures[m-1]
    g=frame(s,j)
    p=Point(g.at(x,0,0)[:2])
    if i is None:i=min(range(len(t.boundary)),key=lambda k:LineString(t.boundary[k]).distance(p))
    lt=LineString(t.boundary[i])
    y=lt.project(p)
    gt=frame(t,i)
    gap=lt.distance(p)
    if min(x,g.L-x,y,gt.L-y)<.6 or gap>2.5 or g.c*gt.c+g.s*gt.s>-.98:
        raise ValueError(('misaligned',n,j,x,m,i,y,g.L,gt.L,gap,g.c*gt.c+g.s*gt.s))
    levels=[0] if at_grade else list(range(1,min(s.f,t.f)+1))
    if not at_grade:
        s.h=t.h
        s.H=3.2+(s.f-1)*s.h
        s.donor=t
    else:s.door=(j,x)
    s.passages[j].append((x,levels))
    t.passages[i].append((y,levels))
    s.links.append((g,x,gt,y,levels,t.id))

def routes(s,cut,tree):
    interior=s.p.buffer(-.375 if s.id in ('K276','K292') else -.448)
    outside=box(-125,-95,125,95).difference(cut)
    fixed=[]
    for j,entries in s.passages.items():
        g=frame(s,j)
        for x,levels in entries:
            fixed.append(Point(g.at(x,.48,0)[:2]))
    options=[]
    if not s.door:
        for j,(a,b) in enumerate(s.boundary):
            if s.id=='K292' and j!=0:continue
            g=frame(s,j)
            if g.L<1.27:continue
            slots=max(2,int(g.L/.38))
            for r in range(slots+1):
                x=.635+(g.L-1.27)*r/slots
                if any(abs(x-x0)<1.24 and 0 in levels for x0,levels in s.passages[j]):continue
                approach=Point(g.at(x,.48,0)[:2])
                if not interior.covers(approach):continue
                probe=place(g,box(-.38+x,-.89,.38+x,-.015))
                if not outside.contains(probe) or len(tree.query(probe,predicate='intersects')):continue
                d,_=sight(s,g,x)
                score=min(d,3)*min(g.L,10)-abs(x-g.L/2)*.8
                options.append((score,j,x,approach))
    options.sort(reverse=True)
    def door_for(foot,access):
        spaces=interior.difference(foot.buffer(.335)) if foot is not None else interior
        for p in get_parts(spaces):
            if not all(p.covers(q) for q in fixed+access):continue
            if s.door:return s.door
            for _,j,x,q in options:
                if p.covers(q):return (j,x)
    if s.donor:
        s.door=door_for(None,[]) or (options[0][1:3] if options else None)
    else:
        anchors=[(s.x,s.y)]
        for ang in [s.angle,s.angle+pi/2]:
            for r in [.4,-.4,.82,-.82,1.25,-1.25]:
                anchors.append((s.x+r*cos(ang),s.y+r*sin(ang)))
        for x,y in anchors:
            for a in (s.angle,s.angle+pi/2,s.angle+.28,s.angle-.28):
                for w in (1,.89):
                    for angle in (a,a+pi):
                        g=Mesh().frame(x,y,angle)
                        if not s.p.contains(place(g,box(-1.89*w,-.982*w,1.951*w,.982*w))):continue
                        stair=place(g,box(-1.041*w,-.974*w,1.948*w,.974*w))
                        access=[Point(g.at(-1.45*w,side*.455*w,0)[:2]) for side in (-1,1)]
                        door=door_for(stair,access)
                        if door:
                            s.core=(x,y,angle,w)
                            s.door=door
                            break
                    if s.core:break
                if s.core:break
            if s.core:break
    if not s.door or not (s.core or s.donor):
        raise ValueError(('no plan',s.id,len(options),fixed,s.door))
    j,x=s.door
    if not any(0 in ls and abs(x-x0)<.01 for x0,ls in s.passages[j]):s.passages[j].append((x,[0]))

def plan(cut,tree):
    active=[s for s in structures if not s.p.is_empty]
    for s in active:
        s.boundary=edges(s.p)
        s.passages=defaultdict(list)
        s.windows=defaultdict(list)
        s.links=[]
        s.door=s.donor=s.core=None
        s.reserved=cut if s.p.distance(cut)<3 else None
    for item in upper:pair(*item,False)
    for item in ground:pair(*item,True)
    for s in active:routes(s,cut,tree)
    return active
