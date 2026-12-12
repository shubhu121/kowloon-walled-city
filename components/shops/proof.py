import bpy,os,numpy as np
from mathutils import Vector as V
os.chdir(os.path.dirname(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.render.resolution_percentage=100
s.render.resolution_x=int(os.getenv('WIDTH','960'));s.render.resolution_y=int(s.render.resolution_x*.74)
s.cycles.samples=int(os.getenv('SAMPLES','9'))
s.cycles.max_bounces=5
s.cycles.diffuse_bounces=3
s.cycles.use_denoising=True
s.cycles.sample_clamp_indirect=7
s.world=bpy.data.worlds.new('Alley')
s.world.color=(.023,.028,.033)
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.24
with bpy.data.libraries.load(os.path.abspath('shops.blend'),link=False) as (src,dst):
 print('Names',src.collections,flush=True)
 dst.collections=sorted(src.collections)
for img in bpy.data.images:
 if img.type=='IMAGE':print('Packed',img.name,img.packed_file.size,flush=True)
assert not bpy.data.cameras
cam=bpy.data.cameras.new('Proof')
ob=bpy.data.objects.new('Proof',cam);s.collection.objects.link(ob);s.camera=ob
for k,col in enumerate(dst.collections):
 obj=bpy.data.objects.new(col.name,None)
 obj.instance_type='COLLECTION';obj.instance_collection=col
 s.collection.objects.link(obj);obj.location.x=k*5
dg=bpy.context.evaluated_depsgraph_get()
for k,col in enumerate(dst.collections):
 lo=np.full(3,100.0);hi=-lo
 lights=[];total=0
 for o in col.objects:
  if o.type=='LIGHT':
   lights.append((o.data.shape,o.data.energy))
  if o.type!='MESH':continue
  evaluated=o.evaluated_get(dg)
  mesh=evaluated.data
  pts=np.empty(len(mesh.vertices)*3,dtype=np.float32)
  mesh.vertices.foreach_get('co',pts)
  pts=pts.reshape(-1,3)
  total+=len(mesh.polygons)
  lo=np.minimum(lo,pts.min(axis=0));hi=np.maximum(hi,pts.max(axis=0))
  if np.logical_and((pts>[-.384,.865,.035]).all(axis=1),(pts<[.384,1.535,2.01]).all(axis=1)).any():
   print('INTERSECTION',o.name)
 print(col.name,' evaluated polygon count ',total,' bounds ',lo,hi,' fixtures ',lights,flush=True)
 assert (lo>=[-1.70,-.00001,-.00001]).all() and (hi<=[1.70,3.60,2.8]).all()
if not os.getenv('NORENDER'):
 for k,col in enumerate(dst.collections):
  if os.getenv('WHICH') and col.name not in os.environ['WHICH']:continue
  cx=k*5
  if os.getenv('NEAR'):
   ob.location=(cx+.62,-.977,1.648)
   aim=(cx-.17,.905,1.238)
   cam.lens=21
  else:
   ob.location=(cx+.16,-2.21,1.508)
   aim=(cx-.01,.781,1.353)
   cam.lens=22
  ob.rotation_euler=(V(aim)-ob.location).to_track_quat('-Z','Y').to_euler()
  s.render.filepath=os.path.abspath(col.name+os.getenv('NEAR','')+'.png')
  bpy.ops.render.render(write_still=True)
