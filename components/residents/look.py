import bpy,sys,os
from pathlib import Path
from mathutils import Vector
wd=Path(__file__).resolve().parent
os.chdir(wd)
name=sys.argv[1]
frame=int(sys.argv[2]) if len(sys.argv)>2 else 1
bpy.ops.wm.open_mainfile(filepath=str(wd/(name+'.blend')))
s=bpy.context.scene
faces='PORTRAITS' in os.environ
actors=[c for c in bpy.data.collections if c.name.startswith('WK_')]
use=os.getenv('USE','Chau,Yan,Ming,Lam,Wai').split(',')
detail='DETAIL' in os.environ
step=.455 if faces else (.718 if detail else .82)
for c in actors:
    if c.name[3:] not in use:
        c.hide_render=True
        continue
    x=(use.index(c.name[3:])-(len(use)-1)*.5)*step
    for ob in c.objects:
        if not ob.parent:
            ob.delta_location.x+=x
            if faces:ob.delta_location.z+=1.65-c['height_m']
s.frame_set(frame)
s.render.engine='CYCLES'
s.cycles.samples=int(os.getenv('SAMPLES',6))
s.cycles.use_denoising=True
s.cycles.transparent_max_bounces=24
s.cycles.max_bounces=4
s.cycles.diffuse_bounces=1
s.render.resolution_y=int(os.getenv('RESY',470 if faces else 670))
width=(step*len(use)+(.16 if not faces else 0))
height=float(os.getenv('HEIGHT',.53 if faces else (.55 if detail else 1.99)))
s.render.resolution_x=int(width*s.render.resolution_y/height)
s.render.resolution_percentage=100
s.world=bpy.data.worlds.new('studio')
s.world.color=(.17,.19,.21)
def aim(ob,target):
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
for pos,energy,col,sz in [((-2,-3,3.7),320,(1,.87,.74),2.5),((2.5,-2.4,2),135,(.78,.85,1),2),((1,1.2,3.1),230,(1,.97,.83),2.0)]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    l=bpy.context.object
    l.data.energy=energy
    l.data.color=col
    l.data.shape='DISK'
    l.data.size=sz
    aim(l,(0,0,1))
z=float(os.getenv('AIM',1.46 if faces else (1.00 if detail else .9)))
bpy.ops.object.camera_add(location=(float(os.getenv('SIDE','0')),-4,float(os.getenv('Z',1.05 if faces else 1.47))))
cam=bpy.context.object
if 'BACK' in os.environ:cam.location.y=4.
cam.data.type='ORTHO'
cam.data.ortho_scale=max(width,height)
cam.data.clip_end=60
aim(cam,(0,-.32 if detail else -.08,z))
s.camera=cam
bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,-.001))
if not faces and name!='wardrobe':
    for i,a in enumerate(use):
        if a in ('Chau','Yan','Wai'):
            bpy.ops.mesh.primitive_cube_add(size=1,location=((i-(len(use)-1)*.5)*step,-.428,.814))
            bpy.context.object.dimensions=(step*.96,.396,.052)
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.render.filepath=str(wd/(os.getenv('OUTPUT',name+str(frame)+('heads' if faces else 'full'))+'.png'))
bpy.ops.render.render(write_still=True)
