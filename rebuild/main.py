from core import *
import time

def background():
    with bpy.data.libraries.load(str(root/'world/district.blend'),link=False) as (a,b):
        b.collections=[k for k in a.collections if k.startswith(('01 ','02 ','03 ','04 ','05 '))]
    for col in b.collections:csite.children.link(col)

def fittings():
    p=root/'world/flats.blend'
    if p.exists():
        import furnishings
        furnishings.apartments(p)
    if (root/'south.py').exists():
        import south
        south.build()
    if (root/'wash.py').exists():
        import wash
        wash.build()
    if (root/'residents.py').exists():
        import residents
        residents.place()

def project():
    daylight()
    cam=camera()
    base_structure()
    fittings()
    if not os.getenv('SOLO'):background()
    for im in bpy.data.images:
        if im.source=='FILE' and not im.packed_file:im.pack()
    sc['Basis']='Reinforced concrete route within the south blocks. One modelled metre per Blender unit. No scene photography or image-based characters in the walk.'
    sc['Caution']='Working reconstruction, not a certified survey. Use Text Editor > Field notes.'
    notes=bpy.data.texts.new('Field notes')
    if (root/'field.txt').exists():notes.write((root/'field.txt').read_text())
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active
                v.clip_start=.025
                v.clip_end=900
                v.overlay.show_overlays=False
                v.region_3d.view_perspective='CAMERA'
                v.shading.type='SOLID'
                v.shading.color_type='MATERIAL'
                v.shading.show_cavity=True
    bpy.context.view_layer.update()
    print('Build',len(bpy.data.objects),len(bpy.data.meshes),sum(len(m.polygons) for m in bpy.data.meshes),'faces',len(bpy.data.lights),'lights',len(bpy.data.images),'textures',flush=True)
    fullpath=root/'world'/os.getenv('SAVE','joined.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(fullpath),compress=True)
    print('Written',fullpath,flush=True)
if __name__=='__main__':project()
