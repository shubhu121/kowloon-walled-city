from pathlib import Path
import json
import subprocess as sp
import hashlib
import os,sys

motion='--motion' in sys.argv
root=Path(__file__).resolve().parent
if motion:root=root/'motion'
os.chdir(root)
segments=sorted([*Path('video').glob('*.mp4'),*Path('incoming').glob('worker*/*.mp4')],key=lambda f: f.stem)
next_frame=1
out=Path('../../delivery/kowloon-motion-walk-4k.mp4' if motion else '../delivery/kowloon-south-walk-4k.mp4')
sound='walking-mix.wav' if motion else 'walk.wav'
title='Kowloon Walled City — South walk with independent motion' if motion else 'Kowloon Walled City — South walk'
table=[]
def streams(path):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']
for seg in segments:
    a,b=map(int,seg.stem.split('-'))
    assert a==next_frame and b>=a,(seg,a,b,next_frame)
    st,=streams(seg)
    assert (st['width'],st['height'],int(st['nb_frames']),st['avg_frame_rate'],st['pix_fmt'],st['color_space'])==(3840,2160,b-a+1,'24/1','yuv420p','bt709'),(seg,st)
    h=hashlib.sha256(seg.read_bytes()).hexdigest()
    table.append(dict(path=str(seg),first=a,last=b,frames=b-a+1,sha256=h))
    next_frame=b+1
assert next_frame==1441,next_frame
Path('parts.json').write_text(json.dumps(table,indent=2))
Path('segments.ffconcat').write_text('ffconcat version 1.0\n'+''.join(f"file '{seg}'\nduration {(seginfo['frames']/24):.9f}\n" for seg,seginfo in zip(segments,table)))
sp.run(['ffmpeg','-hide_banner','-v','warning','-nostdin','-xerror','-y','-f','concat','-safe','0','-i','segments.ffconcat','-i',sound,'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','-metadata','title='+title,'-metadata','comment=Blender reconstruction of Hong Kong, circa 1989. Native UHD working render, not historical footage.','-metadata:s:a:0','title=Reconstructed ambience',str(out)],check=True)
v,a=streams(out)
assert (v['width'],v['height'],int(v['nb_frames']),v['avg_frame_rate'],float(v['duration']))==(3840,2160,1440,'24/1',60.)
assert (a['channels'],int(a['sample_rate']),float(a['duration']))==(2,48000,60.)
for obj in [v,a]:
    print({k:obj[k] for k in ['codec_name','channels','sample_rate','width','height','avg_frame_rate','duration','nb_frames','color_space','bit_rate'] if k in obj})
print('size',out.stat().st_size,'hash',hashlib.sha256(out.read_bytes()).hexdigest(),flush=True)
