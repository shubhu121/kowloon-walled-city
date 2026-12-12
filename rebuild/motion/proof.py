from pathlib import Path
import os
import subprocess
import struct

os.chdir(Path(__file__).resolve().parent)
sources = [('roof', 1, 72), ('shop', 1065, 1160)]
args = ['ffmpeg', '-v', 'error', '-nostdin', '-xerror', '-y']
for name, start, end in sources:
    path = Path('motion') / name
    for frame in range(start, end + 1):
        source = path / f'{frame:04d}.png'
        data = source.read_bytes()
        if struct.unpack('>II', data[16:24]) != (768, 432) or data[-8:-4] != b'IEND':
            raise ValueError(f'Bad image: {source}')
    args += ['-framerate', '24', '-start_number', str(start), '-i', str(path / '%04d.png')]
args += ['-filter_complex', '[0:v]trim=end_frame=72,setpts=PTS-STARTPTS[x];[1:v]trim=end_frame=96,setpts=PTS-STARTPTS[y];[x][y]concat=n=2:v=1:a=0,format=yuv420p[v]',
         '-map', '[v]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14',
         '-movflags', '+faststart', '-metadata', 'title=Kowloon • Fixed-camera motion study',
         '../delivery/kowloon-motion-study.mp4']
subprocess.run(args, check=True)
