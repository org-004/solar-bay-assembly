# Task 240: v41's moves timed torque-optimally inside the planner

Base: main b18f425 (v41 `rover_cell_v13` / `rover_cell_v13_m8`). Task 238 (`docs/rover-cell-topp/`)
timed v41's moves time-optimally on their own paths and bounded the mix at 41.34 s a module (−5.22).
This task does it inside the planner and re-plans v41 with it.

**Headline.** With the new opt-in arm field `move_time_optimal`, v41 re-planned gives **44.71 s a
module at seed 1 (−1.86 against 46.57)** and **44.72 at seed 2 (−1.90 against 46.62)**: 398.28 s at 9
and 361.74 s at 8 (seed 1), every plan verified complete, every arm under its torque gate, and in
physics every step of bay 0 at 8 at most **0.9812** of its motors unclipped. It realizes **36 %** of
238's bound: 238 left the track free of its acceleration and played bang-bang torque, and physics
shows neither holds (below).

## The field (R1)

`move_time_optimal` (arm, number in [0.5, 1], only with `move_torque_limit`; `layout/layout_parts.h`):
each of the arm's moves is timed along its own path (the `Trajectory` the planner already builds:
straight pieces, smoothstep blends, stops) by `layout/layout_topp.{h,cc}`:

1. **Knots** (`Trajectory::Knots`, `arm/path_timing.h`): each piece cut into equal intervals, a
   line's ≤ 0.004 rad (m on the track), a blend's 16; rest at the ends and at the corners the path
   stops at.
2. **Coefficients**: τ = a s̈ + b ṡ² + d ṡ + c from `ArmDynamics` (`mj_inverse`, the held part
   rigid, the same model as the torque gate), four calls a knot; and an eighth row, the track's
   acceleration q'₇ s̈ + q''₇ ṡ² within the layout's `track.accel`.
3. **TOPP-RA** (238's `topp.py` two passes, ported to C++, `ToppSolve`): every joint and the track's
   force within `move_time_optimal` × the motor's limit, every axis within its datasheet speed.
4. **Torque-rate limit** (`ToppSmoothed`): the profile s(t) averaged over the last `jerk_rise_s`
   (0.1 s, the plan's own ramp): the path acceleration ramps over 0.1 s instead of switching in one
   sample. Where the average cuts through a narrow dip of the fastest profile (a tight blend) and
   asks too much, the fastest profile is capped over the stretch the average reaches and solved
   again (`ToppSmoothPart`, ≤ 30 times).
5. **Check**: the timed move is read by `AlongMove` every 5 ms (the gate's own reading); over the
   limit, it is solved again a little lower. A move that still cannot be timed (one of 414 moves, at
   seed 2 at 9: gravity over the lowered limit) is timed by `move_torque_limit`'s one scale.

The profile is the plan's: `Segment::path_speed` (ṡ at each knot, 6 decimals, `"path_speed"` in the
plan file). Every reader plays it through `SegmentTrajectory` (`layout/layout_player.h`): the player
and so physics' reference, `ConfigAt` (scheduler, verifier replay), `SegmentMoveDuration` (verifier),
`AlongSegment` (torque gate). The verifier faults path speeds on an arm without the field. Legs keep
`move_torque_limit` (R7 not done). Off by default: `rover_cell_v13` re-planned at seed 1 with this
code is byte-identical to the committed plan (`cmp`), cycle_s 414.51.

Test: `//layout:layout_topp_test` (the solver against a bang-bang closed form, the profile played
exactly at its knots, the field read and refused, v41's first module_arm_a moves re-timed under 0.87
and through the plan file).

## The gate for these profiles (R2)

220's method (`offset.py`, this directory's copy of 228's with pin_arm_c; servos lifted ×4 by
`docs/rover-cell-r1/run228/lift.py`; the track's 6 kN servo is not lifted), bay 0 at 8, seed 1.
Physics peak = largest |force| / vendor limit over the steps, unclipped (`results/gate_variants.txt`).

| variant | one_bay_s | KR 210 peak / excess | KR 20 peak / excess | KR 10 peak / excess |
|---|---|---|---|---|
| field off (v41) | 384.75 | | | |
| A bang-bang, limits 0.87 / 0.89 / 0.92, track free | 338.23 | 1.0336 / +0.165 | 1.1552 / +0.348 | 1.2428 / +0.590 |
| B A smoothed over 0.1 s | 348.86 | 0.9784 / +0.109 | 1.0948 / +0.326 | 1.0396 / +0.705 |
| C B, track within its acceleration | 369.06 | 0.9708 / +0.102 | 1.0112 / +0.122 | 0.9244 / +0.091 |
| D C over 0.05 s, KR 20 0.86, KR 10 0.89 | 363.06 | 1.0008 / +0.165 | 1.0000 / +0.141 | 0.9264 / +0.116 |
| **E C, KR 20 0.86, KR 10 0.89 (chosen)** | **368.97** | **0.9708 / +0.102** | **0.9812 / +0.122** | **0.9244 / +0.091** |

- Bang-bang profiles (A) fail on every model, as 238 found for the KR 210 (+0.07..+0.13), and worse
  on the small arms. Most of A's and B's excess is the track: TOPP drove it at up to ~9 times the
  layout's 1.5-2.0 m/s² (238 did not hold it), and its servo met 6 kN in physics. Holding the track to
  its acceleration (C) costs 20 s a bay at 8 and removes it.
- Gates for these profiles (1.0 − largest excess, rounded down): **KR 210 0.89** (+0.1017,
  module_arm j1 step 5), **KR 20 0.87** (+0.1221, pin_arm_b j1 step 36), **KR 10 0.90** (+0.0907,
  bolt_arm j2 step 66). The field is set one hundredth below: 0.87 (KR 210, also its old gate 0.88's
  planner value), 0.86, 0.89. The scorecard's gates (0.88 / 0.90 / 0.93) are unchanged; the plans pass
  them (legs at 0.89 on the KR 20s set their 0.8900).
- R2 on the three-bay plan at 8, seed 1, bay 0 (E, `results/physics_lifted_*`): 151 steps, 0
  clipped, every step ≤ **0.9812** (pin_arm_b step 36 j1); 150 counted, the one not counted is v41's
  own step 20 (pin magazine take, clearance 0.049982 m against 0.050, as v41).

## Screens (R3): bay 0, seed 1

| type | field off | field on | change | stages off (s) | stages on (s) |
|---|---|---|---|---|---|
| 9 | 418.53 | 406.12 | −12.41 | 149.84 / 114.04 / 127.58 | 142.40 / 114.11 / 122.53 |
| 8 | 384.75 | 368.97 | −15.78 | 149.11 / 118.03 / 90.53 | 141.29 / 114.00 / 86.60 |

## Three bays (R4), field on (`rover_cell_v13_topp`, `rover_cell_v13_m8_topp`)

| seed | cycle_s at 9 (v41) | cycle_s at 8 (v41) | mix s a module (v41) | change | worse type | verifier | torque gate, tightest |
|---|---|---|---|---|---|---|---|
| 1 | 398.28 (414.51) | 361.74 (377.11) | **44.71** (46.57) | **−1.86** | 8: 45.22 | complete, no fault, both | pin_arm_b 0.8900 / 0.90 pass |
| 2 | 398.22 (414.75) | 362.10 (377.86) | **44.72** (46.62) | **−1.90** | 8: 45.26 | complete, no fault, both | pin_arm_b 0.8900 / 0.90 pass |

- 238's re-time bound was −5.22 a module: this realizes 1.86 (36 %). Of 238's bay-0 gain at 8
  (47.78 s on the walked path) a time-optimal plan keeps 46.52 s bang-bang with the track free (A);
  the 0.1 s torque ramp takes about 11 s of it and the track's acceleration 20 s.
- Checker: the planner checks each layout before planning (it refuses one that fails); the
  candidates' checker reports are weekly (`bazel/check_reports.bzl`).
- Planner wall time, three bays, alone on 4 cores: off 14:47 (v41 at 9, seed 1); on 11:58 (9, s1),
  15:44 (8, s1), 16:10 (9, s2), 11:14 (8, s2). Peak RSS 3.4-3.8 GB. The TOPP costs a few seconds a
  plan; the spread is the planner's own.
- Plans grow 2.4 times (bay 0 at 8: 0.77 → 1.88 MB) with the path speeds; none is committed.

## Files

| file | what |
|---|---|
| `offset.py` | 228's excess rule with pin_arm_c, and each arm's unclipped physics peak |
| `screen.sh`, `gate.sh`, `count.py`, `physsum.py` | the runs: plan (+ torque_steps, lifted physics, offset); the gate over every bay; moves timed time-optimally; a record's least clearances and peaks |
| `results/summary_*.txt` | `plan_layout --summary` of every plan above (`_b1`: bay 0; `_s1`, `_s2b`/`_s2`: three bays) |
| `results/torque_steps_all_*.jsonl` | `torque_steps` over every bay of each three-bay plan |
| `results/physics_lifted_*`, `results/torque_steps_rover_cell_v13_m8_topp_s1_bay0.jsonl` | R2's record and its inverse dynamics |
| `results/gate_variants.txt` | `offset.py` on the five variants above |

```
# R2 (from the repository root; PLAN_DIR holding the plan as rover_cell_v13_m8_topp.json, MODELS_DIR a lifted copy)
python3 -I docs/rover-cell-topp-plan/offset.py docs/rover-cell-topp-plan/results/physics_lifted_rover_cell_v13_m8_topp_s1_bay0.json \
    docs/rover-cell-topp-plan/results/torque_steps_rover_cell_v13_m8_topp_s1_bay0.jsonl --lifted 4 --all-arms
```
