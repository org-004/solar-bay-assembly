# Line P with its moves rounded (task 442)

`rover_cell_line_p_round` (v59, a candidate) and its twin of 8: line P (v58, chosen) with one
field added, `move_rounding` 0.3 rad (`layout/layout_rounding.h`, `docs/rover-cell-move-rounding/`).
Nothing of the cell is added or moved. Made by
`python3 -I docs/rover-cell-move-rounding/make_round.py rover_cell_line_p` (title then marked
"(task 442)") and `python3 -I rover_cell/bay_count/make_m8.py rover_cell_line_p_round`; its mass
rows are P's (`rover_cell/mass/rows.csv`).

**It qualifies to be chosen by the task's rule**: every gate passes, the fault count is no higher
(0 in 153 against 0 in 153), and set-down error, the joint's room and least clearance are the
same within 0.05 mm. **One load the count does not judge rises**: the carries no longer stop at
their corners, so they swing faster. The held module's peak acceleration rises from 18.2 to
22.1 m/s². The cups' peel moment rises from 310 to 423 N m, and the vacuum force the cups need
so they do not slip rises 5 % dry and 8 % wet. `grip_slip` is left out of the count
(`rover_cell/faults/fault_kinds.csv`).

## Physics follows the blend (R1)

The physics run plays each arm's plan through `PlanPlayer` (`layout/layout_player.h`). Its move
trajectories are `SegmentTrajectory`, which takes the segment's own `rounding`. `SmoothReference`
changes only the legs. `//physics:physics_rounding_test` runs, in physics, the rounded carry of
bay 0 whose blend passes farthest from its corner: module_arm_a's carry of module 3, step 76,
rounding 0.15. The test checks three things on the measured joints:

- The plan's rounded path passes 0.1632 rad (joint space, Euclidean) from the corner. The same
  path unrounded passes through it (0.0000).
- Over 6,257 ticks of the carry in physics, the measured joints come no nearer than 0.1630 rad to
  the corner.
- The measured joints stay within 0.0008 rad of the rounded path.

## Plans (R2): three bays, both types, both seeds, both mixed runs, all verified

| | v58 `rover_cell_line_p` | rounded |
|---|---|---|
| mix, s a module, seed 1 / seed 2 | 16.034 / 16.092 | **15.246 / 15.240** |
| cycle_s at 9 / at 8, seed 1 | 140.44 / 132.14 | 132.96 / 126.22 |
| cycle_s at 9 / at 8, seed 2 | 140.65 / 132.91 | 133.44 / 125.64 |
| mixed runs 999888 / 888999 | 15.649 / 15.786 | **14.820 / 15.013** (exit 0) |
| one bay alone at 9 / 8 | 151.77 / 147.79 s | 143.05 / 138.85 s |
| check rows failed | 0 of 951 | 0 of 951 |
| least clearance (seed 1, 2) | 0.053 | 0.0531, 0.0530 |
| least work clearance | 0.0187 | 0.0187 |
| torque (inverse dynamics) | 0.9112 / 0.93, nut_arm_0 j2 | 0.9112 / 0.93, nut_arm_0 j2 |
| platforms a / b | 5,554.6 / 4,737.2 kg | the same rows |

Mixed runs: `docs/rover-cell-line-mixed/rover_cell_line_p_round_{999888,888999}.txt`, at
(cycle_s × 6) / 51. Seed 2's summaries are in this folder.

Stops inside moves (`python3 -I docs/rover-cell-line-p-round/stops_by_type.py PLAN...`), three
bays. In brackets: stops made while holding a part.

| | module | rail | nut | rivet | all |
|---|---|---|---|---|---|
| v58 at 9 | 150 (73) | 18 (0) | 24 | 12 | 204 (73) |
| rounded at 9 | **11 (5)** | **0** | 3 | 3 | **17 (5)** |
| v58 at 8 | 130 (72) | 18 (0) | 27 | 18 | 193 (72) |
| rounded at 8 | **6 (5)** | **0** | 6 | 0 | **12 (5)** |

## Physics on bay 0 (R3): v58 → rounded, both types

The figures are the same at 9 and at 8 unless two are given (9 / 8).
`python3 -I docs/rover-cell-line-p-round/physics_compare.py A.json B.json` reads the records.

| | v58 | rounded |
|---|---|---|
| steps run / clipped | 131 / 0 and 117 / 0 | 131 / 0 and 117 / 0 |
| module_arm_a, module_arm_b (KR 210, j2, the empty move to the pallet) | 0.9591 | 0.9591 |
| KR 210 worst on a carry (held move, `SBA_SEGMENT_TORQUE`) | 0.9460 | **0.9350** |
| nut_arm_0, nut_arm_1 (KR 20) | 0.9042 | 0.9042 |
| rail_arm_0 / rail_arm_1 (KR 20) | 0.8628 / 0.8632 | 0.8628 / 0.8632 |
| rivet arms (KR 10), worst | 0.8920 / 0.8921 | 0.8920 / 0.8916 |
| set-down along the tube, worst \|mm\| / mean | 0.7459 / −0.017 | 0.7458 / −0.017 |
| set-down across, worst \|mm\| | 0.1077 | 0.1077 |
| least clearance, any step | 0.0530 (module_arm_b's module to rail 3) | 0.0531 (nut_arm_0's nutrunner to rail 2) |
| least clearance, module steps | 0.0530 | 0.0533 / 0.0532 |

The grip's loads and the held module's motion come from `SBA_HELD_LOADS` (`physics/physics_held.cc`;
`held.py`; `held_*.json`). Acceleration and jerk are taken over 10 ms differences of the centre of
mass's velocity. Forces and moments are at the cups, on ticks where the module touches nothing.
"Wet need" is the vacuum force the cups need so they do not slip: shear / 0.25 + pull, at the same
instant (task 411: dry glass 0.5, wet 0.2-0.3).

The carries at 9, v58 / rounded:

| module | arm | carry s | peak a, m/s² | peak jerk, m/s³ | peak shear, N | peak peel, N m | wet need, N |
|---|---|---|---|---|---|---|---|
| 0 | b | 4.35 / 3.04 | 14.5 / 17.2 | 630 / 359 | 540 / 526 | 111 / 278 | 2,428 / 2,368 |
| 1 | a | 4.62 / 3.64 | 18.2 / 17.3 | 922 / 689 | 636 / 611 | 310 / 286 | 2,730 / 2,629 |
| 2 | b | 3.86 / 2.79 | 16.0 / 17.4 | 850 / 312 | 548 / 593 | 147 / 423 | 2,408 / 2,703 |
| 3 | a | 4.96 / 3.12 | 13.6 / 18.4 | 842 / 341 | 607 / 613 | 276 / 383 | 2,560 / 2,691 |
| 4 | b | 4.41 / 2.67 | 11.7 / 22.1 | 719 / 330 | 521 / 486 | 91 / 262 | 2,243 / 2,363 |
| 5 | a | 4.82 / 3.05 | 16.4 / 14.7 | 757 / 426 | 544 / 497 | 239 / 219 | 2,632 / 2,101 |
| 6 | b | 4.21 / 2.79 | 14.2 / 17.0 | 742 / 306 | 544 / 643 | 169 / 158 | 2,355 / 2,744 |
| 7 | a | 5.05 / 3.40 | 13.1 / 19.5 | 1,016 / 727 | 610 / 659 | 259 / 408 | 2,549 / 2,940 |
| 8 | b | 4.52 / 2.50 | 14.5 / 19.6 | 944 / 340 | 520 / 590 | 114 / 168 | 2,388 / 2,449 |
| **worst** | | | **18.2 / 22.1** | 1,016 / 727 | 636 / 659 | **310 / 423** | **2,730 / 2,940** |

At 8, the worst is 18.2 / 22.1 m/s², 922 / 689 m/s³, 636 / 616 N, 310 / 423 N m and
2,730 / 2,703 N. The lift off the pallet, the approach and the hold under the rivets are the same
within 1 % (lift: 402 N shear, the module on its edge; wet need 1,689 N).

So rounding takes out the stop-start jerk on most carries; the worst carry's jerk falls 28 %. It
does this by carrying 30-45 % faster, which raises the peaks that come from speed. Peak
acceleration rises on 6 of 9 carries, and the worst rises 21 %. Peel moments rise and twist rises
22 %. The dry need rises 5 % (1,550 → 1,622 N), the wet need 8 %.

## The fault count (R4): `--slots 7.1x13.5`, seed 1, the same rows

Both counts are 0 in 153 modules (18 bays). v58's record is byte for byte the committed one.
`count_faults` now prints each check's least room over the count (`FaultMargins`, text only; the
record's bytes do not change). The texts are `faults_*.txt`.

| check | limit | v58 | rounded |
|---|---|---|---|
| clearance (C16) | ≥ 50 mm | 53.018 | 52.972 |
| set-down along the tube, physics | joint ±3.65 mm | 0.8690 | 0.8688 |
| set-down across, physics | 3 mm | 0.2311 | 0.2311 |
| joint (hole row to slot), room | 3.65 mm | 1.7975 | 1.7976 |
| gate offset / yaw | 3 mm / 0.15° | 0.9911 / 0.0197 | 0.9914 / 0.0197 |
| rivet tip | 1.4 mm | 0.6552 | 0.6568 |
| nut socket | 1.0 mm | 0.3457 | 0.3449 |
| rail tab across / along | 0.928 / 2.606 mm | 0.7680 / 1.2937 | 0.7680 / 1.2937 |
| rail round | 0.8576° | 0.2387 | 0.2187 |
| motor, KR 210 / KR 20 nut / KR 10 rivet | 1.0 | 0.9591 / 0.9042 / 0.8921 | 0.9591 / 0.9042 / 0.8920 |
| modules' gap | ≥ 0 | 7.611 | 7.611 |

Spread used for "no worse": physics is repeatable byte for byte, so the spread is the plan's,
seed to seed. Least clearance is 0.0531 against 0.0530 m, which is 0.1 mm. The count's clearance
moves 0.046 mm, and every other margin moves ≤ 0.002 mm.

## KR 210 timing (R6)

The KR 210s are timed at 0.86 of their motors. Their worst in physics, 0.959, is the empty move to
the pallet (step 20 at 9). That move is the same in both plans, so rounding gives it no room.
Rounding lowers the carries' worst from 0.946 to 0.935. Timing at 0.88 would scale the empty move
to about 0.959 × 0.88 / 0.86 = 0.981. Physics' excess grows with q̈, so the real figure is
higher. That leaves 0.02 to a clip, which is a worse margin than today's 0.041. The physics
figures do not support raising the timing; nothing here changes it.

## The stops rounding leaves (R7, reported only)

- **module_arm_a, five carries with one stop each** (steps 47, 128, 187, 245, 327 at 9), at turns
  of 64°, 60°, 85°, 102° and 89°. Each is a carry of 3.4-3.7 s against 3.3 s on average. The fix
  is a path searched for its rounded time, not one shortened and then rounded: a change to the
  RRT's cost in `layout/layout_plan.cc`, which is at its line cap. Not done. It would buy at most
  ~0.1-0.3 s a carry on module_arm_a and nothing on the cycle unless module_arm_a binds the stop.
  On loads, the trend here says a carry without its last stop is faster, with higher acceleration
  and grip peaks.
- **The ends of every carry.** The arm rests after the lift (the leg) and for `settle_s` 0.3 s
  before the approach. That is 0.3 s × 9 carries a bay on the two module arms; a bound on the
  saving is ≤ 0.3 s a module, if the module arms bind. Blending the legs into the carry would
  replace the rest with a swing at the place, where set-down error is made. It is not tried here:
  task 438 owns the set-down error.
- **Nut and rivet arms, 3 + 3 stops at 9.** These are empty moves (nut_arm_1 at a 97° turn,
  rounding 0.0094; rivet_arm_0b at 67°, no rounding found free). The nut arms have ~17 s idle a
  stop and the rivet arms ~11 s busy, so these stops buy nothing on the cycle.

## Reproduce

```
bazel run //layout:plan_layout -- rover_cell_line_p_round [--seed 2]          # and _m8; ~3 min each, 4.3 GB
bazel run //layout:plan_layout -- rover_cell_line_p_round --bays 9,9,9,8,8,8  # and 8,8,8,9,9,9; ~7 min
SBA_HELD_LOADS=/tmp/h.csv bazel run //physics:run_physics -- rover_cell_line_p_round --bay 0 --write
python3 -I docs/rover-cell-line-p-round/held.py rover_cell/plans/rover_cell_line_p_round.json /tmp/h.csv
bazel run //physics:count_faults -- rover_cell_line_p_round --slots 7.1x13.5 --threads 4 --write  # ~26 min
```
