# Deep work round 3

Round 1 scored 57, round 2 scored 60. Target is 90. Checker order: rear, side/nose, page faults, rims, engine, flows.
Each step has its own commit and proof files in this folder.

## Flows (oil, front brakes, coolant)

Run one at a time with `timeout 540 node flow.cjs` (see `flows/run.sh`). Logs and step shots for each device are in `flows/`.

| Job | Symptom -> part -> job | Result | Log |
|---|---|---|---|
| Oil change | leak -> drainplug -> oil | 18/18 PASS, exit 0 | flows/flow-oil.log |
| Front brakes | brakenoise -> brakesF -> brakes | 18/18 PASS, exit 0 | flows/flow-brakes.log |
| Thermostat (coolant) | cold -> thermostat -> thermo | 18/18 PASS, exit 0 | flows/flow-thermo.log |

Each run checks desktop and phone (9 each): diagnose card, practice button, job start, mid step, last step, Finish,
parts back after Finish, no sideways scroll on phone, no page errors. Step shots: flows/desktop-<job>-1..6.png and
flows/phone-<job>-1..6.png. Looked at: desktop-brakes-4-job-mid.png (caliper and rotor in view) and
desktop-thermo-4-job-mid.png (thermostat housing in view at step 4 of 5).
(run.sh printed exit 1 at the end only because its last `grep FAIL` found nothing.)

## Rims (commit 2f6c608)
Gunmetal, hub about 35% of the rim, 10 split spokes, widened blades. Proof: rims/rim_vs_r07.png (real r07, page before, page after, Blender after).
Weak: page blades still read rounded and tapered, not flat faceted V blades.

## Engine before/after (commit 340ae59)
engine/ba-{tc,intake,exh,top}.png (shell mode) and ba-full-{intake,top,exh}.png. Before = index.html from before aeaab83.
Valve cover humps and ribs, bevels, timing cover bosses, coil grip bands, shaped runners.
Weak: coils hidden under the engine cover in the full view.

## Front and mirror (round 3c, this commit)
Headlamp outline thinned: J strip tube 0.0045 -> 0.0026, DRL 0.0032 -> 0.0022, rings 0.0035 -> 0.0022, top chrome shelf removed.
Mirror head moved in and down toward the door (0.15/0.045 -> 0.125/0.03), arm made bigger so the head sits on it.
Proof: front/page_front34.png (before), front/page_front34_after.png, front/page_front_straight.png,
mirror/far_front.png, far_rear.png, far_top.png, near_front.png. far_front shows the black sail on the door and the arm into the blue cap: attached, not floating.
Blender close-ups: r3a/close_front.png, close_rear.png, close_mirror.png, close_wheel.png.
Nose: ortho measure 0.880 m vs spec 0.880, no change made.
Smoke after rebuild: 15/15 PASS (smoke-5.log).

## Flows
Thermostat (coolant) re-checked: flows/flow-thermo.log 18/18 PASS, exit 0. Phone canvas 18.2 s, body ready 22.2 s.

## Weak list (honest)
- Rim blades rounded and tapered in the page, not flat faceted V blades.
- Mirror arm renders black (joined with the trim sail), real one is body colour.
- Blender front close-up: grille surround renders as a thick black ring, not slim chrome (page shows silver).
- Rear: trunk-lid crease is faint; lower bumper is one black strip, no real diffuser shape.
- Bright gray patch on windshield/cabin in front page view; blurry band inside grille; no wipers; faint cabin line; cowl band.
- White squares on the Blender wheel render.
- Front 3/4 page vs photo r01 side-by-side not made yet (script killed).
