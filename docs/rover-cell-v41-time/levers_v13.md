# rover_cell_v13: re-timed lever sizes on the critical path (s)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| pin arms waiting for another arm to pass (230: timed motion) | 85.00 | 84.25 | 82.25 | 83.83 |
|   of which pin_arm_a for module_arm_a (passing) | 0.75 | 7.00 | 6.50 | 4.75 |
|   of which pin_arm_a for pin_arm_b (passing) | 13.25 | 9.50 | 10.25 | 11.00 |
|   of which pin_arm_c for bolt_arm (passing) | 26.75 | 21.75 | 21.75 | 23.42 |
|   of which pin_arm_c for pin_arm_b (passing) | 44.25 | 46.00 | 43.75 | 44.67 |
| pin_arm_c's magazine take and its wait in stage 1 | 33.68 | 28.68 | 28.68 | 30.34 |
| pin moves slower than the time model | 27.89 | 27.89 | 27.89 | 27.89 |
| module_arm_a: every piece on the path (a setter taking no time) | 40.17 | 40.19 | 38.43 | 39.60 |
| module_arm_a: its moves on the path | 23.51 | 23.50 | 21.64 | 22.88 |
| module_arm_a: s saved, its moves on the path at the KR 210's datasheet speed | 5.09 | 6.08 | 5.96 | 5.71 |
| module_arm_a: s saved, its moves on the path at a gantry's 2.5 s + settle | 10.11 | 9.82 | 8.93 | 9.62 |
| pin arm back to wait at a stage's end (222: ways_when_clear) | 9.81 | 9.81 | 9.81 | 9.81 |
| pin_arm_c on stage 3's path (all its pieces) | 78.14 | 79.89 | 77.64 | 78.55 |
| module 0's set without the magazine wait (next: bolt rails 0, 1) | 0.84 | 0.84 | 0.84 | 0.84 |
