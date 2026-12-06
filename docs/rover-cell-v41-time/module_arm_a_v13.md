# rover_cell_v13, module_arm_a, bay 0: seconds by kind (tube in to bay out's start)

| kind | segments | plan s | torque-limited (scale < 1) | old armature, limit 0.87 | pre-227 arm.xml, limit 0.90 | datasheet speed (scale 1) |
|---|---:|---:|---:|---:|---:|---:|
| take | 27 | 29.14 | 9 | 29.14 | 29.14 | 29.14 |
| carry | 9 | 54.24 | 8 | 47.62 | 46.66 | 42.78 |
| set | 27 | 33.35 | 0 | 33.35 | 33.35 | 33.35 |
| return | 12 | 52.87 | 11 | 46.15 | 45.38 | 40.87 |
| wait | 10 | 245.52 | 0 | 245.52 | 245.52 | 245.52 |
| **all** | 85 | **415.11** | 28 | 401.77 | 400.04 | 391.65 |

Moves: 21, plan 100.806 s; old armature 87.469 s (-13.337); pre-227 85.737 s (-15.069); datasheet 77.341 s (-23.465).
Torque-limited segments by the joint that binds at the plan's timing: j1 15, j2 3, j6 1, leg 9 (legs: the planner's leg scale; their joint is in torque_moves' leg rows).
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
| 134 | return | take module 6 | 2.53 | 0.88 | j2 | 2.230 | 0.98 | 2.002 | 1.00 | 1.962 | 1.962 |
| 135 | carry | set module 6 | 6.31 | 0.74 | j1 | 6.011 | 0.85 | 5.233 | 0.87 | 5.113 | 4.448 |
| 146 | return | take module 7 | 5.64 | 0.69 | j1 | 5.344 | 0.80 | 4.609 | 0.81 | 4.552 | 3.687 |
| 147 | carry | set module 7 | 5.23 | 0.85 | j1 | 4.932 | 0.97 | 4.322 | 0.99 | 4.234 | 4.192 |
| 157 | return | take module 8 | 6.12 | 0.71 | j1 | 5.821 | 0.83 | 4.980 | 0.85 | 4.863 | 4.133 |
| 158 | carry | set module 8 | 5.49 | 1.00 | tr | 5.189 | 1.00 | 5.189 | 1.00 | 5.189 | 5.189 |
| 182 | return | back to wait | 2.53 | 1.00 | tr | 2.227 | 1.00 | 2.227 | 1.00 | 2.227 | 2.227 |
