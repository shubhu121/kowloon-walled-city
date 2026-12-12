from math import sin,cos,pi,exp
from mathutils import Vector as V,Matrix
import bpy, random

def paint(name,color,rough=.65,grain=0,gloss=False):
    if name in bpy.data.materials:return bpy.data.materials[name]
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=(*color,1)
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Roughness'].default_value=rough
    if gloss:
        p.inputs['Coat Weight'].default_value=.45
        p.inputs['Coat Roughness'].default_value=.18
    if grain:
        n=m.node_tree.nodes.new('ShaderNodeTexNoise')
        n.location=(-570,50)
        n.inputs['Scale'].default_value=grain
        n.inputs['Detail'].default_value=2.9
        b=m.node_tree.nodes.new('ShaderNodeBump')
        b.location=(-240,-100)
        b.inputs['Strength'].default_value=.45
        b.inputs['Distance'].default_value=.00068
        m.node_tree.links.new(n.outputs[0],b.inputs['Height'])
        m.node_tree.links.new(b.outputs[0],p.inputs['Normal'])
    return m

class Shape:
    def __init__(self):
        self.verts=[]
        self.faces=[]
        self.mats=[]
        self.idx=[]
    def grid(self,N,M,fn,mat,wrap=False):
        offset=len(self.verts)
        for j in range(M+1):
            for i in range(N if wrap else N+1):
                self.verts.append(tuple(fn(i/N,j/M)))
        step=N if wrap else N+1
        for j in range(M):
            for i in range(N):
                a,b=offset+j*step+i,offset+j*step+((i+1)%step)
                self.faces.append((a,b,b+step,a+step))
                m=mat((i+.5)/N,(j+.5)/M) if callable(mat) else mat
                if m not in self.mats:self.mats.append(m)
                self.idx.append(self.mats.index(m))
    def lathe(self,profile,mat,N=88,center=(0,0,0)):
        def sample(u,v):
            radius,z=profile[round(v*(len(profile)-1))]
            return (center[0]+radius*cos(2*pi*u),center[1]+radius*sin(2*pi*u),center[2]+z)
        self.grid(N,len(profile)-1,sample,mat,True)
    def pole(self,start,end,r0,r1,mat,n=10):
        p=V(start);q=V(end)
        a,b=(q-p).normalized(),(q-p).orthogonal().normalized()
        c=a.cross(b).normalized()
        def sample(u,v):
            return p.lerp(q,v)+(b*cos(u*2*pi)+c*sin(u*2*pi))*(r0+(r1-r0)*v)
        self.grid(n,1,sample,mat,True)
    def make(self,col,name,location=(0,0,0),thickness=0):
        m=bpy.data.meshes.new(name)
        m.from_pydata(self.verts,[],self.faces)
        for mat in self.mats:m.materials.append(mat)
        m.polygons.foreach_set('material_index',self.idx)
        m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
        ob=bpy.data.objects.new(name,m)
        col.objects.link(ob)
        ob.rotation_mode='QUATERNION'
        ob.location=location
        if thickness:
            so=ob.modifiers.new('Selvedge','SOLIDIFY')
            so.thickness=thickness
            so.offset=0
        return ob

def dish(col):
    ceramic=paint('Porcelain · warm glaze',(.55,.60,.54),.26,0,True)
    blue=paint('Porcelain · blue wash',(.016,.062,.215),.23,0,True)
    gold=paint('Stock · sesame',(.28,.103,.023),.16,35,True)
    green=paint('Stock · chives',(.084,.196,.019),.38)
    tan=paint('Stock · curd',(.55,.359,.169),.34)
    s=Shape()
    s.lathe([(.001,.003),(.055,.003),(.055,.0001),(.064,.0001),(.065,.009),(.072,.012),(.095,.031),(.111,.054),(.118,.074),(.120,.077),(.122,.082),(.122,.084),(.122,.088),(.122,.091),(.119,.092),(.116,.090),(.116,.086),(.115,.083),(.114,.08),(.113,.078),(.107,.060),(.093,.038),(.068,.019),(.001,.018)],lambda u,v:blue if int(v*23) in (8,10,13,17,19) or (int(v*23)==7 and ((u*41)%1)<.42) else ceramic)
    s.lathe([(.11,.064),(.107,.063),(.099,.063),(.083,.063),(.068,.062),(.001,.062)],gold)
    rng=random.Random(112)
    for i in range(32):
        a=rng.uniform(0,6.28);d=rng.uniform(.013,.096)
        center=V((d*cos(a),d*sin(a),.0628))
        end=center+V((rng.uniform(-.014,.014),rng.uniform(-.006,.006),.0004))
        s.pole(center,end,.002,.0015,green if i%3 else tan)
    s.make(col,'Wai · broth bowl',(.005,-.401,.84))
    wood=paint('Bamboo · lacquer',(.22,.083,.021),.38,47,True)
    trim=paint('Bamboo · stain',(.078,.016,.009),.35)
    s=Shape()
    s.lathe([(.002,-.016),(.012,-.013),(.016,-.007),(.017,0),(.015,.012),(.006,.033),(.005,.109),(.006,.18),(.006,.201),(.006,.205),(.006,.22),(.005,.221),(.0003,.221)],lambda u,v:trim if .685<v<.79 else wood,26)
    return s.make(col,'Wai · stirring paddle')

def cloth(col,large):
    hem=paint('Cotton · overlock',(.56,.49,.37),.87,167)
    dye=paint('Cotton · indigo',(.027,.094,.126),.79,165)
    body=paint('Cotton · worn',(.32,.30,.24),.86,156) if not large else paint('Cotton · jade',(.154,.347,.323),.82,171)
    towel=Shape()
    def p(u,v):
        if large:
            x=(u-.5)*(.344+.029*v+.018*v*sin(v*6))+.018*v*v
            y=(.007+v*.017)*sin(20*u+v*2.5)+.006*cos(u*38-v*2)+.012*sin(v*10)*sin(u*pi)
            z=-v*.335-.039*sin(pi*u)**2*(1-.5*v)+.01*sin(u*13+v*3)*v
            return x,y,z
        x=(u-.5)*(.192+.009*sin(23*v)+.017*sin(11*v))
        y=(v-.5)*.206+.011*cos(u*10+2.)+.005*sin(u*18)
        z=.011+.0035*cos(12*u-v*15)+.003*sin(v*32+u*22)+.002*sin(u*30)*cos(4*v)
        z+=.011*exp(-((u-.11-.035*sin(v*8))/.065)**2)
        return x,y,z
    def m(u,v):
        a=min(u,1-u);b=min(v,1-v)
        if min(a,b)<.022:return hem
        if .056<b<.08 or .098<b<.119:return dye
        return body
    towel.grid(60,72,p,m)
    if not large:
        towel.grid(48,38,lambda u,v:((u-.5)*.193+.005*sin(v*10),(v-.5)*.207+.007*cos(u*17),.004+.001*sin(u*22+v*14)),m)
    return towel.make(col,('Lam · hand towel' if large else 'Chau · counter rag'),thickness=.003 if large else .006)

def vegetables(col):
    rng=random.Random(38)
    bamboo=[paint('Bamboo · reed '+str(i),t,.71,96) for i,t in enumerate([(.257,.142,.052),(.34,.20,.09),(.174,.071,.023),(.44,.253,.091)])]
    s=Shape()
    s.lathe([(.001,.0002),(.082,.0002),(.10,.003),(.139,.046),(.149,.067),(.149,.071),(.144,.071),(.127,.043),(.094,.008),(.002,.008)],bamboo[0])
    for i in range(9):
        r=.101+.006*i
        z=.004+i*.0078
        s.lathe([(r+.0034*cos(k*pi/5),z+.004*sin(k*pi/5)) for k in range(11)],lambda u,v:bamboo[(i+int(u*35))%2],120)
    for i in range(42):
        a=i*2*pi/42
        def stave(u,v):
            ang=a+.06*(u-.5)+.04*v
            r=.102+.049*v+.0032*sin(v*8*pi)
            return r*cos(ang),r*sin(ang),.003+v*.067
        s.grid(2,18,stave,bamboo[i%4])
    s.lathe([(.149+.005*cos(k*pi/6),.068+.005*sin(k*pi/6)) for k in range(13)],lambda u,v:bamboo[int((u*150+v))%2],220)
    s.make(col,'Yan · woven tray',(.0,-.395,.84))
    greens=[paint('Greens · leaf '+str(i),t,.49,73) for i,t in enumerate([(.041,.144,.028),(.084,.24,.045),(.104,.295,.022),(.051,.165,.014),(.12,.253,.043)])]
    stem=paint('Greens · inner stalk',(.39,.508,.102),.4,58)
    tip=paint('Greens · pale',(.49,.61,.25),.53,42)
    def bunch(shape,p,axis,width=1):
        axis=V(axis).normalized()
        b=axis.cross(V((0,0,1))).normalized()
        c=b.cross(axis)
        start=p-axis*.068
        shape.pole(start,p+axis*.049,.006,.004,tip)
        for i in range(8):
            u0=rng.uniform(-.025,.025)*width
            v0=rng.uniform(-.023,.036)*width
            end=p+axis*rng.uniform(.088,.145)+b*u0+c*v0
            mid=p.lerp(end,.51)
            shape.pole(start,mid,.003,.002,stem,7)
            edge=rng.uniform(.009,.023)*width
            def leaf(u,v):
                pt=p.lerp(end,v)
                pt+=b*(u-.5)*2*edge*(sin(v*3.115)**.63)
                pt+=c*(.015*sin(v*pi)+.016*(u-.5)**2*sin(v*pi)+.002*sin(v*20+u*3))
                return pt
            shape.grid(6,14,leaf,rng.choice(greens))
            shape.pole(p,mid+c*.015,.0018,.001,stem,6)
    s=Shape()
    for i in range(7):
        a=i*.64-.8
        bunch(s,V((-.019+.018*sin(a),-.067+.022*i,.065+.003*i)),(1,rng.uniform(-.35,.35),.11),.86)
    for i in range(4):
        a=i*1.8
        bunch(s,V((.007+.013*sin(a),-.046+.029*i,.077+.004*i)),(-1,rng.uniform(-.35,.35),.06),.9)
    for i,p in enumerate(s.verts):
        x,y,z=p
        dist=max(.002,(x*x+y*y)**.5)
        limit=.085+.67*min(.078,z)
        if z<.077 and dist>limit:s.verts[i]=(x*limit/dist,y*limit/dist,z)
    s.make(col,'Yan · greens',(.0,-.395,.84),.0005)
    s=Shape()
    bunch(s,V((.017,0,0)),(1,0,.075))
    return s.make(col,'Yan · choi sum',thickness=.0005)

def build(col):
    name=col.name[3:]
    if name=='Chau':return cloth(col,False)
    if name=='Yan':return vegetables(col)
    if name=='Lam':return cloth(col,True)
    if name=='Wai':return dish(col)
