# Time-optimal timing of v41's planned paths (task 241)

How much less time `rover_cell_v13` (9 modules) and `rover_cell_v13_m8` (8), seed 1, would
spend on their **move** segments if each planned path were timed optimally under the same joint
torque limits, instead of today's one speed scale per move. Committed plans only; no planner,
layout, `versions.json` or scorecard change.

**Headline.** `module_arm_a`, bay 0 at 8: 19 moves planned at **90.53 s** of motion (96.23 s with
the 0.3 s settles, run 237's figure), joint-speed floor 28.63 s, **time-optimal 59.83 s**: 30.70 s
(34 %) less, mostly bound by joint 1's torque. A re-time of the critical path bounds the mix at
**≥ 41.28 s a module** (now 46.57), of which **≥ 44.50** comes from moves the torque scaling slows
today; the rest needs accelerations above the catalogue's (see R5). In physics the time-optimal
profiles stay below the motors' limits (peak 0.934-0.986, R4).

## R1: how a move and a leg are timed today

- The path's shape and its timing: `arm/path_timing.h`, `Trajectory::Plan`: the waypoints
  joined by straight segments with smoothstep blends (within `max_deviation` 0.002 rad), then a
  jerk-limited path-speed profile under the arm's joint **velocity, acceleration and jerk**
  limits (`ArmMotion`, from the catalogue, `MotionOf` in `layout/layout_plan_data.h`). It knows
  no torque. `layout/layout_torque.cc`, `MoveTrajectory` builds it for a move.
- `move_torque_limit` (layout field, `layout/layout_parts.h`; v41: 0.87 for the KR 210s, 0.89
  KR 20, 0.92 KR 10): `layout/layout_plan.cc` asks `MoveTorqueTimer::Time`
  (`layout/layout_torque.cc`) for each found move. It calls `ArmDynamics::LargestScale`, which
  bisects (`LargestTorqueK`) over a **single speed scale** s = k/100, k from 30 to 100, applied to
  the whole move by `ScaledMotion` (velocity × s, acceleration × s², jerk × s³: the same path
  played slower), and keeps the largest s at which `mj_inverse` along the trajectory (sampled
  every 5 ms, `AlongMove`, held part rigid) asks at most the limit of every motor (joints 1-6
  and the track). The move's time is `MoveDuration` at that s; s is stored as
  `Segment::speed_scale`.
- A leg (approach/retreat): `MoveTorqueTimer::Leg`, the same bisection on the leg's law
  (`LegDuration` / `RetreatDuration` with the arm's motion at the scale), its demand read by
  central differences of `ConfigAt` (`ArmDynamics::AlongSegment`).
- So yes: one profile is scaled until its worst instant meets the limit; everywhere else the
  motors run below it.

## Method

- `topp_probe.cc` (`build_probe.sh` builds it; the layout targets are private, so a BUILD file
  is written only for the build, with `--nocheck_visibility`, and removed). `dump`: for every
  move of an arm in a bay, the **planned path itself** (the plan's `Trajectory` at the move's
  own scale), cut at its interior stops into rest-to-rest pieces, on a grid of 0.001 in arc
  length; at each point q'(s) and the signed inverse dynamics split as
  τ = A s̈ + B ṡ² + D ṡ + C, from `mj_inverse` on the torque gate's model (`ArmDynamics`'s:
  physics state, held part rigid on the tool, a pin magazine as 0.5 kg at the tool's site).
- `topp.py`: TOPP-RA (Pham & Pham 2018; own implementation, numpy only): backward controllable
  sets, forward greedy pass, from rest to rest. Constraints at every grid point: |τ_j| ≤ gate ×
  forcerange_j × gear (0.88 KR 210, 0.90 KR 20), |q'_j| ṡ ≤ catalogue speed (track 1.5 m/s).
  Damping (linear in ṡ) is fixed from the previous pass (5 passes). **No acceleration or jerk
  limit** (the task asks torque and speed only).
- Exact check: `topp_probe check` plays each profile every 1 ms through `ArmDynamics::Ratio`
  itself. A move whose peak exceeds the gate (grid misses short blends: up to 0.94 at 8) is
  solved again at gate × gate / peak, up to 4 rounds: every committed TOPP time holds the gate
  exactly (worst 0.881 incl. 1e-3 tolerance; "solved" column = the limit used). That costs
  0.3-1.2 s a bay against the uncorrected solve.
- Joint-speed floor: each waypoint leg at max_j |Δq_j| / ω_j (run 237's reader, re-derived);
  `pathfl_s`, the same on the blended path, agrees within 0.01 s.

## R2: `module_arm_a`, bay 0, seed 1

| plan | moves | planned (settles) | speed floor | TOPP | gain | binding (moves by dominant constraint) |
|---|---:|---:|---:|---:|---:|---|
| v13_m8 (8) | 19 | 90.53 (96.23) | 28.63 | 59.83 | 30.70 (34 %) | j1 torque 13, j2 torque 3, j6 torque 1, j4 speed 2 |
| v13 (9) | 21 | 100.81 (107.11) | 32.47 | 66.98 | 33.82 (34 %) | j1 torque 14, j2 torque 3, j6 torque 1, j4 speed 1, track force 2 |

Per move (planned, floor, TOPP, the two constraints at their limit longest, share of the time):
`results/topp_rover_cell_v13_m8_module_arm_a_bay0.txt`, `results/topp_rover_cell_v13_module_arm_a_bay0.txt`.
The plan's own limit is 0.87 (layout), the gate 0.88: TOPP at 0.87 would be about 0.6 % slower
(time ∝ 1/√limit where torque binds), about 0.3 s a bay (an estimate, not run).

## R3: the other arms, bay 0 at 9

| arm | moves | planned (settles) | speed floor | TOPP | gain |
|---|---:|---:|---:|---:|---:|
| module_arm (rails, KR 210) | 23 | 73.47 (80.37) | 50.24 | 60.87 | 12.60 (17 %) |
| pin_arm_a (KR 20) | 37 | 67.75 (78.85) | 19.72 | 33.54 | 34.21 (50 %) |
| pin_arm_b (KR 20) | 32 | 66.36 (75.96) | 22.60 | 33.95 | 32.40 (49 %) |
| pin_arm_c (KR 20) | 12 | 29.49 (33.09) | 12.68 | 18.07 | 11.42 (39 %) |

Most of these moves are planned at scale 1.00: torque does not slow them today; the plan's
time is the catalogue's acceleration and jerk law, which TOPP does not apply. `module_arm` binds
on joint 1 and track speed; the pin arms on j1/j3 torque and track speed.

## R4: three `module_arm_a` moves in physics (bay 0 at 8, largest gains)

`topp_probe play`: the move alone in the physics model (arm servos of `models/arm.xml`,
`ArmFollower` with lag compensation and model feedforward, the track servo driven as
`physics/physics_arm.cc` does, 0.5 ms step, nothing in contact, module rigid on the tool, 0.5 s
hold after). Each move at the plan's timing and at TOPP's (`results/physics_rover_cell_v13_m8_module_arm_a_bay0.txt`):

| step | timing | s | peak force / limit (axis) | joint error mrad | tool from planned path mm |
|---:|---|---:|---:|---:|---:|
| 93 (to the pallet, empty) | plan | 7.047 | 0.926 (j1) | 0.04 | 0.32 |
| 93 | TOPP | 4.321 | 0.934 (j1) | 0.06 | 0.33 |
| 19 (set module 0) | plan | 6.090 | 0.919 (j1) | 0.04 | 0.39 |
| 19 | TOPP | 3.542 | 0.960 (track), j1 0.955 | 0.07 | 0.40 |
| 108 (set module) | plan | 6.860 | 0.912 (j1) | 0.03 | 0.44 |
| 108 | TOPP | 4.357 | 0.986 (j1) | 0.05 | 0.48 |

The harness agrees with `run_physics` on the plan's timing (step 19's move: 0.912 there,
`docs/rover-cell-v41/physics_rover_cell_v13_m8.txt`; 0.919 here). **The 0.88 gate still holds**:
no axis reaches 1.0 (clipping), but held at the limit for most of a move the physics excess over
inverse dynamics rises to +0.054-0.106 (plan: +0.04-0.05), against the +0.118 the gate was set
from (227), and the margin to clipping falls to 0.014 (step 108, j1). Path error does not grow
(≤ 0.04 mm more); tracking stays under 0.1 mrad, though the profile has acceleration steps.

## R5: a bound on cycle_s (re-time, not re-plan)

`bound.py`: each bay's critical path walked back from bay_out as `tools/time/account.py` does;
with order and waits kept, the span cannot fall by more than the TOPP gains of the moves on
those paths (TOPP run for every arm and bay the paths cross). **A bound, not a forecast**: run
218 found re-time bounds overstated a re-planned gain about tenfold. No re-plan was made: the
planner has no per-segment duration input, and a re-plan needs a code change.

| | moves on paths / bay | gain on the path, s a bay | cycle_s now | cycle_s ≥ |
|---|---:|---:|---:|---:|
| 8, all moves | 41 | 48.05 (module_arm_a 11.79, pin_arm_a 26.61, pin_arm_b 9.64) | 377.11 | **329.07** |
| 9, all moves | 42 | 41.73 (module_arm_a 7.82, pin_arm_a 25.10, pin_arm_b 3.88, pin_arm_c 4.93) | 414.51 | **372.78** |
| 8, only moves slowed by torque today (scale < 1) | | 18.95 | 377.11 | 358.16 |
| 9, only moves slowed by torque today | | 16.25 | 414.51 | 398.26 |

Mix (cycle_8 + cycle_9) / 17: 46.57 now; **≥ 41.28** (−5.28 s a module) with every move
time-optimal under torque and speed alone; **≥ 44.50** (−2.07) from the torque-scaled moves
only, i.e. what remains if the catalogue's accelerations are kept on moves that torque does not
slow. Both exceed the 0.3 s a module threshold by far as bounds; 218's tenfold overstatement
would put a re-planned gain near 0.2-0.5 s a module. Lists: `results/critical_moves_*.txt`,
`results/bound_*.txt`.

## R7 (dropped)

No seed-2 plan of v13_m8 is committed and a re-plan for R7 is outside the task's re-plan
allowance (R5 only): dropped first, as the task orders.

## R8: sketch of the planner change (gain bound at 8 ≥ 5 s a bay)

- Where: `MoveTorqueTimer::Time` (`layout/layout_torque.cc`) would return a TOPP duration
  instead of `LargestScale`'s; the move would carry a time-parameterization (s(t) on a grid)
  instead of one `speed_scale`, so `Segment` (`layout/layout_plan_data.h`), the plan file, the
  replay (`ConfigAt`, `layout/layout_replay.cc`), the torque gate (`AlongSegment`) and physics
  (`SmoothReference`) must all read it: the profile, not the scale, becomes the plan's truth.
  Legs (`MoveTorqueTimer::Leg`) could keep the scale at first.
- The profile must keep the catalogue's acceleration (and a jerk bound, for the servo): add
  them as constraints (TOPP-RA takes linear constraints in s̈, ṡ²; jerk needs a smoothing pass).
  The R5 split shows what is at stake: 18.95 s a bay at 8 from torque-scaled moves alone.
- CPU: the dump costs 5 `mj_inverse` per grid point, about 4 s for module_arm_a's 19 moves
  (≈ 0.2 s a move, 0.001 grid); the 2-variable LPs in C++ would be milliseconds. Today's
  bisection costs about 8 × (duration / 5 ms) `mj_inverse` a move, the same order. So roughly
  +0 to +1 min a 3-bay plan of 600-1,000 s if TOPP is run once per found move; more if run
  for every path try.
- Validate: the gate at 0.88 by inverse dynamics, then `run_physics --bay 0` (R4 says the
  margin to clipping shrinks to ~0.01-0.07).

## Commands (from the repository root)

```
python3 -B docs/rover-cell-topp/planned.py              # planned sums (AC2: 96.23 s, 19 moves)
apt-get install -y python3-numpy                        # topp.py's only need
docs/rover-cell-topp/run.sh /tmp/topp                   # every table: ~25 min, 3 in parallel
# R4, after run.sh (run from the directory build_probe.sh prints):
cd "$(docs/rover-cell-topp/build_probe.sh)" && MODELS_DIR=models LAYOUT_DIR=rover_cell/layouts \
  PLAN_DIR=rover_cell/plans ./topp_probe play rover_cell_v13_m8 module_arm_a 0 \
  /tmp/topp/profiles_rover_cell_v13_m8_module_arm_a_bay0.txt 9 1 12
```

## Files

`topp_probe.cc`, `build_probe.sh`, `topp.py`, `bound.py`, `planned.py`, `run.sh`; `results/`:
`topp_<plan>_<arm>_bay<b>.txt` (per move tables), `bound_<plan>.txt`, `critical_moves_<plan>.txt`,
`physics_rover_cell_v13_m8_module_arm_a_bay0.txt`.
