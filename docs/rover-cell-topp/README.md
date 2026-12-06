# Task 238: the time-optimal timing of v41's moves on their own paths

Base: main 6af917b (v41 `rover_cell_v13` / `rover_cell_v13_m8`, seed 1, as 3bb4d61). Nothing outside
this directory changed: no planner, layout, `versions.json` or scorecard change.

**Headline.** On the same paths, under the same model's inverse dynamics, every joint within the
gate (0.88 of the KR 210's motors) and the datasheet speeds, `module_arm_a`'s 19 bay-0 moves at 8
take **59.51 s** time-optimal against **90.53 s** planned (96.23 s with the settle; 237's figure)
and a 28.63 s joint-speed floor: **−31.02 s a bay** (−34 %). At 9: 100.81 → 66.55 s (21 moves).
Seed 2 at 8: 91.85 → 58.69 s. Every arm gains 9-35 s a bay. Re-timing each stage's critical
path with every move at its time-optimal time bounds the mix at **41.34 s a module** (now 46.57):
a gain of **at most 5.22 s a module**, a re-time bound (218: such bounds overstated a re-planned
gain about tenfold). In physics the time-optimal moves run at 0.95-1.00 of the motors (planned:
0.90-0.94); 2 of 59 played moves exceed 1.0 unclipped (1.009, 1.005), so at the limit for most of
a move the KR 210's excess over inverse dynamics grows from +0.03..+0.075 to +0.07..+0.128 and
the 0.88 gate does **not** quite hold; 0.87 held the worst move at 0.998.

## R1: how the planner times a move and a leg today

- **Shape and profile.** A move's path is the RRT's waypoints (`Segment::path`). `Trajectory::Plan`
  (`arm/path_timing.h`, `.cc`) rounds each corner by a smoothstep blend within `max_deviation`
  0.002 rad (or stops at it, whichever is quicker), then runs a jerk-limited path-speed profile
  (forward and backward passes over stretches) within each axis's velocity, acceleration and
  jerk limits. The limits are `MotionOf` (`layout/layout_motion.cc`): the catalogue's joint
  speeds, acceleration = speed / `to_full_speed_s` (0.3 s), jerk = acceleration / `jerk_rise_s`
  (0.1 s): an assumed ramp, not a drive figure. `MoveDuration` (`layout/layout_player.cc`) is its
  duration; the plan adds `settle_s` 0.3 s a move.
- **Torque (`move_torque_limit`, runs 187/209/223).** `Planner::PlanMoves`
  (`layout/layout_plan.cc`, `timer_.Time`) calls `MoveTorqueTimer::Time` (`layout/layout_torque.cc`):
  `ArmDynamics::LargestScale` finds the largest speed scale s = k/100, k from 30 to 100 (one pass
  at 1, then bisection, `LargestTorqueK`), at which the whole move, re-timed by `Trajectory::Plan`
  with `ScaledMotion(motion, s)` (velocity × s, acceleration × s², jerk × s³: the same profile
  played 1/s slower), asks at most the limit of every axis's motor (`AlongMove`: `mj_inverse`
  every 5 ms, held part rigid, seven axes). So, as the manager supposed, **one fixed profile is
  stretched until its worst instant meets the limit**; the rest of the move runs below it. v41
  uses 0.87 on the KR 210s, 0.89 on the KR 20s, 0.92 on the KR 10 (one hundredth under the gate).
- **Legs.** Approach and retreat legs (`LegDuration`/`RetreatDuration`, `layout/layout_player.cc`,
  `LegAt`): one law, T = max(1.5 L/v, sqrt(6 L/a)) of the working point and of each joint's share
  at its speed and acceleration; under `move_torque_limit` `MoveTorqueTimer::Leg` scales the arm's
  limits by s as above and reads the demand by central differences of `ConfigAt` (1 ms), same
  bisection. Legs are not re-timed in this task.

## Method (R2-R4)

- `topp_tool dump` (C++, `topp_tool.cc`) rebuilds each move's `Trajectory` exactly as the plan
  (`MoveTrajectory` at the move's own scale; its duration equals `planned_s` to 1e-6 s on every
  move) and takes its **geometry** from `Trajectory::pieces()`: straight pieces and smoothstep
  blends, cut into parts at the corners the plan stops at (each part rest to rest, as in the plan).
  The geometry agrees with the trajectory's own positions within 3e-5 rad. On a grid (0.002 rad on
  lines, 32 intervals a blend) it writes q'(s) and the inverse-dynamics coefficients of
  τ = a·s̈ + b·ṡ² + d·ṡ + c from `mj_inverse` at three states, in `ArmDynamics`' model (arm links,
  armature and damping of `models/arm.xml`, track, tool mass, held module rigid at the working
  point, a pin magazine as a 0.5 kg point mass).
- `topp.py` (numpy) solves TOPP-RA's two passes (Pham & Pham 2018) on that grid with the
  interpolation scheme (constraints at both ends of each interval; the damping term d·sqrt(x) by
  bisection and fixed point): |τ_j| ≤ gate × limit_j (0.88 KR 210, 0.90 KR 20, 0.93 KR 10; the
  track's 6 kN too, as the planner), |q'_j ṡ| ≤ catalogue speed, rest at each part's ends. **No
  acceleration or jerk cap**: torque is bang-bang. Inverse dynamics re-read every 1 ms on the
  result peaks at 0.880-0.888 (grid error ≤ 0.008); the grid halved moved the 8-module sum by 0.06 s.
- Joint-speed floor: 237's reading, per leg between waypoints max_j |Δq_j|/ω_j (28.63 s at 8,
  reproduced).
- `topp_tool play`: physics as `physics/physics_arm.cc` runs a chain, reduced to one arm: the
  model's six position servos through `ArmFollower` (lag compensation, model feedforward), the track
  servo driven as `PhysicsRun` drives it, 0.5 ms steps, 1 s hold, no contacts, the held module
  rigid on the tool (the physics run welds a free module). **Calibration:** on the plan's own
  timing this harness reads the committed record's peak (`rover_cell/physics/rover_cell_v13_m8.json`)
  exactly on every empty move (0.915/0.915, 0.932/0.932, ...) and 0.003-0.006 higher on
  module-holding ones (the record's step also holds legs; the weld differs).

## Commands (from the repository's root)

```
# AC2: module_arm_a's planned bay-0 moves at 8 (96.23 s with the settle, 90.53 s without)
python3 -I docs/rover-cell-topp/planned_sum.py rover_cell/plans/rover_cell_v13_m8.json module_arm_a
# Everything else (~25 min on 4 cores, < 1 GB; needs numpy): dumps (~1 GB in OUT), TOPP, physics, tables
docs/rover-cell-topp/run_all.sh /tmp/topp
python3 -I docs/rover-cell-topp/tables.py /tmp/topp > /tmp/topp/tables.md
# R7: seed 2 at 8, bay 0 (plan made by: plan_layout rover_cell_v13_m8 --bays 1 --seed 2 --summary
#   --out ..., 379 s; its summary in plans/rover_cell_v13_m8_s2_b1.txt)
ARMS=module_arm_a docs/rover-cell-topp/run_all.sh /tmp/topp \
    rover_cell_v13_m8=docs/rover-cell-topp/plans/rover_cell_v13_m8_s2_b1.json
python3 -I docs/rover-cell-topp/tables.py /tmp/topp --seed2 rover_cell_v13_m8_s2_b1
# R4 at 0.87 (the worst move at 9): profiles at the planner's own limit, then play them
python3 -I docs/rover-cell-topp/topp.py /tmp/topp/dump_rover_cell_v13_module_arm_a.json --gate 0.87 --profiles /tmp/p87.json
(cd bazel-bin/layout/torque_moves.runfiles/_main && \
  ../../../docs/rover-cell-topp/topp_tool play rover_cell_v13 module_arm_a /tmp/p87.json)
```

`topp_tool` reads libraries private to `//layout` and `//physics`, so it builds only with
`--nocheck_visibility` and is tagged `manual` (`bazel test //...` and tidy skip it); it must run
from a runfiles tree that holds the KUKA meshes (`torque_moves`'). The outputs of these commands
are in `results/` (`table_*` per arm, bay 0; `rows_*` every bay; `play_*`; `tables.md`).

## R2: module_arm_a, bay 0, every move three ways

planned s: `planned_s` (settle 0.3 s apart; t1 − t0 = planned + 0.3); plan peak: inverse dynamics at the
plan's timing (worst axis); floor: joint speeds alone; TOPP: time-optimal at the gate; binds: the
constraint nearest its limit for the largest share of the TOPP time (torque = |τ| at gate × limit;
speed = datasheet speed).

**8 modules** (`rover_cell_v13_m8`, seed 1):

| step | held | from -> to | scale | plan peak | planned s | floor s | TOPP s | gain s | binds (share of TOPP time) |
|---|---|---|---|---|---|---|---|---|---|
| 18 | - | wait -> module_take 0 approach | 0.80 | 0.850 j1 | 2.889 | 0.999 | 2.211 | 0.677 | torque j2 (45%) |
| 19 | module | module_take 0 retreat -> module_set 0 approach | 0.73 | 0.855 j1 | 6.090 | 1.991 | 3.505 | 2.585 | torque j1 (71%) |
| 33 | - | module_set 0 retreat -> module_take 1 approach | 0.71 | 0.859 j1 | 5.868 | 1.723 | 3.656 | 2.212 | torque j1 (77%) |
| 34 | module | module_take 1 retreat -> module_set 2 approach | 0.76 | 0.854 j6 | 5.714 | 1.885 | 3.572 | 2.142 | torque j6 (45%) |
| 48 | - | module_set 2 retreat -> module_take 2 approach | 0.74 | 0.866 j1 | 5.302 | 1.724 | 3.647 | 1.655 | torque j1 (77%) |
| 49 | module | module_take 2 retreat -> module_set 1 approach | 0.71 | 0.851 j1 | 4.399 | 1.669 | 2.978 | 1.421 | torque j1 (70%) |
| 67 | - | module_set 1 retreat -> wait | 0.76 | 0.868 j1 | 2.559 | 1.006 | 1.787 | 0.772 | torque j1 (29%) |
| 79 | - | wait -> module_take 3 approach | 0.89 | 0.870 j2 | 2.176 | 0.875 | 1.759 | 0.416 | torque j2 (58%) |
| 80 | module | module_take 3 retreat -> module_set 3 approach | 0.75 | 0.863 j1 | 5.505 | 1.864 | 3.579 | 1.926 | torque j1 (58%) |
| 93 | - | module_set 3 retreat -> module_take 4 approach | 0.73 | 0.864 j1 | 7.047 | 1.600 | 4.180 | 2.867 | torque j1 (95%) |
| 94 | module | module_take 4 retreat -> module_set 5 approach | 0.79 | 0.852 j1 | 6.839 | 1.951 | 4.795 | 2.044 | torque j1 (64%) |
| 107 | - | module_set 5 retreat -> module_take 5 approach | 0.71 | 0.859 j1 | 6.097 | 1.680 | 3.604 | 2.493 | torque j1 (73%) |
| 108 | module | module_take 5 retreat -> module_set 4 approach | 0.70 | 0.849 j1 | 6.860 | 1.647 | 4.368 | 2.492 | torque j1 (78%) |
| 125 | - | module_set 4 retreat -> wait | 0.88 | 0.859 j2 | 1.707 | 1.006 | 1.388 | 0.319 | speed j4 (43%) |
| 131 | - | wait -> module_take 6 approach | 0.80 | 0.863 j2 | 2.702 | 0.843 | 1.765 | 0.937 | torque j2 (68%) |
| 132 | module | module_take 6 retreat -> module_set 6 approach | 0.70 | 0.855 j1 | 6.238 | 1.978 | 4.094 | 2.145 | torque j1 (82%) |
| 143 | - | module_set 6 retreat -> module_take 7 approach | 0.69 | 0.851 j1 | 5.070 | 1.511 | 3.523 | 1.547 | torque j1 (100%) |
| 144 | module | module_take 7 retreat -> module_set 7 approach | 0.75 | 0.855 j1 | 5.759 | 1.670 | 3.720 | 2.038 | torque j1 (87%) |
| 165 | - | module_set 7 retreat -> wait | 0.86 | 0.863 j1 | 1.706 | 1.006 | 1.377 | 0.329 | speed j4 (47%) |

sum over 19 moves: planned 90.53 s (96.23 with settle), joint-speed floor 28.63 s, time-optimal 59.51 s, gain 31.02 s (34.3%); time-optimal / floor 2.08

**9 modules** (`rover_cell_v13`, seed 1):

| step | held | from -> to | scale | plan peak | planned s | floor s | TOPP s | gain s | binds (share of TOPP time) |
|---|---|---|---|---|---|---|---|---|---|
| 18 | - | wait -> module_take 0 approach | 0.80 | 0.850 j1 | 2.889 | 0.999 | 2.211 | 0.677 | torque j2 (45%) |
| 19 | module | module_take 0 retreat -> module_set 0 approach | 0.73 | 0.855 j1 | 6.090 | 1.991 | 3.505 | 2.585 | torque j1 (71%) |
| 33 | - | module_set 0 retreat -> module_take 1 approach | 0.71 | 0.859 j1 | 5.868 | 1.723 | 3.656 | 2.212 | torque j1 (77%) |
| 34 | module | module_take 1 retreat -> module_set 2 approach | 0.76 | 0.854 j6 | 5.714 | 1.885 | 3.572 | 2.142 | torque j6 (45%) |
| 48 | - | module_set 2 retreat -> module_take 2 approach | 0.74 | 0.866 j1 | 5.302 | 1.724 | 3.647 | 1.655 | torque j1 (77%) |
| 49 | module | module_take 2 retreat -> module_set 1 approach | 0.71 | 0.851 j1 | 4.399 | 1.669 | 2.978 | 1.421 | torque j1 (70%) |
| 67 | - | module_set 1 retreat -> wait | 0.76 | 0.868 j1 | 2.559 | 1.006 | 1.787 | 0.772 | torque j1 (29%) |
| 79 | - | wait -> module_take 3 approach | 0.89 | 0.870 j2 | 2.176 | 0.875 | 1.759 | 0.416 | torque j2 (58%) |
| 80 | module | module_take 3 retreat -> module_set 3 approach | 0.75 | 0.863 j1 | 5.505 | 1.864 | 3.579 | 1.926 | torque j1 (58%) |
| 93 | - | module_set 3 retreat -> module_take 4 approach | 0.73 | 0.864 j1 | 7.047 | 1.600 | 4.180 | 2.867 | torque j1 (95%) |
| 94 | module | module_take 4 retreat -> module_set 5 approach | 0.79 | 0.852 j1 | 6.839 | 1.951 | 4.795 | 2.044 | torque j1 (64%) |
| 107 | - | module_set 5 retreat -> module_take 5 approach | 0.71 | 0.859 j1 | 6.097 | 1.680 | 3.604 | 2.493 | torque j1 (73%) |
| 108 | module | module_take 5 retreat -> module_set 4 approach | 0.70 | 0.849 j1 | 6.860 | 1.647 | 4.368 | 2.492 | torque j1 (78%) |
| 125 | - | module_set 4 retreat -> wait | 0.88 | 0.859 j2 | 1.707 | 1.006 | 1.388 | 0.319 | speed j4 (43%) |
| 134 | - | wait -> module_take 6 approach | 0.88 | 0.867 j2 | 2.230 | 0.913 | 1.825 | 0.404 | torque j2 (50%) |
| 135 | module | module_take 6 retreat -> module_set 6 approach | 0.74 | 0.868 j1 | 6.011 | 2.306 | 3.691 | 2.320 | torque j1 (55%) |
| 146 | - | module_set 6 retreat -> module_take 7 approach | 0.69 | 0.867 j1 | 5.344 | 1.563 | 3.665 | 1.679 | torque j1 (97%) |
| 147 | module | module_take 7 retreat -> module_set 7 approach | 0.85 | 0.860 j1 | 4.932 | 1.656 | 3.503 | 1.429 | torque j1 (83%) |
| 157 | - | module_set 7 retreat -> module_take 8 approach | 0.71 | 0.868 j1 | 5.821 | 1.504 | 3.537 | 2.284 | torque j1 (96%) |
| 158 | module | module_take 8 retreat -> module_set 8 approach | 1.00 | 0.784 track | 5.189 | 1.780 | 3.622 | 1.567 | torque track (54%) |
| 182 | - | module_set 8 retreat -> wait | 1.00 | 0.633 track | 2.227 | 1.127 | 1.680 | 0.547 | torque track (63%) |

sum over 21 moves: planned 100.81 s (107.11 with settle), joint-speed floor 32.47 s, time-optimal 66.55 s, gain 34.25 s (34.0%); time-optimal / floor 2.05

AC2: 237's 96.23 s for the 19 moves at 8 is reprinted exactly as the sum of t1 − t0 (settle
included); without the settle the plan's own `planned_s` sums to 90.53 s, which is the figure
compared above (the settle stays whatever the timing). At the planner's own limit 0.87 instead
of the gate, the time-optimal sums are 59.84 s (8), 66.91 s (9), 59.01 s (seed 2): 0.3-0.4 s more.

## R3 (and R5's inputs): every arm, bay 0

| plan | arm | gate | moves | planned | + settle | joint-speed floor | at full datasheet speed (scale 1) | time-optimal | gain | binding (moves) |
|---|---|---|---|---|---|---|---|---|---|---|
| 9 | module_arm_a (KR 210) | 0.88 | 21 | 100.81 | 107.11 | 32.47 | 77.3 | 66.55 | 34.25 | torque j1 14, j2 3, track 2, j6 1; speed j4 1 |
| 9 | module_arm (KR 210, rails) | 0.88 | 23 | 73.47 | 80.37 | 50.24 | 71.1 | 60.85 | 12.61 | speed j1 11, speed track 9, torque track 3 |
| 9 | pin_arm_a (KR 20) | 0.90 | 37 | 67.75 | 78.85 | 19.72 | 65.7 | 33.56 | 34.19 | torque j1 20, speed track 8, torque j3 6, j2 2; speed j3 1 |
| 9 | pin_arm_b (KR 20) | 0.90 | 32 | 66.36 | 75.96 | 22.60 | 64.2 | 33.84 | 32.51 | speed track 12, torque j1 11, j2 3, j3 3; speed j1 2; torque j4 1 |
| 9 | pin_arm_c (KR 20) | 0.90 | 12 | 29.49 | 33.09 | 12.68 | 29.1 | 18.03 | 11.45 | speed track 7, torque j2 3, j1 2 |
| 9 | bolt_arm (KR 10) | 0.93 | 13 | 23.61 | 27.51 | 12.36 | 23.6 | 13.82 | 9.79 | speed track 10, torque j3 2, j2 1 |
| 8 | module_arm_a | 0.88 | 19 | 90.53 | 96.23 | 28.63 | 67.3 | 59.51 | 31.02 | torque j1 13, j2 3, j6 1; speed j4 2 |
| 8 | module_arm | 0.88 | 21 | 66.41 | 72.71 | 45.06 | 63.4 | 54.74 | 11.67 | speed j1 11, speed track 7, torque track 3 |
| 8 | pin_arm_a | 0.90 | 37 | 66.30 | 77.40 | 18.68 | 65.7 | 31.71 | 34.58 | torque j1 18, j3 8, speed track 7, torque j2 3, j4 1 |
| 8 | pin_arm_b | 0.90 | 26 | 63.34 | 71.14 | 20.81 | 58.3 | 32.24 | 31.10 | speed track 8, torque j1 8, j2 3, j4 3, speed j1 2, torque j3 2 |
| 8 | pin_arm_c | 0.90 | 10 | 25.68 | 28.68 | 11.22 | 25.3 | 15.88 | 9.80 | speed track 6, torque j2 2, j1 2 |
| 8 | bolt_arm | 0.93 | 12 | 22.46 | 26.06 | 12.10 | 22.5 | 13.28 | 9.18 | speed track 10, torque j2 1, j3 1 |
| 8, seed 2 | module_arm_a | 0.88 | 19 | 91.85 | 97.55 | 28.71 | - | 58.69 | 33.16 | torque j1 13, j2 3; speed j4 3 |

Where the gain comes from ("full datasheet speed" = Σ planned_s × the move's speed scale, the
same profile unscaled): for the KR 210 that carries modules, about three quarters is the torque
scaling (90.53 → 67.3 s at 8) and a quarter the profile (67.3 → 59.51 s). The KR 20 pin arms and
the KR 10 already run at scale 0.92-1.0; nearly all their gain is the profile's assumed ramp
(acceleration = speed / 0.3 s, jerk over 0.1 s): their motors allow about twice as fast. The
rail setter `module_arm` is mostly speed-bound (its floor is 45-50 s).

## R4: the time-optimal timing in physics (module_arm_a, bay 0)

All 19 moves at 8, 21 at 9 and 19 at seed 2 were played, at the vendor limits and with every
force range × 4 (unclipped demand), beside the plan's own timing. Full tables:
`results/tables.md`. The three largest gains at each type (8 and 9 share stage 1 and 2's paths):

| plan | step | held | planned → TOPP s | ID TOPP | physics TOPP (lifted) | excess plan / TOPP | path error mm plan / TOPP |
|---|---|---|---|---|---|---|---|
| 8 and 9 | 93 | - | 7.047 → 4.180 | 0.883 | 0.975 (0.975) | +0.061 / +0.092 | 0.159 / 0.168 |
| 8 and 9 | 19 | module | 6.090 → 3.505 | 0.884 | 0.981 (0.981) | +0.064 / +0.097 | 0.123 / 0.126 |
| 8 and 9 | 107 | - | 6.097 → 3.604 | 0.883 | 0.969 (0.969) | +0.058 / +0.085 | 0.144 / 0.180 |
| 9 | 135 | module | 6.011 → 3.691 | 0.884 | **1.000 (1.009)**, clipped 11 ms | +0.057 / +0.125 | 0.184 / 0.195 |
| 8 s2 | 108 | module | 7.729 → 4.566 | 0.884 | 0.967 (0.967) | +0.057 / +0.083 | 0.120 / 0.109 |
| 8 s2 | 107 | - | 6.573 → 3.540 | 0.881 | 0.999 (0.999) | +0.060 / +0.119 | 0.180 / 0.204 |
| 8 s2 | 67 | - | 2.016 → 1.462 | 0.880 | **1.000 (1.005)**, clipped 1 ms | +0.068 / +0.125 | 0.017 / 0.084 |

| over the 59 moves played | plan's timing | time-optimal at 0.88 |
|---|---|---|
| physics peak, worst axis | 0.667-0.941 | 0.950-1.000 |
| unclipped (× 4) peak above 1.0 | 0 | 2 (1.009, 1.005) |
| excess physics − inverse dynamics, worst axis of a move | +0.031..+0.075 | +0.070..+0.125 (any axis: +0.129) |
| tool point off the planned path, worst | 0.34 mm | 0.36 mm |
| lag behind the reference, worst | - | 0.15 mm |

**Does the 0.88 gate hold at the limit for most of a move? Not quite.** The gate's margin (227:
the KR 210's largest excess +0.118, on the plan's timing) assumes the demand touches the limit at
one instant. A time-optimal profile sits on it for most of the move with bang-bang switches, and
the servo's excess over inverse dynamics grows to +0.07..+0.13; 2 of 59 moves reach the clip (for
1-11 ms; path error unchanged at ≤ 0.36 mm, no divergence). At 0.87 the worst move (9, step 135)
reads 0.998 (j3; ID 0.874); a time-optimal planner would want about 0.86 on the KR 210 or a jerk
or torque-rate limit on the profile, at a cost of about 0.3-0.4 s a bay per 0.01 (the 0.87 sums).
The path error does not grow: the tool stays within 0.36 mm of the planned path either way.

## R5: a bound on cycle_s and the mix (re-time, not a plan)

Method: re-time. The planner cannot take per-segment durations without a code change, so no
re-plan was made. Each stage's critical path (218's walk, `docs/rover-cell-v39-time/planpath.py`,
pieces tiling the stage from the clamp or transfer to the next transfer or bay out) has every move
piece shortened by its move's gain (planned_s − time-optimal), pro rata of the piece; waits (their
chains followed to the arm waited for), legs, work, transfers, tube in and bay out held. The three
bays are chained (bay k+1's tube in is bay k's bay out), so the stage savings add.

| type | cycle_s now | bound | gain s a bay | on module_arm_a | on module_arm | on the pin arms | on bolt_arm |
|---|---|---|---|---|---|---|---|
| 9 | 414.51 | 373.53 | 40.98 | 7.18 | 0.00 | 33.80 | 0.00 |
| 8 | 377.11 | 329.33 | 47.78 | 11.29 | 0.00 | 36.49 | 0.00 |
| mix (s a module) | 46.57 | **41.34** | **5.22** | | | | |

**This is a bound, and an optimistic one:** the walked path, re-timed, is one path of the new
schedule; other paths (module_arm_a's own chain at 8, waits for an arm "to pass") may bind first,
and 218 found re-time bounds about ten times a re-planned gain. Even a tenth (0.5 s a module) is
above the 0.3 s threshold, and the gain at 8 is ≥ 5 s a bay, so R8 applies. Most of the path's
saving is on the pin arms, whose moves the profile's ramp (not torque) slows.

## R7: seed 2 at 8

`plan_layout rover_cell_v13_m8 --bays 1 --seed 2` (bay 0 is planned exactly as in a 3-bay plan;
`plans/rover_cell_v13_m8_s2_b1.{json,txt}`, one_bay_s 386.04): module_arm_a's 19 moves 91.85 s
planned (97.55 with settle), floor 28.71 s, time-optimal **58.69 s, −33.16 s** (seed 1: −31.02).
Per move: `results/table_rover_cell_v13_m8_s2_b1_module_arm_a.txt`. R5's bound was not repeated
at seed 2 (it needs three bays).

## R8: the planner change, sketched

- **Where.** `MoveTorqueTimer::Time` (`layout/layout_torque.cc`) would return a time-optimal
  duration instead of `LargestScale`'s; the move's timed motion would be a new `Segment` content
  (the path speed ṡ at grid points, or a `Trajectory` variant with an s(t) table) that
  `MoveTrajectory`, `ConfigAt` (`layout/layout_player.cc`), the verifier's replay, the torque gate
  (`AlongSegment`), `PlanFromJson`/the plan file and physics' reference (`physics/physics_arm.cc`,
  `physics_run.cc`) all read. That is the cost: every reader of a move's timing, not the solver.
- **Solver.** This directory's: geometry from `Trajectory::pieces()`, four `mj_inverse` a grid point,
  two passes. Add a torque-rate (or jerk) limit and keep the gate at 0.86-0.87 on the KR 210 (R4).
- **CPU.** `topp_tool dump` takes 24 s for module_arm_a's 57 moves of a 3-bay plan at 8 (185,000
  grid points, 740,000 `mj_inverse`, ~20 µs each in the whole cell's model) and 15 s for pin_arm_a's
  111; the passes in C++ are a few percent of that (here numpy: ~2.7 s a move). A 3-bay plan's
  ~400 moves: about 100 s of CPU at this grid, 50 s at 0.004 rad (sum moved 0.06 s), against
  `LargestScale`'s ~7 re-timings × 1 `mj_inverse` per 5 ms (about half that); a plan takes 600-1,000 s.
- **Legs** keep their law or get the same solver; the verifier's `speed_scale` fault for a move
  without `move_torque_limit` (`layout/layout_replay.cc`) needs a new field.

## Files

| file | what |
|---|---|
| `topp_tool.cc`, `BUILD.bazel` | dump (geometry, coefficients, plan's peak) and play (physics) |
| `topp.py` | the time-optimal timing, per move tables |
| `tables.py` | R2-R5 tables, the critical-path re-time |
| `planned_sum.py` | AC2: an arm's planned moves in a bay |
| `run_all.sh` | every figure from the committed plans |
| `plans/` | seed 2's one-bay plan at 8 and its summary |
| `results/` | the outputs: `table_*` (bay 0 per move), `table87_*` (at 0.87), `rows*_*.json` (every bay), `play_*.json`, `play87_rover_cell_v13_sel.json` (steps 108, 135, 158 at 0.87), `tables.md` |
