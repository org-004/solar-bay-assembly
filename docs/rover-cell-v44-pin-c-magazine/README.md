# pin_arm_c's magazine at platform b's +Y end, registered on v44 as v45 (task 278)

**v45 `rover_cell_v16_legs` (twin `rover_cell_v16_legs_m8`) is chosen.** It is v44 (`rover_cell_v15_legs`)
with task 267's move (`docs/rover-cell-pin-c-magazine/`): pin_arm_c's pin magazine nest (stock `pins_2`,
item `pin_lane_b`'s `nest_0`) from y −2.3 to y +2.3, its pick point 0.051 m above the nest, and
pin_arm_c's `pins_take` stop from −2.0 to +2.0. Nothing else changed. `make_v16_legs.py` writes the
layout (it runs 267's `make_v16.py` on v44 and names the base in the title); `make_m8.py` writes the twin.

The mix is **42.084 → 41.383 s a module on seed 1 (−0.701)** and **42.19 → 41.42 on seed 2 (−0.77)**.
Every gate passes at both types on both seeds. Physics finds no infeasible step on bay 0 at either type.

## The mix against the base

`plan_layout <name> --bays 3 --seed N --threads 4`. The mixed run is `--bays 9,9,9,8,8,8,9 --seed 1`. The
base figures are v44's (task 268).

| layout | seed | cycle_s at 9 | cycle_s at 8 | s a module at 9 | at 8 | mix | Δ mix |
|---|---|---:|---:|---:|---:|---:|---:|
| v44 `rover_cell_v15_legs` | 1 | 373.55 | 341.89 | 41.505 | 42.736 | 42.084 | — |
| **v45 `rover_cell_v16_legs`** | 1 | **371.25** | **332.26** | 41.250 | 41.533 | **41.383** | **−0.701** |
| v44 | 2 | 374.41 | 342.79 | 41.601 | 42.849 | 42.188 | — |
| **v45** | 2 | **370.23** | **333.96** | 41.136 | 41.745 | **41.423** | **−0.765** |

Every plan is complete with 0 faults: clearance 0.0500 m and joint margin 6.00° (limit 5.0). The
mixed run is complete with 0 faults (least 0.0500 m). Seed 1 reproduces 267's v44 figures to the
centisecond.

| seed 1 | v44 | v45 |
|---|---:|---:|
| worse type | 8 (42.736) | 8 (41.533) |
| changeover 9→8 / 8→9 (s) | −4.26 / −1.50 | −3.76 / −1.00 |
| `s_per_module_six` | 41.905 | 41.204 |
| `assumed_s` (critical, bay 0) at 9 / 8 | 180.95 / 160.35 | 182.50 / 160.60 |
| `physics_share` at 9 / 8 | 0.7855 / 0.8291 | 0.7827 / 0.8272 (seed 2 at 8: 0.8307) |
| physics infeasible steps, bay 0, at 9 / 8 | 0 of 177 / 0 of 160 | 0 of 177 / 0 of 160 (seed 2 at 8: 0 of 160) |
| `torque_ratio` (module_arm_a j2) | 0.8699 of 0.88 | 0.8699 of 0.88 (seed 2 at 8: 0.8700) |
| bound at 9 / 8, mix | 168.07 / 159.16, 19.25 | 168.07 / 159.16, 19.25 |
| least clearance (pin_arm_b at `pins`' nest_1) | 0.0500 m | 0.0500 m |
| work clearance (C16) | 0.0187 m of 0.015 | 0.0187 m of 0.015 |
| pin_arm_c's moved nest, plan / physics | — | 0.0510 m / 0.050990 m (seed 2 at 8: 0.050991) |
| least arm pair (bolt_arm and pin_arm_c) | — | 0.0546 m |

Torque per arm, seed 1 (ratio against limit; at 9 and at 8 where they differ): module_arm j1 0.8691 / 0.88;
pin_arm_a j1 0.8599 at 9, j2 0.8863 at 8 / 0.90; pin_arm_b j2 0.8898 / 0.90; bolt_arm j2 0.8879 / 0.93;
module_arm_a j2 0.8699 / 0.88; pin_arm_c j3 0.8591 at 9, j2 0.8590 at 8 / 0.90. TOPP legs: module_arm_a
j3 0.8695 / 0.88, pin_arm_c j2 0.8600 / 0.87.

## What binds stage 1 now (`account_rover_cell_v16_legs*.md`)

On v44 module 0's take and set held the path from the clamp to 49.72 s, because it waited for
pin_arm_c's magazine take and park. On v45 the path opens on module_arm's take and set of rails 0
and 1. These run from 8.42 to 34.51 s at 9, with 1.8 s waiting for pin_arm_c's park to pass, and to
33.01 s at 8. Next comes module_arm_a's set of module 0, which ends at 42.53 s at 9 and 41.03 s at 8.
- **At 9**, pin_arm_a's locate and pin chain over modules 0 to 2 holds the stage to the transfer at
  135.91 s (v44 138.04 s).
- **At 8**, the same chain ends at 122.56 s, then pin_arm_c's swage 1/3 holds it to 131.63 s (v44
  141.18 s).

The next lever on stage 1's opening is module_arm's rail chain (267's report; out of this task).

## Files

| file | what |
|---|---|
| `make_v16_legs.py` | writes `rover_cell/layouts/rover_cell_v16_legs.json` from v44 |
| `plans/rover_cell_v16_legs_*.txt` | `plan_layout --summary` of the four three-bay plans and the mixed run |
| `plans/score_s2_*.txt` | `score_layout` of the seed-2 plans (scratch `PLAN_DIR`, `SCORES_DIR`), every gate |
| `plans/margins_*.txt` | `plan_layout --margins` of the committed (seed 1) plans |
| `physics_rover_cell_v16_legs*.txt` | `run_physics --bay 0` at 9 and 8 on seed 1 (`--write`), and at 8 on seed 2 |
| `account_rover_cell_v16_legs*.md` | `tools/time/account.py <plan> --bay 0` |
