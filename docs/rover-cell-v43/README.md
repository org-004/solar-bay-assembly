# v43: a module's set after its rails' sets (task 262)

**v43 (`rover_cell_v15` / `rover_cell_v15_m8`) is registered and chosen.** It is v42 (`rover_cell_v14`)
with one layout field: `order.module_set_after: "rail_sets"`. With it, module_arm_a sets a module
once its two rails are set. Before, it waited until their strap bolts were driven. The mix is
**42.74 s a module on seed 1 (−1.12) and 43.08 on seed 2 (−0.76)**. Every gate passes at both types,
and physics finds no infeasible step on bay 0 at either type.

## The field

`order.module_set_after` (`layout/layout.h`, `WorkOrder`) takes `"rail_bolts"` (the default, the same
as leaving it out) or `"rail_sets"`. It changes what the step that `order.modules_start` gates waits for:

- with `take_ahead`, a module's set;
- with `after_their_rails`, a module's take.

It waits for the sets of rails m and m+1, not their strap bolts. The rule is in one place,
`RailStepBefore` (`layout/layout_plan_stages.h`), and five readers use it:

| reader | where |
|---|---|
| planner (scheduler's needs) | `layout/layout_plan.cc`, `needs_of` |
| planner (the bay that a rail or bolt arm's moves are planned beside) | `ModulesBeside`, `layout/layout_ways.cc` |
| critical path | `layout/layout_critical.cc` |
| verifier (order of work) | `layout/layout_replay.cc` ("before rail k is set") |
| floor | `rover_cell/bound/` needs no change: its `module_set` already waits only for `rail_set` (`bound.md`) |

With `"rail_sets"`, `ModulesBeside` plans a bolt or rail arm's moves beside every module of its stage
that may already be set. Otherwise the bolt arm, which no set waits for any more, would be planned
beside a bay without the modules that are set while it bolts. Under `"rail_bolts"` the result is the
same as before.

The strap bolts still come first wherever 260 and 261 need them. In every v15 plan (both types and
both seeds, all three bays), each bolt ends before its stage's transfer or the release
(`order_check.py` here, run on each plan). Between 6 and 9 module sets of the 27
(24 at 8) start before a bolt of their rails ends, by up to 8.93 s.

### Byte identity with the field absent

New code, `plan_layout <name> --bays 3 --seed 1`:

| plan | sha256 (new) | committed | `cmp` |
|---|---|---|---|
| `rover_cell_v14` | 70bc01d2b967… | 70bc01d2b967… | identical |
| `rover_cell_v14_m8` | b432d6208e17… | b432d6208e17… | identical |

The cards were recomputed with `score_layout rover_cell_v14{,_m8} --write`, and
`git diff rover_cell/scores` is empty. Summaries: `plans/rover_cell_v14*_s1_b3.txt`.

Task 263 (on main after this task was written; `bay/sources.md`, "Holding the tube") adds two
conditions to the rule. The setter must see the rails' roll, and every module must be located in
one order. v15 locates every module of every bay in the order 0, 2, 3, 1, the order 260 to 263
tested (`order_check.py` does not test it; the count is in the report). The setter's sensing is not
in the plan or in physics: a module is planned at its nominal pose, and the arm physics holds the
rails where the plan puts them.

## Plans (three bays, `--threads 3`)

| layout | seed | cycle_s at 9 | cycle_s at 8 | mix (s a module) | Δ mix vs v42 |
|---|---|---|---|---|---|
| v42 | 1 | 390.81 | 354.86 | 43.86 | — |
| v42 | 2 | 390.09 | 355.12 | 43.84 | — |
| **v43** | 1 | **379.47** | **347.14** | **42.74** | **−1.12** |
| **v43** | 2 | 382.01 | 350.31 | 43.08 | −0.76 |

Run 257's seed-1 estimate was −10.84 / −7.47 s (−1.08 a module). It used environment switches and
left the beside rule unchanged. This plan, with the field and the beside rule, gives −11.34 / −7.72.
Every plan is complete with 0 faults, clearance 0.0500 m and joint margin 6.00°.

| per type, seed 1 | v42 | v43 |
|---|---|---|
| s a module at 9 | 43.42 | 42.16 |
| s a module at 8 (the worse type) | 44.36 | 43.39 |
| changeover 9→8 / 8→9 (mixed run 9,9,9,8,8,8,9) | −2.40 / −1.63 | −4.36 / −1.88 |
| `assumed_s` at 9 / 8 (critical, bay 0) | 194.92 / 173.13 | 180.88 / 160.41 |
| `physics_share` at 9 / 8 | 0.8082 / 0.8400 | 0.7915 / 0.8339 |
| physics infeasible steps, bay 0, at 9 / 8 | 0 of 177 / 0 of 160 | 0 of 177 / 0 of 160 |
| `torque_ratio` (pin_arm_b j2) | 0.8900 of 0.90 | 0.8900 of 0.90 |

`physics_share` falls by 0.017 at 9 and 0.006 at 8, although every step still counts. A set now
overlaps a bolt more often, so the counted spans cover less of a shorter bay: 306.42 s of 387.15
(v42: 322.20 of 398.65).

## What binds stage 1 (bay 0, `account_v15*.md`)

At both types, the stage starts on module_arm_a's take and set of module 0, which ends at 50.21 s as
on v42. That arm waits 27.77 s of it for pin_arm_c to take its pin magazine and park. pin_arm_a's
locate and pin chain over modules 0 and 1 follows: 80.31 s at 9 and 83.74 s at 8 (v42: 88.06 /
87.49). Its only wait is 3.0 s for module_arm_a to pass. Then pin_arm_b swages 1/2.

module_arm_a's set of module 2 now waits 6.26 s for rail 3's set (v42: 15.06 s for rail 3's bolt).
Stage 1 ends at 140.06 s at 9 (v42 147.81) and 142.95 s at 8 (v42 146.70).

After each stage's first set, the pin chain holds stages 1 and 2. Stage 2's pin_arm_a waits only
for the first set and for 3.0 to 3.25 s of passing.

## Legs timed by TOPP (R3): not built

A leg (approach or retreat) has no timing of its own in a plan. It is a list of joint-space samples
and a duration, played on the fixed law s(u) = 3u² − 2u³:

- by `ConfigAt` (planner, verifier, torque gate);
- on a cubic spline by `SmoothLegAt` (physics).

Its only torque lever is the uniform speed scale of `MoveTorqueTimer::Leg`. A TOPP-timed leg needs
path speeds on legs: `Segment::path_speed` read for approach and retreat by the player, the
physics spline, `ArmDynamics::AlongSegment`, the verifier's leg checks and the plan file. It also
needs rows that `ToppSolve` does not have, for the legs' Cartesian caps (approach ≤ 1.0 m/s and
6 m/s², retreat ≤ 2.0 m/s and 10 m/s²). And physics' excess over inverse dynamics, which sets each
arm's gate (0.88 / 0.90 / 0.93), was measured on the law's smooth profile, not on TOPP's bang-bang
in torque. Moves needed a 0.1 s ramp and their own fields, 0.87 / 0.86 / 0.89 (240).

That makes it a change to the plan format and to five readers, plus a re-measure of the excess. It
is not an opt-in field. Run 257's ceiling for it is ≤ 7.84 s at 9 and ≤ 7.21 s at 8,
≤ 0.89 s a module.

Task 268 built it as the arm field `leg_time_optimal`, with the legs' limits measured again; registered
as v44 (`docs/rover-cell-v43-legs/`).

## Files

| file | what |
|---|---|
| `make_v15.py` | writes `rover_cell_v15.json` from v14; then `rover_cell/bay_count/make_m8.py rover_cell_v15` |
| `plans/` | `plan_layout --summary` of every plan above, the mixed run and the identity re-plans |
| `physics_rover_cell_v15*.txt` | `run_physics --bay 0 --write` |
| `account_v15*.md` | `tools/time/account.py <plan> --bay 0` |
| `order_check.py` | each plan: module sets that start before a bolt of their rails ends; bolts after their stage's transfer or the release (must be 0) |
