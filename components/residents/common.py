import sys, os, bpy, addon_utils, traceback
from pathlib import Path
wd=Path(__file__).resolve().parent
os.chdir(wd)
sys.path.insert(0,str(wd/'mpfb2-2.0.18/src'))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.utils.extension_path_user=lambda *a,**kw:str(wd/'user')
addon_utils.enable('mpfb',default_set=True)
from mpfb.services.humanservice import HumanService as H
from mpfb.services.targetservice import TargetService as T
from mpfb.services.exportservice import ExportService as E

def run(f):
    try:
        f()
    except BaseException:
        traceback.print_exc()
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(1)
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(0)

def test():
    p=T.get_default_macro_info_dict()
    print(p)
    p.update({'gender':1.,'age':.62,'race':{'asian':1.,'african':0.,'caucasian':0.}})
    b=H.create_human(macro_detail_dict=p)
    r=H.add_builtin_rig(b,'default_no_toes')
    print('body',b.name,b.location,b.scale,b.parent,b.dimensions)
    print('rig',r.name,r.location,r.scale,r.parent,r.dimensions)
    for bone in r.data.bones:
        print(bone.name,bone.parent.name if bone.parent else '', *[tuple(round(x,3) for x in v) for v in (bone.head_local,bone.tail_local,bone.x_axis,bone.z_axis)])
    for kind,item in [('Clothes','male_casualsuit06'),('Clothes','shoes04'),('Eyes','high-poly'),('Hair','short04')]:
        path=str(wd/'assets'/kind.lower()/item/(item+'.mhclo'))
        a=H.add_mhclo_asset(path,b,asset_type=kind,subdiv_levels=0,material_type='GAMEENGINE')
        print(a, a.parent,a.location,a.dimensions,a.scale,len(a.data.vertices),a.data.shape_keys)
        print([(m.name,m.type) for m in a.modifiers])
        print([(n.name, n.image if n.type=='TEX_IMAGE' else '') for n in a.active_material.node_tree.nodes])
    print([(m.name,m.type) for m in b.modifiers])
    print('all',list(bpy.data.objects))
if __name__=='__main__': run(test)
