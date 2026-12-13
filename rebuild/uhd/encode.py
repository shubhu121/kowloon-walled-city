from pathlib import Path
import os
import struct
import subprocess
import sys
import tempfile
import zlib


def validate(path):
    buf = path.read_bytes()
    if (buf[:8] != b'\x89PNG\r\n\x1a\n' or buf[-8:-4] != b'IEND'
            or struct.unpack_from('>IIBB', buf, 16) != (3840, 2160, 16, 2)):
        raise ValueError(f'Unexpected PNG format: {path}')
    cursor = 8
    view = memoryview(buf)
    while cursor < len(buf):
        length = struct.unpack_from('>I', buf, cursor)[0]
        end = cursor + length + 8
        if zlib.crc32(view[cursor + 4:end]) != struct.unpack_from('>I', buf, end)[0]:
            raise ValueError(f'CRC mismatch: {path}')
        cursor = end + 4


def encode(directory, first, last):
    if not 1 <= first <= last <= 1440:
        raise ValueError('Use an inclusive interval within 1–1440.')
    root = Path(__file__).resolve().parent
    if directory.name == 'kowloon-motion-walk':
        root = root / 'motion'
    video = root / 'video'
    video.mkdir(exist_ok=True)
    name = f'{first:04d}-{last:04d}.mp4'
    with tempfile.TemporaryDirectory(dir=video) as temp:
        for n in range(first, last + 1):
            source = directory / f'{n:04d}.png'
            validate(source)
            (Path(temp) / source.name).symlink_to(source.resolve())
        output = Path(temp) / name
        subprocess.run([
            'ffmpeg', '-nostdin', '-hide_banner', '-xerror', '-v', 'error',
            '-framerate', '24', '-start_number', str(first), '-i', f'{temp}/%04d.png',
            '-frames:v', str(last - first + 1), '-an', '-vf',
            'scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p',
            '-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-profile:v', 'high',
            '-level', '5.1', '-color_primaries', 'bt709', '-color_trc', 'bt709',
            '-colorspace', 'bt709', '-g', '48', '-movflags', '+faststart', str(output)
        ], check=True)
        os.replace(output, video / name)


if __name__ == '__main__':
    encode(Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]))
