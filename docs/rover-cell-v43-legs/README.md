# v44: v43 with its legs timed by TOPP (task 268)

**v44 (`rover_cell_v15_legs` / `rover_cell_v15_legs_m8`) is registered and chosen.** It is v43
(`rover_cell_v15`) with one arm field on every arm: `leg_time_optimal`. The mix is **42.08 s a module
on seed 1 (−0.66) and 42.19 on seed 2 (−0.89)**. Every gate passes at both types on both seeds, and
physics finds no infeasible step on bay 0 at either type.

## The field (R1)

`leg_time_optimal` (arm, number in [0.5, 1], only with `move_torque_limit`; `layout/layout_parts.h`).
Each approach and retreat leg of the arm is also timed by TOPP-RA (`LegToppTime`, `layout/layout_topp.h`),
and the plan plays that timing wherever it is quicker than the leg's law at `move_torque_limit`'s scale:

1. **Path**: the leg's own samples, as physics plays them (`LegSpline`: a cubic spline in s, the fraction
   of the path's joint-space length). The shape of the leg does not change, only its timing.
2. **Knots**: 64 equal intervals of s (`kLegToppIntervals`). There are four `mj_inverse` calls a knot, the
   same coefficients as for moves (`KnotOf`).
3. **Rows**: every joint and the track within the field's fraction of its motor, the track within its
   acceleration, every axis within its datasheet speed. A ninth row and a speed cap hold the working point
   to the leg's caps (approach ≤ 1.0 m/s and 6 m/s², retreat ≤ 2.0 m/s and 10 m/s²). Like the law, the
   ninth row takes the working point to travel `length_m` × s. A move's ninth row is zero and its
   arithmetic is unchanged.
4. **No torque ramp** (`kLegToppRiseS` 0): bang-bang in torque. The law also steps its acceleration at
   both ends. With the moves' 0.1 s ramp, bay 0 at 8 gained 0.57 s; without it, 5.34 s
   (`plans/rover_cell_v15_legs_m8_b1_rise0.1.txt`, `_b1.txt`). The ramp costs 0.1 s on legs of 0.3 to
   0.45 s, about what the profile gains.
5. **Check**: the timed leg is read as the gate reads it (`AlongSegment` on `ConfigAt`, every 5 ms). If it
   is over the limit, it is solved again lower.

The profile is the plan's `Segment::path_speed` on the leg: ṡ at the 65 knots, constant s̈ between them,
`speed_scale` 1. Every reader plays it as follows:

| reader | where |
|---|---|
| planner, player, verifier replay, critical path | `ConfigAt` → `LegToppFraction` (`layout/layout_player.cc`); the critical path reads segment times and the player |
| physics | `SmoothLegAt` (`layout/layout_leg_spline.cc`): the spline at the same fraction |
| inverse dynamics, torque gate | `ArmDynamics::AlongSegment` through `ConfigAt` / `SmoothLegAt` |
| verifier's leg checks | `LegSegmentDuration` (its duration) and `LegToppFault` (path speeds only with the field and `speed_scale` 1; the working point within the caps at every knot) |
| plan file | `path_speed` on the leg (6 decimals); absent otherwise |

The torque gate (`layout/scorecard_torque.h`) holds every leg with path speeds to `LegToppLimitOf(model)`,
apart from the arm's other segments. The card and the gate's basis show it as `leg_*` keys, only when a
plan has such legs. Tests: `//layout:layout_leg_topp_test` (profile, field, v43's legs re-timed within
limit and caps, plan-file round trip) and `plan_replay_test` `LegsTimeOptimal` (the chosen plan passes the
verifier, and fails without the field).

### Byte identity with the field absent (R1, AC4)

New code (`plan_layout <name> --bays 3 --seed 1 --threads 3`), committed plans from main e8435eb:

| plan | sha256 (new) | committed | `cmp` |
|---|---|---|---|
| `rover_cell_v15` | adf261a4bd88… | adf261a4bd88… | identical (no output) |
| `rover_cell_v15_m8` | dde7f381c075… | dde7f381c075… | identical (no output) |

Summaries: `plans/rover_cell_v15*_identity.txt`.

## The gate for these legs (R2)

These are 220's and 240's limits, measured per segment instead of per step: a step mixes TOPP moves and
legs, and its peak says nothing about the leg. `physics_run` appends each segment's peak to
`SBA_SEGMENT_TORQUE`, and `torque_steps --segments` gives each segment's inverse dynamics. Servos are
lifted ×4 (`docs/rover-cell-r1/run228/lift.py`). A segment's physics peak is set against the larger of
its own inverse dynamics and that of the arm's segment before it (`segments.py`). The run is bay 0 at 8
and at 9, seed 1 (the registered plans); no segment clipped.

| model | time-optimal legs: largest excess | limit (1 − excess) | gate's leg limit | law legs | moves |
|---|---|---|---|---|---|
| KR 210 | +0.0549 (module_arm_a step 34 retreat j4), 57 legs | 0.94 | **0.88** (its model's gate) | +0.0722 | +0.1018 |
| KR 20 | **+0.1257** (pin_arm_c step 60 retreat j2: 0.8733 − 0.7476), 131 legs | **0.87** | **0.87** | +0.0468 | +0.1291 |
| KR 10 | none over 5 legs (all ≈ 0) | 1.00 | **0.93** (its model's gate) | +0.0719 | +0.0942 |

- Each leg limit is held at most at its model's gate (0.88 / 0.90 / 0.93), so no leg the old limit
  refused is accepted. The KR 20's 0.87 is below its gate of 0.90. The field is the moves' TOPP figure:
  0.87, 0.86 and 0.89, one hundredth or more under these limits.
- Per step (240's own rule, `results/steps_m8.txt`), the steps holding a TOPP leg read KR 210 +0.1017,
  KR 20 +0.1221 and KR 10 +0.0411. Those are the TOPP moves' peaks, the same as 240's.
- The whole plan at 9 and 8 (`score_layout`): the TOPP legs reach at most KR 210 0.8568, KR 20 0.8598
  and KR 10 0.8605, all inside their limits.

## Plans (three bays, `--threads 3`) and the price (R3)

| layout | seed | cycle_s at 9 | cycle_s at 8 | mix (s a module) | Δ mix vs v43 |
|---|---|---|---|---|---|
| v43 | 1 | 379.47 | 347.14 | 42.74 | — |
| v43 | 2 | 382.01 | 350.31 | 43.08 | — |
| **v44** | 1 | **373.55** | **341.89** | **42.08** | **−0.66** |
| **v44** | 2 | 374.41 | 342.79 | 42.19 | −0.89 |

Every plan is complete, with 0 faults, clearance 0.0500 m and joint margin 6.00°. Every gate passes at
both types on both seeds; the torque gate reads 0.8699 of 0.88 (seed 2 at 8: 0.8700).

| per type, seed 1 | v43 | v44 |
|---|---|---|
| s a module at 9 | 42.16 | 41.51 |
| s a module at 8 (the worse type) | 43.39 | 42.74 |
| changeover 9→8 / 8→9 (mixed run 9,9,9,8,8,8,9) | −4.36 / −1.88 | −4.26 / −1.50 |
| `assumed_s` at 9 / 8 (critical, bay 0) | 180.88 / 160.41 | 180.95 / 160.35 |
| `physics_share` at 9 / 8 | 0.7915 / 0.8339 | 0.7855 / 0.8291 |
| physics infeasible steps, bay 0, at 9 / 8 | 0 of 177 / 0 of 160 | 0 of 177 / 0 of 160 |
| `torque_ratio` (tightest arm) | pin_arm_b j2 0.8900 of 0.90 | module_arm_a 0.8699 of 0.88; pin_arm_b 0.8898 of 0.90 |
| least physics clearance, bay 0 | 0.050014 m | 0.050013 m |

`physics_share` falls by 0.006 at 9 and 0.005 at 8, although every step still counts: the counted spans
cover less of a shorter bay.

### Leg seconds, bay 0 (all arms, summed; not all on the critical path)

| arm | at 9: v43 → v44 (TOPP legs of all) | at 8: v43 → v44 |
|---|---|---|
| pin_arm_a | 27.57 → 22.55 (68 of 68) | 27.85 → 22.62 (66 of 67) |
| pin_arm_b | 23.69 → 19.95 (50 of 57) | 18.19 → 15.14 (42 of 45) |
| pin_arm_c | 6.70 → 5.36 (16 of 16) | 4.93 → 3.97 (12 of 12) |
| module_arm_a | 17.48 → 16.78 (28 of 38) | 15.55 → 15.03 (25 of 34) |
| module_arm | 16.62 → 16.15 (31 of 42) | 14.95 → 14.63 (28 of 38) |
| bolt_arm | 6.66 → 6.53 (5 of 20) | 6.00 → 5.87 (5 of 18) |

### Against run 257's ceiling

257 estimated the ceiling without re-planning, on v42, with legs at the law's full speed: ≤ 7.84 s a bay
at 9, ≤ 7.21 at 8, ≤ 0.89 s a module. Seed 1 realizes −5.92 / −5.25 s (76 % / 73 %), −0.66 a module
(74 %). Seed 2 realizes −7.60 / −7.52 (−0.89, about all of it, within seed noise of ±0.2 a module).
Three reasons it is not more. The pin arms' legs (KR 20, most of the gain) run at their measured 0.86
instead of the law's 0.89. Legs where TOPP is not quicker keep their law (bolt_arm 15 of 20, module arms
about a quarter). Only legs on the critical path count: in bay 0, 11.4 s of leg time saved across the
arms at 9 gives 6.0 s of bay.

## Not done, and a caveat

- The lower bound (`rover_cell/bound/`, `s_per_module_bound` 19.64) still floors a leg by the law,
  max(1.5 L/v, √(6 L/a)). A TOPP leg within the same caps can take 2√(L/a), 18 % less, so v44's bound
  files are no longer strictly a floor. Nothing in the plan comes near the bound.
  Task 273 made it one again: such arms' legs are floored bang-bang (2√(L/a), or L/v + v/a at
  the speed cap); v44's bound 168.07 s at 9, 159.16 at 8, mix 19.25 (`rover_cell/bound/bound.md`).
- A ramp between 0 and 0.1 s was not screened.

## Files

| file | what |
|---|---|
| `make_legs.py` | writes `rover_cell_v15_legs.json` from v15; then `rover_cell/bay_count/make_m8.py rover_cell_v15_legs` |
| `plans/` | `plan_layout --summary` of every plan above: three bays both seeds, the mixed run, the identity re-plans, the two one-bay screens (rise 0.1 and 0) |
| `segments.py`, `offset.py` | R2's per-segment rule; 240's per-step rule split by steps with a TOPP leg (`--plan`) |
| `results/` | lifted physics segments and inverse dynamics per segment for bay 0 at 8 and 9, their summaries (`segments_*.txt`, `steps_m8.txt`), the lifted record at 8 |

```
# R2 (from the repository root; PLAN_DIR with the plan, MODELS_DIR a lifted copy of models/)
SBA_SEGMENT_TORQUE=seg.jsonl bazel-bin/physics/run_physics rover_cell_v15_legs_m8 --bay 0 --json > rec.json
bazel-bin/layout/torque_steps rover_cell_v15_legs_m8 --bay 0 --segments > id.jsonl
python3 -I docs/rover-cell-v43-legs/segments.py seg.jsonl id.jsonl --lifted 4
```
