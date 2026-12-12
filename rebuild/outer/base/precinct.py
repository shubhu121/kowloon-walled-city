from blocks import *
from layout import routes,minor
from shapely.geometry.polygon import orient

def local(g,x=0,y=0,angle=0):
    a=-m.radians(12)
    g.frame(6+x*cos(a)-y*sin(a),-6+x*sin(a)+y*cos(a),a+angle)
    return g
def person(g,x,y,z=0,mode=1):
    c=pick(linen+['Green','Chalk','Red','Iron'])
    d=pick(['Iron','Glass','Pipe','Wood','Cable','Green','Iron','Glass'])
    h=U(.91,1.08) if rand()<.93 else .74
    arc=U(-pi,pi)
    co,si=cos(arc),sin(arc)
    def pos(u,v,w):
        return x+(u*co-v*si)*h,y+(u*si+v*co)*h,z+w*h
    def loft(k,stack,n=6):
        for i in range(1,len(stack)):
            def p(a,l):
                u,v,w,r,d=l
                return pos(u+r*cos(a),v+d*sin(a),w)
            for j in range(n):
                a=2*pi*j/n;b=2*pi*(j+1)/n
                g.quad(k,p(a,stack[i-1]),p(b,stack[i-1]),p(b,stack[i]),p(a,stack[i]))
    tall=rand()<.58
    face=pick(['Flesh','Flesh','Copper'])
    loft(face,[(0,0,1.33,.047,.061),(0,0,1.395,.046,.057),(.052,0,1.428,.062,.075),(.026,0,1.511,.112,.093),(.025,0,1.584,.106,.092)])
    hair=pick(['Cable','Cable','Iron'])
    loft(hair,[(.017,0,1.535,.104,.095),(.018,0,1.6,.118,.105),(.018,0,1.648,.091,.084),(.02,0,1.671,.006,.004)])
    if tall:
        loft(hair,[(-.055,0,1.367,.054,.078),(-.055,0,1.506,.065,.101),(-.04,0,1.618,.052,.066)])
    loft(c,[(0,0,.809,.109,.187),(0,0,.977,.109,.161),(.011,0,1.17,.124,.196),(0,0,1.295,.102,.208),(0,0,1.376,.074,.086)])
    t=U(.03,.184)
    for i in (-1,1):
        loft(d,[(t*i,.104*i,.054,.059,.05),(.038+t*.35*i,.091*i,.429,.074,.07),(0,.087*i,.867,.109,.093)])
        loft('Cable',[(.044+t*i,.104*i,.006,.132,.061),(.036+t*i,.104*i,.081,.123,.053),(t*i,.104*i,.12,.056,.046)])
        loft(c,[(0,.203*i,1.306,.067,.064),(-t*.38*i,.206*i,1.105,.063,.066)])
        loft(face,[(-t*.38*i,.206*i,1.123,.049,.052),(-.027-t*.39*i,.209*i,1,.047,.052),(.045-t*.87*i,.229*i,.844,.034,.035),(.041-t*.87*i,.234*i,.76,.033,.037)])
    if rand()<.27:
        g.box(pick(['Red','Chalk','Mustard','Green']),*pos(t+.06,-.26,.646),.207,.139,.269)
    stats['Scale figures']+=1
def tree(g,x,y,z,h):
    g.drum('Trunk',x,y,z+h*.245,h*.029,h*.49,8)
    for i in range(12):
        a=i*2.4
        b=h*U(.14,.4)
        tx=x+b*cos(a);ty=y+b*sin(a);tz=z+h*.86-.31*b+U(-.8,.68)
        g.rod('Trunk',(x,y,z+h*U(.25,.5)),(tx,ty,tz),.095)
        for j in range(5):
            a1=U(0,2*pi)
            ox=tx+h*.095*cos(a1);oy=ty+h*.095*sin(a1);oz=tz+U(-.12,.04)*h
            g.rod('Trunk',(tx,ty,tz-.11),(ox,oy,oz),.03)
            for v in range(38):
                phi=U(0,2*pi)
                r=h*U(.04,.17)
                ex=ox+r*cos(phi);ey=oy+r*sin(phi)
                ez=oz+U(-.06,.11)*h
                q=h*U(.021,.055)
                mat=pick(['Bottle','Bottle','Fern','Olive','Fern','Lichen'])
                g.quad(mat,(ex-q,ey,ez),(ex,ey-q,ez+U(-.12,.21)),(ex+q,ey,ez+U(-.2,.15)),(ex,ey+q,ez+.16))
def tile_roof(g,z,w,d):
    g.box('Wood',0,0,z-.09,w-.41,d-.35,.199)
    for side in [-1,1]:
        h=d*.177
        for j in range(3):
            y0=side*d*.5*j/3
            y1=side*d*.5*(j+1)/3
            z0=z+h*(1-j/3)**1.45
            z1=z+h*(1-(j+1)/3)**1.45
            g.quad('Tile',(-w/2,y0,z0),(w/2,y0,z0),(w/2,y1,z1),(-w/2,y1,z1),w,d)
            count=round(w/.214)
            for n in range(count+1):
                x=(n/count-.5)*w
                g.rod(pick(['Tile','Tile','Ceramic','Pipe']),(x,y0,z0+.053),(x,y1,z1+.053),.095)
        for j in (-1,1):
            x=j*(w*.5-.14)
            g.quad('Wall',(x,0,z-.15),(x,0,z+h+.01),(x,side*d*.26,z+h*.4),(x,side*d*.5,z-.08),d,h)
            g.rod('Chalk',(x,0,z+h+.22),(x,side*d*.5,z+.125),.22)
        g.box('Wood',0,side*(d*.5-.07),z-.023,w,.14,.14)
    g.box('Ceramic',0,0,z+h+.14,w+.29,.27,.32)
    g.box('Tile',0,0,z+h+.32,w+.4,.36,.098)
    for j in (-1,1):
        g.rod('Tile',(j*(w*.5-.4),0,z+h+.32),(j*(w*.5+.25),0,z+h+.56),.19)
        g.rod('Ceramic',(j*(w*.5+.18),0,z+h+.36),(j*(w*.5+.31),0,z+h+.74),.16)
def hall(g,x,y,ang,w,d,z,count=5,through=False):
    local(g,x,y,ang)
    for k,dy,h,width,depth,height in [('Kurb',0,.145,w-.23,d-.25,.29),('Chalk',.19,z*.5,w-.83,d-1.68,z),('Kurb',.19,.43,w-.73,d-1.59,.47)]:
        if through:
            for side in (-1,1):
                g.box(k,side*(width+2.22)/4,dy,h,(width-2.22)/2,depth,height)
        else:g.box(k,0,dy,h,width,depth,height)
    if through:
        g.box('Chalk',0,.19,(z+2.86)/2,2.22,d-1.68,z-2.86)
        g.box('Kurb',0,0,.035,2.22,d+.24,.07)
        for offset in (1.0,d-.66):
            y0=-d*.5+offset
            g.box('Wood',0,y0,2.74,2.45,.29,.25)
            for side in [-1,1]:
                g.box('Red',side*1.017,y0,1.35,.19,.29,2.55)
                g.box('Ceramic',side*1.017,y0,.23,.24,.34,.32)
                g.box('Wood',side*1.015,y0+(.64 if offset==1 else -.64),1.32,.105,1.01,2.46)
    g.box('Wood',0,-d*.5+.55,z-.45,w-.52,.38,.29)
    g.box('Wall',0,-d*.5+.54,z-.28,w-.4,.43,.125)
    for j in range(count+1):
        tx=(j/count-.5)*(w-.89)
        g.box('Ceramic',tx,-d*.5+.58,.42,.34,.33,.34)
        g.box('Chalk',tx,-d*.5+.58,z*.51,.227,.22,z-.53)
        g.box('Wall',tx,-d*.5+.58,z-.62,.39,.34,.26)
        for i in [-1,1]:
            g.rod('Wood',(tx,-d*.5+.58,z-.93),(tx+i*.469,-d*.5+.58,z-.47),.088)
    for j in range(count):
        tx=((j+.5)/count-.5)*(w-.89)
        if j==count//2:
            if through:continue
            g.box('Wood',tx,-d*.5+1,1.57,2.12,.29,2.6)
            g.card(30,tx,-d*.5+.845,1.54,1.77,2.4)
            for i in [-1,1]:
                g.box('Red',tx+i*.93,-d*.5+.84,1.56,.09,.067,2.45)
        else:
            g.card('Iron',tx,-d*.5+1.006,1.95,1.21,1.56)
            g.box('Wood',tx,-d*.5+.99,1.18,1.25,.19,.125)
            for r in range(-3,4):
                g.box('Wood',tx+r*.166,-d*.5+.958,1.99,.042,.045,1.54)
    if not through:
        for side in [-1,1]:
            g.box('Kurb',0,side*(d*.5+.035),.089,2.29,.41,.171)
    tile_roof(g,z,w,d)
def civic(g,x,y,angle,w,d,n):
    local(g,x,y,angle)
    h=2.97*n+.21
    g.box('Wall',0,0,h*.5,w,d,h)
    g.box('Kurb',0,0,h,w+.28,d+.34,.22)
    for s in (-1,1):
        g.box('Chalk',0,s*d*.5,h+.38,w,.144,.79)
        g.box('Chalk',s*w*.5,0,h+.38,.144,d,.79)
        for j in range(n):
            g.box('Chalk',0,s*(d*.5+.26),j*2.97,w,.58,.17)
            for i in range(round(w/2.8)):
                tx=((i+.5)/round(w/2.8)-.5)*w
                g.card(pick([0,1,4,5,10]),tx,s*(d*.5+.04),j*2.97+1.66,1.89,1.52)
                g.box('Green',tx,s*(d*.5+.14),j*2.97+2.52,2,.38,.079)
    g.box('Pipe',0,0,h+.09,w-.25,d-.23,.15)
    shed(g,w*.28,0,h+.2,min(4,w*.38),d*.54,2.1,'Chalk')
    tank(g,-w*.32,0,h+.16,1.57)
    yagi(g,0,d*.31,h)
def yamen_quarter():
    g=Mesh()
    local(g)
    for j in range(-21,23):
        for i in range(-12,13):
            x=i*1.6+.78*(j%2);y=j*1.12
            if court.contains(Point(g.at(x,y,0)[:2])):
                g.box(pick(['Kurb','Kurb','Wall','Kurb',slabs[2]]),x,y,.008,1.58,1.104,.018)
    g.bake('Stone paving & apron',yamen)
    g=Mesh()
    hall(g,0,20,0,26.5,6.3,4.48,7)
    hall(g,0,7.3,0,17.4,5.8,4.15,5,True)
    hall(g,0,-6.5,0,17.6,5.9,3.69,5,True)
    for side in [-1,1]:
        hall(g,side*9.86,4.1,-side*pi/2,25.6,4.25,3.66,7)
    local(g)
    for y in (14.5,1.4,-2):
        for u in (-1,1):
            g.box('Wall',u*6.73,y,.24,1.97,.36,.46)
            g.box('Ceramic',u*6.73,y,.47,2.07,.46,.095)
    g.bake('Yamen  •  three halls & two courtyards',yamen)
    g=Mesh()
    civic(g,-15.98,1.8,pi/2,36,5,3)
    civic(g,15.96,8,-pi/2,28,5.25,4)
    civic(g,17.54,-12.9,-pi/2,10.62,6.49,2)
    civic(g,3.91,-20.53,pi,14.45,5.86,2)
    civic(g,-11.98,-20.72,0,11.75,6.15,2)
    g.bake('Annexes  •  community rooms',yamen)
    g=local(Mesh())
    for pt in [(-6.67,-13.85,7.4),(10.9,-12.52,5.91),(-5.66,12.8,5.3)]:
        x,y,h=pt
        tree(g,x,y,.021,h)
        g.drum('Ceramic',x,y,.14,.87,.28,16)
        g.drum('Trunk',x,y,.285,.78,.07,16)
    for _ in range(19):
        x=U(-6.8,6.8);y=pick([U(-15,-10),U(-3,3),U(11,16)])
        person(g,x,y,.03)
    g.bake('Courtyard life  •  banyans',yamen)
    local(g)
    for x,y in [(0,-13.7),(0,1.2),(0,14)]:
        d=bpy.data.lights.new('Cloud light  •  courts','AREA')
        d.energy=610;d.shape='DISK';d.size=8
        d.color=(1,.94,.89)
        ob=link(bpy.data.objects.new(d.name,d),yamen)
        ob.location=g.at(x,y,7.8)
    for x in [-6,0,6]:
        bulb('Gate lamps',g.at(x,-9.5,2.51),69,(1,.78,.48),.54,yamen)
    g=Mesh()
    for line in routes+minor:
        for p,q in zip(line.coords,list(line.coords)[1:]):
            l=g.side(p,q)
            if not site.contains(Point(g.at(l*.5,0,0)[:2])):continue
            off=.64 if line in routes else .32
            s=pick([-1,1])
            g.box('Iron',l*.5,off*s,.005,l,.088,.009)
            g.box('Pipe',l*.5,off*s,3.32,l,.097,.076)
            g.box('Cable',l*.5,off*s-.1,3.45,l,.052,.059)
            for i in range(int(l/6)):
                x=3+i*6
                if not site.contains(Point(g.at(x,0,0)[:2])):continue
                g.box('Iron',x,-off*.72,.009,.46,.23,.009)
                for j in range(6):g.box('Pipe',x-.18+j*.068,-off*.72,.015,.02,.21,.01)
                if rand()<.4 and off>.52:
                    person(g,x,U(-.16,.16),.02)
                if rand()<.6:
                    g.box('Iron',x,0,2.94,.079,off*2,.062)
                    g.box(pick(['Fluorescent','Fluorescent','Amber']),x,0,2.87,.065,min(1.08,off*1.92),.052)
                    if rand()<.65:bulb('Alley strip',g.at(x,0,2.73),56,(.59,.88,.79))
    g.bake('Alleys  •  conduits, drains, residents',services)

def fittings():
    g=Mesh()
    for s in structures:
        for p,q,d in s.sides:
            length=g.side(p,q)
            if length<1.75 or d>4:continue
            if rand()<.51:
                for j in range(R(1,4)):
                    z=2.78+j*.09
                    g.wire('Cable',(.08,-.14,z),(length-.04,-.16,z+.02),U(.06,.37),U(.021,.039),6)
            if rand()<.55:
                tx=U(.34,.64)
                z=U(1.42,2.18)
                g.box('Pipe',tx,-.19,z,.28,.187,.392)
                g.box('Glass',tx,-.29,z+.043,.215,.028,.139)
                g.box('Chalk',tx,-.31,z+.062,.15,.022,.064)
                for j in [-1,1]:
                    g.box('Cable',tx+j*.089,-.23,(z+2.93)*.5,.026,.026,2.93-z)
                g.rod('Cable',(tx,-.176,z-.24),(.09,-.15,z-.31),.04)
            if rand()<.46 and d>1.42:
                x=length-.29
                if rand()<.46:
                    g.drum(pick(['Green','Wall','Red']),x,-.31,.191,.186,.377,8)
                    g.drum('Iron',x,-.31,.384,.151,.027,8)
                    if rand()<.5:foliage(g,x,-.31,.396,.57)
                else:
                    for j in range(R(1,4)):
                        g.box(pick(['Wood','Oxide','Green','Chalk']),x,-.321,.174+j*.336,.51,.297,.326)
                        g.box('Iron',x,-.475,.253+j*.336,.118,.019,.038)
    g.bake('Service drops  •  meters & crates',services)

def vehicle(g,style,x,y,a):
    g.frame(x,y,a)
    z=-.14
    side=pick(['Chalk','Wall','Jade','Green','Oxide','Mustard','Pipe'])
    if style=='bus':
        w=2.43;l=9.4;h=4.1
        g.box('Bus',0,0,z+2.19,l,w,3.76)
        for d in [0,1.72]:
            for i in range(6):
                x=(i-2.5)*1.52
                g.box('Glass',x,0,z+1.43+d,1.36,w+.034,1.11)
                g.box('Pipe',x,0,z+1.76+d,1.35,w+.05,.041)
            g.box('Glass',0,0,z+1.55+d,l+.035,w-.14,.9)
            g.box('Iron',0,0,z+1.94+d,l+.045,.058,.96)
        for d in (-1,1):g.card(R(32,55),0,d*(w*.5+.033),z+2.31,6.35,.52)
        g.box('Red',0,0,z+.58,l+.01,w+.04,.46)
        g.box('Chalk',0,0,z+h-.02,l-.06,w-.045,.21)
        g.box('Iron',l*.5+.038,0,z+2.26,.045,1.67,.44)
        g.box('Oxide',-l*.5+.35,0,z+h+.12,.53,1.1,.1)
    elif style in ['minibus','van']:
        l=5.7 if style=='minibus' else 4.54
        h=2.36;w=1.94
        g.box('Bus' if style=='minibus' else side,0,0,z+1.22,l,w,1.86)
        g.box('Glass',0,0,z+1.54,l+.02,w-.14,.973)
        for i in range(4 if style=='minibus' else 1):
            g.box('Glass',l*.5-.71-i*1.35,0,z+1.61,1.187,w+.034,.801)
        g.box('Red' if style=='minibus' else 'Wall',0,0,z+2.23,l+.03,w+.046,.21)
        for d in [-1,1]:
            g.card(R(32,55),-.45,d*(w*.5+.04),z+.84,3.23,.57)
    else:
        taxi=style=='taxi'
        k='Taxi' if taxi else side
        w=1.71;l=4.32;h=1.46
        g.box(k,0,0,z+.571,l,w,.616)
        g.box(k,-.157,0,z+1.1,2.73,w-.16,.586)
        g.box('White' if taxi else k,-.16,0,z+1.416,2.388,w-.145,.089)
        g.box('Glass',-.16,0,z+1.15,2.78,w-.31,.43)
        for i in [-1,1]:
            g.box('Glass',-.15+i*.639,0,z+1.136,1.169,w-.127,.43)
            g.box('Iron',0,i*(w*.5+.008),z+.675,l-.13,.042,.071)
            g.box('Iron',-.22,i*(w*.5+.042),z+.71,.22,.068,.037)
            g.box(k,.986,i*(w*.5+.053),z+.945,.21,.19,.112)
        if taxi:g.box('White',-.29,0,z+1.526,.21,.61,.154)
    g.box('Iron',0,0,z+.338,l+.169,w+.045,.126)
    g.box('Iron',l*.5+.028,0,z+.601,.045,w*.45,.245)
    g.box('Ochre',-l*.5-.032,0,z+.591,.048,.574,.171)
    r=.317 if style!='bus' else .456
    for i in [-1,1]:
        g.box('White',l*.5+.032,i*w*.353,z+.62,.061,.315,.166)
        g.box('Coral',-l*.5-.032,i*w*.363,z+.62,.061,.272,.184)
        for j in [-1,1]:
            g.drum('Cable',l*.32*j,i*(w*.5-.063),z+r,r,.205,12,1)
            g.drum('Pipe',l*.32*j,i*(w*.5+.051),z+r,r*.51,.05,8,1)
    stats['Street vehicles']+=1
def offsets(r):
    return orient(site.buffer(15,quad_segs=6).buffer(r-15,quad_segs=6).simplify(.054))
def cast(road,d):
    A=road.interpolate((d-.28)%road.length);B=road.interpolate((d+.28)%road.length)
    p=road.interpolate(d%road.length)
    return p.x,p.y,atan2(B.y-A.y,B.x-A.x)
def street():
    import layout
    streets=STRtree(layout.routes+layout.minor)
    stands=[]
    def clear(lane,d,x1,x2,y1,y2):
        for delta in [0]+[sign*i*.52 for i in range(1,26) for sign in (1,-1)]:
            pose=cast(lane,d+delta)
            marker=Mesh().frame(*pose)
            p=Polygon([marker.at(x,y,0)[:2] for x,y in [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]])
            if len(streets.query(p,predicate='dwithin',distance=.38)):continue
            if any(p.intersects(q) for q in stands):continue
            stands.append(p)
            return pose
        raise ValueError(('No clear pavement',d))
    g=Mesh()
    profile=[(11.76,-1.82,-.66,'Step','Step'),(11.64,-.66,-.51,'Pipe','Pipe'),
             (11.81,-.51,-.14,'Step','Asphalt'),(3.32,-.139,0,'Kurb','Lane')]
    for r,z,Z,k,b in profile:
        g.mass(k,list(offsets(r).exterior.coords)[:-1],z,Z-z,b)
    g.bake('Street section  •  asphalt and concrete',roads)
    g=Mesh()
    curb=offsets(3.26)
    for p,q in edges(curb):
        l=g.side(p,q)
        g.box('Kurb',l*.5,.05,.013,l+.046,.25,.052)
        g.box('Inlay',l*.5,-8.18,-.132,l+.028,.105,.012)
        for j in range(int(l/.93)):g.box('Pipe',j*.93+.41,.06,.044,.023,.22,.01)
    for r,w,jump,color in [(7.47,.109,4.5,'Inlay'),(3.63,.095,0,'Ochre'),(3.83,.095,0,'Ochre')]:
        road=offsets(r).exterior
        for i in range(int(road.length/(jump or 1.16))):
            g.frame(*cast(road,i*(jump or 1.16)))
            g.box(color,0,0,-.129,1.54 if jump else 1.18,w,.015)
    road=curb.exterior
    crossings=[.11,.28,.46,.565,.659,.78,.94]
    for f in crossings:
        g.frame(*cast(road,f*road.length))
        for i in range(12):g.box('Inlay',0,-.49-i*.674,-.121,2.98,.341,.017)
        for i in (-1,1):g.box('Inlay',i*2.47,-4.22,-.121,.148,7.41,.016)
    for i in range(31):
        f=(i+.52)/31
        if min(abs(f-c) for c in crossings)<.012:continue
        g.frame(*clear(road,f*road.length,-.2,6.55,-.04,.49))
        g.drum('Pipe',0,.32,3.52,.071,7.03,8)
        g.drum('Iron',0,.32,.42,.131,.84,8)
        g.rod('Pipe',(0,.32,6.96),(0,-1.62,7.78),.106)
        g.box('Iron',0,-1.672,7.76,.37,.67,.185)
        g.box('Chalk',0,-1.69,7.67,.316,.56,.058)
        if rand()<.22:
            g.box('Red',0,.21,3.39,.37,.108,.725)
            g.box('White',0,.14,3.47,.28,.038,.39)
        for j in range(R(3,8)):
            g.box('Pipe',j*.82+.67,.12,.474,.052,.046,.889)
            g.box('Pipe',j*.82+.31,.12,.91,.874,.046,.049)
            g.box('Pipe',j*.82+.31,.12,.457,.874,.046,.036)
    g.bake('Lane markings • street furniture',roads)
    v=Mesh()
    for r,n,id in [(5.61,20,1),(9.49,16,-1)]:
        lane=offsets(r).exterior
        for i in range(n):
            f=(i+U(.18,.72))/n
            if min(abs(f-c) for c in crossings)<.01:continue
            st=pick(['taxi','taxi','taxi','sedan','sedan','sedan','minibus','minibus','van'])
            if i==4 and id==1:st='bus'
            length={'bus':4.85,'minibus':3.03}.get(st,2.46)
            x,y,a=clear(lane,f*lane.length,-length,length,-1.38,1.38)
            vehicle(v,st,x,y,a if id>0 else a+pi)
    v.bake('Public transport • goods vans • taxis',roads)
    g=Mesh()
    for i in range(293):
        x,y,a=cast(road,U(0,road.length))
        g.frame(x,y,a)
        person(g,0,U(.43,2.15),.028)
    for i in range(53):
        x,y,a=clear(road,U(0,road.length),-.85,.85,.85,1.92)
        g.frame(x,y,a)
        g.box('Iron',0,1.33,.38,1.44,.73,.77)
        g.box('Wood',0,1.33,.81,1.58,.81,.103)
        for j in [-1,1]:
            g.box('Oxide',j*.686,1.61,1.491,.044,.046,1.21)
            g.drum('Iron',j*.51,.975,.22,.23,.102,8,1)
        for j in range(5):
            g.box(pick(['Red','Green','Wood','Chalk','Mustard']),U(-.51,.51),U(1.13,1.52),.957,.264,.235,U(.21,.29))
        if rand()<.86:g.box(pick(['Red','Red','Green','Jade','Oxide','Chalk']),0,1.31,2.16,1.71,1.35,.092)
    g.bake('Hawkers & passers-by',roads)
