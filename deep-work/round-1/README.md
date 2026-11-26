# Deep work, round 1 (2026-11-26)

## Ranked gaps against the goal

Goal: a full 3D model of his 2018 Elantra SEL and G4NH engine that looks professionally made, for finding faults, knowing what to replace and practising repairs.

| # | Gap | How big | State after round 1 |
|---|---|---|---|
| 1 | **Body exterior vs photos** (first thing anyone sees) | Large | Better: chrome hex grille with bars, J-shaped DRL, horizontal tail band, AD overhangs. Still hand-built: grille frame reads dark from straight ahead, front arch top is stepped, rear bumper is a tall flat slab with no under-tuck, side compare is a drawing. |
| 2 | **Engine mesh detail** (`.shots/desktop-engine-exploded.png`) | Large | Not touched this round. Head, block, valve cover and intake read as flat gray boxes with stuck-on bolts; no casting ribs, no ribbed valve cover, no real intake runners. This is the next biggest "looks amateur" gap. |
| 3 | **Interior** | Medium | Simple dash, seats and console from earlier runs. Fine in see-through mode, plain up close. |
| 4 | **Diagnosis (what's wrong / what to replace)** | Small | Already in the page: 80 symptoms in 13 groups, ranked causes that glow in 3D, tests, TSB numbers, part cards. Missing: his own service history (service-log box in README Next). |
| 5 | **Repair practice in 3D** | Small-medium | 12 jobs that remove and refit parts step by step (`.shots/desktop-job.png`). Missing: battery, headlight bulb, strut, CV axle, rear brakes, coolant flush (README Next box). Parts move as whole blocks; no fasteners come out one by one. |

Order of work: 1 (one more pass only, per the supervisor), then bugs in the page, then the next README Next item.

## What changed (commit 0be9817 and after)

- `blender/build_body.py`
  - Grille: flat satin-chrome hexagon frame band, five flat chrome blades tilted to catch the sky, badge ring (plain, no logo).
  - Headlamp: J-shaped DRL running along the lower edge and hooking up at the outer end, amber side marker at the corner.
  - Tail lamps: lower edge flattened, so each lamp is a horizontal band, thicker outboard (was a drooping banana).
  - Rear: taller black diffuser band (z 0.318-0.405 m) with the red reflectors on it.
  - Overhangs stretched toward the AD spec (880 mm front, 990 mm rear; 880+2700+990 = 4570 mm).
  - Compare cameras re-aimed to match the photo angles (front34 about 37 deg off the nose, rear34 about 55 deg off the tail).
  - New: `EB_OUT` renders front/rear/top/close-ups to another folder; `EB_BLEND` saves the .blend.
- `tools/silhouette.py`, `tools/compare_bp.py`, `tools/side_blend.py`: silhouette vs blueprint checks (outputs here: `sil_*.png`, `overlay_*.png`, `profile.txt`, `side_vs_bp.png`).
- `elantra_body.blend`: the built scene, every part a separate named object.

## What was checked

- `../../renders/compare_front34.png`, `compare_rear34.png`, `compare_side.png` viewed next to the photos.
- `front.png`, `rear.png`, `top.png`, `close_front.png`, `close_rear.png` viewed.
- Blueprint silhouette (`profile.txt`): roof and bottom line within about 15 mm of the drawing over most of the length.
- Smoke test and page screenshots: see the bottom of this file.

## Still weak (honest list)

- Grille frame and front badge read dark/black straight on (chrome facing a dark horizon), the photo's frame reads bright.
- Light gray slivers at the top and bottom edge of the black grille insert (close_front.png).
- Front wheel-arch top is stepped (dark notches in compare_front34.png).
- Rear bumper is a tall flat slab; the photo has a rounded bulge that tucks under into the black band.
- Paint is darker navy than the photo's bright blue (his real color is not written down anywhere, so left alone).
- Side compare is still against a drawing, not a photo.
- Engine and interior detail not worked on this round (gap 2 and 3).

## Smoke test (after commit 0be9817, run 2026-11-26 18:29)

Copied word for word from `.shots/smoke.log`:

```
PASS starts on the whole car
PASS has 80+ parts
PASS Blender body loaded (ok, 76 meshes)
PASS car side brightness in range (57)
PASS part card opens
PASS diagnose highlights parts
PASS job removes wheels
PASS body model loads at car length
PASS body model removed
PASS engine view
PASS no sideways scroll (desktop)
PASS no sideways scroll (phone)
PASS whole car inside the phone frame

All good.
```

13 PASS, 0 FAIL. One WebGL context loss happened and was handled.

Page screenshots read: `desktop-car.png`, `phone-car.png`, `desktop-diagnose.png`, `desktop-engine-exploded.png`, `desktop-job.png`. Phone layout is fine, no sideways scroll.

Bug found in `desktop-car.png`: the new grille bars and frame showed body-blue in the page. Cause: the Blender material `chrome_satin` (and the plate blank `plate`) had no entry in the page's `GLB_MAT` map, so they fell back to paint. Fixed in `bench.html` (mapped to `satinChrome` and a new plain `plateBlank`).
