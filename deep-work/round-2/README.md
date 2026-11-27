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
