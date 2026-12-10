# Line Q with SAXM cups (task 484)

Line Q (task 430, v60) with task 471's winning cups: each module arm's `module_gripper` holds the
module on **16 Schmalz SAXM 100 ED-85 bell cups** (10.01.19.00009, 412 N at -0.6 bar, 111.1 mm,
33.8 g) in place of 16 SAB 100 bellows cups (190 N). Study and grip model:
`docs/rover-cell-wet-grip/README.md` (task 471).

    python3 -I docs/rover-cell-line-q-saxm/make_line_q_saxm.py   # rover_cell/layouts/rover_cell_line_q_saxm.json
    python3 -I rover_cell/bay_count/make_m8.py rover_cell_line_q_saxm

## The cups are the gripper's own data

A tool may carry `cups` (`layout/layout_parts.h`, read in `layout/layout_read.cc`): part, `along` x
`across` cups at `pitch_along_m` x `pitch_across_m` about the working point, each holding `force_n`,
`mass_kg`, basis and source. The fault count (`physics/fault_wind.cc`, `WindAndCups`) uses the
taking arm's gripper cups when its tool has them, else `rover_cell/faults/captures.csv`'s cup rows
(16 SAB 100: every older layout counts as before). A `--capture` of a cup row on a layout whose
gripper carries cups is refused. Here: 4 x 4 at 0.297 x 0.112 m, 412 N. The tool's `cups` box is
the cups' extent at those pitches, 1.003 x 0.448 m (Q's: 1.0 x 0.44), inside the 1.2 x 0.6 m plate;
the gripper's mass (36 kg, ours) is Q's. Mass rows: one row of 16 SAXM 100 at Schmalz's 33.8 g a
platform (+0.54 kg each); `docs/site-cost/prices.csv` `saxm_cup` (price ours).
Tests: `//physics:fault_table_test` (`TheGrippersOwnCupsComeBeforeTheCaptures`),
`//layout:cell_mass_test` (`LineQSaxmIsLineQWithItsGrippersCups`).

## Figures (seed 1 unless said; committed plans, cards, physics and count)

| | Q (v60) | Q with SAXM cups |
|---|---|---|
| cycle_s, bay of 9 / 8 | 142.42 / 135.90 | 143.13 / 135.93 |
| s a module over the mix (< 18.0) | 16.372 | 16.415 |
| seed 2: bay of 9 / 8, mix | 141.88 / 134.54, 16.260 (twin before task 464) | 141.88 / 134.38, 16.251 |
| mixed runs 999888 / 888999, s a bay | 135.14 / 135.37 (twin before task 464) | 135.77 / 135.69 |
| platforms a / b (<= 10,700 kg) | 7,104.9 / 6,287.5 | 7,105.5 / 6,288.1 |
| least clearance, plan (C16 50 mm) | 53.1 mm | 53.1 mm (seed 2 53.0) |
| motor torque ratio (worst, limit) | 0.9112 / 0.93 | 0.9112 / 0.93 |
| physics_share | 0.878 | 0.869 |
| fault count, 153 modules | 51 (333.3 / 1,000; 419's model, wet 0.15) | **0** (fewer than 3 in 153) |
| most friction a take needs, dry / wet takes | - | 0.1769 / 0.1761 (wet floor 0.20, dry 0.5) |

Q under 471's model and share with its SAB 100 cups: 32 in 153, 209.2 per 1,000
(`docs/rover-cell-wet-grip/counts/Q_base.txt`, not recounted here).

The seconds: the replan of Q on this tree is byte for byte its committed plan; this layout's plan
differs by +0.70 s on the bay of 9, all in two moves of module_arm_b (set module 6 +1.01 s, set
module 8 +0.89 s) while it holds a module, where the module and plate enclose the cups' box. It is
the planner's path search taking another draw on changed geometry, not a cost of the cups: the bay
of 8 is +0.03 s, and at seed 2 the bay of 9 plans to the same 141.88 s as Q's. The twin is made by
task 464's `make_m8.py` (the 9's grips, hold_3/hold_7), as Q's twin is now; with the twin made
before 464 the mix was 16.380 at seed 1 and 16.223 at seed 2, and the count the same 0.

## The count (`rover_cell/faults/rover_cell_line_q_saxm.json`)

`count_faults rover_cell_line_q_saxm --slots 7.1x13.5 --write`, seed 1, 18 bays, 153 modules (35
takes on wet glass, the table's draws; task 428's tube hole scatter and level rail hold included),
~27 min at 4 threads. Faults by cause: none (hole kinds: 0 pins_across, 0 rail_roll, 0 joint_closed,
0 rail_tab_unseated). The tightest hole margin: a rail's tab across 0.8686 of 0.9282 mm. Tightest
margins: module_arm_a's motor 0.9662 of its limit (set module 3), module_arm_b 0.9591 (take module
0), physics clearance 52.24 mm against 50 (bay 1 of 8, set module 5). Dry safety 0.5 / 0.1769 =
2.83 (Schmalz's 1.5); wet at Schmalz's lowest 0.20: 1.13.

Line P recounted on the same tree (`rover_cell/faults/rover_cell_line_p.json`, task 471's model and
share 0.1214, P's SAB 100 cups): 30 in 153, 196.1 per 1,000 (was 49, 320.3 under 419's), every one
a `grip_slip` on wet glass; most friction needed 0.388 dry, 0.372 wet.

## Ours, said so

The cups' pitches (0.297 along as Q's; 0.112 across), the gripper's 36 kg and envelope, the cups'
price. The cups' friction on wet AR-coated module glass is Schmalz's generic 0.2-0.3: the bench
test of task 471's README (R4) would confirm it.
