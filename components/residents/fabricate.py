from common import *
import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import maximum_filter, gaussian_filter, label
from mathutils import Vector

samples=[
    ('Chau',1.704,1,.69,.53,.61,'middleage','short04',12,'male_casualsuit01','shoes04',{'head-square':.55,'nose-width2-incr':.34,'chin-prominent-incr':.2,'asym-mouth-2-r':.28,'asym-jaw-2-l':.32,'asym-brown-1-l':.45}),
    ('Yan',1.594,0,.51,.45,.46,'young','ponytail01',2,'female_casualsuit01','shoes06',{'head-oval':.32,'chin-width-decr':.26,'asym-cheek-1-l':.26,'asym-mouth-1-l':.27,'asym-brown-2-r':.31}),
    ('Ming',1.741,1,.49,.59,.46,'young','short01',9,'male_casualsuit06','shoes05',{'head-rectangular':.30,'chin-width-incr':.4,'nose-width2-decr':.17,'asym-mouth-1-l':.31,'asym-cheek-2-r':.27,'asym-nose-1-l':.25}),
    ('Lam',1.563,0,.75,.45,.63,'middleage','short03',10,'male_casualsuit03','shoes04',{'head-round':.35,'head-fat-incr':.12,'nose-flaring-incr':.11,'asym-mouth-2-r':.34,'asym-brown-1-r':.42,'asym-cheek-2-l':.25}),
    ('Wai',1.649,1,.85,.41,.42,'old','short02',1,'male_worksuit01','shoes02',{'head-oval':.23,'nose-prominence-incr':.22,'chin-height-incr':.19,'asym-mouth-2-l':.29,'asym-jaw-2-r':.28,'asym-brown-1-r':.19}),
]
out=wd/'maps'
out.mkdir(exist_ok=True)

def rgb(tex):
    return np.asarray(tex.convert('RGB'),dtype=np.float32)

def complexion(x,name):
    age={'Wai':1.,'Chau':.75,'Ming':.28,'Yan':.24,'Lam':.77}[name]
    rng=np.random.default_rng(sum(map(ord,name)))
    face=np.rot90(x[768:1336,1480:2048,:],-1)
    v,u=np.indices(face.shape[:2],dtype=np.float32)
    g=lambda a,b,w,h:np.exp(-((u-a)/w)**2-((v-b)/h)**2)
    delta=rng.normal(0,3.08+1.2*age,v.shape)
    for sigma,magnitude in [(1.16,2.94),(4.,2.7),(12.,1.36)]:
        layer=gaussian_filter(rng.normal(0,1,v.shape),sigma)
        delta+=magnitude*layer/layer.std()
    for i in range(27):
        a=rng.choice([-1,1])*rng.uniform(65,148)+278
        b=rng.uniform(251,353)
        r=rng.uniform(.72,3.6)
        delta-=g(a,b,r,r*.81)*rng.uniform(12,52)*age
    for cheek in (201,352):
        delta-=g(cheek,244,38,20)*10.5*age
        for j in range(2):
            y=250+7*j-((u-cheek)/11)**2+np.sin(u*.22)
            delta-=11*age*np.exp(-((v-y)/1.43)**2-((u-cheek)/31)**2)
    for i in range(3):
        y=143+i*9-.00125*(u-280)**2+2*np.sin(u*.07+i*.35)
        delta-=age*9*np.exp(-((v-y)/1.65)**2-((u-279)/78)**2)
    if name in ('Chau','Ming','Wai'):
        beard=g(278,351,52,18)+g(280,437,56,35)+g(212,398,24,46)+g(342,398,24,46)
        beard+=.39*g(174,417,61,62)+.39*g(380,417,61,62)
        beard*=1-.86*g(278,380,45,28)
        beard*=.15 if name=='Ming' else (.94 if name=='Chau' else .62)
        delta-=beard*(14+rng.exponential(18,v.shape))
    face+=delta[...,None]*g(279,298,236,241)[...,None]*np.array([1.,.9,.85])
    face+=np.array([4.,-3.,-2.])*(g(169,290,56,39)+g(384,290,50,36)+g(281,301,25,33))[...,None]

def colorize(tex,name,kind):
    x=rgb(tex)
    h,w=x.shape[:2]
    row,col=np.indices((h,w),dtype=np.float32)
    col/=w;row/=h
    if kind=='Skin':
        x*=np.asarray({'Wai':(.84,.86,.84),'Chau':(.85,.79,.74),'Ming':(.84,.79,.73),'Lam':(.81,.73,.65),'Yan':(.89,.81,.75)}[name])
        complexion(x,name)
    elif kind=='Hair':
        gray=x.mean(2,keepdims=True)
        x=gray*({'Wai':.75,'Chau':.79,'Ming':.78,'Lam':.54,'Yan':.43}[name])*np.array([.99,.94,.89])
        if name=='Wai':
            rng=np.random.default_rng(25)
            x+=np.clip(rng.normal(7,7,(h,w,1)),0,32)
    elif kind=='Eyebrows':
        x=x.mean(2,keepdims=True)*np.array([.60,.54,.51])
    elif kind=='Clothes':
        if name=='Yan':
            region=(row<.421)|((col>.715)&(row>.55))
            m=(col-.789)**2+(row-.23)**2 < .076**2
            x[m]=x[np.maximum((row[m]*h).astype(int),0),np.maximum(((col[m]-.5)*w).astype(int),0)]
            radius=((col*46+(row*47//1)%2*.5)%1-.5)**2 + ((row*47)%1-.5)**2
            alt=np.where((radius<.018)[...,None],np.array([225.,190.,144.]),np.array([160.,78.,64.]))
            lum=x.mean(2,keepdims=True)
            x=np.where(region[...,None],np.minimum(lum/78,1.6)*alt,x*np.array([.74,.79,.77]))
        if name=='Ming':
            m=(row<.226)&(row>.095)&(col<.68)
            x[m]=x[(row[m]*h+.183*h).astype(int),(col[m]*w).astype(int)]
            x[row<.422]*=np.array([1,.984,.90])
        if name=='Lam':
            groups,_=label(x.max(2)>15)
            region=(groups!=groups[200,300])&(groups!=groups[200,800])
            gray=x.mean(2,keepdims=True)
            x=np.where(region[...,None],(gray*1.38+42)*np.array([.70,.96,.95]),x*np.array([.42,.41,.40]))
        if name=='Chau':
            gray=x.mean(2,keepdims=True)
            region=(x[:,:,2]-x[:,:,0])>18
            x=np.where(region[...,None],(gray*1.65)*np.array([.79,.9,1.05]),x)
        if name=='Wai':
            teal=x[...,2]-x[...,0]>15
            x[teal]*=np.array([.6,.55,.41])
            x[~teal]*=np.array([.82,.80,.72])
        rng=np.random.default_rng(sum(map(ord,name)))
        patina=gaussian_filter(rng.normal(0,1,(h,w)),7.)
        x*=np.maximum(.79,(1.+patina/patina.std()*.021))[...,None]
    y=Image.fromarray(x.clip(0,255).astype('uint8'))
    if 'A' in tex.mode:
        y.putalpha(tex.getchannel('A'))
    return y

def maptex(path,name,kind,body=None):
    im=Image.open(path)
    size={'Skin':2048,'Clothes':1536,'Hair':1024,'Shoes':768,'Eyes':768,'Normal':1024}.get(kind,512)
    im.thumbnail((size,size),Image.Resampling.LANCZOS)
    if kind=='Skin':
        uv=body.data.uv_layers.active.data
        mask=Image.new('L',im.size)
        d=ImageDraw.Draw(mask)
        for poly in body.data.polygons:
            d.polygon([(round(uv[q].uv.x*im.width),round((1.-uv[q].uv.y)*im.height)) for q in poly.loop_indices],fill=255)
        mask=Image.fromarray(maximum_filter(np.asarray(mask),size=28))
        im=Image.composite(im.convert('RGB'),Image.new('RGB',im.size,(138,102,85)),mask)
    if kind in ('Skin','Hair','Eyebrows','Clothes'):
        im=colorize(im,name,kind)
    alpha=kind in ('Hair','Eyebrows','Eyelashes','Eyes') and 'A' in im.mode
    fn=out/(name+'_'+kind+('_'+Path(path).stem if kind=='Normal' else '')+('.png' if alpha else '.jpg'))
    if not fn.exists() or os.getenv('REDRAW'):
        if alpha: im.save(fn)
        else: im.convert('RGB').save(fn,quality=94,subsampling=0)
    img=bpy.data.images.load(str(fn),check_existing=True)
    if kind=='Normal':
        img.colorspace_settings.name='Non-Color'
    return img,alpha

def texture(o,name,kind):
    mat=o.active_material
    mat.name=name+' · '+kind
    nt=mat.node_tree
    tex=nt.nodes.get('DiffuseTexture')
    norm=nt.nodes.get('NormalMapTextue')
    print(o.name,kind,[(n.name, n.image.name if n.type=='TEX_IMAGE' and n.image else '') for n in nt.nodes])
    if not tex: raise ValueError(o.name)
    diffuse,alpha=maptex(bpy.path.abspath(tex.image.filepath),name,kind,o)
    normal=None
    if norm and norm.image:
        normal=maptex(bpy.path.abspath(norm.image.filepath),name,'Normal')[0]
    nt.nodes.clear()
    def node(ntype,x,y):
        n=nt.nodes.new(ntype)
        n.location=x,y
        return n
    link=nt.links.new
    principal=node('ShaderNodeBsdfPrincipled',380,260)
    output=node('ShaderNodeOutputMaterial',715,260)
    link(principal.outputs[0],output.inputs[0])
    bs=principal.inputs
    bs['Roughness'].default_value={'Eyes':.2,'Skin':.48,'Hair':.54,'Shoes':.55,'Clothes':.77}.get(kind,.5)
    bs['Specular IOR Level'].default_value={'Eyes':.52,'Skin':.27,'Hair':.145}.get(kind,.26)
    if kind=='Skin':
        bs['Subsurface Weight'].default_value=.085
        bs['Subsurface Scale'].default_value=.0023
    if kind=='Clothes':bs['Sheen Weight'].default_value=.085
    d=node('ShaderNodeTexImage',-520,300)
    d.image=diffuse
    link(d.outputs[0],bs['Base Color'])
    if alpha:
        p=node('ShaderNodeMath',-170,60);p.operation='MULTIPLY';p.use_clamp=True
        p.inputs[1].default_value={'Hair':1.18,'Eyebrows':1.59}.get(kind,1.)
        link(d.outputs[1],p.inputs[0]);link(p.outputs[0],bs['Alpha'])
        mat.surface_render_method='DITHERED'
        mat.use_transparency_overlap=True
    nout=None
    if normal:
        t=node('ShaderNodeTexImage',-710,-350);t.image=normal
        n=node('ShaderNodeNormalMap',-395,-370)
        n.inputs['Strength'].default_value=.83
        link(t.outputs[0],n.inputs['Color'])
        nout=n.outputs[0]
    if kind in ('Skin','Clothes','Shoes'):
        coord=node('ShaderNodeTexCoord',-1080,-35)
        noise=node('ShaderNodeTexNoise',-731,-78)
        noise.inputs['Scale'].default_value=920 if kind=='Skin' else 670
        noise.inputs['Detail'].default_value=1.65
        link(coord.outputs['Object'],noise.inputs['Vector'])
        b=node('ShaderNodeBump',94,-100)
        b.inputs['Strength'].default_value=.22 if kind=='Skin' else .29
        b.inputs['Distance'].default_value=.00017 if kind=='Skin' else .00035
        link(noise.outputs[0],b.inputs['Height'])
        if nout: link(nout,b.inputs['Normal'])
        nout=b.outputs[0]
    if nout:link(nout,bs['Normal'])

def cloth(ob,r,name):
    from math import exp,sin,cos
    bpy.context.view_layer.objects.active=ob
    bpy.ops.object.modifier_apply(modifier='Surface')
    ob.data.update()
    bones=r.data.bones
    belt=bones['spine04'].head_local.z
    knee=bones['lowerleg01.L'].head_local.z
    old=[v.normal.copy() for v in ob.data.vertices]
    for v,n in zip(ob.data.vertices,old):
        x,y,z=v.co
        sign=1 if x>0 else -1
        d=0.
        if z<.74:
            a=bones['foot.L' if sign>0 else 'foot.R'].head_local
            if name=='Yan':
                sc=1.+.32*max(0,min(1,(.68-z)*3.25))
                v.co.x=a.x+(x-a.x)*sc; v.co.y=a.y+(y-a.y)*sc
            d+=.0025*exp(-((z-knee)/.088)**2)*sin(z*105-18*x+35*y+sign)
            d+=.0037*exp(-((z-.14)/.067)**2)*(sin(z*135+45*x+22*y)+.31*cos(z*170-22*x))
        if .68<z<1.18 and abs(x)<.21:
            f=z-belt+.21*x+1.8*x*x+.3*y+.011*sin(x*29-40*y)
            d+=.0036*exp(-((z-belt+.005)/.11)**2)*(sin(f*86)+.44*cos(z*142-30*x+22*y))
        if name in ('Lam','Chau') and abs(x)>.22:
            e=bones['lowerarm01.L' if sign>0 else 'lowerarm01.R'].head_local
            d+=.0029*exp(-((v.co-e).length/.115)**2)*sin(x*sign*70-z*82-y*95)
        v.co+=n*d
    ob.data.update()

def actor(s):
    name,h,gender,age,muscle,weight,sk,hair,brow,outfit,shoes,targets=s
    col=bpy.data.collections.new('WK_'+name)
    bpy.context.scene.collection.children.link(col)
    p=T.get_default_macro_info_dict()
    p.update({'gender':float(gender),'age':age,'muscle':muscle,'weight':weight,'proportions':.4,'cupsize':.41,'race':{'asian':1.,'african':0.,'caucasian':0.}})
    b=H.create_human(macro_detail_dict=p)
    b.name=name
    for k,v in targets.items():
        file=wd/'mpfb2-2.0.18/src/mpfb/data/targets'/k.split('-')[0]/(k+'.target.gz')
        if file.exists():T.load_target(b,str(file),weight=v)
    for k,v in [('mouth-corner-puller',{'Chau':.09,'Ming':.29,'Lam':.17,'Yan':.15,'Wai':.1}[name]),('eyebrows-left-inner-up',.112 if name=='Ming' else .045),('eyebrows-right-up',.089 if name=='Yan' else .035)]:
        file=wd/'mpfb2-2.0.18/src/mpfb/data/targets/expression/units/asian'/(k+'.target.gz')
        T.load_target(b,str(file),weight=v)
    skin=sk+'_asian_'+('male' if gender else 'female')
    H.set_character_skin(str(wd/'assets/skins'/skin/(skin+'.mhmat')),b,skin_type='GAMEENGINE')
    r=H.add_builtin_rig(b,'default_no_toes')
    r.name=name+' · armature'
    r.data.name=r.name
    r.data.display_type='STICK'
    r.hide_render=True
    r.show_in_front=False
    objs={'Skin':b}
    for kind,item in [('Clothes',outfit),('Shoes',shoes),('Hair',hair),('Eyebrows',f'eyebrow{brow:03}'),('Eyelashes','eyelashes01'),('Eyes','high-poly'),('Teeth','teeth_base')]:
        cat='Clothes' if kind=='Shoes' else kind
        path=str(wd/'assets'/cat.lower()/item/(item+'.mhclo'))
        a=H.add_mhclo_asset(path,b,asset_type=cat,subdiv_levels=0,material_type='GAMEENGINE')
        objs[kind]=a
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    mb=bpy.data.meshes.new_from_object(b.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
    b.data=mb
    for m in list(b.modifiers):
        if m.type!='ARMATURE':b.modifiers.remove(m)
    print('Baked skin',len(mb.vertices),len(b.vertex_groups),b.data.shape_keys)
    for vgroup in list(b.vertex_groups)[::-1]:
        if vgroup.name not in r.data.bones:b.vertex_groups.remove(vgroup)
    print('weights',len(b.vertex_groups),sum(bool(v.groups) for v in mb.vertices))
    for ob in [r]+list(objs.values()):
        for c in list(ob.users_collection):c.objects.unlink(ob)
        col.objects.link(ob)
        for key in list(ob.keys()):
            if 'mpfb' in key.lower():del ob[key]
    for kind,ob in objs.items():
        ob.name=name+' · '+kind
        ob.data.name=ob.name
        texture(ob,name,kind)
        for m in ob.modifiers:
            if m.type=='ARMATURE':m.use_deform_preserve_volume=True
        if kind in ('Skin','Clothes','Hair','Shoes'):
            sub=ob.modifiers.new('Surface','SUBSURF')
            sub.levels=1;sub.render_levels=1
            if kind=='Clothes':cloth(ob,r,name)
        if kind=='Shoes':
            for v in ob.data.vertices:
                x,y,z=v.co
                a=r.data.bones['foot.L' if x>0 else 'foot.R'].head_local
                sc=1.-.26*max(0,min(1,(z-.082)*16))
                v.co.x=a.x+(x-a.x)*sc
                v.co.y=a.y+(y-a.y)*sc
        if kind=='Hair' and name=='Lam':
            eye=r.data.bones['eye.R'].head_local
            for v in ob.data.vertices:
                x,y,z=v.co
                amount=max(0.,min(1.,(eye.y-y)*38.))*math.exp(-((x-eye.x)/.048)**2-((z-eye.z)/.052)**2)
                v.co.z+=.026*amount
                v.co.x-=.006*amount
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    bounds={}
    for k,ob in objs.items():
        eo=ob.evaluated_get(dg)
        z=[v.co.z for v in eo.data.vertices]
        bounds[k]=(min(z),max(z))
        print('bounds',k,len(z),bounds[k])
    floor=min(v[0] for v in bounds.values())
    scale=h/(max(v[1] for v in bounds.values())-floor)
    print('actor',name,h,scale,floor)
    r.scale=(scale,)*3
    r.location.z=-scale*floor
    r['wardrobe']=outfit+' + '+shoes
    r['groom']=hair
    r['source']='MakeHuman Community CC0 1.0 · system assets and MPFB v2.0.18'
    col['height_m']=h
    bpy.context.view_layer.update()

def build():
    for i,s in enumerate(samples):
        if not sys.argv[1:] or str(i) in sys.argv[1:]:actor(s)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=None
    bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all()
    bpy.context.scene.render.fps=24
    bpy.context.scene.frame_end=1440
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(wd/'wardrobe.blend'),compress=True)
if __name__=='__main__':run(build)
