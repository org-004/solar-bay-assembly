# Line P: one KR 210 a module pallet, one module at a time (task 409, v58)

The owner (2026-12-09): each module pallet has its own arm, which takes one module and sets it;
the one arm with a two-module gripper (lines L to O) can no longer be chosen. Mass in transit is
a gate (each platform at most 10,700 kg, run 413), seconds a module stay a gate (< 18.0 s over
the mix), and the measure is faults (task 410).

Line P is line K's module station (task 319, v52) with what the later lines added:

- **Module station (K's):** two KUKA KR 210 R2700-2 on 1.2 m pedestals, `module_arm_a` on
  platform a at module place 1 and `module_arm_b` on platform b at place 0, each beside its own
  pallet (pallet 0 at (-4.45, -2.004) beside a, pallet 1 at (4.45, -0.86) beside b, K's Uline
  H-2508 stands). Each takes one module at a time with K's one-module vacuum gripper (36 kg),
  turning away from the other place, sets it on its rails and holds it until its two tack
  rivets are set. No arm takes from the other's pallet; neither swings over the other's place.
- **Rivet station (M's, task 368):** four KR 10 R1100-2 at run 332's placement, each with a twin
  battery head (two Huck BV4500-118) on a SCHUNK XY float and a bowl presenter; no compressed
  air; `line.rivet_move_early`. K's tack order (`rivets_held` [[2, 3], [0, 1]]).
- **Rail (run 292, adopted after run 398):** slots 7.1 x 13.5 mm over a caged 24x20x2.5 S700MC
  plate, rivet ABP-4U8-M9, the joint ±3.65 mm along the tube; the line's rail 0.071 kg heavier
  (0.71 kg a bay of 9); each rivet set 3.3 s start to start (K's 3.0 + 292's 0.3, an estimate).
  The bay model (`bay/bay_hardware.h`): `kRailSlotAlongTube` 0.0135, `kModuleRivet`,
  `kRivetBodyDiameter`, `kModuleJointAlongTube` (tested in `//bay:bay_hardware_test`).
- `index_settle_s` 1.15 (run 309); both KR 210s timed at 0.86 of their motors throughout
  (`--limit`), 0.02 under the gate's 0.88 for one module on the flange's axis.

Make and check it (from the repository's root):

    python3 -I docs/rover-cell-line-p/make_line_p.py          # rover_cell/layouts/rover_cell_line_p.json
    python3 -I rover_cell/bay_count/make_m8.py rover_cell_line_p
    python3 -I docs/rover-cell-line-p/rows_p.py [--check]     # P's rows; skids by skid.py on P's wrench data
    python3 -I docs/rover-cell-line-p/compare.py              # the tables below

The wrench data for `skid.py` is `docs/rover-cell-rivet-crosstalk/data/wrench_rover_cell_line_p{,_m8}.csv.gz`
(`base_wrench` on P's committed plans, as that README says).

## Results

| | O (v56) | **P (v58)** |
|---|---|---|
| module arms, gripper | 1 KR 210, two-module | **2 KR 210, one module each** |
| cycle_s at 9 / 8, seed 1 (committed) | 148.10 / 141.83 | **140.44 / 132.14** |
| mix, seed 1 / seed 2 | 17.054 / 17.191 | **16.034 / 16.092** |
| mixed runs 999888 / 888999 | 16.705 / 16.645 | **15.649 / 15.786** (both exit 0) |
| physics bay 0, clips 9 / 8 | 0 / 0 | **0 / 0** (131 / 117 steps) |
| physics KR 210 worst | 0.9883 j3 | **0.9591 j2** (takes) |
| physics_share 9 | 0.912 | 0.881 |
| fault count (task 410, `physics:count_faults`), seed 1 | 65.4 per 1,000 (10 in 153: joints with 7.0 x 9.0 slots) | **0 in 153** (fewer than 3; 7.1 x 13.5 slots, `--slots 7.1x13.5`) |
| torque gate (inverse dynamics) | KR 210 0.8596 of 0.86 | KR 210 0.86 of 0.88; worst against its limit nut_arm 0.9112 of 0.93 |
| least clearance / work clearance | 0.053 / 0.0187 m | 0.053 / 0.0187 m |
| platform a / b | 5,247.3 / 2,407.9 kg | **5,554.6 / 4,737.2 kg** (gate 10,700 each) |
| mass in transit | 7,655.2 kg | 10,291.9 kg |

Mass in transit by platform and category (kg, `rover_cell/mass/rows.csv`):

| category | a | b |
|---|---|---|
| skid | 1,820.0 | 1,774.9 |
| arms | 1,697.0 | 1,297.0 |
| pedestals | 1,145.0 | 925.0 |
| stands and magazines | 321.3 | 226.8 |
| controllers | 192.1 | 161.5 |
| cabling | 155.7 | 141.7 |
| tools | 72.6 | 59.4 |
| feeders | 61.2 | 61.2 |
| sensors | 50.8 | 50.8 |
| power | 39.0 | 39.0 |
| **total** | **5,554.6** | **4,737.2** |

#### Mass in transit, kg

| | O (v56) | P | P − O |
|---|---|---|---|
| **mass in transit, kg** | 7,655.2 | 10,291.9 | +2636.7 |
| platform a | 5,247.4 | 5,554.6 | +307.3 |
| platform b | 2,407.8 | 4,737.2 | +2329.4 |
| skid | 3,131.1 | 3,594.9 | +463.8 |
| arms | 1,917.0 | 2,994.0 | +1077.0 |
| pedestals | 1,365.0 | 2,070.0 | +705.0 |
| stands and magazines | 275.3 | 548.1 | +272.8 |
| controllers | 260.5 | 353.6 | +93.1 |
| cabling | 257.4 | 297.4 | +40.0 |
| tools | 149.9 | 131.9 | -18.0 |
| feeders | 122.4 | 122.4 | +0.0 |
| sensors | 98.6 | 101.6 | +3.0 |
| power | 77.9 | 77.9 | +0.0 |
| basis published | 2,238.3 | 3,771.0 | +1532.7 |
| basis derived | 4,190.7 | 5,248.1 | +1057.4 |
| basis ours | 1,226.2 | 1,272.8 | +46.6 |

#### Complexity

| | K (v52) | O (v56) | P |
|---|---|---|---|
| arms | 10 | 9 | 10 |
| arm models | 3 (2 kr10_r1100_2, 6 kr20_r1810_2, 2 kr210_r2700_2) | 3 (6 kr10_r1100_2, 2 kr20_r1810_2, 1 kr210_r2700_2) | 3 (6 kr10_r1100_2, 2 kr20_r1810_2, 2 kr210_r2700_2) |
| arm axes (6 an arm) | 60 | 54 | 60 |
| module arms / grippers | 2 / module_gripper | 1 / pair_gripper | 2 / module_gripper |
| module pallets | 2 | 2 | 2 |
| rivet feeders | 4 (GAV HF supply units) | 4 (presenters) | 4 (presenters) |

#### The steady stop

| Arm | O (v56) busy / hold / idle, s | P busy / hold / idle, s |
|---|---|---|
| **stop (bay 1, stop 4, index included)** | **27.71** | **26.54** |
| rail_arm_0 | 12.10 / 7.60 / 8.00 | 12.15 / 7.71 / 6.69 |
| rail_arm_1 | 10.30 / 7.75 / 9.66 | 10.29 / 7.73 / 8.52 |
| nut_arm_0 | 9.31 / 0.00 / 18.40 | 9.39 / 0.00 / 17.16 |
| nut_arm_1 | 9.42 / 0.00 / 18.28 | 9.34 / 0.00 / 17.20 |
| module_arm_a | - | 16.76 / 3.73 / 6.06 |
| module_arm_b | - | 16.20 / 3.73 / 6.62 |
| rivet_arm_0a | 10.48 / 0.00 / 17.23 | 11.05 / 0.00 / 15.49 |
| rivet_arm_0b | 10.11 / 0.00 / 17.60 | 11.07 / 0.00 / 15.47 |
| rivet_arm_1a | 9.90 / 0.00 / 17.81 | 10.80 / 0.00 / 15.74 |
| rivet_arm_1b | 9.90 / 0.00 / 17.81 | 11.06 / 0.00 / 15.48 |
| module_arm | 24.28 / 3.43 / 0.00 | - |

#### The KR 210s' worst physics ratio by joint (bay 0)

| joint | module_arm_a rover_cell_line_p | module_arm_b rover_cell_line_p | module_arm_a rover_cell_line_p_m8 | module_arm_b rover_cell_line_p_m8 |
|---|---|---|---|---|
| j1 | 0.9436 (step 76) | 0.9460 (step 122) | 0.9436 (step 76) | 0.9449 (step 41) |
| j2 | 0.9591 (step 46) | 0.9591 (step 20) | 0.9591 (step 46) | 0.9591 (step 20) |
| j3 | 0.8347 (step 127) | 0.9559 (step 121) | 0.8347 (step 116) | 0.8489 (step 41) |
| j4 | 0.9331 (step 47) | 0.5703 (step 30) | 0.9331 (step 47) | 0.5703 (step 30) |
| j5 | 0.8851 (step 104) | 0.9247 (step 41) | 0.9463 (step 101) | 0.9247 (step 41) |
| j6 | 0.9399 (step 104) | 0.6253 (step 21) | 0.9457 (step 101) | 0.6253 (step 21) |

#### C16 gaps of each pallet (m, against 0.050)

| pallet | what | platform a | platform b | bays_out lane | tubes_in lane | the other deck |
|---|---|---|---|---|---|---|
| 0 (-4.45, -2.004, yaw 90) | deck | 0.532 | 4.811 | 2.490 | 5.142 | 7.780 |
| 0 (-4.45, -2.004, yaw 90) | fork strip | 1.651 | 5.930 | 3.610 | 5.950 | 8.900 |
| 1 (4.45, -0.86, yaw -90) | deck | 4.811 | 0.532 | 2.668 | 4.360 | 7.780 |
| 1 (4.45, -0.86, yaw -90) | fork strip | 5.930 | 1.651 | 3.735 | 5.288 | 8.900 |

## The steady stop

No arm is idle for less than 6 s of the 26.54 s stop: the module arms (16.76 / 16.20 s busy, 3.73 s
holding for the tacks) and rail_arm_0 (12.15 s busy, 7.71 s holding its rail) come closest. The
stop is not bound by one arm's loop as O's was (its module arm 0.00 s idle).

## Margins (task 409, R4)

| Margin | Value | Limit | What widening it would take |
|---|---|---|---|
| least clearance (free air), module_arm_a's held module to pallet 0's next module, step 76 | 0.053 m | 0.050 m (C16) | `margins.clearance_m` 0.060 fails 5 checker rows (the rover's heading and ways rows at stage 2 to 3) (screened on a one-bay plan, task 409) |
| least work clearance, rivet_arm_1a's nose to module 4's frame, step 79 | 0.0187 m | 0.015 m (C16) | 0.060 / 0.020 fails 26 rows (first: a KR 10 rivet approach held at its A5 margin): a rivet arm placement rework |
| torque against its limit, nut_arm_0 j2 (inverse dynamics) | 0.9112 | 0.93 (KR 10) | untested: the nut arms' `move_torque_limit` 0.92 lowered and a re-plan; the nut arms are 17 s idle a stop |

The KR 210s are timed at 0.86 against the gate's 0.88 (0.02 bought), and physics reads them at 0.959 at worst against the clip at 1.0 (O: 0.988).
Seconds left under the gate: 1.97 s a module on seed 1, 1.91 on seed 2. Kilograms left: 5,145 on
platform a, 5,963 on b (task 422 adds the truck's axle, height and width).
