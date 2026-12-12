from pathlib import Path
import sys,os,math,random,json,contextlib
from math import pi,sin,cos,radians
import numpy as np, bpy
from PIL import Image,ImageDraw,ImageFont
from mathutils import Vector
from walk import ang,world,local,at,FRAMES,runs,off

root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'base'))
from studio import bpy,sc,Mesh,M,scale,mat,collection,link,rgb,ims
os.chdir(root)
meta=json.load(open('materials/index.json'))
prng=random.Random(1989)
bpy.context.preferences.filepaths.save_version=0
sc.name='九龍城寨   /   South approach and lower courts'
for col in list(sc.collection.children):bpy.data.collections.remove(col)
zone=collection('01  •  South approach')
cstairs=collection('02  •  Common stair and landings',zone)
cliving=collection('03  •  Dwellings and access',zone)
cservice=collection('04  •  Water, power and drainage',zone)
clane=collection('05  •  Covered lane and junction',zone)
cmarket=collection('06  •  Business interiors',zone)
croof=collection('07  •  Shared roofs and tanks',zone)
cfabric=collection('08  •  Washing',zone)
clamplight=collection('09  •  Practical sources',zone)
cactors=collection('10  •  Residents',zone)
cop=collection('11  •  Documentary camera')
csite=collection('12  •  District')
maps={}
def loadmap(name,kind):
    key=name,kind
    if key not in maps:
        p=root/'materials'/f'{name}_{kind}.jpg'
        im=bpy.data.images.load(str(p))
        if kind!='Diffuse':im.colorspace_settings.name='Non-Color'
        im.pack()
        im.filepath='//maps/'+p.name
        maps[key]=im
    return maps[key]
def pbr(key,name,swatch,tint=(1,1,1),metal=0,relief=.56,rough=.93,sz=1):
    mat(key,swatch,metal=metal)
    scale[key]=meta[name]['dimensions'][0]*.001*sz
    nt=M[key].node_tree;connect=nt.links.new;new=nt.nodes.new
    bs=nt.nodes.get('Principled BSDF')
    for n,k in enumerate(('Diffuse','Rough','nor_gl')):
        tex=new('ShaderNodeTexImage');tex.image=loadmap(name,k)
        tex.location=(-900,260-n*330)
        if n==0:
            f=new('ShaderNodeMixRGB');f.blend_type='MULTIPLY'
            f.inputs[0].default_value=1;f.inputs[2].default_value=(*tint,1.)
            connect(tex.outputs[0],f.inputs[1]);connect(f.outputs[0],bs.inputs['Base Color'])
        elif n==1:
            f=new('ShaderNodeMath');f.operation='MULTIPLY'
            f.inputs[1].default_value=rough;connect(tex.outputs[0],f.inputs[0]);connect(f.outputs[0],bs.inputs['Roughness'])
        else:
            f=new('ShaderNodeNormalMap');f.inputs['Strength'].default_value=relief
            connect(tex.outputs[0],f.inputs[1]);connect(f.outputs[0],bs.inputs['Normal'])
        f.location=(-485,255-n*270)
    return key
pbr('Putty','white_plaster_02','d6d0ba',(1.42,1.43,1.28),sz=1.74)
pbr('Off-white','plastered_wall_04','dcdbcb',(2.5,2.6,2.36))
pbr('Sea green','blue_plaster_wall','749f92',(2.11,.94,.57),sz=1.44)
pbr('Old cream','peeling_painted_wall','cabfa6',(1.06,1.68,1.84),sz=1.3)
pbr('Stained','concrete_wall_006','8c867d',(1.46,1.62,1.6),sz=1.55)
pbr('Parapet','grey_plaster_02','999a87',(.95,1,.94),sz=1.65)
pbr('Deck','concrete_floor_02','989282',(.78,.86,.84),rough=1.07,sz=1.6)
pbr('Tread','concrete_floor_worn_02','968575',(.93,1.16,1.35),rough=.79,sz=.87)
pbr('Mosaic','terrazzo_tiles','99887b',(1.09,1.28,1.42),rough=.9,sz=.89)
pbr('Pavement','painted_concrete_02','7f7c72',(.9,.96,.94),rough=1.01,sz=.84)
pbr('Splash','worn_concrete_floor','66584e',(.47,.55,.56),rough=.51,sz=.62)
pbr('Casement','green_metal_rust','404e37',(1.01,1.31,1.79),.42,rough=.8)
pbr('Cover','metal_grate_rusty','544f44',(.36,.64,.78),.71,sz=.76)
pbr('Oak','wood_table_worn','5c4331',(.87,.89,.92),rough=.84,sz=1.8)
pbr('Packing','plywood','b68c5a',(1.29,1.23,1.11),sz=1.6)
pbr('Galv','corrugated_iron_02','7c7c70',(.86,.9,.94),.68,rough=.82)
pbr('Shutter','painted_metal_shutter','6c7771',(.66,.83,.78),.59,sz=1.61)
pbr('Rust enamel','rusty_painted_metal','7e4840',(.68,.93,.8),.55,sz=.44)
for k,color,rough,metal in [('Handrail','843a29',.27,.05),('Old steel','625d51',.51,.58),('Zinc','a8a9a0',.4,.66),('Brass','917340',.39,.66),('Cool green','506d56',.39,.16),('Lint','efe5c8',.82,0),('Rubber','1c1f1b',.67,0),('Black flex','363636',.45,.04),('Clips','dad0b4',.49,.03),('PVC','888983',.4,0),('Pool','872c27',.27,.0),('Tin','aeb0a4',.25,.74),('Olive glaze','4a7761',.31,.08),('Socket','826b53',.46,.13),('Unpainted','b7b9b0',.74,0),('Glass pane','465f54',.14,.34)]:
    mat(k,color,rough=rough,metal=metal)
for n,k in enumerate(['9b958a','877f6e','a19e8d','9b9580','958d7a','7f786c']):
    pbr('Flag'+str(n),'concrete_floor_worn_02',k,tuple(v*1.65 for v in rgb(k)[:3]),rough=.92,sz=1.3)
mat('T8','e5ffeb',emit=5.5)
mat('T12','fff6cf',emit=5.0)
mat('Red pilot','db3c1e',emit=2.3)
mat('Damp','4d4639',rough=.26,metal=.045)
def sign(key,words,bg,ink,w=1024,h=288,bold=True,serif=True):
    font='/usr/share/fonts/opentype/noto/Noto%sCJK-%s.ttc'%('Serif' if serif else 'Sans','Bold' if bold else 'Regular')
    img=Image.new('RGB',(w,h),bg)
    draw=ImageDraw.Draw(img)
    face=ImageFont.truetype(font,int(min((w*.92)/max(map(len,words.split('\n'))),(h*.78)/len(words.split('\n')))),index=4)
    draw.multiline_text((w*.503,h*.472),words,font=face,fill=ink,anchor='mm',align='center',spacing=13)
    draw.rectangle((8,8,w-8,h-8),outline=ink,width=3)
    rnd=np.random.default_rng(sum(map(ord,key)))
    raw=np.array(img).astype('f')
    shade=np.linspace(1,.82,h)[:,None,None]
    raw=(raw+rnd.normal(0,7,(h,w,1)))*shade
    path=root/'materials'/f'ink-{key}.png'
    Image.fromarray(np.uint8(np.clip(raw,0,255))).save(path)
    im=bpy.data.images.load(str(path));im.pack();im.filepath='//signs/'+path.name
    mat(key,bg.lstrip('#'))
    scale[key]=1
    nt=M[key].node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=im;tex.location=(-330,300)
    nt.links.new(tex.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
    return key
for name,words in [('repairs','昌記電器修理'),('noodles','雲吞麵　粥粉麵飯'),('grocery','廣源士多'),('greens','新鮮蔬菜'),('caution','小心梯級'),('address','龍津路　南座'),('arrow','出口　→')]:
    sign(name,words,'#dfd6b9','#953222',h=240)
for j in range(4):
    sign('Floor'+str(j),['地下','一樓','二樓','天台'][j],'#d1cab7','#584c39',375,248)
sign('Gate','出入平安','#993422','#efb858',564,170)
sign('Notice','通　告\\n請勿在此堆放雜物\\n保持通道清潔\\n　　街坊福利會'.replace('\\n','\n'),'#eadcb8','#473e31',478,624,False,False)
sign('Fu','福','#a72b26','#29241f',236,247)
for j in [101,201,301,103,203,303,105,205,305]:
    sign('Flat'+str(j),str(j),'#1d2829','#dddabd',212,118,True,False)

class Unit(Mesh):
    def __init__(self,x=0,y=0,a=0):
        super().__init__()
        self.pivot(x,y,a)
    def pivot(self,x=0,y=0,a=0):
        px,py,_=world(x,y,0)
        self.frame(px,py,a+ang)
        return self
    def box2(self,k,x1,x2,y1,y2,z1,z2):
        assert min(x2-x1,y2-y1,z2-z1)>0,(k,x1,x2,y1,y2,z1,z2)
        self.box(k,(x1+x2)/2,(y1+y2)/2,(z1+z2)/2,x2-x1,y2-y1,z2-z1)
    def label(self,k,x,y,z,w,h):
        self.quad(k,(x-w*.5,y,z-h*.5),(x+w*.5,y,z-h*.5),(x+w*.5,y,z+h*.5),(x-w*.5,y,z+h*.5))
    def pipe(self,k,p,q,r=.018,n=10):
        v=Vector(p);d=Vector(q)-v
        if d.length<1.e-6:return
        u=d.orthogonal().normalized()*r
        t=d.normalized().cross(u)
        ring=[cos(2*pi*j/n)*u+sin(2*pi*j/n)*t for j in range(n)]
        for a,b in zip(ring,ring[1:]+ring[:1]):self.quad(k,v+a,v+b,v+b+d,v+a+d,2*pi*r/n,d.length)
    def lead(self,k,pts,r=.009,n=8):
        for a,b in zip(pts[:-1],pts[1:]):self.pipe(k,a,b,r,n)
    def loop(self,k,p,q,dip,r=.01,n=16):
        v=Vector(p);delta=Vector(q)-v
        self.lead(k,[v+delta*t-Vector((0,0,dip*4*t*(1-t))) for t in np.linspace(0,1,n+1)],r)
    def bake(self,name,col,bevel=0):
        ob=super().bake(name,col)
        if not ob:return
        ob.location.z+=off[2]
        if bevel:
            mod=ob.modifiers.new('Edge wear','BEVEL');mod.width=bevel;mod.segments=2;mod.limit_method='ANGLE';mod.harden_normals=True;mod.use_clamp_overlap=True
        return ob

def area(name,p,power,shape,color,direction=(0,0,-1)):
    data=bpy.data.lights.new(name,'AREA')
    data.shape='RECTANGLE';data.size=shape[0];data.size_y=shape[1]
    data.energy=power;data.color=color
    ob=link(bpy.data.objects.new(name,data),clamplight)
    ob.location=world(*p)
    ob.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler()
    ob.rotation_euler.z+=ang
    return ob

def tube(x,y,z,length=1.12,watt=10,yaw=0,warm=False,hang=.12):
    g=Unit(x,y,yaw)
    g.box('Unpainted',0,0,z+.04,length+.048,.104,.053)
    g.box('Old steel',0,0,z+.07,length*.64,.043,.025)
    g.pipe('T12' if warm else 'T8',(-length*.5,0,z),(length*.5,0,z),.019,14)
    for a in (-1,1):
        g.box('Clips',a*length*.5,0,z+.013,.026,.048,.067)
        g.pipe('Zinc',(a*length*.45,0,z),(a*length*.49,0,z),.0201)
        g.pipe('Iron',(a*length*.298,0,z+.056),(a*length*.298,0,z+hang),.0065)
        g.box('Zinc',a*length*.298,0,z+hang-.014,.078,.048,.018)
    g.bake('Batten • '+str(round(length*100))+'cm',clamplight,.001)
    ob=area('Tube', (x,y,z-.023),watt,(length,.055),(1,.86,.64) if warm else (.78,1,.90))
    ob.rotation_euler.z=ang+yaw
def contents(file):
    with bpy.data.libraries.load(str(file),link=False) as (before,after):
        after.collections=before.collections
    return {col.name:col for col in after.collections if col}
def instance(col,name,owner,x,y,z=0,a=0):
    ob=link(bpy.data.objects.new(name,None),owner)
    ob.instance_type='COLLECTION';ob.instance_collection=col
    ob.location=world(x,y,z);ob.rotation_euler.z=a+ang
    ob.empty_display_size=.08
    return ob
def camera():
    data=bpy.data.cameras.new('22.5 mm • spherical')
    data.lens=22.5;data.sensor_width=36;data.clip_start=.028;data.clip_end=490
    ob=link(bpy.data.objects.new('Walk • shoulder height',data),cop)
    sc.camera=ob;sc.frame_start=1;sc.frame_end=FRAMES;sc.render.fps=24
    sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=.48
    from scipy.ndimage import gaussian_filter1d
    path=np.array([np.r_[at(k/24)[0],at(k/24)[1],at(k/24)[2]] for k in range(FRAMES)])
    path[:,:3]=gaussian_filter1d(path[:,:3],1.52,axis=0,mode='nearest')
    path[:,3:6]=gaussian_filter1d(path[:,3:6],1.67,axis=0,mode='nearest')
    for k,a in enumerate(path):
        ob.location=world(*a[:3])
        ob.rotation_euler=a[3:6]
        ob.keyframe_insert('location',frame=k+1)
        ob.keyframe_insert('rotation_euler',frame=k+1)
        if k%6==0 or k==FRAMES-1:
            sc.view_settings.exposure=float(a[6])
            sc.view_settings.keyframe_insert('exposure',frame=k+1)
    for sec,label in [(0,'Wash roof'),(5.34,'South flight'),(13.32,'Upper landing'),(21.16,'Lower landing'),(30.9,'Service lane'),(35.4,'Workshops'),(43,'Stalls'),(50.9,'Crossing'),(56,'Yamen apron')]:
        sc.timeline_markers.new(label,frame=round(sec*24)+1)
    sc.frame_set(1)
    return ob

def daylight():
    sun=bpy.data.lights.new('High cloud','SUN');sun.energy=1.67;sun.angle=.23;sun.color=(1.,.937,.843)
    ob=link(bpy.data.objects.new(sun.name,sun),clamplight)
    ob.rotation_euler=Vector((.32,.47,-.81)).to_track_quat('-Z','Y').to_euler()
    sc.world=bpy.data.worlds.new('Hazy midday');sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.747,.817,.973,1);bg.inputs[1].default_value=.82
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='None'
    sc.render.engine='CYCLES';sc.cycles.max_bounces=7;sc.cycles.diffuse_bounces=4
    sc.cycles.glossy_bounces=4;sc.cycles.samples=96;sc.cycles.use_denoising=True
    sc.cycles.sample_clamp_indirect=5;sc.cycles.adaptive_threshold=.017
    sc.render.resolution_x=3840;sc.render.resolution_y=2160
    sc.render.resolution_percentage=100
    sc.render.filepath='//frames/route-'
    sc.render.use_persistent_data=True
