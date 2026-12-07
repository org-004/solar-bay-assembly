# v42: v41 with the levers of 222 and 240 that pay, registered with its twin (task 248)

Base: v41 `rover_cell_v13` / `rover_cell_v13_m8` (3bb4d61). Mix = (cycle_s at 8 + cycle_s at 9) / 17.
Registered: **v42 `rover_cell_v14`** and its twin `rover_cell_v14_m8` (chosen):
**43.86 s a module at seed 1 (−2.70 against 46.57)** and **43.84 at seed 2 (−2.79 against 46.62)**.

## R1: the levers priced on v41, and which are carried

A lever is carried if it gained at least 0.3 s a module on v41 alone at both seeds.

| lever (task, field) | seed 1 mix (Δ) | seed 2 mix (Δ) | source | carried |
|---|---|---|---|---|
| `move_time_optimal` (240, arm field; KR 210 0.87, KR 20 0.86, KR 10 0.89) | 44.71 (−1.86) | 44.72 (−1.90) | `docs/rover-cell-topp-plan/` | **yes** |
| `ways_when_clear` (222, layout field) | 45.38 (−1.18) with both 222 fields | 45.34 (−1.29) with both | `docs/rover-cell-transfer-rules/`; 234: the gain is `ways_when_clear`'s | **yes** |
| `first_rail_early` (222, layout field) | 0.00 on v41 (234) | not priced alone | 234; 222's README: no v41 critical chain passes through a first-rail-early wait | no |
| `moves_against_motion` (230) | bay 0 only: −0.75 s at 9, −0.50 s at 8, about −0.07 s a module | not priced | `docs/rover-cell-moves-against-motion/`; the field is not on main | no |

## R2: every plan (three bays, seeds 1 and 2)

| layouts | seed | cycle_s at 9 | cycle_s at 8 | mix | Δ against v41 |
|---|---:|---:|---:|---:|---:|
| v41 (`rover_cell_v13`, `_m8`) | 1 | 414.51 | 377.11 | 46.57 | |
| v41 | 2 | 414.75 | 377.86 | 46.62 | |
| 222's both fields alone (run 222-r2) | 1 / 2 | 404.96 / 404.32 | 366.55 / 366.39 | 45.38 / 45.34 | −1.18 / −1.29 |
| 240's `move_time_optimal` alone (run 240) | 1 / 2 | 398.28 / 398.22 | 361.74 / 362.10 | 44.71 / 44.72 | −1.86 / −1.90 |
| **both carried levers** (`ways_when_clear` + `move_time_optimal`), this run | 1 | 390.81 | 354.86 | **43.86** | **−2.70** |
| both carried levers, this run | 2 | 390.09 | 355.12 | **43.84** | **−2.79** |
| **v42 `rover_cell_v14`**: both + R4's nest stand-off, this run | 1 | 390.81 | 354.86 | **43.86** | **−2.70** |
| v42 `rover_cell_v14`, this run | 2 | 390.09 | 355.12 | **43.84** | **−2.79** |

The combination beats each lever alone at both seeds (−0.85 / −0.88 a module better than 240's
alone), so no subset was planned. Both levers add almost fully: −1.86 and −1.18 alone, −2.70 together
at seed 1. Every plan is `complete: true` with no `fault:` line. R4's stand-off leaves every
planned figure unchanged: cycle_s, one_bay_s and every planned phase are equal with and without
it. The only differences are 0.01 s in the model's module phase at 8 and 0.01 s in the summed waits. Summaries: `plans/` (`nonest_*` without R4; the
rest are the registered layout's).

## R4: the nest approach of step 20, 1 mm wider

v41's one infeasible step in physics is step 20 at both types: pin_arm_a takes a pin magazine with
its tool nose 0.049984 m from its nest, against 0.050. The plan's pick point sits exactly 0.050 m
above the nest's top, and the servo lags at the bottom of the approach. Reading: "an approach 1 mm
wider" is the stand-off between the tool and the nest at the pick. So pin_arm_a's magazine pick
point (`stocks` `pins`, `pick_pos` z) goes from 0.570 to 0.571 m, 0.051 m above the nest. No station
moves.

| | v41 | v42, 9 modules | v42, 8 modules |
|---|---|---|---|
| step 20 clearance in physics | 0.049984 m (fails) | **0.050983 m** | **0.050983 m** |
| infeasible steps | 1 of 177 / 1 of 160 | **0 of 177** | **0 of 160** |
| `physics_share` | 0.8036 / 0.8342 | **0.8082** | **0.8400** |
| mix cost | | +0.00 s a module (both seeds) | |

Carried: physics counts 0 infeasible steps and the mix does not move. Run 240 had measured step 20
at 0.049982 m with `move_time_optimal` alone, so the clearance comes from the stand-off and not
from the re-timing. The next tightest physics clearances are the two other pin nests, still at the
planned 0.050: pin_arm_b step 35 **0.050014 m** and pin_arm_c step 60 0.050027 m, both counted.
Records: `rover_cell/physics/rover_cell_v14.json` and `rover_cell/physics/rover_cell_v14_m8.json`; their text: `physics_rover_cell_v14.txt`, `physics_rover_cell_v14_m8.txt`.

## R3, R5: the registered version

`score_layout` with no name prints `rover_cell_v14`: every gate passes at both types.

| gate | 9 modules | 8 modules | limit |
|---|---|---|---|
| check rows failed | 0 of 1,056 | 0 of 983 | 0 |
| least clearance | 0.0500 m (pin_arm_b nose to its nest, step 35) | 0.0500 m | ≥ 0.050 |
| least work clearance | 0.0187 m | 0.0187 m | ≥ 0.015 |
| mass in transit | 6,693 kg | 6,693 kg | ≤ 13,608 |
| motor torque, worst | 0.8900 pin_arm_b j2 | 0.8900 pin_arm_b j2 | 0.90 (KR 20) |

Torque by model (inverse dynamics over every segment of every bay, the gate's own figures):

| model | arm: 9 / 8 modules | gate |
|---|---|---|
| KR 210 | module_arm_a 0.8699 / 0.8699, module_arm 0.8691 / 0.8691 | 0.88 |
| KR 20 | pin_arm_b **0.8900** / 0.8900, pin_arm_a 0.8899 / 0.8899, pin_arm_c 0.8898 / 0.8898 | 0.90 |
| KR 10 | bolt_arm 0.8879 / 0.8879 | 0.93 |

Seed 2's plans pass the same gate, with the same worst figures (`torque_steps` over every bay).
In physics (bay 0, real limits, nothing clipped) the largest motor ratio is pin_arm_b j1 0.9810,
module_arm j1 0.9709 and bolt_arm j2 0.9244.

| figure | v41 | v42 |
|---|---|---|
| mix, seed 1 / seed 2 | 46.57 / 46.62 | **43.86 / 43.84** |
| seconds a module at 9 / at 8 (worse) | 46.06 / 47.14 | 43.42 / **44.36** |
| changeover 9 → 8 (mixed run 9,9,9,8,8,8,9) | −4.58 s | **−2.40 s** (350.57 − 352.97) |
| changeover 8 → 9 | −1.63 s | **−1.63 s** (385.26 − 386.88) |
| `s_per_module_six` | | 43.70 |
| `assumed_s` (critical, all assumed) at 9 / 8 | 201.82 / 177.08 s | **194.92 / 173.13 s** |
| `physics_share` at 9 / 8 | 0.8036 / 0.8342 | **0.8082 / 0.8400** |
| bound (unchanged files' terms) at 9 / 8 | 171.66 / 162.28 s | 171.66 / 162.28 s |

Tightest margins of the plans (seed 1; seed 2 alike):

| margin | 9 modules | 8 modules | limit |
|---|---|---|---|
| clearance | 0.0500 m | 0.0500 m | 0.050 |
| work clearance | 0.0187 m | 0.0187 m | 0.015 |
| torque per model | KR 210 0.8699, KR 20 0.8900, KR 10 0.8879 | the same | 0.88 / 0.90 / 0.93 |
| arm to arm | 0.0546 m | 0.0534 m (seed 2: 0.0546) | 0.050 |
| arm going back to wait under a moving way (`ways_least`) | 0.0535 m (pin_arm_a nose, bay 1 transfer) | 0.0535 m | 0.050 |
| joint margin | 6.00° | 6.00° | 5.0° |

## A scorecard fix the registration needed

`score_layout` stopped on both plans: "the critical path of bay 0 stops at 395.237364 s" (at 8, at
267.28 s). Under `ways_when_clear` a transfer or bay_out starts while an arm is still on its "back
to wait" move, so no activity ends at that instant. The process walk (`layout/scorecard_process.cc`)
now handles that case: where a rover way starts and nothing ends, it steps to the "back to wait"
move running then that ends last. The planner's own chain (`layout/layout_critical.cc`) already
does this. It changes no existing card, because the branch runs only where the walk used to fail.
Test: `CriticalPath.WalksAWayStartedWhileAnArmGoesBackToWait`
(`layout/scorecard_process_test.cc`). The planner is not changed and no field is added.

## Reproduce

```
python3 -I docs/rover-cell-v42/make_v14.py            # rover_cell_v14 (nonest: without R4)
python3 -I rover_cell/bay_count/make_m8.py rover_cell_v14
cd bazel-bin/layout/plan_layout.runfiles/_main
LAYOUT_DIR=<repo>/rover_cell/layouts ../../plan_layout rover_cell_v14 --seed 1 --threads 4 --summary --out P.json
../../plan_layout rover_cell_v14 --bays 9,9,9,8,8,8,9 --seed 1 --threads 4 --summary --out MIX.json
bazel run //physics:run_physics -- rover_cell_v14 --bay 0 --write
```

A three-bay plan took 612-981 s on 4 cores, one at a time; the mixed run of seven bays took 1,483 s.
Physics on bay 0 took about 7 min for each type.
