# Kowloon Walled City — reconstruction, walk and audit

A reconstruction of Kowloon Walled City (九龍城寨), Hong Kong, circa 1989, built in Blender 4.3. This repository contains two things:

1. **`kw/`** — the first production: a 60-second 4K montage of thirteen separate perspective sets. It was delivered, then failed review.
2. **`rebuild/`** — the replacement: one physically connected scene, one continuous 51.3 m camera walk, real stairs, furnished rooms and rigged residents. Includes a native UHD workprint and a later motion study with a walking customer.

**The 4K render is a workprint, not an approved documentary.** Its people are standing in place. The later [motion study](rebuild/motion/README.md) is a separate Blender project, demonstrated from two stationary viewpoints. Neither version is archive footage.

## Read this first

- [`rebuild/delivery/kowloon-reconstruction-audit.html`](rebuild/delivery/kowloon-reconstruction-audit.html) — illustrated audit: why the first film failed, what was rebuilt, geometry and clearance measurements, and two independent five-second-interval reviews of both versions. Open it in a browser.
- [`rebuild/delivery/kowloon-audit-data.zip`](rebuild/delivery/kowloon-audit-data.zip) — raw reviewer notes, scores, path/pose/timing CSVs and provenance notes.
- [`kw/output/kowloon-field-guide.html`](kw/output/kowloon-field-guide.html) — archival sources, prints catalogue and production notes for the first film.

## Video

| File | What it is |
| --- | --- |
| `rebuild/delivery/kowloon-south-walk-4k.mp4` | Connected walk, 60 s, 24 fps, 3840 × 2160, stereo. Native Cycles frames from `kowloon-south-walk.blend`, not an upscale. |
| `rebuild/delivery/kowloon-motion-study.mp4` | Later locked-camera rooftop and market tests at 24 fps. Not in the UHD workprint. |
| `rebuild/delivery/kowloon-south-walk-preview.mp4` | Earlier connected walk, 60 s, 24 fps, 448 × 252, silent. A diagnostic motion test, not a release master. |
| `kw/output/kowloon-walled-city-4k.mp4` | The first film, 60 s, 3840 × 2160, 24 fps, with stereo sound. Reviewed and failed; kept for comparison only. |
| `kw/output/kowloon-preview.mp4` | 720p copy of the first film. |

## Blender scenes

| File | Contents |
| --- | --- |
| `rebuild/delivery/kowloon-south-walk.blend` | Working scene for the walk: 1,392 objects, 3.3 M faces, one 22.5 mm camera, 32 practical lights, five rigged residents, two furnished flats, four shop interiors, 329-tenement context district. Textures packed. |
| `rebuild/delivery/kowloon-motion-study.blend` | Same camera path with a seven-step departure, reshaped clothing, revised gestures, moving fans, and foliage. |
| `rebuild/world/joined.blend` | The integrated build the motion test was rendered from, before the final side-stair, material and camera changes. |
| `rebuild/world/district.blend` | Context district only: 329 lots, 317 stair cores, 137 supported upper links. |
| `kw/output/kowloon-site.blend` | Site model for the first production. |
| `kw/output/kowloon-film.blend` | Thirteen-set project for the first film (retained as the documented failure mode). |
| `rebuild/library/residents.blend` | Five residents, built from the `components/residents/` assets. |
| `rebuild/world/flats.blend`, `rebuild/world/shops.blend` | Instanceable interior and shop collections. |

Dimensions: one Blender unit is one metre. North is +Y. Opening the walk: use camera view, scrub 1–1440, F12 for a Cycles frame.

## How it was built

- `rebuild/main.py` assembles the walk scene from `core.py`, `south.py`, `wash.py`, `walk.py`, `setkit.py` and the component libraries.
- `rebuild/outer/` regenerates the context district from the traced 1991 route plan (`area.py`, `base/`).
- `rebuild/inspectwalk.py` renders diagnostic frames; `clearance.py`, `coreaudit.py` and `poses.py` are the geometry and body-clearance probes; `runcheck.py` and `cadence.py` are the temporal analyses. See `rebuild/uhd/` for the native-resolution workprint and `rebuild/motion/` for the subsequent movement changes.
- `kw/` holds the first production: `build.py` (Blender sets), `render.py` + `engine/raster.cpp` (custom finishing pass), `sound.py` (stereo mix), `depth.py`/`layers.py` (depth and cutout preparation).

```sh
uv venv --python 3.11 && uv pip install -r requirements.txt
cd rebuild && python main.py            # writes world/joined.blend
python inspectwalk.py 0 12.5 30 59.95   # diagnostic frames into dailies/draft/
```

The first production needs a C++ compiler for `kw/engine/raster.cpp`; see `kw/README.md`.

## Sources and limits

Footprint, lane traces and courtyard placement follow Suenn Ho's 1991 route map (M+, CA17/2/1) and the Japanese sectional survey. Period photographs and the 1991 walking footage were used for study only and are **not** redistributed here; links are in the audit and field guide.

The model is an interpretation, not a survey. Parcel subdivisions, storeys, shopfronts, roof details, most interiors, the residents and the itinerary are inferred or invented. All characters are fictional. The rebuilt walk starts on a lower roof instead of descending from a high-rise, keeps a wider-than-historical market aisle, and leaves most off-route flats unfinished. One open-to-sky gap remains at the cross lane.

**Review status.** The illustrated audit is a dated record of the first two rounds (12 original and 12 rebuilt diagnostic intervals). Its “no 4K release” verdict predates the UHD workprint. The subsequent [UHD review](rebuild/uhd/review.md) is separate. No uninterrupted human viewing at full speed or 9/10 sign-off has been established.

## Credits

Surface maps: Poly Haven, CC0. Residents use modified MakeHuman system assets (CC0), Data Collection AB, Joel Palmius and Jonas Hauquier; details in `components/residents/residents.md`. Field recordings in the first film are Freesound CC0 items listed in the field guide. Historical photographs remain with their rights holders.
