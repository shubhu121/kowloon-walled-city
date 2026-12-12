import bpy,numpy as np,os,hashlib
from mathutils import Vector
os.chdir(os.path.dirname(__file__))
occupied=os.getenv('OCCUPIED')=='1'
path='occupied.blend' if occupied else 'shops.blend'
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(path))
dg=bpy.context.evaluated_depsgraph_get()
print('Blender',bpy.app.version_string)
print('Source digest',hashlib.sha256(open(path,'rb').read()).hexdigest())
assert len(bpy.data.collections)==4 and not bpy.data.cameras and not bpy.data.libraries
assert all(img.packed_file for img in bpy.data.images if img.source=='FILE' and img.type=='IMAGE')
assert all(not any(c.instance_offset) for c in bpy.data.collections)
bad=[]
for c in bpy.data.collections:
 boxes=[]
 lights=[]
 faces=0
 for o in c.objects:
  if o.type=='MESH':
   m=o.evaluated_get(dg).data
   assert o.matrix_world.is_identity
   v=np.empty(3*len(m.vertices),np.float32)
   m.vertices.foreach_get('co',v)
   p=v.reshape(-1,3)
   faces+=len(m.polygons)
   lo=np.min(p,axis=0);hi=np.max(p,axis=0)
   boxes.append([lo,hi])
   if o.name.startswith('櫃台') or o.name.startswith('地台'):print(o.name,'upper z',hi[2])
   ix=np.empty(len(m.loops),np.int32)
   m.loops.foreach_get('vertex_index',ix)
   start=np.empty(len(m.polygons),np.int32)
   m.polygons.foreach_get('loop_start',start)
   pp=p[ix]
   mn=np.minimum.reduceat(pp,start,axis=0)
   mx=np.maximum.reduceat(pp,start,axis=0)
   mask=((mn<[.384,1.54,1.97]) & (mx>[-.384,.865,.04])).all(axis=1)
   if mask.any():raise Exception((o.name,'actor intersection',mn[mask][:2],mx[mask][:2]))
   if occupied and c.name!='KWC_Grocery':
    x1,x2={'KWC_Radio':(-.4,.4),'KWC_Noodles':(-.26,.28),'KWC_Produce':(-.2235,.4055)}[c.name]
    mask=((mn<[x2,.83,1.65]) & (mx>[x1,.40,.90001])).all(axis=1)
    if mask.any():bad.append((o.name,'hand intersection',mn[mask].min(axis=0),mx[mask].max(axis=0)))
  elif o.type=='LIGHT':
   assert o.data.type=='AREA'
   lights.append((o.data.shape,round(o.data.energy)))
   r=o.data.size*.5;b=o.data.size_y*.5 if o.data.shape=='RECTANGLE' else r
   points=np.array([o.matrix_world@Vector((x,y,0)) for x in [-r,r] for y in [-b,b]])
   boxes.append([points.min(axis=0),points.max(axis=0)])
  else:raise Exception(o.type)
 b=np.array(boxes);l=np.min(b[:,0],axis=0);h=np.max(b[:,1],axis=0)
 assert all(l>=[-1.7,0,0]) and all(h<=[1.7,3.6,2.8])
 print(c.name,faces,'polygons',l.round(5),h.round(5),lights,'extents and operator clearance OK')
assert not bad,bad
