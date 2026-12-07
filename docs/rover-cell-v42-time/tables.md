## R1: from the floor to the plan (s; account_v14*.md, `total` columns)

| term | source | 9, bay 0 | 9, cycle_s | 8, bay 0 | 8, cycle_s |
|---|---|---:|---:|---:|---:|
| first in + last out (tube_in, clamp; bay_out) | parameter file `exchange` | 11.83 |  | 11.83 |  |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | 15.24 | 15.24 | 15.24 | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 146.86 | 146.86 | 137.48 | 137.48 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | -10.29 | -10.29 | -6.82 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | -20.22 | -20.61 | 7.52 | -0.76 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 75.10 | 75.10 | 66.10 | 66.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 33.34 | 33.34 | 30.10 | 30.10 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 42.17 | 42.17 | 37.77 | 37.77 |
| pin moves against the time model (TOPP with the track lifted - model_s) | plan Segment.model_s; track_time free_s | 0.43 | 0.43 | 4.18 | 4.18 |
| track-limited seconds of every arm's moves on the path (planned - TOPP with the track's acceleration, speed and force lifted) | track_time.cc (ToppTime twice) | 17.94 | 17.93 | 17.15 | 17.98 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 86.25 | 81.08 | 45.00 | 41.42 |
| stage span (sum of the terms above) | plan events | 371.58 | 366.01 | 335.00 | 330.06 |
| transfers beyond the least | plan events | -0.00 | -0.00 | -0.00 | -0.00 |
| **one_bay_s** | sum of the rows | **398.65** |  | **362.08** |  |
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` |  | 9.56 |  | 9.56 |
| **cycle_s** | sum of the rows |  | **390.81** |  | **354.86** |
| bolt_arm (strap bolts) on the path | plan path |  |  |  | 2.63 |

## R2: each stage of bay 0, held where, and the pin side's floors

### rover_cell_v14, bay 0 (s from the stage's opening; floors as set, proven)

| stage | plan span | last set ends | floor at the plan's split (234) | floor, best split (234) | 242: pin_arm_c locates too | 251 V0, --exclude | 251 V1, --exclude | re-time: no passing waits | re-time: V1, plan's arms | re-time: 242's C + V1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 139.39 | 87.97 | 125.60 | 123.48 | 119.64 | 117.71 | 113.21 | 138.72 | 139.39 | 138.72 |
| 2 | 113.07 | 61.90 | 98.12 | 96.19 | 92.66 | 91.26 | 86.26 | 106.57 | 113.07 | 110.35 |
| 3 | 119.12 | 48.36 | 102.04 | 93.28 | 84.41 | 82.26 | 77.24 | 111.50 | 119.12 | blocked |

### rover_cell_v14_m8, bay 0 (s from the stage's opening; floors as set, proven)

| stage | plan span | last set ends | floor at the plan's split (234) | floor, best split (234) | 242: pin_arm_c locates too | 251 V0, --exclude | 251 V1, --exclude | re-time: no passing waits | re-time: V1, plan's arms | re-time: 242's C + V1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 138.28 | 88.13 | 124.82 | 123.23 | 119.58 | 117.87 | 112.87 | 132.25 | 138.28 | 135.00 |
| 2 | 112.96 | 61.97 | 98.19 | 96.26 | 92.73 | 91.33 | 86.33 | 110.49 | 112.96 | 110.49 |
| 3 | 83.76 | 32.30 | 68.56 | 66.55 | 62.50 | 62.22 | 57.22 | 77.01 | 83.76 | blocked |

### rover_cell_v14, bay 0: the sets not held by the rails and bolts (re-time, s)

| stage | sets: module (binder, s beyond its take) | plan span | first set not held | later sets not held by bolts | both | every set at the opening |
|---|---|---:|---:|---:|---:|---:|
| 1 | 0 (magazine, 27.77), 2 (bolt rail 3, 15.06), 1 (take, 0.00) | 139.39 | 138.72 | 139.39 | 124.69 | 103.60 |
| 2 | 3 (take, 0.00), 5 (bolt rail 6, 12.63), 4 (take, 0.00) | 113.07 | 113.07 | 113.07 | 113.07 | 99.27 |
| 3 | 6 (take, 0.00), 7 (bolt rail 8, 2.08), 8 (take, 0.00) | 119.12 | 119.12 | 119.12 | 119.12 | 105.25 |

### rover_cell_v14_m8, bay 0: the sets not held by the rails and bolts (re-time, s)

| stage | sets: module (binder, s beyond its take) | plan span | first set not held | later sets not held by bolts | both | every set at the opening |
|---|---|---:|---:|---:|---:|---:|
| 1 | 0 (magazine, 27.77), 2 (bolt rail 3, 14.47), 1 (take, 0.75) | 138.28 | 135.00 | 138.28 | 122.40 | 102.50 |
| 2 | 3 (take, 0.00), 5 (bolt rail 6, 12.70), 4 (take, 0.00) | 112.96 | 112.96 | 112.96 | 112.96 | 99.16 |
| 3 | 6 (take, 0.00), 7 (take, 2.00) | 83.76 | 83.76 | 83.76 | 83.76 | 67.50 |

### R3's re-plans (three bays, seed 1; s off the committed plan)

| lever | cycle_s at 9 (Δ) | cycle_s at 8 (Δ) | mix s a module (Δ) | one_bay_s 9 / 8 | complete |
|---|---:|---:|---:|---:|---|
| fme | 386.95 (-3.86) | 352.71 (-2.15) | 43.51 (-0.35) | 393.85 / 359.92 | yes |
| sar | 379.97 (-10.84) | 347.39 (-7.47) | 42.79 (-1.08) | 387.65 / 355.33 | yes |
| seed2 | 390.09 (-0.72) | | | 399.16 | True |
| topp_path | 389.38 (-1.43) | 353.32 (-1.54) | 43.69 (-0.17) | 397.36 / 360.33 | yes |
