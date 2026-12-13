# Motion-corrected UHD walk

- [Native UHD video](../../delivery/kowloon-motion-walk-4k.mp4) — 3840 × 2160, 24 fps, 1,440 frames, 60 seconds. H.264 High, BT.709, 48 kHz AAC stereo.
- [Matching packed Blender 4.3 scene](../../delivery/kowloon-motion-walk.blend). SHA-256: `a2737bcfa9a8a36d072fe9a8ca31b8547132999491ee1c9e8b6c7c4cffa33d50`.
- [Interval review](review.md) and [cadence measurements](timing.csv). Not historical footage, motion capture or a release-quality sign-off.

This is a new render of the animated scene, not the older walk upsampled or combined with the stationary tests. The customer now starts moving 30 frames earlier so more of the seven-step walk is visible before the camera turns. Those strides play at their original speed. The camera, other residents and architecture were not retimed. The footsteps mix adds cues at heel contact and roof cloth sounds to the location ambience.

`validated-frames.jsonl` records a PNG size, render duration, thread count, sample count and source digest for every frame. The render used ten fixed samples, motion blur, albedo and normal-assisted denoising and native 16-bit RGB PNG output. `parts.json` records the encoded chunks. The original distributed PNGs and chunks are not tracked. The SHA-256 of the delivered MP4 is `424e6275a5efd14761d23d0d0b4ce5f0d04c74e1053037a3f605867310a470c5`.

## Reproduce

Run from `rebuild/uhd` using Python 3.11 with the repository dependencies and FFmpeg. Use a separate working copy if preserving the supplied outputs. The smaller test clip in `rebuild/motion` is not needed.

```sh
python render.py 1 1440 ../delivery/kowloon-motion-walk.blend
python encode.py frames/kowloon-motion-walk 1 1440
python motion/footsteps.py
python join_walk.py --motion
python check_walk.py --motion
```

For subsets, use non-overlapping inclusive ranges with the same frame numbering. The joiner checks complete coverage. To generate a fresh copy of the scene from the motion study, use `CUE_OUTPUT=/path/to/fresh-copy.blend python cue_walk.py`. This also produces a camera-clearance and framing CSV. The final replay check decodes and clocks every frame, not a substitute for a person watching.

The file retains the study’s editable Cycles defaults. Use `render.py` to reproduce the sampling settings and the shutter handles for the two boundary frames. Those temporary keys continue the camera velocity for the duration of the shutter only. No motion is interpolated between rendered images. Encoders, CPU scheduling and denoising can introduce minute differences between builds.
