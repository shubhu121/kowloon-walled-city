import bpy,os,math
from mathutils import Vector
from pathlib import Path
wd=Path(__file__).resolve().parent
os.chdir(wd)
output=wd/'library'
output.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(wd/'study.blend'))
scene=bpy.context.scene
readme=(wd/'residents.md').read_text()
bpy.data.texts.new('READ ME · Placement and CC0 credits').write(readme)
for ob in bpy.data.objects:
    assert ob.type in ('MESH','CURVE','ARMATURE')
    for key in list(ob.keys()):
        if key.startswith('Mh'):del ob[key]
    if ob.type=='ARMATURE':
        ob.display_type='WIRE'
        ob.show_in_front=False
for mat in bpy.data.materials:
    if not mat.use_nodes:continue
    for n in mat.node_tree.nodes:
        if n.type=='TEX_IMAGE' and n.image and n.image.colorspace_settings.name=='sRGB':
            mat.node_tree.nodes.active=n
            break
for img in bpy.data.images:
    assert img.packed_file and img.packed_file.size>0
assert not bpy.data.libraries
assert not bpy.data.shape_keys
for index,col in enumerate(list(bpy.data.collections)):
    assert col.name.startswith('WK_') and not col.instance_offset.length
    cscene=scene
    if index:
        scene.collection.children.unlink(col)
        cscene=bpy.data.scenes.new(col.name[3:])
        cscene.collection.children.link(col)
    cscene.name=col.name[3:]+' · '+col['gesture']
    cscene.frame_start=1
    cscene.frame_end=1440
    cscene.render.fps=24
    cscene.unit_settings.system='METRIC'
    cscene.unit_settings.scale_length=1.
    cscene.frame_set(1)
    cscene.render.engine='CYCLES'
    col['source']='MakeHuman Community / MPFB 2.0.18 bundled assets + MakeHuman System Assets CC0 1.0; see READ ME'
    col['direction']='Forward -Y / up +Z / pivot ground center'
    col['counter_m']=.84 if col.name in ('WK_Chau','WK_Yan','WK_Wai') else 0.
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type!='VIEW_3D':continue
        space=area.spaces.active
        r=space.region_3d
        r.view_location=(0,-.12,.93)
        r.view_distance=3.15
        r.view_rotation=Vector((.23,1,-.15)).to_track_quat('-Z','Y')
        space.overlay.show_bones=False
        space.shading.color_type='TEXTURE'
        space.shading.show_cavity=True
        space.shading.cavity_type='WORLD'
        space.shading.light='STUDIO'
        space.clip_start=.01
        space.clip_end=100
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(output/'residents.blend'),compress=True,relative_remap=False)
(output/'residents.md').write_text(readme)
