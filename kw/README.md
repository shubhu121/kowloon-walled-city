# One morning in Kowloon Walled City

Optional film finishing kit. The MP4 is the finished film; no software is needed to watch it. The two Blender projects open independently with their image textures packed. The kit is only necessary to reproduce the custom finishing pass and stereo master.

## Working in Blender

Use Blender 4.3. The film project opens in camera view. Scrub through the timeline to switch sets. Rendered mode / F12 gives the clean plate and animated shapes; solid display does not show the transparent parts of a cutout. The camera sets are projection surfaces, not a single navigable environment. Use the separate site project for the overall geometry.

## Reproducing the finishing pass

Tested on x86-64 Linux with Python 3.11, Blender's `bpy` wheel, g++ with OpenMP and FFmpeg 6.1 with libx264. Put `kowloon-film.blend` in the `output` folder next to this file. The script reads the packed imagery and the evaluated meshes and cameras, not loose images. It expects the supplied shot numbers, object attributes, mesh layouts, node names and frame ranges. Preserve these when editing. The custom renderer is specific to these meshes, not a general Blender renderer.

```sh
mkdir -p output
uv venv --python 3.11
uv pip install bpy==4.3.0 numpy==1.26.4 opencv-python-headless==4.11.0.86
g++ -O3 -ffast-math -march=native -fPIC -shared -fopenmp engine/raster.cpp -o engine/raster.so
WIDTH=960 .venv/bin/python render.py 1 13
MODE=film .venv/bin/python render.py 1 13
.venv/bin/python assemble.py
```

The first command after compilation writes proof stills. The second makes the UHD video segments. Pass the first and last shot number to redo a range. The assembly step requires all thirteen 3840 × 2160 segments at 24 fps. The `frames` and `output` paths are relative to the kit; reruns overwrite the chosen shots and the assembled MP4. Keep the original master elsewhere.

`audio/foley.wav` is the 60-second stereo mix, including field recordings and synthesized sounds. The accompanying illustrated guide lists source recordings, research references and liberties taken. The film does not contain historical camera footage or an authentic 1989 location recording.
