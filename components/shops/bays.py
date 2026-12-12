import bpy, math, numpy as np, random as rd, time, os, sys
from math import sin,cos,pi,sqrt,tau
from mathutils import Vector as V, Matrix as M, Euler as E
from contextlib import contextmanager
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache

os.chdir(os.path.dirname(__file__))
occupied=os.getenv('OCCUPIED')=='1'
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='九龍城寨 | 1991 • 街坊生意'
scene.render.engine='CYCLES'
scene.render.image_settings.file_format='PNG'
scene.render.resolution_percentage=100
scene.cycles.samples=5
scene.cycles.max_bounces=5
scene.cycles.diffuse_bounces=3
scene.cycles.use_denoising=True
scene.cycles.sample_clamp_indirect=6
scene.cycles.use_adaptive_sampling=False
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.world=bpy.data.worlds.new('Alley ambient')
scene.world.color=(.015,.022,.026)
scene.view_settings.exposure=-.35
R=rd.uniform
P=rd.choice
I=rd.randint
V0=V((0,0,0))
materials={}
def rgb(s):
 return tuple(((v/255+.055)/1.055)**2.4 for v in bytes.fromhex(s))
def material(name,color,rough=.55,metal=0,dirt=.27,bump=.00035,kind='',em=0):
 a=bpy.data.materials.new('KWC • '+name)
 materials[name]=a
 a.use_nodes=True
 a.diffuse_color=(*rgb(color),1)
 a.roughness=rough
 a.metallic=metal
 t=a.node_tree
 bs=t.nodes.get('Principled BSDF')
 add=t.nodes.new
 link=t.links.new
 bs.inputs['Base Color'].default_value=a.diffuse_color
 bs.inputs['Roughness'].default_value=rough
 bs.inputs['Metallic'].default_value=metal
 if em:
  bs.inputs['Emission Color'].default_value=a.diffuse_color
  bs.inputs['Emission Strength'].default_value=em
  a.cycles.emission_sampling='NONE'
 if kind=='label':
  tex=add('ShaderNodeTexImage')
  tex.location=(-430,120)
  link(tex.outputs[0],bs.inputs[0])
  return tex
 if not dirt: return
 pos=add('ShaderNodeTexCoord')
 pos.location=(-1400,10)
 coord=pos.outputs['Object']
 if kind in ('wood','wall'):
  vm=add('ShaderNodeVectorMath')
  vm.location=(-1180,180)
  vm.operation='MULTIPLY'
  vm.inputs[1].default_value=(.65,14,17) if kind=='wood' else (2.1,2.1,.95)
  link(coord,vm.inputs[0]);coord=vm.outputs[0]
 def noise(scale,y):
  n=add('ShaderNodeTexNoise')
  n.location=(-950,y)
  n.inputs['Scale'].default_value=scale
  n.inputs['Detail'].default_value=5 if kind else 3
  n.inputs['Roughness'].default_value=.78
  link(coord,n.inputs[0])
  return n.outputs[0]
 low=noise(dict(wall=2.1,wood=4,steel=6,floor=3,leaf=45).get(kind,11),300)
 fine=noise(dict(wall=108,wood=10,steel=175,floor=60,leaf=230).get(kind,170),-90)
 def ramp(o,y,s0,c0,s1,c1):
  n=add('ShaderNodeValToRGB')
  n.location=(-580,y)
  link(o,n.inputs[0])
  el=n.color_ramp.elements
  el[0].position=s0; el[0].color=(*c0,1)
  el[1].position=s1; el[1].color=(*c1,1)
  return n
 light=np.array(rgb(color))
 dark=light*(1-dirt)
 if kind in ('wall','wood','steel','floor'):
  dark=dark*np.array((1,.75,.45))
 pal=ramp(low,350,.32,dark,.68,light*(1+dirt*.22))
 if kind in ('wall','steel','floor'):
  e=pal.color_ramp.elements.new(.42); e.color=(*(light*(1-dirt*.32)),1)
  e=pal.color_ramp.elements.new(.397); e.color=(*(light*(1-dirt*.7)*np.array((1,.90,.7))),1)
 link(pal.outputs[0],bs.inputs[0])
 link(ramp(fine,50,.31,[rough*.65]*3,.68,[min(.99,rough*1.4)]*3).outputs[0],bs.inputs['Roughness'])
 n=add('ShaderNodeBump')
 n.location=(-240,-220);n.inputs['Strength'].default_value=.36;n.inputs['Distance'].default_value=bump
 link(fine,n.inputs['Height']);link(n.outputs[0],bs.inputs['Normal'])
 if kind=='leaf':
  bs.inputs['Coat Weight'].default_value=.12
  bs.inputs['Coat Roughness'].default_value=.27

for name,color in [('tobacco','806343'),('pine','be9766'),('ply','b28153'),('teak','713d2b'),('old','45362d'),('oak','95643b'),('bamboo','dcb374')]:
 material(name,color,.49,0,.64,.00065,'wood')
for name,color in [('lime','b7b499'),('putty','cdc6ac'),('straw','cdbf91'),('pea','a2baa2'),('mould','728771'),('bluewash','769290'),('soot','877e6b'),('umber','584d40'),('grout','696961')]:
 material(name,color,.83,0,.89,.0038,'wall')
for name,color in [('chrome','ccc9c1'),('pot','acaea9'),('tin','939a96'),('zinc','676b66'),('copper','ae6543'),('rust','6a4834'),('brass','c49b5e'),('gun','404342')]:
 material(name,color,.22 if name in ('chrome','pot') else .44,.79,.57,.00027,'steel')
for name,color in [('grey','585c58'),('ochre','826955'),('quarry','92593f'),('slate','474847'),('cement','8e8376')]:
 material(name,color,.46,0,.78,.0019,'floor')
for name,color in [('green','4e7365'),('blue','526e77'),('milky','e2deca'),('cloud','bdbea9'),('jade','98b9a5'),('mint','adbfac'),('duck','366666'),('coral','a53f2d'),('sand','e1c792'),('navy','2d4552'),('gold','cd8735'),('ink','272523'),('red','ca3828'),('wine','78231d'),('ivory','eee7d7'),('char','17191a'),('ebony','0a0d0d'),('graphite','353633'),('brown','3c2015'),('bottle','1e3a2f'),('amber','683013'),('azur','254a7d'),('clay','846051'),('plum','563549'),('orange','e77932')]:
 material(name,color,.26 if name in ('bottle','ivory','brown','amber','mint','cloud','milky','jade') else .39,0,.31,.00026)
for name,color in [('kraft','ac8256'),('box','9a744f'),('dust','dac298'),('paper','e7dfbf'),('sack','b59468'),('cloth','d2ccb0'),('towel','698888')]:
 material(name,color,.78,0,.43,.001)
for name,color in [('frost','ddffef'),('warm','fff6c9'),('cold','c4edff')]:
 material(name,color,.18,0,0,em=9)
material('led','ff4a1a',.2,0,0,em=2.5)
material('tube','749d90',.19,0,.1,em=.2)
material('glass','394643',.095,.21,.12)
tex=material('活字印刷 | labels','cccbbb',.55,0,0,kind='label')
atlas=Image.new('RGB',(4096,4096),'#eee5c9')
labels={}
@lru_cache(None)
def font(style):
 return ImageFont.truetype('/usr/share/fonts/opentype/noto/Noto'+('Serif' if style==0 else 'Sans')+'CJK-'+('Regular' if style==2 else 'Bold')+'.ttc',112,index=3)
def text(im,word,bounds,col,style=0):
 if not word: return
 f=font(style)
 x,y,w,h=map(int,bounds)
 l,t,r,b=f.getbbox(word)
 mask=Image.new('L',(r-l+12,b-t+12))
 ImageDraw.Draw(mask).text((6-l,6-t),word,fill=255,font=f)
 im.paste('#'+col,(x,y,x+w,y+h),mask.resize((w,h),Image.Resampling.LANCZOS))
def register(key,im):
 i=len(labels)
 assert i<200,i
 x=410*(i%10);y=204*(i//10)
 atlas.paste(im,(x,y))
 labels[key]=(x+3,y+3,402,196)
 return key
def tag(word,bg='e9d8ae',ink='242422',sub='',style=0,frame=True):
 key=(word,bg,ink,sub,style,frame)
 if key not in labels:
  im=Image.new('RGB',(408,202),'#'+bg)
  d=ImageDraw.Draw(im)
  if frame:
   d.rectangle((10,9,398,193),outline='#'+ink,width=3)
   d.rectangle((15,14,393,188),outline='#'+ink,width=1)
  text(im,word,(27,23 if sub else 25,354,103 if sub else 151),ink,style)
  if sub: text(im,sub,(39,142,330,33),ink,2)
  register(key,im)
 return key
def product(word,c1,c2,small='香港製造'):
 key=('product',word)
 if key in labels:return key
 im=Image.new('RGB',(408,202),'#'+c1);d=ImageDraw.Draw(im)
 for y,w in [(7,3),(16,6),(184,6),(195,3)]:d.line((0,y,408,y),fill='#'+c2,width=w)
 variant=sum(ord(c) for c in word)%4
 if variant==0:
  d.ellipse((55,20,353,180),fill='#'+c2)
  d.ellipse((60,25,348,175),outline='#'+c1,width=2)
  text(im,word,(99,45,210,86),c1,1)
  text(im,small,(149,135,110,22),c1)
 elif variant==1:
  d.rectangle((66,39,342,128),fill='#'+c2)
  text(im,word,(95,48,218,68),c1)
  text(im,small,(122,139,164,29),c2,1)
  for x in [74,334]:
   for y in [48,119]:d.ellipse((x-3,y-3,x+3,y+3),fill='#'+c1)
 elif variant==2:
  d.ellipse((105,28,303,74),fill='#'+c2)
  text(im,small,(155,39,98,24),c1,1)
  text(im,word,(82,78,244,78),c2)
  for y in [161,169]:d.line((103,y,304,y),fill='#'+c2,width=2)
 else:
  d.rectangle((58,23,350,179),fill='#'+c2)
  d.rectangle((64,29,344,173),outline='#'+c1,width=2)
  text(im,word,(90,49,227,68),c1,1)
  text(im,small,(126,132,156,24),c1)
  for x in [77,330]:d.line((x,44,x,152),fill='#'+c1,width=2)
 for x in (9,364):
  for j in range(14):d.rectangle((x,47+8*j,x+32-j%4,49+8*j),fill='#'+c2)
 return register(key,im)
def calendar():
 im=Image.new('RGB',(408,202),'#e8dfc7');d=ImageDraw.Draw(im)
 d.rectangle((0,0,408,46),'#b72a16')
 text(im,'永  發  米  行',(41,5,327,37),'ffe697')
 text(im,'一九九一年  •  十一月',(45,52,316,18),'383839',1)
 text(im,'20',(57,76,294,86),'282624',1)
 text(im,'星期三    農曆十月十五',(31,168,346,24),'ad3023',1)
 return register('cal',im)
calendar()
def dial(name):
 im=Image.new('RGB',(408,202),'#e1dcc6');d=ImageDraw.Draw(im)
 for i in range(61):
  a=-pi*.76+tau*i/60*.76
  l=74 if i%5 else 65
  d.line((203+l*2*sin(a),101-l*cos(a),203+161*sin(a),101-80*cos(a)),fill='#323231',width=2 if i%5 else 4)
  if i%5==0:text(im,str(i//5),(190+107*sin(a),94-53*cos(a),22,14),'443328',1)
 text(im,name,(158,138,92,22),'ac372a',1)
 d.line((204,100,157,26),fill='#b42817',width=5)
 d.ellipse((194,95,214,105),fill='#282726')
 return register(name,im)
dial('公斤')
def finish():
 global verts,faces,props,uvs,smooth,group
 if verts:
  mesh=bpy.data.meshes.new(group)
  mesh.from_pydata(verts,[],faces)
  used={s:i for i,s in enumerate(dict.fromkeys(props))}
  for m in used:mesh.materials.append(materials[m])
  mesh.polygons.foreach_set('material_index',np.fromiter((used[m] for m in props),dtype=np.int32))
  mesh.polygons.foreach_set('use_smooth',np.asarray(smooth,dtype=np.bool_))
  if uvs:
   uv=mesh.uv_layers.new(name='店貼')
   for k,texuv in uvs.items():
    for j,pt in zip(mesh.polygons[k].loop_indices,texuv):uv.data[j].uv=pt
  mesh.update()
  ob=bpy.data.objects.new(group,mesh);col.objects.link(ob)
  if bevel:
   m=ob.modifiers.new('Rounded arrises','BEVEL')
   m.width=bevel;m.segments=2;m.harden_normals=True
   m.limit_method='ANGLE';m.angle_limit=.65
 verts=[];faces=[];props=[];uvs={};smooth=[]
verts=[]
finish()
def batch(name,b=.0):
 global group,bevel
 finish();group=name;bevel=b
def mark():return len(verts),len(faces)
def omit(start):
 if occupied:
  n,m=start
  del verts[n:]
  del faces[m:]
  del props[m:]
  del smooth[m:]
  for i in list(uvs):
   if i>=m:del uvs[i]
T=M.Identity(4)
@contextmanager
def at(x=0,y=0,z=0,a=0,rx=0,ry=0,scale=1):
 global T
 orig=T
 T=T @ M.Translation((x,y,z)) @ E((rx,ry,a)).to_matrix().to_4x4() @ M.Scale(scale,4)
 yield
 T=orig
def v(x,y,z):
 verts.append(tuple(T@V((x,y,z))))
 return len(verts)-1
def face(ids,m,soft=False,key=None,uv=None):
 if key:
  x,y,w,h=labels[key]
  uvs[len(faces)]=[((x+s*w)/4096,1-(y+(1-t)*h)/4096) for s,t in (uv or [(0,0),(1,0),(1,1),(0,1)])]
 faces.append(ids);props.append(m);smooth.append(soft)
def box(x,y,z,w,d,h,m):
 a,b,c=w/2,d/2,h/2
 A,B,C,D,F,G,H,J=[v(x+i*a,y+j*b,z+k*c) for k in [-1,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 for f in ((D,C,B,A),(F,G,H,J),(A,B,G,F),(B,C,H,G),(C,D,J,H),(D,A,F,J)):face(f,m)
def label(x,y,z,w,h,key):
 face([v(x+i*w*.5,y,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],'活字印刷 | labels',key=key)
def sign(x,y,z,w,h,key,m='paper',d=.002):
 box(x,y,z,w,d,h,m);label(x,y-d*.5-.0004,z,w,h,key)
def lathe(x,y,z,p,m,n=20,caps=True,soft=True,ir=0):
 rings=[]
 for r,h in p:
  a=[]
  for j in range(n):
   t=tau*j/n
   rr=r*(1+ir*(sin(t*3+h*33)+.36*sin(t*5+h*25)+R(-.45,.45))) if ir else r
   a.append(v(x+rr*sin(t),y-rr*cos(t),z+h))
  rings.append(a)
 if caps:face(rings[0][::-1],m);face(rings[-1],m)
 for a,b in zip(rings,rings[1:]):
  for j in range(n):face((a[j-1],a[j],b[j],b[j-1]),m,soft)
def cyl(x,y,z,r,h,m,n=20):
 lathe(x,y,z,[(r,-h*.5),(r,h*.5)],m,n)
def ball(x,y,z,rx,ry,rz,m,n=12,k=7,ir=0):
 with at(x,y,z):
  global T
  T=T@M.Diagonal((rx,ry,rz,1))
  lathe(0,0,0,[(sin(a),-cos(a)) for a in np.linspace(.11,pi-.11,k)],m,n,ir=ir)
def ring(x,y,z,r,t,m,n=28,k=6):
 lathe(x,y,z,[(r+t*cos(tau*j/k),t*sin(tau*j/k)) for j in range(k+1)],m,n,False)
def wrap(x,y,z,r,h,key,n=18,span=tau):
 a=[];b=[]
 for i in range(n+1):
  t=(i/n-.5)*span
  a.append(v(x+r*sin(t),y-r*cos(t),z-h*.5));b.append(v(x+r*sin(t),y-r*cos(t),z+h*.5))
  if i:face((a[-2],a[-1],b[-1],b[-2]),'活字印刷 | labels',True,key,[((i-1)/n,0),(i/n,0),(i/n,1),((i-1)/n,1)])
def rod(a,b,r,m,n=10):
 a=V(a);b=V(b);d=b-a
 if d.length<1e-5:return
 global T
 old=T
 T=T@M.Translation((a+b)*.5)@d.to_track_quat('Z','Y').to_matrix().to_4x4()
 cyl(0,0,0,r,d.length,m,n); T=old
def wire(pts,r,m,n=7):
 for a,b in zip(pts,pts[1:]):rod(a,b,r,m,n)
def arc(a,b,sag,r,m,n=9):
 wire([tuple(V(a).lerp(V(b),i/n)+V((0,0,-4*sag*i/n*(1-i/n)))) for i in range(n+1)],r,m)
def frontdisk(x,y,z,r,h,m,n=30):
 with at(x,y,z,rx=pi/2):cyl(0,0,0,r,h,m,n)
def bulb(x,y,z,l,color='frost',power=48):
 for i in (-1,1):
  rod((x+i*l*.385,y,z+.05),(x+i*l*.385,y,2.761),.005,'gun')
  box(x+i*(l/2-.009),y,z+.012,.036,.082,.084,'cloud')
  rod((x+i*(l/2-.04),y,z),(x+i*l/2,y,z),.021,'tin')
 box(x,y,z+.048,l,.085,.049,'milky')
 box(x,y,z+.026,l-.05,.129,.009,'tin')
 rod((x-l/2+.03,y,z),(x+l/2-.03,y,z),.019,color,18)
 light=bpy.data.lights.new('T12 • '+color,'AREA')
 light.shape='RECTANGLE';light.size=l-.08;light.size_y=.068
 light.energy=power;light.color={'warm':(1,.79,.52),'frost':(.84,1,.89),'cold':(.76,.9,1)}[color]
 ob=bpy.data.objects.new('光管 • '+color,light);col.objects.link(ob)
 ob.matrix_world=T@M.Translation((x,y,z-.029))
def carton(x,y,z,w,d,h,key=None):
 box(x,y,z+h/2,w,d,h,P(['box','kraft','dust']))
 box(x,y,z+h/2,w*.145,d+.002,h+.002,'sack')
 if key:label(x,y-d/2-.0013,z+h*.46,w*.65,h*.58,key)
 else:
  for j in range(4):box(x-w*.26,y-d/2-.0007,z+h*(.21+j*.052),w*R(.12,.29),.0015,h*.017,'old')
  for i in range(2):box(x+w*(.3+i*.044),y-d/2-.0007,z+h*.69,.006,.0015,h*.19,'old')
def crate(x,y,z,w,d,h,m):
 with at(x,y,z):
  box(0,0,.012,w,d,.024,m)
  for s in [-1,1]:
   for j in range(3):
    box(0,s*(d*.5-.008),h*(.17+j*.33),w,.016,h*.27,m)
    box(s*(w*.5-.009),0,h*(.17+j*.33),.018,d-.022,h*.27,m)
   for q in [-1,1]:
    box(s*(w*.5-.04),q*(d*.5-.026),h*.5,.046,.025,h,m)
    for j in range(3):frontdisk(s*(w*.5-.04),q*d*.5,h*(.17+j*.33),.004,.004,'gun',8)
def stool(x,y,z=.46,m='red'):
 with at(x,y,0):
  cyl(0,0,z-.022,.169,.044,m)
  cyl(0,0,z-.002,.16,.008,m)
  ring(0,0,z*.35,.157,.014,m,16)
  for i in (-1,1):
   for j in (-1,1):rod((i*.135,j*.135,.018),(i*.086,j*.086,z-.035),.018,m)
def cloth(x,y,z,w,h,m,folds=6,open=0):
 with at(x,y,z):
  for j in range(18):
   p=j/17
   row=[]
   for i in range(folds*7+1):
    q=i/(folds*7)
    a=q*tau*folds+.3*sin(q*25+p*3)
    row.append(v((q-.5)*w+open*sin(p*2.1)*(1-q)+.011*sin(p*8+q*2),.034*sin(a)+.008*sin(a*1.8+p*.3)+.012*cos(p*8+q*4),-h*p+p*.012*sin(q*19)+.004*sin(q*44)))
    if j and i:face((row[-2],row[-1],prev[i],prev[i-1]),m,True)
   prev=row
def fan(x,y,z,r=.252):
 with at(x,y,z,scale=r/.252):
  box(0,0,0,.59,.037,.59,'gun')
  frontdisk(0,-.021,0,.258,.032,'ebony',48)
  with at(0,-.055,0,rx=pi/2):
   ring(0,0,-.009,.255,.02,'zinc',36)
   for j in range(5):
    with at(a=tau*j/5,ry=.25):
     ball(.128,.028,.0,.102,.068,.009,'graphite',14)
   cyl(0,0,.043,.079,.046,'ink')
   for j in range(7):
    ring(0,0,.081-j*.004,.05+j*.033,.003,'gun',32,5)
   for j in range(9):
    with at(a=tau*j/9):rod((.04,0,.086),(.25,0,.054),.0035,'zinc',6)
   cyl(0,0,.083,.045,.028,'gun')
   cyl(0,0,.099,.039,.006,'zinc')
  arc((.26,0,-.24),(.42,-.025,.36),.26,.005,'char')
def clock(x,y,z,m='wine'):
 with at(x,y,z):
  frontdisk(0,0,0,.153,.045,m,40)
  frontdisk(0,-.026,0,.138,.012,'milky',40)
  with at(0,-.035,0,rx=pi/2):
   ring(0,0,0,.143,.007,'chrome',40)
   for i in range(12):
    with at(a=tau*i/12):box(0,.115,0,.009,.027,.003,'char')
   for i,a in enumerate([-.83,-3.54,1.9]):
    with at(a=a):box(0,[.03,.04,.047][i],.002+i*.0025,[.011,.007,.003][i],[.086,.113,.139][i],.003,'red' if i==2 else 'char')
   cyl(0,0,.009,.01,.009,'brass')
def switch(x,y,z,n=1):
 with at(x,y,z):
  box(0,0,0,.099*n,.032,.116,'gun')
  box(0,-.019,0,.093*n,.017,.109,'cloud')
  for i in range(n):
   a=.093*(i-(n-1)*.5)
   if i:
    for j in [-1,1]:box(a+.014*j,-.028,-.009,.009,.005,.005,'ebony')
    box(a,-.028,.013,.005,.005,.009,'ebony')
   else:
    box(a,-.031,0,.034,.013,.048,'graphite')
    box(a,-.039,.006,.025,.012,.029,'milky')
  rod((0,0,.04),(0,0,2.495-z),.011,'cement')
def paperwall(x,y,z,key='cal'):
 with at(x,y,z,ry=R(-.039,.039)):
  sign(0,0,0,.289,.406,key,'dust',.015)
  box(0,0,.203,.3,.022,.011,'tin')
  wire([(-.121,-.002,.202),(0,0,.291),(.121,-.003,.202)],.002,'sack')
  frontdisk(0,0,.283,.006,.032,'gun')
def vertical(x,y,z,s,w=.115,h=.562):
 with at(x,y,z,ry=R(-.038,.038)):
  box(0,0,0,w,.002,h,'wine')
  for i,c in enumerate(s):label(0,-.0015,h*(.5-(i+.5)/len(s)),w*.938,h/len(s),tag(c,'a92313','efbd69',frame=False))
def stain(x,y,z,w,h,m):
 with at(x,y,z):
  prev=None
  for j in range(34):
   u=j/33
   top=sin(pi*u)**.3
   a=v((u-.5)*w,0,top*R(.08,.26)*h)
   b=v((u-.5)*w,0,-top*R(.23,1)*h)
   if prev:face((prev[1],b,a,prev[0]),m)
   prev=(a,b)
def shell(k):
 batch('地台 • scuffed floor',.0018)
 box(0,1.8,.006,3.395,3.594,.011,'grout')
 for i in range(15):
  for j in range(16):
   box(-1.575+i*.225,.114+j*.224,.013,.2225,.2215,.011,P([['ochre','grey','ochre','cement'],['grey','slate','grey'],['quarry','ochre','ochre'],['ochre','grey','grey']][k]))
 box(0,.015,.018,3.351,.026,.007,'tin')
 batch('灰泥 • distempered ceiling')
 box(0,1.801,2.783,3.395,3.588,.028,['soot','lime','umber','lime'][k])
 for j in range(2):box(0,1.18+j*1.78,2.744,3.34,.126,.068,['soot','putty','soot','lime'][k])
 for wall,(x,y,a,L) in enumerate([(0,3.578,0,3.37),(-1.678,1.799,pi/2,3.587),(1.678,1.799,-pi/2,3.587)]):
  with at(x,y,0,a):
   batch(['後牆','左牆','右牆'][wall]+' • painted plaster')
   h=[1.22,1.99,1.22,1.36][k]
   box(0,0,1.39,L,.037,2.759,['putty','straw','lime','pea'][k])
   box(0,-.021,h/2,L,.009,h,'grout' if k in (1,2) else ['mould','','','bluewash'][k])
   for i in range(21):
    stain(R(-L*.43,L*.43),-.0193-R(0,.001),R(2.61,2.721),R(.054,.28),R(.011,.245),P(['soot','grout','mould']))
   for i in range(20):
    stain(R(-L*.39,L*.39),-.0258-R(0,.0007),R(.143,.31),R(.042,.30),R(.009,.12),'umber')
   if k in (1,2):
    batch('釉面磚 • ceramic dado',.0021)
    ny=[0,13,8][k];nx=22 if not wall else 23
    pitch=(L-.066)/nx
    for j in range(ny):
     for i in range(nx):
      m=P(['cloud','milky','milky','milky'] if k==1 else ['mint','cloud','jade'])
      if j==ny-2:m='duck' if k==2 else 'jade'
      box(pitch*(i-(nx-1)*.5),-.029,h*(j+.5)/ny,pitch-.003,.012,h/ny-.003,m)
   box(0,-.034,h,L-.045,.024,.022,'gun' if k==0 else 'zinc')
   box(0,-.044,.06,L-.057,.03,.092,'old' if k==0 else 'slate')
   batch('電線 • wall conduits')
   for i in range(I(2,4)):
    zz=2.522+.044*i+R(-.009,.009)
    m=P(['gun','graphite','rust','zinc'])
    rod((-L*.493,-.071,zz),(L*.493,-.071,zz),.012,m)
    for j in range(4):
     xx=(j-1.5)*.94
     rod((xx-.018,-.071,zz),(xx+.018,-.071,zz),.018,'zinc')
   for j in range(2):
    arc((-L*.48,-.078,2.557+j*.03),(L*.474,-.078,2.53),R(.08,.27),R(.0028,.005),'char')
   if wall:
    s=1 if wall==1 else -1
    if k!=wall or k==0:switch(-[1.43,1.349,1.445,1.341][k]*s,-.052,[1.24,1.226,1.146,1.17][k],2 if k!=1 else 1)
    if k!=0 and wall==2 or k==0 and wall==1 or k==1:
     vertical(-1.672*s,-.043,1.731+(-.067 if k==1 else .016),[['生意興隆','出入平安'],['和氣生財','客似雲來'],['生意興隆','出入平安'],['財源廣進','大吉大利']][k][wall-1])
    if k==0 and wall==1 or k==3 and wall==2:paperwall(-1.189*s,-.057,1.73)
    if k==1 or wall==1:
     rod((1.496*s,-.076,.035),(1.496*s,-.076,2.719),.044,'rust' if k==2 else 'zinc',16)
     for j in range(4):cyl(1.496*s,-.076,.13+j*.76,.053,.058,'gun',16)
 batch('日光燈 • suspended fluorescent housings',.0014)
 x,y,z,l,color,power=[(-.23,.195,2.226,1.38,'cold',56),(-.396,.196,2.33,1.455,'frost',58),(-.12,.982,2.412,1.36,'frost',50),(-.12,.187,2.327,1.52,'cold',54)][k]
 bulb(x,y,z,l,color,power)
 arc((x+l*.4,y,z+.06),(1.536,y+.28,2.607),.115,.005,'char')
 x,y,z,l,color,power=[(-.343,2.41,2.394,1.03,'frost',43),(.24,2.54,2.389,1.05,'warm',46),(-.313,2.69,2.422,1.023,'warm',41),(.21,2.635,2.41,1.18,'frost',47)][k]
 bulb(x,y,z,l,color,power)
 arc((x-l*.4,y,z+.06),(-1.556,y+.39,2.607),.095,.005,'gun')
def counter(k):
 batch('櫃台 • counter frame',.0035)
 x=-.29;w=2.49
 top=['ply','pot','old','pine'][k]
 body=['old','zinc','oak','teak'][k]
 box(x,.625,.865,w,.41,.056,top)
 box(x,.625,.896,w+.01,.41,.008,['green','chrome','zinc','mint'][k])
 box(x,.425,.86,w,.012,.021,['tin','tin','gun','brass'][k])
 for i in range(4):
  for j in (-1,1):
   box(x+(w-.104)*(i/3-.5),.625+j*.156,.446,.064,.061,.802,body)
   box(x+(w-.104)*(i/3-.5),.625+j*.156,.064,.069,.065,.087,'gun')
 for z in [.127,.411]:
  box(x,.629,z,w-.056,.382,.035,body)
 if k==1:
  box(x,.477,.465,w-.074,.041,.736,'grout')
  for i in range(16):
   for j in range(5):box(x+.1495*(i-7.5),.437,.179+.145*j,.146,.041,.142,P(['cloud','milky','milky']) if j!=3 else 'jade')
  box(x,.429,.096,w-.066,.023,.038,'zinc')
 elif k==0:
  for j in range(3):
   xx=x+(j-1)*.786
   box(xx,.464,.63,.736,.077,.359,'old')
   for i in range(3):
    box(xx,.421,.503+i*.115,.718,.035,.105,P(['oak','teak','tobacco']))
    box(xx,.401,.512+i*.115,.135,.019,.023,'gun')
    box(xx,.387,.512+i*.115,.121,.013,.015,'tin')
   carton(xx,.63,.145,R(.44,.69),.334,.221)
 elif k==3:
  box(x,.775,.48,w-.094,.021,.715,'old')
  for j in [0,1]:box(x,.434,.145+j*.28,w-.061,.034,.017,'brass')
 else:
  for j in range(10):box(x+(j-4.5)*.245,.456,.482,.239,.022,.718,P(['old','tobacco','oak']))
def bench(x,y,z,w,d,m='ply'):
 box(x,y,z-.021,w,d,.042,m)
 for j in [-1,1]:
  for i in [-1,1]:box(x+i*(w/2-.042),y+j*(d/2-.037),z/2,.051,.055,z-.046,'gun' if m=='pot' else 'old')
 box(x,y+d*.5-.044,z*.42,w-.092,.054,.077,'zinc' if m=='pot' else 'oak')
def rack(x,y,z,w,d,levels,m='ply',back=False):
 for j in [-1,1]:
  for i in [-1,1]:box(x+i*(w/2-.019),y+j*(d/2-.012),z/2,.034,.021,z-.02,'gun' if m=='pot' else 'old')
 if back:box(x,y+d*.495,z*.5,w,.015,z-.04,'tobacco' if m!='pot' else 'zinc')
 for h in levels:
  box(x,y,h-.018,w,d,.036,m)
  box(x,y-d*.5,h-.013,w+.007,.012,.027,'zinc' if m=='pot' else 'teak')
def door(x,m='duck',c='towel'):
 with at(x,3.477,0):
  box(0,.035,1.056,.85,.027,2.08,'char')
  for i in (-1,1):box(i*.423,0,1.078,.069,.089,2.12,'old')
  box(0,0,2.128,.917,.078,.069,'old')
  box(-.212,-.003,1.033,.394,.034,2.025,m)
  for i in range(4):
   box(-.212,-.023,1.86-.47*i,.328,.013,.421,'green')
   box(-.212,-.031,1.86-.47*i,.295,.013,.381,m)
  frontdisk(-.068,-.046,.963,.029,.059,'brass')
  rod((-.445,-.074,2.091),(.451,-.074,2.091),.012,'zinc')
  cloth(.116,-.095,2.09,.546,1.91,c,8,.266)
  vertical(-.209,-.044,1.693,'招財進寶',.119,.444)
def pendant(x,y,z,r=.172,m='red',power=9):
 with at(x,y,z):
  rod((0,0,.124),(0,0,2.767-z),.006,'char')
  cyl(0,0,.166,.039,.082,'ink')
  lathe(0,0,0,[(r,0),(r,.011),(r*.967,.023),(r*.496,.142),(.049,.162),(.034,.161)],m,32)
  ring(0,0,.003,r,.005,m,32)
  ball(0,0,-.007,.044,.044,.056,'warm',16)
  if power:
   light=bpy.data.lights.new('鎢絲燈 • 60W','AREA')
   light.shape='DISK';light.size=.17;light.energy=power;light.color=(1,.61,.31)
   ob=bpy.data.objects.new('鎢絲燈 • enamel shade',light);col.objects.link(ob)
   ob.matrix_world=T@M.Translation((0,0,-.068))
def radio(x,y,z,m='tin',a=0,scale=1):
 with at(x,y,z,a,scale=scale):
  box(0,0,.134,.524,.152,.256,'graphite')
  box(0,-.052,.134,.526,.057,.254,m)
  for i in [-1,1]:
   box(.198*i,0,.006,.046,.128,.012,'char')
   xx=i*.162
   frontdisk(xx,-.083,.107,.091,.009,'gun')
   with at(xx,-.09,.107,rx=pi/2):
    ring(0,0,0,.087,.004,'chrome',28)
    cyl(0,0,0,.084,.007,'char',32)
    ring(0,0,.004,.066,.005,'ink')
    cyl(0,0,.005,.036,.009,'graphite')
    for j in range(-11,12):
     dz=j*.007
     box(0,dz,.012,2*sqrt(.084**2-dz**2),.0019,.002,'gun')
   box(.203*i,.0,.301,.016,.037,.091,'char')
   box(.203*i,.0,.308,.017,.016,.056,'chrome')
  box(0,0,.345,.42,.036,.024,'ink')
  box(0,-.083,.224,.457,.007,.04,'char')
  for j in range(46):
   box((j-23)*.0095,-.088,.225,.0012,.002,.012 if j%4==0 else .006,'milky')
  box(-.091,-.09,.225,.004,.003,.028,'red')
  box(0,-.083,.116,.136,.008,.157,'chrome')
  box(0,-.09,.121,.131,.015,.147,'ink')
  box(0,-.098,.11,.106,.006,.064,'glass')
  for s in [-1,1]:
   frontdisk(.026*s,-.102,.109,.011,.004,'milky',12)
   frontdisk(.026*s,-.105,.109,.004,.004,'char',8)
  label(0,-.0982,.171,.111,.024,tag('STEREO','282527','e7ded2',style=1,frame=False))
  for j in range(6):box((j-2.5)*.021,-.089,.031,.018,.024,.021,'coral' if not j else 'tin')
  for j in [-1,1]:
   cyl(.155*j,-.031,.271,.016,.024,'gun')
   cyl(.155*j,-.031,.283,.014,.004,'chrome')
  rod((-.233,.053,.274),(.196,.053,.274),.006,'chrome')
def tv(x,y,z,a=0,scale=1,m='old'):
 with at(x,y,z,a,scale=scale):
  box(0,0,.206,.536,.342,.375,m)
  box(0,.151,.204,.335,.121,.274,'ink')
  box(0,-.171,.204,.52,.032,.352,'gun')
  box(-.044,-.186,.204,.411,.021,.324,'char')
  xx=-.044;zz=.204
  prev=None
  for k in range(11):
   p=1-k/11
   row=[]
   for j in range(32):
    a=tau*j/32
    f=lambda u:math.copysign(abs(u)**.42,u)
    row.append(v(xx+.19*p*f(cos(a)),-.217+.019*p*p,zz+.149*p*f(sin(a))))
   if prev:
    for j in range(32):face((prev[j-1],prev[j],row[j],row[j-1]),'glass',True)
   prev=row
  face(prev,'glass',True)
  box(.205,-.185,.196,.083,.015,.322,'graphite')
  for j in range(2):
   h=.335-j*.075
   frontdisk(.208,-.194,h,.029,.017,'tin')
   frontdisk(.208,-.209,h,.025,.02,'char')
   with at(.208,-.219,h,ry=R(-1,1)):box(0,0,0,.005,.004,.044,'milky')
  for j in range(17):box(.205,-.197,.079+j*.008,.066,.009,.003,'gun')
  for i in [-1,1]:
   box(.194*i,0,.017,.042,.304,.034,'char')
   for j in range(12):box(.268*i,.108-.014*j,.26,.002,.006,.144,'ink')
  label(.205,-.2,.054,.068,.014,tag('HONG KONG','1f231f','dfc69c',style=1,frame=False))
def board(x,y,z,a=0,scale=1):
 with at(x,y,z,a,scale=scale):
  box(0,0,.006,.334,.228,.011,'duck')
  for j in range(24):
   u=R(-.149,.155);vv=R(-.099,.089)
   box(u,vv,.012,.003,R(.012,.048),.0012,'brass')
  for j in range(4):
   for i in range(7):
    xx=(i-3)*.044;yy=(j-1.5)*.051
    k=I(0,5)
    if k==0:
     cyl(xx,yy,.031,.012,.04,'ink',10)
     cyl(xx,yy,.052,.011,.002,'tin',10)
    if k==1:
     box(xx,yy,.02,.023,.043,.016,'char')
     for q in range(5):box(xx,yy+.007*(q-2),.015,.034,.003,.004,'chrome')
    if k==2:
     box(xx,yy,.023,.027,.032,.024,P(['navy','amber','red','clay']))
    if k>=3:
     for p in [-1,1]:
      rod((xx-.017,yy+p*.009,.017),(xx+.017,yy+p*.009,.017),.0015,'tin',5)
      rod((xx-.011,yy+p*.009,.017),(xx+.011,yy+p*.009,.017),.004,'sand',8)
      for q in range(2):
       x1=xx-.008+.006*q
       rod((x1,yy+p*.009,.017),(x1+.002,yy+p*.009,.017),.0042,P(['red','char','blue']),8)
  for j in range(6):
   arc((R(-.133,.133),R(-.08,.08),.022),(R(-.142,.139),R(-.08,.08),.029),R(-.012,-.065),.0019,P(['red','ink','navy','gold']))
def tester(x,y,z,a=0):
 with at(x,y,z,a):
  box(0,0,.134,.392,.308,.247,'duck')
  box(0,-.153,.136,.399,.021,.246,'cloud')
  box(-.076,-.17,.145,.188,.016,.155,'char')
  box(-.076,-.18,.145,.165,.009,.132,'tube')
  for i in range(-4,5):box(-.076+i*.017,-.185,.145,.001,.002,.128,'green')
  for i in range(-3,4):box(-.076,-.185,.145+i*.017,.164,.002,.001,'green')
  for j in range(4):
   for i in range(3):
    x1=.058+.05*i;z1=.055+.054*j
    r=.018 if i!=1 else .013
    frontdisk(x1,-.173,z1,r,.029,'ink',12)
    frontdisk(x1,-.189,z1,r*.7,.01,'tin',12)
    with at(x1,-.194,z1,ry=R(-2,2)):box(0,0,.006,.002,.002,.008,'char')
  for j in range(8):box(.197,.095-j*.022,.178,.006,.009,.097,'char')
  for i in [-1,1]:
   box(.146*i,0,.009,.037,.271,.018,'char')
  label(-.108,-.167,.043,.12,.023,tag('OSCILLOSCOPE','c3c3b5','272821',style=1,frame=False))
  frontdisk(-.015,-.17,.043,.006,.01,'led',12)
def spool(x,y,z,r,m):
 h=r*1.48
 cyl(x,y,z+h/2,r*.91,h,m,18)
 for j in range(6):ring(x,y,z+h*(j+.5)/6,r*.93,.0035,m,14,5)
 for j in [0,1]:
  cyl(x,y,z+.003+j*h,r*1.108,.008,'cloud',16)
  cyl(x,y,z+.007+j*h,r*.314,.003,'gun',12)
def lamp(x,y,z):
 with at(x,y,z):
  cyl(0,0,.016,.097,.032,'ink')
  cyl(0,0,.034,.079,.024,'green')
  for j in [-1,1]:
   wire([(.011*j,0,.046),(-.146+.011*j,.024,.292),(.117+.011*j,.028,.467)],.006,'gun')
  frontdisk(-.146,.021,.292,.026,.037,'zinc')
  with at(.132,.022,.463,ry=-.572):
   lathe(0,0,0,[(.095,-.139),(.096,-.132),(.048,-.042),(.043,-.013),(.03,.003)],'green',22)
   ring(0,0,-.135,.092,.005,'chrome')
   ball(0,0,-.144,.032,.032,.037,'warm')
   cyl(0,0,.024,.028,.047,'ink')
  arc((.124,.031,.494),(-.156,.043,.297),.11,.003,'char')
def shop0():
 batch('舊收音機 • service bench',.001)
 radio(-1.189 if occupied else -.873,.628,.90,'cloud',-.071,1.06)
 tester(.655,.623,.9,-.09)
 lamp(-.834 if occupied else -.538,.726 if occupied else .661,.90)
 batch('元件 • bench repair')
 start=mark()
 board(-.103,.601,.9,.138,1.064)
 for j in range(3):
  spool(-1.219-.078*j,.55+R(-.029,.102),.90,.037,P(['copper','tin','red']))
 for i in range(5):
  x=R(-.42,-.29);y=R(.462,.722)
  cyl(x,y,.922,.01,.044,'char',10)
  cyl(x,y,.944,.009,.003,'tin',10)
 for i in range(11):frontdisk(R(-.36,.128),R(.441,.494),.904,.004,.011,'gun',8)
 for j in range(2):
  m=['red','char'][j]
  arc((.81-j*.097,.431,.951),(.378-j*.11,.408,.91),.29-.037*j,.003,m,16)
  rod((.378-j*.11,.408,.91),(.199-j*.095,.581,.923),.006,m)
  rod((.199-j*.095,.581,.923),(.159-j*.095,.61,.926),.002,'chrome')
 with at(.292,.694,.913,-.382):
  rod((-.12,0,0),(-.024,0,0),.004,'zinc')
  rod((-.024,0,0),(.102,0,0),.016,'gold')
  for j in range(5):ring(0,0,.003,.008+j*.002,.002,'tin',10)
  arc((.101,0,0),(.267,.005,.016),-.09,.004,'char')
 for j in range(10):
  with at(-1.373,.686,.9+.002*j,R(-.16,.12)):box(0,0,.001,.184,.159,.002,'paper')
 omit(start)
 if occupied:
  state=rd.getstate()
  board(-.595,.581,.9,.077,.963)
  for j in range(3):spool(-1.212-.093*j,.473,.90,.034,['tin','red','copper'][j])
  for j in range(5):
   cx=-.871+.016*j
   cyl(cx,.475+.023*j,.922,.01,.044,'char',10)
   cyl(cx,.475+.023*j,.944,.009,.003,'tin',10)
  rod((-.704,.762,.914),(-.612,.759,.914),.004,'zinc')
  rod((-.612,.759,.914),(-.483,.755,.914),.014,'gold')
  arc((-.483,.755,.914),(-.424,.772,.905),-.06,.004,'char')
  rd.setstate(state)
 batch('裝配台 • parts and equipment',.002)
 bench(-.262,3.153,.779,2.39,.677)
 rack(-.263,3.315,2.343,2.408,.397,[1.338,1.822,2.313],'tobacco',True)
 tv(-.988,3.105,.78,.09,.985)
 radio(-.143,3.129,.78,'tin',-.072,1.227)
 for j in range(3):
  carton(.49,3.202,.779+.172*j,.491,.353,.171)
 for i in range(3):
  xx=-1.197+.518*i
  if i==2:radio(xx,3.292,1.338,'graphite',.018,.826)
  else:tv(xx,3.294,1.338,0,.857,P(['old','teak','navy']))
 for j in range(4):
  for i in range(2):carton(.336+i*.35,3.331,1.338+j*.111,.328,.284,.109)
 for i in range(6):
  x=-1.241+.368*i
  carton(x,3.316,1.822,.348,.314,R(.221,.369),tag(P(['收音機','電池','晶體管','揚聲器']),'b69b69','413b34',style=1))
  if i%2:carton(x,3.327,2.313,.305,.282,.159)
 with at(-1.43,1.895,0,pi/2):
  bench(0,0,.853,2.068,.42,'old')
  rack(0,.056,2.159,2.124,.287,[1.377,1.795,2.141],'tobacco')
  radio(-.605,-.035,.853,'gun',.15,.96)
  tester(.018,-.028,.853)
  for i in range(9):
   for j in range(3):
    xx=(i-4)*.206;zz=1.436+.122*j
    box(xx,.081,zz,.198,.211,.113,P(['blue','green','graphite']))
    box(xx,-.03,zz,.191,.015,.103,'duck')
    box(xx,-.039,zz,.126,.007,.054,'dust')
    box(xx,-.054,zz-.021,.068,.019,.014,'zinc')
  for i in range(5):carton((i-2)*.377,.065,1.795,.353,.233,R(.158,.296))
  for i in range(4):spool(.424+i*.138,-.048,.853,.062,P(['copper','tin']))
 with at(1.379,2.229,0,-pi/2):
  rack(0,0,2.131,2.15,.516,[.083,.646,1.163,1.696,2.121],'old',True)
  for j,h in enumerate([.083,.646,1.163,1.696]):
   for i in range(3):
    xx=.656*(i-1)
    if i==1 and j!=2:radio(xx,-.044,h,'tin',R(-.11,.11))
    elif j==3 or (j==1 and i==0):carton(xx,0,h,.557,.43,.343)
    else:tv(xx,-.043,h,R(-.085,.08),1.021,P(['ink','old','teak']))
 batch('牆身 • electrical fittings')
 fan(1.223,3.466,2.139,.224)
 clock(1.232,3.488,1.568,'green')
 with at(1.574,.623,0,-pi/2):
  sign(0,0,1.61,.693,.323,tag('修理電器','ded5b0','8a2a23','電視機  •  收音機  •  錄音機'),'old',.013)
  for i in range(4):
   x=(i-1.6)*.169
   rod((x,.041,2.114),(x,-.154,2.114),.009,'zinc')
   for j in range(5):
    with at(x,-.082+j*.012,2.018,rx=pi/2):
     ring(0,0,0,.107+R(-.008,.009),.005,P(['char','ink','gun','red']),19,5)
   arc((x,-.101,2.11),(x-.088,-.095,1.839),.038,.003,'char')
 sign(-1.087,.393,.682,.503,.174,tag('代客修理','e5d9af','842523','各款電器  電唱機  收音機'),'kraft',.006)
 for i in [-1,1]:frontdisk(-1.087+i*.223,.388,.737,.006,.008,'tin')
 stool(.551,2.25,.512,'old')
 stool(-.852,1.715,.53,'duck')
 crate(-.94,3.032,.019,.692,.588,.324,'pine')
 carton(.234,3.122,.018,.717,.539,.447)

merch=[
 ('生抽王','9c2114','ffe4a8','頭抽豉油'),('蠔油','c54119','f6d95e','上等蠔油'),('老抽','401f13','e9c078','香港製造'),
 ('麻油','bf3111','eddabe','純正芝麻'),('陳醋','d4b881','282328','醇香陳釀'),('辣椒醬','bd2716','eee2b7','桂林風味'),
 ('午餐肉','9f2819','f4c66d','上等豬肉'),('豆豉鯪魚','d3a23d','9c2913','廣州特產'),('沙甸魚','bb3c24','eac89d','茄汁浸製'),
 ('淡奶','2e7189','e9e7db','特級淡奶'),('煉奶','345478','e4debe','全脂加糖'),('紅豆','cbc092','9d3221','精選出品'),
 ('菠蘿','28705c','f2df8e','糖水菠蘿'),('粟米湯','e4bd52','365335','香甜粟米'),('白胡椒','c89239','49352c','精選胡椒'),
 ('豆腐乳','a82d26','dac181','香滑可口'),('薑醋','763d1d','d9c691','精心釀製'),('魚露','986632','fff2c4','上等魚露'),
 ('麥精','88512b','dfc196','營養飲品'),('檸檬茶','d8bd4f','914621','清涼解渴'),('豆奶','e1bc68','783b1d','樽裝豆奶'),
 ('茉莉茶','325747','e2b66d','上等茶葉'),('龍井','47776d','f0d7ad','上等茶葉'),('普洱','922f24','ecc177','雲南茶葉'),
 ('全蛋麵','bd271a','edcd72','港式麵食'),('銀絲麵','286376','ece0b7','香港製造'),('蝦子麵','dc9d42','9a301e','真材實料'),
 ('味精','d8cf9a','b52115','提味增鮮'),('蔗糖','b55a2b','f2d79e','原蔗提煉'),('生粉','6d9568','efe7c8','精製粟粉'),
 ('花生油','caa039','9d2114','純正花生'),('冬菇','6f4530','e3c887','原木栽培'),('腐竹','c99759','862a19','精選黃豆'),
 ('豉油','476759','efe6c2','天然生曬'),('菜心','334e28','bfb658','精選菜心'),('沙薑粉','c48a33','703722','純正沙薑')]
def bottle(x,y,z,i=0,scale=1):
 with at(x,y,z,R(-.61,.62),scale=scale):
  m=['brown','bottle','brown','amber','brown','brown'][i%6]
  cap=['red','gold','wine','coral'][i%4]
  lathe(0,0,0,[(.033,0),(.038,.008),(.038,.165),(.036,.18),(.023,.2),(.014,.211),(.014,.272)],m,12)
  wrap(0,0,.104,.0384,.106,product(*merch[i]),12,3.68)
  cyl(0,0,.271,.017,.024,cap,12)
  cyl(0,0,.26,.018,.004,'brass',12)
def can(x,y,z,i=7,scale=1):
 with at(x,y,z,R(-.69,.63),scale=scale):
  cyl(0,0,.056,.043,.11,'tin',14)
  for j in [0,1]:cyl(0,0,.003+j*.105,.044,.006,'chrome',14)
  wrap(0,0,.056,.0436,.098,product(*merch[i]),14,4.7)
def crock(x,y,z,i=15,scale=1):
 with at(x,y,z,R(-.38,.38),scale=scale):
  lathe(0,0,0,[(.051,0),(.063,.009),(.065,.106),(.047,.135),(.048,.154)],P(['brown','amber','bottle']),14)
  wrap(0,0,.061,.0656,.082,product(*merch[i]),14,3.86)
  cyl(0,0,.151,.051,.016,['gold','red','wine','cloud'][i%4],14)
def chopsticks(x,y,z):
 with at(x,y,z):
  cyl(0,0,.062,.047,.124,'ivory',16)
  ring(0,0,.121,.047,.003,'azur',16,4)
  ring(0,0,.021,.047,.002,'azur',16,4)
  for i in range(22):
   q=tau*i/22;r=R(.022,.048)
   rod((r*.66*sin(q),r*.66*cos(q),.108),(r*1.38*sin(q),r*1.38*cos(q),R(.201,.257)),.0036,P(['bamboo','pine','wine']),6)
def pot(x,y,z,r,h,lid=True,m='pot'):
 with at(x,y,z):
  lathe(0,0,0,[(r*.9,0),(r,.019),(r,h),(r-.006,h),(r-.008,.018)],m,26)
  ring(0,0,h,r,.006,'chrome')
  for i in [-1,1]:
   wire([(i*r,-r*.33,h*.81),(i*(r+.049),-r*.25,h*.84),(i*(r+.049),r*.25,h*.84),(i*r,r*.33,h*.81)],.008,'tin')
   rod((i*(r+.049),-r*.24,h*.84),(i*(r+.049),r*.24,h*.84),.011,'gun')
  if lid:
   lathe(0,0,h,[(r,.003),(r,.009),(r*.86,.016),(r*.56,.032),(.026,.041)],'chrome',26)
   cyl(0,0,h+.055,.021,.032,'ink')
   cyl(0,0,h+.072,.038,.02,'ink')
  else:cyl(0,0,h-.029,r-.007,.013,'amber',26)
def bowl(x,y,z,n=1,r=.098,m='ivory',soup=False):
 with at(x,y,z,scale=r/.098):
  for j in range(n):
   with at(R(-.002,.002),R(-.002,.002),j*.023):
    lathe(0,0,0,[(.044,0),(.045,.011),(.056,.015),(.073,.028),(.088,.044),(.098,.078),(.093,.078),(.082,.045),(.067,.03),(.042,.017)],m,18)
    ring(0,0,.073,.097,.002,'azur',18,4)
    if not j:ring(0,0,.021,.065,.0018,'azur',18,4)
  if soup:
   cyl(0,0,.057,.087,.006,'amber')
   for j in range(17):
    with at(R(-.024,.024),R(-.025,.024),R(.058,.066),0,R(-.11,.13),R(-.08,.13)):
     ring(0,0,0,R(.019,.047),.0019,'sand',12,4)
   for i in range(5):
    a=R(0,tau)
    ball(.052*sin(a),.052*cos(a),.069,.021,.018,.014,'sand',9,5,.08)
   for i in range(24):
    with at(R(-.046,.046),R(-.044,.044),R(.066,.072),R(0,tau)):box(0,0,0,.009,.004,.005,'mould' if i%2 else 'green')
   for i in [-1,1]:
    rod((-.09,-.029+i*.006,.082),(.154,.026+i*.009,.087),.0034,'bamboo',6)
def steamer(x,y,z,n=4,r=.164):
 with at(x,y,z,scale=r/.164):
  for j in range(n):
   with at(R(-.003,.003),R(-.003,.003),j*.084,R(0,tau)):
    lathe(0,0,0,[(.15,0),(.164,.009),(.164,.087),(.151,.087),(.152,.016)],P(['pine','bamboo']),24)
    for j2 in [0,1]:ring(0,0,.016+.055*j2,.164,.003,'tobacco',24,4)
    for i in range(9):
     with at(a=tau*i/9):box(0,.164,.046,.014,.004,.045,'ply')
  z1=.084*n
  for j in range(7):
   a=tau*j/6;r=.099 if j<6 else 0
   with at(r*sin(a),r*cos(a),z1-.058):
    lathe(0,0,0,[(.033,0),(.044,.022),(.044,.046),(.029,.062),(.015,.067),(.009,.072)],'milky',12,ir=.044)
def kitchenrack(x,y,z,w):
 with at(x,y,z):
  rod((-w*.5,0,0),(w*.5,0,0),.012,'chrome')
  for i in [-1,1]:rod((i*w*.48,0,0),(i*w*.48,.127,0),.009,'tin')
  for j in range(6):
   x1=(j-2.5)*w*.16
   with at(x1,0,-.01,ry=R(-.078,.104)):
    with at(rx=pi/2):ring(0,0,0,.021,.003,'tin',10)
    h=R(.209,.316)
    rod((0,0,-.019),(0,0,-h),.007,'pot')
    rod((0,0,-.026),(0,0,-h*.47),.012,P(['old','gun','oak']))
    if j in (1,4):
     with at(0,0,-h-.087,rx=pi/2+.17):
      for i in range(7):ring(0,0,-(6-i)*.008,.016+i*.013,.002,'chrome',18,5)
      for i in range(8):rod((0,0,-.06),(.093*sin(tau*i/8),.093*cos(tau*i/8),0),.0019,'chrome')
    elif j in (2,5):box(0,0,-h-.031,.091,.005,.082,'pot')
    else:ball(0,-.014,-h-.037,.056,.027,.05,'pot')
def hood(x,y,z,w,d):
 with at(x,y,z):
  box(0,0,0,w,d,.137,'zinc')
  box(0,0,-.071,w+.02,d+.012,.043,'tin')
  bot=[v(w*.5*i,d*.5*j,.067) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
  top=[v(w*.31*i,d*(.28*j+.164),.363) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
  for q in range(4):face((bot[q-1],bot[q],top[q],top[q-1]),'tin')
  box(0,.164*d,.363,w*.62,d*.56,.018,'zinc')
  box(0,.16*d,(.363+2.763-z)/2,.404,.333,2.763-z-.363,'zinc')
  for j in range(13):box(0,.16*d,(.363+(2.763-z-.363)*j/13),.432,.363,.015,'tin')
  for j in range(13):box(0,(j-6)*d*.062,-.094,w*.936,.022,.023,'gun')
def stove(x,y,z,w,d):
 with at(x,y,z):
  box(0,0,-z*.50,w,d,z-.04,'tin')
  box(0,-d*.5,-.148,w,.034,.216,'zinc')
  for i in [-1,1]:
   frontdisk(i*w*.26,-d*.51-.018,-.142,.034,.056,'ink',14)
   box(i*w*.26,-d*.51-.049,-.142,.016,.031,.072,'gun')
   cyl(i*w*.25,0,0,w*.201,.052,'char')
   ring(i*w*.25,0,.021,w*.182,.015,'gun',24)
  box(0,d*.5,.087,w,.033,.214,'pot')
def menu(x,y,z):
 with at(x,y,z,ry=.008):
  box(0,0,0,.854,.025,.719,'old')
  box(0,-.014,0,.822,.016,.698,'paper')
  label(0,-.023,.274,.494,.097,tag('粥 粉 麵 飯','e6d6b3','9b2016',frame=False))
  for j,(meal,price) in enumerate([('鮮蝦雲吞麵','六元'),('柱侯牛腩麵','七元'),('魚蛋河粉','五元'),('叉燒飯','八元'),('白灼菜心','四元'),('清湯淨麵','三元')]):
   label(-.107,-.0227,.17-.085*j,.48,.079,tag(meal,'e6d6b3','302927',frame=False))
   label(.246,-.0227,.17-.085*j,.185,.079,tag(price,'e6d6b3','9e2415',frame=False))
def shop1():
 batch('熟食檔 • pots and bamboo steamers')
 pot(-.89,.625,.901,.175,.237,False)
 steamer(-1.313,.619,.901,5,.162)
 with at(-.865,.648,1.093,ry=.244):
  rod((0,0,0),(0,0,.367),.011,'pot')
  rod((0,0,.218),(0,0,.387),.016,'oak')
  ring(0,0,.39,.017,.003,'gun',9)
 for i in range(5):ball(R(-.945,-.796),R(.577,.686),1.112,.023,.024,.016,'sand')
 bottle(-.555,.727,.901,0,.75)
 crock(-.527,.541,.901,5,.738)
 bottle(-.46,.724,.901,3,.77)
 crock(-.391,.567,.901,15,.63)
 start=mark()
 cyl(-.071,.614,.923,.161,.044,'pine',28)
 bowl(-.071,.614,.945,1,.109,soup=True)
 bowl(.181,.572,.901,1,.092,soup=True)
 omit(start)
 bowl(.469,.571,.901,7,.103)
 bowl(.696,.579,.901,11,.107)
 chopsticks(.873,.697,.901)
 crock(.875,.515,.901,5,.78)
 bowl(.391 if occupied else .334,.733,.901,4,.058)
 batch('煮食爐 • kitchen equipment',.002)
 with at(-1.238,1.873,0,pi/2):
  stove(0,0,.747,1.543,.687)
  pot(-.387,0,.774,.265,.351,True)
  lathe(.398,0,.773,[(.057,0),(.132,.027),(.204,.064),(.258,.137),(.278,.16),(.267,.16),(.196,.069),(.116,.031),(.048,.012)],'gun',24)
  rod((.437,-.235,.899),(.509,-.511,.974),.017,'old')
  hood(0,0,1.935,1.695,.75)
  kitchenrack(0,.265,1.743,1.276)
 bench(-.298,3.126,.825,2.568,.661,'pot')
 rack(-.548,3.338,2.018,1.86,.362,[1.405,1.823],'pot')
 door(1.097,'green','cloth')
 fan(-1.142,3.493,2.194,.217)
 clock(.155,3.502,2.139)
 kitchenrack(-.307,3.079,1.831,1.526)
 with at(1.453,2.022,0,-pi/2):
  bench(0,0,.774,1.929,.356,'ply')
  box(0,0,.783,1.93,.36,.017,'jade')
  menu(.067,.134,1.669)
  for x1 in [-.783,.761]:
   chopsticks(x1,0,.792)
   bottle(x1-.091,0,.792,4,.726)
   crock(x1+.095,0,.792,5,.62)
  for x1 in [-.424,.342]:
   bowl(x1,0,.792,1,.091,soup=True)
  stool(-.407,-.498,.452)
  stool(.491,-.548,.452,'duck')
 batch('調味料 • serving bowls')
 for i in range(7):
  x1=-1.29+.237*i
  if i<3:
   pot(x1,3.355,.825,.084,.143)
   crock(x1,3.085,.826,rd.randrange(14,18))
  else:bowl(x1,3.224,.825,I(4,11),R(.084,.106))
  bowl(x1,3.333,1.405,I(5,10),R(.082,.096))
  if i in [1,2,3,5,6]:
   for j in range(2):bottle(x1+(j-.5)*.098,3.309,1.823,I(0,5),R(.753,.986))
  else:crock(x1,3.321,1.823,I(14,17),1.254)
 pot(.531,3.133,.825,.185,.27,True)
 crate(-.52,3.237,.018,.722,.484,.317,'bamboo')
 bowl(-.554,3.266,.041,12,.143)
 carton(.218,3.16,.019,.533,.433,.39)
 with at(1.605,.542,0,-pi/2):vertical(0,0,1.641,'馳名雲吞麵',.211,.811)
 with at(-1.583,.688,0,pi/2):sign(0,0,1.946,.401,.203,tag('粥粉麵飯','eedeb4','992111'),'old',.011)
 rod((.35,.548,2.205),(1.616,.548,2.205),.018,'gun')
 rod((.35,.548,2.212),(.35,.548,2.715),.006,'zinc')
 for j,s in enumerate(['雲吞麵','魚蛋粉','牛腩麵','叉燒飯','鮮蝦餃']):
  with at(.507+j*.234,.547,2.165,R(-.128,.161),ry=R(-.04,.04)):
   rod((0,0,0),(0,0,.062),.003,'brass')
   box(0,0,-.192,.181,.021,.403,'oak')
   box(0,-.011,-.192,.161,.005,.391,'paper')
   for i,c in enumerate(s):label(0,-.0142,-.069-i*.121,.133,.118,tag(c,'e3d1a5','972519' if j%2==0 else '2b2522',frame=False))
 with at(-.372,.397,.627,ry=-.008):sign(0,0,0,.614,.172,tag('即叫即製','ede3cd','912515',style=1),'tin',.012)
 for j in [-1,1]:frontdisk(-.372+j*.291,.388,.689,.006,.011,'tin')

for name,color in [('choy','4c792b'),('stem','b3c967'),('mustard','698f36'),('savoy','729950'),('romaine','87aa45'),('tender','a4bb60'),('pak','386633'),('emerald','26552f'),('forest','25462b'),('kale','2d5929'),('limeleaf','739c38'),('pale','cdd489'),('root','eae3bb'),('daikon','e2dfbf'),('ginger','bd9356'),('russet','976236'),('taro','866048'),('tomato','bf2f15'),('ripe','d24618'),('pepper','9f2110'),('yam','ad5136'),('corn','e8b73b'),('carrot','e87a27'),('tangerine','d96c18'),('eggplant','472543'),('aubergine','362034'),('melon','829334'),('onion','b58947'),('grass','567e22'),('garlic','d6c7a2')]:
 material(name,color,.57 if name in ['russet','ginger','onion','root','daikon','garlic'] else .375,0,.59,.00042,'leaf')
def newscale(x,y,z,m='duck',a=0,s=1):
 with at(x,y,z,a,scale=s):
  box(0,0,.022,.29,.225,.038,m)
  for j in [-1,1]:
   for k in [-1,1]:cyl(.116*j,.088*k,.009,.014,.018,'ink',10)
  lathe(0,.026,0,[(.113,.032),(.089,.064),(.054,.107),(.057,.274),(.074,.302)],m,22)
  cyl(0,.026,.331,.035,.067,'chrome')
  box(0,.026,.361,.188,.155,.012,'gun')
  lathe(0,.026,.367,[(.109,0),(.171,.017),(.217,.046),(.226,.063),(.223,.064),(.169,.022),(.108,.007)],'pot',32)
  ring(0,.026,.433,.226,.005,'chrome')
  frontdisk(0,-.041,.19,.145,.124,m,42)
  with at(0,-.112,.19,rx=pi/2):
   ring(0,0,0,.14,.011,'chrome',44)
   cyl(0,0,0,.133,.009,'ivory',44)
  key='公斤'
  for j in range(36):
   a=tau*j/36;b=tau*(j+1)/36
   face((v(0,-.117,.19),v(.132*cos(a),-.117,.19+.132*sin(a)),v(.132*cos(b),-.117,.19+.132*sin(b))),'活字印刷 | labels',key=key,uv=[(.5,.5),(.5+.5*cos(a),.5+.5*sin(a)),(.5+.5*cos(b),.5+.5*sin(b))])
  frontdisk(0,-.127,.19,.009,.016,'brass',10)
def leaf(h,w,out,m,mid='stem',detail=1,curve=.0):
 n=8 if detail else 6
 k=4 if detail else 2
 prev=[]
 twist=R(-.8,.81);bend=R(-.2,.21)
 rib=[]
 for j in range(n+1):
  t=j/n
  dx=sin(t*pi*.96)**.49*(.52+.61*t)*w+.002
  rise=t*h-out*.39*t**3+curve*sin(t*pi)
  row=[]
  for i in range(k+1):
   u=i*2/k-1
   x=dx*u*(1+R(-.148,.141))
   X=x*cos(t*twist)+bend*h*t*t
   Y=-out*(t**1.58)+x*sin(t*twist)-u*u*w*.279
   Z=rise+u*u*w*(.117*sin(t*22+u*7)+R(-.11,.11))
   row.append(v(X,Y,Z))
   if i==k//2:rib.append((X,Y-.001,Z))
   if prev and i:face((prev[i-1],prev[i],row[i],row[i-1]),m,True)
  prev=row
 if mid:
  for i in range(1,len(rib)):
   if i<4 or detail:
    a=V(rib[i-1]);b=V(rib[i]);w2=w*(1-i/(n+1))*.106+.0007
    if i<3 and detail:rod(a,b,w2,mid,5)
    else:
     off=V((w2,0,0))
     face([v(*p) for p in (a-off,a+off,b+off*.71,b-off*.71)],mid,True)
def greens(x,y,z,n=7,s=1,kind=0,detail=1,tilt=.0):
 with at(x,y,z,R(-.44,.46),tilt,R(-.14,.147),s):
  if kind==0:ball(0,0,.045,.036,.039,.049,'pale',9,5,.052)
  for j in range(n):
   m=P([['pak','emerald','kale','choy'],['romaine','limeleaf','savoy','mustard'],['forest','choy','pak','emerald'],['tender','mustard','romaine','savoy']][kind])
   with at(a=tau*j/n+R(-.23,.23)):
    a=R(.65,1.21);width=R(.03,.064);spread=R(.031,.111)
    if kind in (0,2):
     h=R(.049,.091)
     rod((0,0,.014),(0,-spread*.35,h),.011 if kind==0 else .004,'pale' if kind==0 else 'stem',6)
     with at(0,-spread*.35,h):leaf(.152*a,width,spread,m,'stem',detail)
    else:leaf(.23*a,width*1.33,spread*1.32,m,'pale',detail)
def cabbage(x,y,z,s=1,detail=1):
 with at(x,y,z,R(0,tau),R(-.59,.42),R(-.62,.47),s):
  ball(0,0,0,.095,.095,.103,'tender',11,7,.051)
  for j in range(8 if detail else 5):
   with at(a=j*2.39996):
    rr=R(.091,.106)
    rows=7 if detail else 5; cols=7 if detail else 5
    m=P(['savoy','mustard','romaine','tender','pale'])
    ox=R(-.016,.014);prev=[]
    for k in range(rows):
     t=k/(rows-1)
     q=-1.27+t*(2.08+.114*j)
     row=[]
     for i in range(cols):
      u=2*i/(cols-1)-1;ang=u*(.43+.791*t)
      f=rr*(1+R(-.026,.027))
      row.append(v(f*cos(q)*sin(ang),-f*cos(q)*cos(ang)-ox*t-R(0,.01)*t,t*.005+f*sin(q)+.009*t*sin(ang*11)))
      if prev and i:face((prev[i-1],prev[i],row[i],row[i-1]),m,True)
     prev=row
def veg(x,y,z,k,s=1,detail=1):
 with at(x,y,z,R(0,tau),R(-.31,.32),R(-.27,.28),s):
  if k in ('tomato','ripe','tangerine','onion','garlic','russet','yam'):
   m=P([k,k,'ripe']) if k=='tomato' else k
   ball(0,0,0,.041,.037,.034,m,9,6,.058 if k!='russet' else .12)
   if k in ('tomato','ripe') and detail:
    for j in range(5):
     with at(a=tau*j/5):
      face((v(-.006,0,.035),v(0,-.026,.029),v(.006,0,.036)),'forest')
    rod((0,0,.031),(.003,.004,.045),.003,'choy',5)
   if k in ('onion','garlic'):
    lathe(0,0,.024,[(.02,0),(.01,.015),(.004,.029)],'ginger' if k=='onion' else 'root',7,ir=.07)
  if k=='pepper':
   with at(a=R(-.86,.87),rx=1.1):
    lathe(0,0,-.065,[(.003,0),(.014,.054),(.018,.107),(.014,.122)],P(['pepper','ripe','choy']),8,ir=.084)
    rod((0,0,.055),(.006,0,.075),.004,'forest',5)
def longveg(x,y,z,k,s=1,detail=1):
 with at(x,y,z,R(-.18,.18),-1.24+R(-.135,.16),R(-.135,.162),s):
  if k=='daikon':
   lathe(0,0,0,[(.004,-.161),(.023,-.096),(.038,.033),(.039,.093),(.031,.133),(.018,.151)],'daikon',11,ir=.025)
   for j in range(4 if detail else 2):
    with at(0,0,.142,a=j*tau/4):leaf(R(.063,.121),.018,.032,'choy','stem',0)
  if k=='carrot':
   lathe(0,0,0,[(.003,-.115),(.015,-.044),(.024,.083),(.021,.102),(.008,.109)],'carrot',9,ir=.037)
   cyl(0,0,.112,.008,.009,'choy',6)
  if k=='cucumber':
   lathe(0,0,0,[(.012,-.137),(.024,-.115),(.026,.033),(.025,.111),(.016,.133)],P(['choy','forest','pak']),9,ir=.041)
  if k=='eggplant':
   lathe(0,0,0,[(.014,-.124),(.032,-.102),(.037,-.074),(.033,-.012),(.023,.073),(.019,.095)],P(['eggplant','aubergine']),10,ir=.045)
   lathe(0,0,.083,[(.024,0),(.022,.014),(.007,.027),(.006,.045)],'forest',8,ir=.055)
def binveg(x,y,z,w,d,k,detail=0):
 with at(x,y,z):
  if k in ['tomato','ripe','tangerine','garlic','onion','russet','yam','pepper']:
   small=k=='pepper'
   a=I(1,3) if detail else 0
   nx=int(w/.076);ny=int(d/.077)
   for p in range(3 if detail else 2):
    for j in range(ny-p):
     for i in range(nx-p):
      xx=(i-(nx-p-1)*.5)*.074+R(-.009,.009)
      yy=(j-(ny-p-1)*.5)*.074+R(-.01,.01)
      veg(xx,yy,.04+p*.056+R(-.007,.007),k,R(.91,1.14),detail)
   if small:
    for i in range(30):veg(R(-w*.343,w*.343),R(-d*.29,d*.29),R(.063,.127),k,R(.91,1.13),detail)
  elif k in ('carrot','cucumber','eggplant','daikon'):
   spacing={'carrot':.045,'eggplant':.063,'cucumber':.05,'daikon':.073}[k]
   nx=int((w-.04)/spacing)
   for p in range(3 if detail else 2):
    for i in range(nx-p):
     xx=(i-(nx-p-1)*.5)*spacing
     longveg(xx,R(-.023,.026),.063+spacing*.75*p+R(-.009,.009),k,R(.881,1.114),detail)
  elif k=='cabbage':
   nx=int(w/.185)
   for p in range(2):
    for i in range(nx):cabbage((i-(nx-1)*.5)*.184+R(-.011,.011),.079*(2*p-1),.105+R(-.012,.021),R(.872,1.067),detail)
   if detail:cabbage(0,0,.22,.926,detail)
  elif k=='corn':
   for p in range(2):
    for i in range(6):
     with at((i-2.5)*.071+(p-.5)*.031,R(-.029,.033),.064+p*.053,R(-.13,.13),-1.261):
      lathe(0,0,0,[(.026,-.145),(.034,-.078),(.032,.038),(.026,.106),(.003,.126)],'corn',10,ir=.041)
      for j in range(11):ring(0,0,.086-.015*j,.03,.003,'corn',9,4)
  else:
   nx=int(w/.137)
   for i in range(nx):
    for p in range(2):
     greens(.137*(i-(nx-1)*.5)+R(-.023,.022),(-.063+p*.137)+R(-.019,.019),.018,I(6,8) if detail else 5,R(.811,1.198),int(k),detail,.261 if p==0 else -.093)
def vegsign(x,y,z,t,price,s=1):
 with at(x,y,z,R(-.14,.135),-.125,R(-.136,.17),s):
  rod((0,0,.008),(0,0,.277),.005,'bamboo')
  sign(0,-.005,.252,.207,.119,tag(t,P(['d9bd66','dfcf9d','dfd2ac']),'342821',price+' 元一斤',style=1,frame=False),'kraft',.004)
  frontdisk(0,-.009,.297,.005,.006,'gun',8)
def vegcart(x,y,z,w,d,h,k,m='pine',detail=0):
 crate(x,y,z,w,d,h,m)
 box(x,y,z+h-.06,w-.05,d-.041,.031,'old')
 binveg(x,y,z+h-.048,w-.022,d-.024,k,detail)
def onions(x,y,z,n=9):
 with at(x,y,z):
  rod((0,0,.08),(0,-.013,-.387),.009,'sack')
  for j in range(n):
   with at(0,0,-j*.037,a=j*2.3999):
    rod((0,0,.039),(.006,-.038,0),.004,'sack')
    veg(.005,-.054,0,'garlic',1.03)
def shop2():
 batch('磅秤 • market scale',.002)
 newscale(.695,.609,.9,'duck',-.117,.894)
 batch('街市燈 • red pendant lamps')
 pendant(-1.099,.263,1.918,.189,'red',17)
 pendant(.749,.281,2.041,.179,'coral',16)
 bulb(-.14,.116,2.509,1.272,'frost',39)
 for j,x in enumerate([-1.246,-.674,-.102,.47]):
  batch('菜箱 • stepped produce bins')
  crate(x,.227,.019,.553,.334,.224,'tobacco')
  crate(x,.227,.251,.552,.334,.241,P(['oak','ply']))
  with at(x,.223,.526,rx=.142):
   vegcart(0,0,0,.559,.352,.158,['eggplant','tomato','daikon','carrot'][j],P(['pine','bamboo','ply']),1)
   vegsign(R(-.126,.137),-.096,.083,['茄子','番茄','蘿蔔','甘筍'][j],['３','２','２','３'][j],.828)
  if occupied and j==2:
   verts[:]=[(u,vv-max(0,vv-.344)*.59 if zz>.771 else vv,zz) for u,vv,zz in verts]
 for j,x in enumerate([-1.203,-.553,.091]):
  batch('新鮮蔬菜 • counter greens')
  start=mark()
  vegcart(x,.619,.902,.629,.392,.127,['1','0','cabbage'][j],['ply','pine','tobacco'][j],1)
  vegsign(x-.042,.642,1.008,['生菜','白菜','椰菜'][j],['２','２','３'][j],.966)
  if occupied and j==1:
   verts[:]=[(u-max(0,u+.283)*.33 if zz>1.034 else u,vv,zz) for u,vv,zz in verts]
  if j==2:omit(start)
 with at(.998,.234,.019,a=.041):
  crate(0,0,0,.43,.35,.241,'oak')
  vegcart(0,0,.242,.434,.351,.174,'onion','bamboo',1)
 batch('木架 • vegetable racks')
 with at(-1.323,1.91,0,pi/2):
  rack(0,0,2.212,1.96,.528,[.089,.583,1.067,1.593,2.128],'old')
  for j,h in enumerate([.089,.583,1.067,1.593]):
   for i in range(3):
    xx=(i-1)*.615
    if not j or (j==3 and i):carton(xx,.012,h,.564,.43,R(.229,.383))
    else:vegcart(xx,0,h,.569,.414,.17,P(['0','1','3','daikon','cabbage','carrot','tomato']),'pine')
  for j in range(3):carton((j-1)*.58,0,2.128,.531,.422,.238)
 door(.947,'duck','towel')
 fan(-1.207,3.49,2.156,.222)
 clock(-.449,3.505,2.136)
 rack(-.631,3.228,1.712,1.835,.474,[.066,.616,1.149,1.652],'oak')
 for j,h in enumerate([.066,.616,1.149]):
  for i in range(3):
   xx=-.631+(i-1)*.581
   if not j:carton(xx,3.242,h,.56,.422,.342)
   else:vegcart(xx,3.205,h,.546,.399,.162,P(['1','3','cabbage','tomato','carrot','yam']),'ply')
 for i in range(3):crate(-.622+(i-1)*.568,3.209,1.652,.551,.385,.202,'pine')
 with at(1.35,1.945,0,-pi/2):
  bench(0,0,.738,1.959,.469,'pine')
  for j in range(3):
   xx=(j-1)*.616
   crate(xx,0,.023,.573,.441,.298,'oak')
   carton(xx,0,.321,.531,.416,.251)
   vegcart(xx,0,.742,.598,.414,.184,['3','tomato','1'][j],'pine')
  rod((-.887,.121,1.922),(.882,.121,1.922),.018,'rust')
  for j in range(4):onions((j-1.5)*.358,.121,1.847,I(8,11))
  sign(0,.238,2.103,.759,.223,tag('新鮮蔬菜','e2cf9e','3b522f','每日新鮮運到'),'ply',.015)
 stool(-.484,2.277,.424,'red')
 batch('雜貨箱 • hand packed crates')
 rod((-1.612,.587,2.245),(-.664,.587,2.245),.013,'gun')
 rod((-.664,.587,2.247),(-.664,.587,2.714),.008,'gun')
 for j in range(3):onions(-1.435+.246*j,.588,2.167,I(9,12))
 with at(1.587,.651,0,-pi/2):
  vertical(0,0,1.643,'日日新鮮',.17,.604)
  rod((.348,0,2.229),(.348,-.53,2.229),.013,'gun')
  for j in range(3):
   with at(.348,-.117-j*.146,2.22,ry=R(-.112,.12)):
    wire([(-.032,0,-.09),(0,0,0),(.032,0,-.09)],.007,'sack')
    for i in range(7):
     with at(R(-.067,.069),R(-.026,.025),-.12-R(0,.051),a=R(0,tau),rx=pi):
      rod((0,0,-.072),(0,0,.106),.008,'pale')
      leaf(.33,.014,.074,'choy','stem',0)
    ring(0,0,-.083,.062,.008,'red')

def jarshader():
 mat=bpy.data.materials.new('KWC • blown candy glass')
 mat.use_nodes=True
 t=mat.node_tree
 t.nodes.clear()
 n=t.nodes.new
 f=t.links.new
 pane=n('ShaderNodeBsdfGlass');pane.inputs['Roughness'].default_value=.066;pane.inputs['IOR'].default_value=1.395
 pane.inputs['Color'].default_value=(.94,1,.94,1)
 mix=n('ShaderNodeMixShader')
 trans=n('ShaderNodeBsdfTransparent')
 mix.inputs[0].default_value=.45
 f(trans.outputs[0],mix.inputs[1]);f(pane.outputs[0],mix.inputs[2])
 out=n('ShaderNodeOutputMaterial')
 f(mix.outputs[0],out.inputs[0])
 materials['jar']=mat
jarshader()
def packet(x,y,z,i,w=.147,d=.067,h=.214,a=0):
 with at(x,y,z,a):
  sku=merch[i]
  m=['gold','red','mint','sand','blue','coral'][i%6]
  faces3=[]
  for yy in [-1,1]:
   prev=[]
   for j in range(6):
    row=[];t=j/5
    for k in range(7):
     u=k/6
     row.append(v((u-.5)*w+R(-.004,.004),d*(.05+.49*sin(pi*t)**.4*sin(pi*u)**.381+R(-.058,.058))*yy,t*h+R(-.003,.003)))
     if j and k:
      if yy<0:face([prev[k-1],prev[k],row[k],row[k-1]],'活字印刷 | labels',True,product(*sku),[(u-1/6,(j-1)/5),(u,(j-1)/5),(u,t),(u-1/6,t)])
      else:face([prev[k],prev[k-1],row[k-1],row[k]],m,True)
    prev=row
  for j in [0,1]:box(0,0,j*(h-.009)+.004,w*.976,.014,.012,m)
def tinbox(x,y,z,i,w=.125,h=.178,d=.099):
 box(x,y,z+h*.5,w,d,h,['sand','red','jade','coral','blue'][i%5])
 label(x,y-d*.5-.0006,z+h*.5,w,h,product(*merch[i]))
 box(x,y,z+h-.004,w+.003,d+.004,.008,'tin')
def candy(x,y,z,i,scale=1,detail=1):
 with at(x,y,z,R(-.28,.256),scale=scale):
  lathe(0,0,0,[(.078,0),(.086,.011),(.086,.213),(.079,.229),(.067,.238),(.067,.248),(.061,.248),(.059,.242),(.079,.218),(.079,.009)],'jar',18)
  ring(0,0,.013,.083,.004,'jar',18,4)
  for j in range(6 if detail else 3):
   for k in range(6):
    with at(a=tau*(k+j*.47)/6):
     with at(.053,0,.027+.031*j,a=R(0,tau),rx=R(-.77,.76),ry=R(-.27,.27)):
      if i%3==1:
       cyl(0,0,0,.025,.019,'ginger',8)
       cyl(0,0,.009,.022,.005,'sand',8)
      elif i%3==2:box(0,0,0,.034,.025,.025,P(['red','milky','gold']))
      else:ball(0,0,0,.017,.019,.017,P(['plum','yam','russet']),7,5,.08)
  cyl(0,0,.251,.076,.016,'coral' if i%2 else 'tin')
  cyl(0,0,.261,.071,.006,'red' if i%2 else 'chrome')
  cyl(0,0,.273,.02,.021,'red' if i%2 else 'ink')
  wrap(0,0,.119,.087,.047,tag(['話梅','餅乾','糖果','陳皮','杏仁餅','花生糖'][i%6],'e3cea6','922027'),8,1.44)
def groceryrow(x,y,z,w,k,i):
 with at(x,y,z):
  if k=='bottle':
   n=int(w/.089)
   for j in range(n):
    if j>0 and R(0,1)<.084:continue
    c=i[j*len(i)//n]
    bottle((j-(n-1)*.5)*.089+R(-.002,.002),R(-.042,.052),0,c,.906+((c%6)/6)*.151)
  if k=='cans':
   n=int(w/.096)
   for j in range(n):
    c=i[j*len(i)//n];n2=I(1,3) if j%4==1 else 3
    for l in range(n2):can((j-(n-1)*.5)*.096+R(-.002,.002),.004+R(-.006,.006),l*.111,c)
  if k=='tin':
   n=int(w/.116)
   for j in range(n):
    c=i[j*len(i)//n]
    for l in range(I(1,2)):tinbox((j-(n-1)*.5)*.116,R(-.008,.008),l*.157,c,.108,.157,.138)
  if k=='sauce':
   n=int(w/.136)
   for j in range(n):
    c=i[j*len(i)//n]
    for l in range(I(1,2)):crock((j-(n-1)*.5)*.136,R(-.01,.008),l*.159,c)
  if k=='sachet':
   n=int(w/.154)
   for j in range(n):
    c=i[j*len(i)//n]
    packet((j-(n-1)*.5)*.154,R(-.01,.016),0,c,.149,.089,.247,R(-.15,.14))
for n,c in [('rice','e4d6b1'),('bean','783629'),('mung','717236'),('soya','c4a168'),('peanut','ae7140')]:
 material(n,c,.73,0,.48,.0022,'seed')
 t=materials[n].node_tree
 noise=[o for o in t.nodes if o.type=='TEX_NOISE']
 for k,o in enumerate(noise):o.inputs['Scale'].default_value=137 if not k else 300
def grainbag(x,y,z,m='sack',grain='pale',height=.456,r=.191,q=0):
 with at(x,y,z,R(-.093,.154)):
  prev=[]
  for j in range(14):
   p=j/13
   row=[]
   for n in range(29):
    a=tau*n/28
    rr=r*(.947+.114*sin(1.136*pi*p)+.031*sin(a*7+p*4)+.023*sin(a*11-p*9)+.016*cos(12*a+3*p)+.023*sin(a*6-p*7))
    h=p*height+.013*p*(sin(a*4)+.41*sin(a*8.137))
    row.append(v(rr*sin(a),-rr*cos(a),h))
    if n>0 and j>0:face((prev[n-1],prev[n],row[n],row[n-1]),m,True)
   prev=row
  grain=['rice','bean','mung','soya','peanut'][q]
  lathe(0,0,height-.041,[(r*.86,0),(r*.83,.034),(r*.62,.049),(r*.31,.071),(.006,.081)],grain,26)
  ring(0,0,height-.011,r*.916,.014,m,22,5)
  for j in range(722):
   a=R(0,tau);dist=sqrt(R(0,1))*r*.823
   p=dist/r
   h=.041-.033*min(p,.31)-.072*max(0,p-.31)
   with at(dist*cos(a),dist*sin(a),height+h+R(-.001,.002),R(0,tau)):
    if q==0:box(0,0,0,.008,.003,.003,P(['rice','rice','milky','paper']))
    else:
     rr=R(.0041,.0055)
     top=v(0,0,rr*1.13)
     eq=[v(rr*sin(t*tau/5),rr*.89*cos(t*tau/5),-.001+R(-.001,.001)) for t in range(5)]
     color=P([grain]*7+[['rice'],['yam'],['choy'],['ginger'],['russet']][q])
     for t in range(5):face([eq[t],eq[t-1],top],color,True)
  with at(0,-r*1.116,height*.586,rx=-.053,ry=R(-.075,.075)):
   sign(0,0,0,r*1.183,.126,tag(['絲苗米','紅豆','綠豆','黃豆','花生'][q],'e8cf9b','4c2e20',['三','四','四','五','六'][q]+' 元一斤',style=1),'kraft',.006)
   frontdisk(0,-.008,.052,.004,.011,'ink',6)
   rod((0,0,.052),(0,.039,.046),.002,'tin',6)
  if q in [0,2]:
   with at(-.009,.046,height+.048,rx=-.35,ry=.336):
    lathe(0,0,0,[(.046,-.054),(.047,.023),(.043,.024),(.043,-.048)],'chrome',13)
    rod((.041,.019,-.014),(.124,.024,.095),.009,'tin',7)
def grocerywall(x,y,w,side):
 levels=[.099,.542,.955,1.356,1.761,2.185]
 with at(x,y,0,side):
  batch('木貨架 • dry groceries',.0016)
  rack(0,0,2.27,w,.383,levels,'ply',True)
  for j in range(2):box(0,(j-.5)*.34,1.141,.037,.033,2.25,'old')
  for i in range(int(w/.479)):
   n=int(w/.479)
   xx=(i-(n-1)*.5)*.464
   carton(xx,0,.099,.426,.317,.337)
   carton(xx,0,2.185,.437,.296,R(.214,.348),tag(P(['雜貨','茶葉','生抽','蠔油','米粉']),'cba974','6a3c2b'))
  types=['bottle','tin','cans','sauce','sachet']
  groups={'bottle':[[0,1,2,3],[0,4,5],[18,19,20],[30,3,4,17]],'tin':[[21,22,23],[24,25],[27,28,29]],'cans':[[6,7,8],[9,10,11],[12,13,6]],'sauce':[[15,16,17],[14,15,34]],'sachet':[[24,25,26],[27,28,29],[31,32,35]]}
  for j in range(1,5):
   batch('百貨 • tins and bottles')
   for i in [-1,1]:
    xx=i*w*.25
    k=types[(j+(2 if i>0 else 4)+(2 if side else 0))%5]
    ids=P(groups[k])
    groceryrow(xx,-.087,levels[j],w*.5-.085,k,ids)
    if k in ('bottle','sachet','tin'):groceryrow(xx,.059,levels[j],w*.5-.084,k,ids)
    sign(xx+R(-.245,.245),-.203,levels[j]-.026,.099,.056,tag(P(['$3.50','$5.00','$2.80','$7.50']),'e8d8a8','932721',style=1,frame=False))
def ledger(x,y,z):
 with at(x,y,z,.143):
  box(0,0,.011,.231,.161,.021,'old')
  box(0,0,.025,.225,.157,.021,'paper')
  for i in range(9):box(0,.071-i*.016,.036,.206,.001,.0006,'blue')
  for j in range(5):box(-.101+j*.05,.001,.036,.001,.145,.0007,'wine')
  rod((-.047,-.061,.04),(.082,.018,.04),.004,'azur')
  rod((.081,.018,.04),(.089,.023,.04),.0042,'tin')
def shop3():
 batch('雜貨櫃檯 • grocery service',.002)
 newscale(-.91,.597,.9,'coral',.117,.94)
 ledger(-.046,.517,.9)
 for i in range(9):
  with at(-.313,.629,.901+i*.002,R(-.071,.073)):box(0,0,.001,.163,.175,.002,'dust')
 batch('糖餅 • glass sweet jars')
 for i in range(4):candy(.23+i*.176,.552,.901,i,.939+i*.035)
 for i in range(2):
  for j in range(3):can(-1.261-.116*i,.57,.901+.111*j,9+i)
 for j in range(4):bottle(-.574+j*.098,.763,.901,3+j%2,.766)
 crock(-.529,.558,.901,5,.803)
 for i in range(3):bottle(.268+i*.137,.737,.901,13+i,1.268)
 for j in range(3):
  xx=-.29+(j-1)*.786
  groceryrow(xx,.563,.429,.696,['cans','tin','bottle'][j],[[6,7,8],[22,23,24],[0,2]][j])
  groceryrow(xx,.549,.144,.71,'sachet',[27,28,29])
 batch('糧米 • open dry goods sacks')
 for i,x in enumerate([-1.319,-.902,-.48,-.061,.347]):
  grainbag(x,.228,.019,P(['sack','cloth','dust']),['paper','wine','mustard','ginger','onion'][i],[.559,.452,.445,.477,.548][i],.178,i)
 for i in range(2):
  crate(.911,.221,.019+i*.249,.596,.363,.248,'pine')
  for j in range(5):bottle(.67+j*.116,.173,.045+i*.249,19,.703)
 crate(.923,.234,.519,.565,.349,.172,'ply')
 for i in range(4):packet(.724+.125*i,.24,.566,24+i%3,.128,.07,.21,R(-.088,.112))
 batch('雜貨鋪 • shelving and supplies')
 grocerywall(-.24,3.302,2.593,0)
 with at(-1.399,1.926,0):grocerywall(0,0,2.088,pi/2)
 with at(1.406,2.215,0):grocerywall(0,0,2.302,-pi/2)
 batch('後牆 • grocery service')
 fan(1.326,3.47,2.121,.189)
 clock(1.314,3.467,1.598,'green')
 stool(-.569,2.437,.486,'coral')
 crate(.408,2.69,.019,.61,.406,.247,'ply')
 carton(.417,2.692,.268,.547,.332,.365)
 with at(-1.468,.47,0,pi/2):sign(0,.183,1.824,.416,.179,tag('冷飲','a12a17','f6de94','汽水 • 豆奶'),'teak',.013)
 rod((.474,.575,2.239),(1.609,.575,2.239),.012,'zinc')
 rod((.474,.575,2.239),(.474,.575,2.722),.007,'gun')
 for i in range(5):
  with at(.598+i*.213,.573,2.237,R(-.167,.179),ry=R(-.047,.055)):
   n=[3,3,4,5,4][i]
   rod((0,0,0),(0,0,-.139*n),.003,'sack')
   for j in range(n):
    packet(0,-.008,-.147*(j+1),24+i,.17,.063,.144,R(-.08,.096))
    box(0,-.012,-.147*j,.049,.025,.013,'red')
 with at(-1.216,.479,0):
  sign(0,0,1.939,.736,.31,tag('糧 油 雜 貨','e1cf9b','923321','白 米 • 罐 頭 • 醬 料'),'old',.017)
  for i in [-1,1]:rod((.309*i,0,2.073),(.309*i,0,2.727),.003,'gun')

def towel(x,y,z,w=.229,h=.317,m='cloth',border='blue'):
 with at(x,y,z):
  prev=[]
  for j in range(16):
   t=j/15
   row=[]
   for i in range(21):
    q=i/20
    f=sin(t*4.1+q*24)+.22*sin(t*11.4+q*83)+.4*sin(t*3+q*41)
    if j<4:p=(.129-j*.043,.003+f*.002)
    else:p=(-.021+f*.012-(t*.016),-h*(j-4)/11+.009*sin(q*8.2)-.004*t*f)
    row.append(v((q-.5)*w+.013*sin(t*8.5),*p))
    if prev and i:face((prev[i-1],row[i-1],row[i],prev[i]),border if i in [2,4,17,19] or j==14 else m,True)
   prev=row
def sticky(x,y,z,s=.15,a=0,number='128'):
 with at(x,y,z,ry=a):
  h=s*.767
  sign(0,0,0,s,h,tag('取貨單','d9c48f','813623','編號  '+number+'  •  憑單取貨',2),'paper')
  with at(.012,-.002,h*.46,ry=.076):box(0,0,0,s*.324,.001,h*.189,'dust')
  frontdisk(-.036,-.005,h*.426,.003,.009,'tin',8)
def coil(x,y,z,r,m,loops=4):
 with at(x,y,z,rx=pi/2):
  for j in range(loops):
   with at(R(-.008,.008),R(-.003,.005),j*.008,rx=R(-.056,.055),ry=R(-.083,.091)):
    ring(0,-r,0,r*R(.971,1.062),.0044,m,24,5)
  arc((r,-r,0),(r*.73,-r*2.814,.036),.023,.004,m)
  rod((r*.73,-r*2.814,.036),(r*.71,-r*2.814-.038,.036),.008,'gun')
  rod((r*.71,-r*2.814-.038,.036),(r*.71,-r*2.814-.061,.036),.004,'tin')
def clipping(x,y,z,w,h,key,tilt=.013):
 with at(x,y,z,ry=tilt):
  sign(0,0,0,w,h,key,'dust')
  for i in [-1,1]:
   with at(i*w*.371,-.003,h*.461,ry=.119*i):box(0,0,0,w*.19,.001,.012,'sack')
def mug(x,y,z,color='milky',s=1):
 with at(x,y,z,scale=s):
  lathe(0,0,0,[(.033,0),(.039,.009),(.041,.099),(.037,.099),(.035,.012)],color,16)
  ring(0,0,.099,.041,.002,'azur',16)
  cyl(0,0,.076,.037,.005,'brown',16)
  with at(.043,0,.054,rx=pi/2):
   ring(0,0,0,.026,.005,color,13)
def mechanic():
 batch('維修部 • waiting repairs')
 for i in range(3):
  x=-1.4+.297*i
  frontdisk(x,.413,.817,.009,.069,'zinc')
  coil(x,.38,.817,[.102,.118,.094][i],['ink','char','azur'][i],I(4,6))
 carton(-1.113,.204,.02,.807,.332,.273)
 with at(-1.127,.212,.292,-.052):
  box(0,0,.089,.739,.306,.181,'kraft')
  box(0,0,.181,.706,.291,.015,'old')
  with at(0,-.158,.178,rx=.327):box(0,0,.045,.734,.012,.092,'kraft')
  for j in [-1,1]:box(j*.364,0,.229,.012,.298,.106,'kraft')
  board(-.151,.028,.185,.025,.857)
  with at(.131,0,.226,rx=-.254):
   cyl(0,0,0,.085,.089,'gun')
   cyl(0,0,.049,.11,.012,'ink')
   ring(0,0,.055,.105,.009,'tin')
   ring(0,0,.058,.061,.009,'graphite')
  for j in range(5):arc((.052,.034,.197),(.271,-.043,.205),R(-.139,-.033),.0043,P(['char','red','gun']))
 label(-1.133,.035,.186,.318,.144,tag('小 心 輕 放','b48756','4b2d1d','FRAGILE   •   GLASS',1))
 sticky(.266,.399,.718,.16,-.097,'064')
 sticky(.464,.4,.708,.154,.061,'071')
 start=mark()
 for i in range(17):
  xx=R(.143,.269);yy=R(.669,.772)
  with at(xx,yy,.902,R(0,pi)):
   cyl(0,0,.003,.005,.005,'gun',6)
   box(0,0,.006,.007,.001,.001,'tin')
 for i in range(3):
  c=['ink','red','gold'][i]
  wire([(.689-i*.048,.457,.948),(.685-i*.047,.383,.936),(.639-i*.046,.368,.793-i*.039),(.562-i*.046,.361,.758-i*.039),(.424-i*.046,.367,.796-i*.033),(.381-i*.044,.383,.914),(.337-i*.043,.513,.91)],.0029,c)
 omit(start)
 if occupied:
  for i in range(3):
   c=['ink','red','gold'][i]
   wire([(.809-i*.048,.457,.948),(.805-i*.047,.383,.936),(.759-i*.046,.368,.793-i*.039),(.701-i*.046,.361,.758-i*.039),(.589-i*.046,.367,.796-i*.033),(.549-i*.044,.383,.914),(.541-i*.043,.478,.961)],.003,c)
  for j in range(6):
   cyl(-.643+j*.028,.724,.904,.005,.005,'gun',6)
 mug(.902 if occupied else .833,.738,.902,'cloud',.757)
 with at(-1.551,.612,0,pi/2):
  rod((-.354,-.082,2.139),(.337,-.082,2.139),.012,'zinc')
  for j in [-1,1]:rod((j*.324,-.082,2.139),(j*.324,.097,2.139),.012,'gun')
  for j in range(3):coil(-.237+j*.227,-.081,2.139,.077+.009*j,P(['ink','graphite','char']),6)
  clipping(.181,.095,1.422,.167,.104,tag('憑單取貨','e5d89c','76231c',style=1),.042)
 for i in range(2):
  sticky(-1.179+.516*i,3.126,1.614,.117,.09,'10'+str(i))
 sticky(-1.015,2.893,1.065,.116,.066,'106')
 for j in range(21):
  xx=.438+R(-.036,.037)
  with at(xx,3.142,1.295+j*.002,R(-.121,.121)):box(0,0,0,.191,.159,.002,P(['paper','dust','cloth']))
 wire([(-.99,3.046,1.70),(-1.042,3.02,1.54),(-.948,2.992,1.347),(-.736,3.007,1.247),(-.577,3.033,1.304),(-.544,3.063,1.548)],.004,'char')
 for j in range(5):
  arc((-1.446,2.666,2.187-j*.024),(-.962,3.158,2.268),.332+j*.023,.0038,P(['ink','char','rust']))
def kitchen():
 batch('灶台 • kitchen dressing')
 towel(.608 if occupied else .336,.414,.906,.199,.349,'cloth','duck')
 with at(1.29,1.526,.799,-pi/2):towel(0,0,0,.206,.317,'towel','cloud')
 with at(-1.573,.599,0,pi/2):
  rod((-.374,-.081,1.691),(.381,-.081,1.691),.012,'zinc')
  for i in [-1,1]:rod((i*.352,-.081,1.691),(i*.352,.072,1.691),.012,'tin')
  for i in range(4):
   with at((i-1.5)*.183,-.082,1.677,ry=R(-.149,.17)):
    rod((0,0,0),(0,0,-.146),.009,'old')
    with at(0,0,-.211,rx=pi/2):
     for j in range(5):ring(0,0,-.016+j*.004,.013+.014*j,.0018,'tin',15,4)
     for j in range(7):rod((0,0,-.017),(.07*sin(j*tau/7),.07*cos(j*tau/7),.002),.0016,'tin')
  cloth(.287,-.081,1.701,.158,.387,'cloth',4,.012)
 with at(1.578,.984,0,-pi/2):
  clipping(0,.047,1.654,.263,.148,tag('歡迎外賣','d6c69e','9f2018',style=1))
  clipping(.005,.049,1.512,.231,.104,tag('先付後食','dfceb8','372f22',style=2),-.085)
 start=mark()
 for i in range(3):
  with at(-.267,.712,.903,a=R(-.11,.114)):
   box(0,0,i*.004,.126,.115,.004,'dust')
 mug(-.283,.561,.902,'milky',.895)
 for i in range(22):
  with at(R(.027,.086),R(.521,.615),.947,R(0,tau)):
   box(0,0,0,.009,.005,.005,P(['stem','kale','stem','forest']))
 omit(start)
 if occupied:mug(-.351,.741,.902,'milky',.895)
 for i in range(4):
  with at(-.89,.605,1.112,R(0,tau)):
   ring(.033,.019,0,.055,.002,'sand',14,4)
 pot(-1.372,.209,.02,.144,.229,True,'zinc')
 with at(-1.024,.229,.019):
  lathe(0,0,0,[(.111,0),(.147,.248),(.139,.253),(.118,.029)],'red',22)
  ring(0,0,.251,.144,.009,'wine')
  cyl(0,0,.2,.137,.004,'brown')
  wire([(-.136,0,.215),(-.126,-.082,.112),(-.064,-.112,.077),(.071,-.112,.077),(.132,-.071,.124),(.136,0,.215)],.004,'gun')
 with at(1.417,2.71,0,-pi/2):
  for j in range(2):mug(.043*j,-.042+j*.104,.792,'milky',.732)
 for j in range(2):
  with at(-.739+j*.411,3.063,.791):
   towel(0,0,0,.179,.203,'towel' if j else 'cloth','cloud')
def farm():
 batch('濕貨 • trimmings')
 with at(-1.49,.687,0,pi/2):
  sign(0,.125,1.676,.57,.247,tag('新鮮時菜','d5c69d','33371d','時令蔬果  •  隨時上市'),'ply',.014)
 for j in range(4):
  x=-1.241+j*.572
  with at(x,.049,.392,ry=R(-.051,.042)):
   sign(0,0,0,.249,.101,tag(['新界菜','鮮果','蔬菜','時菜'][j],'bd925b','4b4029',style=1),'pine',.009)
  for k in range(3):
   with at(x+R(-.13,.12),.29,.515,R(-.92,.97),rx=R(.55,1.197)):
    leaf(R(.175,.26),.048,.091,'pak' if k else 'choy','stem',0)
 for i in range(4):
  start=mark()
  with at(-1.275+.337*i,.515,1.058,R(-.61,.605),.924):
   for j in range(3):
    with at(R(-.031,.038),R(-.027,.025),R(.009,.054),a=R(-.44,.35)):
     leaf(R(.175,.255),R(.046,.075),R(.083,.15),P(['emerald','savoy','choy','kale']),'stem',1)
  if i==3:omit(start)
 start=mark()
 for i in range(3):
  with at(.225+.104*i,.692,1.037,R(-.521,.542),R(-.12,.238)):
   leaf(.238,.059,.096,'choy','pale',1)
 omit(start)
 for i in range(4):
  x=R(-1.185,-.844);y=R(3.114,3.219)
  greens(x,y,1.829,6,.823,I(0,3),0,.351)
 for i in range(3):greens(-.441+.161*i,3.282,1.788,7,.984,1,0,.173)
 for i in range(3):
  with at(.667,.597,1.23+R(.003,.032),a=R(0,tau),rx=R(.732,1.034),scale=.736):
   greens(.045,.02,.013,6,1,0,1)
 if not occupied:
  with at(.424,.637,1.015):
   arc((0,0,-.011),(.121,-.084,.061),.091,.005,'sack')
 for i in range(8):
  with at(R(1.224,1.537),R(.207,.817),.022,R(0,tau),rx=1.42):
   leaf(R(.057,.109),R(.029,.033),.004,'choy','pale',0)
def groceries():
 batch('商店 • receipts and buying slips')
 with at(-1.573,.626,0,pi/2):
  clipping(.084,.077,1.513,.297,.159,tag('新米到埠','cab886','722219','泰國絲苗米  •  歡迎選購'),.028)
  clipping(.044,.074,1.341,.203,.112,tag('歡迎訂購','decd9e','483427'),-.047)
 with at(1.591,.452,0,-pi/2):
  clipping(.007,.058,1.454,.263,.152,tag('代客送貨','e0d4b4','813224'),.041)
  clipping(-.034,.052,1.332,.22,.085,tag('附近地區','dacc9e','524239'),-.025)
 for i in range(9):
  with at(-.195+R(-.058,.029),.524+R(-.038,.063),.904):
   cyl(0,0,0,.011,.002,P(['brass','tin']),10)
 for x in [.43,.582]:
  with at(x,3.094,.958):box(0,0,0,.127,.011,.076,'dust')
 mug(.072,.726,.903,'cloud',.806)
 for x in [-1.295,-1.419]:
  for j in range(2):can(x,.726,.903+.111*j,7+j,.977)
 with at(.927,.338,.565,a=.028):
  for j in range(3):packet((j-1)*.15,0,0,26+j%3,.124,.061,.222,R(-.175,.161))
def finishings(k):
 rd.seed(11892+k)
 [mechanic,kitchen,farm,groceries][k]()
