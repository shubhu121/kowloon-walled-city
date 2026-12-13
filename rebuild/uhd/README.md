# South walk · UHD workprint

The newest version is the [motion-corrected render](motion/README.md). The directions below describe the earlier workprint.

The source is `../delivery/kowloon-south-walk.blend`, SHA-256 `b4d76d51f4371eed606f8a5f1bb589b604b7025ccf19d7072389de3adc35641b`. This is not the 13-view montage in `kw/`, the earlier diagnostic, or the later independent motion study.

Blender 4.3 Cycles rendered 1,440 separate 3840 × 2160, 16-bit RGB PNGs with eight fixed samples, albedo/normal-assisted denoising and motion blur. The H.264 encode is 8-bit 4:2:0 BT.709, CRF 15, at 24 fps. The 48 kHz stereo ambience uses the CC0 sources in `kw/audio/` and a new mix matched to the walking cadence. No sound is presented as on-location 1989 audio.

From this directory in the root Python environment:

```sh
python render.py 1 1440
python encode.py frames/kowloon-south-walk 1 1440
python mix_walk.py
python join_walk.py
python check_walk.py
```

Use a clean `video/` directory. The scripts also accept non-overlapping chunk ranges. `join_walk.py` rejects gaps, overlaps, wrong dimensions and mismatched frame counts. `parts.json` records the historical distributed build and its file hashes. The intermediate PNGs and MP4 chunks are not tracked. `timing.csv` is a buffered computational check on decoded frames, not an uninterrupted perceptual viewing.
