import os
import sys
from pathlib import Path

import bpy


def complete(p):
    if not p.is_file() or p.stat().st_size < 45:
        return False
    with p.open('rb') as f:
        h = f.read(26)
        f.seek(-12, 2)
        end = f.read()
    return (h[:8] == b'\x89PNG\r\n\x1a\n' and
            int.from_bytes(h[16:20], 'big') == 3840 and
            int.from_bytes(h[20:24], 'big') == 2160 and
            h[24:] == b'\x10\x02' and end[4:8] == b'IEND')


start, end = map(int, sys.argv[1:3])
if not 1 <= start <= end <= 1440:
    raise ValueError("Use a 1-based inclusive range within 1–1440.")
work = Path(__file__).resolve().parent
source = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else work.parent / 'delivery/kowloon-south-walk.blend'
frames = work / 'frames' / source.stem
frames.mkdir(exist_ok=True, parents=True)
bpy.ops.wm.open_mainfile(filepath=str(source))
s = bpy.context.scene
s.render.engine = 'CYCLES'
motion = source.stem == 'kowloon-motion-walk'
s.cycles.samples = 10 if motion else 8
if motion:
    s.cycles.use_auto_tile = False
    s.cycles.use_animated_seed = False
    s.render.image_settings.compression = 15
s.cycles.use_denoising = True
s.cycles.use_adaptive_sampling = False
s.cycles.denoising_prefilter = 'ACCURATE'
s.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
s.render.resolution_x = 3840
s.render.resolution_y = 2160
s.render.resolution_percentage = 100
s.render.use_persistent_data = True
s.render.use_motion_blur = True
s.render.image_settings.file_format = 'PNG'
s.render.image_settings.color_mode = 'RGB'
s.render.image_settings.color_depth = '16'

def extend_shutter(frame):
    direction = -1 if frame == 1 else 1
    for curve in s.camera.animation_data.action.fcurves:
        value = curve.evaluate(frame)
        delta = curve.evaluate(frame - direction) - curve.evaluate(frame - 2 * direction)
        for t in (-.26, 0., .26):
            key = curve.keyframe_points.insert(frame + direction * t, value + delta * t)
            key.interpolation = 'LINEAR'
        curve.update()


for n in range(start, end + 1):
    path = frames / f'{n:04}.png'
    if complete(path):
        continue
    boundary = motion and n in (1, 1440)
    if boundary:
        original = s.camera.animation_data.action
        s.camera.animation_data.action = original.copy()
        extend_shutter(n)
    tmp = frames / f'.render-{n:04}-{os.getpid()}.png'
    s.frame_set(n)
    s.render.filepath = str(tmp)
    bpy.ops.render.render(write_still=True)
    if boundary:
        temporary = s.camera.animation_data.action
        s.camera.animation_data.action = original
        bpy.data.actions.remove(temporary)
    if not complete(tmp):
        raise RuntimeError(f'Incomplete output: {tmp}')
    tmp.replace(path)
