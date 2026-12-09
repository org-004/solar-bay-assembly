# Line M: line L with KR 10 rivet arms and battery rivet heads on a float (task 368)

Line M is line L (task 331, v53) with its rivet station made lighter by three studies:

- **Rivet arms:** four KUKA KR 10 R1100-2 in place of L's four KR 20 R1810-2. They use run 332's
  placement: 1.08 m out, base 0.90 m, yaw 0°/180° (branch `org/332-find-a-lighter-rivet-arm`,
  7770a96). The load row reads the data sheet's payload diagram (`ArmModel::payload_curves`,
  `CurveHolding`, merged here from that branch).
- **Rivet heads:** each arm carries a twin battery head, two Huck BV4500-118 (run 350's `BAT2`,
  branch 007a90e). Each nose is loaded with a loose rivet from a bowl presenter beside the arm
  while the arm waits. There is no supply unit, hose package or compressed air.
- **Float:** a SCHUNK AGE-F-XY-063-1 XY float (±4 mm, 0.78 kg; run 349, branch 12199c9) is built
  into each head's mount, not stacked under the head.

To make the layout pair, the mass rows and the tables below (run from the repository's root):

    python3 -I docs/rover-cell-line-m/make_line_m.py          # rover_cell/layouts/rover_cell_line_m.json
    python3 -I rover_cell/bay_count/make_m8.py rover_cell_line_m
    python3 -I docs/rover-cell-line-m/rows.py [--check]      # M's rows in rover_cell/mass/rows.csv, skids by skid.py
    python3 -I docs/rover-cell-line-m/compare.py              # the tables below
    python3 -I docs/rover-cell-line-m/crosstalk_m.py          # run 349's check on M's plans (data: its docstring)

## Head and arm chosen, and why

| Head (run 350) | kg on the arm with the float | Centre on the axis | KR 10 diagram (332's reading) | Verdict |
|---|---|---|---|---|
| **BAT2: 2 × BV4500-118, twin mount** | **8.28** (2 × 2.5 tool, 2 × 0.5 nose, 1.5 mount, 0.78 float) | **0.103 m** (the layout's boxes, the checker's rule); 0.120 m by the parts' masses (ours) | **9 kg curve: 9.0 kg, Lz 0.133 m on the axis: passes** | **chosen**: the head 350 recommends, and Huck names it for the ¼ in Auto-Bulb |
| BAT2 with the float stacked (47 mm) | 8.28 | 0.163 m (ours) | fails the 9 kg curve | the float goes in the mount |
| BAT2-H: Honsel twin | 6.28 | — | 7 kg curve | not chosen: Honsel publishes only the class, not the ABP-4U8 |
| BAT1: one BV4500-118 | 4.78 | — | rated 5 kg | not chosen: +1.14 s a module (350's bound) on L's 17.87 s crosses 18.0 |

The KR 10 carries the BAT2 head with the float inside its published diagram. So the KR 20 was not
needed, and the KR 10 is the lightest arm that reaches every rivet place. Every check row passes,
and the 64 placement corners pass. The load row reads:

    8.2800 kg, limit 9.0000, inside the payload diagram's 9.0 kg curve (Lz to 0.133 m on the axis)

The head is modelled as follows:

- The mount with its float is a 120 × 120 × 50 mm box.
- The two tools stand either side of the flange's axis in a 100 × 160 × 150 mm box, up to 0.20 m.
- The working nose is drawn on the axis, 16 mm square, up to 0.30 m.
- The tack is set by one tool and the finish by the other after an A6 half turn. That turn is not
  modelled. By 350's rule it takes 0.92 s (1.5 × 180°/speed + 0.3 s), which is inside the
  planned tack-to-finish move (1.06 s).

## The planner lever: the tack move during the set (`line.rivet_move_early`)

| Plan | cycle_s at 9 | at 8 | s a module (mix) |
|---|---|---|---|
| L (v53) | 153.35 | 150.38 | 17.866 |
| M with KR 10 arms, as L plans | 154.61 | 151.55 | **18.009** (over the gate) |
| **M with `rivet_move_early`** | **149.64** | **145.98** | **17.390** |

With KR 10 arms the stop's end is bound by the rivet chain: tack, release, then finish. The KR 10's
legs (approach 0.43 s and retreat 0.40 s, against the KR 20's 0.31 and 0.24) and its moves are
torque-timed with 8.28 kg on the arm. They cost +1.26 s a bay at 9 and +1.17 s at 8.

`rivet_move_early` is an optional line field that needs `rivet_arms`:

- **Planner:** a rivet step may start its move to the approach pose before its module's set has
  ended. The step's `Need` lead is the length of that move (`layout_plan.cc`), so the arm rises
  into the hole as the set's work ends.
- **Verifier:** R21 counts such a step from its approach (`layout_replay.cc`).
- **Scorecard:** its critical path walks from that move to the set's work (`scorecard_process.cc`).

The module arm's hold for the tacks falls from 4.49 to 3.43 s a stop, and the lever takes 0.62 s a
module back. The other two levers the task names were not needed: pallets that shorten the swing,
and takes during the index (already on through `takes_early`).

## Against line L

| | L (v53) | M | M − L |
|---|---|---|---|
| **mass in transit, kg** | 10,845.8 | 8,275.1 | -2570.7 |
| platform a | 6,888.2 | 5,804.9 | -1083.2 |
| platform b | 3,957.6 | 2,470.2 | -1487.4 |
| skid | 3,456.4 | 3,253.2 | -203.2 |
| arms | 2,717.0 | 1,917.0 | -800.0 |
| pedestals | 1,750.0 | 1,590.0 | -160.0 |
| feeders | 1,080.0 | 122.4 | -957.6 |
| stands and magazines | 548.1 | 548.1 | +0.0 |
| power | 406.1 | 77.9 | -328.2 |
| cabling | 333.4 | 257.4 | -76.0 |
| controllers | 307.3 | 260.5 | -46.8 |
| tools | 148.8 | 149.9 | +1.1 |
| sensors | 98.6 | 98.6 | +0.0 |
| basis published | 4,868.2 | 2,691.9 | -2176.3 |
| basis derived | 4,704.3 | 4,350.9 | -353.4 |
| basis ours | 1,273.3 | 1,232.3 | -41.0 |

Basis of M's own rows:

- **KR 10 and KR C5 micro:** published.
- **BV4500-118, bowl drive and bowl, float:** published.
- **Noses, mount, presenter parts, batteries, charger, trigger interface:** ours (run 350's).
- **Power rows:** re-sized. Platform b has no compressor (11 kW less); each platform's circuits
  feed two presenters and a charger in place of two GAV HF units.
- **Skids and pedestals:** 344's rule on M (`skid.py --layout rover_cell_line_m --rows`). `skid.py`
  now sizes an arm class by the arm's own model; K's and L's rows come out byte-identical.

| | L (v53) | M |
|---|---|---|
| s a module (mix) | 17.866 (9: 153.35, 8: 150.38 s) | **17.390** (9: 149.64, 8: 145.98 s) |
| mixed runs 9,9,9,8,8,8 / 8,8,8,9,9,9 | 17.50 / 17.68 | 17.04 / 17.19, 0 verify faults |
| arms by model | 6 KR 20, 1 KR 210, 2 KR 10 (9) | 2 KR 20, 1 KR 210, 6 KR 10 (9) |
| trucks (each loaded skid ≤ 9,696 kg) | 1 | 1 (a 5,804.9, b 2,470.2 kg) |
| what binds | the module arm's loop (no idle) | the module arm's loop (no idle); rivet arms idle 16.7–17.3 s |

**Steady stop** (bay 1, stop 4, index included; hold = the wait at the work pose holding the part):

| Arm | L busy / hold / idle, s | M busy / hold / idle, s |
|---|---|---|
| **stop (bay 1, stop 4, index included)** | **28.66** | **27.18** |
| rail_arm_0 | 12.10 / 7.60 / 8.95 | 12.10 / 7.60 / 7.47 |
| rail_arm_1 | 10.30 / 7.75 / 10.61 | 10.30 / 7.75 / 9.14 |
| nut_arm_0 | 9.31 / 0.00 / 19.35 | 9.31 / 0.00 / 17.87 |
| nut_arm_1 | 9.42 / 0.00 / 19.23 | 9.42 / 0.00 / 17.76 |
| rivet_arm_0a | 9.83 / 0.00 / 18.82 | 10.48 / 0.00 / 16.70 |
| rivet_arm_0b | 9.83 / 0.00 / 18.82 | 10.11 / 0.00 / 17.07 |
| rivet_arm_1a | 9.84 / 0.00 / 18.82 | 9.90 / 0.00 / 17.28 |
| rivet_arm_1b | 9.84 / 0.00 / 18.82 | 9.90 / 0.00 / 17.28 |
| module_arm | 24.30 / 4.35 / 0.00 | 23.76 / 3.43 / 0.00 |

## Tightest margins (M, both types)

| Gate or margin | Figure | Limit |
|---|---|---|
| stow envelope across, rack a and b (KR 10 pedestal at the lane band) | 0.0095 m | 0 |
| least clearance | 0.0530 m | 0.050 m |
| work clearance (C16) | 0.0187 m | 0.015 m |
| motor torque, module_arm j3 | 0.870 | 0.88 |
| motor torque, rivet arms (KR 10) | 0.890 | 0.93 |
| s a module (mix) | 17.390 s | < 18.0 s |
| KR 10 load row | 8.28 kg at Lz 0.103 m | 9 kg curve, 0.133 m |
| check rows | 0 of 933 (9) / 900 (8) | 0 |

## Cross-talk and the float (run 349's tools on M's plans, R5)

`base_wrench` writes the data (`docs/rover-cell-rivet-crosstalk/data/`).
`crosstalk_m.py` computes the offsets below, using M's platform masses from the rows (349's skid model).

| Plan | Rivet arm | insertions | overlapping the KR 210 moving | worst offset mm at 50 / 100 / 200 MN/m³ | against the float ±4 mm | against the slot ±0.20 mm (no float) |
|---|---|---|---|---|---|---|
| rover_cell_line_m | rivet_arm_0a | 30 | 15 | 0.60 / 0.30 / 0.14 | inside (14.9 % of it) | outside |
| rover_cell_line_m | rivet_arm_0b | 30 | 0 | 0.00 / 0.00 / 0.00 | inside (0.0 % of it) | inside |
| rover_cell_line_m | rivet_arm_1a | 24 | 12 | 0.68 / 0.33 / 0.17 | inside (17.1 % of it) | outside |
| rover_cell_line_m | rivet_arm_1b | 24 | 0 | 0.00 / 0.00 / 0.00 | inside (0.0 % of it) | inside |
| rover_cell_line_m_m8 | rivet_arm_0a | 24 | 12 | 0.58 / 0.30 / 0.14 | inside (14.4 % of it) | outside |
| rover_cell_line_m_m8 | rivet_arm_0b | 24 | 0 | 0.00 / 0.00 / 0.00 | inside (0.0 % of it) | inside |
| rover_cell_line_m_m8 | rivet_arm_1a | 24 | 12 | 0.55 / 0.30 / 0.13 | inside (13.7 % of it) | outside |
| rover_cell_line_m_m8 | rivet_arm_1b | 24 | 0 | 0.00 / 0.00 / 0.00 | inside (0.0 % of it) | inside |

Worst offset during an insertion, any rivet arm, either plan, 50 MN/m³: 0.68 mm against the float's ±4.0 mm.

The early tack move puts more insertions beside a moving KR 210: platform a's arms, about half of
theirs. The worst offset during an insertion is 0.68 mm, 17 % of the float's travel. Platform b
carries no KR 210, so its arms see none.

**Placement window** (325's probe, `offsets.py --corners --window 100,50,20,0.25`, with
`rack_pose.patch` applied only to build the probe):

- Nominal: 667 rows, 0 fail. The lane row is 0.0752 m.
- **64 corners, 0 with failing pose rows**, with the KR 10 rivet places on platform b moved with it.
- `offsets.py` now names the copies after the layout's own name.

## R7: the KR 210 on a 1.0 m pedestal (not kept)

With the pedestal at 1.0 m, L's wait pose puts the gripper's frame 1 into the deck (−0.032 m).
With the wait raised ([150, −72, 155, 62, −76, 246]), 4 rover-tolerance rows still fail at the
module set's approach: −0.0034 m with the rover +100 mm across and +100 mm along. The lower base
folds the arm into the set, as 331 found for C6. It was not planned.

## Not done, and what would settle it

- **KUKA.Load** for 8.28 kg at Lz 0.103–0.120 m with the head's inertia. 332's reading of the
  diagram is to about 3 mm.
- A bench set of the ABP-4U8 with the BV4500-118 held nose-up: its cycle (3.0 s assumed, as K) and
  the push-on pick.
- **The presenter pick is not planned.** It is loaded in the wait (17 s idle a stop against
  350's 4.92 s). Its reach is geometric only: the nest is 0.45 m from the arm's base, at base
  height.
- Physics of the pair and the KR 210's torque (the parallel run).
