# Deep work, round 1 (2026-11-26)

## Ranked gaps against the goal

Goal: a full 3D model of his 2018 Elantra SEL and G4NH engine that looks professionally made, for finding faults, knowing what to replace and practising repairs.

| # | Gap | How big | State after round 1 |
|---|---|---|---|
| 1 | **Body exterior vs photos** (first thing anyone sees) | Large | Better: chrome hex grille with bars, J-shaped DRL, horizontal tail band, AD overhangs. Still hand-built: grille frame reads dark from straight ahead, front arch top is stepped, rear bumper is a tall flat slab with no under-tuck, side compare is a drawing. |
| 2 | **Engine mesh detail** (`.shots/desktop-engine-exploded.png`) | Large | Better (ba8dc76): timing cover follows the chain run with ribs and a crank seal, block has water-jacket bulges, skirt rib and pan flange, head is tapered with a gasket line. Still weak: the cast texture looks lumpy/noisy up close, the transmission is a box, the intake sits behind the radiator from the default angle. |
| 3 | **Interior** | Medium | Simple dash, seats and console from earlier runs. Fine in see-through mode, plain up close. |
| 4 | **Diagnosis (what's wrong / what to replace)** | Small | Already in the page: 80 symptoms in 13 groups, ranked causes that glow in 3D, tests, TSB numbers, part cards. Service log added (dd13389): his own entries reset the what's-due countdowns. |
| 5 | **Repair practice in 3D** | Small-medium | Symptom card now links straight to the job (f74fbb4); full diagnose-to-practice flow passes on desktop and phone. 12 jobs that remove and refit parts step by step (`.shots/desktop-job.png`). Missing: battery, headlight bulb, strut, CV axle, rear brakes, coolant flush (README Next box). Parts move as whole blocks; no fasteners come out one by one. |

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

## Later in round 1

### Engine castings (ba8dc76)

- `bench.html`: timing cover rounds over the cam sprockets and under the crank, with a chain-case bulge, ribs and crank seal. Block: water-jacket bulges between bores, skirt rib, pan flange. Head: tapered casting, gasket line, ledges. Every piece is still its own named part.
- Proof: `engine-before.png`, `engine-after.png`, close-ups `engine-close-e3-tc.png`, `engine-close-e3-intake.png`, `engine-close-e4-tc.png`, `engine-close-e4-exh.png`, smoke in `smoke-engine.log`.

### Grille (cdb998f)

- Frame corners mitred, frame material satin chrome. Compare renders re-made. Straight on it still reads darker than the photo (see Still weak).

### Service log (dd13389)

- Specs tab: date, odometer, what was done, note per entry, kept in the browser (localStorage). The last logged service of each kind resets its countdown; overdue items say by how much. Two new smoke checks. Proof: `service-log.png`, `smoke-servicelog.log`.

### Diagnose -> practice flow (f74fbb4)

Run with real clicks (`flow/flow-desk.log`, `flow/flow-phone.log`): pick "brake squeal", open the front brake part, press the practice button on the symptom card, step through to Finish. Screenshots `flow/desktop-1..6-*.png` and `flow/phone-1..6-*.png` (390 x 844, 3x).

```
PASS desktop: symptom card shows
PASS desktop: suspect parts glow
PASS desktop: part picked in 3D
PASS desktop: practice button on symptom card
PASS desktop: job opens
PASS desktop: job runs to Finish (5 steps)
PASS desktop: parts back after Finish
PASS desktop: no sideways scroll
PASS desktop: no page errors
```

Phone: the same 9 lines with `phone:`, all PASS. Only console message: swiftshader's "GPU stall due to ReadPixels" warning (from the test's screenshots).

Bugs found in the screenshots and fixed:

- Phone: the job's step card sat below the 3D, so you could read the step or watch the parts, not both. Now the step card is pinned to the bottom during a job and the page scrolls to the 3D.
- Phone: the left front brake was cut off at the screen edge. The camera now backs off on tall, narrow screens so both brakes fit.
- Job list: the difficulty badge got squeezed on long names ("Drive belt & water pump").

### Engine surfaces (after the README update)

- Cast aluminium normal map was an 8x8 base noise at strength 7, which made big crumpled-foil blotches. Now a fine even grain (128 cells, strength 0.9) with only a soft mottle in roughness. Before: `engine-close-e4-tc.png`, `engine-close-e4-exh.png`. After: `engine-close-e6-tc-smoothcast.png`, `engine-close-e6-exh-smoothcast.png`.
- Intake runners used the grain map, which stretched into crumples along the long tubes. They now use a smooth moulded nylon material (`nylonBlack`). After: `engine-close-e7-tc-smoothintake.png`, `engine-close-e7-intake.png`.
- Smoke after both: 15 PASS, 0 FAIL, exit 0. `desktop-engine-exploded.png` and `phone-car.png` read, nothing broken.
- Left as is: the engine cover top still shows faint streaks from the same stretched grain. Texture polish stops here for this round.

### Hang check

The earlier "page hangs" came from the test, not the page. In the headless test browser (software WebGL, no GPU) one frame takes about 1.5 s on desktop and 0.8 s on phone, and the old probe had a 15 s timeout. Numbers:

- Desktop 1400x860: page HTML 1.3 s, canvas 16.5 s, body model ready 23 s, frame median 1517 ms.
- Phone 390x844 at 3x: canvas about 11 s, ready about 15 s, frame median about 800 ms (pixel ratio already capped at 1.5 in fast mode, canvas 534x832).
- Click handler for the Diagnose tab: 2 ms.
- CPU profile of the load: about 13.5 of 16 s is inside software WebGL, shader compiles 1.2 s, page JavaScript about 1 s, CDN downloads under 0.4 s.

Not measured: a real GPU. On a normal phone or laptop the frame cost should be a small fraction of this, but I didn't prove it.

## Still weak after round 1 (added)

- Engine cast texture: fixed (see Engine surfaces). Engine cover top still has faint grain streaks.
- Transmission is a plain box. Intake manifold hides behind the radiator from the default angle.
- During a job on desktop the rest of the car goes see-through and the camera frames the engine bay tight; busy to look at.
- Load and frame times are only measured in the software renderer.

## Smoke test (after commit f74fbb4, run 2026-11-26 19:30)

Copied word for word from `.shots/smoke.log`:

```
PASS starts on the whole car
PASS has 80+ parts
PASS Blender body loaded (ok, 76 meshes)
PASS car side brightness in range (57)
PASS part card opens
PASS diagnose highlights parts
PASS job removes wheels
PASS service log moves oil due date
PASS service log entry removed
PASS body model loads at car length
PASS body model removed
PASS engine view
PASS no sideways scroll (desktop)
PASS no sideways scroll (phone)
PASS whole car inside the phone frame

All good.
```

15 PASS, 0 FAIL, exit 0. Page shots read: `phone-car.png` (car fits, nothing cut off).

## Earlier smoke test (after commit 0be9817, run 2026-11-26 18:29)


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
