from south import *
from math import exp
def ceramic_pot(g,x,y,z,h):
    r=h*.636
    g.drum(prng.choice(['Olive glaze','Rust enamel','Tin','Parapet']),x,y,z+h*.5,r,h,30)
    g.drum('Stained',x,y,z+h+.005,.94*r,.014,28)
    for j in range(prng.randint(12,18)):
        a=prng.random()*2*pi;b=prng.uniform(.3,1.71)*h
        c,s=cos(a),sin(a);o=prng.uniform(.82,2.35)*h
        def leaf(u,side):
            v=(.12+u)*b
            q=(.02+u*(1-u))*side*h*.52
            return (x+v*c+q*s,y+v*s-q*c,z+h+o*(1.66*u-u*u)+abs(q)*.38)
        k=prng.choice(['Fern','Bottle','Lichen','Olive'])
        for q in [-1,1]:
            for l in range(5):
                g.quad(k,leaf(l/5,0),leaf(l/5,q),leaf((l+1)/5,q),leaf((l+1)/5,0))

def cloth(x,y,a,z,w,h,idx,style='shirt'):
    g=Unit(x,y,a)
    fabric=['Laundry 00','Laundry 01','Laundry 04','Laundry 03','Laundry 05','Laundry 09','Laundry 11','Laundry 02']
    k=fabric[idx%len(fabric)]
    M[k].node_tree.nodes.get('Principled BSDF').inputs['Sheen Weight'].default_value=.19
    nx=36;ny=39;phase=prng.random()*2*pi
    lean=prng.uniform(-.078,.078)
    def p(i,j):
        u=i/nx;v=j/ny
        l=(u-.5)*w
        sc=.70+.30*v if style=='shirt' else 1
        if style=='shirt' and v<.28:sc=.68+1.95*v
        b=(.022*sin(7.56*pi*u+phase+.372*v)+.009*sin(16.9*u*pi+v))*(.27+v)
        bend=(v**1.5)*(.078+lean)+b+.018*sin(pi*v*1.26+2*pi*u)
        cut=-.01*cos(u*13)*v-.008*sin(v*21)*cos(u*5)
        neck=.044*exp(-((u-.5)/.097)**2)*(1-min(1,v*5.4)) if style=='shirt' else 0
        return (l*sc+.016*v*sin(4*u)+lean*v*.41,bend,z-v*h-cut-neck-.041*abs(u-.5))
    for i in range(nx):
        for j in range(ny):
            if style=='shirt' and (i<6 or i>=30) and j>=11:continue
            if style=='pants' and 16<i<19 and j>=10:continue
            color='Laundry 01' if style=='stripe' and (j%6)<2 else k
            g.quad(color,p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1))
    ob=g.bake('Washing • '+style, cfabric)
    ob.shape_key_add(name='Pinned')
    for j in range(2):
        key=ob.shape_key_add(name=('Fold','Gust')[j],from_mix=False)
        key.slider_min=-1.0;key.slider_max=1.
        rest=np.empty((len(ob.data.vertices),3),np.float32)
        ob.data.vertices.foreach_get('co',rest.ravel())
        f=np.clip((z-rest[:,2]-.05)/h,0,1)
        mag=f**1.65*np.sin(phase+rest[:,0]*3+rest[:,1]*5.3+j*2.1)
        rest[:,1]+=(.017 if j else .037)*mag
        rest[:,0]+=(.031 if j else .013)*mag
        rest[:,2]+=.009*f**2*mag
        key.data.foreach_set('co',rest.ravel())
        for frame in range(1,1465,12):
            key.value=.42*sin(frame*.125+phase+2.2*j)+.29*sin(frame*.246+.5*j+phase*.52)+.21*cos(frame*.057+idx)
            key.keyframe_insert('value',frame=frame)
    solid=ob.modifiers.new('Cotton','SOLIDIFY')
    solid.thickness=.0014

def line(x,y,a,H,styles):
    g=Unit(x,y,a)
    span=len(styles)*.68+.15
    for side in [-1,1]:
        conduit(g,(side*span/2,0,H-.7),(side*span/2,0,H+2.01),.023,'Old steel',4)
        g.pipe('Rust enamel',(side*span/2,0,H+.03),(side*span/2,0,H+.17),.049)
    g.loop('Black flex',(-span/2,0,H+1.907),(span/2,0,H+1.907),.119,.0046)
    for j,style in enumerate(styles):
        u=(j+.5)/len(styles);xx=(u-.5)*span
        zz=H+1.907-.119*4*u*(1-u)
        for side in [-1,1]:g.box('Packing',xx+.148*side,0,zz-.005,.014,.026,.076)
        loc=local(*g.at(xx,0,H))
        cloth(loc[0],loc[1],a,zz,.612,.69 if style=='shirt' else prng.uniform(.71,.99),prng.randrange(0,19),style)
    g.bake('Washing line and ties',croof,.0018)

def aerial(g,x,y,z,hh):
    conduit(g,(x,y,z),(x,y,z+hh),.0165,'Zinc',5)
    g.drum('Old steel',x,y,z+.16,.036,.32,12)
    z1=z+hh-.076
    g.pipe('Zinc',(x-.726,y,z1),(x+.773,y,z1),.010)
    for j in range(10):
        u=x-.671+.149*j
        d=.236+.193*j/9.
        g.pipe('Zinc',(u,y-d,z1+.014),(u,y+d,z1+.014),.0048)
        g.box('Old steel',u,y,z1+.009,.025,.028,.025)
    g.loop('Rubber',(x+.613,y,z1),(x,y,z1-.17),.204,.004)
    g.pipe('Black flex',(x+.021,y,z1-.17),(x+.021,y,z+.021),.004)
    for s in [-1,1]:g.pipe('Zinc',(x+s*.62,y+.41,z),(x,y,z1-.56),.003)

def cistern(g,x,y,z,size):
    w=size
    for i in [-1,1]:
        for j in [-1,1]:g.box('Rust enamel',x+i*w*.399,y+j*w*.399,z+.31,.065,.065,.62)
        g.rod('Old steel',(x+i*w*.399,y-w*.39,z+.029),(x-i*w*.399,y-w*.39,z+.59),.035)
    g.box('Old steel',x,y,z+.649,w*1.04,w*1.04,.078)
    g.box('Zinc',x,y,z+1.179,w,w,1.04)
    for i in range(4):
        g.box('Old steel',x,y,z+.715+i*.318,w+.025,w+.026,.019)
    g.box('Zinc',x,y,z+1.729,w*1.03,w*1.03,.068)
    g.drum('Iron',x+.15,y-.11,z+1.78,.193,.06,20)
    g.lead('Old steel',[(x,y-w*.362,z+1.76),(x,y-w*.36,z+1.927),(x,y-w*.59,z+1.927),(x,y-w*.59,z+.088),(x+.51,y-w*.59,z+.088)],.027)
    for j in range(7):
        g.pipe('Zinc',(x+w*.53,y-.25,z+.125+j*.247),(x+w*.53,y+.23,z+.125+j*.247),.012)
    for s in [-1,1]:g.pipe('Old steel',(x+w*.53,y+s*.245,z+.031),(x+w*.53,y+s*.245,z+1.88),.018)

def build():
    z=8.36
    g=Unit()
    for x in [-9.684,-2.742]:
        g.box('Parapet',x,-14.24,z+.338,.178,9.669,.677)
        g.box('Tread',x,-14.24,z+.698,.216,9.685,.048)
    g.box('Stained',-6.23,-19.06,z+.332,7.09,.137,.67)
    g.box('Parapet',-8.12,-8.707,z+.392,3.28,.136,.774)
    g.box('Parapet',-3.669,-7.49,z+.393,2.14,.15,.773)
    g.box('Stained',-6.816,-10.246,z+.527,.81,2.843,1.06)
    g.box('Tread',-6.816,-10.246,z+1.069,.879,2.889,.041)
    ceramic_pot(g,-6.78,-11.403,z+1.09,.236)
    ceramic_pot(g,-6.91,-10.976,z+1.09,.285)
    g.box('Stained',-3.221,-9.359,z+.398,.644,3.727,.79)
    g.box('Galv',-7.546,-8.65,z+1.56,2.16,3.92,.083)
    for u in [-8.49,-6.568]:
        for v in [-10.45,-6.83]:g.box('Old steel',u,v,z+.779,.055,.041,1.56)
    cistern(g,-3.536,-14.487,z,1.104)
    g.lead('PVC',[(-3.552,-15.155,z+.08),(-4.417,-15.155,z+.08),(-4.417,-11.187,z+.08),(-4.417,-11.187,3.01)],.033)
    g.lead('Zinc',[(-3.258,-15.14,z+.16),(-3.137,-16.69,z+.16),(-3.137,-16.69,z-.68)],.018)
    for x,y,h in [(-8.3,-11.31,3.61),(-9.19,-18.69,4.11),(-3.53,-17.14,3.2),(-3.31,-10.796,3.984),(-7.75,-15.565,2.76)]:aerial(g,x,y,z,h)
    for j in range(4):
        g.loop('Cable',(-8.3,-11.31,z+2.56-.147*j),(-3.31,-10.796,z+3.2-.15*j),.225+.037*j,.0041)
    for j in range(7):
        ceramic_pot(g,-9.03,-16.38+j*.538,z,prng.uniform(.202,.355))
    bucket(g,-6.817,-13.224,z+.004,.165)
    bucket(g,-6.76,-13.679,z+.004,.14,'Tin')
    stool(g,-7.26,-13.75,z+.004)
    for j in range(2):cases(g,-4.033,-16.12-j*.385,z+.004,j+1)
    g.box('Packing',-6.139,-11.887,z+.019,.524,.319,.029)
    g.bake('Roof • potable water and antenna supports',croof,.0021)
    line(-7.325,-15.524,pi/2,z,['shirt','stripe','pants','shirt','sheet','shirt'])
    line(-8.28,-13.609,pi/2,z,['sheet','pants','shirt','stripe'])
    line(-3.477,-16.818,pi,z,['shirt','shirt'])
    g=Unit()
    for j in [1.47,1.96,2.38,2.81,6.16,6.651,7.25]:
        ceramic_pot(g,j,29.475+prng.uniform(-.26,.31),-.013,prng.uniform(.186,.35))
    bucket(g,1.246,29.082,-.013,.171,'Tin')
    g.bake('Potted cuttings by the hall',clane,.0015)
