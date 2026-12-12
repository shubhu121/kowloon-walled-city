from setkit import *

def switch(g,x,y,z):
    g.box('Socket',x,y,z,.098,.048,.116)
    g.box('Clips',x,y-.025,z,.068,.019,.083)
    g.box('Old steel',x,y-.036,z,.023,.015,.038)
    for s in [-1,1]:g.drum('Brass',x,y-.038,z+s*.031,.0038,.009,10,1)

def grille(g,x,y,z,w,h,k='Casement',diag=False):
    for t in [-1,1]:
        g.box(k,x+w*.49*t,y,z,.036,.042,h)
        g.box(k,x,y,z+h*.49*t,w,.042,.036)
    g.box(k,x,y,z+h*.11,w,.04,.031)
    for n in range(1,round(w/.129)):
        u=x-w*.5+n*w/round(w/.129)
        g.pipe(k,(u,y,z-h*.5),(u,y,z+h*.5),.008)
    if diag:
        for t in [-1,1]:
            g.rod(k,(x+t*w*.49,y-.022,z+h*.48),(x-t*w*.49,y-.022,z-h*.48),.016)

def conduit(g,p,q,r,metal='PVC',clips=4):
    g.pipe(metal,p,q,r,16)
    v=Vector(q)-Vector(p)
    for u in np.linspace(.04,.96,clips):
        a=Vector(p)+v*float(u)
        g.pipe('Zinc',a-v.normalized()*.012,a+v.normalized()*.012,r+.004,14)
        g.pipe('Old steel',a-v.normalized()*.002,a+v.normalized()*.003,r+.005,14)

def cabinet(g,x,y,z):
    g.box('Oak',x,y+.03,z,.32,.089,.412)
    g.box('Rubber',x,y-.042,z+.015,.213,.162,.267)
    g.box('Old steel',x,y-.134,z+.025,.176,.041,.194)
    g.box('Glass pane',x,y-.161,z+.058,.148,.021,.085)
    g.box('Putty',x,y-.172,z+.059,.127,.007,.034)
    for i in range(5):g.box('Rubber',x-.044+i*.023,y-.176,z+.057,.013,.005,.022)
    for i in range(3):g.box('Brass',x-.024+i*.024,y-.165,z-.039,.006,.014,.025)
    for i,k in enumerate(['Rubber','Rust enamel','Cable']):
        dx=x-.053+i*.052
        g.lead(k,[(dx,y-.066,z-.11),(dx,y-.06,z-.21),(dx-.014,y-.044,z-.239),(x-.166,y-.034,z-.26-.016*i),(x-.209-i*.016,y-.026,z-.21),(x-.209-i*.016,y-.026,z+.52)],.007)

def gates(g,x,y,z,l,h,open_fraction,k):
    clear=l*open_fraction
    for s in [-1,1]:
        g.box('Iron',x+s*l*.5,y,z+h*.5,.051,.068,h+.03)
    for level in [z+.012,z+h+.019]:g.box('Old steel',x,y,level,l,.056,.034)
    spans=max(5,round(l/.138));stride=(l-clear)/spans
    for i in range(spans+1):
        u=x-l*.5+i*stride
        g.box(k,u,y-.014,z+h*.5,.021,.023,h-.027)
        if i==spans:break
        for j in range(5):
            v=z+.078+j*(h-.156)/5
            for t in [-1,1]:
                g.rod(k,(u+(stride if t<0 else 0),y-.002*t,v),(u+(stride if t>0 else 0),y-.002*t,v+(h-.156)/5),.012)
            g.drum('Zinc',u,y-.027,v,.006,.01,8,1)
    g.box('Old steel',x+l*.5-clear,y-.034,z+.94,.042,.04,.14)

def stair_flight(index):
    x,y,z,a,h,t0,t1=runs[index]
    g=Unit(x,y,a)
    run=3.9; delta=h/16;w=.784;bottom=z-h
    for j in range(16):
        k=z-j*delta
        u=.26*j
        g.box('Mosaic',0,u+.005,k-delta*.5,1.58,.041,delta+.005)
        g.box('Tread',0,u+.006,k-.019,1.575,.063,.038)
        for q in [-.007,.009]:
            g.box('Old steel',0,u+q,k+.0018,1.502,.004,.003)
        if j<15:
            g.box('Tread',0,u+.135,k-delta-.059,1.581,.26,.118)
        else:g.box('Tread',0,u+.035,k-delta-.044,1.58,.07,.088)
    for j in range(15):
        u=j*.26
        zz=z-j*delta
        g.box('Stained',0,u+.13,zz-delta-.183,1.624,.262,.171)
    g.bake(f'Flight {index+1} • 16 individual risers',cstairs,.0034)
    walls=Unit(x,y,a)
    for side in [-1,1]:
        u=side*(w+.060)
        if index==0 and side==1:
            walls.box('Stained',u,1.95,(bottom-.1)*.5,.12,3.92,bottom+.1)
            for j in range(15):
                k=z-j*delta;yy=j*.26+.13
                walls.box2('Parapet',u-.06,u+.06,yy-.13,yy+.13,bottom-.175,k+.326)
                walls.box('Tread',u,yy,k+.328,.162,.258,.043)
            walls.box('Stained',u,1.95,z+1.994,.18,3.93,.49)
            for yy in (.02,1.96,3.88):
                walls.box('Off-white',u,yy,(bottom+z+2.24)*.5,.16,.154,2.24+h)
            for j in range(24):
                yy=.09+.16*j;k=z-h*(yy/3.9)
                walls.pipe('Casement',(u,yy,k+.285),(u,yy,z+1.82),.009)
            for k in [.77,1.34]:
                walls.pipe('Iron',(u,0,z+k),(u,3.89,bottom+k),.017)
        else:
            if index==0:
                walls.box2('Old cream',u-.06,u+.06,0,3.9,0,z+2.24)
            else:
                walls.box2('Putty' if index==1 else 'Off-white',u-.06,u+.06,0,3.9,0,z+2.51)
            for j in range(15):
                yy=j*.26+.13;k=z-(j+1)*delta;ht=.96 if index>0 else .16
                x0=u-side*.063
                clr='Sea green' if index>0 else 'Parapet'
                walls.quad(clr,(x0,yy-.13,k),(x0,yy+.13,k),(x0,yy+.13,k+ht),(x0,yy-.13,k+ht+delta),.26,ht,j*.091,j*.057)
                walls.box('Parapet',u-side*.084,yy,k+.068,.033,.26,.127)
            y1=.118
            x1=side*.629
            walls.pipe('Handrail',(x1,-.1,z+.892),(x1,4.01,bottom+.892),.032,16)
            for i1 in range(6):
                yy=prng.uniform(.19,3.5)
                z1=z+.892-(yy+.1)*h/4.11
                walls.pipe('Rust enamel',(x1,yy,z1),(x1,yy+.029,z1-.029*h/4.11),.0327,16)
            for j in range(8):
                yy=.086+j*.52;k=z-delta*(2*j+1)
                walls.pipe('Iron',(x1,yy,k-.012),(x1,yy,k+.946),.012)
                walls.drum('Iron',x1,yy,k+.02,.036,.04,12)
                if j<7:walls.lead('Iron',[(x1,yy,k+.33),(x1,yy+.224,k+.267),(x1,yy+.224,k+.438),(x1,yy+.516,k+.27)],.008)
            for yg,H in [(-.10,z),(4.01,bottom)]:walls.pipe('Handrail',(x1,yg,H+.892),(x1+side*.155,yg,H+.892),.031)
    if index!=0:
        walls.box('Putty',0,1.95,z+2.59,1.59,3.9,.16)
        walls.box('Stained',0,.13,z+2.42,1.585,.265,.19)
        walls.quad('Putty',(-.78,.18,z+2.47),(.78,.18,z+2.47),(.78,3.9,bottom+2.57),(-.78,3.9,bottom+2.57),1.56,4.45)
        walls.box('Stained',0,3.802,bottom+2.51,1.59,.20,.19)
        for n in range(4):
            xx=-.58+n*.071
            conduit(walls,(xx,.12,z+2.238),(xx,3.89,bottom+2.244),[.024,.03,.017,.015][n],['PVC','Old steel','Black flex','Zinc'][n],5)
        q=world(x,y,0)
        mid=x-1.78*sin(a)+.202*cos(a),y+1.78*cos(a)+.202*sin(a)
        tube(*mid,z-.445*h+2.23,.722,5.5,a,warm=(index==1),hang=.39)
        for m in range(4+index*2):
            x2=-.62+m*.029
            walls.loop('Black flex' if m%2==0 else 'Old steel',(x2,.12,z+2.15),(x2,3.89,bottom+2.151),prng.uniform(.071,.196),prng.uniform(.006,.012))
        for j in range(5):
            yy=.33+j*.832
            z2=z+2.138-h*(yy/3.9)
            walls.box('Iron',-.61,yy,z2-.19,.34,.036,.024)
            walls.pipe('Iron',(-.489,yy,z2-.19),(-.489,yy,z2+.374),.008)
        for yy in [.207,3.52]:
            k=z-h*(yy/3.9)
            panel=Unit(x-yy*sin(a)-.766*cos(a),y+yy*cos(a)-.766*sin(a),a+pi/2)
            if yy>3:
                cabinet(panel,0,-.023,k+1.58)
            else:
                panel.box('Oak',0,-.009,k+1.467,.375,.016,.55)
                panel.label('Notice',0,-.02,k+1.457,.34,.516)
            panel.bake('Distribution on stair '+str(index),cservice,.001)
    else:
        walls.box('Galv',0,1.97,z+2.33,2.24,4.57,.136)
        for j in [.03,1.93,3.87]:walls.box('Iron',0,j,z+2.203,1.995,.066,.116)
        for n in range(6):walls.loop('Black flex',(-.702+n*.031,-.18,z+2.14),(-.68+n*.024,4,z+2.15),.13+.037*n,.011)
        walls.box('Parapet',0,-.06,z+2.177,1.685,.158,.211)
        for side in [-1,1]:
            walls.box('Casement',side*.68,-.08,z+1.04,.121,.16,2.08)
        walls.label('caution',.013,-.15,z+2.16,.694,.175)
        tube(x-.113,y+3.57,z+1.938,.91,11.8,hang=.34)
    walls.bake(f'Flight {index+1} • rails, walls and services',cstairs,.0023)

def landing(x,y,z,number):
    g=Unit(x,y,pi if number==1 else 0)
    g.box('Mosaic',0,0,z-.103,1.746,1.751,.206)
    g.box('Putty',0,0,z+2.592,1.871,1.88,.174)
    g.box('Putty',0,.842,z+.475,1.849,.154,.95)
    g.box('Off-white',0,.842,z+2.302,1.849,.154,.458)
    for s in (-1,1):
        g.box('Putty',s*.759,.842,z+1.519,.321,.16,1.162)
    g.box('Tread',0,.791,z+.931,1.35,.28,.074)
    grille(g,0,.842,z+1.508,1.23,1.156,'Cool green')
    for j in range(4):
        g.box('Cool green',-.45+j*.301,.86,z+1.21,.272,.028,.478)
    conduit(g,(-.67,.714,z+.015),(-.67,.714,z+2.51),.033,'Old steel')
    g.label('Floor'+str(number),0,.742,z+2.281,.36,.234)
    g.label('Notice',.328,.731,z+.57,.268,.342)
    g.loop('Black flex',(-.8,.718,z+2.46),(.844,.696,z+2.437),.142,.009)
    a=pi*.5 if number==2 else -pi*.5
    g.pivot(x-.852 if number==2 else x+.852,y,a)
    for s in (-1,1):g.box('Putty',s*.676,0,z+1.27,.394,.137,2.54)
    g.box('Off-white',0,0,z+2.314,1,.138,.386)
    g.box('Tread',0,.02,z-.023,1,.21,.046)
    for sign0 in [-1,1]:g.box('Oak',sign0*.476,-.012,z+1.053,.045,.17,2.106)
    g.box('Oak',0,0,z+2.101,1,.183,.063)
    gates(g,0,-.107,z,.94,2.065,.734,'Cool green')
    g.label('Flat'+str(100*number+1),0,-.13,z+2.265,.19,.101)
    switch(g,.571,-.086,z+1.375)
    g.box('Brass',.567,-.091,z+.893,.148,.10,.021)
    g.bake(f'Landing {number} • opening and flat',cliving,.002)
    tube(x,y,z+2.414,.672,5.4,0,number==2)
def apartment_ports():
    return [(-6.564,-6.48,5.66,pi/2),(.946,-6.48,2.96,-pi/2)]

def base_structure():
    for n in range(3):stair_flight(n)
    landing(-5.62,-6.48,5.66,2)
    landing(0,-6.48,2.96,1)
    g=Unit()
    g.box2('Stained',-9.77,-2.67,-19.08,-11.24,8.178,8.36)
    g.box2('Stained',-9.77,-6.472,-11.238,-8.54,8.178,8.36)
    g.box2('Stained',-4.77,-2.67,-11.238,-7.39,8.178,8.36)
    g.box2('Stained',-9.77,-2.67,-19.086,-18.946,0,8.36)
    for s in (-9.702,-2.731):
        g.box('Parapet',s,-14.19,4.18,.14,9.55,8.36)
    for j in [2.96,5.66]:
        g.box2('Pavement',-9.77,-2.66,-19.08,-8.57,j-.123,j)
    for x in (-9.47,-6.42,-2.9):
        for y in (-18.86,-12.6,-9.33):g.box('Stained',x,y,4.114,.26,.26,8.23)
    for x,y,z,angle in apartment_ports():
        g.pivot(x,y,angle)
        g.box('Stained',0,1.75,z-.082,4.174,3.52,.164)
        g.box('Stained',0,1.75,z+2.61,4.18,3.52,.16)
        for xx in [-1.929,1.93]:
            g.box('Stained',xx,3.44,z/2,.22,.22,z)
            g.box('Off-white',xx*.719,0,z+1.23,1.26,.129,2.52)
        g.box('Stained',0,3.56,z+1.26,4.145,.12,2.52)
    g.bake('Slabs, beam seats and flank walls',cliving,.004)
