from bays import *
import bays
import tempfile
scene.render.resolution_x=int(os.getenv('WIDTH','744'))
scene.render.resolution_y=int(scene.render.resolution_x*.76)
scene.cycles.samples=int(os.getenv('SAMPLES','6'))
scene.render.threads_mode='FIXED'
scene.render.threads=4
scene.render.image_settings.color_mode='RGB'
part=sys.argv[1:] or list('0123')
cols=[]
for c in part:
 k=int(c)
 rd.seed(19911120+k)
 name=['KWC_Radio','KWC_Noodles','KWC_Produce','KWC_Grocery'][k]
 print('Start',name,flush=True)
 col=bpy.data.collections.new(name)
 bays.col=col
 scene.collection.children.link(col)
 cols.append(col)
 shell(k);counter(k)
 f=getattr(bays,'shop'+c,None)
 if f:f()
 finishings(k)
 finish()
 print('Built',name,len(col.objects),'objects',sum(len(o.data.polygons) for o in col.objects if o.type=='MESH'),'faces',len(labels),'labels',flush=True)
print('Sealing atlas',flush=True)
ix=np.array(atlas)
ix=np.clip(ix.astype(np.float32)*np.random.default_rng(73).normal(.977,.042,(4096,4096,1)),0,255).astype('uint8')
with tempfile.TemporaryDirectory() as folder:
 path=os.path.join(folder,'print.jpg')
 Image.fromarray(ix).save(path,quality=94,subsampling=0)
 img=bpy.data.images.load(path)
 img.name='招紙 | Kowloon print stock'
 img.pack()
 img.filepath='//print.jpg'
tex.image=img
dg=bpy.context.evaluated_depsgraph_get()
for col in cols:
 mn=np.ones(3)*99;mx=-mn
 for ob in col.objects:
  if ob.type!='MESH': continue
  o=ob.evaluated_get(dg)
  arr=np.array(o.bound_box)
  lo=arr.min(axis=0);hi=arr.max(axis=0)
  if (lo<np.array([-1.7,0,0])-.00001).any() or (hi>np.array([1.7,3.6,2.8])+.00001).any():print('OOB',col.name,ob.name,lo,hi,flush=True)
  mn=np.minimum(mn,lo);mx=np.maximum(mx,hi)
 print('Bounds',col.name,mn,mx,flush=True)
for col in cols:scene.collection.children.unlink(col)
for k,col in enumerate(cols):
 obj=bpy.data.objects.new('Preview • '+col.name,None)
 obj.instance_type='COLLECTION'
 obj.instance_collection=col
 scene.collection.objects.link(obj)
 obj.location.x=k*4.1
bpy.context.view_layer.update()
if len(cols)==4:
 bpy.context.preferences.filepaths.save_version=0
 name='occupied.blend' if occupied else 'shops.blend'
 bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(name),compress=True)
 print('SAVED',name,flush=True)
if not os.getenv('NORENDER'):
 cam=bpy.data.cameras.new('Proof')
 ob=bpy.data.objects.new('Proof',cam);scene.collection.objects.link(ob)
 scene.camera=ob
 for k,col in enumerate(cols):
  cx=k*4.1
  if os.getenv('DETAIL'):
   ob.location=(cx+.34,-.72,1.67);cam.lens=24
   aim=(cx-.19,.78,1.16)
  else:
   ob.location=(cx+.248,-2.07,1.54);cam.lens=21
   aim=(cx,.77,1.335)
  ob.rotation_euler=(V(aim)-ob.location).to_track_quat('-Z','Y').to_euler()
  scene.render.filepath=os.path.abspath(col.name+os.getenv('DETAIL','')+'.png')
  bpy.ops.render.render(write_still=True)
