import bpy,sys,os,time
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
os.chdir(root)
name=os.getenv('SCENE','joined.blend')
bpy.ops.wm.open_mainfile(filepath=str(root/'world'/name))
s=bpy.context.scene
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=95
s.render.resolution_percentage=100
s.render.resolution_x=int(os.getenv('W','576'))
s.render.resolution_y=s.render.resolution_x*9//16
s.cycles.samples=int(os.getenv('SPP','3'))
s.cycles.max_bounces=int(os.getenv('BOUNCE','4'))
s.cycles.use_denoising=True
s.render.use_motion_blur=bool(int(os.getenv('BLUR','0')))
s.render.use_persistent_data=True
s.cycles.use_auto_tile=False
folder=root/'dailies'/os.getenv('TEST','draft')
folder.mkdir(exist_ok=True,parents=True)
def custom(val):
    if ':' in val:
        yield from range(*map(int,val.split(':')))
    else:yield round(float(val)*24)+1
if os.getenv('THREADS'):
    s.render.threads_mode='FIXED';s.render.threads=int(os.getenv('THREADS'))
if os.getenv('PROOF'):
    s.cycles.denoising_prefilter='FAST'
    s.cycles.diffuse_bounces=2
    s.cycles.glossy_bounces=1
    s.cycles.max_bounces=3
    s.cycles.sample_clamp_indirect=4
    s.cycles.use_adaptive_sampling=False
    for ob in bpy.data.objects:
        if ob.type!='CAMERA':ob.cycles.use_motion_blur=False
    for group in list(s.collection.children):
        if group.name.startswith('12'):
            s.collection.children.unlink(group)
            ob=bpy.data.objects.new('Context',None)
            ob.instance_type='COLLECTION';ob.instance_collection=group
            s.collection.objects.link(ob)
    if os.getenv('RANGE'):
        s.frame_start,s.frame_end=map(int,os.getenv('RANGE').split(':'))
        s.render.filepath=str(folder)+'/'
        bpy.ops.render.render(animation=True)
        print('DONE',s.frame_start,s.frame_end,flush=True)
        sys.exit(0)
if os.getenv('STATIC'):
    s.render.use_motion_blur=False
    s.camera.animation_data_clear()
    for ob in bpy.data.objects:
        if ob.type in ('CAMERA','LIGHT'):continue
        if ob.animation_data:ob.animation_data_clear()
for f in [j for v in sys.argv[1:] for j in custom(v)]:
    t=time.time()
    s.frame_set(f)
    s.render.filepath=str(folder/f'{f:04}.jpg')
    bpy.ops.render.render(write_still=True)
    print('Rendered frame',f,str(round(time.time()-t,3)),flush=True)
