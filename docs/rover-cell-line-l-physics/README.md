# Line L in physics: the KR 210 with a stop's two modules (task 369)

Line L (v53, `rover_cell_line_l`, run 331) sets both modules of a stop with one KR 210 and a
two-module gripper: 90 kg of gripper and two 32.4 kg modules, against the 68.4 kg single-module
load on which the KR 210's torque limit of 0.88 was set (run 228: physics minus inverse dynamics,
+0.118). This task runs L's bay 0 of both types in physics with the pair, measures the KR 210's
excess again by run 228's method, and screens what the answer costs L's seconds.

## The pair in physics (R1; `physics/physics_pair.cc`, `//physics:physics_pair_test`)

- Run from frame 1's take, one run covers a stop's four steps: frame 1's take, frame 2's take,
  the first set (its 3 s work) and the second (the hold until the tacks). Frame 2's take alone is
  refused; `RunPhysicsTakes` skips it.
- The model (`layout/layout_model.h`, `pair_take`): frame 2's module is a second free body
  `pair_module` on its pallet, with welds `pair_hold` and `pair_suction` beside the carried
  module's.
- Each module is welded to the tool mount where its frame's centre finds it (the checks of
  `arm/suction.h`: within 10 mm of the glass, on it, the tool within 3 degrees of square).
- Frame 2's weld closes by `open_m` (40 mm) over 0.4 s (ours: a slide's stroke) from the plan's
  instant of closing; both welds let go at the end of the hold.
- Each module touches its own two rails. The clearance and frame-error figures move each held
  module's geoms to where physics has it.
- The record holds a pair as two takes: frame 1's module with its take and the first set,
  frame 2's with its take and the hold.
- The test runs L's first stop of two (modules 2 and 1). Through the pair's carry the two
  modules' distance varies by 0.005 mm (limit 0.1) and is within 1.01 mm of the 1.144 m pitch
  (limit 3, each gripped where found). Both set down within the gate, and the record agrees with
  the plan. About 25 s.
- `physics/physics_run.cc` stood at 998 lines: its `Impl` moved to `physics/physics_run_impl.h`.

## Bay 0 in physics (R2; `rover_cell/physics/rover_cell_line_l{,_m8}.json`)

| | 9 modules | 8 modules |
|---|---|---|
| steps run | 127 | 114 |
| infeasible | 1: step 41, module_arm j3 at 1.0000 | 1: the same step 41 |
| module_arm steps counted | 22 of 23 | 20 of 21 |
| physics_share (was 0) | **0.899** | **0.906** |
| module set-down, offset / yaw | 0.39-0.63 mm / at most 0.0065 deg (gate 3 mm, 0.15 deg) | 0.39-0.63 mm / 0.0063 deg |
| module_arm least clearance | 0.0532 m (step 88; 0.050 m) | 0.0532 m |

Step 41 is frame 2's take: frame 1 holds module 2 at 0.572 m off the flange axis while frame 2,
spread, takes module 1. The KR 210's steps, 9 modules (`steps.py`; the 8's bay 0 is the same
step for step to step 88):

| step | what | holds | ID worst | physics (vendor) worst | lifted x4, at the excess joint | excess | clipped |
|---|---|---|---|---|---|---|---|
| 20 | take module 0 | module | 0.8690 j3 | 0.9691 j3 | 0.9692 j3 | +0.1002 | no |
| 21 | set module 0 | module | 0.8691 j1 | 0.9897 j3 | 0.9896 j3 | +0.1207 | no |
| 32 | back to wait | - | 0.8689 j3 | 0.9697 j3 | 0.9696 j3 | +0.1007 | no |
| 40 | take module 2 | module | 0.8689 j3 | 0.9701 j3 | 0.9700 j3 | +0.1011 | no |
| 41 | take module 1 | module, module pair open | 0.8690 j1 | 1.0000 j3 | 1.0000 j3 | +0.1310 | yes |
| 42 | set module 2 | module pair | 0.8691 j1 | 0.9552 j1 | 0.9552 j1 | +0.0861 | no |
| 47 | set module 1 | module pair | 0.8632 j2 | 0.8480 j3 | 0.0404 j4 | +0.0364 | no |
| 60 | back to wait | - | 0.8691 j2 | 0.9689 j6 | 0.9688 j6 | +0.1007 | no |
| 68 | take module 4 | module | 0.8690 j3 | 0.9714 j3 | 0.9712 j3 | +0.1022 | no |
| 69 | take module 3 | module, module pair open | 0.8690 j6 | 0.9939 j6 | 0.9940 j6 | +0.1250 | no |
| 70 | set module 4 | module pair | 0.8691 j5 | 0.9402 j1 | 0.9400 j1 | +0.0711 | no |
| 75 | set module 3 | module pair | 0.8632 j2 | 0.8480 j3 | 0.0420 j4 | +0.0380 | no |
| 88 | back to wait | - | 0.8690 j1 | 0.9737 j3 | 0.9736 j3 | +0.1052 | no |
| 96 | take module 6 | module | 0.8689 j3 | 0.9724 j3 | 0.9724 j3 | +0.1035 | no |
| 97 | take module 5 | module, module pair open | 0.8689 j1 | 0.9507 j1 | 0.9508 j1 | +0.0819 | no |
| 98 | set module 6 | module pair | 0.8690 j3 | 0.9384 j1 | 0.9384 j1 | +0.0697 | no |
| 103 | set module 5 | module pair | 0.8632 j2 | 0.8480 j3 | 0.0432 j4 | +0.0392 | no |
| 116 | back to wait | - | 0.8691 j1 | 0.9605 j6 | 0.9604 j6 | +0.0916 | no |
| 118 | take module 8 | module | 0.8690 j3 | 0.9732 j3 | 0.9732 j3 | +0.1042 | no |
| 119 | take module 7 | module, module pair open | 0.8690 j1 | 0.9579 j1 | 0.9580 j1 | +0.0890 | no |
| 120 | set module 8 | module pair | 0.8689 j1 | 0.9379 j1 | 0.9376 j6 | +0.0694 | no |
| 125 | set module 7 | module pair | 0.8632 j2 | 0.8480 j3 | 0.0444 j4 | +0.0404 | no |
| 136 | back to wait | - | 0.8690 j3 | 0.9667 j3 | 0.9668 j3 | +0.0978 | no |

- **Inverse dynamics.** Every KR 210 step reads 0.869 by inverse dynamics: the planner's move
  limit of 0.87 binds everywhere.
- **Physics.** At vendor limits physics reads 0.94-1.00. The excess is largest on single-module
  holds off the flange axis: frame 1 alone, step 21 +0.121, step 41 +0.131, step 69 +0.125.
  It is +0.07-0.09 on the pair's carry itself (42, 70, 98, 120), and +0.09-0.11 on the empty
  way back to wait.

## The excess with the pair, unclipped (R3)

Run 228's method on L:

```
python3 -I docs/rover-cell-r1/run228/lift.py MODELS_COPY       # every servo x4
run_physics -- rover_cell_line_l --bay 0 --json                 # MODELS_DIR=MODELS_COPY
torque_steps -- rover_cell_line_l --bay 0
python3 -I docs/rover-cell-r1/run228/offset.py LIFTED.json STEPS.jsonl --lifted 4 --all-arms
```

- Inputs: `data/lifted_*.json.gz` and `data/torque_steps_*.jsonl.gz` (gunzip for `offset.py`).
- **Both types: KR 210 largest excess +0.1310 (step 41, j3: physics 1.0000 against inverse
  dynamics 0.8690), unclipped, against +0.118 calibrated on one module. Implied limit 0.86 < 0.88.**
- The step that sets it holds one module, not two: frame 1's module off the flange's axis, its
  moment about j3 the gate's ID sees at 0.869.

## What it costs L (R4: screens, not registered)

What changes: module_arm's `move_torque_limit`, `move_time_optimal` and `leg_time_optimal`, both
types re-planned three bays each (`plan_layout --threads 4`, about 3 min a type), scored from
scratch directories, then bay 0 run in physics. Nothing is registered. L's plan is unchanged.

| module_arm timing | s a module (mix) | 9 / 8: cycle_s | vs 18.0 | physics: KR 210 worst, clips (9 / 8) | physics_share 9 / 8 |
|---|---|---|---|---|---|
| L as committed, 0.87 (gate 0.88) | 17.866 | 153.35 / 150.38 | pass (0.134) | 1.0000 j3 step 41: 1 / 1 | 0.899 / 0.906 |
| re-planned at 0.87 (control) | 17.866 | 153.35 / 150.38 | the same | (the committed plan) | |
| **0.86, the implied limit itself** | **17.921** | 153.86 / 150.79 | **pass (0.079)** | 0.9890 j3 step 41: 0 / 0 | 0.902 / 0.909 |
| 0.85 (L's rule: 0.01 under a 0.86 gate) | 18.002 | 154.58 / 151.45 | **fails (+0.002)** | 0.9781 j3 step 41: 0 / 0 | 0.902 / 0.909 |
| `move_servo_inertia` on the KR 210, 0.96 | 17.632 | 153.17 / 146.56 | pass; the code's 0.88 torque gate fails (0.96) | 1.0000 j6 steps 42, 98, 119: 3 / 2 | 0.801 / 0.839 |

- The control re-plan gives the committed figures to the hundredth: the deltas are the limit's.
- **L's seconds hold only if the KR 210's limit drops to 0.86, and the planner then runs at the
  gate itself.** L's own rule (planner 0.01 under the gate) gives 18.002 s, over the gate by
  0.002 s.
- At 0.86, 17.921 s leaves 0.079 s a module. Physics then reads 0.989 on step 41, 0.011 from a
  clip.
- Opting the KR 210 into `move_servo_inertia` at 0.96 is faster (17.63 s) but clips j6 in physics
  on the pair's set steps: the servo term does not cover the pair's wrist load.

## The base wrench with the pair (R5)

- Source: `SBA_BASE_WRENCH=FILE run_physics -- rover_cell_line_l --take 0 --take 1 --take 3
  --take 5 --take 7` (`AppendBaseWrench`).
- What it holds: the KR 210's wrench on its base in physics, in run 349's B/W line format,
  sampled every 0.01 s, the welded modules' constraint forces included.
- `data/wrench_physics_rover_cell_line_l.csv.gz` has the lines.
- `wrench.py PHYSICS ID --merge OUT` writes run 349's `wrench_rover_cell_line_l.csv.gz` (branch
  `org/349-find-whether-the-rivet-arms`) with the module arm's lines in these spans replaced by
  physics', for its `crosstalk.py`.

| step | holds | |Mxy| ID | |Mxy| physics | |Mz| ID | |Mz| physics | |Fz| ID | |Fz| physics |
|---|---|---|---|---|---|---|---|
| 20 | module | 7.94 | 7.52 | 1.91 | 2.31 | 10.46 | 10.07 |
| 21 | module | 11.58 | 13.09 | 3.94 | 4.51 | 10.46 | 10.89 |
| 40 | module | 7.80 | 7.39 | 1.89 | 2.23 | 10.44 | 10.03 |
| 41 | module pair open | 9.38 | 10.15 | 3.73 | 3.72 | 10.70 | 10.78 |
| 42 | module pair | 10.47 | 11.90 | 4.05 | 5.03 | 10.63 | 10.89 |
| 47 | - | 9.73 | 8.99 | 0.06 | 0.11 | 10.28 | 10.04 |
| 68 | module | 7.81 | 8.08 | 2.20 | 2.41 | 10.41 | 10.09 |
| 69 | module pair open | 9.96 | 11.82 | 3.51 | 4.08 | 10.53 | 10.55 |
| 70 | module pair | 10.42 | 12.11 | 3.62 | 4.59 | 10.75 | 11.01 |
| 75 | - | 9.73 | 8.97 | 0.06 | 0.12 | 10.28 | 10.04 |
| 96 | module | 7.69 | 8.16 | 2.38 | 2.39 | 10.38 | 10.05 |
| 97 | module pair open | 8.82 | 9.92 | 3.36 | 3.85 | 10.76 | 11.11 |
| 98 | module pair | 10.50 | 11.90 | 3.86 | 4.54 | 10.63 | 11.10 |
| 103 | - | 9.73 | 8.99 | 0.06 | 0.12 | 10.28 | 10.04 |
| 118 | module | 7.76 | 8.35 | 2.37 | 2.45 | 10.35 | 10.05 |
| 119 | module pair open | 10.00 | 11.50 | 3.04 | 3.45 | 10.68 | 11.18 |
| 120 | module pair | 10.95 | 12.04 | 3.86 | 4.54 | 10.63 | 11.11 |
| 125 | - | 9.73 | 8.99 | 0.06 | 0.12 | 10.28 | 10.04 |

Physics' peak horizontal moment is 1.13x inverse dynamics' (13.09 against 11.58 kN m, step 21).
On the pair's carry it is 1.10-1.16x (11.90-12.11 kN m).
