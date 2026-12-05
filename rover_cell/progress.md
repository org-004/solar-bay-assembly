# The rover cell: two 20 ft platforms and a rover in the lane

Program 1 since 2026-12-02 (layouts on base rover_lane, run 093): two 20 ft platforms stand 1.5 m apart with a lane between them, and a four-wheeled rover in the lane brings each bare tube in from a feeder, holds it centred above itself on two cradles while the arms on the platforms build the bay on it in three stages, drives it from stage to stage, carries the finished bay out and drives back empty for the next tube. One rover, so the next tube comes in only after the bay has left. The measure is cycle_s over three bays; its lower bound with a layout's own figures is in rover_cell/bound/.

**Limits.** Each platform carries at most 13,608 kg in transit; the rover is a vehicle of its own and travels on neither. The rover's figures are run 088's proposals (provisional) except its speeds (run 099, derived, the cell floor); the shared envelope in interfaces/ is not set. Times come from a time model and the planner, not from a run in physics.

## Where it stands

The chosen version is v33, "The rover cell, version 7 with a second rover: each KR 210 move as fast as its torque allows".

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 516.66 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 520.72 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 514.30 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.382 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.138 | - | higher | measured | physics/rover_cell_v7_two.json: steps 4, 6, 8, 10, 15, 16, 30, 31, 42, 43 of modules 0, 1, 2 (3 of the record's 9 takes of one bay) and rails 0, 1, 2, 3 (4 of the record's 10 rail sets) carried out in physics, 71.700682 s of one bay's 520.721555 s counted |
| P1 | part_count | 26 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 5 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 43 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| P2 | mass_in_transit_kg | 6260.0 | kg | lower | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.05 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| mass_in_transit_kg | 6260.0 kg | <= 13608.0 kg | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

## Progress

| Version | Date | Title | Cycle time | One bay | Arms | Part count | Mass in transit | Cycle time is |
|---|---|---|---|---|---|---|---|---|
| v26 | 2026-12-03 | The rover cell's first planned layout: rover_cell_first at the cell-floor speed, each pin arm in one posture a module, pin arm B 10 mm higher: three bays planned (candidate) | 651.09 s per bay | 666.31 s | 4 | 23 | 3547.0 kg | planned |
| v27 | 2026-12-03 | The rover cell on the shared rover's straddle portal: rover_cell_v1 moved onto the envelope's form (b'), three bays planned | 647.58 s per bay | 646.92 s | 4 | 23 | 3547.0 kg | planned |
| v28 | 2026-12-03 | The rover cell, version 3: v2's pin work shared and its legs quicker | 556.67 s per bay | 556.80 s | 4 | 23 | 3547.0 kg | planned |
| v29 | 2026-12-03 | The rover cell, version 4: a second module arm with v3's schedule | 536.72 s per bay | 536.73 s | 5 | 26 | 6260.0 kg | planned |
| v30 | 2026-12-04 | The rover cell, version 5: v4 within its motors, its waits apart | 553.98 s per bay | 553.95 s | 5 | 26 | 6260.0 kg | planned |
| v31 | 2026-12-04 | The rover cell, version 6: the rover beneath the modules, planned under C16 | 569.64 s per bay | 572.38 s | 5 | 26 | 6260.0 kg | planned |
| v32 | 2026-12-04 | The rover cell, version 6 with a second rover following the first in (candidate) | 551.42 s per bay | 555.14 s | 5 | 26 | 6260.0 kg | planned |
| v33 | 2026-12-05 | The rover cell, version 7 with a second rover: each KR 210 move as fast as its torque allows | 516.66 s per bay | 520.72 s | 5 | 26 | 6260.0 kg | planned |
| v34 | 2026-12-05 | The rover cell, version 7: each KR 210 move as fast as its torque allows (candidate) | 535.33 s per bay | 537.96 s | 5 | 26 | 6260.0 kg | planned |

The cycle time of a version with a plan is the average bay of three bays planned back to back, (end of bay 2's bay out − start of bay 0's tube in) / 3; "One bay" is its bay 0 alone, from tube in to bay out. A version without a plan has the time of one bay, marked so ([the scorecard](../layout/scorecard.md)).

![Cycle time of each version](cycle.svg)

A filled circle is a cycle time that is planned, a square one that is measured, a hollow circle one that is modelled; a lighter marker is a candidate that was not chosen. A value marked "1 bay" is one bay's; the others are the average of three bays back to back.

## v33 The rover cell, version 7 with a second rover: each KR 210 move as fast as its torque allows

![v33  2026-12-05  The rover cell, version 7 with a second rover: each KR 210 move as fast as its torque allows; cycle 516.66 s per bay (planned), 5 arms](../docs/evolution/v33.gif)

2026-12-05, chosen, commit the commit that added v33: `git log --format=%h -S '"id": "v33"' -- rover_cell/versions.json | tail -1`

**What changed.** rover_cell_v6_two with the two KR 210s timed move by move: speed_scale (module_arm 0.80, module_arm_a 0.75, run 154, set by the worst move for every move) replaced by move_torque_limit 0.90 (new, run 187): the planner times each move at the largest speed scale at which its inverse dynamics ask at most 0.90 of every motor; same paths, module_arm moving 86.47 -> 70.81 s a bay, module_arm_a 121.21 -> 98.36 s; physics peak 0.951 (module_arm j1) and 0.964 (module_arm_a j1); cycle_s 551.42 -> 516.66 s

**Why.** One speed_scale per arm slowed every move to the pace of its worst; timed from each move's own torque the KR 210s lose 38.5 s of moving a bay and the cell 34.8 s. Seeds 1 and 2 plan 516.66 and 515.80 s (mean 516.23; v31 569.84, v32 551.58). Chosen as the faster of v7 and v7_two, as task 187 (R5) asks; whether the cell gets a second rover stays the owner's choice under C13 (v32's note), and rover_cell_v7 is the one-rover figure (535.33 s).

| Rank | Measure | Value | Unit | Better | How known | Basis |
|---|---|---|---|---|---|---|
| P0 | cycle_s | 516.66 | s per bay | lower | planned | the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times |
| not ranked | one_bay_s | 520.72 | s | - | planned | bay 0 of the committed plan alone, from the start of its tube_in to the end of its bay_out |
| not ranked | interval_s | 514.30 | s | - | planned | from the end of bay 1's bay_out to the end of bay 2's |
| P0 | failures_per_bay | 0.382 | - | lower | modelled | count of operations by kind x rates of scores/rates.json; 100% of it on rates of basis ours |
| P0 | physics_share | 0.138 | - | higher | measured | physics/rover_cell_v7_two.json: steps 4, 6, 8, 10, 15, 16, 30, 31, 42, 43 of modules 0, 1, 2 (3 of the record's 9 takes of one bay) and rails 0, 1, 2, 3 (4 of the record's 10 rail sets) carried out in physics, 71.700682 s of one bay's 520.721555 s counted |
| P1 | part_count | 26 | - | lower | counted | pieces of equipment by the rule of layout/scorecard.md |
| P1 | arms | 5 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 43 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of layout/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| P2 | mass_in_transit_kg | 6260.0 | kg | lower | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.05 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| mass_in_transit_kg | 6260.0 kg | <= 13608.0 kg | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

**Against v31.**

Each figure as the two versions' own sources report it; the conditions of a run may differ between them (see each figure's source).

| Measure | Before (v31) | Now (v33) | Difference |
|---|---|---|---|
| arms | 5 arms | 5 arms | 0 arms |
| cycle_s | 569.64 s per bay | 516.66 s per bay | -52.98 s per bay |
| driven_axes | 43 | 43 | 0 |
| failures_per_bay | 0.382 | 0.382 | 0 |
| input_tolerance | none | none | not comparable: not known |
| interval_s | 568.20 s | 514.30 s | -53.90 s |
| mass_in_transit_kg | 6260.0 kg | 6260.0 kg | 0.0 kg |
| one_bay_s | 572.38 s | 520.72 s | -51.66 s |
| part_count | 26 | 26 | 0 |
| physics_share | 0.104 | 0.138 | +0.034 |
| placement_mm | none | none | not comparable: not known |
| plan_s | none | none | not comparable: not known |

**Candidates it was chosen over.**

| Version | Cycle time | One bay | Arms | Part count | Mass in transit | Failures per bay | Cycle time is | Recording | Layout | Commit | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| v33 (this version) | 516.66 s per bay | 520.72 s | 5 | 26 | 6260.0 kg | 0.382 | planned | [v33.gif](../docs/evolution/v33.gif) | [rover_cell_v7_two.json](../rover_cell/layouts/rover_cell_v7_two.json) | the commit that added v33: `git log --format=%h -S '"id": "v33"' -- rover_cell/versions.json \| tail -1` | chosen |
| v34 | 535.33 s per bay | 537.96 s | 5 | 26 | 6260.0 kg | 0.382 | planned | [v34.gif](../docs/evolution/v34.gif) | [rover_cell_v7.json](../rover_cell/layouts/rover_cell_v7.json) | the commit that added v34: `git log --format=%h -S '"id": "v34"' -- rover_cell/versions.json \| tail -1` | candidate |

**Files.** [layout](../rover_cell/layouts/rover_cell_v7_two.json), [plan](../rover_cell/plans/rover_cell_v7_two.json), [scorecard](../rover_cell/scores/rover_cell_v7_two.json)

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
| P2 | mass_in_transit_kg | 6260.0 | kg | lower | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.05 m | >= 0.05 m | pass |
| least_work_clearance_m | 0.0187 m | >= 0.015 m | pass |
| mass_in_transit_kg | 6260.0 kg | <= 13608.0 kg | pass |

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
| v31 (this version) | 569.64 s per bay | 572.38 s | 5 | 26 | 6260.0 kg | 0.382 | planned | [v31.gif](../docs/evolution/v31.gif) | [rover_cell_v6.json](../rover_cell/layouts/rover_cell_v6.json) | the commit that added v31: `git log --format=%h -S '"id": "v31"' -- rover_cell/versions.json \| tail -1` | superseded |
| v32 | 551.42 s per bay | 555.14 s | 5 | 26 | 6260.0 kg | 0.382 | planned | [v32.gif](../docs/evolution/v32.gif) | [rover_cell_v6_two.json](../rover_cell/layouts/rover_cell_v6_two.json) | the commit that added v32: `git log --format=%h -S '"id": "v32"' -- rover_cell/versions.json \| tail -1` | candidate |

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
| P2 | mass_in_transit_kg | 6260.0 | kg | lower | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.0179 m | >= 0.015 m | pass |
| mass_in_transit_kg | 6260.0 kg | <= 13608.0 kg | pass |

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
| P1 | part_count | 26 | - | lower | counted | pieces of equipment by the rule of docs/scorecard.md |
| P1 | arms | 5 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 43 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of docs/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| P2 | mass_in_transit_kg | 6260.0 | kg | lower | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.0179 m | >= 0.015 m | pass |
| mass_in_transit_kg | 6260.0 kg | <= 13608.0 kg | pass |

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
| P1 | part_count | 23 | - | lower | counted | pieces of equipment by the rule of docs/scorecard.md |
| P1 | arms | 4 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 35 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of docs/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| P2 | mass_in_transit_kg | 3547.0 | kg | lower | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.0178 m | >= 0.015 m | pass |
| mass_in_transit_kg | 3547.0 kg | <= 13608.0 kg | pass |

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
| P1 | part_count | 23 | - | lower | counted | pieces of equipment by the rule of docs/scorecard.md |
| P1 | arms | 4 | arms | lower | counted | arms of the layout |
| P1 | driven_axes | 35 | - | lower | counted | arm joints, tracks, driven tools and grips by the rule of docs/scorecard.md |
| P1 | placement_mm | none | mm | lower | none | nothing is held or sensed in this cell; the stand-in cell's figure is another cell's |
| P2 | mass_in_transit_kg | 3547.0 | kg | lower | counted | the transport row's parts less infed parts (owner's definition) |
| P2 | input_tolerance | none | mm | higher | none | nothing is sensed in this cell, so no error of the infed parts is measured or corrected |
| P2 | plan_s | none | s | lower | none | the committed plan does not hold the time plan_layout took |

| Gate | Figure | Limit | Result |
|---|---|---|---|
| check_rows_failed | 0 rows | <= 0 rows | pass |
| least_clearance_m | 0.018 m | >= 0.015 m | pass |
| mass_in_transit_kg | 3547.0 kg | <= 13608.0 kg | pass |

The measures and gates are defined in [the scorecard](../layout/scorecard.md).

First version of this direction.

**Files.** [layout](../rover_cell/layouts/rover_cell_v2.json), [plan](../rover_cell/plans/rover_cell_v2.json), [scorecard](../rover_cell/scores/rover_cell_v2.json)

[Back to the README](../README.md)
