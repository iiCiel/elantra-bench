# Deep work round 2

Round 1 scored 57/100. Target is 90. Each step below gets its own commit and its own proof files in `proof/`.

## Step 1: greenhouse, rear deck, tail lamps, arch liners (Blender body)

What changed in `blender/build_body.py`:
- Greenhouse: new GW width table and cabin ring with a tumblehome, so the roof is no longer a bubble. Rear glass now runs down to z -33.0 and the trunk lid starts at -33.2, so the C-pillar flows into a short deck like r08.
- Hood back edge moved to 100 mm from the windshield (HOOD_B -1.75).
- Tail lamps wrap round the rear corner onto the quarter panel (new `proj_wrap` projector). Lamp is about 2x taller than round 1: blunt 6 cm inner end, about 14 cm at the corner.
- Arch liners: the stepped boolean walls are deleted and replaced with a smooth 96-step liner plus a rolled lip, on all four arches.
- Mirror: new sail on the door plus a short arm into the cap (no floating foot).
- A black "lower" row had crept forward round the rear quarters after the deck moved; the threshold is now -35.9 so only the very back bumper edge is black.
- Page `bench.html` ZB synced: TRUNK_F -33.4, BL_BOT -33.19 (stretched), so the trunk hinge sits at the new lid front.

Checked:
- Blender renders: `proof/step1-compare_rear34.png`, `step1-compare_side.png`, `step1-compare_front34.png`, plus `r2a/` and `r2b/` (rear, top, close_front, close_rear).
- Page: `proof/step1-desktop-car.png`, `proof/step1-phone-car.png`.
- Smoke 15/15 (PASS lines in the commit run, see below).

Smoke output:
```
PASS starts on the whole car
PASS has 80+ parts
PASS Blender body loaded (ok, 75 meshes)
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
```

Still weak after step 1:
- Rear face is still a tall plain slab; the photo has a clear bumper crease and a black diffuser at the bottom.
- Page: grey cowl band across the hood back is still there (step 2).
- Grille frame is still a black ring in Blender close_front (step 2).
- Rims are 5-spoke (step 3).

## Step 2: cowl band, mirror, grille ring

Done:
- Cowl: new matte `cowl_black` material in Blender and `cowlBlack` in the page; the hood now runs back to 60 mm from the glass, so the band reads as a thin black strip instead of a wide grey one (`proof/step2-desktop-car.png`).
- A-pillar light streak: it was the dashboard trim rings (satin chrome) showing through the glass. The dash now uses a darker `dashTrim` metal, the streak is gone in the page shot.
- Mirror: checked in Blender close-up (`proof/step2-close-mirror.png`); the cap sits on an arm and sail at the front corner of the door window, not floating.
- Page grille frame is silver (`proof/step2-desktop-car.png`).

Not fixed (stopped after 4 tries, moving on):
- Blender close-up grille frame still renders as a black ring (`proof/step2-close-front-blender.png`). A ray cast confirms the ring is the `chrome_frame` material with normals facing the camera, so it is a lighting/occlusion issue in the Blender scene only. Tried: metal 0, satin chrome, recalculated normals, flat shading. The page (what Soliman uses) is fine.
- New tool: `tools/pick.cjs` ray-casts the page at screen points and prints mesh name and colour.

Smoke output:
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
```

## Step 3: 16-inch split 5-spoke (10-spoke) rims

Done (blender/build_body.py `spoke()` and `build_wheel()`):
- 5 split pairs = 10 blades. Each blade is a 7-section sweep from hub to lip: tapers wider toward the rim, gap inside the pair opens toward the rim, a small turbine sweep, a raised centre facet and a dished face.
- Bigger rim with a thinner lip (bead seat r 0.203 m, 16 in), wider hub carrying 5 acorn lug nuts on the 114.3 mm lug circle, plain centre cap with a thin ring (no logo).
- Tyre: rounder sidewall bulge (half width 109 mm at mid sidewall, was 104), 96 segments.
- Proof: `proof/step3-wheel-vs-r07.png` (render left, r07 photo right), `proof/step3-close-wheel.png`, page `proof/step3-page-wheel.png` and `proof/step3-desktop-car.png`.

Still weak:
- Real rim is dark gunmetal in r07; ours is silver (page uses the wheel part's own material).
- Photo blades are flatter and reach closer to the cap; ours have a bigger hub disc.

Smoke output:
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
```
