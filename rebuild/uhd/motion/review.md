# Corrected motion walk: interval review

Twelve reviewers each inspected a five-second section of the native UHD encode. Scores run from 0 to 10 in this order: **photorealism, temporal consistency, architecture, materials, human animation, lighting, camera**. N/A denotes no discernible person to score. No interval met 9 in all categories. The motion is keyframed in Blender, not captured film.

Comparisons use [Suenn Ho’s November 1991 walk](https://archive.org/details/youtube-_reCv-ix-So) and [Girard and Lambot’s photographs](https://cityofdarkness.co.uk/prints/). These are relevant references, not exact location matches. This is consecutive-frame and optical-flow review, supplemented by a clocked full-length computational replay, not an uninterrupted human viewing.

**Endpoint correction after review.** The final interval reviewer spotted a sharpness jump at 59.96 s. The camera curves held constant outside the shot, cutting effective motion blur. For the endpoint renders `render.py` now extends camera travel across the open shutter using adjacent poses, keeping the camera centre at the original integer frame. The full-frame variance of the grayscale Laplacian on the native last PNG fell from 160.3 to 54.1 (preceding frames: 53.0, 50.7). This corrects the last-frame snap, not the other issues. The scores below describe the pre-correction review and have not been increased.

## 0–5 seconds

Scores: 4,9,6,4,5,6,7

I checked all 119 adjacent pairs with optical flow, consecutive frames and native 4K crops. No freezes or abrupt jumps. At 0.3–1.6s the resident lifts and lowers a turquoise towel while pegged shirts billow independently. The grip barely changes, unlike the worker’s fingers in Ho’s 1:36 footage. Skin looks waxy and fabric folds rubbery. At 3–4.96s the red towel still ripples as the camera glides downstairs. The even lighting and pristine stair edges lack Print-11’s bright spill and chipped concrete.

## 5–10 seconds

Scores: 5,9,7,5,N/A,6,7

I inspected consecutive frames, optical flow across all 119 pairs and native 4K crops. No freezes or visible jumps. At 7.5, 8.3 and 9.0s, the red towel’s striped hem alternately lifts on opposite sides, independently of the grille. The descent has convincing parallax but glides too evenly. At 9.9s, duplicate notices and smooth, glossy rails look staged. Print-11 shows similar red rails and green panels, but much more chipped stair edges, exposed wiring and uneven daylight.

## 10–15 seconds

Scores: 6,9,7,5,N/A,7,6

I checked all 119 adjacent pairs with optical flow and inspected native 4K crops. At 10.0–11.25s the striped towel’s hem dips and rises relative to the grille, the only clear independent motion. No freezes or abrupt geometry jumps. The 12.5–14.0s turn feels mechanically smooth, peaking near 160 pixels/frame and smearing the notice. At 14.9s the tidy conduits, glossy landing and uniform walls lack Print-11’s tangled wiring, chipped stair edges and irregular damp stains.

## 15–20 seconds

Scores: 5,9,6,5,N/A,6,7

I checked all 119 adjacent frame pairs with optical flow and inspected native 4K crops. From 15.0–19.96s, the camera glides down with slight bob and convincing railing parallax. No freezes, jumps or clear independent motion; the blue cloth stays rigid against the sewing table. At 17.5s, overhead pipes end in midair. By 19.5s, the angular bedding looks molded. Print-11’s chipped stair edges, tangled wiring and uneven daylight contrast with the render’s pristine steps and smooth pool of light.

## 20–25 seconds

Scores: 5,9,7,5,N/A,7,6

I checked all 119 adjacent pairs with optical flow, consecutive frames and native 4K crops. At 20.5–21.2s the peach cloth’s hem sways independently of its peg and bunk rail. No people, freezes or obvious temporal glitches. The 22–23s turn blurs the gate, then settles into a floating descent. The faceted handrail has an open-looking joint; bedding folds look rigid. At 24–25s the evenly lit walls and regular treads lack Print-11’s grime, chipped edges and deep landing shadows.

## 25–30 seconds

Scores: 5,9,6,5,5,6,6

I checked all 119 adjacent pairs with optical flow, consecutive frames and native 4K crops. No freezes or obvious temporal glitches. At 25–28s the camera glides downstairs with little footfall impact. The red rail resembles Print-11, but the evenly lit walls and identical tread edges lack its stains and chipped concrete. At 28s several pipes end abruptly in midair. At 29.63–29.96s the distant figure’s shoes stay planted relative to the doorway; only a slight hand shift suggests independent motion.

## 30–35 seconds

Scores: 5,9,7,5,4,6,7

I checked all 119 adjacent pairs using frame differences, optical flow, consecutive images and native 4K crops. No freezes or obvious jumps. At 30–32.7s the distant man shifts his arms but keeps a rigid, wide stance. At 33–34.96s the worker slides a cloth independently of the camera’s smooth left turn. His stiff fingers, molded hair and identical TVs look synthetic. Ho’s 1:36 workbench shows much more varied two-handed movement and deeper shadows under localized light.

## 35–40 seconds

Scores: 5,9,7,6,5,7,7

I inspected consecutive frames, optical flow across all 119 pairs and native 4K crops. No frame freezes or abrupt jumps. At 35–36.5s the repairman wipes the counter and looks up; his fingertips appear to sink into the cloth. The 37–38s turn heavily smears the sign. At 39–39.96s the cook stirs while the bystander barely shifts. Waxy faces, repeated TVs and neatly spaced props look staged. Ho’s 1:36 workbench is more crowded, with much deeper shadows beyond the task light.

## 40–45 seconds

Scores: 5,9,7,6,4,6,7

I checked all 119 adjacent pairs with optical flow, consecutive frames and native 4K crops. No full-frame freezes or abrupt jumps. At 40.0–42.8s the cook stirs, looks up, holds the utensil almost motionless, then looks down. His fingers barely close around it; his face looks waxy. The camera reverses smoothly near 42s but smears the shelves. At 43.8–45s the man lowers his arms and walks stiffly forward. Compared with Ho’s 5:46 alley, the passage looks unusually orderly and evenly lit.

## 45–50 seconds

Scores: 4,9,6,5,4,6,7

I checked optical flow across all 119 adjacent pairs, consecutive frames and native 4K crops. No freezes or abrupt jumps. At 45.0–45.8s a man strides past on the right. At 46.5–47.0s the vendor lowers greens, but her stiff fingers appear to pass through the leaves. Waxy skin and nearly identical carrots look synthetic. The camera swings right at 47.5s, then glides alone through a passage noticeably barer and more evenly lit than Ho’s alley at 5:46.

## 50–55 seconds

Scores: 4,9,6,4,N/A,6,7

I checked all 119 adjacent transitions with optical flow, consecutive frames and native 4K crops. No freezes or abrupt glitches stood out. At 51.5 and 53.0s the teal towel’s striped hem twists independently of the camera, repeating almost mechanically. The walk has convincing parallax but an unusually regular bob. At 54.5s, identical window highlights, angular leaves and weak shadows beneath the pots look synthetic. Ho’s 5:46 alley has similar fluorescent light but more varied storefronts, overhead clutter and children moving through it.

## 55–60 seconds

Scores: 4,8,6,4,N/A,6,7

I checked all 119 adjacent frame pairs using optical flow and inspected native 4K crops. At 55–58s, the camera glides past a faceted tree base and rigid, plastic-looking plants, then tilts toward the balconies. No independent movement or freezes were evident; the laundry stays fixed against the rails. At 59.96s, the last frame snaps noticeably sharper. Repeated window highlights and evenly spaced laundry contrast with Print-12’s irregular rooftop additions, tangled aerials and overlapping washing.
