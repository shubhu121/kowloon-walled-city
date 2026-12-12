from pathlib import Path
import json, os, subprocess
from blocking import dur

os.chdir(Path(__file__).parent)
shots=Path('frames')
dest=Path('output/kowloon-walled-city-4k.mp4')
def probe(p):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams']
paths=[shots/f'{i:02d}.mp4' for i in range(1,14)]
for i,p in enumerate(paths,1):
    stream=probe(p)[0]
    assert (int(stream['nb_frames']),stream['width'],stream['height'],stream['avg_frame_rate'])==(dur[i],3840,2160,'24/1')
seq=shots/'shots.ffconcat'
seq.write_text('ffconcat version 1.0\n'+''.join(f"file '{p.name}'\n" for p in paths))
subprocess.run(['ffmpeg','-v','warning','-nostdin','-y','-f','concat','-safe','0','-i',str(seq),'-i','audio/foley.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','256k','-metadata','title=One morning in Kowloon Walled City','-metadata','comment=Hong Kong, circa 1989. An artistic reconstruction, not archive footage.','-movflags','+faststart',str(dest)],check=True)
for stream in probe(dest):
    print({k:stream.get(k) for k in ('codec_name','width','height','channels','duration','avg_frame_rate','nb_frames')})
    assert float(stream['duration'])==60
    if stream['codec_type']=='video':assert int(stream['nb_frames'])==1440
