from core import *
shops=[('KWC_Radio',-1.00,3.37,pi/2,'repairs'),('KWC_Noodles',1.044,8.08,-pi/2,'noodles'),('KWC_Produce',-1.,11.69,pi/2,'greens'),('KWC_Grocery',1.02,11.69,-pi/2,'grocery')]
def bucket(g,x,y,z,r=.147,k='Pool'):
    for j in range(24):
        b=2*pi*j/24
        def pos(h,a):return (x+r*(.81+h*.19)*cos(a),y+r*(.81+h*.19)*sin(a),z+h*2*r)
        g.quad(k,pos(0,b),pos(0,b+pi/12),pos(1,b+pi/12),pos(1,b))
        g.pipe(k,pos(1,b),pos(1,b+pi/12),.008,6)
    g.drum('Rubber',x,y,z+.012,r*.82,.01,24)
    g.lead('Old steel',[(x+r*cos(i),y-r*sin(i),z+r*(1.72-.5*sin(i))) for i in np.linspace(0,pi,16)],.003)

def cases(g,x,y,z,n=1):
    for j in range(n):
        w=prng.uniform(.465,.53)
        h=.266;d=.341
        x+=prng.uniform(-.011,.023)
        k=prng.choice(['Mosaic','Packing','Packing','Oak'])
        for s in [-1,1]:
            g.box(k,x+w*.48*s,y,z+h*.5,.019,d,h)
            for l in range(3):g.box(k,x,y+d*.48*s,z+.047+l*.086,w-.025,.013,.073)
            for t in [-1,1]:
                g.box('Oak',x+w*.426*s,y+d*.37*t,z+h*.5,.032,.036,h)
                for l in range(3):g.drum('Iron',x+w*.426*s,y+d*.506*t,z+.047+l*.086,.004,.013,8,1)
        g.box(k,x,y,z+.014,w,d,.018)
        if j<n-1:g.box(k,x,y,z+h-.01,w,d,.02)
        z+=h
def stool(g,x,y,z):
    g.drum('Pool',x,y,z+.374,.161,.029,32)
    for a in [0,pi/2,pi,pi*1.5]:
        u,v=cos(a),sin(a)
        g.rod('Pool',(x+.119*u,y+.119*v,z+.375),(x+.18*u,y+.18*v,z+.017),.038)
        g.pipe('Pool',(x+.15*u,y+.15*v,z+.15),(x-.15*v,y+.15*u,z+.15),.011)

def tile_floor():
    g=Unit()
    g.box2('Deck',-5.22,5.19,-1.736,15.85,-.192,-.072)
    for col in range(4):
        yy=-1.719
        x=[-.998,-.485,.023,.491,.997]
        while yy<15.825:
            span=min(prng.uniform(.696,.864),15.85-yy)
            if span<.018:break
            k=prng.choice(['Flag0','Flag1','Flag2','Flag3','Flag4'])
            top=prng.uniform(-.003,.001)
            g.box2(k,x[col]+.001,x[col+1]-.002,yy+.003,yy+span-.003,-.075,top)
            yy+=span
    for x in [-.943,.963]:
        for i in range(7):
            y=1.144+2.2*i
            g.box('Old steel',x,y,.001,.096,2.19,.011)
            for j in range(32):
                g.box('Rubber',x,y-1.042+j*.067,.007,.071,.046,.0025)
    for x,y in [(-.545,11.98),(.554,7.48),(-.663,4.095)]:
        g.box('Cover',x,y,.003,.37,.23,.009)
        for j in range(12):g.box('Rubber',x-.159+j*.029,y,.01,.012,.186,.004)
    for y in [-.38,5.663,14.537]:
        for side in [-1,1]:
            g.box('Deck',side*3.108,y,-.015,4.224,1.24,.042)
    g.bake('Lane • laid flags and drain slots',clane,.0022)
    surface=Unit()
    for x,y in [(-.554,11.98),(.563,7.48),(-.69,4.095)]:
        for i in range(3):
            xx=x+prng.uniform(-.103,.121)
            yy=y+prng.choice([-1,1])*prng.uniform(.15,.28)
            sx,sy=prng.uniform(.068,.22),prng.uniform(.119,.45)
            q=[]
            level=.0015+.0002*i
            for u in np.linspace(0,2*pi,41):
                r=.87+.12*cos(5*u)+.19*sin(6*u)+.07*cos(11*u)
                q.append((xx+sx*r*cos(u),yy+sy*r*sin(u),level))
            for j in range(0,40,2):
                surface.quad('Damp', (xx,yy,level),q[j],q[j+1],q[j+2])
    surface.bake('Seepage beside drains',clane)

def rack(g,x,y):
    g.box('Pavement',x,y+.234,1.354,1.37,.48,2.675)
    g.box('Casement',x,y-.126,1.19,1.02,.093,2.36)
    for j in range(10):g.box('Iron',x-.422+j*.095,y-.184,1.18,.02,.024,2.33)
    for j in range(3):g.box('Iron',x,y-.195,.3+.85*j,.936,.027,.033)
    g.label('Gate',x,y-.212,2.446,.529,.153)
    g.label('Fu',x,y-.213,1.55,.19,.206)
    switch(g,x+.587,y-.047,1.197)
    for k in [-.475,.41]:g.box('Olive glaze',x+k,y-.155,2.217,.032,.055,.113)

def closed(g,width,k='Shutter'):
    g.box('Old steel',0,.171,1.408,width,.32,2.816)
    g.box(k,0,.033,1.183,width-.078,.056,2.365)
    for l in range(39):
        g.box('Old steel' if l%13==0 else 'Zinc',0,-.011,.063+l*.06,width-.072,.024,.008)
    for side in [-1,1]:
        g.box('Iron',side*(width-.076)/2,-.013,1.185,.076,.071,2.37)
    g.box('Casement',0,-.039,2.48,width+.03,.188,.214)
    g.box('Iron',0,-.03,.038,width,.08,.076)
    g.box('Old steel',0,-.081,.38,.158,.023,.047)
    g.box('Brass',.053,-.107,.336,.042,.036,.067)

def walls():
    g=Unit()
    g.box2('Stained',-4.899,4.91,1.605,14.016,2.814,2.96)
    for x1,x2 in [(-4.899,-3.719),(-1.769,1.769),(3.719,4.91)]:
        g.box2('Stained',x1,x2,-.02,1.605,2.814,2.96)
    for x in [-2.744,2.744]:
        g.box('Pavement',x,1.609,2.893,1.95,.019,.133)
    g.box2('Off-white',-.826,.838,-1.757,1.546,2.615,2.804)
    for y in [-1.37,1.512,5.177,6.265,9.89,13.52]:
        g.box('Stained',0,y,2.674,2.196,.207,.301)
    for side in [-1,1]:
        g.box('Stained',4.765*side,7.627,1.405,.17,12.267,2.815)
        g.box('Stained',4.765*side,.098,1.405,.17,.204,2.815)
        g.box('Stained',4.765*side,.847,2.481,.17,1.295,.666)
        g.box('Pavement',4.308*side,.861,-.044,1.342,1.344,.084)
        for y in [1.567,5.168,6.266,9.89,13.517]:
            g.box('Pavement',side*2.894,y,1.407,3.876,.155,2.815)
            g.box(prng.choice(['Putty','Stained','Parapet']),side*1.06,y,1.407,.219,.19,2.815)
        g.box('Off-white',side*.844,-.131,1.378,.124,3.14,2.753)
        g.box('Sea green',side*.767,-.121,.49,.048,3.162,.98)
        g.box('Parapet',side*.74,-.121,.068,.028,3.16,.135)
    g.pivot(.979,3.367,-pi/2)
    closed(g,3.438)
    g.label('Notice',-.902,-.038,1.46,.202,.286)
    g.pivot(-1.038,8.071,pi/2)
    g.box('Old cream',0,.085,1.406,3.453,.15,2.812)
    g.box('Sea green',0,-.016,.47,3.43,.055,.957)
    g.pivot(-1.07,7.644,pi/2)
    rack(g,0,.094)
    cabinet(g,1.277,.032,1.691)
    g.pivot(.787,.117,-pi/2)
    conduit(g,(-1.537,-.126,2.171),(1.414,-.126,2.171),.047,'PVC')
    cabinet(g,.441,-.09,1.67)
    g.pivot(-.781,.337,pi/2)
    g.label('address',.493,-.03,1.811,.552,.144)
    g.label('Notice',.473,-.034,1.368,.277,.314)
    cabinet(g,-.722,-.091,1.52)
    for side in [-1,1]:
        g.pivot(4.54*side,5.72,-side*pi/2)
        gates(g,0,-.047,.006,1.007,2.431,0,'Casement')
        g.box('Sea green',0,.24,1.391,1.21,.134,2.786)
    for j,(name,x,y,a,k) in enumerate(shops):
        g.pivot(x,y,a)
        g.box('Iron',0,-.044,2.639,3.451,.15,.24)
        g.box(prng.choice(['Casement','Off-white','Zinc']),0,-.098,2.567,3.445,.092,.234)
        for xx in [-1.68,1.68]:g.box('Iron',xx,-.041,1.267,.046,.066,2.51)
        if j!=2:
            g.box('Oak',-.48,-.137,2.384,1.51,.047,.332)
            g.label(k,-.48,-.164,2.391,1.453,.286)
        g.box('Parapet',0,-.014,.025,3.36,.11,.05)
    g.bake('Thresholds and party walls',clane,.003)
    tube(.11,-.255,2.503,.93,9.6,pi/2,False)
    tube(-.244,5.728,2.66,1.008,6.2,0,True,hang=.166)
    tube(.015,9.37,2.403,.848,7.2,0,False,hang=.43)

def service():
    g=Unit()
    for x in (-.747,.715):
        for j in range(3):
            xx=x-j*.102*(1 if x>0 else -1)
            z=2.32+.045*j
            r=(.044,.029,.017)[j];k=['PVC','Old steel','Zinc'][j]
            conduit(g,(xx,-1.79,z),(xx,14.38,z),r,k,16)
            xp=-.987 if x<0 else .947
            if j==0:
                g.lead(k,[(xx,14.38,z),(xx,14.81,z),(xp,15.21,2.496),(xp,15.93,2.496)],r)
            else:
                g.lead(k,[(xx,14.38,z),(xx,14.526+j*.071,z),(xx,14.542+j*.071,2.734),(1.04*(1 if x>0 else -1),14.542+j*.071,2.734),(1.04*(1 if x>0 else -1),14.542+j*.071,3.019)],r)
                g.pipe('Iron',(xx,14.43,z),(xx,14.52,z),r+.004)
            g.pipe(k,(xx,-1.79,z),(xx,-1.79,2.85),r)
            for y in (.63,4.866,6.75,11.904):
                g.pipe('Zinc',(xx,y-.041,z),(xx,y+.041,z),(.053,.037,.022)[j],14)
                if j==1:g.pipe('Old steel',(xx,y,z),(xx*1.5,y,z),.024)
        for y in (-.88,1.46,5.01,6.26,9.89,13.524):
            g.box('Iron',x*.875,y,2.215,.411,.035,.038)
            g.pipe('Zinc',(x*.705,y,2.212),(x*.705,y,2.81),.009)
        for n in range(10):
            xx=x*.52+prng.uniform(-.077,.076)
            k=prng.choice(['Rubber','Black flex','Iron','Cable'])
            z=2.329+prng.uniform(-.069,.098)
            for a,b in [(-1.4,1.52),(1.52,5.132),(5.132,6.266),(6.266,9.886),(9.886,13.54),(13.54,15.98)]:
                g.loop(k,(xx,a,z),(xx,b,z),prng.uniform(.019,.177),prng.uniform(.005,.011))
    for q in range(8):
        x=prng.uniform(-.03,.03);y=5.25+q*.078
        g.loop('Cable',(-1.63,y,2.68),(1.41,y+x,2.638),.29+prng.uniform(-.102,.20),.011)
    for side,ys in [(-1,(1.56,6.22,9.902,13.51)),(1,(1.54,5.16,9.87,13.55))]:
        for y in ys:
            x=side*.886
            conduit(g,(x,y,-.012),(x,y,2.84),.052,'Old steel',5)
            g.pipe('Zinc',(x,y,.204),(x,y,.295),.064)
            g.pipe('Zinc',(x,y,2.07),(x,y,2.17),.064)
    g.bake('Separate feeds, cables, hangers and downpipes',cservice)
    g=Unit()
    for side in [-1,1]:
        for j in range(2):
            x=side*(2.8+j*.85)
            cases(g,x,5.486,.01,prng.randrange(1,4))
            bucket(g,x,6.011,.02,.137,prng.choice(['Pool','Tin','Olive glaze']))
    stool(g,-.708,8.91,-.009)
    bucket(g,-.7,8.605,-.003,.137,'Tin')
    cases(g,.68,4.568,-.004,2)
    g.bake('Delivery crates and shop stools',clane,.004)

def upper():
    g=Unit()
    for side in [-1,1]:
        x=side*3.18
        floors=7 if side==-1 else 10
        sx=side*2.744
        g.box('Pavement',sx,.746,-.064,2.084,1.887,.128)
        for h in [-1,1]:
            g.box('Stained',sx+.945*h,-.686,1.465,.099,3.07,2.93)
        g.box('Stained',sx,-2.204,1.48,1.98,.125,2.96)
        for f in range(floors+1):
            bottom=2.96+(f-1)*2.677 if f else 0
            h=2.677 if f else 2.96
            for n in range(8):
                g.box('Tread',sx-.449,.568-n*.246,bottom+(n+1)*h/16-.095,.851,.246,.19)
                g.box('Tread',sx+.449,-1.154+n*.246,bottom+(n+9)*h/16-.095,.851,.246,.19)
            g.box('Kurb',sx,-1.736,bottom+h*.5-.069,1.805,.916,.138)
            g.box('Pavement',sx,1.145,bottom+h-.074,2.16,.917,.148)
            for direction in [-1,1]:
                p=0 if direction==-1 else 1
                g.pipe('Iron',(sx,.698,bottom+.871+h*p),(sx,-1.284,bottom+h*.5+.864),.023)
                for n in range(8):
                    g.box('Casement',sx,.571-.243*n,bottom+.394+h*(p-direction*(n+1)/16),.017,.026,.91)
            if f<floors:
                k=['Parapet','Old cream','Stained','Putty'][(f+side)%4]
                g.box(k,sx,-2.212,bottom+h+1.348,1.976,.106,2.70)
                for ss in [-1,1]:
                    g.box(k,sx+.946*ss,-.74,bottom+h+.442,.12,2.93,.884)
                    g.box(k,sx+.946*ss,-.74,bottom+h+2.413,.12,2.93,.532)
                    for iy in [-2.048,-.73,.518]:
                        g.box(k,sx+.946*ss,iy,bottom+h+1.522,.12,.302,1.299)
                    for l in range(20):
                        g.box('Iron',sx+.946*ss,-1.865+l*.123,bottom+h+1.542,.022,.022,1.398)
        g.box('Galv',sx,-.75,bottom+h+2.316,2.241,3.59,.072)
        for dx in [-.945,.945]:
            for dy in [-2.145,.47]:g.box('Iron',sx+dx,dy,bottom+h+1.149,.054,.054,2.298)
        for j in range(floors):
            z=2.96+j*2.677
            g.box('Parapet',x,7.711,z+2.596,4.044,12.14,.16)
            g.box('Putty',side*4.947,7.691,z+1.269,.126,12.26,2.57)
            k=prng.choice(['Old cream','Parapet','Sea green','Stained'])
            for x0,x2 in [(1.186,2.142),(3.56,5.103)]:
                g.box(k,side*(x0+x2)/2,1.688,z+1.282,x2-x0,.139,2.61)
            g.box(k,side*2.85,1.688,z+2.335,1.422,.142,.508)
            g.box('Stained',side*3.15,1.564,z+2.53,3.87,.202,.201)
            for y in [5.569,9.613]:g.box('Putty',side*3.671,y,z+1.29,2.57,.147,2.62)
            for y in [4.093,8.142,12.16]:
                g.box('Putty',side*2.398,y,z+1.29,.107,2.90,2.6)
                g.box('Putty',side*2.398,y-1.96,z+2.321,.107,1.044,.485)
                g.box('Oak',side*4.321,y+.413,z+.17,1.073,1.87,.34)
                g.box(prng.choice(['Lint','Sea green','Putty']),side*4.32,y+.413,z+.401,1.039,1.819,.128)
            for y in [3.632,7.627,11.626]:
                k=prng.choice(['Stained','Off-white','Parapet','Old cream','Putty'])
                portal=j in (1,3,5) and y<10
                delta=(.54 if y<5 else -.54) if portal else 0
                g.box(k,side*1.228,y-delta/2,z+.44,.139,3.997-abs(delta),.88)
                g.box(k,side*1.228,y,z+2.434,.139,3.997,.354)
                for jj in [-1,1]:
                    gap=abs(delta) if delta*jj>0 else 0.
                    g.box(k,side*1.228,y+(1.447-gap/2)*jj,z+1.566,.139,1.102-gap,1.391)
                u=Unit(side*1.222,y,-pi*.5*side)
                grille(u,0,.05,z+1.56,1.85,1.426)
                u.box('Glass pane',0,.136,z+1.566,1.83,.015,1.37)
                u.box('Stained',0,-.113,z+.829,2.053,.452,.096)
                u.bake('Steel casement',clane)
            for x1 in [x-.982,x+.984]:
                g.box(k,x1,13.67,z+.43,1.97,.15,.86)
                g.box(k,x1,13.67,z+2.415,1.97,.15,.42)
                for a in [-1,1]:g.box(k,x1+a*.823,13.67,z+1.545,.32,.141,1.452)
                grille(g,x1,13.74,z+1.54,1.37,1.414)
                g.box('Glass pane',x1,13.624,z+1.534,1.353,.024,1.366)
                g.box('Deck',x1,14.074,z+.07,1.912,.942,.14)
                grille(g,x1,14.47,z+1.172,1.914,2.133,'Old steel')
                g.box('Galv',x1,14.205,z+2.352,1.956,1.136,.058)
        g.box('Parapet',x,13.658,z+2.943,3.94,.137,.79)
        for y in [2.664,8.067,12.726]:
            conduit(g,(side*1.039,y,2.92),(side*1.039,y,z+2.889),.057,'Old steel',floors*3)
    for z in [5.637,10.991,16.345]:
        g.box('Stained',0,5.678,z-.087,2.47,1.557,.174)
        for dy in [-.736,.736]:
            g.box('Iron',0,5.678+dy,z+.946,2.46,.051,.062)
            for q in range(-7,8):g.box('Old steel',q*.155,5.678+dy,z+.473,.019,.019,.952)
    g.bake('Residential frontage above the market',clane)
def exit_passage():
    g=Unit()
    for y in (15.931,21.904):
        g.box('Stained',0,y,2.868,2.68,.183,.264)
    g.box('Galv',0,18.918,2.993,2.641,6.092,.062)
    for x in [-1.158,1.111]:
        g.box('Putty',x,18.91,1.493,.123,6.17,2.986)
        g.box('Parapet',x-(.072 if x>0 else -.072),18.91,.26,.049,6.183,.519)
        conduit(g,(x*.853,15.93,2.496),(x*.853,21.721,2.496),.044,'PVC',7)
        conduit(g,(x*.853,21.721,-.007),(x*.853,21.721,3.004),.049,'PVC',4)
    g.box('Pavement',0,18.9,-.051,2.514,6.12,.105)
    for n in range(7):
        g.loop('Black flex',(-1.24,16.21+.06*n,2.87),(1.21,16.198+.076*n,2.766),prng.uniform(.25,.56),.011)
    for x in (-.866,-.754,-.564):
        g.loop('Old steel',(x,15.56,2.693),(x+.07,22.238,2.716),.28,.013)
    g.pivot(-1.071,18.933,pi/2)
    g.label('Notice',.123,-.026,1.412,.267,.345)
    cabinet(g,-.986,-.033,1.693)
    g.pivot()
    cases(g,-.726,20.07,.001,2)
    bucket(g,.761,21.39,.001,.174)
    bucket(g,1.375,22.6,-.013,.168,'Olive glaze')
    g.bake('Side entrance and short roof',clane,.002)
    tube(.18,18.22,2.832,.876,7.2,pi/2,hang=.143)

def build():
    tile_floor();walls();service();exit_passage();upper()
    p=root/'world/shops.blend'
    if p.exists():
        cols=contents(p)
        for name,x,y,a,k in shops:instance(cols[name],name,cmarket,x,y,.009,a)
