# Independent motion study

The 60-second UHD workprint uses `../delivery/kowloon-south-walk.blend`. It has five standing performances and no walk cycle. This follow-up is **not baked into that video**. For the revised scene, open `../delivery/kowloon-motion-study.blend` in Blender 4.3. Its production camera still follows the original route.

`../delivery/kowloon-motion-study.mp4` is a silent 24 fps A/B test of two locations, not a replacement full-length film. The camera is locked throughout each view. Frames 1–72 show the roof. The second view uses frames 1065–1160 to show the vendor and walking customer. Both are native 768 × 432 tests at five Cycles samples. No frame interpolation or camera motion is used to simulate activity.

## What moves

- The rooftop clothes now share vertices between adjacent cloth faces. Broad lifts, travelling folds and corner motion are driven by mesh deformation, not animated shader parameters. There is no full cloth collision solver. Foliage, indoor washing, the repair rag and three hanging towels have separate deformation tracks.
- Six fans have rotating impeller geometry separated from the fixed guards. The operators have updated shoulder, hand and torso animation. The towel has its own armature.
- Ming starts leaving at frame 1077 and stops by 1164. Seven heel strikes move him 3.45 m through the aisle. His root displacement is part of the baked pose action, not translation of a still figure.
- The other residents remain at their workstations. No passing crowd, complete commercial transactions, or changing inventory is modeled.

The files `move.log`, `air-measure.log` and `bodycheck.csv` contain the measured changes and sampled clearance. The garment motion comparison uses the span of evaluated vertices over the first 53 frames. It is not an estimate of wind speed. Sampling differs because cloth faces were welded and subdivided. The `anim/trajectory.csv` measurements describe an isolated character on a flat support plane.

## Reproduce

Use the root Python 3.11 environment and FFmpeg. From `rebuild/motion/`:

```sh
python measure.py
python measure.py ../delivery/kowloon-motion-study.blend
python anim/check.py
python walkcheck.py
SAMPLES=5 WIDTH=768 python tripod.py roof:1:72 shop:1065:1160
python proof.py
```

To regenerate the asset, run `python anim/motion.py` and then `python motion_scene.py`. This writes `motion-rebake.blend` separately. The shipped `anim/ming-departure.blend` supplies the customer action; `anim/departure.py` regenerates that file from the existing character library.
