# rover_cell_v13_m8, module_arm_a, bay 0: seconds by kind (tube in to bay out's start)

| kind | segments | plan s | torque-limited (scale < 1) | old armature, limit 0.87 | pre-227 arm.xml, limit 0.90 | datasheet speed (scale 1) |
|---|---:|---:|---:|---:|---:|---:|
| take | 24 | 25.90 | 8 | 25.90 | 25.90 | 25.90 |
| carry | 8 | 49.80 | 8 | 42.92 | 41.93 | 37.33 |
| set | 24 | 29.64 | 0 | 29.64 | 29.64 | 29.64 |
| return | 11 | 46.42 | 11 | 40.25 | 39.53 | 35.69 |
| wait | 9 | 229.56 | 0 | 229.56 | 229.56 | 229.56 |
| **all** | 76 | **381.33** | 27 | 368.27 | 366.57 | 358.12 |

Moves: 19, plan 90.527 s; old armature 77.472 s (-13.055); pre-227 75.763 s (-14.764); datasheet 67.317 s (-23.210).
Torque-limited segments by the joint that binds at the plan's timing: j1 15, j2 3, j6 1, leg 8 (legs: the planner's leg scale; their joint is in torque_moves' leg rows).
Legs (take and set approach/retreat) are at the plan's timing in every column.

| step | kind | what | span s | scale | binding joint | plan s | old arm. scale | old arm. s | pre-227 scale | pre-227 s | datasheet s |
|---:|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 18 | return | take module 0 | 3.19 | 0.80 | j1 | 2.889 | 0.93 | 2.485 | 0.96 | 2.407 | 2.311 |
| 19 | carry | set module 0 | 6.39 | 0.73 | j1 | 6.090 | 0.86 | 5.170 | 0.88 | 5.052 | 4.446 |
| 33 | return | take module 2 | 6.17 | 0.71 | j1 | 5.868 | 0.84 | 4.960 | 0.85 | 4.902 | 4.166 |
| 34 | carry | set module 2 | 6.01 | 0.76 | j6 | 5.714 | 0.94 | 4.620 | 0.96 | 4.524 | 4.343 |
| 48 | return | take module 1 | 5.60 | 0.74 | j1 | 5.302 | 0.89 | 4.409 | 0.90 | 4.360 | 3.924 |
| 49 | carry | set module 1 | 4.70 | 0.71 | j1 | 4.399 | 0.84 | 3.718 | 0.86 | 3.632 | 3.123 |
| 67 | return | back to wait | 2.86 | 0.76 | j1 | 2.559 | 0.87 | 2.236 | 0.89 | 2.185 | 1.945 |
| 79 | return | take module 3 | 2.48 | 0.89 | j2 | 2.176 | 0.99 | 1.956 | 1.00 | 1.936 | 1.936 |
| 80 | carry | set module 3 | 5.81 | 0.75 | j1 | 5.505 | 0.90 | 4.588 | 0.92 | 4.488 | 4.129 |
| 93 | return | take module 5 | 7.35 | 0.73 | j1 | 7.047 | 0.86 | 5.982 | 0.88 | 5.846 | 5.144 |
| 94 | carry | set module 5 | 7.14 | 0.79 | j1 | 6.839 | 0.90 | 6.003 | 0.92 | 5.873 | 5.403 |
| 107 | return | take module 4 | 6.40 | 0.71 | j1 | 6.097 | 0.84 | 5.154 | 0.86 | 5.034 | 4.329 |
| 108 | carry | set module 4 | 7.16 | 0.70 | j1 | 6.860 | 0.79 | 6.078 | 0.82 | 5.856 | 4.802 |
| 125 | return | back to wait | 2.01 | 0.88 | j2 | 1.707 | 0.97 | 1.548 | 1.00 | 1.502 | 1.502 |
| 131 | return | take module 6 | 3.00 | 0.80 | j2 | 2.702 | 0.90 | 2.401 | 0.93 | 2.324 | 2.161 |
| 132 | carry | set module 6 | 6.54 | 0.70 | j1 | 6.238 | 0.82 | 5.325 | 0.84 | 5.199 | 4.367 |
| 143 | return | take module 7 | 5.37 | 0.69 | j1 | 5.070 | 0.81 | 4.319 | 0.82 | 4.267 | 3.499 |
| 144 | carry | set module 7 | 6.06 | 0.75 | j1 | 5.759 | 0.86 | 5.022 | 0.88 | 4.908 | 4.319 |
| 165 | return | back to wait | 2.01 | 0.86 | j1 | 1.706 | 0.98 | 1.498 | 1.00 | 1.468 | 1.468 |
