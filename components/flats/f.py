import bpy as b,math,random as r,os,sys
from math import pi,cos,sin,sqrt,atan2
from mathutils import Vector as V,Matrix as M
import numpy as np
r.seed(1989)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
U=r.uniform;P=r.choice;T=pi*2
def c(h):
    return tuple((x/255)**2.2 for x in bytes.fromhex(h))+(1,)
def mat(n,h,k=0.0,scale=6,rough=.54,met=0,bump=0,grain=None,em=0):
    m=b.data.materials.new('HK • '+n); m.diffuse_color=c(h);m.use_nodes=True
    a=m.node_tree.nodes;L=m.node_tree.links.new;bs=a.get('Principled BSDF')
    def setv(i,v):bs.inputs[i].default_value=v
    setv('Base Color',c(h));setv('Roughness',rough);setv('Metallic',met)
    if em:setv('Emission Color',c(h));setv('Emission Strength',em)
    if k:
        v=a.new('ShaderNodeTexCoord').outputs['Object']
        if grain:
            g=a.new('ShaderNodeVectorMath');g.operation='MULTIPLY';g.inputs[1].default_value=grain;L(v,g.inputs[0]);v=g.outputs[0]
        no=a.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=scale;no.inputs['Detail'].default_value=5;no.inputs['Roughness'].default_value=.72;L(v,no.inputs[0])
        ramp=a.new('ShaderNodeValToRGB');lo,hi=ramp.color_ramp.elements
        lo.position=.29;hi.position=.68;lo.color=tuple(z*(1-k) for z in c(h)[:3])+(1,);hi.color=c(h)
        L(no.outputs[0],ramp.inputs[0]);L(ramp.outputs[0],bs.inputs['Base Color'])
        if bump:
            bp=a.new('ShaderNodeBump');bp.inputs['Distance'].default_value=bump;bp.inputs['Strength'].default_value=.48
            L(no.outputs[0],bp.inputs['Height']);L(bp.outputs[0],bs.inputs['Normal'])
    return m
wall=mat('Damp lime','ddc697',.87,2,.91,0,.009)
ce=mat('Smoked ceiling','d8d0b3',.65,3,.85,0,.004)
deep=mat('Jade distemper','589286',.77,4,.76,0,.007)
pale=mat('Old eggshell','b3c2ad',.76,2,.9,0,.006)
brick=mat('Rusty red ochre','aa6245',.74,4,.83,0,.008)
oak=mat('Elm','bb7b46',.7,7,.41,0,.001,(1,9,14))
teak=mat('Sapelly veneer','844229',.78,5,.45,0,.002,(17,15,1))
dark=mat('Lacquered rosewood','542f25',.65,6,.32,0,.001,(1,8,13))
ply=mat('Scrap plywood','b08456',.65,5,.84,0,.004,(1,5,10))
pipe=mat('Galvanised pipe','838276',.85,23,.51,.47,.001)
steel=mat('Brushed steel','c2c4bb',.42,65,.29,.8,.0001)
iron=mat('Seasoned iron','363738',.5,21,.49,.55,.001)
gold=mat('Dull brass','e5af57',.45,19,.31,.62)
black=mat('Bakelite','232322',.3,14,.29)
white=mat('Ivory ABS','e5d9b8',.25,16,.35)
cer=mat('Porcelain','f2edda',.15,9,.18)
paper=mat('Newsprint','efe0ba',.29,75,.83)
blue=mat('Cobalt','2e4d79',.25,12,.32)
mint=mat('Enamel','75b7a3',.38,8,.31)
red=mat('Vermilion','c82419',.22,8,.36)
pink=mat('Candy pink','eb8671',.32,13,.36)
yellow=mat('Marigold','e7ab30',.22,7,.36)
teal=mat('Peacock','2a8688',.32,13,.32)
brown=mat('Soy glass','472416',.42,18,.17,.21)
green=mat('Bottle','246049',.27,8,.19,.19)
mud=mat('Cement','5a5650',.56,34,.9,0,.002)
tan=mat('Kraft','bb8e5c',.47,31,.88,0,.0008)
fabric=[mat('Cotton '+h,h,.47,142,.87,0,.0014) for h in ['d7c7aa','818eab','7e3440','516958','dea361','224261','e4a899','5c9092','494246','e7e3ce']]
floor1=[mat('Chipped terrazzo '+h,h,.64,135,.42,0,.0007) for h in ['989482','9d9786','85877f','a5a293','6d3431','747066','656b63','bcaa8c']]
tiles=[mat('Kitchen glaze '+h,h,.31,16,.26,0,.0006) for h in ['dcd7bd','d7d8c6','ccd0b9','cbc5a6','bdb698']]
flu=mat('Daylight 40','e7fff3',em=5)
hot=mat('Tungsten','ffbd68',em=6)
led=mat('Pilot','ff330a',em=2)
gingham=mat('Red gingham table oilcloth','efe6c8',.29,146,.37,0,.0004)
def gingham_print(m):
    a=m.node_tree.nodes;L=m.node_tree.links.new;bs=a.get('Principled BSDF')
    v=a.new('ShaderNodeTexCoord').outputs['Object']
    for ax in ['X','Y']:
        wave=a.new('ShaderNodeTexWave');wave.bands_direction=ax;wave.inputs['Scale'].default_value=6.4;wave.inputs['Distortion'].default_value=.43;wave.inputs['Detail Scale'].default_value=3
        L(v,wave.inputs[0])
        ramp=a.new('ShaderNodeValToRGB');lo,hi=ramp.color_ramp.elements
        lo.position=.629;hi.position=.696;lo.color=(0,0,0,1);hi.color=(.69,.69,.69,1)
        L(wave.outputs[0],ramp.inputs[0])
        blend=a.new('ShaderNodeMixRGB');blend.blend_type='MULTIPLY'
        L(ramp.outputs[0],blend.inputs[0]);L(bs.inputs['Base Color'].links[0].from_socket,blend.inputs[1])
        blend.inputs[2].default_value=c('c15949');L(blend.outputs[0],bs.inputs['Base Color'])
gingham_print(gingham)
def grime(m):
    a=m.node_tree.nodes;L=m.node_tree.links.new;bs=a.get('Principled BSDF')
    no=a.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=3.3;no.inputs['Detail'].default_value=8;no.inputs['Roughness'].default_value=.73
    L(a.new('ShaderNodeTexCoord').outputs['Object'],no.inputs[0])
    ramp=a.new('ShaderNodeValToRGB');lo,hi=ramp.color_ramp.elements
    lo.position=.58;hi.position=.68;lo.color=(0,0,0,1);hi.color=(.68,.68,.68,1)
    L(no.outputs[0],ramp.inputs[0])
    blend=a.new('ShaderNodeMixRGB');blend.blend_type='MULTIPLY'
    L(ramp.outputs[0],blend.inputs[0]);L(bs.inputs['Base Color'].links[0].from_socket,blend.inputs[1])
    blend.inputs[2].default_value=c('735032');L(blend.outputs[0],bs.inputs['Base Color'])
for m in [wall,ce,pale,deep,brick,oak,teak,mint,white,ply,*tiles,*floor1]:grime(m)
font=b.data.fonts.load('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc')
def zone(n,x=0,y=0,z=0,a=0):
    global name,A,B
    name=n;A=M.Rotation(a,3,'Z');B=V((x,y,z))
def world(v):return A@V(v)+B
def mesh(verts,faces,m,e=0,smooth=False):
    d=bufs.setdefault((name,e),([],[],[],{},[]))
    off=len(d[0]);idx=d[3].setdefault(m,len(d[3]))
    d[0].extend(world(v) for v in verts)
    d[1].extend(tuple(i+off for i in f) for f in faces)
    d[2].extend([idx]*len(faces));d[4].extend([smooth]*len(faces))
def finish():
    for (n,e),(v,f,idx,ms,sm) in bufs.items():
        me=b.data.meshes.new(n);me.from_pydata(v,[],f);me.update()
        for m in ms:me.materials.append(m)
        me.polygons.foreach_set('material_index',np.array(idx,dtype=np.int32))
        me.polygons.foreach_set('use_smooth',np.array(sm,dtype=bool))
        ob=b.data.objects.new(n,me);col.objects.link(ob)
        if e:
            mod=ob.modifiers.new('Soft light on edges','BEVEL');mod.width=e;mod.segments=2;mod.harden_normals=True
            mod=ob.modifiers.new('Furniture normals','WEIGHTED_NORMAL')
def box(x,y,z,w,d,h,m,e=.003,a=0,t=0):
    rot=M.Rotation(a,3,'Z')@M.Rotation(t,3,'X')
    vs=[rot@V((i*w*.5,j*d*.5,k*h*.5))+V((x,y,z)) for k in [-1,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    mesh(vs,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m,e)
def lat(x,y,z,points,m,N=20,axis=(0,0,1),cap=True):
    R=V((0,0,1)).rotation_difference(V(axis).normalized())
    vs=[V((x,y,z))+R@V((rad*cos(T*i/N),rad*sin(T*i/N),h)) for (h,rad) in points for i in range(N)]
    fs=[(i+j*N,(i+1)%N+j*N,(i+1)%N+(j+1)*N,i+(j+1)*N) for j in range(len(points)-1) for i in range(N)]
    if cap:fs.extend([tuple(reversed(range(N))),tuple(range(len(vs)-N,len(vs)))])
    mesh(vs,fs,m,0,True)
def cyl(x,y,z,rad,h,m,n=18):lat(x,y,z,[(-h*.5,rad),(h*.5,rad)],m,n)
def rod(p,q,rad,m,n=10):
    v=V(q)-V(p);lat(*p,[(0,rad),(v.length,rad)],m,n,v)
def wire(pts,rad,m,n=8):
    for p,q in zip(pts,pts[1:]):rod(p,q,rad,m,n)
def ball(x,y,z,w,d,h,m,n=16):
    vs=[(x+w*cos(i*T/n)*cos(j*pi/10),y+d*sin(i*T/n)*cos(j*pi/10),z+h*sin(j*pi/10)) for j in range(-5,6) for i in range(n)]
    mesh(vs,[(i+j*n,(i+1)%n+j*n,(i+1)%n+(j+1)*n,i+(j+1)*n) for i in range(n) for j in range(10)],m,0,True)
def ring(x,y,z,R,w,m,front=False,n=32):
    lat(x,y,z,[(w*sin(T*i/8),R+w*cos(T*i/8)) for i in range(9)],m,n,(0,1,0) if front else (0,0,1),False)
def text(x,y,z,string,w,h,m,a=0):
    cu=b.data.curves.new('print','FONT');cu.font=font;cu.body=string;cu.align_x='CENTER';cu.align_y='CENTER';cu.fill_mode='FRONT';cu.resolution_u=3
    ob=b.data.objects.new('Print',cu);col.objects.link(ob)
    me=b.data.meshes.new_from_object(ob)
    vs=[v.co.copy() for v in me.vertices]
    if vs:
        l=min(v.x for v in vs);rt=max(v.x for v in vs);bt=min(v.y for v in vs);tp=max(v.y for v in vs)
        mesh([((v.x-(l+rt)/2)*w/(rt-l)*cos(a)+x,(v.x-(l+rt)/2)*w/(rt-l)*sin(a)+y,(v.y-(bt+tp)/2)*h/(tp-bt)+z) for v in vs],[p.vertices[:] for p in me.polygons],m)
    b.data.objects.remove(ob,do_unlink=True);b.data.meshes.remove(me);b.data.curves.remove(cu)
def lamp(x,y,z,w,d,power,tint):
    data=b.data.lights.new(name,'AREA');data.energy=power;data.color=tint;data.shape='RECTANGLE';data.size=w;data.size_y=d
    ob=b.data.objects.new(name,data);col.objects.link(ob);ob.location=world((x,y,z));ob.rotation_euler=A.to_euler()
def tube(x,y,z,length,power,tint=(.8,1,.9)):
    box(x,y,z,length,.11,.047,white)
    for i in [-1,1]:box(x+i*(length/2-.02),y,z-.036,.032,.1,.063,white)
    for yy in [-.023,.023]:rod((x-length/2+.035,y+yy,z-.047),(x+length/2-.035,y+yy,z-.047),.014,flu)
    lamp(x,y,z-.067,length-.07,.092,power,tint)
def shell(k):
    zone('01 • Tread and terrazzo')
    box(0,1.75,.009,4.1,3.50,.018,mud,0)
    for i in range(16):
        for j in range(14):
            x=(i-7.5)*.249;y=(j+.5)*.245
            m=P(floor1[:4]) if not k else P(floor1[5:7]) if (i+j)%2 else floor1[7]
            if i in [1,14] or j in [1,12]:m=floor1[4 if k else 5]
            box(x,y,.021,.246,.242,.009,m,.001)
    zone('02 • Damp masonry')
    for i in [-1,1]:
        for h,z,m in [(.99,.50,deep if not k else brick),(1.46,1.72,wall if not k else pale),(.105,.06,mud),(.033,1,oak if k else mint)]:
            box(i*(2.014 if h>.2 else 1.978),1.75,z,.072 if h>.2 else .014,3.50,h,m,0)
            if i>0:box(0,3.46 if h>.2 else 3.42,z,4.1,.08 if h>.2 else .018,h,m,0)
    box(0,1.75,2.485,4.10,3.50,.07,ce,0)
    for y in [.27,2.9]:box(0,y,2.375,3.96,.155,.15,wall)
    zone('03 • Wiring and freshwater')
    for i in [-1,1]:
        x=i*1.904
        cyl(x,3.33,1.24,.043,2.42,pipe)
        for z in [.17,1.24,2.12,2.27]:cyl(x,3.33,z,.054,.051,iron)
        for j in range(3):
            z=2.12+j*.047
            rod((x,.01,z),(x,3.33,z),.013,pipe)
            wire([(x,3.33,z),(x*.94,3.36,z),(.57,3.375,z-.086),(-.71,3.36,z-.017),(-x,3.36,z)],.006,black)
    for y in [.54,1.32,2.36]:
        for sign in [-1,1]:box(sign*1.926,y,2.16,.075,.05,.19,iron)
    zone('04 • Fluorescent')
    wire([(-1.902,1.33,2.17),(-1.8,1.34,2.416),(-.13,1.34,2.416)],.009,black)
    tube(-.13,1.34,2.393,1.2,19,(.79,1,.84) if not k else (.96,.93,.73))
def parcel(x,y,z,w,d,h):
    m=P([ply,tan,tan,oak]);box(x,y,z+h/2,w,d,h,m,.007)
    box(x,y,z+h-.024,w+.009,d+.01,.05,m)
    for xx in [-w*.29,w*.29]:box(x+xx,y,z+h/2,.018,d+.014,h+.013,paper,.001)
    box(x,y-d/2-.003,z+h*.4,w*.29,.008,h*.32,paper,.001)
    for i in range(3):box(x-.012,y-d/2-.008,z+h*.39+i*.012,w*.18,.002,.005,iron,0)
def jar(x,y,z,kind=0):
    if kind==2:
        h=U(.108,.2);box(x,y,z+h/2,.085,.109,h,P([yellow,white,paper,red,mint,blue]))
        box(x,y-.056,z+h*.62,.08,.003,.031,P([red,blue,white]),0)
        for i in range(3):box(x-.006,y-.056,z+h*.24+i*.008,.051,.003,.004,iron,0)
        return
    R=U(.031,.046);h=U(.17,.29) if kind else U(.081,.155)
    m=P([brown,green,brown,iron]) if kind else P([steel,paper,brown,white,mint,steel,cer])
    lat(x,y,z,[(0,R*.87),(.008,R),(h*.62,R),(h*.75,R*.86 if not kind else R*.46),(h,R*.85 if not kind else R*.4)],m,14)
    cyl(x,y,z+h,R*(.5 if kind else 1),.022,P([red,gold,white,yellow,blue]),14)
    cyl(x,y,z+h*.36,R+.001,h*.45,P([yellow,red,paper,cer,mint,blue]),14)
    for j in [.18,.52]:cyl(x,y,z+h*j,R+.0017,.004,P([gold,paper,red]),14)
    box(x,y-R-.001,z+h*.36,.031,.004,.021,P([red,cer,blue]),0)
def bowl(x,y,z,R=.079,m=cer):
    lat(x,y,z,[(0,.4*R),(.12*R,.4*R),(.2*R,.61*R),(.53*R,.91*R),(.86*R,R),(.87*R,R*.95),(.52*R,R*.85),(.22*R,.46*R)],m)
    ring(x,y,z+.8*R,R*.99,.003,blue if m==cer else white)
def thermos(x,y,z,m):
    lat(x,y,z,[(0,.076),(.026,.082),(.244,.082),(.277,.06),(.29,.043)],m)
    for h in [.03,.238,.252]:ring(x,y,z+h,.081 if h<.24 else .076,.004,gold)
    cyl(x,y,z+.32,.051,.067,white);ring(x,y,z+.287,.051,.004,steel)
    wire([(x+.067,y,z+.24),(x+.12,y,z+.223),(x+.12,y,z+.10),(x+.078,y,z+.096)],.012,white)
    for i in range(5):
        a=i*T/5;ball(x+.022*cos(a),y-.081,z+.14+.024*sin(a),.01,.003,.012,paper,8)
def mug(x,y,z,m):
    lat(x,y,z,[(0,.036),(.086,.043),(.09,.039),(.009,.032)],m)
    ring(x,y,z+.088,.042,.0025,black)
    ring(x+.048,y,z+.047,.023,.006,m,True,16)
def cooker(x,y,z):
    cyl(x,y,z+.019,.127,.038,black)
    lat(x,y,z,[(.032,.13),(.049,.15),(.187,.15),(.201,.137)],white,28)
    for h in [.056,.165,.183]:ring(x,y,z+h,.15,.003,mint)
    lat(x,y,z,[(.195,.149),(.211,.154),(.226,.104),(.232,.03)],steel,32)
    cyl(x,y,z+.247,.032,.035,black)
    box(x,y-.151,z+.085,.067,.024,.075,white,.008)
    box(x,y-.167,z+.09,.045,.021,.018,iron)
    box(x,y-.167,z+.064,.014,.004,.008,led)
    for i in [-1,1]:
        box(x+i*.172,y,z+.15,.071,.076,.029,black,.007)
        for j in range(5):
            a=j*T/5;ball(x+i*.083+.011*cos(a),y-.125+i*.008*cos(a),z+.106+.013*sin(a),.006,.004,.008,red,8)
def kettle(x,y,z):
    lat(x,y,z,[(0,.093),(.02,.115),(.112,.11),(.149,.072),(.156,.078),(.164,.068),(.17,.02)],steel,28)
    ring(x,y,z+.154,.075,.004,iron)
    cyl(x,y,z+.179,.022,.024,black)
    lat(x-.075,y,z+.05,[(0,.041),(.052,.027),(.11,.017),(.133,.02)],steel,18,(-.087,0,.107))
    pts=[(x+.104*cos(i*pi/16),y,z+.115+.193*sin(i*pi/16)) for i in range(17)]
    wire(pts,.007,iron)
    wire(pts[4:13],.014,black)
def basin(x,y,z,m,R=.19):
    lat(x,y,z,[(0,R*.78),(.03,R*.86),(R*.59,R),(R*.62,R*.98),(.021,R*.77)],m,24)
    ring(x,y,z+R*.6,R,.008,m)
def clock(x,y,z,R):
    rod((x,y,z),(x,y-.056,z),R,dark,48);ring(x,y-.065,z,R*.93,.016,gold,True,48)
    rod((x,y-.056,z),(x,y-.068,z),R*.90,paper,48)
    for i in range(12):
        a=i*T/12
        rod((x+R*cos(a)*.71,y-.072,z+R*sin(a)*.71),(x+R*cos(a)*.84,y-.072,z+R*sin(a)*.84),.005,iron)
    for a,l,w,m in [(2.54,.52,.008,iron),(.84,.7,.005,black),(-1.43,.76,.003,red)]:
        rod((x,y-.076,z),(x+R*cos(a)*l,y-.076,z+R*sin(a)*l),w,m)
    ball(x,y-.082,z,.013,.007,.013,black)
def calendar(x,y,z):
    wire([(x-.13,y,z+.22),(x,y,z+.32),(x+.13,y,z+.22)],.002,black)
    box(x,y,z,.321,.012,.45,red)
    box(x,y-.015,z-.021,.28,.02,.283,paper)
    text(x,y-.01,z+.17,'一九八九年',.267,.048,yellow)
    text(x,y-.026,z+.089,'十一月',.129,.032,iron)
    text(x,y-.026,z-.016,'19',.17,.12,red)
    text(x,y-.026,z-.118,'星期日',.129,.033,iron)
    text(x,y-.01,z-.192,'恭喜發財',.211,.036,yellow)
    for xx in [x+.091,x-.091]:ball(xx,y-.024,z+.122,.008,.006,.008,steel)
def lucky(x,y,z):
    vs=[(x+.205*cos(i*pi/2),y,z+.205*sin(i*pi/2)) for i in range(4)]
    mesh(vs,[(0,1,2,3)],red)
    text(x,y-.003,z,'福',.188,.176,gold)
    wire(vs+[vs[0]],.004,gold)
def kitchen(k):
    zone('10 • Galley',-.27 if not k else -1.949,3.386 if not k else 1.294,0,k*pi/2)
    box(0,-.022,1.188,2.12,.036,.786,mud)
    for i in range(14):
        for j in range(5):
            box((i-6.5)*.15,-.042,.9+j*.15,.147,.016,.147,P(tiles) if j!=3 else mint,.001)
    box(0,-.3,.406,2.07,.55,.747,teak)
    box(0,-.303,.775,2.11,.584,.062,iron)
    for x in [-.827,-.416,0,.416,.827]:
        box(x,-.59,.426,.403,.034,.605,deep if k else oak)
        box(x,-.612,.426,.333,.012,.522,mint if k else ply)
        for j in range(3):box(x,-.623,.195+.033*j,.216,.009,.013,iron)
        box(x,-.63,.623,.124,.024,.026,steel)
    for x,w in [(-.989,.12),(.354,1.391)]:
        box(x,-.314,.814,w,.609,.048,steel)
    for y in [-.55,-.068]:box(-.633,y,.814,.596,.139,.048,steel)
    box(-.633,-.305,.807,.565,.35,.016,iron)
    for x in [-.94,-.33]:box(x,-.308,.84,.016,.35,.011,steel)
    wire([(-.72,-.062,1.47),(-.72,-.084,1.04),(-.72,-.267,1.04),(-.72,-.267,.99)],.015,steel)
    cyl(-.72,-.086,1.1,.027,.03,pipe)
    rod((-.77,-.086,1.105),(-.67,-.086,1.105),.009,red)
    for i in range(4):bowl(-.55,-.32,.816+.024*i)
    mug(-.862,-.425,.811,teal);jar(-.928,-.149,.838,1)
    box(.072,-.33,.898,.738,.456,.12,steel,.014)
    box(.072,-.558,.887,.728,.016,.073,iron)
    for x in [-.105,.249]:
        rod((x,-.551,.887),(x,-.59,.887),.028,black,16)
        box(x,-.594,.89,.007,.006,.031,white)
        cyl(x,-.323,.966,.095,.025,black)
        ring(x,-.323,.977,.121,.01,iron)
        for j in range(4):
            a=j*pi/2;box(x+.092*cos(a),-.323+.092*sin(a),.992,.081,.013,.027,iron,.003,a)
    x=.238 if k else -.106
    kettle(.144-x,-.323,1.005)
    lat(x,-.329,1.006,[(0,.066),(.018,.114),(.063,.182),(.12,.212),(.124,.205),(.06,.17),(.012,.068)],iron,32)
    ring(x,-.329,1.124,.212,.003,steel)
    rod((x,-.526,1.108),(x+.092,-.784,1.23),.017,dark,16)
    cooker(.78,-.355,.839);wire([(.78,-.29,.87),(.93,-.24,.842),(.928,-.07,.848),(.921,-.069,1.18)],.006,black)
    box(.921,-.076,1.177,.1,.027,.092,white)
    box(.921,-.098,1.177,.039,.026,.042,black)
    for i in range(5):jar(-.26+i*.115,-.118,.839,1)
    jar(.568,-.117,.839,0)
    box(.57,-.394,.895,.088,.098,.112,mint)
    for i in range(12):
        v=U(-.036,.036)
        rod((.57+v,-.393+U(-.031,.031),.923),(.57+v*1.5,-.387+U(-.043,.043),U(1.05,1.12)),.003,P([dark,oak,teak]))
    rod((-.368,-.138,1.457),(.956,-.138,1.457),.012,steel)
    for i in range(8):
        x=-.275+i*.139
        ring(x,-.138,1.454,.021,.004,pipe,True,12)
        if i==4:
            box(x,-.138,1.308,.125,.018,.228,oak,.008)
        elif i%2:
            rod((x,-.141,1.44),(x,-.141,1.249),.009,steel)
            ball(x,-.15,1.218,.04,.023,.052,steel)
        else:
            rod((x,-.141,1.44),(x,-.141,1.39),.006,steel)
            mug(x,-.145,1.306,P([mint,red,white]))
    for i in range(7):
        x=-.99+i*.066
        rod((x,-.205,1.376),(x+.021,-.205,1.376),.119,cer,24)
    for y in [-.307,-.123]:
        for z in [1.278,1.36]:rod((-1.025,y,z),(-.533,y,z),.006,steel)
        for x in [-1.023,-.535]:rod((x,y,1.266),(x,y,1.56),.008,steel)
    for x in [-.99,-.328,.94]:
        box(x,-.075,1.818,.043,.042,.896,teak)
        rod((x,-.087,1.414),(x,-.302,1.535),.013,iron)
    for zz in [1.55,1.884,2.183]:
        box(0,-.196,zz,2.142,.30,.038,oak)
        box(0,-.353,zz,.018+2.13,.025,.048,dark)
        if zz>2:
            for x in [-.827,-.34,.147,.672]:
                if x<.6:parcel(x,-.189,zz+.021,.446,.27,U(.132,.199))
                else:basin(x,-.182,zz+.023,red,.142)
            continue
        for i in range(9):
            x=-.924+i*.227
            t=P([0,1,2,3,4,5])
            if t<2:
                for j in range(r.randint(3,7)):bowl(x,-.21,zz+.02+.027*j,U(.081,.103))
            elif t==2:
                lat(x,-.207,zz+.02,[(0,.081),(.057,.096),(.142,.09),(.169,.06)],P([green,white,brown]),20)
                cyl(x,-.207,zz+.201,.069,.046,red)
            else:
                for dx in [-.049,.049]:jar(x+dx,U(-.269,-.18),zz+.019,P([0,0,1,2]))
    tube(-.304,-.29,1.503,.755,4.5,(1,.85,.62) if k else (.78,.97,1))
def cushion(x,y,z,w,d,h,m):
    vs=[];fs=[];n=32
    def p(v):return math.copysign(abs(v)**.36,v)
    for j in range(-5,6):
        a=j*pi/10
        for i in range(n):
            u=p(cos(i*T/n))*p(cos(a));v=p(sin(i*T/n))*p(cos(a))
            vs.append((x+u*w*.5,y+v*d*.5,z+h*.5*p(sin(a))*(.97+.042*cos(i*4.1+j))+.011*sin(3*u+v)))
    for j in range(10):
        for i in range(n):
            q=j*n+i;l=j*n+(i+1)%n
            fs.append((q,l,l+n,q+n))
    mesh(vs,fs,m,0,True)
def quilt(x,y,z,w,d,m,trim):
    n=36;h=23;vs=[]
    for j in range(h+1):
        t=j/h
        for i in range(n+1):
            u=i/n
            xx=x+w*(u-.5)+.022*cos(t*11+.3)+.01*sin(t*4)
            yy=y+d*(.5-min(t,.8)/.8)+.022*sin(u*13)+.01*cos(u*3)+min(0,.8-t)*.13
            zz=z+.013*cos(u*14+t*9)+.014*sin(u*29-t*4)+.007*sin(u*58+t*8)+.005*sin(u*29+.3)*cos(t*26)
            zz-=max(0,t-.8)*1.08
            vs.append((xx,yy,zz))
    for p in range(3):
        fs=[]
        for j in range(h):
            for i in range(n):
                if (1 if i in [1,3,n-2,n-4] else 2 if (i%6==0 or j%5==0) else 0)!=p:continue
                q=j*(n+1)+i;fs.append((q,q+n+1,q+n+2,q+1))
        mesh(vs,fs,[m,trim,fabric[0]][p],0,True)
def drape(x,y,z,w,h,m,fold=0):
    vs=[];fs=[];N=38;H=15
    for j in range(H+1):
        t=j/H
        for i in range(N+1):
            u=i/N
            f=sin(32*u+1.2*t)+.49*sin(49*u-2*t)
            b=sin(2.42*t)**5*fold
            vs.append((x+(u-.5)*w*(1-abs(b)*.65)+w*.32*b,y+.03*f+.02*sin(3*t)+.014*sin(u*13+5*t),z-h*t+.013*sin(9*u+2*t)+.014*f*t))
            if i*j:
                q=j*(N+1)+i;fs.append((q-N-2,q-1,q,q-N-1))
    mesh(vs,fs,m,0,True)
    if fold:box(x+w*.32*fold,y+.013,z-h*.65,w*.44,.084,.041,red,.012)
def bunks(k):
    zone('20 • Box beds',.198 if k else 1.94,3.358 if k else 2.224,0,0 if k else -pi/2)
    m=teak if k else pipe
    for x in [-1.038,1.038]:
        for y in [-.024,-.962]:box(x,y,1.208,.047,.05,2.36,m,.006)
        for z in [.59,1.51]:
            for h in [0,.113,.226]:
                rod((x,-.021,z+h),(x,-.963,z+h),.012,m)
    for i,z in enumerate([.41,1.338]):
        box(0,-.49,z,2.083,.952,.065,ply)
        box(0,-.988,z,2.097,.051,.107,m)
        cushion(0,-.494,z+.11,2.011,.931,.152,fabric[9 if i else 0])
        for x in [-.744,-.807]:cushion(x,-.594 if x<-.765 else -.417,z+(.291 if x<-.765 else .233),.371,.644,.113,fabric[0 if i else 6])
        quilt(.236,-.535,z+.202,1.352,1.015,fabric[[7,4,2,1][2*k+i]],fabric[9])
        cushion(.66,-.484,z+.265,.496,.848,.114,fabric[3 if i else 1])
        cushion(.66,-.484,z+.345,.512,.842,.091,fabric[0 if i else 3])
        for xx in [-.348,.21]:rod((xx,-.043,z+.029),(xx,-.975,z+.029),.013,iron)
    for h in [1.55,1.743]:
        rod((-.989,-.986,h),(.454,-.986,h),.017,m)
    rod((.454,-.986,1.354),(.454,-.986,1.744),.017,m)
    for i in range(6):rod((-.86+i*.224,-.986,1.373),(-.86+i*.224,-.986,1.741),.007,m)
    for x in [.532,.878]:rod((x,-1.162,.032),(x,-1.014,1.59),.02,pipe)
    for i in range(5):rod((.53,-1.148+i*.027,.183+i*.279),(.881,-1.148+i*.027,.183+i*.279),.013,pipe)
    for z in [1.258,2.034]:
        rod((-1.037,-1.034,z),(1.036,-1.034,z),.01,steel)
        for i in range(7):ring(-1.02+i*.078,-1.033,z,.022,.004,gold,True,10)
        drape(-.781,-1.034,z-.018,.526,.91 if z<2 else .70,fabric[1 if not k else 6],-1)
    box(0,-.471,2.09,2.11,.972,.061,ply)
    for x in [-.778,-.254,.327,.826]:parcel(x,-.637,2.121,.49 if x<.7 else .371,.55,U(.171,.269))
    for x in [-.706,-.026,.675]:
        box(x,-.53,.184,.628,.814,.312,teak if k else deep,.008)
        box(x,-.942,.166,.598,.041,.221,oak if k else mint)
        box(x,-.973,.185,.101,.026,.037,iron)
    box(-.327,-.65,1.288,.402,.047,.034,white)
    rod((-.487,-.65,1.267),(-.166,-.65,1.267),.013,hot)
    lamp(-.327,-.65,1.242,.33,.048,2.81,(1,.56,.25))
def fan(x,y,z,m):
    lat(x,y,z,[(0,.142),(.018,.154),(.038,.116),(.06,.034)],m,24)
    for i in range(4):box(x-.041+i*.027,y-.085,z+.043,.022,.021,.015,red if i==0 else white)
    rod((x,y,z+.05),(x,y,z+.349),.023,steel)
    z+=.355
    rod((x,y-.074,z),(x,y+.127,z),.068,m,24)
    for j in range(6):ring(x,y+.04+j*.012,z,.069,.002,iron,True)
    y-=.108
    for i in range(3):
        a=i*T/3;pts=[]
        for j in range(16):
            t=j*T/16;rr=.098+.077*cos(t)
            ang=a+.49*sin(t)+.26*cos(t)
            pts.append((x+rr*cos(ang),y+.017*sin(t),z+rr*sin(ang)))
        mesh(pts,[tuple(range(16))],mint)
    wirecolor=steel
    for d,R in [(.048,.165),(.02,.198),(0,.203),(-.03,.192),(-.052,.157),(-.067,.103),(-.076,.052)]:
        ring(x,y+d,z,R,.003,wirecolor,True,44)
    for i in range(32):
        a=i*T/32
        wire([(x+R*cos(a),y+d,z+R*sin(a)) for d,R in [(-.075,.043),(-.054,.157),(-.03,.192),(0,.203),(.048,.166),(.067,.062)]],.0019,wirecolor,5)
    rod((x,y-.054,z),(x,y-.086,z),.05,m,20)
    ring(x,y-.088,z,.037,.003,gold,True)
    ball(x,y-.09,z,.016,.004,.016,white)
def fridge(k):
    zone('30 • Ice cabinet',-1.925 if not k else -1.367,1.856 if not k else 3.285,0,pi/2 if not k else 0)
    box(0,-.302,.739,.606,.587,1.412,white,.031)
    for z,h in [(.587,1.028),(1.277,.324)]:
        box(0,-.598,z,.578,.021,h-.014,iron)
        box(0,-.642,z,.602,.084,h,mint if k else white,.024)
        box(.242,-.705,z,.022,.041,h*.74,steel,.007)
        for j in [-1,1]:box(.241,-.695,z+j*h*.34,.036,.044,.047,black)
    box(-.182,-.686,1.345,.14,.009,.047,iron)
    text(-.182,-.693,1.345,'雪 櫃',.11,.025,gold)
    for i in range(2):
        x=-.121+.175*i;z=.726+.173*i
        box(x,-.687,z,.132,.003,.18,paper,0)
        if i==1:
            text(x,-.69,z+.045,'水電費',.116,.028,red)
            text(x,-.69,z-.029,'$82.50',.086,.018,iron)
        else:
            for j in range(8):box(x+U(-.01,.01),-.69,z-.062+.015*j,U(.048,.112),.001,.003,blue,0)
        ball(x+.019,-.697,z+.07,.017,.007,.017,P([red,yellow]))
    if k:
        parcel(-.01,-.26,1.45,.526,.439,.235)
        for i in range(4):cushion(.04,-.248,1.722+i*.065,.366+.007*i,.373,.079,P(fabric))
        clock(-.033,-.004,2.021,.173)
    else:
        basin(-.027,-.316,1.447,teal,.233)
        for i in range(4):cushion(-.014,-.287,1.575+i*.041,.362,.263,.079,P(fabric))
        box(-.043,-.016,1.993,.286,.043,.28,red,.009)
        text(-.044,-.04,1.996,'福',.211,.211,yellow)
def legs(w,d,z,h,m):
    for i in [-1,1]:
        for j in [-1,1]:
            rod((i*w,j*d,z),(i*w*.89,j*d*.89,z+h),.019,m)
            cyl(i*w,j*d,z+.012,.023,.024,black)
    for i in [-1,1]:
        rod((i*w*.97,d*.97,z+.14),(i*w*.97,-d*.97,z+.14),.012,m)
def stool(x,y,z,m,R=.167):
    lat(x,y,z,[(0,R),(.042,R),(.051,R*.971)],m,24)
    ring(x,y,z+.051,R*.87,.003,m)
    for j in range(4):
        a=j*T/4+pi*.25
        pts=[(x+R*cos(a)*i,y+R*sin(a)*i,h) for i,h in [(1.09,.036),(.691,z+.011)]]
        rod(*pts,.023,m);cyl(pts[0][0],pts[0][1],.039,.026,.022,iron)
    ring(x,y,.153,R*.931,.012,m)
def meal():
    zone('31 • Supper',-.497,1.61)
    legs(.443,.313,.026,.707,pipe)
    box(0,0,.749,.997,.712,.047,oak,.011)
    box(0,0,.772,1.006,.722,.019,gingham)
    for dx in [-.477,.477]:
        box(dx,0,.776,.015,.707,.014,red,.001)
    for j in range(21):
        for i in [-1,1]:
            x=-.474+j*.047
            box(x,i*.352,.742+.006*sin(j),.052,.027,.081,gingham)
            box(x,i*.359,.712+.006*sin(j),.052,.027,.014,red)
            if j%3==0:ball(x,i*.36,.695,.011,.013,.019,red,8)
    for x,y in [(-.122,-.186),(.296,.118),(-.12,.232)]:
        bowl(x,y,.785,.076)
        for j in [-1,1]:rod((x-.101+j*.009,y+.011,.846),(x+.12+j*.004,y+.079,.855),.003,teak)
    for j in range(2):
        x,y=(.033,.063) if j else (.179,-.104)
        lat(x,y,.783,[(0,.07),(.012,.095),(.023,.13),(.027,.127),(.017,.084)],cer)
        ring(x,y,.81,.129,.003,blue)
        for i in range(22):
            a=U(0,T);R=U(0,.081)
            ball(x+R*cos(a),y+R*sin(a),.819+U(-.004,.011),U(.012,.031),.013,.011,P([green,mint,green]) if j else P([yellow,tan,brick]),8)
    thermos(-.387,.183,.782,red)
    mug(-.361,.006,.784,mint);mug(.329,-.201,.784,cer)
    jar(-.236,.219,.786,1)
    stool(-.406,-.53,.401,red);stool(.29,.066,.412,mint);stool(-.183,.495,.396,red)
def storage(x,y,w=1,k=0):
    zone('32 • Cupboard',x,y,0,pi/2 if not k else -pi/2)
    box(0,-.226,.421,w,.412,.787,teak)
    box(0,-.226,.817,w+.02,.454,.031,oak)
    for dx in [-.246*w,.246*w]:
        box(dx,-.447,.43,.472*w,.032,.681,oak)
        box(dx,-.469,.43,.421*w,.014,.616,teak)
        ball(dx*.29,-.499,.516,.027,.021,.026,gold)
    if not k:
        fan(.225,-.195,.835,teal)
        thermos(-.213,-.231,.834,mint)
        for i in range(3):bowl(-.455,-.289,.831+i*.023)
    else:
        for i in range(12):
            x=-.317+i*.058
            h=U(.16,.303)
            box(x,-.228,.833+h*.5,.052,.254,h,P([white,blue,brown,red,green,dark,black,teal,ply]))
            box(x,-.358,.841+h*.76,.046,.007,.031,paper,0)
            box(x,-.358,.864,.046,.007,.013,gold,0)
def television(x,y):
    zone('33 • Television and cassette deck',x,y,0,-pi/2)
    box(0,-.263,.287,1.14,.435,.512,dark,.012)
    box(0,-.485,.275,1.039,.03,.427,teak)
    for i in [-1,1]:
        box(i*.394,-.502,.282,.231,.027,.362,iron)
        for j in range(11):box(i*.394,-.531,.126+j*.031,.224,.027,.009,dark)
    for z in [.132,.265,.41]:
        box(0,-.526,z,.507,.059,.122,black,.005)
        if z<.3:
            box(-.084,-.559,z,.226,.007,.062,steel)
            for j in range(4):box(.065+j*.044,-.568,z,.038,.022,.023,white)
        else:
            box(-.055,-.559,z,.313,.012,.05,iron)
            for j in range(23):box(-.179+j*.012,-.568,z,.002,.002,.016 if j%5 else .029,yellow,0)
            for xx in [-.221,.182]:rod((xx,-.563,z),(xx,-.592,z),.041,steel)
    box(0,-.25,.567,1.169,.499,.052,oak)
    box(-.107,-.263,.835,.599,.442,.47,teak,.029)
    box(-.107,-.491,.835,.574,.032,.425,black,.017)
    box(-.151,-.514,.835,.423,.041,.379,steel,.019)
    box(-.151,-.537,.835,.407,.041,.36,iron,.019)
    cushion(-.151,-.554,.835,.394,.094,.335,green)
    for z in [.943,.828]:
        rod((.115,-.507,z),(.115,-.553,z),.041,steel,18)
        rod((.115,-.555,z),(.115,-.57,z),.035,black,18)
        box(.115,-.572,z,.008,.012,.051,white)
    for j in range(10):box(.116,-.511,.671+j*.009,.082,.01,.004,pipe,0)
    for i in [-1,1]:rod((-.107,-.189,1.07),(-.107+i*.336,-.169,1.55),.005,pipe)
    jar(.427,-.184,.593,1);thermos(.346,-.326,.594,red)
    for i in range(5):
        box(.411,-.192,1.263+i*.042,.286,.292,.037,P([dark,red,blue,green]),.003,.06*sin(i))
        box(.411,-.195,1.27+i*.042,.278,.29,.023,paper,.003,.06*sin(i))
    box(.329,-.194,1.22,.456,.327,.034,oak)
    box(.329,-.081,1.129,.045,.045,.178,teak)
    for h in [1.773,2.119]:
        box(0,-.203,h,1.205,.357,.036,ply)
        for i in range(5):
            if h>2:
                if i%2:continue
                parcel(-.41+i*.209,-.239,h+.019,.374,.278,.213)
            else:
                for j in range(4):
                    x=-.567+.24*i+j*.055
                    if -.029<x<.208:continue
                    hh=U(.16,.279)
                    box(x,-.267,h+.017+hh*.5,.051,.214,hh,P([red,tan,iron,dark,blue,white,teal]))
                    box(x,-.375,h+.063,.046,.004,.022,paper,0)
        for i in [-1,1]:box(i*.526,-.05,h-.074,.036,.051,.169,oak)
def shirt(x,y,z,m,scale=1):
    hook=[(x+.031*cos(t),y,z-.018+.034*sin(t)) for t in [i*pi/8-.41 for i in range(15)]]
    wire(hook+[(x,y,z-.087),(x-.19*scale,y,z-.157),(x+.19*scale,y,z-.157),(x,y,z-.087)],.003,steel)
    h=.642*scale;w=.193*scale
    n=24;H=18
    for side in [-1,1]:
        vs=[];fs=[]
        for j in range(H+1):
            v=j/H
            for i in range(n+1):
                u=i/n*2-1
                xx=x+w*(u+v*.134+.023*sin(v*6)+.02*sin(u*29))
                yy=y+(.02+.035*v)*side+.014*sin(16*u+v)+.021*sin(9*u+v*3)+.012*cos(v*7)+.011*v*cos(u*29)
                zz=z-.111-h*v-.054*abs(u)*(1-v)-.014*cos(u*7+3*v)*v
                if side==-1:zz-=.057*max(0,1-u*u*7)*(1-v)
                vs.append((xx,yy,zz))
                if i*j:
                    q=j*(n+1)+i;fs.append((q-n-2,q-1,q,q-n-1))
        mesh(vs,fs,m,0,True)
    for side in [-1,1]:
        p0=(x+w*.73*side,y,z-.195)
        lat(*p0,[(0,.055),(.061,.084),(.175*scale,.08),(.248*scale,.073)],m,14,(side*.51,-.165,-.93),False)
        lat(*p0,[(.234*scale,.074),(.249*scale,.074)],fabric[0],14,(side*.51,-.165,-.93),False)
        rod((x+.057*side,y-.033,z-.117),(x+.016*side,y-.034,z-.174),.013,m)
    for j in range(4):ball(x+.006*j,y-.021-.019*sin(.6*j),z-.231-.091*j,.004,.006,.006,white,8)
def line(x,y,z,length,a,types):
    zone('34 • Indoor laundry',x,y,z,a)
    rod((-length/2,0,0),(length/2,0,0),.012,pipe)
    for i in [-1,1]:
        xv=i*(length/2-.011)
        rod((xv,0,0),(xv,0,2.45-z),.006,iron)
    for u,t,mi in types:
        xx=length*u
        if t:shirt(xx,0,0,fabric[mi],t)
        else:
            drape(xx,0,.011,.307,.524,fabric[mi])
            for i in [-1,1]:box(xx+i*.106,0,.002,.019,.042,.085,P([red,yellow,mint]))
def basinrack(x,y):
    zone('35 • Wash basket',x,y)
    cyl(0,0,.048,.195,.043,red)
    for i in range(32):
        a=i*T/32;rod((.181*cos(a),.181*sin(a),.063),(.223*cos(a),.223*sin(a),.413),.009,red)
    for i in range(6):ring(0,0,.069+i*.069,.182+i*.008,.009,red)
    for i in range(6):cushion(.023*sin(i),-.016*sin(6*i),.152+i*.061,.299,.281,.126,P(fabric))
    drape(.041,-.201,.462,.211,.284,fabric[1])
def altar(x,y,z):
    box(x,y,z+.178,.472,.049,.477,dark)
    box(x,y-.028,z+.181,.412,.013,.391,red)
    for j,g in enumerate('天地君親師'):
        text(x,y-.041,z+.307-j*.066,g,.062,.058,yellow)
    for i in [-1,1]:
        box(x+i*.226,y-.106,z+.181,.036,.173,.446,teak)
        box(x+i*.229,y-.192,z+.181,.013,.009,.438,gold)
        lat(x+i*.14,y-.145,z,[(.023,.039),(.064,.044),(.105,.022),(.122,.041)],gold,16)
        ball(x+i*.14,y-.145,z+.155,.033,.033,.061,led)
    for j in [0,.405]:box(x,y-.119,z+j,.537,.246,.044,teak)
    bowl(x,y-.154,z+.026,.076,gold)
    for i in [-1,0,1]:rod((x+i*.008,y-.14,z+.071),(x+i*.031,y-.14,z+.211),.002,iron)
    for i in [-1,1]:ball(x+i*.029,y-.074,z+.248,.018,.022,.029,red)
    lamp(x,y-.157,z+.378,.236,.07,.5,(1,.083,.01))
def rack(x,y):
    zone('36 • Sundries',x,y)
    for i in [-1,1]:
        for j in [-1,1]:rod((i*.221,j*.191,.027),(i*.221,j*.191,1.31),.014,steel)
    for j in range(4):
        z=.146+.369*j
        box(0,0,z,.467,.418,.024,ply)
        if j==1:basin(0,0,z+.012,teal,.188);basin(0,0,z+.077,pink,.181)
        elif j==0:parcel(0,0,z+.013,.411,.336,.267)
        elif j==2:
            for i in range(4):jar((i-1.5)*.092,-.057,z+.012,1)
        else:
            thermos(.079,-.073,z+.012,red)
            for i in range(6):bowl(-.099,-.092,z+.012+.021*i)
def workdesk():
    zone('37 • Sewing table',.77,1.415)
    box(0,0,.792,1.077,.587,.043,teak,.011)
    for i in [-1,1]:
        x=i*.374
        box(x,0,.051,.066,.516,.046,iron)
        for j in [-1,1]:
            rod((x,.23*j,.06),(x,.083*j,.458),.02,iron)
            rod((x,.083*j,.458),(x,.24*j,.763),.019,iron)
            rod((x,.226*j,.751),(x,.035*j,.075),.012,iron)
        for z in [.179,.57]:rod((x,-.17,z),(x,.17,z),.016,iron)
    rod((-.371,.131,.283),(.371,.131,.283),.017,iron)
    for i in range(11):
        box((i-5)*.024,0,.123,.011,.201,.018,iron,.002,0,.196)
    for y in [-.089,.089]:box(0,y,.126+y*.201,.263,.021,.011,iron)
    for x in [-.364,.364]:
        box(x,0,.717,.302,.511,.093,oak)
        box(x,-.26,.717,.264,.021,.076,teak)
        ball(x,-.282,.722,.018,.012,.012,gold)
    box(0,.018,.827,.483,.237,.029,black,.013)
    box(-.116,.017,.842,.12,.161,.006,steel)
    lat(.125,.012,.842,[(0,.081),(.023,.082),(.074,.059),(.184,.049),(.201,.051)],black)
    lat(.193,.012,1.026,[(0,.04),(.054,.061),(.123,.059),(.258,.042),(.335,.051)],black,20,(-1,0,0))
    lat(-.141,.012,.929,[(0,.026),(.051,.042),(.129,.045),(.143,.039)],black)
    ring(-.141,.012,.966,.04,.004,gold)
    for z in [.875,1,.997]:ring(.125,.012,z,.071 if z<.9 else .053,.004,gold)
    for j in range(7):
        ball(-.06+j*.025,-.039,1.026+.006*sin(j),.006,.004,.007,gold,8)
    for m,R in [(iron,.082),(gold,.086)]:
        lat(.219,.012,1.026,[(.007*sin(i*T/10),R+.007*cos(i*T/10)) for i in range(11)],m,28,(1,0,0),False)
    for i in range(6):
        a=T*i/6;rod((.219,.012,1.026),(.219,.012+.082*sin(a),1.026+.082*cos(a)),.005,iron)
    rod((.169,.012,1.026),(.26,.012,1.026),.029,steel)
    rod((-.142,.012,.862),(-.142,.012,1.089),.005,steel)
    for x,y,z,m in [(.103,.009,1.086,red),(.354,-.142,.817,mint),(.407,-.06,.817,red),(.41,-.183,.817,yellow)]:
        cyl(x,y,z+.038,.018,.062,m)
        for u in [.008,.069]:cyl(x,y,z+u,.023,.009,oak)
    wire([(.103,.009,1.133),(-.152,-.024,1.096),(-.15,.011,.861)],.001,red)
    for i in range(4):cushion(-.371,.035,.845+.041*i,.237,.372,.056,fabric[3+i])
    drape(-.338,-.337,.844,.311,.434,fabric[1])
    stool(.019,.472,.397,red)
    lat(.402,.154,.814,[(0,.085),(.017,.084),(.039,.048),(.042,.024)],teal)
    lampcurve=[(.403-.23*(1-cos(i*pi/28)),.154-.166*(i/14)**2,.842+.512*sin(i*pi/28)) for i in range(15)]
    wire(lampcurve,.009,steel)
    lat(.173,-.012,1.252,[(0,.098),(.076,.046),(.093,.031),(.121,.031)],teal,24,cap=False)
    ring(.173,-.012,1.252,.098,.004,white)
    ball(.173,-.012,1.269,.038,.038,.036,hot)
    lamp(.173,-.012,1.221,.114,.091,3.35,(1,.65,.344))
    wire([(.409,.162,.824),(.429,.272,.828),(.429,.331,.814),(.462,.351,.371),(.529,.373,.111),(.61,.352,.066),(.79,.341,.064)],.004,black)
def footwear(x,y,a):
    zone('38 • House slippers',x,y,0,a)
    for i in [-1,1]:
        cx=i*.067
        cushion(cx,0,.039,.112,.252,.027,iron)
        cushion(cx,.062,.063,.113,.107,.047,teal)
        ball(cx,.018,.061,.048,.023,.019,black)
        for dy in [.039,.063,.087]:box(cx,dy,.084,.082,.009,.004,paper,.002)
def dress(k):
    fridge(k)
    if not k:
        meal()
        rack(-1.627,3.043)
        storage(-1.94,.753,1.217)
        zone('39 • Lucky corner')
        calendar(-1.611,3.367,1.845)
        clock(-.811,3.012,2.108,.146)
        lucky(.337,2.997,1.88)
        zone('40 • Wall shrine',-1.943,1.189,0,pi/2)
        altar(-.138,-.044,1.564)
        zone('41 • Prep lighting')
        tube(-.305,2.529,2.394,1.061,13.1,(.87,.98,.88))
        wire([(-1.883,2.53,2.302),(-1.799,2.529,2.427),(-.305,2.529,2.424)],.008,black)
        line(1.225,.576,2.187,1.367,-.113,[(-.257,.921,9),(.053,.79,5),(.347,0,6)])
        line(-1.051,1.547,2.177,1.873,pi/2,[(-.229,0,7),(-.065,.95,2),(.166,.821,0)])
        basinrack(1.466,.628)
        footwear(.767,.4,-.129)
    else:
        workdesk()
        television(1.912,.803)
        storage(1.925,1.852,.769,1)
        zone('39 • Red shelf')
        calendar(.433,2.316,1.551)
        altar(1.558,3.35,1.51)
        rack(1.583,3)
        zone('41 • Task lighting')
        tube(.16,1.964,2.386,.806,10.5,(.73,.93,1))
        wire([(1.883,1.964,2.302),(1.799,1.964,2.427),(.16,1.964,2.422)],.008,black)
        zone('42 • Oscillator',-.975,2.051,0,-.32)
        legs(.198,.167,.024,.653,iron)
        box(0,0,.691,.49,.401,.044,oak)
        fan(0,.011,.716,mint)
        line(-.939,2.222,2.165,1.422,-.048,[(-.172,.89,9),(.131,.78,7),(.325,0,4)])
        line(1.208,1.703,2.162,1.225,0,[(-.08,0,6),(.253,.82,2)])
        basinrack(-.93,.647)
        footwear(-.687,1.28,.108)
    details(k)
def details(k):
    zone('50 • Electric board',1.95 if k else -1.95,.309 if not k else .408,0,-pi/2 if k else pi/2)
    box(0,-.022,1.799,.37,.056,.422,teak)
    box(0,-.081,1.836,.312,.089,.269,iron,.012)
    box(-.031,-.129,1.84,.196,.017,.126,white)
    box(-.031,-.14,1.847,.161,.007,.031,black)
    text(-.031,-.147,1.847,'063818',.13,.02,paper)
    box(.094,-.135,1.789,.032,.031,.045,red)
    for i in [-1,0,1]:
        box(i*.094,-.089,1.649,.073,.066,.073,white)
        box(i*.094,-.134,1.649,.042,.031,.051,black)
        x=i*.098
        wire([(x,-.085,1.932),(x,-.07,2.151),(x-.031,-.043,2.197),(x-.17,-.053,2.207)],.008,black)
    box(.073,-.019,1.178,.134,.052,.117,white)
    for j in range(2):box(.052+j*.046,-.049,1.177,.03,.018,.059,mud)
    wire([(.073,-.022,1.209),(.073,-.021,1.401),(.134,-.033,1.467),(.134,-.033,1.639)],.008,pipe)
    zone('51 • Bunches of garlic',-.27 if not k else -1.949,3.386 if not k else 1.294,0,k*pi/2)
    for j in range(2):
        x=.937-.097*j
        wire([(x,-.271,1.591),(x,-.37,1.544),(x,-.398,1.37-.061*j)],.004,tan)
        for a in range(11):
            xx=x+.019*sin(2.21*a);yy=-.399+.023*cos(2.21*a);zz=1.423-a*.017-.061*j
            if j:ball(xx,yy,zz,.025,.024,.023,paper,10)
            else:lat(xx,yy,zz,[(0,.002),(.037,.012),(.056,.008)],red,9,(.68*sin(a),.41*cos(a),1))
    drape(-.733,-.659,.848,.217,.28,fabric[7])
    box(-.733,-.649,.814,.209,.021,.019,white)
    for x in [-.549,-.913]:rod((x,-.602,.81),(x,-.678,.81),.009,steel)
    rod((-.549,-.678,.81),(-.913,-.678,.81),.009,steel)
    zone('52 • Cable loops')
    for j in range(3):
        wire([(-1.893+3.791*t,.563+j*.029+.045*sin(11*t+j),2.348-(.178-.044*j)*sin(pi*t)+.021*sin(t*12+j)) for t in [i/24 for i in range(25)]],.0045,black if j!=1 else pipe)
    for i in [-1,1]:
        wire([(i*1.898,.556,2.262),(i*1.748,.557,2.297),(i*1.741,.549,2.439)],.006,pipe)
    if k:
        zone('53 • Thread rack',1.903,1.934,0,-pi/2)
        box(0,-.029,1.499,.618,.047,.53,teak)
        for j in range(3):
            z=1.288+j*.151
            box(0,-.119,z,.596,.168,.023,ply)
            for i in range(7):
                x=-.248+i*.083
                cyl(x,-.148,z+.074,.009,.132,oak)
                cyl(x,-.148,z+.063,.024,.079,P([mint,teal,white,pink,red,yellow,blue]))
                for u in [.021,.108]:cyl(x,-.148,z+u,.031,.009,white)
    else:
        zone('53 • Galley stock')
        for x,y,z in [(-1.63,2.476,.032),(-1.621,2.476,.236)]:
            cushion(x,y,z+.106,.528,.354,.203,tan)
            for j in [-1,1]:
                box(x+j*.113,y,z+.106,.019,.343,.198,red,.007)
        zone('54 • Hanging bowls',1.891,.487,0,-pi/2)
        for i in range(2):
            x=-.183+.382*i;z=1.195+.299*i
            rod((x,.026,z+.216),(x,-.128,z+.216),.009,pipe)
            ring(x,-.105,z+.193,.03,.004,steel,True)
            lat(x,-.116,z,[(0,.118),(.077,.169),(.093,.177),(.098,.169),(.012,.106)],mint if i else red,28,(0,-1,0))
            ring(x,-.214,z,.176,.007,white,True)
