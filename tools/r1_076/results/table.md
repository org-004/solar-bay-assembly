## R1: least clearance over the whole plan, by sample interval

| plan | interval s | samples | least m | step | t s | pair | samples < 0.015 m | of them < 0.0149 m (verifier faults) | verify ok | wall s |
|---|---|---|---|---|---|---|---|---|---|---|
| v24 (chosen) | 0.05 | 23235 | 0.015953 | 143 | 311.650 | pin_arm_c_arm_link_3_collision to holder_stand_8_saddle | 0 | 0 | 1 | 9.9 |
| v24 (chosen) | 0.02 | 58085 | 0.014580 | 337 | 858.360 | module_arm_arm_link_2_collision to pin_arm_c_tool_nutrunner_socket | 1 | 1 | 0 | 16.4 |
| v24 (chosen) | 0.01 | 116169 | 0.011757 | 13 | 110.630 | module_arm_arm_link_2_collision to pin_arm_c_tool_nutrunner_socket | 2 | 2 | 0 | 28.0 |
| v24 (chosen) | 0.001 | 1161679 | 0.011391 | 13 | 110.627 | module_arm_arm_link_2_collision to pin_arm_c_tool_nutrunner_socket | 21 | 20 | 0 | 216.7 |
| _borrowed (073, seed 3) | 0.05 | 23150 | 0.015953 | 139 | 316.650 | pin_arm_c_arm_link_3_collision to holder_stand_8_saddle | 0 | 0 | 1 | 9.5 |
| _borrowed (073, seed 3) | 0.02 | 57872 | 0.015953 | 139 | 316.640 | pin_arm_c_arm_link_3_collision to holder_stand_8_saddle | 0 | 0 | 1 | 16.3 |
| _borrowed (073, seed 3) | 0.01 | 115743 | 0.015953 | 139 | 316.630 | pin_arm_c_arm_link_3_collision to holder_stand_8_saddle | 0 | 0 | 1 | 28.1 |
| _borrowed (073, seed 3) | 0.001 | 1157418 | 0.015953 | 139 | 316.623 | pin_arm_c_arm_link_3_collision to holder_stand_8_saddle | 0 | 0 | 1 | 314.0 |
| v23 (SHOULD) | 0.05 | 23873 | 0.015953 | 143 | 320.700 | pin_arm_c_arm_link_3_collision to holder_stand_8_saddle | 0 | 0 | 1 | 16.6 |
| v23 (SHOULD) | 0.01 | 119360 | 0.011466 | 175 | 488.830 | module_arm_arm_link_2_collision to pin_arm_c_tool_nutrunner_socket | 4 | 4 | 0 | 29.9 |

## R2: steps whose least clearance at 0.01 s is below 0.015 m

| plan | step | bay | arm and action | least at 0.01 s (m) | t s | pair | least at 0.001 s (m) | least in the step at 0.05 s, any pair (m) | least of the same two geoms in the step at 0.05 s (m) |
|---|---|---|---|---|---|---|---|---|---|
| v24 (chosen) | 13 | 0 | module_arm: set rail 9 | 0.011757 | 110.630 | module_arm_arm_link_2_collision to pin_arm_c_tool_nutrunner_socket | 0.011391 | 0.046241 | 0.056008 |
| v24 (chosen) | 337 | 2 | module_arm: set rail 9 | 0.014580 | 858.360 | module_arm_arm_link_2_collision to pin_arm_c_tool_nutrunner_socket | 0.011401 | 0.032069 | 0.032069 |
| _borrowed (073, seed 3) | none | | | | | | | | |
| v23 (SHOULD) | 13 | 0 | module_arm: set rail 9 | 0.011589 | 110.230 | module_arm_arm_link_2_collision to pin_arm_c_tool_nutrunner_socket | not run | 0.043873 | 0.043873 |
| v23 (SHOULD) | 175 | 1 | module_arm: set rail 9 | 0.011466 | 488.830 | module_arm_arm_link_2_collision to pin_arm_c_tool_nutrunner_socket | not run | 0.047476 | 0.047476 |
| v23 (SHOULD) | 337 | 2 | module_arm: set rail 9 | 0.014694 | 887.290 | module_arm_arm_link_2_collision to pin_arm_c_tool_nutrunner_socket | not run | 0.033882 | 0.033882 |

## R4 (a): v24 planned with the schedule checked every 0.01 s (`plan_layout --sample-s 0.01`, budgets 5000,40000,160000,640000)

| plan | sample_s | bay_planned_s | cycle_s (3 bays) | planning_s (elapsed) | least at 0.001 s replay | samples < 0.015 m at 0.001 s |
|---|---|---|---|---|---|---|
| one bay | 0.05 | 408.028661 | - | 175.1 (181.7) | 0.011391 | 11 |
| one bay | 0.01 | 408.028661 | - | 247.0 (260.1) | 0.015953 | 0 |
| three bays, committed | 0.05 | 408.028661 | 387.2260 | - | 0.011391 | 21 |
| three bays | 0.01 | 408.03 | 387.3093 | 819.7 (849.3) | 0.015953 | 0 |

cycle_s computed as (bay 2's bay_out end - bay 0's tube_in start) / 3 from each plan file.
Raw: `raw/p05_0.001.tsv`, `raw/p01_*.tsv`, `raw/p3_01_*.tsv`, `raw/plan_*.txt`.
