# Line J: line I with eight rivet arms in place of the rivet units (task 304)

The owner's direction (2026-12-07 evening): fasten each module with robot arms instead of the
rivet units. Line J is line I (v50, `docs/rover-cell-line-i/`, task 303) without its four 2-head
rivet units (`rivet_frame_*`, `rivet_heads_*` and their carriages). In their place are eight
KUKA KR 20 R1810-2 rivet arms, four under each module place and two on each platform. Each arm
carries one robot-fed blind rivet head (8 kg) and sets one of the four rivets of every module
at its place from below: 3.0 s a rivet, at the real 790 mm span. The module arm holds its
module at the set pose until the module's four rivets have ended. Every rail, nut and module
arm and the rest of the station are I's. Line J is v51, the chosen rover-cell version.

`python3 -I docs/rover-cell-line-j/make_line_j.py` writes `rover_cell/layouts/rover_cell_line_j.json`.
It builds I with `make_line_i.py` and then makes the changes below. `python3 -I
rover_cell/bay_count/make_m8.py rover_cell_line_j` writes the twin of 8 (`make_m8.py` now drops
module 8's rivets as well). `--screen "PY"` runs assignments to the script's globals, which is
how the placement was screened.

## What changed from I

- **`line.rivet_arms`** (`layout/layout_parts.h`, `layout/layout_line.{h,cc}`). There are no head
  fields. `rivets_a_module` must be 4 and `RivetSeconds` is 0. A new work kind `rivet` has
  4 points a module (`PointCount`, `IsHoleKind`). The hole sits at the rail's `rivet_span_m`
  (`layout_check.cc`). Its approach is 0.14 m up the tool axis.
- **The hold** (`HeldAtWork`, `HeldUntil` in `layout/layout_ways.{h,cc}`). The planner splits each
  `module_set` the way it splits I's held rail sets. The arm waits at its work pose, gripping
  the module, and its release waits for the end of its module's four `rivet` works. The four
  rivets of a module run in parallel and each one waits only for its module's set. Physics keeps
  the module welded to the gripper through the hold.
- **Placement.** Each arm stands on a 150 kg pedestal with a 270 kg supply unit at |x| 3.05 m.
  The arms beside a module arm's pedestal stand in at |x| 1.22-1.24 m; the others stand out at
  1.4-1.9 m (`rivet_arm_13` at 1.9 m and 0.65 m up). Each arm waits in the IK branch it works in:
  turned from the lane, upper arm leaning back over the base, forearm dropped 42-55° from the
  approach pose. The wait-to-approach move is about one joint (mean 1.00 s). In transit, four
  arms fold along the tube.
- **Planner memory** (`MoveTorqueTimer::Release`, `layout/layout_plan.cc`). Each torque-timed arm
  holds a whole layout model, about 0.16 GB. With 14 arms the planner ran out of the machine's
  6.4 GB in the verifier, so the timer's models are now freed before verifying. A plan of J
  peaks at 5.35 GB with `--threads 1`. `run_mixed.sh` takes `THREADS=N`.
- The bound (`rover_cell/bound/line_terms.py`) gives each module set one rivet's work as its
  hold and leaves out arms that only rivet. The scorecard rates `rivet` like `swage`.

## Figures (committed plans, `bazel run //layout:score_layout -- rover_cell_line_j`)

| | at 9 | at 8 | mix (s a module) |
|---|---|---|---|
| Line J (v51) | 136.17 s | 129.71 s | **15.64** |
| Line I (v50) | 130.03 s | 122.47 s | 14.85 |

One bay alone takes 147.40 s at 9 (I: 140.33 s) and 144.22 s at 8 (I: 138.22 s). The gates pass
at both types:

- 0 check rows fail (1,031 at 9);
- least clearance 0.053 m (`rivet_arm_01` link 5 to `rivet_arm_13` link 3);
- work clearance 0.0188 m (`rivet_arm_01`'s nose to module 7's flange);
- 10,556 kg in transit (I: 5,692 kg; limit 13,608);
- torque 0.8700 of 0.88 (module arms), rivet arms ≤ 0.8600 of 0.90 (KR 20 with servo term),
  rail_arm_1 0.8851 of 0.90, nut arms 0.9112 of 0.93.

The bound is 81.91 s a bay at both types (9.64 s a module).

## Is it comparable? The rivet phase

The rivet phase of a module runs from the module set down (the set's own 3.0 s of work ended)
to the module arm's release. `docs/rover-cell-line-j/phases.py <plan>` prints it per module.

| | J at 9 | J at 8 | I (units) |
|---|---|---|---|
| mean over the plan | 7.12 s (27 modules) | 6.37 s (24) | 3.265 s (3.0 rivets + 0.265 heads clear) |
| place 0 (module_arm_b) | 6.30 s (4.74-7.57) | 5.94 s | 3.265 s |
| place 1 (module_arm_a) | 8.14 s (4.31-8.69) | 6.79 s | 3.265 s |

An arm's rivet is its move from the wait (mean 1.00 s, at most 1.64 s), the 0.14 m approach
(0.31 s), the 3.0 s rivet, then its retreat. That is at least 4.3 s against the units' 3.265 s,
because a unit's heads stand under the holes and drop. At place 1 the arms in front
(`rivet_arm_12`, `_13`, holes 2/3) start only once the arms behind them on the same platform
(`_10`, `_11`, holes 0/1) have ended. The two forearms meet if they reach at once, so the hold
is two rivets long (8.6 s). At place 0 the pairs overlap more. Over the mix the module station
is 3.1-3.9 s a module slower than with units. At the line's cycle this is +6.14 s a bay at 9
and +7.24 s at 8, or +0.79 s a module over the mix.

## The steady stop (bay 2 at 9, stop 4, 334.90-359.40 s, 24.50 s; I 23.90 s)

| Arm | Moving, working | Holding | Idle | Busy with holding |
|---|---|---|---|---|
| rail_arm_0 | 11.97 s | 7.64 s | 4.89 s | 80 % |
| rail_arm_1 | 10.30 s | 7.61 s | 6.59 s | 73 % |
| nut_arm_0 / _1 | 9.37 / 9.47 s | — | 15.13 / 15.03 s | 38 / 39 % |
| module_arm_a | 14.31 s | 8.69 s | 1.50 s | 94 % |
| module_arm_b | 15.80 s | 6.51 s | 2.19 s | 91 % |
| rivet arms (8) | 5.12-6.60 s | — | 17.9-19.4 s | 21-27 % |

What binds is the module station, as on I, but now through the hold. module_arm_a holds its
module for 8.69 s of the stop and module_arm_b for 6.51 s (I's module arms were 81 % busy with
no hold). The rivet arms are idle three quarters of the stop. Each sets one rivet a stop at
each place it serves.

## Physics (`bazel run //physics:run_physics -- rover_cell_line_j --bay 0 --write`)

| | at 9 | at 8 |
|---|---|---|
| steps run / infeasible | 149 / 0 | 133 / 0 |
| physics_share | 0.9183 | 0.9073 |
| worst motor ratio KR 210 / KR 20 / KR 10 | 0.9689 / 0.8737 / 0.9042 | 0.9689 / 0.8737 / 0.9042 |
| clipped (1.0) | 0 | 0 |

The rivet arms' worst motor ratio is 0.8625 (`rivet_arm_00`). physics_share falls from I's
0.94 because the four rivets' 3.0 s are process dwells, which are not counted.

## Mixed runs (`THREADS=1 docs/rover-cell-line-mixed/run_mixed.sh rover_cell_line_j`)

`THREADS=1 docs/rover-cell-line-mixed/run_mixed.sh rover_cell_line_j` exits 0. Both runs are
planned and verified with 0 verify faults (`docs/rover-cell-line-mixed/rover_cell_line_j_*.txt`).

| | J | I |
|---|---|---|
| six bays 9,9,9,8,8,8, s a module | 15.11 (770.54 s) | 14.38 |
| six bays 8,8,8,9,9,9, s a module | 15.34 (782.19 s) | 14.59 |
| changeover 9 → 8 / 8 → 9 | +7.10 / −8.55 s | +6.25 / −7.88 s |
| least clearance / arm to arm | 0.0530 / 0.0530 m | 0.0530 / 0.0532 m |

Each run took about 40 minutes at one thread.

## Other spans

This is the pose rows only (reach, clearance, approach) of J with `line.rail.rivet_span_m` changed,
and the rail made 1.46 m long for 1,400 mm.

- **At 400 mm**, seven arms reach their holes. `rivet_arm_13`, out at 1.9 m, falls 23 mm short
  (16 of 706 rows fail).
- **At 1,400 mm**, every arm reaches. `rivet_arm_01`'s forearm comes within 45 mm of
  `rivet_arm_03`'s upper arm, under the 50 mm limit (15 rows fail).

Both spans need the bases moved: 13 in for 400 mm, and 01 and 03 apart for 1,400 mm. The
transport, gap and rover rows were not run for either span.

## Not done

- The arms' approach does not overlap the module's swing. Each rivet arm leaves its wait only
  once the module's set work has ended, so its move (mean 1.00 s, at most 1.64 s) is in every
  rivet phase. Starting it during the swing would save up to that much a module, if the
  verifier lets the tool stand 0.14 m under the hole while the module comes down.
- No new close-up: the module station's picture stays `docs/rover-cell-line-h/module.gif`
  (rivet units).
