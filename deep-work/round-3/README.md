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
