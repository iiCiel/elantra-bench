# Elantra Engine Bench

An interactive 3D model of Soliman's 2018 Hyundai Elantra SEL and its 2.0 L engine (Hyundai Nu MPi, code G4NH). He uses it to find which part is causing a problem and to practice a repair before doing it on the real car.

- Live copy (private, claude.ai): https://claude.ai/artifact/MKiw8p6CwqZqhsyDCAnxQ4
- Open `index.html` in a WebGL browser. The model, renderer, decoder and fonts work offline. External reference links still need internet access.
- Choose **Studio** in Whole car view to hide the panels. Drag to orbit, scroll or pinch to zoom, and try the Front, Side, Rear and Cabin buttons. Press Escape or Back to bench to return to your original camera.
- To rebuild from source, run `npm ci` once and then `npm run build` after edits. The local build and the hosted artifact are separate copies.

## What it does

- **Whole car / Engine views.** The body can be solid, see-through, or off. The hood, trunk and doors open. The engine runs in slow motion: the pistons, crank, cams, valves and timing chain move in sync with the real 1-3-4-2 firing order, and a readout shows each cylinder's stroke.
- **Close-ups.** Click any part, in 3D or in a list, and the actual piece opens big on its own: turn it, slide **Take apart** to spread it into numbered pieces, press **Cut open** to look inside, and tap a piece to read what it does. All 95 parts have one, 850 pieces in total. `?part=bearings` (plus `&v=1` for the second version, such as the rear hub) links straight to one.
- **Broken.** Press **Broken** on any part to see it failed: rust, cracks, leaks, burned or worn surfaces, wobble. The card says how it looks, what you hear and how to check it. 115 faults over 95 parts. Link: `?part=bearings&broken=1`.
- **Fix it in 3D.** Every fault has a step-by-step repair that plays on the car and on the piece: what comes off, which tool goes where, which piece is new (green), and putting it back. Link: `?part=bearings&fix=1`.
- **What you hear.** Real recordings on YouTube from other cars, picked by title, not checked by ear. Parts that fail silently say so. No made-up sounds.
- **Light on mobile data.** The hosted page keeps what it loads on the device: page and car (about 2 MB), background (11 MB) and every part opened once. Later visits download a few KB and work without internet. On mobile data the background is left out until you ask for it, or until it is already saved (browsers that report the connection type, such as Chrome on Android). **Save all** on the Parts tab keeps all 95 parts (about 34 MB). When a new version is up, only the files that changed are downloaded.
- **Find a part.** The search box takes the name of any part or piece, everyday names ("rotor", "cv joint") and typos. Each result says what it does and where it sits; tapping it opens it in 3D.
- **Parts tab.** 95 parts can be tapped in 3D or picked from a list. Each card has what the part does, its failure signs, service notes, difficulty, and part numbers where they were verified. A photo of his own engine bay has tappable dots that jump to each part.
- **Checks tab.** 32 routine checks in five rounds: every fill-up, monthly, spring and fall, yearly, and things to notice on every drive. Each one points the car at the spot, says how to look, what you should see, and what you should not see (A, B, C...). Tapping a finding says what it means, how urgent it is and what to do step by step, with links to the broken part in 3D, its repair, the practice job and the cost. Findings stay on a list until marked fixed, and each round shows when it is due again. Saved on the device only. Data: `checks.js`. Owner checks follow the 2018 owner's manual; service mileages follow Hyundai's 2018 Elantra quick reference guide.
- **Diagnose tab.** Search by part name, symptom or code. A direct link like [the wheel bearing guide](https://iiciel.github.io/elantra-bench/?issue=wheel-bearing) opens the issue and highlights the relevant parts. Other guides accept `?issue=` followed by the diagnosis ID. All 86 guides explain possible causes, confirmation, repair and estimated US costs. Each amount names the specific test or service and links to its source where applicable. Inspection prices exclude repairs. The wheel bearing guide includes front and rear service outlines, hub camera shortcuts and a comparison with tire cupping. These outlines do not replace vehicle-specific service instructions.
- **Vehicle videos.** 33 guides link to examples published by other drivers or technicians. On the hosted site, selecting a video loads the YouTube player on demand. The standalone file opens the video online. The guides and 3D views work offline. Some videos include commentary or show another make. No synthesized audio is used. Run `node tests/sounds.cjs` for the search, cost, camera and player regression checks.
- **Model-specific checks.** Search for [20-EM-001H](https://static.nhtsa.gov/odi/tsbs/2020/MC-10172140-0001.pdf) to see the center muffler welds, [20-ST-003H](https://static.nhtsa.gov/odi/tsbs/2020/MC-10179246-0001.pdf) to see the electric steering assist assembly, or [18-HA-002-1](https://static.nhtsa.gov/odi/tsbs/2018/MC-10152865-9999.pdf) for weak cabin heat. The new assemblies are schematic. Confirm bulletin applicability with the VIN and build date. Run `node tests/sounds.cjs` after the build to test the offline audio and phone controls.
- **Jobs tab.** 12 step-by-step practice repairs. Parts come off and go back on in 3D in order: oil change, spark plugs, air filter, cabin filter, tire rotation, front brakes, thermostat, belt and water pump, valve cover gasket, CVVT valve, O2 sensors, timing chain.
- **Specs tab.** Engine specs, fluids, part numbers, and a "what's due next" calculator from the odometer.
- **Explode, X-ray, Color-code.** Pull everything apart, see through the engine shells, or color the parts by system.
- **Interior:** dark upper and grey lower dash with the silver trim line, 7" screen, cluster, console, grey cloth seats.
- **Your own body model (Specs tab → Body model).** Load a .glb, .gltf, .obj or .fbx of a 2017–2018 Elantra. It is turned upright, scaled to the real 4.57 m length, set on the wheels, and replaces the generic shell; the engine and chassis stay inside. It is saved in the browser (IndexedDB) and nothing is uploaded. "Flip front and back" fixes a model that loads backwards. A loaded model's hood and doors don't open, so the Hood button switches the body to see-through instead.

## Files

| File | What it is |
|---|---|
| `bench.html` | Editable source for the UI, simulation, materials and body refinements. |
| `index.html` | Generated by `node build.mjs`. It is `bench.html` wrapped in a full HTML document. Don't edit it by hand. |
| `build.mjs` | Builds `index.html`. It also inlines `assets/elantra_body.glb` as base64 (`window.__BODY_GLB_B64`) so the page works from disk. |
| `blender/car/` | The car's outside. `measured.json` and `details.json` hold 3D lines measured from 8 photos (bundle adjusted, about 5 mm). `lines.py` names them, `skin.py` solves a smooth skin through them, `panels.py` cuts it into panels, `car.py` adds rolled edges, gaps, glass, lamps, grille, mirrors, handles and badges, `wheel.py` the 16" alloys, `export.py` writes `assets/elantra_body.glb`. |
| `checks.js` | The routine checks: what to look at, good, bad, and what to do. |
| `tools/pack_body.mjs` | Draco-compresses the body. `export.py` calls it. |
| `blender/build_body.py` | The older body builder. Still used by the packed Cycles scene below; it no longer makes the page's body, so do not run it over `assets/elantra_body.glb`. |
| `assets/elantra_body.glb` | The Blender body. `bench.html` (`loadBodyGLB`) puts it in place of the procedural shell, glass, lamps, doors, hood, trunk lid and wheels; the engine bay, floor, brakes and hinges stay, so jobs and the open/close animations still work. If it fails to load, the procedural body stays. `__bench.bodyGLB()` reports the status. |
| `renders/` | Cycles renders (front 3/4, side, rear 3/4) and `compare_*.png`: each render next to a real 2017-18 Elantra photo (Wikimedia Commons, and Soliman's own side photo). |
| `closeup.js` | The close-up viewer: materials, studio light, take apart, cut, markers. Bundled into `index.html` by the build. |
| `parts/*.js` | One detailed model per part (Draco, about 50 MB in total, each loaded only when opened). Generated: don't edit. Keep the folder next to `index.html`. |
| `blender/parts/` | The scripts that model every part. `kit.py` is the modelling kit, `p_*.py` hold the parts, `build.py` builds them. |
| `offline.js`, `sw.js` | What stays on the device. `sw.js` is generated from `tools/sw.template.js` and holds the hash of every file, so run `node build.mjs` after any change to `parts/` too. |
| `assets/scenery.js` | The forest and the road, generated by the build from the `.hdr` and `.jpg` files. Without it the car stands in the studio. |
| `tests/offline.cjs` | Counts the bytes of a first visit, later visits, no internet, mobile data and an update. |
| `faults.js` | Every fault: how it looks, sounds, how to check it, the damage and the repair steps. The step and damage language is explained at the top of `broken.js`. |
| `broken.js` | Draws the damage (paint, shape, motion, drips, smoke) and plays the repairs. |
| `find.js` | The part search: where each part is, everyday names, typo matching. |
| `pieces.js` | Names and notes of all 850 pieces, for the search. Generated by `tools/index_pieces.mjs` after a model rebuild. |
| `tools/fault_sheet.cjs` | Contact sheet of broken parts: `node tools/fault_sheet.cjs sheet.jpg bearings:0 brakesF:0:1` (part, version, fault). |
| `tests/smoke.cjs` | Headless Chromium test: no page errors, part card, diagnose, a job, engine view, phone width, plus two screenshot checks: the car's side paint brightness in the default desktop view (mean luma 45-110; it was about 62 on 2026-10-29, and the old near-black lighting read about 33) and the whole car fitting inside the phone stage between the chip row and the buttons. Saves screenshots to `.shots/` (git-ignored); `side-mask.png` marks the pixels the brightness check measured. |
| `package.json` | Pins Playwright to 1.63.0 for the smoke test, plus `npm test` and `npm run test:setup`. |
| `photos/` | Soliman's photos of the car and engine bay (2026-10-28). They are the reference for the bay layout. `06-bay-top.jpg` is the one embedded in the page. |

## Test setup

The smoke test uses this folder's own Playwright, pinned to **1.63.0** in `package.json`, because that version drives Chromium build **1243**, which is the one installed in `%LOCALAPPDATA%\ms-playwright`. A different Playwright version wants a different browser build and the test loses its browser.

- First time on a machine, or if the test prints "the browser this Playwright wants is missing": `npm install`, then `npm run test:setup` (runs `playwright install chromium`).
- Run `npm test`. On Windows with a working GPU, set `$env:BENCH_GPU="1"` in PowerShell to use Direct3D during the test. The default uses SwiftShader.
- Only bump the Playwright version on purpose, then run `npm run test:setup` right after.
- If the test prints a WARNING about a fallback browser, fix the setup before trusting the screenshots.

## How the page is built

The generated page bundles Three.js 0.160.0, its loaders, the Draco WebAssembly decoder and Latin font subsets. The source page retains a CDN import map for development. Build before testing the standalone edition.

The Studio front, rear and side cameras use the focal lengths and positions from `blender/studio.py`. Exterior shading uses AgX, an HDR panorama aligned to the Blender world, a sharp reflection layer on the paint and glass, and a separate pass for inside-facing glass. Material response and occlusion still differ from Cycles. The engine view retains its studio lights.

The detailed body is generated in Blender and loaded by `loadBodyGLB`. The viewer adds wipers, door cards, cargo trim, lighting controls and moving hinges. The body, interior and optics are visual reconstructions. The plate uses fictional display text.

In Studio, choose **Cabin** for a view between the front seats. The driver’s side photo guides the gray upholstery, seat shape and door trim. The wheel, switch panels and instrument cluster use the [2018 Elantra US brochure](https://www.auto-brochures.com/makes/Hyundai/Elantra/Hyundai_US%20Elantra_2018.pdf) as a secondary reference. Displays are illustrative. The paint is a visual match under outdoor light, with no measured color sample.

### Rebuild the car body

```
pip install bpy numpy scipy shapely triangle libigl pyfqmr embreex matplotlib robust_laplacian pypardiso
cd blender/car
python skin.py          # 1-2 min, writes .shots/car/skin.pkl
python export.py        # writes assets/elantra_body.glb and .shots/car/car.blend
cd ../.. && node build.mjs
```

Then rebuild the close-ups that use the body (next section).

### Rebuild the close-up models

```
pip install bpy numpy numba scipy scikit-image shapely manifold3d mapbox_earcut fast-simplification embreex
node tools/unpack_body.mjs                 # only for the body, doors, hood, trunk, glass and lamps
python blender/parts/build.py alternator   # no name = all parts
node tools/pack_parts.mjs alternator       # writes parts/alternator.js
node tools/part_sheet.cjs sheet.jpg alternator   # contact sheet to look at
```

Each part is a function in `blender/parts/p_*.py` that adds named pieces with a note, a material and a take-apart direction. Sizes are millimeters; the engine's timing end is at -x and the front of the car at +z. The shapes were modelled from photos, parts diagrams and the known sizes (bore, stroke, tire and rotor size). They are not Hyundai's factory CAD, so hidden details and exact dimensions can differ.

The hand tools in the repairs are `blender/parts/p_tools.py` → `parts/_tools.js`. The repairs are the general procedure for each job; every card links the matching page of the service manual for the exact sequence and specs.

### Rebuild the packed Cycles scene

Use Python with bpy 4.5.3 and NumPy, plus the Node and Playwright setup above. Run these PowerShell commands from the repository root.

```powershell
New-Item -ItemType Directory -Force .shots/still
$env:EB_BLEND = Join-Path $PWD '.shots/still/base.blend'
python blender/build_body.py -- norender noexport
node build.mjs
node tools/bench_parts.cjs .shots/still/parts
python blender/studio.py $env:EB_BLEND .shots/still/parts .shots/still/Elantra 2000 64 front
```

The final argument selects `front`, `side`, `rear` or `cabin`. The script writes a packed .blend and a PNG with the same stem. Append `--all-views` after the camera name to render all four PNGs beside the scene. The Blender scene includes the engine and cabin as static meshes. The dashboard dials, display graphics and switch legends are packed into the scene. Shaders and animation controls for the live bench remain in the HTML.

The environment uses [Ahornsteig by Greg Zaal](https://polyhaven.com/a/ahornsteig) and [Asphalt 02 by Rob Tuytel](https://polyhaven.com/a/asphalt_02), both CC0. The raised emblems use the [Hyundai mark](https://cdn.jsdelivr.net/npm/simple-icons@13/icons/hyundai.svg) as a proportions reference. Hyundai retains its trademark rights.

- **Units:** 1 unit = 100 mm. The engine sits in the `engine` group, offset +0.8 in x. The car parts sit in the `car` group, in world coordinates.
- **Directions (authoring):** +x is the passenger side, where the timing end and cylinder 1 are (the world is mirrored for display, see Body). +z is the front of the car. The front axle is at z = -1.05. The ground is at y = -3.4.
- **Data tables at the top:** `SYSTEMS`, `INFO` (the part cards), `DIAG` (symptoms), `JOBS` (steps with `out`/`in`/`focus` part ids), `SPECS`, `FLUIDS`, `SCHED`, and `SPOTS` (the dots on the bay photo).
- **`part(id, name, system, opts, build)`** registers every part. Its options:
  - `ex` is the explode vector.
  - `shell` marks a part that turns see-through in X-ray mode.
  - `body` marks a body panel that follows the Solid / See-through / Off setting.
  - `car` marks a part that belongs to the car rather than the engine.
  - `real` is a material preset; `realColor` is the real-looking color.
- **Body:** a lofted shell built from cross-sections (the tables `TOP`, `BELT`, `HW`, `GW`, `FLOOR`, `ROCK`, `CREASE`, `LOWC`). The profiles were traced from a scaled 1:25 four-view drawing of the 2017 Elantra (4569 x 1800 x 1435 mm, 2700 mm wheelbase). Lamps, grille, vents and the fuel door are drawn as outlines on "projectors" (`projector()`), which read the curved surface from one direction, so features sit on the real shell. It is a hand-built approximation of the 2017-18 shape, with raised emblems and trunk lettering.
- **Engine bay:** laid out against Soliman's top-down bay photo (`photos/06-bay-top.jpg`). The engine sits 17 cm toward the passenger side (`ENGX`); parts bolted to the body (battery, air box, radiator, reservoirs) use `fixed: true` so they stay put when the engine moves.
- **Mirrored world:** the model was authored with +x toward the passenger side, then `world.scale.x = -1` puts the driver on the left with +z forward. Canvas textures are pre-flipped in `drawTex`.
- **Rendering:** procedural studio lighting (PMREM), ACES tone mapping, soft shadows, GTAO ambient occlusion ("Quality: High/Fast" under More), and canvas-generated normal and roughness maps for paint flake, cast aluminium, rubber, fabric and so on.
- **Loader code:** `useModel(name, arrayBuffer, flip)` and `removeModel()` near the end of the script; the loaders come from `three/addons/loaders/`.
- **Test hooks:** `window.__bench` exposes state and helpers (`select`, `startJob`, `setTab`, `setView`, `setBody`, `setOpen`, `useModel`, `removeModel`, `model`) for tests.

## Verified facts (sources in the Specs tab)

- **Engine:** G4NH Nu 2.0 MPi Atkinson. 81 × 97 mm bore and stroke, 1,999 cc, 147 hp, 132 lb-ft, 12.5:1 compression, Dual CVVT, timing chain, port injection.
- **Oil:** about 4.2 US qt with the filter. His fill cap reads SAE 5W-20.
- **Part numbers:**
  - Oil filter 26300-35505
  - Drain plug washer 21513-23001
  - Spark plugs 18849-08080 (NGK SILZKR8E8G, 0.8 mm gap, 16 mm socket)
  - ATF: SP-IV (SP4-M 00232-19057)
- **Chassis (2018 SEL):** front strut suspension, rear torsion beam, four-wheel disc brakes with vented fronts, 205/55R16 tires.
- **Recall 21V301** (piston oil rings) covers 2019–2020 Elantras built from Nov 2018. His 2018 is outside it.

## Rules

- No torque values. The pages point to the factory service manual for every torque spec and sequence.
- Every part number carries "confirm by VIN". Only add a part number after finding a source for it.
- The body should look like his real 2018 Elantra SEL (AD, pre-facelift); this replaced the old "simplified sedan" rule on 2026-11-20. Include the factory emblems as requested on 2026-12-17. A bought or licensed model only comes in with Soliman's OK; don't commit a paid model to a public repo.
- Test before saying it works: run `node tests\smoke.cjs` and look at the screenshots.
- Never post the page publicly. The claude.ai artifact is private to Soliman.

## How a run works

1. Do the first unchecked box under Next. Stop when its "Done when" line is true.
2. Visual changes (lighting, paint, shading, framing): at most two screenshot-and-tune passes per change, then keep the better result, commit, and write what still looks off as a new box under Next. Body work in Blender (`blender/build_body.py`) has no pass limit: keep tuning until the compare images match the photos by eye, then list honestly what still differs. Don't retune the studio lighting; it was settled on 2026-10-29.
3. `node build.mjs`, then `node tests\smoke.cjs`. All checks must pass, including the brightness and phone-framing checks. Look at `.shots\desktop-car.png` and `.shots\phone-car.png`.
4. Commit from Windows PowerShell, tick the box, and update the notes.

## Next

Work top to bottom. Bugs before features. Each box has a "Done when" line: stop as soon as it is true, tick the box, and write anything left over as a new box below it.

- [x] Fix the ring/swirl shading glitch where the passenger A-pillar meets the cowl and windshield base (visible right of the cowl in the default car view, see `.shots/desktop-car.png`). Done when: the default desktop car view and a close-up of that corner (`window.__bench.cam(...)`) show smooth paint with no rings or swirl, and `node tests\smoke.cjs` passes.
  - Done 2026-10-30. Cause: the mirror sail (the black patch at s=7 between the cowl corner and the front door glass) twists from flat to upright, and its piano-black trim material bent the three overhead studio strip lights into rings. Not shadow acne (rings stay with a bigger shadow normalBias). Fix: `bucketFor` puts that patch in its own `sail` / `doorF?:sail` bucket with `M.sail`, a satin grained black (roughness 0.62). Lighting untouched.
- [x] Bug: now and then a headless load renders with the studio environment missing (car near black, side brightness about 5, only the key-light highlight left; background fine). Seen in about 3 of 15 loads on 2026-10-30, stays dark for the whole page, no WebGL context loss logged. The smoke test's 4 s retry doesn't help when it happens; rerunning passes. Done when: the cause is found (PMREM env from `setEnv()` coming out black?) and 5 smoke runs in a row pass.
  - Done 2026-10-30. Cause: WebGL context loss. Headless Chromium (SwiftShader) sometimes drops the page's WebGL context about 5 s after load and restores it 5-10 s later (measured: 5 of 12 loads). three.js rebuilds buffers and textures on restore, but render targets come back empty, so the PMREM studio env from `setEnv()` stayed all zeros and the car rendered near black. Real phones lose contexts too (background tabs, low memory). Fix: a `webglcontextrestored` listener on the canvas re-runs `setEnv(themeDark)` and `setupAO()`. Checked by forcing loss/restore with `WEBGL_lose_context`: env mean 0.396 before and after (0 without the fix). The smoke test now waits out any loss in progress (`__bench.gl` = lost/restored counts) and logs it. `__bench.env()` returns the env render target for checks.
- [x] Side-view paint contrast. Lighting is settled (studio base 0.36, floor 0.30); change only the paint material or add a reflection/rim light, not the studio brightness. Done when: in a low side view (camera about level with the door handles) the doors show a visible light-to-dark gradient and a clear belt-line highlight, and the smoke test's side-brightness check stays in range.
  - Done 2026-10-31. Paint only: `M.paint` metalness 0.45 -> 0.6, roughness 0.34 -> 0.24, so reflections carry more of the look. In a low side view (`__bench.cam([62,4.5,-14],[0,3.5,-14])`) the belt-line band (normals tilted 3-10 deg up, reflecting the studio side panel) now reads about 111 luma and the lower door about 36 (before: 106 and 39-45), so the door falls off from a clear shoulder highlight to deep blue at the sill. Smoke side brightness 59 (was 61.5, range 45-110). Lighting untouched.
- [x] Engine detail, pass 1: valve cover (ribs, bolt bosses, oil fill neck), intake manifold (four separate runners and plenum), ignition coils (connector and boot on each), alternator (cooling slots, pulley, rear cover). Done when: each of the four parts shows those features in the engine view at default zoom, part ids and cards are unchanged, and the smoke test passes.
  - Done 2026-10-31. Valve cover: raised centre deck, a well around each coil, cross and edge ribs, oil fill neck under the cap, 14 bolt bosses. Intake: the webs between the runners are gone (four separate runners joined only by a thin tie rib), a flange at each runner head end, stiffening hoops on the plenum, throttle-body flange. Coils: mounting ear and bolt, connector socket face and lock tab, ribbed rubber boot with a collar. Alternator: 10 cooling slots in the sloped front face, poly-V grooves on the pulley, spacer, black rear cover with vent slots, B+ stud and regulator plug, top and bottom mounting ears. Part ids, cards, the pulley radius and the belt path are unchanged. Checked in isolated close-ups and the exploded engine view; smoke 12/12.
- [x] Engine detail, pass 2 (2026-10-31): exhaust manifold and heat shield (four primaries, pressed heat-shield ribs), throttle body (bore and actuator housing), water pump and thermostat housing (pulley, housing flange, hose necks), oil filter (ribbed can, housing). Done when: same as pass 1, for these parts.

- [x] Realistic body built in Blender (2026-11-21). Model search first: no free, legal 2017-18 Elantra AD model was usable (Free3D's needs a sign-in behind a CAPTCHA and is marked Editorial Only; CGTrader has a paid 2016 model at about $75). So `blender/build_body.py` builds it from sourced dimensions and photos, exports `assets/elantra_body.glb` and loads it in the page. Comparisons: `renders/compare_front34.png`, `compare_side.png`, `compare_rear34.png`. Tuning pass 1 fixed the doors rendering as glass (`materials.clear()` reset the region ids). In the page: the right-hand wheels are mirrored nodes, so the tyres use double-sided materials.
- [x] Bug: a stray blue piece lay on the ground under the open rear door (and the mirrors were missing from the car). Done when: a screenshot with the doors open shows no blue piece on the ground and the mirrors sit on the front doors, see `.shots/rear-doors-open-after.png`.
  - Done 2026-11-21. Cause: `bake_transform()` in `build_body.py` read `matrix_world`, which is stale right after `.location` is set, so the mirror cap, glass, foot and handles were baked at the origin (the blue piece was the mirror glass). It now bakes `matrix_basis`. Also hid the leftover procedural `bayInner`, `seam` and `sticker` meshes (they poked through the fenders as a black streak and white seam lines at the hood edge); the bay is unchanged with the hood open. GLB measured 4.569 m long, 2.028 m wide with mirrors, 1.435 m high.
- [ ] 2026-12-17 comparison. Updated the subdivided panels, glazing, lamps, wheels, grille, emblems, asphalt and outdoor reflections. The follow-up used the two owner photos for front and driver-side camera matching. Reworked the hood crown, latch clearance, corner vents, rear lamp inserts, bumper pads and valance. The photo angles are estimated. Rear details still depend on a same-generation reference. Window reflections, cabin trim and lamp brightness differ from the photos.
- [ ] Body, tuning pass 2: what still doesn't match the photos. The grille is a boxy dark block (the real one is a large chrome-edged hexagon with horizontal bars). The headlights are too small with too much amber (the real ones are long and swept, with a chrome strip and a projector). The rear is a soft blob: no bumper crease, no lower diffuser, and the tail lights are flat red patches on the lid and bumper (the real ones are long wraparound units split between the quarter panel and the lid). The panel seams are jagged in the page, and the rims are too bright (the SEL alloys are gray). Done when: the three `renders/compare_*.png` match those features by eye and the smoke test passes. Progress 2026-11-21 (still open): chunkier chrome grille frame and bars, gray rims, lighter tail-light glow, GLB 4.574 x 2.028 x 1.435 m. Progress 2026-11-21 pass 3 (still open): features are now projected onto the body surface in blender/build_body.py: chrome hexagon grille with 6 bars and badge, long swept headlamps with lens, projector, chrome ring and LED strip, slanted corner vents, wraparound tail lamps split between quarter panel and lid, plate recess, rear bumper crease, black diffuser band and reflectors. Still differs: tail lamps are thin next to the photo, headlamps could sit higher into the fender, white door seam lines show in the ortho side render, the nose looks long in the side view, side compare is still a drawing. Progress 2026-11-21 pass 4 (fix-up, still open): hood streak fixed in bench.html (two leftover procedural paint panels in the body group are now hidden); door/hood/trunk shut lines get a render-only dark backing so they read dark, not white, in the Blender renders (in the page a faint light seam still shows on the front door); headlamps are taller and higher; grille frame and bars sit flush with the nose (offsets 0.002-0.004 m instead of 0.010-0.016 m); tail lamps are 0.05 m taller; side compare camera pulled back (ortho 5.3) so the rear bumper fits. Still differs: headlamp lens is a flat gray blob in the page, tail lamps still thinner than the photo, door seam still faintly light in the page, nose looks long in the side view, side compare is a drawing. Progress 2026-11-23 pass 6 (still open, compare renders re-rendered and viewed beside the photos, they do NOT match yet): headlamp now has a dark housing, a dark clear lens, two projectors with chrome rings, a chrome bezel and shelf bar and a thicker glowing DRL tube; tail lamps have a dark red lens, dark inner housing, two glowing LED bars, a trim bezel and reflectors seated in the black band. Still differs in the renders: front34 grille is a dark slatted block without the photo's chrome hexagon frame and the headlamp has no swept chrome strip; rear34 tail lamp is one flat orange-red slab, not the photo's split wraparound unit, and no crease or diffuser shows; side compare is still a drawing and the nose reads long. Older notes: grille was not a hexagon, headlights are still small, no rear bumper crease, tail lights not wraparound, lower bumper is a flat black slab, side compare uses a the-blueprints.com drawing (https://www.the-blueprints.com/blueprints/cars/hyundai/), not a photo.
  - Done 2026-11-23 (pass 5). Page bugs fixed: all 4 tyres sat stacked at the car centre (loadBodyGLB now calls gl.scene.updateMatrixWorld(true) before baking node transforms), the headlamp gray blob (lens_clear and lamp_housing now get their own clear lens and chrome reflector materials), light door/hood/trunk seams (dark offset backing in the page). build_body.py: tail lamps about 0.035 deeper (TL_LO), amber band on the headlamp housing removed (it showed as a peach streak on the fender top). Smoke 13/13.
- [ ] Body leftovers (minor): faint light highlight still on one edge of the door seams (two tries, not fully gone); headlamp inner detail is simple (DRL tube is thick, no real reflector); bright vertical line at the door gap in .shots/p5-side.png; silver swirl on the cowl / A-pillar base paint in the page (the gray dash triangles behind it are now hidden, the swirl is the body paint shading and is still there); front wheel-arch liner looks stepped; a tan slab shows under the rocker in a low side view; rear diffuser band and reflectors are blocky; nose reads long in side view; trunk-open view shows angular lamp pieces on the lid. Done when: a probe side, front and rear shot shows none of these.
- [ ] Licensed model (needs Soliman's OK, never commit it to a public repo). Options checked 2026-11-21: (1) 3D CAD Browser "Hyundai Elantra Limited 3D Model (2017)", https://www.3dcadbrowser.com/3d-model/hyundai-elantra-limited-2017 : right generation (AD, same body as the SEL), royalty-free, no per-model price (needs a "Free with uploads" or paid account), formats .max .fbx .obj .blend .c4d, 232,509 polygons, 1,050 objects, 14 materials, no UVs, license defers to site terms and forbids redistributing source files. (2) TurboSquid "Hyundai Elantra 2017" exists in search results but its page blocked my fetch, so price and license are unverified. (3) CGTrader "Hyundai Elantra 2016" at $75 is the previous generation (AD's predecessor) and editorial license, so it is not the right body. Free3D's 2017 model needs a sign-in and is editorial only.

- [ ] Bring in a phone 3D scan (Polycam or Scaniverse, GLB) of his engine bay and line it up with the model.
- [x] Keep a service log in the page (mileage, what was done, receipts) so "what's due next" uses his real history. Done 2026-11-26: Specs tab, Service log card (date, odometer, what, note/receipt; saved in this browser only). Logged services reset that item's countdown and show "last done"; overdue items say so. Smoke checks: "service log moves oil due date", "service log entry removed".
- [ ] More jobs: headlight bulb, front strut, CV axle, coolant flush. Done 2026-11-26: battery (Diagnose "Clicks but won't crank" -> Practice) and rear brake pads ("Squeal or grinding when braking" -> Practice; the rear piston screws in, source in a bench.html comment). Air filter job now lists Hyundai 28113-F2000: fits 2016-2023 Elantra per the hyundaipartsdeal.com page opened 2026-11-26 (2018 2.0 fit not shown there, so confirm by VIN). Battery size is NOT given as one number: fitment lists disagree (47/H5 vs 48/H6), so the job says to match the old battery's label.
- [ ] Merge the bolts and spokes into instanced meshes to cut draw calls (about 760 now), so phones stay smooth.
