import bpy as b,sys,numpy as np,collections
from mathutils import Vector
import walk as w
b.ops.wm.open_mainfile(filepath=str(__import__('pathlib').Path('delivery/kowloon-south-walk.blend').resolve()))
s=b.context.scene
s.frame_set(int(sys.argv[1]) if len(sys.argv)>1 else 1133)
dg=b.context.evaluated_depsgraph_get()
def allobj():
 for o in dg.object_instances:
    if o.object.type!='MESH':continue
    yield o.parent.name if o.parent else '-',o.object,o.matrix_world.copy()
def vert(ob,m):
 a=np.empty((len(ob.data.vertices),3),np.float32)
 ob.data.vertices.foreach_get('co',a.ravel())
 mm=np.array(m)
 return (a@mm[:3,:3].T+mm[:3,3]-w.off)@w.R
def ray(x,y,z,v=(0,0,-1),d=10):
 hit,where,n,face,ob,m=s.ray_cast(dg,Vector(w.world(x,y,z)),Vector(w.R@v),distance=d)
 if hit:
    return ob.name,w.local(*where),face
 return 'Air',np.array([np.nan]*3),0
def br(a):
 return ' '.join('%+.3f'%q for q in a)
if __name__=='__main__':
 print(collections.Counter(name for name,ob,m in allobj()).most_common(40))
 for name,ob,m in allobj():
    if name.startswith(('Chau','Wai','Yan','Talking','KWC_')) or ob.name.startswith(('Threshold','Side entrance','Lane •','Separate','Delivery','Batten')):
        a=vert(ob,m)
        if len(a):print(name,ob.name,br(a.min(0)),br(a.max(0)),len(a),int(bool(ob.animation_data)))
 for y in [-1.6,0,3.37,5.72,8.08,11.69,13.6,14,14.5,15,15.8,16,17,19,20,21.6,21.9,22,22.1,22.5,23,24,25,26,27,29,30]:
    print('LINE',y,[(x,ob[:14],round(float(hit[2]),4)) for x in [-3,-1.2,-.65,0,.65,1.2,3] for ob,hit,idx in [ray(x,y,1.1)]],[(ob[:12],round(float(hit[0]),3)) for dx in [-1,1] for ob,hit,idx in [ray(0,y,1.52,(dx,0,0),20)]])
