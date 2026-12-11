# The rover cell: two 20 ft platforms and a rover in the lane

Program 1 since 2026-12-02 (layouts on base rover_lane, run 093): two 20 ft platforms stand 1.5 m apart with a lane between them, and a four-wheeled rover in the lane brings each bare tube in from a feeder, holds it centred above itself on two cradles while the arms on the platforms build the bay on it in three stages, drives it from stage to stage, carries the finished bay out and drives back empty for the next tube. One rover, so the next tube comes in only after the bay has left. The measure is cycle_s over three bays; its lower bound with a layout's own figures is in rover_cell/bound/.

The cell is assumed to work in shade set up on site, which is not part of the product and is not drawn (the owner, 2026-12-10; task 493).

**Limits.** Each platform carries at most 13,608 kg in transit; the rover is a vehicle of its own and travels on neither. The rover's figures are run 088's proposals (provisional) except its speeds (run 099, derived, the cell floor); the shared envelope in interfaces/ is not set. Times come from a time model and the planner, not from a run in physics.

## Where it stands

The chosen version is v67, "The M12 strap on the shaded docked line (task 510)".

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 126.74 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 129.84 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 126.40 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.166 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.851 | - | higher | measured | physics/rover_cell_line_q_strap.json: steps 131 (module_arm_a 12 of 12, module_arm_b 15 of 15, nut_arm_0 10 of 10, nut_arm_1 10 of 10, rail_arm_0 15 of 15, rail_arm_1 15 of 15, rivet_arm_0a 15 of 15, rivet_arm_0b 15 of 15, rivet_arm_1a 12 of 12, rivet_arm_1b 12 of 12) of modules 0, 2, 1, 4, 3, 6, 5, 8, 7 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 (10 of the record's 10 rail sets) carried out in physics, 110.547913 s of one bay's 129.837484 s counted |
| P1 | part_count | 39 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 10 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 73 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 10547.8 | kg | gate | counted | the whole cell in transit, everything counted: the sum of its 125 rows of rover_cell/mass/rows.csv; published 3776.9, derived 5248.1, ours 1522.8 kg; no generator (the cell runs on site power); a gate on each platform since 2026-12-09, not a measure to lower |
| beside | transit_load_a_kg | 5679.2 | kg | gate | counted | platform a's rows (its skid and all it carries) |
| beside | transit_load_b_kg | 4868.6 | kg | gate | counted | platform b's rows (its skid and all it carries) |
| P1 | assumed_kg | 6770.9 | kg | lower | counted | kilograms whose basis is not published: derived 5248.1 + ours 1522.8 |
| beside | assumed_kg_derived | 5248.1 | kg | lower | counted | basis derived: computed from published inputs by our rule (pedestals, skid members) |
| beside | assumed_kg_ours | 1522.8 | kg | lower | counted | basis ours: an estimate with its reasoning |
| beside | robotics_in_transit_kg | 5963.2 | kg | gate | counted | the figure counted before task 329: the checker's transport row less infed parts (arms, tools, items), no skid, controller, cabling or power |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 14.25 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_line_q_strap) 126.74 s, at 8 (rover_cell_line_q_strap_m8) 115.44 s |
| mix | s_per_module_m9 | 14.08 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_line_q_strap |
| mix | s_per_module_m8 | 14.43 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_line_q_strap_m8's committed plan |
| mix | s_per_module_worse | 14.43 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 9.51 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 80.83 and 80.83 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.053 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| transit_load_a_kg | 5679.2 kg | <= 10700.0 kg | pass |
| transit_load_b_kg | 4868.6 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.8596 1 | <= 0.88 1 | pass |
| s_per_module | 14.2456 s | < 18 s | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

## Progress

| Version | Date | Title | Cycle time | One bay | Arms | Part count | Mass in transit | Cycle time is |
|---|---|---|---|---|---|---|---|---|
| v26 | 2026-12-03 | The rover cell's first planned layout: rover_cell_first at the cell-floor speed, each pin arm in one posture a module, pin arm B 10 mm higher: three bays planned (candidate) | 651.09 s per bay | 666.31 s | 4 | 23 | 3547.0 kg (robotics only) | planned |
| v27 | 2026-12-03 | The rover cell on the shared rover's straddle portal: rover_cell_v1 moved onto the envelope's form (b'), three bays planned | 647.58 s per bay | 646.92 s | 4 | 23 | 3547.0 kg (robotics only) | planned |
| v28 | 2026-12-03 | The rover cell, version 3: v2's pin work shared and its legs quicker | 556.67 s per bay | 556.80 s | 4 | 23 | 3547.0 kg (robotics only) | planned |
| v29 | 2026-12-03 | The rover cell, version 4: a second module arm with v3's schedule | 536.72 s per bay | 536.73 s | 5 | 26 | 6260.0 kg (robotics only) | planned |
| v30 | 2026-12-04 | The rover cell, version 5: v4 within its motors, its waits apart | 553.98 s per bay | 553.95 s | 5 | 26 | 6260.0 kg (robotics only) | planned |
| v31 | 2026-12-04 | The rover cell, version 6: the rover beneath the modules, planned under C16 | 569.64 s per bay | 572.38 s | 5 | 26 | 6260.0 kg (robotics only) | planned |
| v32 | 2026-12-04 | The rover cell, version 6 with a second rover following the first in (candidate) | 551.42 s per bay | 555.14 s | 5 | 26 | 6260.0 kg (robotics only) | planned |
| v33 | 2026-12-05 | The rover cell, version 7: v6's module sets reordered so the pin arms start sooner | 516.92 s per bay | 519.65 s | 5 | 26 | 6260.0 kg (robotics only) | planned |
| v34 | 2026-12-05 | The rover cell, version 8: two rovers and approach and retreat legs at the speeds the arms and sensing allow | 480.63 s per bay | 484.19 s | 5 | 26 | 6260.0 kg (robotics only) | planned |
| v35 | 2026-12-05 | The rover cell, version 8 with each module taken ahead of its rails' bolts | 456.17 s per bay | 458.01 s | 5 | 26 | 6260.0 kg (robotics only) | planned |
| v36 | 2026-12-05 | Each KR 210 move as fast as its torque allows (candidate) | 535.33 s per bay | 537.96 s | 5 | 26 | 6260.0 kg (robotics only) | planned |
| v37 | 2026-12-05 | Each KR 210 move as fast as its torque allows, two rovers (candidate) | 516.66 s per bay | 520.72 s | 5 | 26 | 6260.0 kg (robotics only) | planned |
| v38 | 2026-12-05 | rover_cell_v8 with each KR 210 move as fast as its torque allows (candidate) | 470.81 s per bay | 479.76 s | 5 | 26 | 6260.0 kg (robotics only) | planned |
| v39 | 2026-12-05 | v35 with each KR 210 move timed from its own torque | 451.72 s per bay | 462.62 s | 5 | 26 | 6260.0 kg (robotics only) | planned |
| v40 | 2026-12-05 | Correction of v39: the pin and bolt arms timed within their torque | 468.32 s per bay | 472.75 s | 5 | 26 | 6260.0 kg (robotics only) | planned |
| v41 | 2026-12-06 | The motors from KUKA's data, and runs 216, 218 and 221's levers on the corrected v40 | 414.51 s per bay | 418.53 s | 6 | 33 | 6693.0 kg (robotics only) | planned |
| v42 | 2026-12-07 | v41 with its moves timed time-optimally and its ways started once the arms are clear | 390.81 s per bay | 398.65 s | 6 | 33 | 6693.0 kg (robotics only) | planned |
| v43 | 2026-12-07 | v42 with a module's set after its rails' sets | 379.47 s per bay | 387.15 s | 6 | 33 | 6693.0 kg (robotics only) | planned |
| v44 | 2026-12-07 | v43 with its legs timed by TOPP | 373.55 s per bay | 381.15 s | 6 | 33 | 6693.0 kg (robotics only) | planned |
| v45 | 2026-12-07 | v44 with pin_arm_c's magazine at platform b's +Y end | 371.25 s per bay | 379.01 s | 6 | 33 | 6693.0 kg (robotics only) | planned |
| v46 | 2026-12-08 | v45 with every track at its maker's figures, followed in physics | 349.24 s per bay | 355.04 s | 6 | 33 | 6015.0 kg (robotics only) | planned |
| v47 | 2026-12-08 | Line F: a stop-and-go line of fixed stations, the tube indexed two pitches a stop | 157.44 s per bay | 176.03 s | 6 | 33 | 5802.0 kg (robotics only) | planned |
| v48 | 2026-12-08 | Line G: line F's stations with the 850 mm rail and a shorter stop | 136.52 s per bay | 148.93 s | 6 | 33 | 5812.0 kg (robotics only) | planned |
| v49 | 2026-12-08 | Line H: line G with its small arms timed as physics runs them | 137.03 s per bay | 149.41 s | 6 | 33 | 5812.0 kg (robotics only) | planned |
| v50 | 2026-12-08 | Line I: line H without hold-downs, each rail held by its rail arm while its strap is bolted | 130.03 s per bay | 140.33 s | 6 | 31 | 16838.1 kg (whole cell) | planned |
| v51 | 2026-12-08 | Line J: line I with eight rivet arms in place of the rivet units, each module held until its rivets end | 136.17 s per bay | 147.40 s | 14 | 55 | 19994.9 kg (whole cell) | planned |
| v52 | 2026-12-08 | Line K: line J with four KR 20 rivet arms in place of eight, each module held for its two tack rivets | 136.16 s per bay | 146.95 s | 10 | 39 | 13201.7 kg (whole cell) | planned |
| v53 | 2026-12-09 | Line L: one KR 210 on line K's pedestal sets both modules of a stop at once with a two-module gripper | 153.35 s per bay | 163.54 s | 9 | 37 | 10370.4 kg (whole cell) | planned |
| v54 | 2026-12-09 | Line M: line L with four KR 10 rivet arms, each with a twin battery rivet head on an XY float; no compressed air | 149.64 s per bay | 160.32 s | 9 | 37 | 7908.0 kg (whole cell) | planned |
| v55 | 2026-12-09 | Line N: line M with its KR 210 timed within the pair gripper's physics limits, and a physics record of both bay types | 149.62 s per bay | 160.24 s | 9 | 37 | 7908.0 kg (whole cell) | planned |
| v56 | 2026-12-09 | Line O: line N with its module pallets placed where the KR 210 swings less, on lighter docks, and the take's retreat in each pallet's own frame | 148.10 s per bay | 160.99 s | 9 | 37 | 7655.2 kg (whole cell) | planned |
| v57 | 2026-12-09 | Line K with its fasteners at the seat, its rails taken as they lie and its moves rounded at their corners (candidate) | 114.14 s per bay | 121.20 s | 10 | 39 | 13201.7 kg (whole cell) | planned |
| v58 | 2026-12-10 | Line P: one KR 210 a module pallet, one module at a time, with line M's battery rivet arms on a float and run 292's rail | 140.44 s per bay | 151.77 s | 10 | 39 | 10291.9 kg (whole cell) | planned |
| v59 | 2026-12-10 | Line P with its moves rounded at their corners (candidate) | 132.96 s per bay | 143.05 s | 10 | 39 | 10291.9 kg (whole cell) | planned |
| v60 | 2026-12-10 | Line Q: line P under task 423's skirted shade canopy C1, every arm planned under its 3.40 m ceiling | 142.42 s per bay | 155.20 s | 10 | 39 | 13392.5 kg (whole cell) | planned |
| v61 | 2026-12-10 | Line Q with SAXM cups: line Q with each module gripper on 16 Schmalz SAXM 100 bell cups | 143.13 s per bay | 157.31 s | 10 | 39 | 13393.6 kg (whole cell) | planned |
| v62 | 2026-12-10 | Line Q docked (task 490): line Q with SAXM cups, each module pallet on a dock leaned back 15 deg against a plate behind the stack | 145.27 s per bay | 151.25 s | 10 | 39 | 13641.6 kg (whole cell) | planned |
| v63 | 2026-12-10 | Line P with its tack rivets on the diagonal (candidate) | 135.71 s per bay | 146.06 s | 10 | 39 | 10291.9 kg (whole cell) | planned |
| v64 | 2026-12-10 | Shaded line: line Q with SAXM cups without its shade canopy or the arms' ceiling (candidate) | 140.44 s per bay | 151.77 s | 10 | 39 | 10293.0 kg (whole cell) | planned |
| v65 | 2026-12-11 | Shaded docked line with fastening at the seat, rails taken as they lie and waits above the place | 126.32 s per bay | 129.32 s | 10 | 39 | 10541.0 kg (whole cell) | planned |
| v66 | 2026-12-11 | Shaded docked line, each module held by its arm until all four of its rivets are set (task 500) (candidate) | 140.30 s per bay | 136.19 s | 10 | 39 | 10541.0 kg (whole cell) | planned |
| v67 | 2026-12-11 | The M12 strap on the shaded docked line (task 510) | 126.74 s per bay | 129.84 s | 10 | 39 | 10547.8 kg (whole cell) | planned |

The cycle time of a version with a plan is the average bay of three bays planned back to back, (end of bay 2's bay out − start of bay 0's tube in) / 3; "One bay" is its bay 0 alone, from tube in to bay out. A version without a plan has the time of one bay, marked so ([the scorecard](../layout/scorecard.md)).

![Cycle time of each version](cycle.svg)

A filled circle is a cycle time that is planned, a square one that is measured, a hollow circle one that is modelled; a lighter marker is a candidate that was not chosen. A value marked "1 bay" is one bay's; the others are the average of three bays back to back.

## v67 The M12 strap on the shaded docked line (task 510)

![v67  2026-12-11  The M12 strap on the shaded docked line (task 510); cycle 126.74 s per bay (planned), 10 arms](../docs/evolution/v67.gif)

2026-12-11, chosen, commit [ffca4036](https://github.com/org-004/solar-bay-assembly/commit/ffca4036)

**What changed.** Each rail's strap is one M12 8.8 bolt at 84 N m on an 80 x 3.0 band (was one M8 at 17.6 N m on 40 x 2.5), d14 pins with 3.0 doublers, the tab 2.5 mm; the nut arms carry an in-line QST50-90CT nutrunner (5.8 kg, 650 r/min) with an M12 socket and a reaction foot on the strap's ear; the strap step 6.0 -> 6.3 s.

**Why.** Task 508 found today's strap slips round the tube in a design-strength wind (hold 0.64 of the governing 712 N m); the M12 strap holds 2.06 at the governing stow and 1.51 at a failed stow, for the owner's robust product.

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 126.74 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 129.84 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 126.40 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.166 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.851 | - | higher | measured | physics/rover_cell_line_q_strap.json: steps 131 (module_arm_a 12 of 12, module_arm_b 15 of 15, nut_arm_0 10 of 10, nut_arm_1 10 of 10, rail_arm_0 15 of 15, rail_arm_1 15 of 15, rivet_arm_0a 15 of 15, rivet_arm_0b 15 of 15, rivet_arm_1a 12 of 12, rivet_arm_1b 12 of 12) of modules 0, 2, 1, 4, 3, 6, 5, 8, 7 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 (10 of the record's 10 rail sets) carried out in physics, 110.547913 s of one bay's 129.837484 s counted |
| P1 | part_count | 39 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 10 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 73 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 10547.8 | kg | gate | counted | the whole cell in transit, everything counted: the sum of its 125 rows of rover_cell/mass/rows.csv; published 3776.9, derived 5248.1, ours 1522.8 kg; no generator (the cell runs on site power); a gate on each platform since 2026-12-09, not a measure to lower |
| beside | transit_load_a_kg | 5679.2 | kg | gate | counted | platform a's rows (its skid and all it carries) |
| beside | transit_load_b_kg | 4868.6 | kg | gate | counted | platform b's rows (its skid and all it carries) |
| P1 | assumed_kg | 6770.9 | kg | lower | counted | kilograms whose basis is not published: derived 5248.1 + ours 1522.8 |
| beside | assumed_kg_derived | 5248.1 | kg | lower | counted | basis derived: computed from published inputs by our rule (pedestals, skid members) |
| beside | assumed_kg_ours | 1522.8 | kg | lower | counted | basis ours: an estimate with its reasoning |
| beside | robotics_in_transit_kg | 5963.2 | kg | gate | counted | the figure counted before task 329: the checker's transport row less infed parts (arms, tools, items), no skid, controller, cabling or power |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 14.25 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_line_q_strap) 126.74 s, at 8 (rover_cell_line_q_strap_m8) 115.44 s |
| mix | s_per_module_m9 | 14.08 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_line_q_strap |
| mix | s_per_module_m8 | 14.43 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_line_q_strap_m8's committed plan |
| mix | s_per_module_worse | 14.43 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 9.51 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 80.83 and 80.83 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.053 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| transit_load_a_kg | 5679.2 kg | <= 10700.0 kg | pass |
| transit_load_b_kg | 4868.6 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.8596 1 | <= 0.88 1 | pass |
| s_per_module | 14.2456 s | < 18 s | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v65.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v65) | Now (v67) | Difference |
|---|---|---|---|
| arms | 10 arms | 10 arms | 0 arms |
| assumed_kg | 6768.9 kg | 6770.9 kg | +2.0 kg |
| assumed_kg_derived | 5248.1 kg | 5248.1 kg | 0 kg |
| assumed_kg_ours | 1520.8 kg | 1522.8 kg | +2 kg |
| cycle_s | 126.32 s per bay | 126.74 s per bay | +0.42 s per bay |
| driven_axes | 73 | 73 | 0 |
| failures_per_bay | 0.166 | 0.166 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 126.16 s | 126.40 s | +0.25 s |
| mass_in_transit_kg | 10541.0 kg | 10547.8 kg | +6.8 kg |
| one_bay_s | 129.32 s | 129.84 s | +0.51 s |
| part_count | 39 | 39 | 0 |
| physics_share | 0.857 | 0.851 | -0.00509 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |
| robotics_in_transit_kg | 5955.6 kg | 5963.2 kg | +7.6 kg |
| transit_load_a_kg | 5679.2 kg | 5679.2 kg | 0.0 kg |
| transit_load_b_kg | 4861.8 kg | 4868.6 kg | +6.8 kg |

**Files.** [layout](../rover_cell/layouts/rover_cell_line_q_strap.json), [plan](../rover_cell/plans/rover_cell_line_q_strap.json), [scorecard](../rover_cell/scores/rover_cell_line_q_strap.json)

## v65 Shaded docked line with fastening at the seat, rails taken as they lie and waits above the place

![v65  2026-12-11  Shaded docked line with fastening at the seat, rails taken as they lie and waits above the place; cycle 126.32 s per bay (planned), 10 arms](../docs/evolution/v65.gif)

2026-12-11, superseded, commit [d7f2f105](https://github.com/org-004/solar-bay-assembly/commit/d7f2f105)

**What changed.** Line Q docked (v62) without its canopy or the arms' ceiling (as task 493 took them off v61; the cell is assumed shaded), with three of the owner's four levers of 2026-12-09: line.fasten_at_seat (each nut and rivet arm at its work pose before its rail or module comes down, fastening as it seats), the rails' stock pick_x with mirrored rail-arm wait poses (the jaws along the rail at the take as at the set, the two rail arms' moves mirrored, each carrying over its own base), and line.wait_at_approach (a module arm carries at once and waits above its place). The fourth, move_rounding 0.3, is left out: it narrows the suction grip's wet margin. The tack is the outer-rail tack (task 454 kept it).

**Why.** The owner's moves of 2026-12-09 on the shaded docked line. 14.188 s a module over the mix (seed 2 14.157; mixed runs 13.774 / 14.109), against 16.128 for the same line without the levers and v62's 16.482; platforms 5,679.2 / 4,861.8 kg; clearance 53.0 mm, work clearance 18.7 mm, torque 0.9112 / 0.93; every check row passes (999 at 9, 961 at 8), task 476's seat rows included (least 35.7 mm against 15); 0 clips in physics on bay 0 of both types. Faults: 21 in 153 modules (look_retried 15, tack_corner_lift 3, tack_hole_moved 3), as many as the line without the levers on the same tree, rows and seed (21; at count seed 2, 25 and 25). Margins against that line: grip need wet 0.1528 and dry 0.1530 and least clearance unchanged; the set-down gate's room 0.008-0.010 mm and the joint's 0.002-0.009 mm narrower, inside their run-to-run spread over three count seeds (0.014 and 0.066 mm). It qualifies to be chosen: every gate passes, its count is no higher than the line it builds on, and set-down, joint, clearance and grip margins are no worse by more than their run-to-run spread. The fourth lever, move_rounding 0.3, would take the mix to 13.496 s with the same 21 faults, but it raises the worst wet grip need from 0.1528 to 0.1787 (the cups' wet friction 0.20 at Schmalz's lowest; the twist on module_arm_b's carries 275 to 344 N m), against a run-to-run spread of 0.009, so the line with it does not qualify (docs/rover-cell-line-q-moves/). A candidate; promotion is the manager's step (task 476).

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 126.32 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 129.32 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 126.16 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.166 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.857 | - | higher | measured | physics/rover_cell_line_q_shaded_dock_seat_rails_hover.json: steps 131 (module_arm_a 12 of 12, module_arm_b 15 of 15, nut_arm_0 10 of 10, nut_arm_1 10 of 10, rail_arm_0 15 of 15, rail_arm_1 15 of 15, rivet_arm_0a 15 of 15, rivet_arm_0b 15 of 15, rivet_arm_1a 12 of 12, rivet_arm_1b 12 of 12) of modules 0, 2, 1, 4, 3, 6, 5, 8, 7 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 (10 of the record's 10 rail sets) carried out in physics, 110.769014 s of one bay's 129.323659 s counted |
| P1 | part_count | 39 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 10 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 73 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 10541.0 | kg | gate | counted | the whole cell in transit, everything counted: the sum of its 124 rows of rover_cell/mass/rows.csv; published 3772.1, derived 5248.1, ours 1520.8 kg; no generator (the cell runs on site power); a gate on each platform since 2026-12-09, not a measure to lower |
| beside | transit_load_a_kg | 5679.2 | kg | gate | counted | platform a's rows (its skid and all it carries) |
| beside | transit_load_b_kg | 4861.8 | kg | gate | counted | platform b's rows (its skid and all it carries) |
| P1 | assumed_kg | 6768.9 | kg | lower | counted | kilograms whose basis is not published: derived 5248.1 + ours 1520.8 |
| beside | assumed_kg_derived | 5248.1 | kg | lower | counted | basis derived: computed from published inputs by our rule (pedestals, skid members) |
| beside | assumed_kg_ours | 1520.8 | kg | lower | counted | basis ours: an estimate with its reasoning |
| beside | robotics_in_transit_kg | 5955.6 | kg | gate | counted | the figure counted before task 329: the checker's transport row less infed parts (arms, tools, items), no skid, controller, cabling or power |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 14.19 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_line_q_shaded_dock_seat_rails_hover) 126.32 s, at 8 (rover_cell_line_q_shaded_dock_seat_rails_hover_m8) 114.88 s |
| mix | s_per_module_m9 | 14.04 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_line_q_shaded_dock_seat_rails_hover |
| mix | s_per_module_m8 | 14.36 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_line_q_shaded_dock_seat_rails_hover_m8's committed plan |
| mix | s_per_module_worse | 14.36 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 9.33 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 79.33 and 79.33 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.053 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| transit_load_a_kg | 5679.2 kg | <= 10700.0 kg | pass |
| transit_load_b_kg | 4861.8 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.9112 1 | <= 0.93 1 | pass |
| s_per_module | 14.1884 s | < 18 s | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v62.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v62) | Now (v65) | Difference |
|---|---|---|---|
| arms | 10 arms | 10 arms | 0 arms |
| assumed_kg | 9869.5 kg | 6768.9 kg | -3100.6 kg |
| assumed_kg_derived | 6534.5 kg | 5248.1 kg | -1286.4 kg |
| assumed_kg_ours | 3335 kg | 1520.8 kg | -1814.2 kg |
| cycle_s | 145.27 s per bay | 126.32 s per bay | -18.95 s per bay |
| driven_axes | 73 | 73 | 0 |
| failures_per_bay | 0.166 | 0.166 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 144.08 s | 126.16 s | -17.93 s |
| mass_in_transit_kg | 13641.6 kg | 10541.0 kg | -3100.6 kg |
| one_bay_s | 151.25 s | 129.32 s | -21.93 s |
| part_count | 39 | 39 | 0 |
| physics_share | 0.887 | 0.857 | -0.0308 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |
| robotics_in_transit_kg | 9056.0 kg | 5955.6 kg | -3100.4 kg |
| transit_load_a_kg | 7229.5 kg | 5679.2 kg | -1550.3 kg |
| transit_load_b_kg | 6412.1 kg | 4861.8 kg | -1550.3 kg |

**Candidates it was chosen over.**

| Version | Cycle time | One bay | Arms | Part count | Mass in transit | Failures per bay | Cycle time is | Recording | Layout | Commit | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| v65 (this version) | 126.32 s per bay | 129.32 s | 10 | 39 | 10541.0 kg (whole cell) | 0.166 | planned | [v65.gif](../docs/evolution/v65.gif) | [rover_cell_line_q_shaded_dock_seat_rails_hover.json](../rover_cell/layouts/rover_cell_line_q_shaded_dock_seat_rails_hover.json) | [d7f2f105](https://github.com/org-004/solar-bay-assembly/commit/d7f2f105) | superseded |
| v66 | 140.30 s per bay | 136.19 s | 10 | 39 | 10541.0 kg (whole cell) | 0.166 | planned | [v66.gif](../docs/evolution/v66.gif) | [rover_cell_line_q_shaded_dock_seat_rails_hover_held.json](../rover_cell/layouts/rover_cell_line_q_shaded_dock_seat_rails_hover_held.json) | [7a276acf](https://github.com/org-004/solar-bay-assembly/commit/7a276acf) | candidate |
| v67 | 126.74 s per bay | 129.84 s | 10 | 39 | 10547.8 kg (whole cell) | 0.166 | planned | [v67.gif](../docs/evolution/v67.gif) | [rover_cell_line_q_strap.json](../rover_cell/layouts/rover_cell_line_q_strap.json) | [ffca4036](https://github.com/org-004/solar-bay-assembly/commit/ffca4036) | chosen |

**Files.** [layout](../rover_cell/layouts/rover_cell_line_q_shaded_dock_seat_rails_hover.json), [plan](../rover_cell/plans/rover_cell_line_q_shaded_dock_seat_rails_hover.json), [scorecard](../rover_cell/scores/rover_cell_line_q_shaded_dock_seat_rails_hover.json)

## v62 Line Q docked (task 490): line Q with SAXM cups, each module pallet on a dock leaned back 15 deg against a plate behind the stack

![v62  2026-12-10  Line Q docked (task 490): line Q with SAXM cups, each module pallet on a dock leaned back 15 deg against a plate behind the stack; cycle 145.27 s per bay (planned), 10 arms](../docs/evolution/v62.gif)

2026-12-10, superseded, commit [d3433798](https://github.com/org-004/solar-bay-assembly/commit/d3433798)

**What changed.** Each module pallet's dock (pallet 0 beside platform a, pallet 1 beside platform b) now has a tilting top hinged at its back edge on the two stands (set at 0.50 m, was 0.752), lifted at the front to 15 deg, and a 1.134 m plate behind the stack, as layout data (a pallet's dock: layout/pallet_dock.h). The takes are planned at the tilt (retreat turned by the lean in the tool's frame, so it is Q's 45 deg in the world); the dock's top, jack and plate add 124 kg a platform (ours) and travel folded on the platform's outer edge.

**Why.** On this tree the fault count holds the opened pallets' modules in physics (task 487's model, now on main and in the count by default) and task 431's looks. Line Q with SAXM cups (v61, the chosen) counts 337 faults in 153 modules (2,202.6 per 1,000): 240 pallet_fallen and 82 pallet_moved, its modules blown off the opened stack from a 4 m/s gust, and 15 recovered look retries. On the 15 deg dock with its plate the same count finds 15 in 153 (98.0 per 1,000), every one a recovered look retry, and 0 pallet faults: every pallet module stays within 0.81 deg of its 3 deg take limit, 0 at every fixed gust 0-12 m/s, and the plate takes at most 2.97 kN of its 6.5 kN. Gates hold: mix 16.482 s a module at seed 1 (v61 16.415), 16.502 at seed 2, platforms 7,229.5 / 6,412.1 kg (+124 each), clearance 53.0 mm, work clearance 18.7 mm, torque 0.9112 of 0.93, 0 clips in physics on bay 0 of both types.

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 145.27 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 151.25 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 144.08 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.166 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.887 | - | higher | measured | physics/rover_cell_line_q_dock.json: steps 131 (module_arm_a 12 of 12, module_arm_b 15 of 15, nut_arm_0 10 of 10, nut_arm_1 10 of 10, rail_arm_0 15 of 15, rail_arm_1 15 of 15, rivet_arm_0a 15 of 15, rivet_arm_0b 15 of 15, rivet_arm_1a 12 of 12, rivet_arm_1b 12 of 12) of modules 0, 2, 1, 4, 3, 6, 5, 8, 7 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 (10 of the record's 10 rail sets) carried out in physics, 134.207302 s of one bay's 151.250310 s counted |
| P1 | part_count | 39 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 10 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 73 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 13641.6 | kg | gate | counted | the whole cell in transit, everything counted: the sum of its 140 rows of rover_cell/mass/rows.csv; published 3772.1, derived 6534.5, ours 3335.0 kg; no generator (the cell runs on site power); a gate on each platform since 2026-12-09, not a measure to lower |
| beside | transit_load_a_kg | 7229.5 | kg | gate | counted | platform a's rows (its skid and all it carries) |
| beside | transit_load_b_kg | 6412.1 | kg | gate | counted | platform b's rows (its skid and all it carries) |
| P1 | assumed_kg | 9869.5 | kg | lower | counted | kilograms whose basis is not published: derived 6534.5 + ours 3335.0 |
| beside | assumed_kg_derived | 6534.5 | kg | lower | counted | basis derived: computed from published inputs by our rule (pedestals, skid members) |
| beside | assumed_kg_ours | 3335 | kg | lower | counted | basis ours: an estimate with its reasoning |
| beside | robotics_in_transit_kg | 9056.0 | kg | gate | counted | the figure counted before task 329: the checker's transport row less infed parts (arms, tools, items), no skid, controller, cabling or power |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 16.48 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_line_q_dock) 145.27 s, at 8 (rover_cell_line_q_dock_m8) 134.93 s |
| mix | s_per_module_m9 | 16.14 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_line_q_dock |
| mix | s_per_module_m8 | 16.87 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_line_q_dock_m8's committed plan |
| mix | s_per_module_worse | 16.87 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 9.45 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 80.33 and 80.33 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.053 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| transit_load_a_kg | 7229.5 kg | <= 10700.0 kg | pass |
| transit_load_b_kg | 6412.1 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.9112 1 | <= 0.93 1 | pass |
| s_per_module | 16.4824 s | < 18 s | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v61.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v61) | Now (v62) | Difference |
|---|---|---|---|
| arms | 10 arms | 10 arms | 0 arms |
| assumed_kg | 9621.5 kg | 9869.5 kg | +248.0 kg |
| assumed_kg_derived | 6534.5 kg | 6534.5 kg | 0 kg |
| assumed_kg_ours | 3087 kg | 3335 kg | +248 kg |
| cycle_s | 143.13 s per bay | 145.27 s per bay | +2.14 s per bay |
| driven_axes | 73 | 73 | 0 |
| failures_per_bay | 0.166 | 0.166 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 136.11 s | 144.08 s | +7.97 s |
| mass_in_transit_kg | 13393.6 kg | 13641.6 kg | +248.0 kg |
| one_bay_s | 157.31 s | 151.25 s | -6.06 s |
| part_count | 39 | 39 | 0 |
| physics_share | 0.869 | 0.887 | +0.0181 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |
| robotics_in_transit_kg | 8808.0 kg | 9056.0 kg | +248.0 kg |
| transit_load_a_kg | 7105.5 kg | 7229.5 kg | +124.0 kg |
| transit_load_b_kg | 6288.1 kg | 6412.1 kg | +124.0 kg |

**Candidates it was chosen over.**

| Version | Cycle time | One bay | Arms | Part count | Mass in transit | Failures per bay | Cycle time is | Recording | Layout | Commit | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| v62 (this version) | 145.27 s per bay | 151.25 s | 10 | 39 | 13641.6 kg (whole cell) | 0.166 | planned | [v62.gif](../docs/evolution/v62.gif) | [rover_cell_line_q_dock.json](../rover_cell/layouts/rover_cell_line_q_dock.json) | [d3433798](https://github.com/org-004/solar-bay-assembly/commit/d3433798) | superseded |
| v65 | 126.32 s per bay | 129.32 s | 10 | 39 | 10541.0 kg (whole cell) | 0.166 | planned | [v65.gif](../docs/evolution/v65.gif) | [rover_cell_line_q_shaded_dock_seat_rails_hover.json](../rover_cell/layouts/rover_cell_line_q_shaded_dock_seat_rails_hover.json) | [d7f2f105](https://github.com/org-004/solar-bay-assembly/commit/d7f2f105) | superseded |

**Files.** [layout](../rover_cell/layouts/rover_cell_line_q_dock.json), [plan](../rover_cell/plans/rover_cell_line_q_dock.json), [scorecard](../rover_cell/scores/rover_cell_line_q_dock.json)

## v61 Line Q with SAXM cups: line Q with each module gripper on 16 Schmalz SAXM 100 bell cups

![v61  2026-12-10  Line Q with SAXM cups: line Q with each module gripper on 16 Schmalz SAXM 100 bell cups; cycle 143.13 s per bay (planned), 10 arms](../docs/evolution/v61.gif)

2026-12-10, superseded, commit [475ca574](https://github.com/org-004/solar-bay-assembly/commit/475ca574)

**What changed.** Each module arm's gripper holds the module on 16 Schmalz SAXM 100 ED-85 bell cups (10.01.19.00009, 412 N at -0.6 bar, 4 x 4 at 0.297 x 0.112 m) in place of Q's 16 SAB 100 bellows cups (190 N), as the gripper's own data (its tool's cups, which the fault count reads); the cups' box 1.003 x 0.448 m inside the 1.2 x 0.6 m plate; a SAXM row of 16 at Schmalz's 33.8 g a platform. Nothing else of Q changes.

**Why.** Every fault counted on Q is a suction grip slipping on wet glass: 32 in 153 modules (209 per 1,000) under task 471's grip model with Q's SAB 100 cups. With SAXM 100 cups the fault count on this tree finds 0 in 153 (fewer than 3 in 153): the most friction any take needs is 0.177 against wet glass's lowest 0.20 and dry glass's 0.5 (safety 2.83). Gates hold: mix 16.415 s a module at seed 1, 16.251 at seed 2 (Q 16.372 / 16.260: the planner's draw, not the cups), platforms 7,105.5 / 6,288.1 kg (+0.5 each), clearance 53.1 mm, torque 0.9112 of 0.93.

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 143.13 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 157.31 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 136.11 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.166 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.869 | - | higher | measured | physics/rover_cell_line_q_saxm.json: steps 131 (module_arm_a 12 of 12, module_arm_b 15 of 15, nut_arm_0 10 of 10, nut_arm_1 10 of 10, rail_arm_0 15 of 15, rail_arm_1 15 of 15, rivet_arm_0a 15 of 15, rivet_arm_0b 15 of 15, rivet_arm_1a 12 of 12, rivet_arm_1b 12 of 12) of modules 0, 2, 1, 4, 3, 6, 5, 8, 7 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 (10 of the record's 10 rail sets) carried out in physics, 136.730197 s of one bay's 157.305875 s counted |
| P1 | part_count | 39 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 10 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 73 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 13393.6 | kg | gate | counted | the whole cell in transit, everything counted: the sum of its 134 rows of rover_cell/mass/rows.csv; published 3772.1, derived 6534.5, ours 3087.0 kg; no generator (the cell runs on site power); a gate on each platform since 2026-12-09, not a measure to lower |
| beside | transit_load_a_kg | 7105.5 | kg | gate | counted | platform a's rows (its skid and all it carries) |
| beside | transit_load_b_kg | 6288.1 | kg | gate | counted | platform b's rows (its skid and all it carries) |
| P1 | assumed_kg | 9621.5 | kg | lower | counted | kilograms whose basis is not published: derived 6534.5 + ours 3087.0 |
| beside | assumed_kg_derived | 6534.5 | kg | lower | counted | basis derived: computed from published inputs by our rule (pedestals, skid members) |
| beside | assumed_kg_ours | 3087 | kg | lower | counted | basis ours: an estimate with its reasoning |
| beside | robotics_in_transit_kg | 8808.0 | kg | gate | counted | the figure counted before task 329: the checker's transport row less infed parts (arms, tools, items), no skid, controller, cabling or power |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 16.42 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_line_q_saxm) 143.13 s, at 8 (rover_cell_line_q_saxm_m8) 135.93 s |
| mix | s_per_module_m9 | 15.90 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_line_q_saxm |
| mix | s_per_module_m8 | 16.99 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_line_q_saxm_m8's committed plan |
| mix | s_per_module_worse | 16.99 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 9.45 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 80.33 and 80.33 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.0531 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| transit_load_a_kg | 7105.5 kg | <= 10700.0 kg | pass |
| transit_load_b_kg | 6288.1 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.9112 1 | <= 0.93 1 | pass |
| s_per_module | 16.4154 s | < 18 s | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v60.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v60) | Now (v61) | Difference |
|---|---|---|---|
| arms | 10 arms | 10 arms | 0 arms |
| assumed_kg | 9621.5 kg | 9621.5 kg | 0.0 kg |
| assumed_kg_derived | 6534.5 kg | 6534.5 kg | 0 kg |
| assumed_kg_ours | 3087 kg | 3087 kg | 0 kg |
| cycle_s | 142.42 s per bay | 143.13 s per bay | +0.70 s per bay |
| driven_axes | 73 | 73 | 0 |
| failures_per_bay | 0.166 | 0.166 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 136.11 s | 136.11 s | +0.00 s |
| mass_in_transit_kg | 13392.5 kg | 13393.6 kg | +1.1 kg |
| one_bay_s | 155.20 s | 157.31 s | +2.11 s |
| part_count | 39 | 39 | 0 |
| physics_share | 0.878 | 0.869 | -0.00905 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |
| robotics_in_transit_kg | 8808.0 kg | 8808.0 kg | 0.0 kg |
| transit_load_a_kg | 7104.9 kg | 7105.5 kg | +0.6 kg |
| transit_load_b_kg | 6287.5 kg | 6288.1 kg | +0.6 kg |

**Candidates it was chosen over.**

| Version | Cycle time | One bay | Arms | Part count | Mass in transit | Failures per bay | Cycle time is | Recording | Layout | Commit | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| v61 (this version) | 143.13 s per bay | 157.31 s | 10 | 39 | 13393.6 kg (whole cell) | 0.166 | planned | [v61.gif](../docs/evolution/v61.gif) | [rover_cell_line_q_saxm.json](../rover_cell/layouts/rover_cell_line_q_saxm.json) | [475ca574](https://github.com/org-004/solar-bay-assembly/commit/475ca574) | superseded |
| v62 | 145.27 s per bay | 151.25 s | 10 | 39 | 13641.6 kg (whole cell) | 0.166 | planned | [v62.gif](../docs/evolution/v62.gif) | [rover_cell_line_q_dock.json](../rover_cell/layouts/rover_cell_line_q_dock.json) | [d3433798](https://github.com/org-004/solar-bay-assembly/commit/d3433798) | superseded |
| v64 | 140.44 s per bay | 151.77 s | 10 | 39 | 10293.0 kg (whole cell) | 0.166 | planned | [v64.gif](../docs/evolution/v64.gif) | [rover_cell_line_q_shaded.json](../rover_cell/layouts/rover_cell_line_q_shaded.json) | [f9d9b322](https://github.com/org-004/solar-bay-assembly/commit/f9d9b322) | candidate |

**Files.** [layout](../rover_cell/layouts/rover_cell_line_q_saxm.json), [plan](../rover_cell/plans/rover_cell_line_q_saxm.json), [scorecard](../rover_cell/scores/rover_cell_line_q_saxm.json)

## v60 Line Q: line P under task 423's skirted shade canopy C1, every arm planned under its 3.40 m ceiling

![v60  2026-12-10  Line Q: line P under task 423's skirted shade canopy C1, every arm planned under its 3.40 m ceiling; cycle 142.42 s per bay (planned), 10 arms](../docs/evolution/v60.gif)

2026-12-10, superseded, commit [7c1d1c54](https://github.com/org-004/solar-bay-assembly/commit/7c1d1c54)

**What changed.** Task 423's canopy C1 on line P's platforms as the layout's canopy: half a roof (underside 3.45 m), a side and a +Y skirt and two masts a platform, 1,550.2 kg a platform, stowed in a 2.85 m band; the roof, skirts, masts and a cell-wide ceiling at 3.45 m are obstacles to every arm at C16's 50 mm in the checker, planner, verifier and physics; masts moved off module_arm_a's swing

**Why.** Direct sun on the depth cameras is the largest site cause on record (411); under C1 no rail or module look sees direct sun at sun >= 15 deg (worst look 15.5 klux), and the arms must stay under the roof to have it. Every gate of task 430 holds on seed 1: mix 16.337 s a module, platforms 7,104.9 / 6,287.5 kg, C16, physics clip-free on both types; seed 2's bay of 8 blocks in the scheduler (see docs/rover-cell-line-q/README.md)

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 142.42 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 155.20 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 136.11 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.166 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.878 | - | higher | measured | physics/rover_cell_line_q.json: steps 131 (module_arm_a 12 of 12, module_arm_b 15 of 15, nut_arm_0 10 of 10, nut_arm_1 10 of 10, rail_arm_0 15 of 15, rail_arm_1 15 of 15, rivet_arm_0a 15 of 15, rivet_arm_0b 15 of 15, rivet_arm_1a 12 of 12, rivet_arm_1b 12 of 12) of modules 0, 2, 1, 4, 3, 6, 5, 8, 7 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 (10 of the record's 10 rail sets) carried out in physics, 136.301841 s of one bay's 155.197758 s counted |
| P1 | part_count | 39 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 10 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 73 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 13392.5 | kg | gate | counted | the whole cell in transit, everything counted: the sum of its 132 rows of rover_cell/mass/rows.csv; published 3771.0, derived 6534.5, ours 3087.0 kg; no generator (the cell runs on site power); a gate on each platform since 2026-12-09, not a measure to lower |
| beside | transit_load_a_kg | 7104.9 | kg | gate | counted | platform a's rows (its skid and all it carries) |
| beside | transit_load_b_kg | 6287.5 | kg | gate | counted | platform b's rows (its skid and all it carries) |
| P1 | assumed_kg | 9621.5 | kg | lower | counted | kilograms whose basis is not published: derived 6534.5 + ours 3087.0 |
| beside | assumed_kg_derived | 6534.5 | kg | lower | counted | basis derived: computed from published inputs by our rule (pedestals, skid members) |
| beside | assumed_kg_ours | 3087 | kg | lower | counted | basis ours: an estimate with its reasoning |
| beside | robotics_in_transit_kg | 8808.0 | kg | gate | counted | the figure counted before task 329: the checker's transport row less infed parts (arms, tools, items), no skid, controller, cabling or power |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 16.37 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_line_q) 142.42 s, at 8 (rover_cell_line_q_m8) 135.90 s |
| mix | s_per_module_m9 | 15.82 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_line_q |
| mix | s_per_module_m8 | 16.99 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_line_q_m8's committed plan |
| mix | s_per_module_worse | 16.99 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 9.45 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 80.33 and 80.33 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.0531 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| transit_load_a_kg | 7104.9 kg | <= 10700.0 kg | pass |
| transit_load_b_kg | 6287.5 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.9112 1 | <= 0.93 1 | pass |
| s_per_module | 16.3718 s | < 18 s | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v58.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v58) | Now (v60) | Difference |
|---|---|---|---|
| arms | 10 arms | 10 arms | 0 arms |
| assumed_kg | 6520.9 kg | 9621.5 kg | +3100.6 kg |
| assumed_kg_derived | 5248.1 kg | 6534.5 kg | +1286.4 kg |
| assumed_kg_ours | 1272.8 kg | 3087 kg | +1814.2 kg |
| cycle_s | 140.44 s per bay | 142.42 s per bay | +1.98 s per bay |
| driven_axes | 73 | 73 | 0 |
| failures_per_bay | 0.166 | 0.166 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 134.84 s | 136.11 s | +1.27 s |
| mass_in_transit_kg | 10291.9 kg | 13392.5 kg | +3100.6 kg |
| one_bay_s | 151.77 s | 155.20 s | +3.43 s |
| part_count | 39 | 39 | 0 |
| physics_share | 0.881 | 0.878 | -0.00322 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |
| robotics_in_transit_kg | 5707.6 kg | 8808.0 kg | +3100.4 kg |
| transit_load_a_kg | 5554.6 kg | 7104.9 kg | +1550.3 kg |
| transit_load_b_kg | 4737.2 kg | 6287.5 kg | +1550.3 kg |

**Candidates it was chosen over.**

| Version | Cycle time | One bay | Arms | Part count | Mass in transit | Failures per bay | Cycle time is | Recording | Layout | Commit | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| v60 (this version) | 142.42 s per bay | 155.20 s | 10 | 39 | 13392.5 kg (whole cell) | 0.166 | planned | [v60.gif](../docs/evolution/v60.gif) | [rover_cell_line_q.json](../rover_cell/layouts/rover_cell_line_q.json) | [7c1d1c54](https://github.com/org-004/solar-bay-assembly/commit/7c1d1c54) | superseded |
| v61 | 143.13 s per bay | 157.31 s | 10 | 39 | 13393.6 kg (whole cell) | 0.166 | planned | [v61.gif](../docs/evolution/v61.gif) | [rover_cell_line_q_saxm.json](../rover_cell/layouts/rover_cell_line_q_saxm.json) | [475ca574](https://github.com/org-004/solar-bay-assembly/commit/475ca574) | superseded |

**Files.** [layout](../rover_cell/layouts/rover_cell_line_q.json), [plan](../rover_cell/plans/rover_cell_line_q.json), [scorecard](../rover_cell/scores/rover_cell_line_q.json)

## v58 Line P: one KR 210 a module pallet, one module at a time, with line M's battery rivet arms on a float and run 292's rail

![v58  2026-12-10  Line P: one KR 210 a module pallet, one module at a time, with line M's battery rivet arms on a float and run 292's rail; cycle 140.44 s per bay (planned), 10 arms](../docs/evolution/v58.gif)

2026-12-10, superseded, commit the commit that added v58: `git log --format=%h -S '"id": "v58"' -- rover_cell/versions.json | tail -1`

**What changed.** Line K's module station (v52: two KUKA KR 210 R2700-2 on pedestals, one on each platform beside its own pallet, each taking one module at a time with a one-module gripper and holding it for its two tack rivets) with line M's rivet station (four KR 10 R1100-2 with twin battery rivet heads on an XY float and bowl presenters, no compressed air, the rivet move started early), run 292's rail (7.1 x 13.5 mm slots over a caged plate, rivet ABP-4U8-M9, 3.3 s a set), index_settle_s 1.15 and both KR 210s timed at 0.86 of their motors; mass rows from O's and K's, skids and pedestals sized on P's own plans.

**Why.** The owner (2026-12-09): one module arm to each pallet, one module at a time; O's two-module gripper can no longer be chosen. Every gate passes: mix 16.034 s a module on seed 1 (140.44 s at 9, 132.14 s at 8) and 16.092 on seed 2; mixed runs 999888 / 888999 15.649 / 15.786 s a module, both exit 0; physics on bay 0 of both types, 0 clips (KR 210 worst 0.959, j2); platforms 5,554.6 / 4,737.2 kg against 10,700 each (10,291.9 kg in all); every arm within its torque limit (KR 210 0.86 of 0.88). Fault count (task 410's): 0 in 153 modules with run 292's slots (line O 65.4 per 1,000 with the 7.0 x 9.0 slots).

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 140.44 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 151.77 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 134.84 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.166 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.881 | - | higher | measured | physics/rover_cell_line_p.json: steps 131 (module_arm_a 12 of 12, module_arm_b 15 of 15, nut_arm_0 10 of 10, nut_arm_1 10 of 10, rail_arm_0 15 of 15, rail_arm_1 15 of 15, rivet_arm_0a 15 of 15, rivet_arm_0b 15 of 15, rivet_arm_1a 12 of 12, rivet_arm_1b 12 of 12) of modules 0, 2, 1, 4, 3, 6, 5, 8, 7 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 (10 of the record's 10 rail sets) carried out in physics, 133.778521 s of one bay's 151.767599 s counted |
| P1 | part_count | 39 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 10 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 73 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 10291.9 | kg | gate | counted | the whole cell in transit, everything counted: the sum of its 116 rows of rover_cell/mass/rows.csv; published 3771.0, derived 5248.1, ours 1272.8 kg; no generator (the cell runs on site power); a gate on each platform since 2026-12-09, not a measure to lower |
| beside | transit_load_a_kg | 5554.6 | kg | gate | counted | platform a's rows (its skid and all it carries) |
| beside | transit_load_b_kg | 4737.2 | kg | gate | counted | platform b's rows (its skid and all it carries) |
| P1 | assumed_kg | 6520.9 | kg | lower | counted | kilograms whose basis is not published: derived 5248.1 + ours 1272.8 |
| beside | assumed_kg_derived | 5248.1 | kg | lower | counted | basis derived: computed from published inputs by our rule (pedestals, skid members) |
| beside | assumed_kg_ours | 1272.8 | kg | lower | counted | basis ours: an estimate with its reasoning |
| beside | robotics_in_transit_kg | 5707.6 | kg | gate | counted | the figure counted before task 329: the checker's transport row less infed parts (arms, tools, items), no skid, controller, cabling or power |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 16.03 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_line_p) 140.44 s, at 8 (rover_cell_line_p_m8) 132.14 s |
| mix | s_per_module_m9 | 15.60 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_line_p |
| mix | s_per_module_m8 | 16.52 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_line_p_m8's committed plan |
| mix | s_per_module_worse | 16.52 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 9.45 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 80.33 and 80.33 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.053 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| transit_load_a_kg | 5554.6 kg | <= 10700.0 kg | pass |
| transit_load_b_kg | 4737.2 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.9112 1 | <= 0.93 1 | pass |
| s_per_module | 16.0343 s | < 18 s | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v56.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v56) | Now (v58) | Difference |
|---|---|---|---|
| arms | 9 arms | 10 arms | +1 arms |
| assumed_kg | 5416.9 kg | 6520.9 kg | +1104.0 kg |
| assumed_kg_derived | 4190.7 kg | 5248.1 kg | +1057.4 kg |
| assumed_kg_ours | 1226.2 kg | 1272.8 kg | +46.6 kg |
| cycle_s | 148.10 s per bay | 140.44 s per bay | -7.65 s per bay |
| driven_axes | 66 | 73 | +7 |
| failures_per_bay | 0.166 | 0.166 | +0.0004 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 140.90 s | 134.84 s | -6.06 s |
| mass_in_transit_kg | 7655.2 kg | 10291.9 kg | +2636.7 kg |
| one_bay_s | 160.99 s | 151.77 s | -9.22 s |
| part_count | 37 | 39 | +2 |
| physics_share | 0.912 | 0.881 | -0.0309 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |
| robotics_in_transit_kg | 3748.6 kg | 5707.6 kg | +1959.0 kg |
| transit_load_a_kg | 5247.3 kg | 5554.6 kg | +307.3 kg |
| transit_load_b_kg | 2407.9 kg | 4737.2 kg | +2329.3 kg |

**Candidates it was chosen over.**

| Version | Cycle time | One bay | Arms | Part count | Mass in transit | Failures per bay | Cycle time is | Recording | Layout | Commit | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| v58 (this version) | 140.44 s per bay | 151.77 s | 10 | 39 | 10291.9 kg (whole cell) | 0.166 | planned | [v58.gif](../docs/evolution/v58.gif) | [rover_cell_line_p.json](../rover_cell/layouts/rover_cell_line_p.json) | the commit that added v58: `git log --format=%h -S '"id": "v58"' -- rover_cell/versions.json \| tail -1` | superseded |
| v59 | 132.96 s per bay | 143.05 s | 10 | 39 | 10291.9 kg (whole cell) | 0.166 | planned | [v59.gif](../docs/evolution/v59.gif) | [rover_cell_line_p_round.json](../rover_cell/layouts/rover_cell_line_p_round.json) | the commit that added v59: `git log --format=%h -S '"id": "v59"' -- rover_cell/versions.json \| tail -1` | candidate |
| v60 | 142.42 s per bay | 155.20 s | 10 | 39 | 13392.5 kg (whole cell) | 0.166 | planned | [v60.gif](../docs/evolution/v60.gif) | [rover_cell_line_q.json](../rover_cell/layouts/rover_cell_line_q.json) | [7c1d1c54](https://github.com/org-004/solar-bay-assembly/commit/7c1d1c54) | superseded |
| v63 | 135.71 s per bay | 146.06 s | 10 | 39 | 10291.9 kg (whole cell) | 0.166 | planned | [v63.gif](../docs/evolution/v63.gif) | [rover_cell_line_p_diag.json](../rover_cell/layouts/rover_cell_line_p_diag.json) | [e0af2a88](https://github.com/org-004/solar-bay-assembly/commit/e0af2a88) | candidate |

**Files.** [layout](../rover_cell/layouts/rover_cell_line_p.json), [plan](../rover_cell/plans/rover_cell_line_p.json), [scorecard](../rover_cell/scores/rover_cell_line_p.json)

## v56 Line O: line N with its module pallets placed where the KR 210 swings less, on lighter docks, and the take's retreat in each pallet's own frame

![v56  2026-12-09  Line O: line N with its module pallets placed where the KR 210 swings less, on lighter docks, and the take's retreat in each pallet's own frame; cycle 148.10 s per bay (planned), 9 arms](../docs/evolution/v56.gif)

2026-12-09, superseded, commit the commit that added v56: `git log --format=%h -S '"id": "v56"' -- rover_cell/versions.json | tail -1`

**What changed.** Line N (v55, task 385) with task 382's pallet placement: pallet 0 at (-4.55, -2.05) yaw 90 beside platform a's -X side, pallet 1 at (-2.70, -3.85) yaw 180 beyond its -Y end; each port moved with its deck; the module arm's wait pose moved over the new pallet 0; the take's retreat given in the pallet's own frame (new approach frame "pallet", layout/layout_line.h, tested by //layout:pallet_frame_test); one fabricated steel dock a pallet (90.4 kg, derived) in place of two Uline H-2508 stands (113.4 kg each, published); the KR 210 timed at 0.86 throughout (physics on O's plans clipped the closed pair's set at 0.88: +0.122 at j3); skids re-run through skid.py on O's plans (module arm pedestal 645 -> 665 kg).

**Why.** Mass in transit 7,908.0 -> 7,655.2 kg (-252.8) with every gate passing: mix 17.054 s a module on seed 1 (148.10 s at 9, 141.83 s at 8) and 17.191 on seed 2 (N 17.388); mixed runs 999888 / 888999 16.705 / 16.645 s a module, both exit 0; physics on bay 0 of both types with every arm, 0 clips (KR 210 worst 0.988 j3 at 9, 0.976 j6; 0.973 j6 at 8), physics_share 0.912; least clearance 0.053 m, work clearance 0.0187 m, torque 0.8596 of 0.86. The pallets on the bed (R3) were planned too: 17.924 on seed 1 but 18.033 on seed 2, over the gate, so not registered.

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 148.10 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 160.99 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 140.90 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.166 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.912 | - | higher | measured | physics/rover_cell_line_o.json: steps 127 (module_arm 23 of 23, nut_arm_0 10 of 10, nut_arm_1 10 of 10, rail_arm_0 15 of 15, rail_arm_1 15 of 15, rivet_arm_0a 15 of 15, rivet_arm_0b 15 of 15, rivet_arm_1a 12 of 12, rivet_arm_1b 12 of 12) of modules 0, 2, 1, 4, 3, 6, 5, 8, 7 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 (10 of the record's 10 rail sets) carried out in physics, 146.885639 s of one bay's 160.992043 s counted |
| P1 | part_count | 37 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 9 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 66 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 7655.2 | kg | gate | counted | the whole cell in transit, everything counted: the sum of its 108 rows of rover_cell/mass/rows.csv; published 2238.3, derived 4190.7, ours 1226.2 kg; no generator (the cell runs on site power); a gate on each platform since 2026-12-09, not a measure to lower |
| beside | transit_load_a_kg | 5247.3 | kg | gate | counted | platform a's rows (its skid and all it carries) |
| beside | transit_load_b_kg | 2407.9 | kg | gate | counted | platform b's rows (its skid and all it carries) |
| P1 | assumed_kg | 5416.9 | kg | lower | counted | kilograms whose basis is not published: derived 4190.7 + ours 1226.2 |
| beside | assumed_kg_derived | 4190.7 | kg | lower | counted | basis derived: computed from published inputs by our rule (pedestals, skid members) |
| beside | assumed_kg_ours | 1226.2 | kg | lower | counted | basis ours: an estimate with its reasoning |
| beside | robotics_in_transit_kg | 3748.6 | kg | gate | counted | the figure counted before task 329: the checker's transport row less infed parts (arms, tools, items), no skid, controller, cabling or power |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 17.05 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_line_o) 148.10 s, at 8 (rover_cell_line_o_m8) 141.83 s |
| mix | s_per_module_m9 | 16.46 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_line_o |
| mix | s_per_module_m8 | 17.73 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_line_o_m8's committed plan |
| mix | s_per_module_worse | 17.73 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 10.09 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 84.47 and 87.03 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.053 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| transit_load_a_kg | 5247.3 kg | <= 10700.0 kg | pass |
| transit_load_b_kg | 2407.9 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.8596 1 | <= 0.86 1 | pass |
| s_per_module | 17.0544 s | < 18 s | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v55.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v55) | Now (v56) | Difference |
|---|---|---|---|
| arms | 9 arms | 9 arms | 0 arms |
| assumed_kg | 5216.1 kg | 5416.9 kg | +200.8 kg |
| assumed_kg_derived | 3989.9 kg | 4190.7 kg | +200.8 kg |
| assumed_kg_ours | 1226.2 kg | 1226.2 kg | 0 kg |
| cycle_s | 149.62 s per bay | 148.10 s per bay | -1.52 s per bay |
| driven_axes | 66 | 66 | 0 |
| failures_per_bay | 0.166 | 0.166 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 144.14 s | 140.90 s | -3.24 s |
| mass_in_transit_kg | 7908.0 kg | 7655.2 kg | -252.8 kg |
| one_bay_s | 160.24 s | 160.99 s | +0.75 s |
| part_count | 37 | 37 | 0 |
| physics_share | 0.903 | 0.912 | +0.0093 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |
| robotics_in_transit_kg | 3748.6 kg | 3748.6 kg | 0.0 kg |
| transit_load_a_kg | 5500.2 kg | 5247.3 kg | -252.9 kg |
| transit_load_b_kg | 2407.9 kg | 2407.9 kg | 0.0 kg |

**Candidates it was chosen over.**

| Version | Cycle time | One bay | Arms | Part count | Mass in transit | Failures per bay | Cycle time is | Recording | Layout | Commit | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| v56 (this version) | 148.10 s per bay | 160.99 s | 9 | 37 | 7655.2 kg (whole cell) | 0.166 | planned | [v56.gif](../docs/evolution/v56.gif) | [rover_cell_line_o.json](../rover_cell/layouts/rover_cell_line_o.json) | the commit that added v56: `git log --format=%h -S '"id": "v56"' -- rover_cell/versions.json \| tail -1` | superseded |
| v57 | 114.14 s per bay | 121.20 s | 10 | 39 | 13201.7 kg (whole cell) | 0.166 | planned | [v57.gif](../docs/evolution/v57.gif) | [rover_cell_line_k_seat_rails_round.json](../rover_cell/layouts/rover_cell_line_k_seat_rails_round.json) | the commit that added v57: `git log --format=%h -S '"id": "v57"' -- rover_cell/versions.json \| tail -1` | candidate |

**Files.** [layout](../rover_cell/layouts/rover_cell_line_o.json), [plan](../rover_cell/plans/rover_cell_line_o.json), [scorecard](../rover_cell/scores/rover_cell_line_o.json)

## v55 Line N: line M with its KR 210 timed within the pair gripper's physics limits, and a physics record of both bay types

![v55  2026-12-09  Line N: line M with its KR 210 timed within the pair gripper's physics limits, and a physics record of both bay types; cycle 149.62 s per bay (planned), 9 arms](../docs/evolution/v55.gif)

2026-12-09, superseded, commit the commit that added v55: `git log --format=%h -S '"id": "v55"' -- rover_cell/versions.json | tail -1`

**What changed.** Line M (v54, task 368) with the module arm (KR 210 R2700-2, two-module gripper) timed at 0.86 of its motors' torque while it holds one module off the flange's axis and 0.88 otherwise (off_axis_torque_limit), in place of 0.87 throughout. New in the gate and the planner (layout/torque_limits.h): a KR 210 with a pair gripper is held to 0.86 on segments holding one module off its axis (run 369: +0.130 of physics over inverse dynamics there), 0.88 elsewhere; plan_layout refuses a pair arm timed over them. M and L now fail the torque gate (0.87 against 0.86).

**Why.** M's 17.39 s a module was not physics-feasible: run 369 clipped L's KR 210 at j3 on the same path at 0.87. N is: bay 0 of both types run in physics with every arm, 0 clips (KR 210 worst 0.989 j3 at 9, 0.995 j6 at 8; KR 10s 0.892; KR 20s 0.874), physics_share 0 -> 0.903 / 0.906. Planned 149.62 s at 9, 145.97 s at 8; mix 17.388 s a module (M 17.390; 0.86 throughout would be 17.445); torque 0.88 of 0.88 (0.86 off the axis); 7,908.0 kg in transit (task 381's skids); mixed runs verify (17.04 / 17.19 s a module). The twin head's A6 swap and the presenter pick fit in the moves and waits they are given (least slack 0.137 s and 2.30 s).

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 149.62 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 160.24 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 144.14 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.166 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.903 | - | higher | measured | physics/rover_cell_line_n.json: steps 127 (module_arm 23 of 23, nut_arm_0 10 of 10, nut_arm_1 10 of 10, rail_arm_0 15 of 15, rail_arm_1 15 of 15, rivet_arm_0a 15 of 15, rivet_arm_0b 15 of 15, rivet_arm_1a 12 of 12, rivet_arm_1b 12 of 12) of modules 0, 2, 1, 4, 3, 6, 5, 8, 7 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 (10 of the record's 10 rail sets) carried out in physics, 144.706808 s of one bay's 160.237456 s counted |
| P1 | part_count | 37 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 9 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 66 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 7908.0 | kg | gate | counted | the whole cell in transit, everything counted: the sum of its 108 rows of rover_cell/mass/rows.csv; published 2691.9, derived 3989.9, ours 1226.2 kg; no generator (the cell runs on site power); a gate on each platform since 2026-12-09, not a measure to lower |
| beside | transit_load_a_kg | 5500.2 | kg | gate | counted | platform a's rows (its skid and all it carries) |
| beside | transit_load_b_kg | 2407.9 | kg | gate | counted | platform b's rows (its skid and all it carries) |
| P1 | assumed_kg | 5216.1 | kg | lower | counted | kilograms whose basis is not published: derived 3989.9 + ours 1226.2 |
| beside | assumed_kg_derived | 3989.9 | kg | lower | counted | basis derived: computed from published inputs by our rule (pedestals, skid members) |
| beside | assumed_kg_ours | 1226.2 | kg | lower | counted | basis ours: an estimate with its reasoning |
| beside | robotics_in_transit_kg | 3748.6 | kg | gate | counted | the figure counted before task 329: the checker's transport row less infed parts (arms, tools, items), no skid, controller, cabling or power |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 17.39 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_line_n) 149.62 s, at 8 (rover_cell_line_n_m8) 145.97 s |
| mix | s_per_module_m9 | 16.62 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_line_n |
| mix | s_per_module_m8 | 18.25 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_line_n_m8's committed plan |
| mix | s_per_module_worse | 18.25 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 10.14 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 84.90 and 87.49 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.053 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| transit_load_a_kg | 5500.2 kg | <= 10700.0 kg | pass |
| transit_load_b_kg | 2407.9 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.88 1 | <= 0.88 1 | pass |
| s_per_module | 17.3876 s | < 18 s | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v54.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v54) | Now (v55) | Difference |
|---|---|---|---|
| arms | 9 arms | 9 arms | 0 arms |
| assumed_kg | 5216.1 kg | 5216.1 kg | 0.0 kg |
| assumed_kg_derived | 3989.9 kg | 3989.9 kg | 0 kg |
| assumed_kg_ours | 1226.2 kg | 1226.2 kg | 0 kg |
| cycle_s | 149.64 s per bay | 149.62 s per bay | -0.03 s per bay |
| driven_axes | 66 | 66 | 0 |
| failures_per_bay | 0.166 | 0.166 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 144.07 s | 144.14 s | +0.07 s |
| mass_in_transit_kg | 7908.0 kg | 7908.0 kg | 0.0 kg |
| one_bay_s | 160.32 s | 160.24 s | -0.08 s |
| part_count | 37 | 37 | 0 |
| physics_share | 0 | 0.903 | +0.903 (counted → measured) |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |
| robotics_in_transit_kg | 3748.6 kg | 3748.6 kg | 0.0 kg |
| transit_load_a_kg | 5500.2 kg | 5500.2 kg | 0.0 kg |
| transit_load_b_kg | 2407.9 kg | 2407.9 kg | 0.0 kg |

**Files.** [layout](../rover_cell/layouts/rover_cell_line_n.json), [plan](../rover_cell/plans/rover_cell_line_n.json), [scorecard](../rover_cell/scores/rover_cell_line_n.json)

## v54 Line M: line L with four KR 10 rivet arms, each with a twin battery rivet head on an XY float; no compressed air

![v54  2026-12-09  Line M: line L with four KR 10 rivet arms, each with a twin battery rivet head on an XY float; no compressed air; cycle 149.64 s per bay (planned), 9 arms](../docs/evolution/v54.gif)

2026-12-09, superseded, commit the commit that added v54: `git log --format=%h -S '"id": "v54"' -- rover_cell/versions.json | tail -1`

**What changed.** Line L (task 368) with its four KR 20 rivet arms replaced by four KUKA KR 10 R1100-2 (run 332's placement: 1.08 m out, base 0.90 m), each carrying two Huck BV4500-118 battery tools on one mount with a SCHUNK AGE-F-XY-063-1 XY float built into it (8.28 kg at Lz 0.103 m, inside the KR 10's 9 kg payload curve; runs 350 and 349), loaded with loose rivets from a bowl presenter beside each arm while it waits. The four GAV HF supply units and hose packages, the compressor, receiver and air filters are gone. New in the planner and verifier: line.rivet_move_early, each rivet arm moves to its tack's approach while the module arm sets the pair and rises into the hole when the set's work ends.

**Why.** Then the lightest layout passing every gate (329's rule, retired on 2026-12-09: mass in transit is a gate since): 10,845.8 -> 8,275.1 kg in transit (a 5,804.9, b 2,470.2 kg; one truck); 9 arms (6 KR 10, 2 KR 20, 1 KR 210). Planned 149.64 s at 9, 145.98 s at 8; mix 17.87 -> 17.39 s a module (the KR 10 rivet arms alone planned 18.01; the tack move during the set took 0.62 s back); torque 0.87 of 0.88; 0 failing check rows; clearance 0.053 m. The module arm binds (busy 23.8 s of a 27.2 s stop). Mixed runs verify (17.04 / 17.19 s a module). Worst rivet tool offset during an insertion 0.68 mm against the float's 4 mm; 64 placement corners pass. The KR 210 on a 1.0 m pedestal fails rover rows at the set.

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 149.64 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 160.32 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 144.07 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.166 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0 | - | higher | counted | no committed, repeatable run in physics of this layout's arms and parts |
| P1 | part_count | 37 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 9 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 66 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 7908.0 | kg | gate | counted | the whole cell in transit, everything counted: the sum of its 108 rows of rover_cell/mass/rows.csv; published 2691.9, derived 3989.9, ours 1226.2 kg; no generator (the cell runs on site power); a gate on each platform since 2026-12-09, not a measure to lower |
| beside | transit_load_a_kg | 5500.2 | kg | gate | counted | platform a's rows (its skid and all it carries) |
| beside | transit_load_b_kg | 2407.9 | kg | gate | counted | platform b's rows (its skid and all it carries) |
| P1 | assumed_kg | 5216.1 | kg | lower | counted | kilograms whose basis is not published: derived 3989.9 + ours 1226.2 |
| beside | assumed_kg_derived | 3989.9 | kg | lower | counted | basis derived: computed from published inputs by our rule (pedestals, skid members) |
| beside | assumed_kg_ours | 1226.2 | kg | lower | counted | basis ours: an estimate with its reasoning |
| beside | robotics_in_transit_kg | 3748.6 | kg | gate | counted | the figure counted before task 329: the checker's transport row less infed parts (arms, tools, items), no skid, controller, cabling or power |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 17.39 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_line_m) 149.64 s, at 8 (rover_cell_line_m_m8) 145.98 s |
| mix | s_per_module_m9 | 16.63 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_line_m |
| mix | s_per_module_m8 | 18.25 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_line_m_m8's committed plan |
| mix | s_per_module_worse | 18.25 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 10.14 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 84.90 and 87.49 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.053 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| transit_load_a_kg | 5500.2 kg | <= 10700.0 kg | pass |
| transit_load_b_kg | 2407.9 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.8692 1 | <= 0.86 1 | FAIL |
| s_per_module | 17.3896 s | < 18 s | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v53.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v53) | Now (v54) | Difference |
|---|---|---|---|
| arms | 9 arms | 9 arms | 0 arms |
| assumed_kg | 5499.1 kg | 5216.1 kg | -283.0 kg |
| assumed_kg_derived | 4241.7 kg | 3989.9 kg | -251.8 kg |
| assumed_kg_ours | 1257.4 kg | 1226.2 kg | -31.2 kg |
| cycle_s | 153.35 s per bay | 149.64 s per bay | -3.71 s per bay |
| driven_axes | 66 | 66 | 0 |
| failures_per_bay | 0.166 | 0.166 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 147.89 s | 144.07 s | -3.82 s |
| mass_in_transit_kg | 10370.4 kg | 7908.0 kg | -2462.4 kg |
| one_bay_s | 163.54 s | 160.32 s | -3.23 s |
| part_count | 37 | 37 | 0 |
| physics_share | 0.899 | 0 | -0.899 (measured → counted) |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |
| robotics_in_transit_kg | 5865.0 kg | 3748.6 kg | -2116.4 kg |
| transit_load_a_kg | 6564.2 kg | 5500.2 kg | -1064.0 kg |
| transit_load_b_kg | 3806.2 kg | 2407.9 kg | -1398.3 kg |

**Files.** [layout](../rover_cell/layouts/rover_cell_line_m.json), [plan](../rover_cell/plans/rover_cell_line_m.json), [scorecard](../rover_cell/scores/rover_cell_line_m.json)

## v53 Line L: one KR 210 on line K's pedestal sets both modules of a stop at once with a two-module gripper

![v53  2026-12-09  Line L: one KR 210 on line K's pedestal sets both modules of a stop at once with a two-module gripper; cycle 153.35 s per bay (planned), 9 arms](../docs/evolution/v53.gif)

2026-12-09, superseded, commit the commit that added v53: `git log --format=%h -S '"id": "v53"' -- rover_cell/versions.json | tail -1`

**What changed.** Line K (task 331) with its two KR 210 module arms replaced by one KUKA KR 210 R2700-2 on K's 1.2 m pedestal between the module places, with a two-module gripper (two vacuum frames 1.144 m apart on a spreading axis, 90 kg, ours). It takes a stop's two modules from two pallets beside platform a (frame 1, then frame 2 spread 40 mm) and sets them as one rigid load, holding both until the four tack rivets are set. K's four KR 20 rivet arms tack holes 2/3 at both places, so the two places finish on different rails. New in the planner and verifier (layout/layout_pair.h): a tool's pair and a pallet's frame; a stop's two module sets at one work pose; the pair arm takes the next stop's modules while the stop before is finished (TakesAhead); its postures anchored at its wait pose over pallet 0.

**Why.** Then the lightest layout passing every gate (329's rule, retired on 2026-12-09: mass in transit is a gate since): 13,201.7 -> 10,845.8 kg in transit (a 6,888.2, b 3,957.6 kg; one truck), 10 -> 9 arms. Planned at both types: 153.35 s at 9, 150.38 s at 8; mix 15.58 -> 17.87 s a module against the 18.0 gate; torque 0.87 of 0.88; 0 failing check rows; clearance 0.0529 m. The module arm binds (busy 24.3 s of a 28.7 s stop). Mixed runs verify (17.50 / 17.68 s a module). The gripper with two modules is 95.1 kg m2 against the KR 210's published 105. C6 (the arm bolted to the skid) and C3 fail C16 at the set.

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 153.35 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 163.54 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 147.89 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.166 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.899 | - | higher | measured | physics/rover_cell_line_l.json: steps 126 (module_arm 22 of 23, nut_arm_0 10 of 10, nut_arm_1 10 of 10, rail_arm_0 15 of 15, rail_arm_1 15 of 15, rivet_arm_0a 15 of 15, rivet_arm_0b 15 of 15, rivet_arm_1a 12 of 12, rivet_arm_1b 12 of 12) of modules 0, 2, 1, 4, 3, 6, 5, 8, 7 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 (10 of the record's 10 rail sets) carried out in physics, 147.090674 s of one bay's 163.541178 s counted |
| P1 | part_count | 37 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 9 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 66 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 10370.4 | kg | gate | counted | the whole cell in transit, everything counted: the sum of its 99 rows of rover_cell/mass/rows.csv; published 4871.3, derived 4241.7, ours 1257.4 kg; no generator (the cell runs on site power); a gate on each platform since 2026-12-09, not a measure to lower |
| beside | transit_load_a_kg | 6564.2 | kg | gate | counted | platform a's rows (its skid and all it carries) |
| beside | transit_load_b_kg | 3806.2 | kg | gate | counted | platform b's rows (its skid and all it carries) |
| P1 | assumed_kg | 5499.1 | kg | lower | counted | kilograms whose basis is not published: derived 4241.7 + ours 1257.4 |
| beside | assumed_kg_derived | 4241.7 | kg | lower | counted | basis derived: computed from published inputs by our rule (pedestals, skid members) |
| beside | assumed_kg_ours | 1257.4 | kg | lower | counted | basis ours: an estimate with its reasoning |
| beside | robotics_in_transit_kg | 5865.0 | kg | gate | counted | the figure counted before task 329: the checker's transport row less infed parts (arms, tools, items), no skid, controller, cabling or power |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 17.87 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_line_l) 153.35 s, at 8 (rover_cell_line_l_m8) 150.38 s |
| mix | s_per_module_m9 | 17.04 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_line_l |
| mix | s_per_module_m8 | 18.80 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_line_l_m8's committed plan |
| mix | s_per_module_worse | 18.80 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 10.14 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 84.90 and 87.49 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.0531 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0189 m | >= 0.015 m | pass |
| transit_load_a_kg | 6564.2 kg | <= 10700.0 kg | pass |
| transit_load_b_kg | 3806.2 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.8692 1 | <= 0.86 1 | FAIL |
| s_per_module | 17.8665 s | < 18 s | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v52.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v52) | Now (v53) | Difference |
|---|---|---|---|
| arms | 10 arms | 9 arms | -1 arms |
| assumed_kg | 7254.4 kg | 5499.1 kg | -1755.3 kg |
| assumed_kg_derived | 5938.8 kg | 4241.7 kg | -1697.1 kg |
| assumed_kg_ours | 1315.6 kg | 1257.4 kg | -58.2 kg |
| cycle_s | 136.16 s per bay | 153.35 s per bay | +17.19 s per bay |
| driven_axes | 73 | 66 | -7 |
| failures_per_bay | 0.166 | 0.166 | -0.0004 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 130.52 s | 147.89 s | +17.37 s |
| mass_in_transit_kg | 13201.7 kg | 10370.4 kg | -2831.3 kg |
| one_bay_s | 146.95 s | 163.54 s | +16.59 s |
| part_count | 39 | 37 | -2 |
| physics_share | 0.902 | 0.899 | -0.0022 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |
| robotics_in_transit_kg | 7824.0 kg | 5865.0 kg | -1959.0 kg |
| transit_load_a_kg | 6842.1 kg | 6564.2 kg | -277.9 kg |
| transit_load_b_kg | 6359.6 kg | 3806.2 kg | -2553.4 kg |

**Files.** [layout](../rover_cell/layouts/rover_cell_line_l.json), [plan](../rover_cell/plans/rover_cell_line_l.json), [scorecard](../rover_cell/scores/rover_cell_line_l.json)

## v52 Line K: line J with four KR 20 rivet arms in place of eight, each module held for its two tack rivets

![v52  2026-12-08  Line K: line J with four KR 20 rivet arms in place of eight, each module held for its two tack rivets; cycle 136.16 s per bay (planned), 10 arms](../docs/evolution/v52.gif)

2026-12-08, superseded, commit the commit that added v52: `git log --format=%h -S '"id": "v52"' -- rover_cell/versions.json | tail -1`

**What changed.** Line J (task 319) with its eight rivet arms replaced by four KUKA KR 20 rivet arms, one under each module place on each platform, each setting the two rivets of its side of every module (3.0 s each) at the 790 mm span from below. The module arm holds its module only until the two tack rivets on its outer rail are set (line.rivets_held, by module place), then lets go; the two rivets on the rail the places share are set while it fetches the next module. Each arm leans back over its base (base turned 180 deg from J's) and reaches both of its holes in one IK branch; the placement also passes the pose rows at the 400 and 1,400 mm spans unmoved.

**Why.** Planned at both types: 136.16 s at 9, 128.71 s at 8, mix 15.64 -> 15.58 s a module, every gate passed; 10,556 -> 7,824 kg in transit, 14 -> 10 arms, 8 -> 4 rivet supply units. The rivet phase (module set down to release) is 4.10 s a module (J 7.12 at 9). A stop is now bound by place 1's set, tack and finish rivets in chain. Physics bay 0: 0 infeasible, no clip, share 0.902 / 0.873. Mixed runs verify (15.22 / 15.30). A KR 10 R1100-2 placement reaches and clears but its 8 kg rivet head is over the arm's 5 kg rated payload.

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 136.16 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 146.95 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 130.52 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.166 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.902 | - | higher | measured | physics/rover_cell_line_k.json: steps 131 (module_arm_a 12 of 12, module_arm_b 15 of 15, nut_arm_0 10 of 10, nut_arm_1 10 of 10, rail_arm_0 15 of 15, rail_arm_1 15 of 15, rivet_arm_0a 15 of 15, rivet_arm_0b 15 of 15, rivet_arm_1a 12 of 12, rivet_arm_1b 12 of 12) of modules 0, 2, 1, 4, 3, 6, 5, 8, 7 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 (10 of the record's 10 rail sets) carried out in physics, 132.494794 s of one bay's 146.953040 s counted |
| P1 | part_count | 39 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 10 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 73 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 13201.7 | kg | gate | counted | the whole cell in transit, everything counted: the sum of its 106 rows of rover_cell/mass/rows.csv; published 5947.3, derived 5938.8, ours 1315.6 kg; no generator (the cell runs on site power); a gate on each platform since 2026-12-09, not a measure to lower |
| beside | transit_load_a_kg | 6842.1 | kg | gate | counted | platform a's rows (its skid and all it carries) |
| beside | transit_load_b_kg | 6359.6 | kg | gate | counted | platform b's rows (its skid and all it carries) |
| P1 | assumed_kg | 7254.4 | kg | lower | counted | kilograms whose basis is not published: derived 5938.8 + ours 1315.6 |
| beside | assumed_kg_derived | 5938.8 | kg | lower | counted | basis derived: computed from published inputs by our rule (pedestals, skid members) |
| beside | assumed_kg_ours | 1315.6 | kg | lower | counted | basis ours: an estimate with its reasoning |
| beside | robotics_in_transit_kg | 7824.0 | kg | gate | counted | the figure counted before task 329: the checker's transport row less infed parts (arms, tools, items), no skid, controller, cabling or power |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 15.58 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_line_k) 136.16 s, at 8 (rover_cell_line_k_m8) 128.71 s |
| mix | s_per_module_m9 | 15.13 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_line_k |
| mix | s_per_module_m8 | 16.09 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_line_k_m8's committed plan |
| mix | s_per_module_worse | 16.09 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 9.64 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 81.91 and 81.91 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.0531 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0189 m | >= 0.015 m | pass |
| transit_load_a_kg | 6842.1 kg | <= 10700.0 kg | pass |
| transit_load_b_kg | 6359.6 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.87 1 | <= 0.88 1 | pass |
| s_per_module | 15.5807 s | < 18 s | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v51.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v51) | Now (v52) | Difference |
|---|---|---|---|
| arms | 14 arms | 10 arms | -4 arms |
| assumed_kg | 11993.3 kg | 7254.4 kg | -4738.9 kg |
| assumed_kg_derived | 8435.1 kg | 5938.8 kg | -2496.3 kg |
| assumed_kg_ours | 3558.2 kg | 1315.6 kg | -2242.6 kg |
| cycle_s | 136.17 s per bay | 136.16 s per bay | -0.01 s per bay |
| driven_axes | 101 | 73 | -28 |
| failures_per_bay | 0.168 | 0.166 | -0.0018 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 128.24 s | 130.52 s | +2.28 s |
| mass_in_transit_kg | 19994.9 kg | 13201.7 kg | -6793.2 kg |
| one_bay_s | 147.40 s | 146.95 s | -0.45 s |
| part_count | 55 | 39 | -16 |
| physics_share | 0.918 | 0.902 | -0.0167 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |
| robotics_in_transit_kg | 10556.0 kg | 7824.0 kg | -2732.0 kg |
| transit_load_a_kg | 10417.2 kg | 6842.1 kg | -3575.1 kg |
| transit_load_b_kg | 9577.7 kg | 6359.6 kg | -3218.1 kg |

**Files.** [layout](../rover_cell/layouts/rover_cell_line_k.json), [plan](../rover_cell/plans/rover_cell_line_k.json), [scorecard](../rover_cell/scores/rover_cell_line_k.json)

## v51 Line J: line I with eight rivet arms in place of the rivet units, each module held until its rivets end

![v51  2026-12-08  Line J: line I with eight rivet arms in place of the rivet units, each module held until its rivets end; cycle 136.17 s per bay (planned), 14 arms](../docs/evolution/v51.gif)

2026-12-08, superseded, commit the commit that added v51: `git log --format=%h -S '"id": "v51"' -- rover_cell/versions.json | tail -1`

**What changed.** Line I (task 304) without its four 2-head rivet units: eight KUKA KR 20 rivet arms, four under each module place, each setting one rivet of every module (3.0 s) at the 790 mm span from below while the module arm holds the module at its set pose (line.rivet_arms; the module set's release waits for its four rivets' work). Each arm waits in its work's IK branch, one short move from its hole. The planner frees its torque models before verifying (14 arms).

**Why.** Planned at both types: 136.17 s at 9, 129.71 s at 8, mix 14.85 -> 15.64 s a module (+0.79, within the 1.0 s the owner allowed), every gate passed. The rivet phase (module set down to release) is 7.12 s a module at 9 against the units' 3.265 s: each arm's move, approach and 3.0 s rivet, and at place 1 the front pair waits for the back pair. Physics bay 0: 0 infeasible, no clip, share 0.918 / 0.907. Mixed runs verify.

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 136.17 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 147.40 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 128.24 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.168 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.918 | - | higher | measured | physics/rover_cell_line_j.json: steps 149 (module_arm_a 12 of 12, module_arm_b 15 of 15, nut_arm_0 10 of 10, nut_arm_1 10 of 10, rail_arm_0 15 of 15, rail_arm_1 15 of 15, rivet_arm_00 10 of 10, rivet_arm_01 10 of 10, rivet_arm_02 10 of 10, rivet_arm_03 10 of 10, rivet_arm_10 8 of 8, rivet_arm_11 8 of 8, rivet_arm_12 8 of 8, rivet_arm_13 8 of 8) of modules 0, 2, 1, 4, 3, 6, 5, 8, 7 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 (10 of the record's 10 rail sets) carried out in physics, 135.366529 s of one bay's 147.403107 s counted |
| P1 | part_count | 55 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 14 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 101 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 19994.9 | kg | gate | counted | the whole cell in transit, everything counted: the sum of its 107 rows of rover_cell/mass/rows.csv; published 8001.6, derived 8435.1, ours 3558.2 kg; no generator (the cell runs on site power); a gate on each platform since 2026-12-09, not a measure to lower |
| beside | transit_load_a_kg | 10417.2 | kg | gate | counted | platform a's rows (its skid and all it carries) |
| beside | transit_load_b_kg | 9577.7 | kg | gate | counted | platform b's rows (its skid and all it carries) |
| P1 | assumed_kg | 11993.3 | kg | lower | counted | kilograms whose basis is not published: derived 8435.1 + ours 3558.2 |
| beside | assumed_kg_derived | 8435.1 | kg | lower | counted | basis derived: computed from published inputs by our rule (pedestals, skid members) |
| beside | assumed_kg_ours | 3558.2 | kg | lower | counted | basis ours: an estimate with its reasoning |
| beside | robotics_in_transit_kg | 10556.0 | kg | gate | counted | the figure counted before task 329: the checker's transport row less infed parts (arms, tools, items), no skid, controller, cabling or power |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 15.64 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_line_j) 136.17 s, at 8 (rover_cell_line_j_m8) 129.71 s |
| mix | s_per_module_m9 | 15.13 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_line_j |
| mix | s_per_module_m8 | 16.21 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_line_j_m8's committed plan |
| mix | s_per_module_worse | 16.21 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 9.64 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 81.91 and 81.91 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.053 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0188 m | >= 0.015 m | pass |
| transit_load_a_kg | 10417.2 kg | <= 10700.0 kg | pass |
| transit_load_b_kg | 9577.7 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.87 1 | <= 0.88 1 | pass |
| s_per_module | 15.6403 s | < 18 s | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v50.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v50) | Now (v51) | Difference |
|---|---|---|---|
| arms | 6 arms | 14 arms | +8 arms |
| assumed_kg | 11373.3 kg | 11993.3 kg | +620.0 kg |
| assumed_kg_derived | 7415.1 kg | 8435.1 kg | +1020 kg |
| assumed_kg_ours | 3958.2 kg | 3558.2 kg | -400 kg |
| cycle_s | 130.03 s per bay | 136.17 s per bay | +6.14 s per bay |
| driven_axes | 45 | 101 | +56 |
| failures_per_bay | 0.0887 | 0.168 | +0.0792 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 125.52 s | 128.24 s | +2.72 s |
| mass_in_transit_kg | 16838.1 kg | 19994.9 kg | +3156.8 kg |
| one_bay_s | 140.33 s | 147.40 s | +7.07 s |
| part_count | 31 | 55 | +24 |
| physics_share | 0.94 | 0.918 | -0.0213 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |
| robotics_in_transit_kg | 5692.0 kg | 10556.0 kg | +4864.0 kg |
| transit_load_a_kg | 8848.8 kg | 10417.2 kg | +1568.4 kg |
| transit_load_b_kg | 7989.3 kg | 9577.7 kg | +1588.4 kg |

**Files.** [layout](../rover_cell/layouts/rover_cell_line_j.json), [plan](../rover_cell/plans/rover_cell_line_j.json), [scorecard](../rover_cell/scores/rover_cell_line_j.json)

## v50 Line I: line H without hold-downs, each rail held by its rail arm while its strap is bolted

![v50  2026-12-08  Line I: line H without hold-downs, each rail held by its rail arm while its strap is bolted; cycle 130.03 s per bay (planned), 6 arms](../docs/evolution/v50.gif)

2026-12-08, superseded, commit the commit that added v50: `git log --format=%h -S '"id": "v50"' -- rover_cell/versions.json | tail -1`

**What changed.** Line H (task 303) without its two hold-downs: each rail arm sets its rail and grips it at its place until the nut arm under the tube has bolted its strap, then lets go and clears before the index (line.rails_held: the planner waits the arm at its work pose until the bolt's work ends; no hold-down seconds in any step). A two-lane rail magazine, one lane behind each rail arm on its far side from the other (stocks pick_offsets), so both arms take at once and swing away from each other; each rail set of a stop waits for module_arm_b's swing over the rail station (line.held_after_swing).

**Why.** Planned at both types: 130.03 s at 9, 122.47 s at 8, mix 16.11 -> 14.85 s a module, every gate passed. Holding each rail through its bolt costs 5.28 s on one bay of 9 against the same two-lane supply (140.33 against 135.05 with hold-downs); with H's one magazine it cost 40.33 s (189.74). Physics bay 0 at 9 and 8: no step failing, no small-arm clip, physics_share 0.940 / 0.939. Mixed runs 9,9,9,8,8,8 and 8,8,8,9,9,9 verify (14.38 / 14.59 s a module). See docs/rover-cell-line-i/.

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 130.03 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 140.33 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 125.52 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.0887 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.94 | - | higher | measured | physics/rover_cell_line_i.json: steps 77 (module_arm_a 12 of 12, module_arm_b 15 of 15, nut_arm_0 10 of 10, nut_arm_1 10 of 10, rail_arm_0 15 of 15, rail_arm_1 15 of 15) of modules 0, 2, 1, 4, 3, 6, 5, 8, 7 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 (10 of the record's 10 rail sets) carried out in physics, 131.854287 s of one bay's 140.330503 s counted |
| P1 | part_count | 31 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 6 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 45 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 16838.1 | kg | gate | counted | the whole cell in transit, everything counted: the sum of its 88 rows of rover_cell/mass/rows.csv; published 5464.8, derived 7415.1, ours 3958.2 kg; no generator (the cell runs on site power); a gate on each platform since 2026-12-09, not a measure to lower |
| beside | transit_load_a_kg | 8848.8 | kg | gate | counted | platform a's rows (its skid and all it carries) |
| beside | transit_load_b_kg | 7989.3 | kg | gate | counted | platform b's rows (its skid and all it carries) |
| P1 | assumed_kg | 11373.3 | kg | lower | counted | kilograms whose basis is not published: derived 7415.1 + ours 3958.2 |
| beside | assumed_kg_derived | 7415.1 | kg | lower | counted | basis derived: computed from published inputs by our rule (pedestals, skid members) |
| beside | assumed_kg_ours | 3958.2 | kg | lower | counted | basis ours: an estimate with its reasoning |
| beside | robotics_in_transit_kg | 5692.0 | kg | gate | counted | the figure counted before task 329: the checker's transport row less infed parts (arms, tools, items), no skid, controller, cabling or power |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 14.85 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_line_i) 130.03 s, at 8 (rover_cell_line_i_m8) 122.47 s |
| mix | s_per_module_m9 | 14.45 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_line_i |
| mix | s_per_module_m8 | 15.31 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_line_i_m8's committed plan |
| mix | s_per_module_worse | 15.31 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 9.65 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 82.00 and 82.00 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.0531 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.03 m | >= 0.015 m | pass |
| transit_load_a_kg | 8848.8 kg | <= 10700.0 kg | pass |
| transit_load_b_kg | 7989.3 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.87 1 | <= 0.88 1 | pass |
| s_per_module | 14.853 s | < 18 s | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v49.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v49) | Now (v50) | Difference |
|---|---|---|---|
| arms | 6 arms | 6 arms | 0 arms |
| cycle_s | 137.03 s per bay | 130.03 s per bay | -7.00 s per bay |
| driven_axes | 45 | 45 | 0 |
| failures_per_bay | 0.0887 | 0.0887 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 131.51 s | 125.52 s | -5.99 s |
| mass_in_transit_kg | 5812.0 kg | 16838.1 kg | +11026.1 kg |
| one_bay_s | 149.41 s | 140.33 s | -9.08 s |
| part_count | 33 | 31 | -2 |
| physics_share | 0.95 | 0.94 | -0.00997 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |

**Files.** [layout](../rover_cell/layouts/rover_cell_line_i.json), [plan](../rover_cell/plans/rover_cell_line_i.json), [scorecard](../rover_cell/scores/rover_cell_line_i.json)

## v49 Line H: line G with its small arms timed as physics runs them

![v49  2026-12-08  Line H: line G with its small arms timed as physics runs them; cycle 137.03 s per bay (planned), 6 arms](../docs/evolution/v49.gif)

2026-12-08, superseded, commit the commit that added v49: `git log --format=%h -S '"id": "v49"' -- rover_cell/versions.json | tail -1`

**What changed.** Line G (task 293) with its two KR 20 rail arms and two KR 10 nut arms opted in to move_servo_inertia: their moves and legs are timed, and their torque gate read, with the h (kv + damping) qdd the physics run's servos ask besides inverse dynamics. On fixed bases those arms clipped at their motors in physics (run 291) though the gate passed them. The KR 210 module arms and the stations are G's. Twin rover_cell_line_h_m8 by make_m8.py.

**Why.** Planned at both types: 137.03 s at 9, 136.85 s at 8, mix 16.05 -> 16.11 s a module, every gate passed. In physics (bay 0 at 9 and 8) no KR 20 or KR 10 step clips: worst 0.8773 (KR 20) and 0.9042 (KR 10), inverse dynamics within 0.035 of physics; physics_share 0.950 / 0.949. See docs/rover-cell-line-h/.

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 137.03 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 149.41 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 131.51 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.0887 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.95 | - | higher | measured | physics/rover_cell_line_h.json: steps 76 (module_arm_a 12 of 12, module_arm_b 15 of 15, nut_arm_0 10 of 10, nut_arm_1 10 of 10, rail_arm_0 14 of 15, rail_arm_1 15 of 15) of modules 0, 2, 1, 4, 3, 6, 5, 8, 7 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 9 (9 of the record's 10 rail sets) carried out in physics, 141.877724 s of one bay's 149.412826 s counted |
| P1 | part_count | 33 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 6 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 45 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 5812.0 | kg | gate | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 16.11 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_line_h) 137.03 s, at 8 (rover_cell_line_h_m8) 136.85 s |
| mix | s_per_module_m9 | 15.23 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_line_h |
| mix | s_per_module_m8 | 17.11 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_line_h_m8's committed plan |
| mix | s_per_module_worse | 17.11 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 10.00 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 85.00 and 85.00 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.053 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.03 m | >= 0.015 m | pass |
| mass_in_transit_kg | 5812.0 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.87 1 | <= 0.88 1 | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v48.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v48) | Now (v49) | Difference |
|---|---|---|---|
| arms | 6 arms | 6 arms | 0 arms |
| cycle_s | 136.52 s per bay | 137.03 s per bay | +0.51 s per bay |
| driven_axes | 45 | 45 | 0 |
| failures_per_bay | 0.0887 | 0.0887 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 130.97 s | 131.51 s | +0.54 s |
| mass_in_transit_kg | 5812.0 kg | 5812.0 kg | 0.0 kg |
| one_bay_s | 148.93 s | 149.41 s | +0.49 s |
| part_count | 33 | 33 | 0 |
| physics_share | 0 | 0.95 | +0.95 (counted → measured) |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |

**Files.** [layout](../rover_cell/layouts/rover_cell_line_h.json), [plan](../rover_cell/plans/rover_cell_line_h.json), [scorecard](../rover_cell/scores/rover_cell_line_h.json)

## v48 Line G: line F's stations with the 850 mm rail and a shorter stop

![v48  2026-12-08  Line G: line F's stations with the 850 mm rail and a shorter stop; cycle 136.52 s per bay (planned), 6 arms](../docs/evolution/v48.gif)

2026-12-08, superseded, commit the commit that added v48: `git log --format=%h -S '"id": "v48"' -- rover_cell/versions.json | tail -1`

**What changed.** Line F's stations (task 290) with run 287's rail: 850 mm across the tube, 5.12 kg with its strap, rivets at the 790 mm span (clips fitted to the rails off the line, a set of four heads 3.0 s), a 0.95 m magazine and run 289's 10 kg compact gripper on the KR 20s. The stop is shortened by two overlaps: each arm's first take of a stop (module from its pallet, rail from the magazine) starts with the index (line.takes_early), and the module arms swap places (module_arm_b on platform b sets place 0 turning through +Y, module_arm_a place 1 turning through -Y), so neither swings its module over the other's place; place 0's set goes first. Twin rover_cell_line_g_m8 by make_m8.py.

**Why.** Planned at both types: 136.52 s at 9, 136.37 s at 8, mix 18.08 -> 16.05 s a module, every gate passed (least clearance 0.053 m, work 0.030 m, torque 0.8700 of 0.88). Binding: module_arm_a's return, take, swing and set at place 1, waiting 3-5 s a stop for module_arm_b at the adjacent place. No physics record yet. See docs/rover-cell-line-g/.

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 136.52 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 148.93 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 130.97 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.0887 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0 | - | higher | counted | no committed, repeatable run in physics of this layout's arms and parts |
| P1 | part_count | 33 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 6 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 45 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 5812.0 | kg | gate | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 16.05 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_line_g) 136.52 s, at 8 (rover_cell_line_g_m8) 136.37 s |
| mix | s_per_module_m9 | 15.17 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_line_g |
| mix | s_per_module_m8 | 17.05 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_line_g_m8's committed plan |
| mix | s_per_module_worse | 17.05 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | none | s per module | lower | none | a bound file of one of the two layouts is missing |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.053 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.03 m | >= 0.015 m | pass |
| mass_in_transit_kg | 5812.0 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.87 1 | <= 0.88 1 | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v47.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v47) | Now (v48) | Difference |
|---|---|---|---|
| arms | 6 arms | 6 arms | 0 arms |
| cycle_s | 157.44 s per bay | 136.52 s per bay | -20.92 s per bay |
| driven_axes | 45 | 45 | 0 |
| failures_per_bay | 0.0887 | 0.0887 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 144.94 s | 130.97 s | -13.96 s |
| mass_in_transit_kg | 5802.0 kg | 5812.0 kg | +10.0 kg |
| one_bay_s | 176.03 s | 148.93 s | -27.10 s |
| part_count | 33 | 33 | 0 |
| physics_share | 0.823 | 0 | -0.823 (measured → counted) |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |

**Files.** [layout](../rover_cell/layouts/rover_cell_line_g.json), [plan](../rover_cell/plans/rover_cell_line_g.json), [scorecard](../rover_cell/scores/rover_cell_line_g.json)

## v47 Line F: a stop-and-go line of fixed stations, the tube indexed two pitches a stop

![v47  2026-12-08  Line F: a stop-and-go line of fixed stations, the tube indexed two pitches a stop; cycle 157.44 s per bay (planned), 6 arms](../docs/evolution/v47.gif)

2026-12-08, superseded, commit the commit that added v47: `git log --format=%h -S '"id": "v47"' -- rover_cell/versions.json | tail -1`

**What changed.** A new cell on the two platforms (task 284, run 281's line F): six fixed arms on pedestals, no tracks: two KR 20 rail arms and two KR 10 nutrunners at two rail places, a hold-down from above over each, two KR 210 module arms at two module places with a 2-head rivet unit under each, each module arm taking from its own pallet beside its platform. The rover indexes the tube 2.288 m (two pitches) a stop through six stops, two rails and two modules a stop, and the next tube comes up behind the leader during its last stops (back to back). Rivets a module and the set time are layout fields (4 rivets, 3.0 s a set of four heads). Twin rover_cell_line_f_m8 by make_m8.py.

**Why.** Planned at both types: 157.44 s at 9, 149.85 s at 8, mix 39.44 -> 18.08 s a module, every gate passed (least clearance 0.053 m, work 0.030 m, torque 0.8692 of 0.88). With 8 rivets a module (two sets of four heads) 180.01 / 168.84 s, mix 20.52. No physics record yet. See docs/rover-cell-line/.

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 157.44 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 176.03 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 144.94 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.0887 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.823 | - | higher | measured | physics/rover_cell_line_f.json: steps 43 (module_arm_a 15 of 15, module_arm_b 12 of 12, nut_arm_0 0 of 10, nut_arm_1 0 of 10, rail_arm_0 7 of 15, rail_arm_1 9 of 15) of modules 0, 2, 1, 4, 3, 6, 5, 8, 7 (9 of the record's 9 takes of one bay) and rails 1, 2, 5, 7, 9 (5 of the record's 10 rail sets) carried out in physics, 144.817427 s of one bay's 176.030400 s counted |
| P1 | part_count | 33 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 6 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 45 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 5802.0 | kg | gate | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 18.08 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_line_f) 157.44 s, at 8 (rover_cell_line_f_m8) 149.85 s |
| mix | s_per_module_m9 | 17.49 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_line_f |
| mix | s_per_module_m8 | 18.73 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_line_f_m8's committed plan |
| mix | s_per_module_worse | 18.73 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 10.00 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 84.99 and 84.99 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.053 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.03 m | >= 0.015 m | pass |
| mass_in_transit_kg | 5802.0 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.8692 1 | <= 0.88 1 | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v46.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v46) | Now (v47) | Difference |
|---|---|---|---|
| arms | 6 arms | 6 arms | 0 arms |
| cycle_s | 349.24 s per bay | 157.44 s per bay | -191.80 s per bay |
| driven_axes | 51 | 45 | -6 |
| failures_per_bay | 0.384 | 0.0887 | -0.295 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 343.76 s | 144.94 s | -198.82 s |
| mass_in_transit_kg | 6015.0 kg | 5802.0 kg | -213.0 kg |
| one_bay_s | 355.04 s | 176.03 s | -179.01 s |
| part_count | 33 | 33 | 0 |
| physics_share | 0.756 | 0.823 | +0.0663 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |

**Files.** [layout](../rover_cell/layouts/rover_cell_line_f.json), [plan](../rover_cell/plans/rover_cell_line_f.json), [scorecard](../rover_cell/scores/rover_cell_line_f.json)

## v46 v45 with every track at its maker's figures, followed in physics

![v46  2026-12-08  v45 with every track at its maker's figures, followed in physics; cycle 349.24 s per bay (planned), 6 arms](../docs/evolution/v46.gif)

2026-12-08, superseded, commit the commit that added v46: `git log --format=%h -S '"id": "v46"' -- rover_cell/versions.json | tail -1`

**What changed.** rover_cell_v16_legs (v45) with every arm's track at Guedel's published figures (TMF-3 under the KR 210s: 2.5 m/s, 3 m/s^2, 380 kg carriage, 10,545 N; TMF-1 under the KR 20s and the KR 10: 3.0 m/s, 8 m/s^2, 78 kg, 4,350 N), task 264's remedy on the four small arms (move_servo_inertia; track.overtravel_m 0.01) and pin_arm_b's magazine pick 0.051 m above its nest as the other two pin nests (tasks 255, 264, 270). Twin rover_cell_v17_legs_m8 by make_m8.py.

**Why.** Our own track figures (1.5 m/s, 1.5-2 m/s^2) held the arms' moves; at the makers' figures physics could not follow the small arms until 264's remedy counted the servos' h kv qdd in their timing and gate and put the stops beyond the stroke. Planned at both types on two seeds: 349.24 s at 9, 321.20 s at 8, mix 41.38 -> 39.44 s a module (-1.95); seed 2 41.42 -> 39.40 (-2.03). Every gate passes at both types on both seeds; physics bay 0 0 of 177 / 0 of 160 infeasible (seed 2 at 8: 0 of 160).

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 349.24 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 355.04 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 343.76 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.384 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.756 | - | higher | measured | physics/rover_cell_v17_legs.json: steps 177 (bolt_arm 13 of 13, module_arm 23 of 23, module_arm_a 21 of 21, pin_arm_a 60 of 60, pin_arm_b 49 of 49, pin_arm_c 11 of 11) of modules 0, 2, 1, 3, 5, 4, 6, 7, 8 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 (10 of the record's 10 rail sets) carried out in physics, 268.544163 s of one bay's 355.036268 s counted |
| P1 | part_count | 33 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 6 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 51 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 6015.0 | kg | gate | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 39.44 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_v17_legs) 349.24 s, at 8 (rover_cell_v17_legs_m8) 321.20 s |
| mix | s_per_module_m9 | 38.80 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_v17_legs |
| mix | s_per_module_m8 | 40.15 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_v17_legs_m8's committed plan |
| mix | s_per_module_worse | 40.15 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 19.24 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 159.13 and 168.02 s |
| mix | changeover_s_9to8 | -2.11 | s | lower | planned | the interval (tube_in to the next tube_in) of the first bay of 8 after one of 9 less the mean interval of the bays of 8 after one of 8 in rover_cell_v17_legs_mix (bays 9,9,9,8,8,8,9): 316.85 - 318.96 s |
| mix | changeover_s_8to9 | -1.16 | s | lower | planned | the interval (tube_in to the next tube_in) of the first bay of 9 after one of 8 less the mean interval of the bays of 9 after one of 9 in rover_cell_v17_legs_mix (bays 9,9,9,8,8,8,9): 345.18 - 346.34 s |
| mix | s_per_module_six | 39.26 | s per module | lower | planned | three bays of 9 then three of 8 in one run, bay 0's tube_in to bay 5's bay_out end over 51 modules in rover_cell_v17_legs_mix (bays 9,9,9,8,8,8,9): 2002.50 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.051 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| mass_in_transit_kg | 6015.0 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.8696 1 | <= 0.88 1 | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v45.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v45) | Now (v46) | Difference |
|---|---|---|---|
| arms | 6 arms | 6 arms | 0 arms |
| cycle_s | 371.25 s per bay | 349.24 s per bay | -22.01 s per bay |
| driven_axes | 51 | 51 | 0 |
| failures_per_bay | 0.384 | 0.384 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 366.89 s | 343.76 s | -23.13 s |
| mass_in_transit_kg | 6693.0 kg | 6015.0 kg | -678.0 kg |
| one_bay_s | 379.01 s | 355.04 s | -23.98 s |
| part_count | 33 | 33 | 0 |
| physics_share | 0.783 | 0.756 | -0.0263 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |

**Files.** [layout](../rover_cell/layouts/rover_cell_v17_legs.json), [plan](../rover_cell/plans/rover_cell_v17_legs.json), [scorecard](../rover_cell/scores/rover_cell_v17_legs.json)

## v45 v44 with pin_arm_c's magazine at platform b's +Y end

![v45  2026-12-07  v44 with pin_arm_c's magazine at platform b's +Y end; cycle 371.25 s per bay (planned), 6 arms](../docs/evolution/v45.gif)

2026-12-07, superseded, commit the commit that added v45: `git log --format=%h -S '"id": "v45"' -- rover_cell/versions.json | tail -1`

**What changed.** rover_cell_v15_legs (v44) with pin_arm_c's pin magazine nest (stock pins_2, pin_lane_b's nest_0) moved from y -2.3 to y +2.3 at platform b's +Y end, its pick point 0.051 m above the nest, and pin_arm_c's pins_take stop from -2.0 to +2.0 (tasks 267, 278). Nothing else changed. Twin rover_cell_v16_legs_m8 by make_m8.py.

**Why.** At -2.3 pin_arm_c's take met module_arm's rails 0 and 1 and bolt_arm's bolts of them, and stage 1's first module set waited ~28 s for the take and its park (task 267). Planned at both types on two seeds: 371.25 s at 9, 332.26 s at 8, mix 42.08 -> 41.38 s a module (-0.70); seed 2 42.19 -> 41.42 (-0.77); physics bay 0 0 of 177 / 0 of 160 infeasible; see docs/rover-cell-v44-pin-c-magazine/.

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 371.25 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 379.01 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 366.89 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.384 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.783 | - | higher | measured | physics/rover_cell_v16_legs.json: steps 177 (bolt_arm 13 of 13, module_arm 23 of 23, module_arm_a 21 of 21, pin_arm_a 60 of 60, pin_arm_b 49 of 49, pin_arm_c 11 of 11) of modules 0, 2, 1, 3, 5, 4, 6, 7, 8 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 (10 of the record's 10 rail sets) carried out in physics, 296.662176 s of one bay's 379.014519 s counted |
| P1 | part_count | 33 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 6 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 51 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 6693.0 | kg | gate | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 41.38 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_v16_legs) 371.25 s, at 8 (rover_cell_v16_legs_m8) 332.26 s |
| mix | s_per_module_m9 | 41.25 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_v16_legs |
| mix | s_per_module_m8 | 41.53 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_v16_legs_m8's committed plan |
| mix | s_per_module_worse | 41.53 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 19.25 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 159.16 and 168.07 s |
| mix | changeover_s_9to8 | -3.76 | s | lower | planned | the interval (tube_in to the next tube_in) of the first bay of 8 after one of 9 less the mean interval of the bays of 8 after one of 8 in rover_cell_v16_legs_mix (bays 9,9,9,8,8,8,9): 326.70 - 330.46 s |
| mix | changeover_s_8to9 | -1.00 | s | lower | planned | the interval (tube_in to the next tube_in) of the first bay of 9 after one of 8 less the mean interval of the bays of 9 after one of 9 in rover_cell_v16_legs_mix (bays 9,9,9,8,8,8,9): 366.37 - 367.37 s |
| mix | s_per_module_six | 41.20 | s per module | lower | planned | three bays of 9 then three of 8 in one run, bay 0's tube_in to bay 5's bay_out end over 51 modules in rover_cell_v16_legs_mix (bays 9,9,9,8,8,8,9): 2101.38 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.05 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| mass_in_transit_kg | 6693.0 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.8699 1 | <= 0.88 1 | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v44.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v44) | Now (v45) | Difference |
|---|---|---|---|
| arms | 6 arms | 6 arms | 0 arms |
| cycle_s | 373.55 s per bay | 371.25 s per bay | -2.30 s per bay |
| driven_axes | 51 | 51 | 0 |
| failures_per_bay | 0.384 | 0.384 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 368.52 s | 366.89 s | -1.63 s |
| mass_in_transit_kg | 6693.0 kg | 6693.0 kg | 0.0 kg |
| one_bay_s | 381.15 s | 379.01 s | -2.13 s |
| part_count | 33 | 33 | 0 |
| physics_share | 0.786 | 0.783 | -0.00279 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |

**Files.** [layout](../rover_cell/layouts/rover_cell_v16_legs.json), [plan](../rover_cell/plans/rover_cell_v16_legs.json), [scorecard](../rover_cell/scores/rover_cell_v16_legs.json)

## v44 v43 with its legs timed by TOPP

![v44  2026-12-07  v43 with its legs timed by TOPP; cycle 373.55 s per bay (planned), 6 arms](../docs/evolution/v44.gif)

2026-12-07, superseded, commit the commit that added v44: `git log --format=%h -S '"id": "v44"' -- rover_cell/versions.json | tail -1`

**What changed.** rover_cell_v15 (v43) with leg_time_optimal on every arm (task 268): each approach and retreat leg is timed by TOPP-RA along its own path, bang-bang in torque within 0.87 (KR 210), 0.86 (KR 20), 0.89 (KR 10) of every motor and within the legs' Cartesian caps, and played so where that is quicker than its law; the gate holds such legs to their own measured limits (KR 210 0.88, KR 20 0.87, KR 10 0.93). Nothing else changed. Twin rover_cell_v15_legs_m8 by make_m8.py. 

**Why.** Run 257's ceiling for legs timed by TOPP (0.89 s a module), built behind an opt-in field with its physics-safe limits measured segment by segment. Planned at both types on two seeds: 373.55 s at 9, 341.89 s at 8, mix 42.74 -> 42.08 s a module (-0.66); seed 2 42.19 (-0.89); see docs/rover-cell-v43-legs/.

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 373.55 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 381.15 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 368.52 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.384 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.786 | - | higher | measured | physics/rover_cell_v15_legs.json: steps 177 (bolt_arm 13 of 13, module_arm 23 of 23, module_arm_a 21 of 21, pin_arm_a 60 of 60, pin_arm_b 49 of 49, pin_arm_c 11 of 11) of modules 0, 2, 1, 3, 5, 4, 6, 7, 8 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 (10 of the record's 10 rail sets) carried out in physics, 299.394807 s of one bay's 381.145446 s counted |
| P1 | part_count | 33 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 6 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 51 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 6693.0 | kg | gate | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 42.08 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_v15_legs) 373.55 s, at 8 (rover_cell_v15_legs_m8) 341.89 s |
| mix | s_per_module_m9 | 41.51 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_v15_legs |
| mix | s_per_module_m8 | 42.74 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_v15_legs_m8's committed plan |
| mix | s_per_module_worse | 42.74 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 19.25 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 159.16 and 168.07 s |
| mix | changeover_s_9to8 | -4.26 | s | lower | planned | the interval (tube_in to the next tube_in) of the first bay of 8 after one of 9 less the mean interval of the bays of 8 after one of 8 in rover_cell_v15_legs_mix (bays 9,9,9,8,8,8,9): 335.99 - 340.26 s |
| mix | changeover_s_8to9 | -1.50 | s | lower | planned | the interval (tube_in to the next tube_in) of the first bay of 9 after one of 8 less the mean interval of the bays of 9 after one of 9 in rover_cell_v15_legs_mix (bays 9,9,9,8,8,8,9): 368.25 - 369.75 s |
| mix | s_per_module_six | 41.90 | s per module | lower | planned | three bays of 9 then three of 8 in one run, bay 0's tube_in to bay 5's bay_out end over 51 modules in rover_cell_v15_legs_mix (bays 9,9,9,8,8,8,9): 2137.15 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.05 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| mass_in_transit_kg | 6693.0 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.8699 1 | <= 0.88 1 | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v43.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v43) | Now (v44) | Difference |
|---|---|---|---|
| arms | 6 arms | 6 arms | 0 arms |
| cycle_s | 379.47 s per bay | 373.55 s per bay | -5.93 s per bay |
| driven_axes | 51 | 51 | 0 |
| failures_per_bay | 0.384 | 0.384 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 374.28 s | 368.52 s | -5.76 s |
| mass_in_transit_kg | 6693.0 kg | 6693.0 kg | 0.0 kg |
| one_bay_s | 387.15 s | 381.15 s | -6.01 s |
| part_count | 33 | 33 | 0 |
| physics_share | 0.791 | 0.786 | -0.00595 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |

**Files.** [layout](../rover_cell/layouts/rover_cell_v15_legs.json), [plan](../rover_cell/plans/rover_cell_v15_legs.json), [scorecard](../rover_cell/scores/rover_cell_v15_legs.json)

## v43 v42 with a module's set after its rails' sets

![v43  2026-12-07  v42 with a module's set after its rails' sets; cycle 379.47 s per bay (planned), 6 arms](../docs/evolution/v43.gif)

2026-12-07, superseded, commit the commit that added v43: `git log --format=%h -S '"id": "v43"' -- rover_cell/versions.json | tail -1`

**What changed.** rover_cell_v14 (v42) with order.module_set_after "rail_sets" (task 262): module_arm_a sets a module once its two rails are set, not once their strap bolts are driven; every strap bolt still ends before its stage's transfer and the release. Nothing else changed. Twin rover_cell_v15_m8 by make_m8.py. Not carried: legs timed by TOPP (task 262 R3, not built: legs have no path-speed timing).

**Why.** Run 257's largest lever left, given its physics basis by tasks 260 and 261 (bay/sources.md, Holding the tube: modules set module after module on unclamped rails locate within the pins' play). Planned at both types on two seeds: 379.47 s at 9, 347.14 s at 8, mix 43.86 -> 42.74 s a module (-1.12); seed 2 382.01 / 350.31, 43.84 -> 43.08 (-0.76). Physics on bay 0: 0 of 177 steps infeasible at 9, 0 of 160 at 8 (v42 0 / 0); physics_share 0.7915 / 0.8339. Every gate passes at both types (torque pin_arm_b j2 0.8900 against 0.90; clearance 0.0500 m, work clearance 0.0187 m). Changeover 9->8 -4.36 s, 8->9 -1.88 s. Evidence: docs/rover-cell-v43/ (task 262).

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 379.47 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 387.15 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 374.28 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.384 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.791 | - | higher | measured | physics/rover_cell_v15.json: steps 177 (bolt_arm 13 of 13, module_arm 23 of 23, module_arm_a 21 of 21, pin_arm_a 60 of 60, pin_arm_b 49 of 49, pin_arm_c 11 of 11) of modules 0, 2, 1, 3, 5, 4, 6, 7, 8 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 (10 of the record's 10 rail sets) carried out in physics, 306.419134 s of one bay's 387.154030 s counted |
| P1 | part_count | 33 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 6 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 51 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 6693.0 | kg | gate | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 42.74 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_v15) 379.47 s, at 8 (rover_cell_v15_m8) 347.14 s |
| mix | s_per_module_m9 | 42.16 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_v15 |
| mix | s_per_module_m8 | 43.39 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_v15_m8's committed plan |
| mix | s_per_module_worse | 43.39 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 19.64 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 162.28 and 171.66 s |
| mix | changeover_s_9to8 | -4.36 | s | lower | planned | the interval (tube_in to the next tube_in) of the first bay of 8 after one of 9 less the mean interval of the bays of 8 after one of 8 in rover_cell_v15_mix (bays 9,9,9,8,8,8,9): 341.37 - 345.72 s |
| mix | changeover_s_8to9 | -1.88 | s | lower | planned | the interval (tube_in to the next tube_in) of the first bay of 9 after one of 8 less the mean interval of the bays of 9 after one of 9 in rover_cell_v15_mix (bays 9,9,9,8,8,8,9): 373.76 - 375.63 s |
| mix | s_per_module_six | 42.57 | s per module | lower | planned | three bays of 9 then three of 8 in one run, bay 0's tube_in to bay 5's bay_out end over 51 modules in rover_cell_v15_mix (bays 9,9,9,8,8,8,9): 2171.23 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.05 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| mass_in_transit_kg | 6693.0 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.89 1 | <= 0.9 1 | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v42.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v42) | Now (v43) | Difference |
|---|---|---|---|
| arms | 6 arms | 6 arms | 0 arms |
| cycle_s | 390.81 s per bay | 379.47 s per bay | -11.33 s per bay |
| driven_axes | 51 | 51 | 0 |
| failures_per_bay | 0.384 | 0.384 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 386.53 s | 374.28 s | -12.25 s |
| mass_in_transit_kg | 6693.0 kg | 6693.0 kg | 0.0 kg |
| one_bay_s | 398.65 s | 387.15 s | -11.50 s |
| part_count | 33 | 33 | 0 |
| physics_share | 0.808 | 0.791 | -0.0167 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |

**Files.** [layout](../rover_cell/layouts/rover_cell_v15.json), [plan](../rover_cell/plans/rover_cell_v15.json), [scorecard](../rover_cell/scores/rover_cell_v15.json)

## v42 v41 with its moves timed time-optimally and its ways started once the arms are clear

![v42  2026-12-07  v41 with its moves timed time-optimally and its ways started once the arms are clear; cycle 390.81 s per bay (planned), 6 arms](../docs/evolution/v42.gif)

2026-12-07, superseded, commit the commit that added v42: `git log --format=%h -S '"id": "v42"' -- rover_cell/versions.json | tail -1`

**What changed.** rover_cell_v13 (v41) with task 240's move_time_optimal on every arm (TOPP-RA along each move's own path, smoothed over 0.1 s, the track held to its acceleration; KR 210 0.87, KR 20 0.86, KR 10 0.89 of every motor; legs keep move_torque_limit), task 222's ways_when_clear (a transfer and the bay_out start once every arm going back to wait is clear of the bay and the rover), and pin_arm_a's magazine pick point 0.051 m above its nest (was 0.050). Twin rover_cell_v14_m8 by make_m8.py. Not carried: first_rail_early (0.00 s on v41, run 234), moves_against_motion (task 230, not on main).

**Why.** The two levers priced on v41 that gain at least 0.3 s a module on both seeds, planned together at both types: 390.81 s at 9, 354.86 s at 8, mix 46.57 -> 43.86 s a module (-2.70); seed 2 390.09 / 355.12, 46.62 -> 43.84 (-2.79). Better than either alone (240: 44.71 / 44.72; 222: 45.38 / 45.34). The 1 mm stand-off at the nest clears v41's one infeasible step in physics (step 20, 0.049984 -> 0.050983 m) at no cost in the plan: physics_share 0.8082 / 0.8400, 0 infeasible steps at both types. Every gate passes at both types (torque pin_arm_b j2 0.8900 against 0.90). Changeover 9->8 -2.40 s, 8->9 -1.63 s. Evidence: docs/rover-cell-v42/ (task 248).

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 390.81 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 398.65 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 386.53 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.384 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.808 | - | higher | measured | physics/rover_cell_v14.json: steps 177 (bolt_arm 13 of 13, module_arm 23 of 23, module_arm_a 21 of 21, pin_arm_a 60 of 60, pin_arm_b 49 of 49, pin_arm_c 11 of 11) of modules 0, 2, 1, 3, 5, 4, 6, 7, 8 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 (10 of the record's 10 rail sets) carried out in physics, 322.196898 s of one bay's 398.654030 s counted |
| P1 | part_count | 33 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 6 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 51 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 6693.0 | kg | gate | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 43.86 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_v14) 390.81 s, at 8 (rover_cell_v14_m8) 354.86 s |
| mix | s_per_module_m9 | 43.42 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_v14 |
| mix | s_per_module_m8 | 44.36 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_v14_m8's committed plan |
| mix | s_per_module_worse | 44.36 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 19.64 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 162.28 and 171.66 s |
| mix | changeover_s_9to8 | -2.40 | s | lower | planned | the interval (tube_in to the next tube_in) of the first bay of 8 after one of 9 less the mean interval of the bays of 8 after one of 8 in rover_cell_v14_mix (bays 9,9,9,8,8,8,9): 350.57 - 352.97 s |
| mix | changeover_s_8to9 | -1.63 | s | lower | planned | the interval (tube_in to the next tube_in) of the first bay of 9 after one of 8 less the mean interval of the bays of 9 after one of 9 in rover_cell_v14_mix (bays 9,9,9,8,8,8,9): 385.26 - 386.88 s |
| mix | s_per_module_six | 43.70 | s per module | lower | planned | three bays of 9 then three of 8 in one run, bay 0's tube_in to bay 5's bay_out end over 51 modules in rover_cell_v14_mix (bays 9,9,9,8,8,8,9): 2228.93 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.05 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| mass_in_transit_kg | 6693.0 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.89 1 | <= 0.9 1 | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v41.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v41) | Now (v42) | Difference |
|---|---|---|---|
| arms | 6 arms | 6 arms | 0 arms |
| cycle_s | 414.51 s per bay | 390.81 s per bay | -23.70 s per bay |
| driven_axes | 51 | 51 | 0 |
| failures_per_bay | 0.384 | 0.384 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 410.62 s | 386.53 s | -24.10 s |
| mass_in_transit_kg | 6693.0 kg | 6693.0 kg | 0.0 kg |
| one_bay_s | 418.53 s | 398.65 s | -19.87 s |
| part_count | 33 | 33 | 0 |
| physics_share | 0.804 | 0.808 | +0.00461 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |

**Files.** [layout](../rover_cell/layouts/rover_cell_v14.json), [plan](../rover_cell/plans/rover_cell_v14.json), [scorecard](../rover_cell/scores/rover_cell_v14.json)

## v41 The motors from KUKA's data, and runs 216, 218 and 221's levers on the corrected v40

![v41  2026-12-06  The motors from KUKA's data, and runs 216, 218 and 221's levers on the corrected v40; cycle 414.51 s per bay (planned), 6 arms](../docs/evolution/v41.gif)

2026-12-06, superseded, commit the commit that added v41: `git log --format=%h -S '"id": "v41"' -- rover_cell/versions.json | tail -1`

**What changed.** rover_cell_v12 (v40) on the motors from KUKA's own data (models/*.xml, task 227: reflected inertia and gear torque from KR C4 controller backups, tasks 229 and 231; servo gains scaled with each joint's inertia), every arm timed one hundredth under its re-measured gate limit (move_torque_limit KR 210 0.87, KR 20 0.89, KR 10 0.92), with run 221's module side (rails 4 and 7 a stage early, stage 3 sets 6, 7, 8, the rail rack beyond platform b's -Y end, module_arm_a's pallet beside platform a), run 216's third KR 20 pin arm pin_arm_c on platform b's deck, and path_tries 16 (run 218); docs/rover-cell-v41/make_candidates.py ms+c+pt16 --as rover_cell_v13.

**Why.** First a correction: v40 was timed on our own armature and the URDF's efforts; on KUKA's data (KR 210 armature 1.3-3.7x the inertia at the zero pose, the small arms' 2-3x lower armature, four limits lowered) v40 re-timed (v40c) plans at 455.38 / 418.51 s (seed 2 453.13 / 414.86), mix 52.05 -> 51.41 s a module (seed 2 51.49 -> 51.06). Then the levers on it, screened on bay 0 and planned in full at both types: 414.51 s at 9, 377.11 s at 8, mix 46.57 (seed 2 414.75 / 377.86, 46.62): -4.84 / -4.43 s a module against v40c. Every gate passes at both types on the new motors (torque 0.8900 against 0.90, pin_arm_b j2).

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 414.51 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 418.53 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 410.62 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.384 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.804 | - | higher | measured | physics/rover_cell_v13.json: steps 176 (bolt_arm 13 of 13, module_arm 23 of 23, module_arm_a 21 of 21, pin_arm_a 59 of 60, pin_arm_b 49 of 49, pin_arm_c 11 of 11) of modules 0, 2, 1, 3, 5, 4, 6, 7, 8 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 (10 of the record's 10 rail sets) carried out in physics, 336.328814 s of one bay's 418.527349 s counted |
| P1 | part_count | 33 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 6 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 51 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 6693.0 | kg | gate | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 46.57 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_v13) 414.51 s, at 8 (rover_cell_v13_m8) 377.11 s |
| mix | s_per_module_m9 | 46.06 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_v13 |
| mix | s_per_module_m8 | 47.14 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_v13_m8's committed plan |
| mix | s_per_module_worse | 47.14 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 19.64 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 162.28 and 171.66 s |
| mix | changeover_s_9to8 | -4.58 | s | lower | planned | the interval (tube_in to the next tube_in) of the first bay of 8 after one of 9 less the mean interval of the bays of 8 after one of 8 in rover_cell_v13_mix (bays 9,9,9,8,8,8,9): 370.55 - 375.13 s |
| mix | changeover_s_8to9 | -1.63 | s | lower | planned | the interval (tube_in to the next tube_in) of the first bay of 9 after one of 8 less the mean interval of the bays of 9 after one of 9 in rover_cell_v13_mix (bays 9,9,9,8,8,8,9): 410.88 - 412.50 s |
| mix | s_per_module_six | 46.36 | s per module | lower | planned | three bays of 9 then three of 8 in one run, bay 0's tube_in to bay 5's bay_out end over 51 modules in rover_cell_v13_mix (bays 9,9,9,8,8,8,9): 2364.33 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.05 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| mass_in_transit_kg | 6693.0 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 0.89 1 | <= 0.9 1 | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v40.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v40) | Now (v41) | Difference |
|---|---|---|---|
| arms | 5 arms | 6 arms | +1 arms |
| cycle_s | 468.32 s per bay | 414.51 s per bay | -53.81 s per bay |
| driven_axes | 43 | 51 | +8 |
| failures_per_bay | 0.382 | 0.384 | +0.0014 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 466.14 s | 410.62 s | -55.52 s |
| mass_in_transit_kg | 6260.0 kg | 6693.0 kg | +433.0 kg |
| one_bay_s | 472.75 s | 418.53 s | -54.22 s |
| part_count | 26 | 33 | +7 |
| physics_share | 0.804 | 0.804 | -0.000841 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |

**Files.** [layout](../rover_cell/layouts/rover_cell_v13.json), [plan](../rover_cell/plans/rover_cell_v13.json), [scorecard](../rover_cell/scores/rover_cell_v13.json)

## v40 Correction of v39: the pin and bolt arms timed within their torque

![v40  2026-12-05  Correction of v39: the pin and bolt arms timed within their torque; cycle 468.32 s per bay (planned), 5 arms](../docs/evolution/v40.gif)

2026-12-05, superseded, commit the commit that added v40: `git log --format=%h -S '"id": "v40"' -- rover_cell/versions.json | tail -1`

**What changed.** rover_cell_v11 (v39) with move_torque_limit 0.86 on the KR 20 pin arms (pin_arm_a, pin_arm_b) and 0.85 on the KR 10 bolt arm (docs/rover-cell-r1/make_small_torque.py): each of their moves and legs at the largest speed scale at which inverse dynamics ask at most that fraction of every motor, one hundredth under task 220's gate (0.87, 0.86); the KR 210s keep 0.90. Its 8-module twin rover_cell_v12_m8 (make_m8.py). Nothing else changed.

**Why.** A correction, not an improvement (task 223): v39 timed the small arms from datasheet joint speeds only and asked up to 1.4499 of pin_arm_b's j2 by inverse dynamics (task 220's gate fails it); physics found 118 of 173 steps of bay 0 infeasible. Timed within their torque, cycle_s 451.72 -> 468.32 s at 9 modules and 406.10 -> 416.55 s at 8 (seed 1; seed 2 461.85 / 413.54), the mix 50.46 -> 52.05 s a module (50.58 with the small arms' armature, ours, at zero). Every gate passes at both types, torque 0.9000 (module_arm_a) and 0.8597 / 0.87 (pin_arm_a). Physics bay 0: 9 of 173 steps infeasible (was 118), physics_share 0.5462 -> 0.8044 (m8 0.5392 -> 0.8086); the bolt arm's strap-bolt steps still touch j2's limit for single ticks (docs/rover-cell-r1/run223/).

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 468.32 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 472.75 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 466.14 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.382 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.804 | - | higher | measured | physics/rover_cell_v12.json: steps 172 (bolt_arm 13 of 13, module_arm 23 of 23, module_arm_a 21 of 21, pin_arm_a 61 of 62, pin_arm_b 54 of 54) of modules 0, 2, 1, 3, 5, 4, 7, 6, 8 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 (10 of the record's 10 rail sets) carried out in physics, 380.297773 s of one bay's 472.747338 s counted |
| P1 | part_count | 26 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 5 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 43 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 6260.0 | kg | gate | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 52.05 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_v12) 468.32 s, at 8 (rover_cell_v12_m8) 416.55 s |
| mix | s_per_module_m9 | 52.04 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_v12 |
| mix | s_per_module_m8 | 52.07 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_v12_m8's committed plan |
| mix | s_per_module_worse | 52.07 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 24.24 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 196.70 and 215.36 s |
| mix | changeover_s_9to8 | -0.43 | s | lower | planned | the interval (tube_in to the next tube_in) of the first bay of 8 after one of 9 less the mean interval of the bays of 8 after one of 8 in rover_cell_v12_mix (bays 9,9,9,8,8,8,9): 413.05 - 413.48 s |
| mix | changeover_s_8to9 | -0.98 | s | lower | planned | the interval (tube_in to the next tube_in) of the first bay of 9 after one of 8 less the mean interval of the bays of 9 after one of 9 in rover_cell_v12_mix (bays 9,9,9,8,8,8,9): 465.12 - 466.10 s |
| mix | s_per_module_six | 51.86 | s per module | lower | planned | three bays of 9 then three of 8 in one run, bay 0's tube_in to bay 5's bay_out end over 51 modules in rover_cell_v12_mix (bays 9,9,9,8,8,8,9): 2644.97 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.05 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| mass_in_transit_kg | 6260.0 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 1.2956 1 | <= 0.88 1 | FAIL |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v39.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v39) | Now (v40) | Difference |
|---|---|---|---|
| arms | 5 arms | 5 arms | 0 arms |
| cycle_s | 451.72 s per bay | 468.32 s per bay | +16.60 s per bay |
| driven_axes | 43 | 43 | 0 |
| failures_per_bay | 0.382 | 0.382 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 442.87 s | 466.14 s | +23.27 s |
| mass_in_transit_kg | 6260.0 kg | 6260.0 kg | 0.0 kg |
| one_bay_s | 462.62 s | 472.75 s | +10.13 s |
| part_count | 26 | 26 | 0 |
| physics_share | 0.546 | 0.804 | +0.258 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |

**Files.** [layout](../rover_cell/layouts/rover_cell_v12.json), [plan](../rover_cell/plans/rover_cell_v12.json), [scorecard](../rover_cell/scores/rover_cell_v12.json)

## v39 v35 with each KR 210 move timed from its own torque

![v39  2026-12-05  v35 with each KR 210 move timed from its own torque; cycle 451.72 s per bay (planned), 5 arms](../docs/evolution/v39.gif)

2026-12-05, superseded, commit the commit that added v39: `git log --format=%h -S '"id": "v39"' -- rover_cell/versions.json | tail -1`

**What changed.** rover_cell_v8_ta (v35) with move_torque_limit 0.90 on module_arm and module_arm_a in place of speed_scale 0.80 / 0.75 (run 187's mechanism): each move and leg of the two KR 210s at the largest speed scale at which inverse dynamics ask at most 0.90 of every motor; its 8-module twin rover_cell_v11_m8 from make_m8.py. Nothing else changed.

**Why.** One speed scale per arm was set by its worst move; timing each move from its own torque takes cycle_s 456.17 -> 451.72 s at 9 modules and 419.77 -> 406.10 s at 8 (seed 1; seed 2 447.05 / 404.92), the mix 51.53 -> 50.46 s a module. Physics bay 0: peak motor ratio 0.964 (module_arm_a j1) of the counted steps, all gates pass.

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 451.72 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 462.62 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 442.87 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.382 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.546 | - | higher | measured | physics/rover_cell_v11.json: steps 55 (bolt_arm 2 of 13, module_arm 23 of 23, module_arm_a 21 of 21, pin_arm_a 6 of 62, pin_arm_b 3 of 54) of modules 0, 2, 1, 3, 5, 4, 7, 6, 8 (9 of the record's 9 takes of one bay) and rails 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 (10 of the record's 10 rail sets) carried out in physics, 252.686134 s of one bay's 462.616136 s counted |
| P1 | part_count | 26 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 5 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 43 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 6260.0 | kg | gate | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 50.46 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_v11) 451.72 s, at 8 (rover_cell_v11_m8) 406.10 s |
| mix | s_per_module_m9 | 50.19 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_v11 |
| mix | s_per_module_m8 | 50.76 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_v11_m8's committed plan |
| mix | s_per_module_worse | 50.76 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 24.24 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 196.70 and 215.36 s |
| mix | changeover_s_9to8 | -4.81 | s | lower | planned | the interval (tube_in to the next tube_in) of the first bay of 8 after one of 9 less the mean interval of the bays of 8 after one of 8 in rover_cell_v11_mix (bays 9,9,9,8,8,8,9): 399.60 - 404.40 s |
| mix | changeover_s_8to9 | -4.34 | s | lower | planned | the interval (tube_in to the next tube_in) of the first bay of 9 after one of 8 less the mean interval of the bays of 9 after one of 9 in rover_cell_v11_mix (bays 9,9,9,8,8,8,9): 441.94 - 446.27 s |
| mix | s_per_module_six | 50.27 | s per module | lower | planned | three bays of 9 then three of 8 in one run, bay 0's tube_in to bay 5's bay_out end over 51 modules in rover_cell_v11_mix (bays 9,9,9,8,8,8,9): 2563.57 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.05 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| mass_in_transit_kg | 6260.0 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 1.3668 1 | <= 0.9 1 | FAIL |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v35.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v35) | Now (v39) | Difference |
|---|---|---|---|
| arms | 5 arms | 5 arms | 0 arms |
| cycle_s | 456.17 s per bay | 451.72 s per bay | -4.45 s per bay |
| driven_axes | 43 | 43 | 0 |
| failures_per_bay | 0.382 | 0.382 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 451.88 s | 442.87 s | -9.01 s |
| mass_in_transit_kg | 6260.0 kg | 6260.0 kg | 0.0 kg |
| one_bay_s | 458.01 s | 462.62 s | +4.60 s |
| part_count | 26 | 26 | 0 |
| physics_share | 0.125 | 0.546 | +0.421 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |

**Files.** [layout](../rover_cell/layouts/rover_cell_v11.json), [plan](../rover_cell/plans/rover_cell_v11.json), [scorecard](../rover_cell/scores/rover_cell_v11.json)

## v35 The rover cell, version 8 with each module taken ahead of its rails' bolts

![v35  2026-12-05  The rover cell, version 8 with each module taken ahead of its rails' bolts; cycle 456.17 s per bay (planned), 5 arms](../docs/evolution/v35.gif)

2026-12-05, superseded, commit the commit that added v35: `git log --format=%h -S '"id": "v35"' -- rover_cell/versions.json | tail -1`

**What changed.** v8 (v34) with order.modules_start take_ahead: module_arm_a takes each module without waiting for a bolt, holds it where the take's retreat left it above the pallet (about 100 s a bay in five waits) and sets it once the strap bolts of its two rails are driven. cycle_s 480.63 -> 456.17 s at 9 modules, 446.32 -> 419.77 s at 8 (seed 1); 54.53 -> 51.53 s a module over the mix. Run 188's swage split does not help on v8's order (495.12 alone, 470.66 with take ahead).

**Why.** Run 188 found that only the set needs the rails' bolts, not the take: the module arm waited for the bolt arm before every take. The planner, verifier and critical path now hold the take_ahead rule; it is worth 24.46 s a bay at 9 modules and 26.55 s at 8 on the chosen two-rover form.

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 456.17 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 458.01 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 451.88 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.382 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.125 | - | higher | measured | physics/rover_cell_v8_ta.json: steps 15, 16, 30, 31, 45, 46 of modules 0, 2, 1 (3 of the record's 9 takes of one bay) carried out in physics, 57.338322 s of one bay's 458.011327 s counted |
| P1 | part_count | 26 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 5 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 43 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 6260.0 | kg | gate | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 51.53 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_v8_ta) 456.17 s, at 8 (rover_cell_v8_ta_m8) 419.77 s |
| mix | s_per_module_m9 | 50.69 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_v8_ta |
| mix | s_per_module_m8 | 52.47 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_v8_ta_m8's committed plan |
| mix | s_per_module_worse | 52.47 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 24.24 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 196.70 and 215.36 s |
| mix | changeover_s_9to8 | 0.13 | s | lower | planned | the interval (tube_in to the next tube_in) of the first bay of 8 after one of 9 less the mean interval of the bays of 8 after one of 8 in rover_cell_v8_ta_mix (bays 9,9,9,8,8,8,9): 415.93 - 415.80 s |
| mix | changeover_s_8to9 | -4.05 | s | lower | planned | the interval (tube_in to the next tube_in) of the first bay of 9 after one of 8 less the mean interval of the bays of 9 after one of 9 in rover_cell_v8_ta_mix (bays 9,9,9,8,8,8,9): 451.20 - 455.25 s |
| mix | s_per_module_six | 51.29 | s per module | lower | planned | three bays of 9 then three of 8 in one run, bay 0's tube_in to bay 5's bay_out end over 51 modules in rover_cell_v8_ta_mix (bays 9,9,9,8,8,8,9): 2616.04 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.05 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| mass_in_transit_kg | 6260.0 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 1.3668 1 | <= 0.9 1 | FAIL |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v34.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v34) | Now (v35) | Difference |
|---|---|---|---|
| arms | 5 arms | 5 arms | 0 arms |
| cycle_s | 480.63 s per bay | 456.17 s per bay | -24.46 s per bay |
| driven_axes | 43 | 43 | 0 |
| failures_per_bay | 0.382 | 0.382 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 478.28 s | 451.88 s | -26.40 s |
| mass_in_transit_kg | 6260.0 kg | 6260.0 kg | 0.0 kg |
| one_bay_s | 484.19 s | 458.01 s | -26.18 s |
| part_count | 26 | 26 | 0 |
| physics_share | 0.118 | 0.125 | +0.00677 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |

**Candidates it was chosen over.**

| Version | Cycle time | One bay | Arms | Part count | Mass in transit | Failures per bay | Cycle time is | Recording | Layout | Commit | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| v35 (this version) | 456.17 s per bay | 458.01 s | 5 | 26 | 6260.0 kg (robotics only) | 0.382 | planned | [v35.gif](../docs/evolution/v35.gif) | [rover_cell_v8_ta.json](../rover_cell/layouts/rover_cell_v8_ta.json) | the commit that added v35: `git log --format=%h -S '"id": "v35"' -- rover_cell/versions.json \| tail -1` | superseded |
| v38 | 470.81 s per bay | 479.76 s | 5 | 26 | 6260.0 kg (robotics only) | 0.382 | planned | [v38.gif](../docs/evolution/v38.gif) | [rover_cell_v10.json](../rover_cell/layouts/rover_cell_v10.json) | the commit that added v38: `git log --format=%h -S '"id": "v38"' -- rover_cell/versions.json \| tail -1` | candidate |

**Files.** [layout](../rover_cell/layouts/rover_cell_v8_ta.json), [plan](../rover_cell/plans/rover_cell_v8_ta.json), [scorecard](../rover_cell/scores/rover_cell_v8_ta.json)

## v34 The rover cell, version 8: two rovers and approach and retreat legs at the speeds the arms and sensing allow

![v34  2026-12-05  The rover cell, version 8: two rovers and approach and retreat legs at the speeds the arms and sensing allow; cycle 480.63 s per bay (planned), 5 arms](../docs/evolution/v34.gif)

2026-12-05, superseded, commit the commit that added v34: `git log --format=%h -S '"id": "v34"' -- rover_cell/versions.json | tail -1`

**What changed.** rover_cell_v7 with a second rover following the bay out (rover.rovers, as v32) and run 193's legs: approaches 1.0 m/s and 6 m/s^2, retreats 2.0 m/s and 10 m/s^2 (were 0.5 and 3.0), each leg held to its arm's joint speeds and accelerations.

**Why.** The legs' caps had no source; run 193 derived them (docs/legs/README.md): a retreat is bound by the arm's joints, an approach by stopping a contact the camera missed within the tool's float in one RSI cycle. Legs took 130.1 s a bay, now 88.5 s; cycle_s 498.70 s (v7, two rovers, old legs) to 480.63 s; v32 551.42 s.

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 480.63 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 484.19 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 478.28 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.382 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.118 | - | higher | measured | physics/rover_cell_v8.json: steps 15, 16, 30, 31, 45, 46 of modules 0, 2, 1 (3 of the record's 9 takes of one bay) carried out in physics, 57.338322 s of one bay's 484.191116 s counted |
| P1 | part_count | 26 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 5 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 43 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 6260.0 | kg | gate | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 54.53 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_v8) 480.63 s, at 8 (rover_cell_v8_m8) 446.32 s |
| mix | s_per_module_m9 | 53.40 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_v8 |
| mix | s_per_module_m8 | 55.79 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_v8_m8's committed plan |
| mix | s_per_module_worse | 55.79 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 24.24 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 196.70 and 215.36 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.05 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| mass_in_transit_kg | 6260.0 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 1.3668 1 | <= 0.9 1 | FAIL |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v33.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v33) | Now (v34) | Difference |
|---|---|---|---|
| arms | 5 arms | 5 arms | 0 arms |
| cycle_s | 516.92 s per bay | 480.63 s per bay | -36.29 s per bay |
| driven_axes | 43 | 43 | 0 |
| failures_per_bay | 0.382 | 0.382 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 514.61 s | 478.28 s | -36.34 s |
| mass_in_transit_kg | 6260.0 kg | 6260.0 kg | 0.0 kg |
| one_bay_s | 519.65 s | 484.19 s | -35.46 s |
| part_count | 26 | 26 | 0 |
| physics_share | 0.115 | 0.118 | +0.00333 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |

**Files.** [layout](../rover_cell/layouts/rover_cell_v8.json), [plan](../rover_cell/plans/rover_cell_v8.json), [scorecard](../rover_cell/scores/rover_cell_v8.json)

## v33 The rover cell, version 7: v6's module sets reordered so the pin arms start sooner

![v33  2026-12-05  The rover cell, version 7: v6's module sets reordered so the pin arms start sooner; cycle 516.92 s per bay (planned), 5 arms](../docs/evolution/v33.gif)

2026-12-05, superseded, commit the commit that added v33: `git log --format=%h -S '"id": "v33"' -- rover_cell/versions.json | tail -1`

**What changed.** rover_cell_v6 with its order of module sets changed (order.modules 0,1,2,3,4,5,7,8,6 -> 0,2,1,3,5,4,7,6,8): each stage first sets a module of the pin arm with two of the stage's modules, then the other pin arm's one, then the first arm's second; stations, arms, stocks, process times, margins and the one rover unchanged; cycle_s 569.64 -> 516.92 s (seed 2: 570.03 -> 516.85)

**Why.** On v6 the pin arm whose module was set last in a stage waited for all three of the stage's module sets and then worked alone (pin arms waiting about 485 s a bay on module_arm_a); this order lets both pin arms start after one or two sets, about 53 s a bay sooner on two seeds (run 142)

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 516.92 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 519.65 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 514.61 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.382 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.115 | - | higher | measured | physics/rover_cell_v7.json: steps 15, 16, 30, 31, 45, 46 of modules 0, 2, 1 (3 of the record's 9 takes of one bay) carried out in physics, 59.806466 s of one bay's 519.651145 s counted |
| P1 | part_count | 26 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 5 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 43 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 6260.0 | kg | gate | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.05 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| mass_in_transit_kg | 6260.0 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 1.2001 1 | <= 0.9 1 | FAIL |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v31.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v31) | Now (v33) | Difference |
|---|---|---|---|
| arms | 5 arms | 5 arms | 0 arms |
| cycle_s | 569.64 s per bay | 516.92 s per bay | -52.72 s per bay |
| driven_axes | 43 | 43 | 0 |
| failures_per_bay | 0.382 | 0.382 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 568.20 s | 514.61 s | -53.58 s |
| mass_in_transit_kg | 6260.0 kg | 6260.0 kg | 0.0 kg |
| one_bay_s | 572.38 s | 519.65 s | -52.73 s |
| part_count | 26 | 26 | 0 |
| physics_share | 0.104 | 0.115 | +0.0114 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |

**Files.** [layout](../rover_cell/layouts/rover_cell_v7.json), [plan](../rover_cell/plans/rover_cell_v7.json), [scorecard](../rover_cell/scores/rover_cell_v7.json)

## v31 The rover cell, version 6: the rover beneath the modules, planned under C16

![v31  2026-12-04  The rover cell, version 6: the rover beneath the modules, planned under C16; cycle 569.64 s per bay (planned), 5 arms](../docs/evolution/v31.gif)

2026-12-04, superseded, commit the commit that added v31: `git log --format=%h -S '"id": "v31"' -- rover_cell/versions.json | tail -1`

**What changed.** The straddle portal is gone: rover_cell_r1h (runs 163 and 166; v4's five arms and schedule re-based on the owner's rover beneath the modules, a 1.841 m lane counting the rover's 1.0 degree heading error, pin and bolt arms on the platforms' decks) carried onto main under C16 (0.050 m, 0.015 m in working zones) with v5's speed_scale (module_arm 0.8, module_arm_a 0.75) and wrist_turn_deg 90; the pin arms' locate, pin and swage legs 0.14 m and the bolt arm's strap_bolt legs 0.12 m; the pin arms wait folded in their work poses' family; one rover; early steps on; cycle_s 553.98 -> 569.64 s

**Why.** The owner changed the rover on 2026-12-03: it drives beneath the modules and between the piles, so the straddle portal of every planned layout (v27-v30) is retired with it, and under C16 the portal could not be planned at all (run 149). v6 is the first cell planned on the owner's rover and the first chosen figure planned under C16; it is chosen whatever its cycle_s against the portal's 15 mm figure (+15.66 s a bay). Seeds 1 and 2 plan 569.64 and 570.03 s.

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 569.64 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 572.38 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 568.20 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.382 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.104 | - | higher | measured | physics/rover_cell_v6.json: steps 15, 16, 30, 31, 42, 43 of modules 0, 1, 2 (3 of the record's 9 takes of one bay) carried out in physics, 59.347313 s of one bay's 572.384378 s counted |
| P1 | part_count | 26 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 5 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 43 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 6260.0 | kg | gate | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.05 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| mass_in_transit_kg | 6260.0 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 1.1895 1 | <= 0.9 1 | FAIL |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v30.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v30) | Now (v31) | Difference |
|---|---|---|---|
| arms | 5 arms | 5 arms | 0 arms |
| cycle_s | 553.98 s per bay | 569.64 s per bay | +15.66 s per bay |
| driven_axes | 43 | 43 | 0 |
| failures_per_bay | 0.382 | 0.382 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 552.65 s | 568.20 s | +15.54 s |
| mass_in_transit_kg | 6260.0 kg | 6260.0 kg | 0.0 kg |
| one_bay_s | 553.95 s | 572.38 s | +18.44 s |
| part_count | 26 | 26 | 0 |
| physics_share | 0.116 | 0.104 | -0.0124 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |

**Candidates it was chosen over.**

| Version | Cycle time | One bay | Arms | Part count | Mass in transit | Failures per bay | Cycle time is | Recording | Layout | Commit | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| v31 (this version) | 569.64 s per bay | 572.38 s | 5 | 26 | 6260.0 kg (robotics only) | 0.382 | planned | [v31.gif](../docs/evolution/v31.gif) | [rover_cell_v6.json](../rover_cell/layouts/rover_cell_v6.json) | the commit that added v31: `git log --format=%h -S '"id": "v31"' -- rover_cell/versions.json \| tail -1` | superseded |
| v32 | 551.42 s per bay | 555.14 s | 5 | 26 | 6260.0 kg (robotics only) | 0.382 | planned | [v32.gif](../docs/evolution/v32.gif) | [rover_cell_v6_two.json](../rover_cell/layouts/rover_cell_v6_two.json) | the commit that added v32: `git log --format=%h -S '"id": "v32"' -- rover_cell/versions.json \| tail -1` | candidate |
| v36 | 535.33 s per bay | 537.96 s | 5 | 26 | 6260.0 kg (robotics only) | 0.382 | planned | [v36.gif](../docs/evolution/v36.gif) | [rover_cell_v9.json](../rover_cell/layouts/rover_cell_v9.json) | the commit that added v36: `git log --format=%h -S '"id": "v36"' -- rover_cell/versions.json \| tail -1` | candidate |

**Files.** [layout](../rover_cell/layouts/rover_cell_v6.json), [plan](../rover_cell/plans/rover_cell_v6.json), [scorecard](../rover_cell/scores/rover_cell_v6.json)

## v30 The rover cell, version 5: v4 within its motors, its waits apart

![v30  2026-12-04  The rover cell, version 5: v4 within its motors, its waits apart; cycle 553.98 s per bay (planned), 5 arms](../docs/evolution/v30.gif)

2026-12-04, superseded, commit the commit that added v30: `git log --format=%h -S '"id": "v30"' -- rover_cell/versions.json | tail -1`

**What changed.** rover_cell_v4 with the same arms, stations and order; the two KR 210s run slower (speed_scale, new, run 154: module_arm 0.8, module_arm_a 0.75 of the datasheet's speeds, acceleration and jerk by its square and cube); the pin arms wait at a folded pose clear of the bay and turn their wrists at most 90 degrees between a module's holes (wrist_turn_deg, new, run 154); planned without early steps; cycle_s 536.72 -> 553.98 s

**Why.** v4 was not torque- or overlap-feasible: module_arm_a demanded up to 1.42 times joint 1's motor limit and module_arm 1.29 times in every bay, the pin tool lay inside pin arms A and B's base and link 1 at the wait pose (0.034-0.138 m), and pin_arm_a turned its wrist 191.5 degrees within a module (bound 90). v5 keeps v4's arms, stations and order and fixes those three: worst torque 0.88 of a limit, nothing overlapping at the wait and stowed poses, wrist turns within 90 degrees; +17.26 s a bay.

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 553.98 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 553.95 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 552.65 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.382 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.116 | - | higher | measured | physics/rover_cell_v5.json: steps 15, 16, 30, 31, 42, 43 of modules 0, 1, 2 (3 of the record's 9 takes of one bay) carried out in physics, 64.281122 s of one bay's 553.947386 s counted |
| P1 | part_count | 26 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 5 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 43 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 6260.0 | kg | gate | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.0179 m | >= 0.015 m | pass |
| mass_in_transit_kg | 6260.0 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 1.6905 1 | <= 0.9 1 | FAIL |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v29.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v29) | Now (v30) | Difference |
|---|---|---|---|
| arms | 5 arms | 5 arms | 0 arms |
| cycle_s | 536.72 s per bay | 553.98 s per bay | +17.26 s per bay |
| driven_axes | 43 | 43 | 0 |
| failures_per_bay | 0.382 | 0.382 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 535.73 s | 552.65 s | +16.92 s |
| mass_in_transit_kg | 6260.0 kg | 6260.0 kg | 0.0 kg |
| one_bay_s | 536.73 s | 553.95 s | +17.22 s |
| part_count | 26 | 26 | 0 |
| physics_share | 0 | 0.116 | +0.116 (counted → measured) |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |

**Files.** [layout](../rover_cell/layouts/rover_cell_v5.json), [plan](../rover_cell/plans/rover_cell_v5.json), [scorecard](../rover_cell/scores/rover_cell_v5.json)

## v29 The rover cell, version 4: a second module arm with v3's schedule

![v29  2026-12-03  The rover cell, version 4: a second module arm with v3's schedule; cycle 536.72 s per bay (planned), 5 arms](../docs/evolution/v29.gif)

2026-12-03, superseded, commit the commit that added v29: `git log --format=%h -S '"id": "v29"' -- rover_cell/versions.json | tail -1`

**What changed.** rover_cell_v2_ma2 (run 125: a second KR 210, module_arm_a on platform a, sets every module; v2's module arm sets every rail) with rover_cell_v3's schedule opt-ins (swages shared, approach and retreat legs at 0.5 m/s, path_tries 8) and modules_while_bolting (new, run 130: the rail and bolt arms' moves planned with the modules set beside them); cycle_s 556.67 -> 536.72 s

**Why.** On v3 the module arm set all of a stage's rails before its first module (+180.8 s of placing on the path). With rails and modules split between two KR 210s the first module goes on once rails 0 and 1 are bolted; the pin arms, which bind every stage of the bound, start earlier: -19.95 s a bay, as the bound falls 255.44 -> 234.87 s.

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 536.72 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 536.73 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 535.73 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.382 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0 | - | higher | counted | no committed, repeatable run in physics of this layout's arms and parts |
| P1 | part_count | 26 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 5 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 43 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 6260.0 | kg | gate | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |
| P0 | s_per_module | 62.20 | s per module | lower | planned | three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules: (cycle_s at 8 + cycle_s at 9) / 17; cycle_s at 9 (rover_cell_v4) 536.72 s, at 8 (rover_cell_v4_m8) 520.71 s |
| mix | s_per_module_m9 | 59.64 | s per module | lower | planned | cycle_s at 9 / 9, rover_cell_v4 |
| mix | s_per_module_m8 | 65.09 | s per module | lower | planned | cycle_s at 8 / 8, rover_cell_v4_m8's committed plan |
| mix | s_per_module_worse | 65.09 | s per module | lower | planned | the larger of the two types' seconds a module: 8 modules |
| mix | s_per_module_bound | 26.53 | s per module | lower | counted | (bound at 8 + bound at 9) / 17, each cycle_bound's bound_s of rover_cell/bound/<layout>.json: 216.22 and 234.87 s |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.0179 m | >= 0.015 m | pass |
| mass_in_transit_kg | 6260.0 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 1.8916 1 | <= 0.88 1 | FAIL |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v28.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v28) | Now (v29) | Difference |
|---|---|---|---|
| arms | 4 arms | 5 arms | +1 arms |
| cycle_s | 556.67 s per bay | 536.72 s per bay | -19.95 s per bay |
| driven_axes | 35 | 43 | +8 |
| failures_per_bay | 0.382 | 0.382 | +0.0003 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 556.52 s | 535.73 s | -20.79 s |
| mass_in_transit_kg | 3547.0 kg | 6260.0 kg | +2713.0 kg |
| one_bay_s | 556.80 s | 536.73 s | -20.07 s |
| part_count | 23 | 26 | +3 |
| physics_share | 0 | 0 | 0 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |

**Files.** [layout](../rover_cell/layouts/rover_cell_v4.json), [plan](../rover_cell/plans/rover_cell_v4.json), [scorecard](../rover_cell/scores/rover_cell_v4.json)

## v28 The rover cell, version 3: v2's pin work shared and its legs quicker

![v28  2026-12-03  The rover cell, version 3: v2's pin work shared and its legs quicker; cycle 556.67 s per bay (planned), 4 arms](../docs/evolution/v28.gif)

2026-12-03, superseded, commit the commit that added v28: `git log --format=%h -S '"id": "v28"' -- rover_cell/versions.json | tail -1`

**What changed.** rover_cell_v2 with the same stations, parts and process times and another schedule (run 118): the swages of each stage's middle module shared by rail between the pin arms (swage_after_pins, borrowed_last), approaches and retreats at 0.5 m/s and 3.0 m/s^2 (approach_legs, new; retreat_legs) and path_tries 8; cycle_s 647.58 -> 556.67 s

**Why.** On v2 each stage waited for the pin arm with two of its three modules (about 62 s a module) while the other pin arm stood idle, and approach and retreat legs ran at 0.25 m/s: run 118's account of v2's critical chain put pin work at 259 + 119 s of the bay's 647 s. Sharing the swages and quicker legs take it off the path without any new station.

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 556.67 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 556.80 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 556.52 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.382 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0 | - | higher | counted | no committed, repeatable run in physics of this layout's arms and parts |
| P1 | part_count | 23 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 4 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 35 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 3547.0 | kg | gate | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.0178 m | >= 0.015 m | pass |
| mass_in_transit_kg | 3547.0 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 1.971 1 | <= 0.88 1 | FAIL |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v27.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v27) | Now (v28) | Difference |
|---|---|---|---|
| arms | 4 arms | 4 arms | 0 arms |
| cycle_s | 647.58 s per bay | 556.67 s per bay | -90.91 s per bay |
| driven_axes | 35 | 35 | 0 |
| failures_per_bay | 0.382 | 0.382 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 647.46 s | 556.52 s | -90.94 s |
| mass_in_transit_kg | 3547.0 kg | 3547.0 kg | 0.0 kg |
| one_bay_s | 646.92 s | 556.80 s | -90.12 s |
| part_count | 23 | 23 | 0 |
| physics_share | 0 | 0 | 0 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |

**Files.** [layout](../rover_cell/layouts/rover_cell_v3.json), [plan](../rover_cell/plans/rover_cell_v3.json), [scorecard](../rover_cell/scores/rover_cell_v3.json)

## v27 The rover cell on the shared rover's straddle portal: rover_cell_v1 moved onto the envelope's form (b'), three bays planned

![v27  2026-12-03  The rover cell on the shared rover's straddle portal: rover_cell_v1 moved onto the envelope's form (b'), three bays planned; cycle 647.58 s per bay (planned), 4 arms](../docs/evolution/v27.gif)

2026-12-03, superseded, commit the commit that added v27: `git log --format=%h -S '"id": "v27"' -- rover_cell/versions.json | tail -1`

**What changed.** rover_cell_v1 moved onto interfaces/rover_envelope.json's portal (run 105, form b', its figures read from interfaces): the lane 1.5 to 3.8 m, the pin arms (1.11 m from the axis) and the bolt arm on the lane's floor inside the portal (new field lane_floor: each travels on its platform, moved there by its transit shift), the pin lane, nests and feeder inside too, the module arm 2.35 m from the axis; the pallet and the rail rack beyond platform b's -Y and +Y ends (a pallet 0.40 m further out would stand on the platform) and the module take's retreat toward +Y; the arms wait folded under the C-arms and inside the legs while the portal moves; sample_s 0.01. Three bays planned without early steps (an early pin-magazine take met the portal driving back), 381 of 381 moves, verified at 0.01 s: one bay 646.92 s, cycle_s 647.58 s, interval 647.46 s, least clearance 0.0180 m.

**Why.** rover_cell_v1 describes a rover under the tube that run 105 replaced with the shared straddle portal; every later lever of the program has to be worked on the cell that will be built. This is the cell on the portal, as little changed as the portal needs, and the program's baseline on it; its bound with stages and moves is 291.24 s (rover_cell/bound/rover_cell_v2.json).

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 647.58 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 646.92 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 647.46 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.382 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0 | - | higher | counted | no committed, repeatable run in physics of this layout's arms and parts |
| P1 | part_count | 23 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 4 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 35 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| beside | mass_in_transit_kg | 3547.0 | kg | gate | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.018 m | >= 0.015 m | pass |
| mass_in_transit_kg | 3547.0 kg | <= 10700.0 kg | pass |
| motor_torque_ratio | 1.9328 1 | <= 0.88 1 | FAIL |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

First version of this direction.

**Files.** [layout](../rover_cell/layouts/rover_cell_v2.json), [plan](../rover_cell/plans/rover_cell_v2.json), [scorecard](../rover_cell/scores/rover_cell_v2.json)

[Back to the README](../README.md)
