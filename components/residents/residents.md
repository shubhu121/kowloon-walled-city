# Five adult residents — Blender 4.3

Link a `WK_` **collection** and make a collection instance, or append the entire collection. The file has one inspection scene per resident so the five local origins do not overlap when opened directly. No camera, lights, walls, floor or counters are included. Each resident stands at the origin, faces local −Y, +Z up, 1 unit = 1 m, soles at z=0. Each collection has its own skeletal action and fitted wardrobe. All image textures are packed; no MPFB installation, drivers, cache or network is required for playback.

Use frames 1–1440 at 24 fps. Do not retime an armature separately from its props. Each resident has a different baked performance; two instances of the same collection share timing. This is not a seamless loop.

## Placement

For Chau, Yan and Wai provide a flat surface at **z=0.840 m**. An unobstructed 0.84 m wide work area spanning local x=−0.42…+0.42, y=−0.62…−0.21 m leaves room for the included items. Use an open base or recess for feet; avoid a raised back lip. For the other two, leave the space in front open. Height is nominal standing height before leaning, not the top of the hair in every pose. Hand ranges below are approximate middle-knuckle heights, not contact planes.

| Collection | Height | Action and includes | Hand z |
| --- | ---: | --- | --- |
| `WK_Chau` | 1.70 m | Blue work shirt. Wipes a counter with a striped rag in the right hand, braces with the left. | 0.87–0.89 m |
| `WK_Yan` | 1.59 m | Spotted t-shirt, ponytail. Lifts and checks one bunch of greens over a woven tray centered near (0, −0.395, 0.84). | 0.96–1.17 m |
| `WK_Ming` | 1.74 m | Cream t-shirt. Conversational hand gestures and listening pauses, gaze mainly ahead and slightly toward +X. No prop. | 0.79–1.17 m |
| `WK_Lam` | 1.56 m | Striped blouse. Raises and shakes out a towel with both hands. Leave x=±0.38 and y down to −0.65 clear. | 1.00–1.29 m |
| `WK_Wai` | 1.65 m | Faded overalls. Stirs broth with the right hand, left at the rim. Ceramic bowl centered at (0.005, −0.401, 0.84). | 0.92–1.06 m |

## Scope

These are fictional, modeled characters for environmental shots, not scans, documented portraits, or capture of historical individuals. Period clothing is an interpretation. Faces, skin texture, brows, eyelashes, hair shells, fine groom strands, actual clothing meshes, footwear and finger chains are present. Hidden portions of the base mesh are trimmed. No animated shape keys. Body and prop motion are authored and baked, not motion capture or contact simulation. The towel has a separate deformation armature. Fingers, fabric, greens, stirrer and surfaces can show small gaps or intersections on close inspection. The same bunch is inspected repeatedly; there is no changing food inventory, fluid simulation, speech recording or lip sync. No claim of final photorealism.

## Asset credits and reuse terms

The base mesh, anatomy targets, default_no_toes armature and weights are MakeHuman Community assets bundled with MPFB 2.0.18. Original meshes, texture sources and wardrobe are from **MakeHuman system assets CC0**, including the young/middleage/old Asian skin sets, high-poly brown eyes, teeth_base, eyebrows 001/002/009/010/012, eyelashes01, short01/02/03/04 and ponytail01, male_casualsuit01/03/06, female_casualsuit01, male_worksuit01 and shoes02/04/05/06. The system asset headers credit Data Collection AB, Joel Palmius and Jonas Hauquier. Source assets are CC0 1.0 Universal; modification, commercial use and redistribution of those assets are permitted without required attribution. MPFB code is GPLv3, used only as an authoring tool, not included in the file. No other external model libraries or motion clips are used.

- https://github.com/makehumancommunity/mpfb2/blob/v2.0.18/LICENSE.md (sections C and D)
- https://github.com/makehumancommunity/mpfb2/blob/v2.0.18/LICENSE.ASSETS.md
- https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html
- https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip
- https://creativecommons.org/publicdomain/zero/1.0/

Project-specific changes include body/face proportions, asymmetry, age detail and stubble, masking and trimming, new colorways and patterns, removed apparel branding, crease geometry, material graphs, hair wisps, authored skeletal and prop actions, and original modeled props.
