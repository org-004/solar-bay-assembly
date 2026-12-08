# The small arms' tracks at makers' figures, registered on v45 as v46 (task 270)

**v46 `rover_cell_v17_legs` (twin `rover_cell_v17_legs_m8`) is chosen.** It is v45 (`rover_cell_v16_legs`)
with task 264's remedy (`docs/rover-cell-small-tracks/`) and pin_arm_b's magazine stand-off:

- every track at Güdel's published figures (run 249): TMF-3 under the KR 210s (2.5 m/s, 3 m/s², carriage
  380 kg, 10,545 N), TMF-1 under the KR 20s and the KR 10 (3.0 m/s, 8 m/s², 78 kg, 4,350 N);
- the four small arms opted in to `move_servo_inertia` and their tracks to `track.overtravel_m` 0.01;
- pin_arm_b's magazine pick (stock `pins_1`) 0.051 m above its nest instead of 0.050 (R2), as `pins`
  (248) and `pins_2` (267) already were. No nest moved; pin_arm_c's nest stays at +Y.

`make_v17_legs.py NAME r1|r2|r3` writes the layouts (r2 is v46); `make_m8.py` writes the twins.
`excess_arm.py` is R6's per-arm reading of 228's rule.

The mix is **41.383 → 39.438 s a module on seed 1 (−1.946)** and **41.423 → 39.398 on seed 2 (−2.025)**.
Every gate passes at both types on both seeds. Physics finds no infeasible step on bay 0 at either type.

## R1-R3: the mix against the base

`plan_layout <name> --bays 3 --seed N --threads 4`; the mixed run `--bays 9,9,9,8,8,8,9 --seed 1`.

| layout | seed | cycle_s at 9 | cycle_s at 8 | s a module at 9 | at 8 | mix | Δ mix |
|---|---|---:|---:|---:|---:|---:|---:|
| v45 `rover_cell_v16_legs` (base) | 1 | 371.25 | 332.26 | 41.250 | 41.533 | 41.383 | — |
| R1 `rover_cell_v17_r1` (remedy only) | 1 | 349.24 | 321.20 | 38.805 | 40.150 | 39.438 | −1.946 |
| **R1+R2 v46 `rover_cell_v17_legs`** | 1 | **349.24** | **321.20** | 38.805 | 40.150 | **39.438** | **−1.946** |
| v45 (base) | 2 | 370.23 | 333.96 | 41.136 | 41.745 | 41.423 | — |
| R1 | 2 | not planned | not planned | — | — | — | — |
| **R1+R2 v46** | 2 | **348.36** | **321.40** | 38.707 | 40.175 | **39.398** | **−2.025** |
| R3 (KR 210s opted in too) | 1, 2 | not planned | not planned | — | — | — | — |

- R1 and R1+R2 plan identically at seed 1 to the centisecond; the stand-off only lifts the plan's least
  clearance from 0.0500 m (pin_arm_b at `pin_lane`'s nest_1) to 0.0510 m. R2 is in v46 (no cost, no
  gate worse). R1's seed-2 plans were lost to OOM kills (several heavy jobs at once) and not re-run.
- R3 was dropped for time, as the task's drop order allows: the KR 210s are not opted in.
- Every v46 plan is complete with 0 faults: clearance 0.0510 m, joint margin 6.00° (limit 5.0), arm pair
  0.0546 / 0.0537 m at 9 / 8 (seed 2 0.0546 / 0.0546). The mixed run is complete, least 0.0510 m.

| seed 1 | v45 | v46 |
|---|---:|---:|
| worse type | 8 (41.533) | 8 (40.150; seed 2 40.175) |
| changeover 9→8 / 8→9 (s) | −3.76 / −1.00 | −2.11 / −1.16 |
| `s_per_module_six` | 41.204 | 39.265 |
| `assumed_s` (critical, bay 0) at 9 / 8 | 182.50 / 160.60 | 183.85 / 166.13 |
| `physics_share` at 9 / 8 | 0.7827 / 0.8272 | 0.7564 / 0.7980 (seed 2 at 8: 0.7992) |
| physics infeasible, bay 0, at 9 / 8 | 0 of 177 / 0 of 160 | 0 of 177 / 0 of 160 (seed 2 at 8: 0 of 160) |
| `torque_ratio` | 0.8699 of 0.88 | 0.8696 of 0.88 (seed 2: 0.8699, module_arm_a j1) |
| bound at 9 / 8, mix | 168.07 / 159.16, 19.25 | 168.02 / 159.13, 19.24 |
| work clearance (C16) | 0.0187 of 0.015 | 0.0187 of 0.015 |

`physics_share` falls because the bay is shorter while the uncounted dwell, drive and transfers are not.

## Clearance at each pin nest (R2), plan / physics, seed 1

| nest (arm) | R1 at 9, plan / physics | v46 at 9, plan / physics | v46 at 8, plan / physics | v46 seed 2 at 8, physics |
|---|---|---|---|---|
| `pin_lane` nest_0 (pin_arm_a) | 0.0510 / 0.050982 | 0.0510 / 0.050982 | 0.0510 / 0.050982 | 0.050982 |
| `pin_lane` nest_1 (pin_arm_b) | **0.0500 / 0.050018** | 0.0510 / 0.051017 | 0.0510 / 0.051017 | 0.051017 |
| `pin_lane_b` nest_0 (pin_arm_c) | 0.0510 / 0.050995 | 0.0510 / 0.050995 | 0.0510 / 0.050995 | 0.050994 |

R1's physics at 8 was not run (the task's drop order).

## Torque per arm, tracks and following error (v46, seed 1)

Gate (inverse dynamics, the opted-in arms with h·kv·q̈) against limit; at 9 and 8 where they differ.

| arm | moves | TOPP legs | physics peak, bay 0 at 9 / 8 |
|---|---|---|---|
| module_arm (KR 210) | j1 0.8691 / 0.88 | j3 0.8568 (8: 0.8520) / 0.88 | j1 0.9778 / 0.9785 |
| module_arm_a (KR 210) | j2 0.8696 / 0.88 | j3 0.8695 / 0.88 | j1 0.9647 / 0.9710 |
| pin_arm_a (KR 20) | j2 0.8865 at 9, j1 0.8881 at 8 / 0.90 | j2 0.8598 / 0.87 | j2 0.8963 / 0.8965 |
| pin_arm_b (KR 20) | j2 0.8810 / 0.90 | j2 0.8593 / 0.87 | j2 0.8874 / 0.8876 |
| pin_arm_c (KR 20) | track 0.8592 / 0.90 | j2 0.8595 / 0.87 | track 0.8625 / 0.8625 |
| bolt_arm (KR 10) | j2 0.8897 / 0.93 | — | j1 0.8924 / j2 0.8906 |

Tracks in physics (both types): small tracks ≤ 3,752 N of 4,350 (0.8625), following error ≤ 0.064 mm;
module_arm 6,531 of 10,545 N (0.619), 0.36 mm; module_arm_a ≤ 6,173 N (0.585), 0.068 mm.

## What binds stage 1 (`account_rover_cell_v17_legs*.md`)

- **At 9:** module_arm's take and set of rails 0 and 1 (8.42 → 31.96 s), module_arm_a's set of module 0
  (→ 39.58 s), then pin_arm_a's locate and pin chain over modules 0-2 to the transfer at 126.44 s
  (v45 135.91 s).
- **At 8:** the same opening to 39.58 s, pin_arm_a's chain to 123.34 s, then pin_arm_b's swage 1/2 to
  131.87 s (v45: pin_arm_c's swage 1/3 to 131.63 s).

## R6: the torque gate against physics for the opted-in arms (P1 evidence; no limit changed)

v46's committed seed-1 plan at 9, bay 0, every joint servo lifted ×4 (`docs/rover-cell-r1/run228/lift.py`, `MODELS_DIR`),
read by 228's rule against the gate's own inverse dynamics (`torque_steps --bay 0 --smooth-legs`), joints
only (the tracks were not lifted). `excess/excess_arm.txt`, `excess/excess_model.txt`.

| arm (model) | opted in | gate's figure, bay 0 | physics unclipped, bay 0 | largest excess (step axis) | 1.0 less it | limit now |
|---|---|---:|---:|---|---:|---:|
| pin_arm_a (KR 20) | yes | 0.8865 (24 j2) | 0.8964 (31 j2) | +0.0147 (29 j1) | 0.98 | 0.90 |
| pin_arm_b (KR 20) | yes | 0.8814 (103 j2) | 0.8872 (103 j2) | +0.0252 (44 j4) | 0.97 | 0.90 |
| pin_arm_c (KR 20) | yes | 0.8591 (183 j1) | 0.8616 (183 j1) | +0.0113 (60 j2) | 0.98 | 0.90 |
| bolt_arm (KR 10) | yes | 0.8897 (66 j2) | 0.8924 (76 j1) | +0.0034 (124 j5) | 0.99 | 0.93 |
| module_arm (KR 210) | no | 0.8698 (7 j2) | 0.9776 (178 j1) | +0.1087 (178 j1) | 0.89 | 0.88 |
| module_arm_a (KR 210) | no | 0.8693 (79 j1) | 0.9648 (108 j1) | +0.0957 (108 j1) | 0.90 | 0.88 |

Per model the rule gives **KR 20 0.97** (the least of its three arms) and **KR 10 0.99** once the term is
counted, against today's 0.90 and 0.93: the gate's figure of an opted-in arm is physics' to within 0.025.
The KR 210s, not opted in, read +0.1087 (0.89), within their 0.88. No limit is changed here.

## Files

| file | what |
|---|---|
| `make_v17_legs.py` | the layouts r1, r2 (v46), r3 |
| `plans/*_b3.txt`, `plans/rover_cell_v17_legs_mix_s1_b7.txt` | `plan_layout --summary` of every plan and the mixed run |
| `plans/score_s2_*.txt` | `score_layout` of the seed-2 plans, every gate |
| `plans/margins_*.txt` | `plan_layout --margins` of v46 and R1 at both types (seed 1) |
| `physics/physics_*.txt` | `run_physics --bay 0`: v46 at 9 and 8, seed 2 at 8, R1 at 9 |
| `excess/`, `excess_arm.py` | R6 |
| `account_*.md` | `tools/time/account.py` of v46's seed-1 plans |
