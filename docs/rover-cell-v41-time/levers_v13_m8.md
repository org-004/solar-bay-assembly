# rover_cell_v13_m8: re-timed lever sizes on the critical path (s)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| pin arms waiting for another arm to pass (230: timed motion) | 45.50 | 39.00 | 40.50 | 41.67 |
|   of which pin_arm_a for module_arm_a (passing) | 0.00 | 5.75 | 5.25 | 3.67 |
|   of which pin_arm_a for pin_arm_b (passing) | 12.25 | 5.00 | 7.00 | 8.08 |
|   of which pin_arm_a for pin_arm_c (passing) | 3.50 | 3.50 | 3.50 | 3.50 |
|   of which pin_arm_b for pin_arm_a (passing) | 3.00 | 3.00 | 3.00 | 3.00 |
|   of which pin_arm_c for bolt_arm (passing) | 26.75 | 21.75 | 21.75 | 23.42 |
| pin_arm_c's magazine take and its wait in stage 1 | 33.68 | 28.68 | 28.68 | 30.34 |
| pin moves slower than the time model | 31.94 | 31.94 | 31.94 | 31.94 |
| module_arm_a: every piece on the path (a setter taking no time) | 59.26 | 58.36 | 55.59 | 57.74 |
| module_arm_a: its moves on the path | 35.64 | 34.70 | 31.79 | 34.04 |
| module_arm_a: s saved, its moves on the path at the KR 210's datasheet speed | 8.68 | 9.00 | 8.52 | 8.74 |
| module_arm_a: s saved, its moves on the path at a gantry's 2.5 s + settle | 16.36 | 15.43 | 13.18 | 14.99 |
| pin arm back to wait at a stage's end (222: ways_when_clear) | 8.13 | 8.13 | 8.13 | 8.13 |
| module 0's set without the magazine wait (next: bolt rails 0, 1) | 0.84 | 0.84 | 0.84 | 0.84 |
