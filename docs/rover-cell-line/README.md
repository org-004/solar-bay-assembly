# Line F, planned (task 284)

Run 281 drew a stop-and-go line on paper (`docs/rover-cell-line-floor/`); this task puts its
recommended arrangement F into the layout form, the checker, the planner and the scorecard,
and plans it at both bay types. It is v47, chosen until v48: line G (`docs/rover-cell-line-g/`, task 290) on its stations with
the 850 mm rail and a shorter stop.

![Line F from above, to scale](line_f.svg)

`python3 -I docs/rover-cell-line/make_line.py` writes `rover_cell/layouts/rover_cell_line_f.json`
(`--rivets 8 --name N --dir D` for the variant); `python3 -I rover_cell/bay_count/make_m8.py
rover_cell_line_f` its twin of 8 modules; `python3 -I docs/rover-cell-line/picture.py` the picture.

## The line modelled

- **Fixed stations, no tracks.** Six arms on pedestals: two KR 20 rail arms (rail places 0 and 1,
  platform a) taking from one rail magazine, two KR 10 nutrunners under the tube (platform b),
  two KR 210 module arms (module places 0 and 1, one on each platform), each taking from its own
  pallet of 36 beside its platform. A hold-down from above over each rail place (platform b) and
  a 2-head rivet unit under each module place from each side (4 heads a module).
- **The rover indexes the tube.** Six stops 2.288 m apart (two pitches; staging stages with
  `tube_offset_m` = -2.288 k): two rails and two modules a stop. The index takes 3.626 s
  (`DriveSeconds` of the rover's speed and acceleration plus `line.index_settle_s` 1.487 s).
- **Back to back.** The next tube comes up as soon as the leader reaches its last stop; its arms
  start once each arm's work on the leader has ended (`LineShift`, `layout/layout_bays.h`), and the
  verifier measures both bays' arms together.
- **Process.** `module_set` 3 s plus the rivets: ceil(rivets / heads) x `rivet_set_s` +
  `heads_clear_s` (4 rivets, 4 heads, 3.0 s: 3.265 s); `rail_set` 3 s plus the hold-down 0.3 s;
  `strap_bolt` 6 s plus 0.3 s. Rivets a module and the set time are fields of `line`
  (`layout/layout_line.h`).

## Figures

| | at 9 (`rover_cell_line_f`) | at 8 (`_m8`) | mix (s a module) |
|---|---|---|---|
| 4 rivets a module (committed plans) | 157.44 s | 149.85 s | **18.08** |
| 8 rivets, two sets of four heads (`plans/*_r8*_b3.txt`, full replans) | 180.01 s | 168.84 s | 20.52 |
| run 281's expected / floor for F | 98.2 / - s | 88.1 / - s | 10.96 / 9.89 |

v46 (`rover_cell_v17_legs`, chosen before it): 39.44; v45: 41.38. Planned against 281: 18.08 / 10.96 = 1.65 of its expected,
floor-to-planned 9.89 / 18.08 = 0.55 (281's floor-to-expected 0.90). One bay alone 176.03 s; the
interval between tubes in steady state 150.4 s. What binds: each stop's chain, not one arm.
In the steady interval module_arm_a moves or works 68% of the time (51.8 s moving, 41.3 s at
work), module_arm_b 51%, the rail arms 40%, the nutrunners 31%; each of the six stops is about
24 s of work plus the 3.6 s index, and a stop cannot index before its module is riveted and
every arm is clear of the way.

All gates pass at both types: 0 of 737 check rows fail; least clearance 0.053 m; least work
clearance 0.030 m (C16 15 mm); mass in transit 5,802 kg (platform a 3,133 kg, platform b 2,669 kg
against 13,608 kg each); motor torque 0.8692 of 0.88 (the twin's 0.8692).

## Run 281's six flags, as geometry

| Flag | Where it is checked | Least | Margin |
|---|---|---|---|
| 1. Rivet heads against a passing mast | Heads parked lowered at x = +/-0.34 m while the tube indexes; checker ways rows sample every index with the rover at its place and 0.10 m off across and along | heads' inner face 0.32 m from the axis, the widest cradle part (saddle) 0.11: 0.21 m; 0.11 m with the rover 0.10 m across. At the set the heads stand at the rails' Y, the masts mid-stretch: 0.35 m apart along Y | +0.06 m over 0.05 (no ways row of any variant under 0.060 m) |
| 2. Heads inside the rail's hat against strap and tab | Analytic (the heads' set pose is the unit's own; the layout draws them lowered) | head 0.04 m in a hat 0.096 m inside: 0.028 m to each web; to the strap 0.1155 m | +0.013 m over C16's 0.015 |
| 3. Two KR 210 grippers on 10 mm-gap modules seconds apart | Verifier, every arm pair over the 3-bay plan | module_arm_a's held module to module_arm_b's gripper plate 0.0667 m (t = 460.5 s) | +0.0167 m over 0.05 |
| 4. Reach: KR 210 to the places and pallets, KR 20 to the second rail place, KR 10 under the tube | Checker reach rows (joint margins at every work pose) and the verifier | KR 210 17.5 deg (A2, a pallet's last module), KR 20 34.8 deg (rail_take), KR 10 87.6 deg (strap_bolt); along the moves 8.6 deg (KR 210 A3) | over 5 deg: 12.5, 29.8, 82.6 deg |
| 5. Rivet units beside the KR 210 bases | Checker transport rows and the verifier | pedestal to unit frame 0.55 m; module_arm_a's held module to rivet_frame_1a's rail 0.0556 m | +0.0056 m over 0.05 |
| 6. The hold-down arch | Checker ways rows (a rail's top under the lifted beam at every index) and the verifier | rail top to hold-down beam 0.060 m; rail_arm_0's held strap to it 0.0543 m | +0.010 m; +0.0043 m over 0.05 |

## Tightest margins (R5)

- **Clearance:** 0.0530 m, rail_arm_0's link 4 to rail_arm_1's link 3 (the planner's pad, 0.003 m).
- **Reach:** 6.0 deg, the KR 10s' A3 at their wait pose (1.0 deg over 5); at work, 8.6 deg (KR 210 A3).
- **Torque:** module_arm_b (KR 210) 0.8692 of 0.88 (0.011); the KR 20s 0.8598 of 0.90 (0.040), the
  KR 10s 0.8890 of 0.93 (0.041).

## Readings

- Each module arm takes from its own pallet; the pallets' points interleave in the order of the
  takes (`pallets[].points`), and a move's world keeps the other pallet's point that may not have
  left yet (`LineOnPallets`). The verifier's pallet count keeps the points after the last taken: a
  point before it not yet taken is the one the other arm is taking from its own pallet, which no
  other arm comes near (`layout/layout_player.cc`).
- With a line chosen, the tests that need tracks, pin work, one posture a module or a physics
  record take v46, `rover_cell_v17_legs` (`ReferenceLayout`, `layout/layout.h`). Line F's physics
  records and bound files came with run 291 (`docs/rover-cell-line-physics/README.md`).
