# The arms' motors from KUKA's data, then runs 216, 218 and 221's levers on the corrected v40 (task 227)

Base: v40 `rover_cell_v12` / `rover_cell_v12_m8` (main 8750217): mix (cycle_s at 8 + cycle_s at 9) / 17
**52.05 s a module** at seed 1 (468.32 / 416.55 s), 51.49 at seed 2 (461.85 / 413.54 s).
Registered: **v41 `rover_cell_v13`** and its twin `rover_cell_v13_m8` (chosen).

| step | 9 modules s1 / s2 (s) | 8 modules s1 / s2 (s) | mix s1 / s2 (s a module) | against v40 / v40c |
|---|---|---|---|---|
| v40 (old motors) | 468.32 / 461.85 | 416.55 / 413.54 | 52.05 / 51.49 | - |
| **v40c**: v40 re-timed on the new motors (the correction) | 455.38 / 453.13 | 418.51 / 414.86 | **51.41 / 51.06** | -0.64 / -0.43 |
| **v41** `rover_cell_v13`: v40c + ms + c + pt16 (registered) | 414.51 / 414.75 | 377.11 / 377.86 | **46.57 / 46.62** | -4.85 / -4.43 against v40c |

## R1: the motors

`models/arm.xml` (KR 210 R2700-2), `models/kr20_r1810_2.xml`, `models/kr10_r1100_2.xml` carry the
task's table: armature (reflected rotor and drive-train inertia, kg m^2) and torque limits
(`forcerange`, N m), each the lower of the URDF effort and KUKA's gear torque. Sources: tasks 229
and 231 (KUKA KR C4 controller backups, `$robcor.dat` `$DYN_DAT[31..36]` and `[37..42]`); the KR 20
is the KR 16 family's upper end scaled by payload moment 1.407.

**Servo rule.** kp and joint damping scale with the joint's inertia at the zero pose (links, tool
and armature: MuJoCo's `dof_M0`) from main's armature to the new one, so each servo's bandwidth
sqrt(kp / M0) and its passive damping per unit inertia hold; `dampratio="1"` keeps kv critical at
the new inertia. Ratios M0 new / old: KR 210 1.33 / 1.25 / 1.78 / 2.38 / 2.87 / 3.73 (j1-j6),
KR 20 0.85 / 0.94 / 0.78 / 0.89 / 0.68 / 0.86, KR 10 0.79 / 0.85 / 0.75 / 0.82 / 0.75 / 0.93.

**Gate limits re-measured** with task 228's method (`docs/rover-cell-r1/run228/offset.py
--all-arms`, every servo's forcerange x4, v40's bay 0 at both types, records here
`lifted_new_*.json`, inverse dynamics `torque_steps_new_*.jsonl`):

| model | excess, limit (228, old motors) | excess, limit (new motors) | where | move_torque_limit v40 -> v40c, v41 |
|---|---|---|---|---|
| KR 210 | +0.0783, 0.92 | **+0.1184, 0.88** | module_arm_a j4, step 129 (m8) | 0.90 -> 0.87 |
| KR 20 | +0.1029, 0.89 | **+0.0912, 0.90** | pin_arm_b j2, step 32 | 0.86 -> 0.89 |
| KR 10 | +0.0914, 0.90 | **+0.0655, 0.93** | bolt_arm j1, step 178 | 0.85 -> 0.92 |

The KR 210's largest excess at 9 (+0.1028, module_arm j1 step 59) is on a step whose inverse
dynamics is 1.30: v40's plan is too fast for the KR 210 on KUKA's armature. 228's method takes
every step, so it is counted.

**Tracking** (worst joint tracking error per model, v40's bay 0 at 9, physics):

| model | before (main's motors, committed record) | after, real limits | after, servos lifted x4 |
|---|---|---|---|
| KR 210 | 2.378 mrad (module_arm_a step 144) | 32 module_arm_a steps clip (v40 too fast, up to 412 mrad); unclipped steps 0.206 | 0.648 mrad |
| KR 20 | 0.1533 mrad (pin_arm_b step 135) | 0.1365 (pin_arm_a step 151) | 0.1365 |
| KR 10 | 0.0922 mrad (bolt_arm step 178) | 0.0527 (bolt_arm step 178) | 0.0527 |

On v41's own plan (real limits, `physics_rover_cell_v13.txt`): module_arm_a 0.6816, module_arm
0.0447, pin arms 0.1247-0.2707, bolt_arm 0.0815 mrad; no step clipped. `tracking.py` reads them.

## R2: the correction (v40c)

v40c = v40 with each model's `move_torque_limit` one hundredth under its new limit, nothing else.
Bay 0 motion seconds against v40 (`motion.py`, seed 1, `motion_bay0_9.txt`, `_8.txt`):

| arm (model) | moves at 9 / 8 | legs at 9 / 8 |
|---|---|---|
| module_arm_a (KR 210) | +11.06 / +11.17 s | +1.19 / +1.05 s |
| module_arm (KR 210) | +1.52 / +1.84 | +0.49 / +0.44 |
| pin_arm_a (KR 20) | -1.44 / -1.98 | -2.59 / -2.63 |
| pin_arm_b (KR 20) | -1.34 / -1.28 | -2.47 / -1.89 |
| bolt_arm (KR 10) | -0.18 / -0.00 | -2.55 / -2.29 |

The KR 210s' moves grew (armature 1.3-3.7x at the zero pose, limit 0.90 -> 0.87); the small arms'
shrank (armature 2-3x lower, limits 0.86 / 0.85 -> 0.89 / 0.92). At 9 the pin side binds, so the
small arms' gain shows (-12.94 s a bay); at 8 module_arm_a binds and the KR 210's loss shows
(+1.96 s).

## R3: the screen (bay 0, 9 modules, seed 1, one-bay plans)

Check: `check_layout --summary`, rows passed / rows (`checks/`); `path_tries` does not reach the
checker, so a `+pt16` candidate checks as its base. Early swages: run 216's `screen.py` (steps /
work; "work" is the physical one).

| candidate | check 9 / 8 | stages 1/2/3 (s) | bay 0 (s) | vs v40c | early swages |
|---|---|---|---|---:|---|
| v40c | 1,024/1,024 | 149.7/141.2/144.1 | 462.09 | - | 0/0 |
| + ms (221's r47+o6+rkm+pside) | 1,024/1,024 | 144.2/123.1/136.7 | 431.09 | -31.00 | 0/0 |
| + c (216's pin_arm_c) | 1,056/1,056; 983/983 | 147.9/137.6/145.8 | 458.46 | -3.63 | 1/0 |
| + pt16 (218) | as v40c | 148.6/140.9/154.7 | 471.32 | +9.23 | 0/0 |
| + 222's fields | not on main (222 landed nothing) | - | - | - | - |
| ms + c | 1,056/1,056; 983/983 | 151.1/115.6/133.5 | 427.29 | -34.80 | 1/0 |
| **ms + c + pt16** (all) | as ms + c | 149.8/114.0/127.6 | **418.53** | **-43.56** | 1/0 |

## R4: finalists, three bays at both types

| finalist | seed | 9 (s) | 8 (s) | mix | vs v40c |
|---|---|---:|---:|---:|---:|
| ms + c + pt16, 8 with 216's t17 rows | 1 | 414.51 | 372.95 | 46.32 | -5.09 |
| ms + c + pt16, 8 with 216's t17 rows | 2 | 414.75 | 374.35 | 46.42 | -4.64 |
| ms + c, 8 with t17 rows | 1 | 422.53 | 377.84 | 47.08 | -4.33 |
| ms + c, 8 with t17 rows | 2 | 420.74 | 377.84 | 46.98 | -4.08 |
| **ms + c + pt16, 8 by make_m8 (registered v41)** | 1 | 414.51 | 377.11 | **46.57** | **-4.85** |
| **ms + c + pt16, 8 by make_m8 (registered v41)** | 2 | 414.75 | 377.86 | **46.62** | **-4.43** |

216's winner gave pin_arm_c other swages at 8 than at 9 (t17). `tools/evolution/bay_types.py`
refuses that twin as another cell, so the registered twin is `make_m8.py`'s of the 9-module layout
(pin_arm_c swages 7, 19, 25, 27, 31 at 8).

## R5, R6: the registered version on the new motors

`score_layout` (both cards): every gate passes. Torque: pin_arm_b j2 **0.8900** against 0.90
(the gate's arm at both types); module_arm 0.8700 / module_arm_a 0.8699 against 0.88; pin_arm_a
0.8899, pin_arm_c 0.8898 / 0.8878 against 0.90; bolt_arm 0.8879 against 0.93. Clearance 0.0500 m
(limit 0.050), work clearance 0.0187 m (0.015), 1,056 / 983 check rows, transit 6,693 kg
(13,608). Mixed run 9,9,9,8,8,8,9 (`rover_cell/plans/mixed/rover_cell_v13_mix.json`):
changeover 9 -> 8 -4.58 s, 8 -> 9 -1.63 s. Bound files: pin_arms counts pin_arm_c, which swages
only, as a full station (optimistic, so still a lower bound): 171.66 / 162.28 s.

`run_physics --bay 0 --write` (`physics_rover_cell_v13{,_m8}.txt`):

| | 9 modules | 8 modules |
|---|---|---|
| physics_share | 0.8036 (v40 0.8044) | 0.8342 (v40 0.8086) |
| infeasible steps | 1 of 177: step 20, pin_arm_a takes a pin magazine, clearance 0.049984 m under 0.050 (servo lag at the nest; the plan is at 0.0500, as v40's step 17) | 1 of 160: the same step 20 |
| peak physics torque / limit, KR 210 | module_arm 0.9450 (j2), module_arm_a 0.9323 (j1) | 0.9450, 0.9323 |
| KR 20 | pin_arm_a **0.9874** (j1), pin_arm_b 0.9671 (j2), pin_arm_c 0.9658 (j1) | 0.9800, **0.9813** (j1), 0.9658 |
| KR 10 | bolt_arm 0.9244 (j2) | 0.9244 |

No step of any arm is clipped (none at 0.999). Tightest margins (`margins_*.txt`, cards,
physics), the same three at both types:

1. least clearance 0.0500 m against 0.050 (each pin tool's nose at its own magazine nest, steps
   20, 35, 60; physics 0.049984 at step 20);
2. torque gate pin_arm_b j2 0.8900 against 0.90 (0.0100); the KR 210s 0.8700 against 0.88;
3. arm to arm 0.0538 m against 0.050 (bolt_arm link 1 to pin_arm_c link 3); joint margin 6.00 deg
   against 5.0 (bolt_arm j3 at wait). In physics pin_arm_a reads 0.9874 of its motor at 9.

Not done (R8, a SHOULD): stage 3's hole split under `o6`. 221's 8.6 s was measured on two pin
arms; with pin_arm_c taking five of stage 3's swages the split is a new search (`pin_floor.py`
with three arms), not a re-run.

## Reproduce

```
python3 -I docs/rover-cell-v41/make_candidates.py OUT 0.87 0.89 0.92 base ms c pt16 ms+c ms+c+pt16
python3 -I docs/rover-cell-v41/make_candidates.py OUT 0.87 0.89 0.92 ms+c+pt16 --as rover_cell_v13
cd bazel-bin/layout/plan_layout.runfiles/_main
LAYOUT_DIR=OUT taskset -c 0-3 ../../plan_layout rover_cell_v12c_ms --seed 1 --bays 1 --summary --out P.json
python3 -I docs/rover-cell-r1/run228/offset.py docs/rover-cell-v41/lifted_new_rover_cell_v12.json \
    docs/rover-cell-v41/torque_steps_new_rover_cell_v12.jsonl --lifted 4 --all-arms
```

Plan summaries of every run: `plans/` (tag `_s<seed>_b<bays>`). Two planners side by side were
killed by the kernel twice at 6.6 GB (a one-bay plan with pin_arm_c peaks near 3-4 GB); the finals
ran one at a time on 4 cores (450-1,000 s each).
