import time
from studio import *
from layout import lots,blocks,site,court,edges,long_axis,rotate,LineString,Point,Polygon
from shapely import STRtree
from shapely.ops import polylabel

t0=time.time()
sectors={}
structures=[]
galleries=Mesh()
streetlines=Mesh()
spanlinks=[]
toplinks=[]
def district(p):
    a='West' if p.x< -28 else 'East' if p.x>30 else 'Centre'
    b='North' if p.y>17 else 'South' if p.y< -16 else 'Middle'
    return f'{a}  /  {b}'
class Site:
    def __init__(self,n,i,p):
        self.n=n;self.i=i;self.p=p
        self.anchor=polylabel(p,tolerance=.12)
        self.width=self.anchor.distance(p.exterior)*2
        self.x=self.anchor.x;self.y=self.anchor.y
        self.origin=(self.x,self.y,0)
        self.sector=district(self.anchor)
        self.out=p.distance(site.exterior)<1.3
        self.d=p.distance(court)
        self.wall=pick(walls)
        self.band=pick([self.wall,self.wall,self.wall,'Chalk','Wall','Pipe',pick(walls)])
        self.h=U(2.56,2.79)
        self.f=pick([10,11,11,12,12,12,12,13,13,13,14,14])
        if self.out:self.f=pick([9,10,10,11,11,11,12,12,12,12,12,13,13,14])
        if self.d<8:self.f-=R(1,4)
        if rand()<.065:self.f-=R(2,5)
        self.f=max(self.f,5)
        self.H=3.2+(self.f-1)*self.h
        self.angle=long_axis(self.p)
        if sin(self.angle)<-.25:self.angle+=pi
        self.pipemat=pick(['Pipe','Pipe','Copper','Iron','Chalk','Oxide'])
        self.style=pick([.12,.35,.47,.52,.67,.89])
        self.id='K%03d'%(self.n+1)
        self.name=f'{self.id}   ·   {self.f} storeys   /   B{self.i+1:02d}'
        self.sides=[]
        self.cistern=rand()<.69
        self.shed=rand()<.92
        if self.sector not in sectors:
            sectors[self.sector]=(collection(self.sector,houses),collection(self.sector,roofs))
def at(v,k):
    return (v.x+k[0],v.y+k[1])
for n,(i,p) in enumerate(lots):structures.append(Site(n,i,p))
tree=STRtree([s.p for s in structures])
def sight(s,g,x):
    p=g.at(x,-.01,0)[:2]
    q=g.at(x,-6,0)[:2]
    for_ray=LineString([p,q])
    candidates=tree.query(for_ray,predicate='intersects')
    closest=(6,None)
    for j in candidates:
        if j==s.n:continue
        seg=structures[j].p.intersection(for_ray)
        d=seg.distance(Point(p))
        if d<closest[0]:closest=(d,structures[j])
    return closest
def textiles(g,x,y,z,w,count,dip=.1):
    rag=rng.Random(int(x*1e6)^int((z+y)*1e5))
    g.wire('Cable',(x-w/2,y,z),(x+w/2,y,z),dip,.017,5)
    for j in range(count):
        t=(j+U(.35,.65))/count
        xx=x-w/2+t*w
        zz=z-4*dip*t*(1-t)
        width=min(.49,U(.62,.95)*w/count)
        length=U(.38,1.06)
        k=pick(linen)
        xx-=width/2
        swing=U(-.14,.14)
        v1=U(-.07,.07);v2=U(-.07,.07)
        shirt=rand()<.44
        pants=not shirt and rag.random()<.37
        def pos(t,h):
            theta=2*pi*(t*2.3+h*.1)
            u=xx+width*(t+(t-.5)*h*rag.uniform(-.08,.12))+swing*h
            return (u,y+.037*sin(theta)+.051*h,zz-(v1*t+v2*(1-t)+length)*h)
        if shirt:length=min(length,.69)
        top=[pos(i/6,0) for i in range(7)]
        low=[pos(i/6,1) for i in range(7)]
        for j in range(6):
            if pants and j==3:
                a=pos(j/6,.29);b=pos((j+1)/6,.29)
            else:
                a=low[j];b=low[j+1]
            g.quad(k,a,b,top[j+1],top[j])
        if shirt:
            for u in [-1,1]:
                t=(1+u)/2
                g.quad(k,pos(t,.32),pos(t+.19*u,.42),pos(t+.29*u,.15),pos(t,0))
        if rag.random()<.58:
            for t in (.11,.87):
                g.box('Wood',xx+width*t,y,zz,.016,.028,.066)
        stats['Articles of washing']+=1
def foliage(g,x,y,z,size,n=12):
    for i in range(n):
        t=U(0,2*pi);b=U(.3,1)*size
        xx=x+b*.65*cos(t);yy=y+b*.65*sin(t)
        zz=z+b*U(.25,1.2)
        w=b*U(.11,.25)
        g.quad(pick(['Fern','Lichen','Olive','Bottle']),(x,y,z),(xx+w*sin(t),yy-w*cos(t),zz),(xx+b*cos(t)*.35,yy+b*sin(t)*.35,zz-.07),(xx-w*sin(t),yy+w*cos(t),zz))
def shop(g,x,w,outer,openstreet,depth):
    stats['Shop bays']+=1
    tint=pick(['Green','Iron','Wood','Red','Oxide','Jade','Chalk'])
    g.box(tint,x,-.037,1.18,w-.09,.075,2.36)
    g.card(pick([28,29,29,30,31,56,56,57,58,59]),x,-.082,1.13,w-.22,2.18)
    g.box('Kurb',x,-.138,.063,w-.05,.285,.126)
    g.box('Iron',x-w*.5+.06,-.1,1.26,.09,.18,2.52)
    if outer or rand()<.55:
        g.box(tint,x,-.18,2.71,w-.08,.31,.67)
        g.card(R(32,55),x,-.34,2.71,w-.16,.59)
    if openstreet and rand()<.36:
        a=x+w*.42;d=U(1.15,1.87);h=U(3.35,5.4)
        g.box('Iron',a,-d*.5,h,.11,d,.11)
        g.box(tint,a,-d*.5-.12,h-.42,.16,d,.74)
        for f in [-1,1]:
            g.quad(R(32,55),(a+f*.087,-.12-d*(1-f)*.5,h-.75),(a+f*.087,-.12-d*(1+f)*.5,h-.75),(a+f*.087,-.12-d*(1+f)*.5,h-.08),(a+f*.087,-.12-d*(1-f)*.5,h-.08))
    if rand()<.78:
        d=U(.85,1.92) if outer else min(.88,depth*.48)
        z=3.12 if rand()<.62 else 2.46
        k=pick(['Red','Green','Jade','Oxide','Chalk','Mustard']+sheets)
        g.quad(k,(x-w*.5,-d,z-.19),(x+w*.5,-d,z-.19),(x+w*.5,0,z),(x-w*.5,0,z),w,d)
        g.box(k,x,-d,z-.24,w,.04,.12)
        if outer or rand()<.54:
            g.box(pick(['Fluorescent','Amber','Fluorescent']),x,-.26,z-.16,min(w-.25,1.08),.06,.078)
            if rand()<.22:bulb('Shophouse lamp',g.at(x,-.48,z-.38),U(17,53),pick([(.76,1,.86),(1,.66,.29)]))
    if outer and rand()<.55:
        for j in range(R(1,5)):
            xx=x+U(-w*.37,w*.37);yy=U(-.58,-.37);h=U(.25,1)
            g.box(pick(['Wood','Jade','Green','Iron','Red','Wall']),xx,yy,h*.5,U(.25,.57),.35,h)
def window(g,x,z,width,s,outer,see,alone):
    stats['Windows']+=1
    w=width;h=U(1.28,1.55)
    f=rand()
    if f<.045:
        g.card(pick(['Cold window','Warm window','Warm window']),x,-.026,z,w,h)
        g.card('Iron',x,-.04,z,.056,h)
        g.card('Iron',x,-.041,z+h*.18,w,.049)
    else:g.card(pick([0,1,1,2,3,3,4,5,5,6,7,8,9,10,11]),x,-.036,z,w,h)
    if alone:return h
    if outer or rand()<.61:
        g.box(s.band,x,-.095,z-h*.5-.05,w+.14,.21,.104)
    if rand()<.57:
        d=U(.19,.57)
        g.box(pick(sheets+[s.band,s.band]),x,-d/2,z+h*.5+.04,w+.18,d,.065)
    if outer or rand()<.15:
        g.card(s.pipemat,x,-.053,z,.04,h)
        g.card(s.pipemat,x,-.06,z+.28,w,.035)
    if see and rand()<.24:
        a=x+(w/2-.34)*pick([-1,1])
        g.box(pick(['Chalk','Kurb','Wall']),a,-.26,z-.57,.68,.52,.49)
        g.card(60,a,-.53,z-.57,.63,.42)
        stats['AC units']+=1
    if outer and rand()<.12:
        g.box(s.pipemat,x,-.4,z,w*1.2,.045,.055)
        textiles(g,x,-.43,z,w*1.2,R(2,5))
    return h
def balcony(g,x,z,w,d,outer,s,typ):
    stats['Balconies']+=1
    g.box(s.band,x,-d*.5,z,w,d+.04,.145)
    k=pick(['Oxide','Iron','Pipe','Green','Copper'])
    card=pick([12,12,13,13,14,15,16,17,17,18,19])
    h=s.h-.35
    g.card(card,x,-d*.44,z+h*.48,w-.09,h-.1)
    if outer:
        g.card(pick([1,4,6,9,10]),x,-.03,z+1.44,w*.78,1.56)
    typ=typ if rand()>.18 else R(0,3)
    for a in [-1,1]:
        p=x+(w*.5-.052)*a
        if typ==1:
            g.box(s.wall,p,-d*.5,z+h*.53,.1,d,h*1.06)
        else:
            g.box(k,p,-d+.033,z+h*.5,.048,.044,h)
            g.quad(k,(p,-d,z+.84),(p,0,z+.84),(p,0,z+.91),(p,-d,z+.91))
            if outer:
                for i in (1,2,3):
                    g.quad(k,(p,-d*i/4,z),(p,-d*i/4+.03,z),(p,-d*i/4+.03,z+h),(p,-d*i/4,z+h))
    g.box(k,x,-d,z+.96,w,.05,.058)
    if typ in [1,2]:
        g.box(pick([s.wall,s.wall,s.band,'Jade','Wall']),x,-d+.039,z+.445,w,.11,.8)
        if rand()<.6:g.box(k,x,-d,z+1.81,w,.041,.05)
    else:
        count=max(5,round(w/.19))
        top=h if typ==3 else .98
        for j in range(1,count):
            g.card(k,x-w*.5+w*j/count,-d-.006,z+top*.5,.023,top)
        if outer or rand()<.3:
            for i in range(R(1,4)):
                a=x+U(-.35,.35)*w;h0=U(.15,.5)
                g.box(pick(['Red','Jade','Mustard','Wood','Iron','Chalk']),a,-.74*d,z+.075+h0*.5,.22,d*.3,h0)
                if rand()<.22:foliage(g,a,-.73*d,z+.06+h0,.47,7)
    if outer or rand()<.3:g.card(k,x,-d-.009,z+(h+.95)*.5,.046,h-.95)
    if rand()<.77:
        t=pick(sheets) if rand()<.83 else s.band
        depth=d+U(.05,.28)
        g.quad(t,(x-w*.51,-depth,z+h-.07),(x+w*.51,-depth,z+h-.07),
            (x+w*.51,.02,z+h+.11),(x-w*.51,.02,z+h+.11),w,depth)
        g.box(k,x,-depth,z+h-.078,w*1.02,.045,.045)
    if rand()<(.46 if outer else .19):
        pos=-d-.06 if rand()<.72 else -d+.09
        textiles(g,x,pos,z+U(1.76,2.23),w*U(.59,.96),R(2,6))
def facade(s):
    g=Mesh()
    g.mass(s.wall,list(s.p.exterior.coords)[:-1],-.01,s.H+.01,pick(slabs))
    parapet=U(.59,1.02)
    for edge,(p,q) in enumerate(edges(s.p)):
        L=g.side(p,q)
        if L<.05:continue
        H=s.H
        passages=getattr(s,'passages',{}).get(edge,[])
        roofway=sorted(x for x,levels in passages if s.f in levels)
        gate=[x for x,levels in passages if 0 in levels]
        gallery=[x for x,levels in passages if levels[-1]>0]
        reserved=getattr(s,'reserved',None)
        proximity=LineString([p,q]).distance(reserved) if reserved is not None else 100
        coping=pick([s.wall,'Wall','Pipe'])
        narrow=s.id in ('K276','K292') or proximity<.26
        for a,b in zip([0]+[x+.55 for x in roofway],[x-.55 for x in roofway]+[L]):
            if b<=a:continue
            g.box(s.band,(a+b)/2,.03,H-.055,b-a,.066 if narrow else .24,.11)
            g.box(s.wall,(a+b)/2,.03 if narrow else .052,H+.5*parapet,b-a,.062 if narrow else .137,parapet)
            g.box(coping,(a+b)/2,.03 if narrow else .044,H+parapet,b-a,.071 if narrow else .205,.062)
        if L<1.23:continue
        if proximity<.24 and reserved.contains(Point(g.at(L/2,-.11,0)[:2])):continue
        mid,nbr=sight(s,g,L*.5)
        outer=mid>4 and Point(g.at(L*.5,-2.3,0)[:2]).distance(site)>0
        openstreet=outer or mid>3.85
        w0=U(2.45,3.45)
        bays=max(1,round(L/w0))
        step=L/bays
        nw=U(.56,.79)
        height=U(1.44,1.69)
        if openstreet and proximity>.22 and not gallery and rand()<.75:
            for i in range(s.f-1):
                g.box(s.band,L*.5,-.08,3.21+s.h*i,L+.034,.22,.18)
        if mid>.87 and proximity>.22 and not gallery and not gate:
            s.sides.append((p,q,mid))
            pipex=.11
            pipe=pick([s.pipemat,'Pipe','Oxide','Chalk','Iron'])
            g.box(pipe,pipex,-.082,H*.5,.108,.117,H+.06)
            if rand()<.5:
                g.box(s.pipemat,pipex+.089,-.06,H*.5,.047,.06,H)
            if outer or rand()<.39:
                for i in range(s.f):
                    g.box('Iron',pipex,-.09,2.82+i*s.h,.152,.18,.089)
            if nbr and L>2.06 and .95<mid<5.5 and s.n<nbr.n:
                spanlinks.append((s,nbr,p,q,mid))
            if rand()<.42:
                a=g.at(.1,-.19,3.7);b=g.at(L-.1,-.18,U(3,4.15))
                g.wire('Cable',(.11,-.16,3.77),(L-.1,-.15,3.46),U(.12,.49),.04)
            if mid>1.02 and rand()<.43:
                for i in range(R(1,3)):
                    g.box(s.pipemat,L*.5,-.136,2.98+i*.09,L,.062,.06)
        typ=R(0,3)
        for j in range(bays):
            x=step*(j+.5)
            d,near=sight(s,g,x) if bays>1 else (mid,nbr)
            if proximity<2.6:
                footprint=Polygon([g.at(x+u*step,v,0)[:2] for u,v in ((-.56,0),(.56,0),(.56,-2.5),(-.56,-2.5))])
                if footprint.intersects(reserved):continue
            if d>.99 and not any(abs(x-u)<step*.5+.75 for u in gate):
                shop(g,x,step,outer,openstreet,d)
            if any(abs(x-u)<step*.56+.75 for u in gallery):continue
            if d<.51 and near and near.H>=H-.22:continue
            full=d>.96
            cage=rand()<(s.style+.12 if outer else s.style-.04)
            depth=min(U(.77,1.33),d*U(.32,.48))
            width=step*U(.79,.98)
            if full and openstreet and cage and rand()<.48:
                g.box(s.band,x-step*.46,-depth*.45,H*.5+1.6,.133,depth*.85,H-3.2)
            for floor in range(1,s.f):
                z=3.2+s.h*(floor-1)
                if not full and near and z<near.H+.06:continue
                if not full and rand()<.4:continue
                span=min(step-.28,nw*step)
                if full and step>1.6 and rand()<(.87 if cage else .10):
                    balcony(g,x,z+.035,width,depth,openstreet,s,typ)
                    bottom,top=z+.16,z+s.h-.42
                else:
                    h=window(g,x,z+height,span,s,openstreet,full,not full)
                    bottom,top=z+height-h*.5+.025,z+height+h*.5-.025
                if hasattr(s,'windows'):
                    s.windows[edge].append((x,min(span-.06,width-.18),bottom,top))
    o=g.bake(s.name,sectors[s.sector][0],s.origin,{"Storeys":s.f,"Parapet base (m)":round(s.H,2),"Plan area (m²)":round(s.p.area,1),"Cluster":s.i+1,"Site ID":s.id})
    s.ob=o
def yagi(g,x,y,z):
    stats['Television spines']+=1
    k=pick(['Oxide','Iron','Copper','Pipe'])
    h=U(2.2,4.4);l=U(.95,1.9);d=U(.035,.075)
    g.box(k,x,y,z+h*.5,d,d,h)
    g.box(k,x-.07,y,z+h-.15,l,.04,.04)
    count=R(4,8)
    for j in range(count):
        g.box(k,x-.07+l*(j/(count-1)-.5),y,z+h-.13,.028,1.04-j*.051,.026)
    if rand()<.43:
        g.rod(k,(x,y,z+h*.64),(x-.66,y,z+.04),.025)
        g.rod(k,(x,y,z+h*.64),(x+.66,y,z+.04),.025)
        g.rod(k,(x,y,z+h*.64),(x,y+.73,z+.04),.025)
    if rand()<.29:g.box(k,x,y,z+h-.86,.035,1.73,.042)
    return g.at(x,y,z+h*.67)
def tank(g,x,y,z,size):
    stats['Cisterns']+=1
    a=pick(['Oxide','Iron','Pipe'])
    k=pick(['Kurb','Wall','Chalk',sheets[0],sheets[2],'Jade','Pipe'])
    height=U(.46,1.44);h=size*U(.72,1.13)
    for u in [-1,1]:
        for v in [-1,1]:g.box(a,x+u*size*.42,y+v*size*.42,z+height*.5,.073,.074,height)
    z+=height
    g.box(a,x,y,z,size*1.04,size*1.04,.075)
    if rand()<.32:
        g.drum(k if k not in sheets else 'Wall',x,y,z+h*.5,size*.5,h,20)
        for i in (0,.5,1):g.drum(a,x,y,z+i*(h-.05)+.03,size*.506,.038,20)
        g.drum('Iron',x,y,z+h+.04,size*.17,.08,12)
    else:
        g.box(k,x,y,z+h*.5,size,size*.98,h)
        g.box(a,x,y,z+h,size+.035,size+.034,.043)
        g.box(k,x,y,z+h+.024,size-.06,size-.06,.045)
        g.box('Iron',x+.13,y,z+h+.066,.29,.37,.049)
        for i in (-1,1):
            g.box(a,x+i*size*.47,y-size*.5,z+h*.5,.039,.045,h)
        g.box(a,x-size*.5,y,z+h*.5,.042,.04,h)
    g.box(a,x+size*.38,y-size*.55,z+(h-height)*.5,.052,.055,h+height)
    g.box(a,x+size*.38,y-size*.40,z+h,.055,.35,.055)
    g.rod(a,(x-size*.39,y-size*.41,z),(x+size*.39,y-size*.41,z-height),.045)
    g.rod(a,(x+size*.39,y-size*.41,z),(x-size*.39,y-size*.41,z-height),.045)
def shed(g,x,y,z,w,d,h,k):
    stats['Roof rooms']+=1
    g.box(k,x,y,z+h/2,w,d,h)
    k1=pick(sheets)
    g.box('Wood',x,y-d/2-.033,z+h*.47,w-.05,.065,h*.91)
    g.card(pick([22,23,24,25,26]),x,y-d/2-.068,z+h*.47,w-.13,h*.87)
    for side in [-1,1]:
        g.box(pick(['Oxide','Iron']),x+w*.48*side,y-d/2-.07,z+h*.48,.053,.07,h*.98)
        a=x+(w*.5+.009)*side
        g.quad(pick([0,1,3,6,9,10]),(a,y-d*.28,z+.67),(a,y+d*.28,z+.67),(a,y+d*.28,z+h-.23),(a,y-d*.28,z+h-.23))
    front=y-d*.5-.39
    g.box(k1,x,y-.15,z+h+.04,w+.39,d+.48,.095)
    if rand()<.75:
        n=max(1,round(w/.91))
        tw=(w+.41)/n
        for i in range(n):
            a=x-w*.5-.22+i*tw
            end=y+d*.5+.16
            g.quad(k1 if rand()<.7 else pick(sheets),(a,front,z+h+.11),(a+tw,front,z+h+.11),(a+tw,end,z+h+.34),(a,end,z+h+.34),tw,end-front)
        g.box('Oxide',x,front+.13,z+h+.13,w+.42,.055,.045)
    if rand()<.28:
        for i in range(R(1,4)):
            g.box(pick(['Wood','Copper','Pipe']),x+U(-w*.41,w*.41),y,z+h+.4,.079,d+.05,.072)
def roof(s):
    g=Mesh()
    x0=s.x;y0=s.y;H=s.H
    a=s.angle
    g.frame(x0,y0,a)
    c=rotate(s.p,-a,origin=(x0,y0),use_radians=True)
    xl,yl,xr,yr=c.bounds
    W=min((xr-xl)*.9,s.width*2);D=s.width*.87
    w=min(U(2.4,5.2),W*.68);d=min(U(1.72,3.49),D*.62)
    h=U(1.91,2.45)
    x=0;y=D*.125
    def valid(x,y):
        return s.p.contains(Point(g.at(x,y,0)[:2]))
    if s.shed and min(w,d)>1.03:
        for test in [0,.25,-.25,.55,-.55]:
            x=W*.22*test
            if all(valid(x+u*w*.5,y+v*d*.5) for u in (-1,1) for v in (-1,1)):break
        else:x=y=0;w=min(w,s.width*.79);d=min(d,s.width*.6)
        shed(g,x,y,H,w,d,h,pick(walls+sheets*2))
        if s.cistern and rand()<.52:
            tank(g,x,y,H+h+.37,min(w*.68,d*.79,U(1.26,1.8)))
            s.cistern=False
        if s.width>5.2 and valid(-W*.31,D*.12) and rand()<.39:
            shed(g,-W*.32,D*.11,H,1.41,d*.98,h*.88,pick(sheets))
    if s.cistern:
        tx=W*.34;ty=-D*.17
        if not valid(tx,ty):tx=-D*.26;ty=-D*.25
        tank(g,tx,ty,H,min(1.33,D*.31))
    if rand()<.81:
        l=min(W*.68,U(2.12,4.93))
        tx=0;ty=-D*.34
        if valid(l*.5,ty) and valid(-l*.5,ty):
            for xx in (-l*.5,l*.5):g.box('Oxide',xx,ty,H+1.03,.042,.042,2.07)
            textiles(g,tx,ty,H+2.04,l,R(3,8),.145)
    for i in range(R(3,11)):
        tx=U(-W*.48,W*.48);ty=U(-D*.42,D*.48)
        if not valid(tx,ty) or (abs(tx-x)<w*.51 and abs(ty-y)<d*.52):continue
        k=pick(['Red','Wood','Chalk','Iron','Green','Jade','Copper'])
        h0=U(.16,.72);w0=U(.17,.45)
        if rand()<.46:
            g.drum(k,tx,ty,H+h0*.5,w0*.45,h0,6)
            if rand()<.52:foliage(g,tx,ty,H+h0,.73)
        elif rand()<.46:g.box(k,tx,ty,H+h0*.5,w0,w0,h0)
        else:g.box(k,tx,ty,H+.045,.086,U(.73,1.95),.09)
    if rand()<.86:
        for j in range(pick([1,1,2,3])):
            g.frame(x0,y0,a+U(-1.5,1.5))
            pos=yagi(g,pick([-1,1])*D*U(.31,.46),U(-.29,.29)*D,H)
            if not j:toplinks.append(pos)
    if s.sides:
        p,q,dist=pick(s.sides)
        L=g.side(p,q)
        g.box('Pipe',L/2,.24,H+.18,L,.08,.08)
        g.box('Pipe',.17,.2,H+.19,.094,1,.105)
        if L>3.4 and rand()<.36:
            for j in range(R(3,9)):
                tx=U(.39,L-.39)
                g.box(pick(['Red','Wood','Jade','Oxide']),tx,.36,H+.15,.35,.36,.3)
                foliage(g,tx,.36,H+.26,U(.4,.95))
    o=g.bake(f'{s.id}   ·   Roofscape',sectors[s.sector][1],(x0,y0,H))
    if o:
        o.parent=s.ob
        o.location=(0,0,H)
def linkways():
    rng.shuffle(spanlinks)
    g=galleries
    seen=set()
    for s,nbr,p,q,d in spanlinks:
        L=g.side(p,q)
        x=L*.5
        if min(s.n,nbr.n) in seen and rand()<.52:continue
        seen.add(s.n)
        f=R(1,min(s.f,nbr.f)-2)
        z=3.2+s.h*(f-1)
        w=U(1.01,1.74)
        if rand()<.69:
            stats['Footbridges']+=1
            g.box('Wall',x,-d*.5,z,w,d+.35,.18)
            for sign in [-1,1]:
                tx=x+sign*(w*.5-.045)
                k=pick(['Green','Oxide','Chalk','Iron'])
                g.box(k,tx,-d*.5,z+1.05,.065,d+.15,.071)
                if rand()<.54:
                    for i in range(1,round(d/.21)):
                        g.box(k,tx,-i*.21,z+.55,.028,.04,.98)
                else:g.box('Wall',tx,-d*.5,z+.53,.092,d,.97)
                for i in (0,1):g.box(k,tx,-.2-i*(d-.4),z+1.2,.058,.06,2.3)
            if rand()<.68:g.box(pick(sheets),x,-d*.5,z+2.36,w+.31,d+.14,.069)
        for i in range(R(2,4)):
            height=U(3.8,min(s.H,nbr.H))
            k=pick(['Pipe','Iron','Cable','Cable'])
            g.wire(k,(x-.64,.05,height),(x+.28,-d-.1,height+U(-.2,.4)),U(.17,.59),U(.028,.067),4)
        if rand()<.54:
            g.box(pick(sheets),x,-d*.5,3.88,min(3,L-.22),d+.22,.08)
            g.box('Fluorescent',x,-d*.49,3.77,1.1,.092,.053)
    g.bake('Footways • line work • light wells',services)
    g=Mesh()
    for i,v in enumerate(toplinks):
        if rand()<.29:continue
        opts=[w for w in toplinks[:i] if m.dist(v,w)<17 and abs(v[2]-w[2])<5.6]
        if opts:
            w=pick(opts)
            g.wire('Cable',v,w,U(.3,1.7),.027,8)
            if rand()<.49:g.wire('Pipe',(v[0],v[1],v[2]-.31),w,U(.5,1.93),.022,8)
    g.bake('Aerial leads & catenaries',services)
def build():
    for i,s in enumerate(structures):
        facade(s);roof(s)
        if i%50==0:print('block',i,round(time.time()-t0,2),stats,flush=True)
    linkways()
    print('Site ready',len(structures),round(time.time()-t0,2),stats,flush=True)
if __name__=='__main__':
    build()
    illumination()
    cam=camera('Aerial',(135,-285,236),(0,0,15),47)
    sc.camera=cam
    g=Mesh();g.box('Paper',0,0,-.12,3000,3000,.16);g.bake('test',roads)
    sc.render.resolution_percentage=40
    sc.cycles.samples=3
    sc.render.filepath=str(base/'draft.png')
    bpy.ops.render.render(write_still=True)
