from pathlib import Path
import os,sys,bpy as b,time
from mathutils import Vector
from math import sin,cos,radians
import numpy as np
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root.parent))
from walk import world,ang
b.ops.wm.open_mainfile(filepath=str(root.parent/'delivery/kowloon-motion-study.blend'))
s=b.context.scene
cam=s.camera
cam.animation_data_clear()
s.animation_data_clear()
s.cycles.samples=int(os.getenv('SAMPLES','6'))
s.cycles.use_adaptive_sampling=False
s.cycles.max_bounces=4
s.cycles.diffuse_bounces=2
s.cycles.glossy_bounces=2
s.cycles.sample_clamp_indirect=4
s.cycles.use_denoising=True
s.render.use_persistent_data=True
s.render.threads_mode='FIXED'
s.render.threads=int(os.getenv('THREADS','14'))
s.render.resolution_x=int(os.getenv('WIDTH','832'))
s.render.resolution_y=s.render.resolution_x*9//16
s.render.resolution_percentage=100
s.render.use_motion_blur=True
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_depth='8'
s.render.image_settings.color_mode='RGB'
location={
    'roof':((-5.31,-16.81,9.79),(-6.908,-14.29,9.54),26,1.45),
    'shop':((-.131,8.871,1.507),(.011,12.327,1.224),23,1.28),
    'side':((-.29,8.96,1.278),(.06,12.394,1.084),20,1.17),
    'hall':((-5.591,-9.257,8.483),(-5.759,-6.427,6.818),23,1.47),
    'stalls':((-.281,11.108,1.565),(-1.043,11.795,1.315),21,1.39)}
for spec in sys.argv[1:]:
    k,a,z=spec.split(':')
    dest=root/'motion'/k
    dest.mkdir(exist_ok=True,parents=True)
    eye,target,lens,ev=location[k]
    cam.location=world(*eye)
    cam.rotation_euler=(Vector(world(*target))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
    s.view_settings.exposure=ev
    s.frame_start=int(a);s.frame_end=int(z)
    s.render.filepath=str(dest)+'/'
    print('Locked',k,tuple(cam.location),tuple(cam.rotation_euler),ev,flush=True)
    b.ops.render.render(animation=True)
    print('Finished',k,a,z,flush=True)
