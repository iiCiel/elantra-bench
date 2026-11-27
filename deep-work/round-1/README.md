# Deep work, round 1 (2026-11-26)

## Ranked gaps against the goal

Goal: a full 3D model of his 2018 Elantra SEL and G4NH engine that looks professionally made, for finding faults, knowing what to replace and practising repairs.

| # | Gap | How big | State after round 1 |
|---|---|---|---|
| 1 | **Body exterior vs photos** (first thing anyone sees) | Large | Better: chrome hex grille with bars, J-shaped DRL, horizontal tail band, AD overhangs. Still hand-built: grille frame reads dark from straight ahead, front arch top is stepped, rear bumper is a tall flat slab with no under-tuck, side compare is a drawing. |
| 2 | **Engine mesh detail** (`.shots/desktop-engine-exploded.png`) | Large | Better (ba8dc76): timing cover follows the chain run with ribs and a crank seal, block has water-jacket bulges, skirt rib and pan flange, head is tapered with a gasket line. Still weak: the cast texture looks lumpy/noisy up close, the transmission is a box, the intake sits behind the radiator from the default angle. |
| 3 | **Interior** | Medium | Simple dash, seats and console from earlier runs. Fine in see-through mode, plain up close. |
| 4 | **Diagnosis (what's wrong / what to replace)** | Small | Already in the page: 80 symptoms in 13 groups, ranked causes that glow in 3D, tests, TSB numbers, part cards. Service log added (dd13389): his own entries reset the what's-due countdowns. |
| 5 | **Repair practice in 3D** | Small-medium | Symptom card links straight to the job (f74fbb4). New jobs: rear brake pads and 12 V battery (4662df2). Job camera now fits the parts on a phone (92fcd1e). Diagnose-to-practice proven with real clicks on desktop and phone for front brakes, rear brakes and battery. Still missing: headlight bulb, strut, CV axle, coolant flush. Parts move as whole blocks; no fasteners come out one by one. |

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

## New jobs and the diagnose -> practice flows (4662df2, 92fcd1e)

What was added in `bench.html`:

- **Rear brake pads** (5 steps). Symptom "Squeal or grinding when braking" -> rear brakes -> Practice. The job warns that the rear caliper piston screws back in (parking brake inside the caliper), so a C-clamp alone can damage it. No part number: I did not open a page that lists the 2018 2.0 rear pads, so the job says "confirm by VIN".
- **12 V battery** (7 steps). Symptom "Clicks but won't crank" -> battery -> Practice. Negative off first, positive last on refit. No battery group size: fitment lists I found disagree (47/H5 vs 48/H6), so the job says to match the old battery's label.
- **Air filter**: now lists Hyundai 28113-F2000, worded as "fits 2016-2023 Elantra per the hyundaipartsdeal.com page opened 2026-11-26". That page does not show the 2018 2.0 fit itself, so the job also says confirm by VIN. Source URL is in a comment next to the job.
- No torque values anywhere. Steps say "torque to the service manual value".
- Bug fixed: causes inside a symptom card were not sorted most-likely first.

Bug found in the screenshots and fixed (92fcd1e): on the phone, rear-brake step 4 showed the **front** of the car with the rear brake cut off at the edge. Cause: that step also glows the brake fluid reservoir (front of the engine bay), and the camera tried to frame both ends of the car. Fix: a step can name what the camera frames (`cam`), and the camera distance is now fitted to the parts' bounding sphere inside the narrower view angle. Before: `flow2/phone-rearbrakes-4-job-mid.png` was overwritten by the after shot; the after shots show both rear brakes centred on phone and desktop.

Flow results, copied word for word from `flow2-rearbrakes-desk-fix.log`, `flow2-rearbrakes-phone-fix.log` (both after the camera fix) and `flow2-battery.log`, screenshots in `flow2/` (`<screen>-<job>-1-diagnose ... 6-done.png`):

```
PASS desktop rearbrakes: symptom card shows "Squeal or grinding when braking"
PASS desktop rearbrakes: suspect parts glow
PASS desktop rearbrakes: part picked in 3D
PASS desktop rearbrakes: practice button on symptom card
PASS desktop rearbrakes: job opens
PASS desktop rearbrakes: job runs to Finish (5 steps)
PASS desktop rearbrakes: parts back after Finish
PASS desktop rearbrakes: no sideways scroll
PASS desktop rearbrakes: no page errors
PASS phone rearbrakes: symptom card shows "Squeal or grinding when braking"
PASS phone rearbrakes: suspect parts glow
PASS phone rearbrakes: part picked in 3D
PASS phone rearbrakes: practice button on symptom card
PASS phone rearbrakes: job opens
PASS phone rearbrakes: job runs to Finish (5 steps)
PASS phone rearbrakes: parts back after Finish
PASS phone rearbrakes: no sideways scroll
PASS phone rearbrakes: no page errors
PASS desktop battery: symptom card shows "Clicks but won't crank"
PASS desktop battery: suspect parts glow
PASS desktop battery: part picked in 3D
PASS desktop battery: practice button on symptom card
PASS desktop battery: job opens
PASS desktop battery: job runs to Finish (7 steps)
PASS desktop battery: parts back after Finish
PASS desktop battery: no sideways scroll
PASS desktop battery: no page errors
PASS phone battery: symptom card shows "Clicks but won't crank"
PASS phone battery: suspect parts glow
PASS phone battery: part picked in 3D
PASS phone battery: practice button on symptom card
PASS phone battery: job opens
PASS phone battery: job runs to Finish (7 steps)
PASS phone battery: parts back after Finish
PASS phone battery: no sideways scroll
PASS phone battery: no page errors
```

Smoke after the camera fix: 15 PASS, 0 FAIL, exit 0 (`.shots/smoke.log`). `desktop-job.png` read: the 4-wheel tire rotation still frames the whole car.

Test note: an earlier smoke run failed on a click timeout only because a flow probe was still running at the same time (two software-WebGL browsers starve each other). Run one at a time.

## Exterior check (commit 6ce259d)

Images, all read one by one and compared with the reference photos (.refs/r01.jpg front 3/4, .refs/r05.jpg rear) and the side drawing:

- Blender (Cycles): exterior/front.png, rear.png, top.png, close_front.png, close_rear.png, plus renders/compare_front34.png, compare_side.png, compare_rear34.png (render next to photo).
- Page (three.js, desktop 1400x860): exterior/page-front.png, page-side.png, page-rear.png, page-top.png, page-front34.png, page-rear34.png.
- Before the fixes: exterior/before/ (same names).
- Engine bay and brake close-ups: flow2/desktop-battery-3-job-start.png (engine bay, battery out), flow2/desktop-rearbrakes-4-job-mid.png and phone-rearbrakes-4-job-mid.png (rear caliper and pads apart).

What changed:

1. The badge ring on the grille and the badge on the trunk lid are gone. No maker logos or badge stand-ins; the ring read as a dark donut in the middle of the grille.
2. Rear reflectors are now long thin strips low on the bumper, like .refs/r05.jpg. They were 12 x 4 cm blocks.
3. Grille frame: new chrome_frame material (page maps it to satinChrome) and the band's faces are forced to face forward (mean normal y went from -0.17 to -0.49). In the page the frame is silver (.shots/desktop-car.png, phone-car.png).

Checks: node build.mjs, syntax check of the page script, node tests/smoke.cjs: 15 PASS, 0 FAIL, EXIT 0 ("Blender body loaded (ok, 75 meshes)").

Still weak on the outside:

- The grille frame renders as a thick black ring in the Blender close-up (close_front.png). Three tries (metal 1 -> 0.55 -> 0, faces forced forward) made no visible change, so the ring is not being drawn by that material; the next try should find which mesh actually draws it. The page is fine.
- Wheel-arch liner edge is stepped (Blender and page).
- Page front 3/4: a stray far-side wiper line, and the far mirror looks like it floats.
- Rims are 5 spokes; the photo car has 10.
- Tail lamp is still thin; the real car has a big wraparound lamp and a crease in the trunk lid.
- Paint is a darker blue than the photo, and the nose reads long in the side view.
- The side compare is against a drawing, not a photo.

## Plugs, belt and air-filter flows (run one at a time, timeout 540 s)

Plugs (misfire -> Spark plugs -> Spark plugs & coils), flow2-plugs.log: 18 PASS, 0 FAIL, EXIT 0 (desktop and phone, job runs to Finish in 6 steps, no page errors).
Bug found in the phone shot: after tapping a symptom the page stayed scrolled down the list, so the symptom card opened off screen (phone-battery-1-diagnose.png from earlier shows the same). Cause: on phone the page scrolls, not the panel, so panel.scrollTop = 0 did nothing. Fix in bench.html: on narrow screens scroll the card into view. Rerun flow2-plugs-phone-fix.log: 9 PASS, 0 FAIL; flow2/phone-plugs-1-diagnose.png now opens on the misfire card.

Belt (squeal -> Drive belt -> Drive belt & water pump), flow2-belt.log: 18 PASS, 0 FAIL, EXIT 0.
Bug found in the step 4 shots (Remove: Water pump): the camera kept the previous view from the intake side, so the pump sat hidden behind the engine and radiator. Fix in bench.html: a job step can say from:'part' and the camera then looks from that part's end of the engine (direction crank -> part). Steps 4 and 5 of the belt job use from:'waterpump'. Rerun 18 PASS; flow2/desktop-belt-4-job-mid.png and phone-belt-4-job-mid.png now show the accessory end (crank pulley, tensioner, pump).

Air filter (hesitate -> Air filter -> Engine air filter), flow2-air.log: 18 PASS, 0 FAIL, EXIT 0. Step 1 frames the air box on desktop and phone (flow2/*-air-3-job-start.png). The phone diagnose shot opens on the symptom card, so the scroll fix holds. Parts line reads "Hyundai 28113-F2000 (fits 2016-2023 Elantra per the hyundaipartsdeal.com page, opened 2026-11-26; that page does not show the 2018 2.0 fit itself, so confirm by VIN)". The source URL is in the comment above the job in bench.html. No bugs found. Note: on a 3-step job the probe's "4-job-mid" shot is taken after Finish, so it shows the job list. That's a probe naming quirk, not a page bug.

Final smoke (after the phone scroll fix and the belt camera fix): smoke-final.log, 15 PASS, 0 FAIL, "All good", EXIT 0. I checked .shots/desktop-car.png and phone-car.png after it. Nothing new is broken; the floating left mirror and the dark cowl band listed above are still there.
