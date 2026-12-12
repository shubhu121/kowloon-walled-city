import os,bpy,numpy as np
from pathlib import Path
from walk import world,R
from mathutils import Vector
os.chdir(Path(__file__).parent)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('world/rev.blend'))
dg=bpy.context.evaluated_depsgraph_get()
s=bpy.context.scene
def ray(x,y,z,dir):
    hit,where,n,f,obj,m=s.ray_cast(dg,world(x,y,z),dir,distance=8.)
    return ((where-Vector(world(x,y,z))).length,obj.name) if hit else (8.,'open')
heads=[];surface=[];walls=[]
for side,count in [(-1,7),(1,10)]:
    cx=side*2.744
    for l in range(count+1):
        z=(l-1)*2.677+2.96 if l else 0
        h=2.677 if l else 2.96
        for i in range(16):
            x=cx+(-.449 if i<8 else .449)
            y=.568-.246*(i if i<8 else 15-i)
            zz=z+h*(i+1)/16
            for offset in [-.256,0,.256]:
                free,obj=ray(x+offset,y,zz+.01,(0,0,1))
                ground,u=ray(x+offset,y,zz+.01,(0,0,-1))
                surface.append(abs(ground-.01))
                heads.append(free+.01)
                if free<1.99 or ground>.021:print('defect',side,l,i,offset,round(free+.01,3),obj,u)
        for y,hh in [(-1.725,z+h*.5),(1.132,z+h)]:
            for dx in [-.61,-.33,0,.33,.61]:
                free,obj=ray(cx+dx,y,hh+.011,(0,0,1))
                heads.append(free+.011)
                if free<1.99:print('landing issue',side,l,y,dx,round(free+.011,3),obj)
    for tx in np.linspace(2.722,5.62,120):
        for yy in [.851,1.11,1.375]:
            foot,o=ray(side*tx,yy,1,(0,0,-1));head,u=ray(side*tx,yy,1,(0,0,1))
            if not .88<foot<1.16 or head<.92:walls.append([side,tx,yy,foot,head,o,u])
print('Tread and landing probes',len(heads),'minimum headroom',min(heads),'largest seat height error',max(surface),'ground errors',len(walls),walls[:3])
print('Packed files',len(bpy.data.images),'unpacked images',sum(not i.packed_file for i in bpy.data.images),'libraries',len(bpy.data.libraries),'lights',len(bpy.data.lights),'cameras',len(bpy.data.cameras))
print('Object counts',len(bpy.data.objects),len(bpy.data.meshes),sum(len(m.polygons) for m in bpy.data.meshes))
