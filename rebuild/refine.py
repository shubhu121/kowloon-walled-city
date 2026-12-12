import bpy as b,numpy as np,os,math
from pathlib import Path
from scipy.ndimage import gaussian_filter1d
from mathutils import Vector
from walk import world,FRAMES,ang
os.chdir(Path(__file__).parent)
b.ops.wm.open_mainfile(filepath=os.path.abspath('world/rev.blend'))
s=b.context.scene
camera=s.camera
for curve in camera.animation_data.action.fcurves:
    if curve.data_path!='rotation_euler':continue
    values=np.asarray([p.co.y for p in curve.keyframe_points])
    t=np.arange(len(values))/24.
    smooth=gaussian_filter1d(values,9.1,mode='reflect')
    mix=np.clip((np.abs(np.gradient(gaussian_filter1d(values,6.8)))*24-.03)*2.8,.067,.88)
    mix=gaussian_filter1d(mix,9.)
    delta=0.
    if curve.array_index==2:
        smooth+=.055*np.exp(-((t-12.10)/.84)**2)
        smooth+=.059*np.exp(-((t-35.38)/1.05)**2)-.050*np.exp(-((t-41.52)/.83)**2)
        delta=.004*np.cos(t*3.14+.34)+.224*np.exp(-((t-54.18)/2.1)**2)
        delta+=-.09*np.exp(-((t-47.05)/1.2)**2)+.05*np.exp(-((t-49.)/1.15)**2)
    elif curve.array_index==0:
        delta=-.034*np.exp(-((t-43.5)/1.25)**2)+.0053*np.sin(3.41*t+.12*np.cos(t))
    else:
        delta=.0064*np.sin(3.68*t+.73)+.0014*np.sin(2.1*t)
    adjusted=(1-mix)*values+mix*smooth+delta
    for p,v in zip(curve.keyframe_points,adjusted):
        p.co.y=v
    curve.update()

for name in ('Handrail','Old steel','Rubber','Zinc','PVC','Cool green','Unpainted','Iron','Clips','Oak','Lint','Pool','Tin'):
    ma=b.data.materials.get(name)
    if ma is None:continue
    n=ma.node_tree.nodes
    link=ma.node_tree.links.new
    bs=n.get('Principled BSDF')
    pos=n.new('ShaderNodeTexCoord');pos.location=(-1240,-60)
    grain=n.new('ShaderNodeTexNoise');grain.location=(-978,-148)
    grain.inputs['Scale'].default_value=16.5
    grain.inputs['Detail'].default_value=5.0
    link(pos.outputs['Object'],grain.inputs['Vector'])
    amount=n.new('ShaderNodeValToRGB');amount.location=(-700,-32)
    link(grain.outputs[0],amount.inputs[0])
    ramp=amount.color_ramp
    ramp.elements[0].position=.278 if name=='Handrail' else .203
    ramp.elements[0].color=(.297,.278,.225,1.)
    ramp.elements[1].position=.66
    a=ramp.elements.new(.45)
    a.color=(.79,.775,.747,1)
    mix=n.new('ShaderNodeMixRGB');mix.location=(-262,133)
    mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.81
    if bs.inputs['Base Color'].is_linked:
        link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    else:mix.inputs[1].default_value=bs.inputs['Base Color'].default_value
    link(amount.outputs[0],mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])
    if not bs.inputs['Normal'].is_linked:
        bump=n.new('ShaderNodeBump');bump.location=(-265,-144)
        bump.inputs['Strength'].default_value=.27
        bump.inputs['Distance'].default_value=.00092
        link(grain.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
        rough=n.new('ShaderNodeMapRange');rough.location=(-505,-377)
        old=bs.inputs['Roughness'].default_value
        rough.inputs['To Min'].default_value=old+.24
        rough.inputs['To Max'].default_value=max(old-.149,.12)
        link(grain.outputs[0],rough.inputs['Value'])
        link(rough.outputs[0],bs.inputs['Roughness'])

for ma in b.data.materials:
    if not ma.name.endswith((' · Skin',' · Clothes',' · Hair')):continue
    n=ma.node_tree.nodes
    link=ma.node_tree.links.new
    bs=n['Principled BSDF']
    skin=ma.name.endswith(' · Skin')
    fabric=ma.name.endswith(' · Clothes')
    if skin:
        bs.inputs['Subsurface Weight'].default_value=.125
        bs.inputs['Subsurface Scale'].default_value=.0017
        bs.inputs['IOR'].default_value=1.41
    if fabric:bs.inputs['Sheen Weight'].default_value=.123
    old=bs.inputs['Roughness'].default_value
    a=n.new('ShaderNodeTexNoise');a.location=(-1040,-662);a.inputs['Scale'].default_value=74 if skin else 41
    a.inputs['Roughness'].default_value=.66
    tc=n.new('ShaderNodeTexCoord');tc.location=(-1320,-542)
    link(tc.outputs['UV'],a.inputs['Vector'])
    rough=n.new('ShaderNodeMapRange');rough.location=(-603,-629)
    rough.inputs['To Min'].default_value=old-.161
    rough.inputs['To Max'].default_value=old+.172
    link(a.outputs[0],rough.inputs['Value']);link(rough.outputs[0],bs.inputs['Roughness'])
    tint=n.new('ShaderNodeMixRGB');tint.location=(-260,234)
    link(bs.inputs['Base Color'].links[0].from_socket,tint.inputs[1])
    tint.blend_type='MULTIPLY';tint.inputs[0].default_value=.37 if skin else .16
    link(a.outputs[0],tint.inputs[2]);link(tint.outputs[0],bs.inputs['Base Color'])

for l in b.data.lights:
    if l.name.startswith('T12 •'):
        l.energy*={'T12 • frost.001':.73,'T12 • cold':.74,'T12 • frost.002':.84}.get(l.name,.82)
    if l.name=='Tube.005':l.energy*=.62
    if l.name=='Tube.002':l.energy*=.86
    if l.name=='Tube.007':l.energy*=.67
    if l.name=='High cloud':l.energy*=1.04
    if l.name=='Tube.008':l.energy*=.85
for l in b.data.objects:
    if l.type=='MESH' and l.name.startswith('Side entrance and short roof'):
        for p in l.data.polygons:
            if l.data.materials[p.material_index].name=='Notice':
                for v in p.vertices:
                    l.data.vertices[v].co+=Vector((-.024*math.cos(ang),-.024*math.sin(ang),0))

s.frame_set(1)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('world/retry.blend'),compress=True)
