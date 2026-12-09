# Line L: one KR 210 sets both modules of a stop at once (task 331)

Line L is line K (task 319, v52) with its two module arms replaced by ONE KUKA KR 210 R2700-2
carrying a two-module gripper. The arm stands on K's 1.2 m pedestal at (−2.30, −1.432) on skid a,
between the two module places. The gripper takes a stop's first module with frame 1 from pallet 0,
then the second module with frame 2 from pallet 1. Frame 2 is spread 40 mm for its take. The arm
then sets both modules on their rails as one rigid load and holds them until the four tack rivets
are set. K's rivet station is kept as it is: four KR 20 rivet arms, tack then finish. This is run
326's **C5**. Its C6 and C3 are blocked (below). `make_line_l.py` writes the layout;
`rover_cell/bay_count/make_m8.py` writes its twin of 8.

    python3 -I docs/rover-cell-line-l/make_line_l.py          # rover_cell/layouts/rover_cell_line_l.json
    python3 -I rover_cell/bay_count/make_m8.py rover_cell_line_l

## The planner change (layout/layout_pair.{h,cc}, layout_pair_points.cc)

- **The tool's `pair`** `{pitch_m, open_m, note}`. Two frames at ±pitch/2 across the tool, with the
  working point between them, so the pair's centre of mass lies on the flange axis.
- **A pallet's `frame`** (1 or 2): the frame that takes from it.
- **What is held:** `module` (frame 1 alone), `module pair open` (frame 2 spread) and `module pair`.
  A spread pair closes after the take's retreat (`HeldAfter`).
- **The checker:**
  - takes each stop's two modules in turn (`PairTakes`);
  - counts the module mass twice in the load rows;
  - gives each set point the pair's pose (`PairPoints`, x signed).
- **The scene:** the partner module stays out of the built bay until the pair is set
  (`LayoutScene::AtWorkPoint`). The 10 mm gap between the pair is the product's gap, not a
  clearance (C16, the manager's decision). Against everything else the pair keeps 50 mm, and
  15 mm in its zone.
- **The planner and verifier:**
  - Both set steps of a stop share one work pose (`PairSetPoint`).
  - The first set carries the 3 s work. The second set takes 0 s and holds the pair until the
    tack rivets of both modules end (`HeldAtWorkStep`, `HeldUntil`).
- **Takes ahead** (`TakesAhead`, layout_ways.h). Under `takes_early`, a pair arm's takes for stop
  k may start when stop k−1 starts.
  - The planner checks those blocks against the bay standing at k−1 (a still `WayWindow`, with
    stop k's parts on it).
  - The verifier checks them against the bay where it is (`WaysFaults`) and allows them in the
    stage rule (`layout_plan_stages.cc`).
  - This saved 21.9 s on one bay.
- **The posture anchor.** A pair arm's work postures are solved nearest its wait pose, not its
  last point (`SolvePosture`). Chained postures flipped the wrist between bays (A4 −117 → +59) and
  cost a 180° wrist turn at every stop.
- Tests: `layout/layout_line_l_test.cc`.

## Layout choices (each screened with check_layout, 0 failing rows)

| Choice | Value | Why |
|---|---|---|
| Wait pose | [150, −65, 155, 62, −76, 246] | Over pallet 0, with frame 1's take wrist nearest the set's. K's folded pose [0, −75, 150, 0, −75, 90] cost 9.4 s a bay. |
| Tack rivets | holes 2/3 at both places (`rivets_held`) | K's [[2, 3], [0, 1]] put both places' finish rivets on the shared rail at once. Rivet arms 1a/1b then wait 4.25 s a stop for 0a/0b (link 5 to link 5). |
| Pallets | 2 on side a, x −4.05, y −0.212 / −2.712 | One per frame, their zones clear of the rails port. |
| Rivet feeds a | y 2.05 / 2.55 | Moved out of the take path. |
| `index_settle_s` | 1.15 | Run 309, as the task asks. |

## Results (committed plans, three bays a type; scorecards)

| | J (v51) | K (v52, 319) | 326's C6 (derived) | **L (this)** |
|---|---|---|---|---|
| Mass in transit, kg | 19,994.9 | 13,201.7 (344, 345) | 10,959 (KR 10 rivet arms) | **10,845.8** |
| Platform a / b, kg | 10,417.2 / 9,577.7 | 6,842.1 / 6,359.6 | 7,215 / 3,744 | **6,888.2 / 3,957.6** |
| kg published / derived / ours | 8,001.6 / 8,435.1 / 3,558.2 | 5,947.3 / 5,938.8 / 1,315.6 | – | 4,868.2 / 4,704.3 / 1,273.3 |
| s a module (mix) | 15.64 | 15.58 | 16.74 | **17.87** (9: 153.35 s, 8: 150.38 s) |
| Arms by model | 10 KR 20, 2 KR 210, 2 KR 10 | 6 KR 20, 2 KR 210, 2 KR 10 | 4 KR 10 rivet + 1 KR 210 + … | **6 KR 20, 1 KR 210, 2 KR 10 (9)** |
| Trucks (pair ≤ 19,392 kg, skid ≤ 9,696) | 2 | 1 | 1 | **1** |
| Loaded set move vs J's | 1.00 | 1.00 (4.15 s) | 1.30 assumed (break-even 1.40) | **1.03** (4.26 s mean, pair held) |

- **Steady stop** (bay 1, stop 4, index included). K: 25.18 s. L: 28.66 s.
  - L's module_arm: busy 24.3 s, holding for the tacks 4.4 s, idle 0.0 s.
  - Each L rivet arm: busy 9.8 s, idle 18.8 s.
  - K's module arms: busy 16.7 / 16.1 s, hold 7.4 / 4.1 s, idle 1.1 / 5.0 s.
- **What binds: the module arm's loop of about 29.5 s a stop.** The loop is:
  - back to wait (5.1 s, an A1 swing of 240°, empty);
  - frame 1's take (0.8 + 2.0 s);
  - frame 2's take (5.4 s move holding one module, + 2.0 s);
  - the set (3.9 s move + 3.0 s);
  - the tack hold (4.1–4.4 s).

  The pallets lie behind the arm and the bay in front of it, so the loop swings A1 about 480° a
  stop.
- **Mass** (rows on K's of runs 344 and 345):
  - The rows are K's, less module_arm_b's set (KR 210 1,077 kg, KR C5 in a dualcab 92, cabling 40,
    pendant, camera) and both 36 kg single grippers.
  - Plus the two-module gripper (90 kg, ours); K's four 0.775 kg vacuum pumps stay, two a frame.
  - Pallet 1's dock (two pallet stands) moves to side a.
  - Skids and pedestals are 344's rule run on L (`docs/rover-cell-skids/skid.py --layout
    rover_cell_line_l --rows`): skid b loses the KR 210's W14x26 cross members and its 780 kg
    pedestal, its runners drop to W14x22; on skid a, 344's rule picks 2 W12x19 cross members where K has 4 (the arms' places differ).
  - L − K = −2,355.9 kg.
- **On 326's figures:** 326's C5 assumed KR 10 rivet arms; 319 landed KR 20s. On 326's own
  terms, K's arms add 1,393 kg (C1 − C2), so C5 ≈ 13,052 kg and C6 ≈ 12,352. L's 10,845.8 kg
  comes from the whole-cell rows (329) with 344's skids and 345's services, which 326 predates.

## Tightest margins (L, both types)

| Gate | Figure | Limit |
|---|---|---|
| s a module (mix) | 17.866 s | < 18.0 s (0.13 s) |
| motor torque, module_arm j3 | 0.87 | 0.88 (the planner's move limit is 0.87). Physics (task 369, `docs/rover-cell-line-l-physics/`): step 41 clips at 1.000; the pair's excess +0.131 implies 0.86 |
| least clearance | 0.0529 m (8), 0.0531 m (9) | 0.050 m |
| work clearance (C16) | 0.0189 m | 0.015 m |
| platform a, one truck | 6,888.2 kg | 9,696 kg a skid on one truck (325 R6); 13,608 kg gate |
| rated load inertia (R3) | 95.1 kg m² | 105 kg m² |
| check rows | 0 of 933 (9) / 900 (8) | 0 |

## R3: the KR 210's rated load inertia against the gripper with two modules

- **Source:** KUKA, *Specification KR QUANTEC prime*, Spez KR QUANTEC prime V7 en
  (23.07.2013), KR 210 R2700 prime.
  - Rated payload 210 kg, at Lz 240 mm / Lxy 270 mm.
  - **Permissible mass moment of inertia 105 kg m²**.
  - Copy: supportwop.com/IntegrationRobot/content/2-Robots/Charges_élevées(80-300kg)/KR_Quantec/
    KR_Quantec_prime/English_Manual_KR_QUANTEC_prime_en.pdf.
  - The KR 210 R2700-2's own specification (Spez KR QUANTEC-2 V10, 29.01.2024) and its data sheet
    print no inertia figure; they refer to KUKA.Load. Its p.70 defines Ix, Iy, Iz about the
    principal axes through the load's centre of mass.
- **The load, from the layout's boxes:**
  - The gripper's six boxes at uniform density: 90 kg over 0.0901 m³, 998.8 kg/m³.
  - Two modules, 32.4 kg each, 2.382 × 1.134 × 0.030 m (bay_hardware.h). Their centres are at
    tool y ±0.572 and 0.315 m from the flange, long side along the tool's x.
  - The two modules make 64.8 kg; the total is 154.8 kg. The centre of mass is on the flange
    axis, 0.278 m out.
- **The arithmetic:**
  - For each box, I = m(b² + c²)/12 about its own axes, plus m·d² by the parallel axis theorem.
  - The modules alone: Ix 28.15, Iy 30.64, Iz 58.78 kg m². Iz = 2 × [32.4 (2.382² + 1.134²)/12 +
    32.4 × 0.572²] = 2 × (18.79 + 10.60).
  - The gripper alone: Ix 28.18, Iy 8.45, Iz 36.27.
  - **The load: Ix 56.5, Iy 39.3, Iz 95.1 kg m² about its centre of mass.** That is 91 % of 105,
    so it passes.
  - About the flange, Ix and Iy gain m·Lz² = 154.8 × 0.278² = 12.0 (68.4 / 51.2). Iz is
    unchanged at 95.1, still under 105.
- **The payload moment:** 154.8 kg × 0.278 m = 43.0 kg m, against 210 × 0.240 = 50.4 at the
  rated point.

## What stops C6 and C3 (dead ends, with the rows)

- **C6** (the KR 210 off the pedestal, bolted to skid a, base 0.48 m: a 40 mm plate on the
  0.37 m deck, the model's frame 0.07 m above the foot). It fails C16 on every module set:
  - At x 2.15: `clearance module_set: module_arm_held_module_frame_long_a to
    module_arm_arm_link_3 −0.0919 m` (needs 0.050).
  - Screen at x 2.30: base 0.8 m gives a set clearance of 0.0341 m (fails); base 1.0 and 1.2 m
    pass.
  - A low base folds link 3 into the module it sets.
- **C3** (K's two KR 210s bolted to the skids, line M, `make_line_l.py --c3`):
  - At |x| 2.10 with y offset 0.59: `module_arm_b_held_module_frame_long_b to
    module_arm_b_arm_link_2 −0.1188 m` and `module_arm_a_arm_link_2 to bay_module_frame
    −0.1003 m`.
  - At |x| 2.20 the far set is not reached (3–4 mm short); at 2.30, 12–20 mm short.
  - At the rivet arms' y, KR 210 link 1 meets KR 20 link 1 at −0.044 to −0.065 m.
- So **C5** (the same arm and gripper on K's pedestal) was planned instead.
- A 1.0 m pedestal passes the set rows in the screen. It is the next mass lever, unplanned.

## Placement window (325's probe, `offsets.py --corners`, 64 corners)

Platform b moved rigidly with 325's probe build (`rack_pose.patch`, applied to build the
checker and reverted, never committed), at each corner of 325's window: 0..+100 mm out at both
ends, ±50 mm along, ±20 mm height, ±0.25° tilt. Nominal: 667 rows, 0 fail; the lane row is
0.0752 m (limit 0.050). **64 corners, 0 with failing pose rows.** Line L moves no rivet arm; the
module arm stands on platform a, which the probe holds fixed.

## Mixed runs (`run_mixed.sh`, THREADS=1)

- 9,9,9,8,8,8: 892.74 s, **17.50 s a module**, changeover 9 → 8 +4.00 s.
- 8,8,8,9,9,9: 901.80 s, **17.68 s a module**, changeover 8 → 9 −8.33 s.
- Both exit 0 with 0 verify faults. Least clearance 0.0525 m, arm to arm 0.0534 m, joint margin
  10.00°.
- Two fixes were needed:
  - `NameLineRunPoints` names a take row that spans pallets. Each take then finds its module on
    its frame's pallet.
  - The verifier reads each bay's own layout for the pair: module 7 is alone at 8, and the
    second of a pair at 9.

## Not done

- Physics on bay 0 (R7) and the module GIF re-shoot. The physics run carries one held part a
  step; a pair needs the physics weld to hold two bodies. The KR 210's 0.88 torque limit was set
  on 68.4 kg (physics minus ID +0.118). With 155 kg that excess may be larger (≈1.08–1.12× with
  load, `physics.md`), so physics should confirm it.
- C3 as a second plan (R8): blocked by the rows above.
