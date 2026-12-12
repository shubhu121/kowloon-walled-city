from f import *
import f
path=os.path.dirname(os.path.abspath(__file__))+os.sep
def verify(col):
    b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get()
    lo=np.array([-2.05,0,0]);hi=np.array([2.05,3.50,2.52])
    n=0;tris=0
    for ob in col.objects:
        if ob.type!='MESH':continue
        ev=ob.evaluated_get(dg);me=ev.data;v=np.zeros(3*len(me.vertices),dtype=np.float32);me.vertices.foreach_get('co',v);v=v.reshape((-1,3))
        if (v.min(axis=0)<lo-.00001).any() or (v.max(axis=0)>hi+.00001).any():print('OUTSIDE',ob.name,v.min(axis=0),v.max(axis=0))
        if (v[(np.abs(v[:,0])<.48)&(v[:,1]<1)&(v[:,2]<2.12)&(v[:,2]>.027)]).size:print('Threshold',ob.name)
        n+=len(me.vertices);tris+=sum(len(p.vertices)-2 for p in me.polygons)
    print(col.name,len(col.objects),'objects',n,'evaluated vertices',tris,'tris')
def build(k):
    sc=s if not k else b.data.scenes.new('Night room')
    sc.name=['The rice kitchen','Night room'][k]
    col=b.data.collections.new(['Flat_A','Flat_B'][k]);sc.collection.children.link(col);b.context.window.scene=sc
    f.bufs={};f.col=col
    shell(k);kitchen(k);bunks(k)
    if hasattr(f,'dress'):f.dress(k)
    finish();verify(col)
    return sc
def render(sc,suffix,far=False):
    b.context.window.scene=sc
    sc.render.engine='CYCLES';sc.cycles.samples=int(os.getenv('SAMPLES',4));sc.cycles.use_denoising=True
    sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=3;sc.cycles.sample_clamp_indirect=6
    sc.render.resolution_x=int(os.getenv('WIDTH',640));sc.render.resolution_y=sc.render.resolution_x*3//4;sc.render.resolution_percentage=100
    sc.render.filepath=path+suffix+'.png';sc.render.image_settings.file_format='PNG'
    f.col=sc.collection;f.bufs={};zone('TEST WALL')
    for i in [-1,1]:box(1.29*i,-.055,1.26,1.62,.11,2.52,deep)
    box(0,-.055,2.32,.98,.11,.4,deep);finish()
    cam=b.data.cameras.new('test');ob=b.data.objects.new('test',cam);sc.collection.objects.link(ob)
    ob.location=(0,-.6 if far else -.086,1.57)
    ob.rotation_euler=(V((0,2.9,1.15))-ob.location).to_track_quat('-Z','Y').to_euler()
    cam.lens=17 if far else 15;cam.clip_start=.01;sc.camera=ob
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    b.ops.render.render(write_still=True,scene=sc.name)
scenes=[build(i) for i in range(2)]
b.context.window.scene=s
b.data.fonts.remove(font)
if os.getenv('SAVE'):
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=path+'flats.blend',compress=True)
for i in os.getenv('RENDER','01'):render(scenes[int(i)],os.getenv('PREFIX','test')+i,os.getenv('FAR'))
