# A stage's first rail during the transfer, and the transfer once the pin arms are clear (run 222)

Two opt-in layout fields (absent or false: every plan as before), planned, verified and walked
by the critical chain (`layout/layout_ways.h`). Priced by 222-r1 on v39 and by 222-r2 on v41
(`rover_cell_v13` at 9 modules, `rover_cell_v13_m8` at 8), the chosen version when it landed.
The candidates `rover_cell/layouts/rover_cell_v13_r12.json` and `rover_cell_v13_m8_r12.json`
(both fields; `make_candidates.py`) are not registered.

| Field | What it does |
|---|---|
| `first_rail_early` | Each stage's first rail take may start with the transfer to its stage (the first stage's: with the tube_in, from its start); the arm holds the rail through the rest of the way and sets it once the stage opens. Planner: arm and rail `clearance_m + plan_pad_m` from the tube, its parts and the rover where they are; verifier: `clearance_m`. |
| `ways_when_clear` | A transfer, and the bay_out, start once every arm still on a "back to wait" step is clear of the bay and the rover (and, out, of the next tube coming in) by `clearance_m + plan_pad_m` through the way, rather than once it is home; every arm is home by the bay_out's end. |

## Price on v41 (run 222-r2; s; mix = (cycle_s at 8 + cycle_s at 9) / 17)

v41's seed-1 plans are `rover_cell/plans/`'s; the candidates' are this run's. The torque gate
is `torque.sh` (`//layout:torque_steps`, worst ratio of every joint of every arm over every bay
as the gate reads it), with task 227's limits (KR 210 0.88, KR 20 0.90, KR 10 0.93); it
reproduces v41's cards (pin_arm_b 0.8900 at both types).

| layouts | seed | cycle_s at 9 | cycle_s at 8 | mix s/module | change s/module | bay 0 stages at 9 (s) | bay 0 stages at 8 (s) | verifier 9 and 8 | motor_torque_ratio 9 / 8 |
|---|---:|---:|---:|---:|---:|---|---|---|---|
| v41 (rover_cell_v13, _m8) | 1 | 414.51 | 377.11 | 46.57 | | 149.84 / 114.04 / 127.58 | 149.11 / 118.03 / 90.53 | complete, no fault | 0.8900 pin_arm_b (pass) / 0.8900 pin_arm_b (pass) |
| both (rover_cell_v13_r12, _m8_r12) | 1 | 404.96 | 366.55 | 45.38 | -1.18 | 140.99 / 113.09 / 124.16 | 140.26 / 113.33 / 87.43 | complete, no fault | 0.8900 pin_arm_b (pass) / 0.8900 pin_arm_b (pass) |
| v41 (task 227's seed 2, not replanned here) | 2 | 414.75 | 377.86 | 46.62 | | | | | |
| both | 2 | 404.32 | 366.39 | 45.34 | -1.29 | 141.64 / 113.35 / 126.25 | 140.49 / 113.60 / 87.82 | complete, no fault | 0.8900 pin_arm_b (pass) / 0.8900 pin_arm_b (pass) |

- At 9 -9.55 s a bay, at 8 -10.56; -1.18 s a module at seed 1 (2.5 %), -1.29 at seed 2, against -2.40 on v40 and -2.41 on
  v39: run 221 already takes rails 4 and 7 a stage early on v41, and no critical chain of the
  v41 plan passes through a first-rail-early wait (`layout_ways_test`, `Chain`); the chains
  name the clear ways (each stage 2 waits on pin_arm_a's way back, each bay_out 1.37 s).
- Stages open with rails 0, 5 and 8; bay 0's stage 1 shrinks 8.85 s at 9 and at 8.
- Tightest margins, both plans: least clearance 0.0500 m against `clearance_m` 0.050 (as v41's
  own); torque 0.8900 (pin_arm_b j2) against 0.90; an arm going back to wait under the moving
  bay 0.0536 m at seed 1, 0.0537 at seed 2 (pin_arm_a's tool nose, bay 2's transfer) against 0.050; the held rail 0.6953 m;
  least joint margin 6.00 degrees against 5.0.
- A v41 planner peaks at 3.0 GB: two side by side with anything else were killed for memory
  three times on this 6,450 MiB slot; one at a time, 705-1,127 s a plan on 2 cores.

## On v40 with its own motors (run 222-r2, before task 227 landed)

| layouts | seed | cycle_s at 9 | cycle_s at 8 | mix s/module | change s/module | motor_torque_ratio 9 / 8 (limits of task 228) |
|---|---:|---:|---:|---:|---:|---|
| v40 (rover_cell_v12, _m8) | 1 | 468.32 | 416.55 | 52.05 | | 0.9000 module_arm_a / 0.8999 (pass, 0.92) |
| both | 1 | 449.10 | 394.99 | 49.65 | -2.40 | 0.9000 module_arm_a / 0.8999 (pass, 0.92) |

Both verified complete. Task 227's motors fail v40 itself (KR 210 up to 1.30), so this is history.

## On v39 (run 222-r1)

| layouts | seed | cycle_s at 9 | cycle_s at 8 | mix s/module | gain s/module | bay 0 stages at 9 (s) | bay 0 stages at 8 (s) |
|---|---:|---:|---:|---:|---:|---|---|
| v39 (rover_cell_v11, _m8) | 1 | 451.72 | 406.10 | 50.46 | | 146.20 / 137.35 / 152.00 | 148.48 / 137.58 / 100.31 |
| v39 (rover_cell_v11, _m8) | 2 | 447.05 | 404.92 | 50.12 | | 145.97 / 137.02 / 150.97 | 148.17 / 136.83 / 99.82 |
| first_rail_early | 1 | 438.11 | 392.48 | 48.86 | 1.60 | 140.36 / 131.51 / 146.16 | 142.65 / 131.74 / 94.47 |
| first_rail_early | 2 | 433.43 | 391.22 | 48.51 | 1.61 | 140.13 / 131.19 / 145.13 | 142.34 / 130.99 / 93.99 |
| ways_when_clear | 1 | 445.95 | 398.15 | 49.65 | 0.81 | 144.42 / 135.75 / 149.77 | 146.15 / 135.31 / 96.96 |
| ways_when_clear | 2 | 439.92 | 396.97 | 49.23 | 0.89 | 144.41 / 134.32 / 148.50 | 145.83 / 134.13 / 97.00 |
| both | 1 | 432.33 | 384.53 | 48.05 | 2.41 | 138.59 / 129.92 / 143.93 | 140.32 / 129.47 / 91.13 |
| both | 2 | 426.30 | 383.36 | 47.63 | 2.49 | 138.57 / 128.49 / 142.67 | 139.99 / 128.29 / 91.16 |

A stage spans from the clamp's or its transfer's end to the next transfer's or the bay_out's
start. Every plan verified complete with no fault (both at seed 1 re-planned with the final
verifier; its first run's verifier refused the to_wait moves during the next bay's tube_in, a
verifier fault fixed before every other plan). v39's seed 2 re-planned here reproduces 447.05
and 404.92 (mix 50.12).

- `first_rail_early` takes exactly the first rail take (5.84 s) off each stage: every bay-0
  stage shrinks by 5.84 s at both types and seeds; the rest of the plan does not move.
- `ways_when_clear` starts each transfer, and the bay_out, at the pin arm's retreat end or soon
  after: the arm's way back runs under the moving bay at 53.0-53.4 mm (the planner's 53 mm).
- Both add: 2.41 and 2.49 s a module, 4.0-4.3 % of the mix.
- No move of either KR 210 changes its time (every move, leg and work of `module_arm` and
  `module_arm_a`, seed 1, both types, equal to v39's within 2e-5 s): the take is the same
  moves earlier, and the rail is held only while the arm stands.

## Tightest clearance through a way on v39 (R6; `ways_least` of the verifier)

| plan | held rail (module_arm) | arm off its wait pose holding nothing |
|---|---|---|
| first_rail_early, 9 and 8, seeds 1, 2 | 1.3003 m (carriage to rover body, bay 0's clamp) | 0.6091 m (module_arm on its way to the take) |
| ways_when_clear 9 s1 / s2 | none | 0.0530 m (bay 1 bay_out) / 0.0533 m (bay 2 bay_out), pin arm tool nose to a module flange |
| ways_when_clear 8 s1 / s2 | none | 0.0531 m (bay 0 transfer) / 0.0534 m (bay 2 bay_out) |
| both 9 s1 / s2 | 1.3003 m | 0.0530 m (bay 1 transfer) / 0.0533 m (bay 1 bay_out) |
| both 8 s1 / s2 | 1.3003 m | 0.0531 m (bay 0 transfer) / 0.0534 m (bay 1 bay_out) |

## Reproduce

```
python3 -B docs/rover-cell-transfer-rules/make_candidates.py /tmp/cand [rover_cell_v13]
cp rover_cell/layouts/*.json /tmp/cand/                  # the planner looks for the base too
bazel build --config=agent //layout:plan_layout //layout:torque_steps
cd bazel-bin/layout/plan_layout.runfiles/_main
LAYOUT_DIR=/tmp/cand taskset -c 0,1 ../../plan_layout rover_cell_v13_r12 --seed 1 --threads 2 \
    --summary --out /tmp/plans/rover_cell_v13_r12_s1.json    # each of _r1 _r2 _r12, _m8_*; one at a time
cd -; docs/rover-cell-transfer-rules/torque.sh /tmp/cand /tmp/plans rover_cell_v13_r12_s1 ...
python3 -B docs/rover-cell-transfer-rules/table.py /tmp/plans [rover_cell_v13]   # v41's plans as rover_cell_v13[_m8]_s1.json
```

A v39 plan takes 6-13 min on 2 cores, two side by side; a v41 plan 12-19 min, one at a time.
The plan of both fields on v41 at 9, seed 1, is `layout/testdata/rover_cell_v13_r12.json`
(`layout/layout_ways_test.cc`).
