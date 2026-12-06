# R3: scorecard gates and physics_share, v41 against f (seed 1's three-bay plans)

v41's from its committed cards (rover_cell/scores/, score_layout reads them); f's computed by score_layout --write and run_physics --bay 0 --write in a scratch tree (README). Plan margins from plan_layout --summary.

## rover_cell_v13

```
P0    cycle_s             414.511284  s     lower   planned   the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times
P0    physics_share       0.803601    1     higher  measured  physics/rover_cell_v13.json: steps 176 (bolt_arm 13 of 13, module_arm 23 of 23, module_arm_a 21 of 21, pin_arm_a 59 of 60, pin_arm_b 49 of 49, pin_arm_c 11 of 11) of modules 0, 2, 1, 3, 5, 4, 6, 7, 
check_rows_failed       0       <= 0      rows  pass  rows of check_layout that do not pass, of 1056
least_clearance_m       0.05    >= 0.05   m     pass  least distance outside working zones over the plan's schedule, from VerifyPlan; pin_arm_a_tool_pin_tool_nose to item_pin_lane_nest_0 (arm pin_arm_a), step 20 at 10.370000000000001 s
least_work_clearance_m  0.0187  >= 0.015  m     pass  least distance inside working zones (a tool and its part at a still workpiece) over the plan's schedule, from VerifyPlan; pin_arm_b_tool_pin_tool_nose to bay_module_1_flange_long_b (arm pin_arm_b), step 47 
mass_in_transit_kg      6693    <= 13608  kg    pass  the owner's limit for one container, 30,000 lb
motor_torque_ratio      0.89    <= 0.9    1     pass  worst |torque| over the motor's limit against the arm's limit, inverse dynamics along every segment of the plan's bays: pin_arm_b j2, step 42 (bay 0, approach), 0.8900 against its limit 0.90; every arm gate
  module_arm    0.8700 <= 0.88 j1, step 4 (bay 0, move rail_take 0 retreat -> rail_set 0 approach), over 249 segments
  pin_arm_a     0.8899 <= 0.90 j2, step 112 (bay 0, retreat), over 480 segments
  pin_arm_b     0.8900 <= 0.90 j2, step 42 (bay 0, approach), over 402 segments
  bolt_arm      0.8879 <= 0.93 j2, step 443 (bay 2, retreat), over 129 segments
  module_arm_a  0.8699 <= 0.88 j1, step 263 (bay 1, move module_take 12 retreat -> module_set 3 approach), over 225 segments
  pin_arm_c     0.8898 <= 0.90 j2, step 169 (bay 0, approach), over 108 segments
least_clearance_m: 0.0500
least_arm_to_arm_m: 0.0538
least_joint_margin_deg: 6.00
```

## rover_cell_v13_m8

```
P0    cycle_s             377.110321  s     lower   planned   the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times
P0    physics_share       0.834246    1     higher  measured  physics/rover_cell_v13_m8.json: steps 159 (bolt_arm 12 of 12, module_arm 21 of 21, module_arm_a 19 of 19, pin_arm_a 59 of 60, pin_arm_b 39 of 39, pin_arm_c 9 of 9) of modules 0, 2, 1, 3, 5, 4, 6, 7 
check_rows_failed       0       <= 0      rows  pass  rows of check_layout that do not pass, of 983
least_clearance_m       0.05    >= 0.05   m     pass  least distance outside working zones over the plan's schedule, from VerifyPlan; pin_arm_a_tool_pin_tool_nose to item_pin_lane_nest_0 (arm pin_arm_a), step 20 at 10.370000000000001 s
least_work_clearance_m  0.0187  >= 0.015  m     pass  least distance inside working zones (a tool and its part at a still workpiece) over the plan's schedule, from VerifyPlan; pin_arm_b_tool_pin_tool_nose to bay_module_4_frame_long_b (arm pin_arm_b), step 106 
mass_in_transit_kg      6693    <= 13608  kg    pass  the owner's limit for one container, 30,000 lb
motor_torque_ratio      0.89    <= 0.9    1     pass  worst |torque| over the motor's limit against the arm's limit, inverse dynamics along every segment of the plan's bays: pin_arm_b j2, step 101 (bay 0, approach), 0.8900 against its limit 0.90; every arm gat
  module_arm    0.8700 <= 0.88 j1, step 4 (bay 0, move rail_take 0 retreat -> rail_set 0 approach), over 225 segments
  pin_arm_a     0.8899 <= 0.90 j2, step 444 (bay 2, retreat), over 480 segments
  pin_arm_b     0.8900 <= 0.90 j2, step 101 (bay 0, approach), over 318 segments
  bolt_arm      0.8879 <= 0.93 j2, step 296 (bay 1, retreat), over 117 segments
  module_arm_a  0.8697 <= 0.88 j2, step 79 (bay 0, move wait -> module_take 3 approach), over 201 segments
  pin_arm_c     0.8898 <= 0.90 j2, step 486 (bay 2, approach), over 84 segments
least_clearance_m: 0.0500
least_arm_to_arm_m: 0.0538
least_joint_margin_deg: 6.00
```

## rover_cell_v13_f

```
P0    cycle_s             408.869876  s     lower   planned   the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times
P0    physics_share       0.808736    1     higher  measured  physics/rover_cell_v13_f.json: steps 176 (bolt_arm 13 of 13, module_arm 23 of 23, module_arm_a 21 of 21, pin_arm_a 57 of 58, pin_arm_b 45 of 45, pin_arm_c 17 of 17) of modules 0, 2, 1, 3, 5, 4, 6, 7
check_rows_failed       0       <= 0      rows  pass  rows of check_layout that do not pass, of 1058
least_clearance_m       0.05    >= 0.05   m     pass  least distance outside working zones over the plan's schedule, from VerifyPlan; pin_arm_a_tool_pin_tool_nose to item_pin_lane_nest_0 (arm pin_arm_a), step 20 at 10.370000000000001 s
least_work_clearance_m  0.0187  >= 0.015  m     pass  least distance inside working zones (a tool and its part at a still workpiece) over the plan's schedule, from VerifyPlan; pin_arm_b_tool_pin_tool_nose to bay_module_1_flange_long_b (arm pin_arm_b), step 47 
mass_in_transit_kg      6693    <= 13608  kg    pass  the owner's limit for one container, 30,000 lb
motor_torque_ratio      0.89    <= 0.9    1     pass  worst |torque| over the motor's limit against the arm's limit, inverse dynamics along every segment of the plan's bays: pin_arm_b j2, step 42 (bay 0, approach), 0.8900 against its limit 0.90; every arm gate
  module_arm    0.8700 <= 0.88 j1, step 4 (bay 0, move rail_take 0 retreat -> rail_set 0 approach), over 249 segments
  pin_arm_a     0.8899 <= 0.90 j2, step 112 (bay 0, retreat), over 465 segments
  pin_arm_b     0.8900 <= 0.90 j2, step 42 (bay 0, approach), over 363 segments
  bolt_arm      0.8879 <= 0.93 j2, step 499 (bay 2, retreat), over 129 segments
  module_arm_a  0.8699 <= 0.88 j1, step 263 (bay 1, move module_take 12 retreat -> module_set 3 approach), over 225 segments
  pin_arm_c     0.8898 <= 0.90 j2, step 510 (bay 2, approach), over 135 segments
least_clearance_m: 0.0500
least_arm_to_arm_m: 0.0539
least_joint_margin_deg: 6.00
```

## rover_cell_v13_f_m8

```
P0    cycle_s             377.001409  s     lower   planned   the committed plan's 3 bays back to back: (end of bay 2's bay_out - start of bay 0's tube_in) / 3; kinematic, on assumed speeds and process times
P0    physics_share       0.823211    1     higher  measured  physics/rover_cell_v13_f_m8.json: steps 159 (bolt_arm 12 of 12, module_arm 21 of 21, module_arm_a 19 of 19, pin_arm_a 57 of 58, pin_arm_b 39 of 39, pin_arm_c 11 of 11) of modules 0, 2, 1, 3, 5, 4, 6
check_rows_failed       0       <= 0      rows  pass  rows of check_layout that do not pass, of 985
least_clearance_m       0.05    >= 0.05   m     pass  least distance outside working zones over the plan's schedule, from VerifyPlan; pin_arm_a_tool_pin_tool_nose to item_pin_lane_nest_0 (arm pin_arm_a), step 20 at 10.370000000000001 s
least_work_clearance_m  0.0187  >= 0.015  m     pass  least distance inside working zones (a tool and its part at a still workpiece) over the plan's schedule, from VerifyPlan; pin_arm_b_tool_pin_tool_nose to bay_module_4_frame_long_b (arm pin_arm_b), step 106 
mass_in_transit_kg      6693    <= 13608  kg    pass  the owner's limit for one container, 30,000 lb
motor_torque_ratio      0.89    <= 0.9    1     pass  worst |torque| over the motor's limit against the arm's limit, inverse dynamics along every segment of the plan's bays: pin_arm_b j2, step 101 (bay 0, approach), 0.8900 against its limit 0.90; every arm gat
  module_arm    0.8700 <= 0.88 j1, step 4 (bay 0, move rail_take 0 retreat -> rail_set 0 approach), over 225 segments
  pin_arm_a     0.8899 <= 0.90 j2, step 444 (bay 2, retreat), over 465 segments
  pin_arm_b     0.8900 <= 0.90 j2, step 101 (bay 0, approach), over 318 segments
  bolt_arm      0.8879 <= 0.93 j2, step 462 (bay 2, retreat), over 117 segments
  module_arm_a  0.8697 <= 0.88 j2, step 79 (bay 0, move wait -> module_take 3 approach), over 201 segments
  pin_arm_c     0.8898 <= 0.90 j2, step 307 (bay 1, approach), over 90 segments
least_clearance_m: 0.0500
least_arm_to_arm_m: 0.0534
least_joint_margin_deg: 6.00
```
