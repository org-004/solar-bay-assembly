# rover_cell_v14: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 171.657 s; plan one_bay_s 398.65 s, cycle_s 390.81 s

## Bay 0 (one_bay_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| first in + last out (tube_in, clamp; bay_out) | parameter file `exchange` | | | | 11.83 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 49.66 | 146.86 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 7.81 | -14.48 | -13.55 | -20.22 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 12.55 | 75.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 8.91 | 13.98 | 10.45 | 33.34 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.62 | 15.46 | 12.09 | 42.17 |
| pin moves against the time model (TOPP with the track lifted - model_s) | plan Segment.model_s; track_time free_s | 3.89 | -1.97 | -1.48 | 0.43 |
| track-limited seconds of every arm's moves on the path (planned - TOPP with the track's acceleration, speed and force lifted) | track_time.cc (ToppTime twice) | 4.15 | 8.38 | 5.41 | 17.94 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 35.75 | 6.50 | 44.00 | 86.25 |
| stage span (sum of the terms above) | plan events | 139.39 | 113.07 | 119.12 | 371.58 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **398.65** |

one_bay_s: plan 398.6540, terms 398.6520, difference -0.0020 s

floor of one bay: first in + last out + transfers + sum of w_s = 173.934 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 49.66 | 146.86 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 7.83 | -14.58 | -13.86 | -20.61 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 12.55 | 75.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 8.91 | 13.98 | 10.45 | 33.34 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.62 | 15.46 | 12.09 | 42.17 |
| pin moves against the time model (TOPP with the track lifted - model_s) | plan Segment.model_s; track_time free_s | 3.89 | -1.97 | -1.48 | 0.43 |
| track-limited seconds of every arm's moves on the path (planned - TOPP with the track's acceleration, speed and force lifted) | track_time.cc (ToppTime twice) | 4.16 | 8.26 | 5.51 | 17.93 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 32.25 | 5.08 | 43.75 | 81.08 |
| stage span (sum of the terms above) | plan events | 135.92 | 111.44 | 118.66 | 366.01 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **390.81** |

cycle_s: plan 390.8073, terms 390.8058, difference -0.0016 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 139.39 | 113.07 | 119.12 |
| 1 | 134.23 | 110.47 | 118.88 |
| 2 | 134.13 | 110.77 | 117.97 |
| floor w_s | 47.55 | 49.66 | 49.66 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| pin arm waiting for another arm to pass | 86.25 | 78.25 | 78.75 | 81.08 |
| pin moves against the time model (track lifted) | 0.43 | 0.43 | 0.43 | 0.43 |
| track-limited seconds, every arm's moves | 17.94 | 17.79 | 18.04 | 17.93 |
| legs on the path above the leg law at full speed (d x (1 - scale)) | 7.76 | 7.83 | 7.92 | 7.84 |
| module_arm_a moves on the path | 18.47 | 18.44 | 17.13 | 18.01 |
| module take on the path (module_arm_a) | 10.99 | 10.94 | 10.32 | 10.75 |
| first module take of stages 2 and 3 on the path | 10.99 | 10.94 | 10.32 | 10.75 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 1.95 | 1.95 | 1.95 | 1.95 |

## Bay 0: who holds each stage's critical path (s)

| side | arm | kind | stage 1 | stage 2 | stage 3 | bay 0 |
|---|---|---|---:|---:|---:|---:|
| module side (module_arm_a) | module_arm_a | moves and legs | 5.09 | 8.49 | 8.55 | 22.13 |
| module side (module_arm_a) | module_arm_a | work | 3.00 | 5.00 | 5.00 | 13.00 |
| pin side | pin_arm_a | moves and legs | 25.31 | 35.09 | 11.70 | 72.10 |
| pin side | pin_arm_a | waits on module_arm_a (passing) | 0.00 | 6.50 | 1.25 | 7.75 |
| pin side | pin_arm_a | waits on pin_arm_b (passing) | 10.75 | 0.00 | 0.00 | 10.75 |
| pin side | pin_arm_a | work | 52.00 | 58.00 | 20.00 | 130.00 |
| pin side | pin_arm_b | moves and legs | 6.53 | 0.00 | 0.00 | 6.53 |
| pin side | pin_arm_b | work | 3.00 | 0.00 | 0.00 | 3.00 |
| pin side | pin_arm_c | moves and legs | 4.71 | 0.00 | 14.87 | 19.58 |
| pin side | pin_arm_c | waits on bolt_arm (passing) | 25.00 | 0.00 | 0.00 | 25.00 |
| pin side | pin_arm_c | waits on pin_arm_b (passing) | 0.00 | 0.00 | 42.75 | 42.75 |
| pin side | pin_arm_c | work | 4.00 | 0.00 | 15.00 | 19.00 |
| **module side (module_arm_a)** | | all | 8.09 | 13.49 | 13.55 | 35.13 |
| **pin side** | | all | 131.30 | 99.59 | 105.57 | 336.45 |
| **stage span** | | | 139.39 | 113.07 | 119.12 | 371.58 |

## Bay 0: each stage's critical path (arm: what, from - to, s from the stage's opening)

### Stage 1: 8.42 -> 147.81 (139.39 s)

-    0.00 -   25.00 ( 25.00) pin_arm_c: wait on bolt_arm (passing) at its wait pose (pin_arm_c_arm_link_3_collision to bolt_arm_arm_link_1_collision)
-   25.00 -   31.84 (  6.84) pin_arm_c: take a pin magazine
-   31.84 -   33.71 (  1.87) pin_arm_c: swage 1/3
-   33.71 -   41.80 (  8.09) module_arm_a: set module 0
-   41.80 -   47.72 (  5.93) pin_arm_a: locate 0/0
-   47.72 -   50.10 (  2.38) pin_arm_a: pin 0/0
-   50.10 -   55.22 (  5.12) pin_arm_a: locate 0/2
-   55.22 -   57.59 (  2.37) pin_arm_a: pin 0/2
-   57.59 -   62.28 (  4.69) pin_arm_a: locate 0/3
-   62.28 -   64.67 (  2.40) pin_arm_a: pin 0/3
-   64.67 -   69.21 (  4.53) pin_arm_a: locate 0/1
-   69.21 -   71.21 (  2.00) pin_arm_a: pin 0/1
-   71.21 -   74.62 (  3.41) pin_arm_a: swage 0/1
-   74.62 -   79.53 (  4.92) pin_arm_a: swage 0/3
-   79.53 -   84.54 (  5.01) pin_arm_a: swage 0/2
-   84.54 -   90.48 (  5.93) pin_arm_a: swage 0/0
-   90.48 -   95.71 (  5.23) pin_arm_a: locate 1/0
-   95.71 -   98.07 (  2.36) pin_arm_a: pin 1/0
-   98.07 -  108.82 ( 10.75) pin_arm_a: wait on pin_arm_b (passing) at retreat of pin 1/0 (pin_arm_a_arm_link_5_collision to pin_arm_b_arm_link_3_collision)
-  108.82 -  113.48 (  4.66) pin_arm_a: locate 1/2
-  113.48 -  115.89 (  2.41) pin_arm_a: pin 1/2
-  115.89 -  120.65 (  4.76) pin_arm_a: locate 1/3
-  120.65 -  123.12 (  2.47) pin_arm_a: pin 1/3
-  123.12 -  127.86 (  4.74) pin_arm_a: locate 1/1
-  127.86 -  129.86 (  2.00) pin_arm_a: pin 1/1
-  129.86 -  139.39 (  9.53) pin_arm_b: swage 1/2

### Stage 2: 155.43 -> 268.50 (113.07 s)

-    0.00 -    5.42 (  5.42) module_arm_a: take module 3
-    5.42 -   13.49 (  8.06) module_arm_a: set module 3
-   13.49 -   20.16 (  6.67) pin_arm_a: locate 3/0
-   20.16 -   22.57 (  2.42) pin_arm_a: pin 3/0
-   22.57 -   28.73 (  6.16) pin_arm_a: locate 3/2
-   28.73 -   31.14 (  2.41) pin_arm_a: pin 3/2
-   31.14 -   36.58 (  5.44) pin_arm_a: locate 3/3
-   36.58 -   38.99 (  2.42) pin_arm_a: pin 3/3
-   38.99 -   43.35 (  4.36) pin_arm_a: locate 3/1
-   43.35 -   45.35 (  2.00) pin_arm_a: pin 3/1
-   45.35 -   48.77 (  3.41) pin_arm_a: swage 3/1
-   48.77 -   53.54 (  4.78) pin_arm_a: swage 3/3
-   53.54 -   60.04 (  6.50) pin_arm_a: wait on module_arm_a (passing) at retreat of swage 3/3 (pin_arm_a_tool_pin_tool_nose to module_arm_a_held_module_flange_long_a)
-   60.04 -   65.38 (  5.34) pin_arm_a: swage 3/2
-   65.38 -   72.06 (  6.68) pin_arm_a: swage 3/0
-   72.06 -   78.46 (  6.40) pin_arm_a: locate 4/0
-   78.46 -   80.87 (  2.41) pin_arm_a: pin 4/0
-   80.87 -   86.04 (  5.17) pin_arm_a: locate 4/2
-   86.04 -   88.54 (  2.50) pin_arm_a: pin 4/2
-   88.54 -   93.77 (  5.22) pin_arm_a: locate 4/3
-   93.77 -   96.24 (  2.47) pin_arm_a: pin 4/3
-   96.24 -  101.42 (  5.18) pin_arm_a: locate 4/1
-  101.42 -  103.42 (  2.00) pin_arm_a: pin 4/1
-  103.42 -  106.86 (  3.44) pin_arm_a: swage 4/1
-  106.86 -  112.33 (  5.47) pin_arm_a: swage 4/0
-  112.33 -  113.07 (  0.74) pin_arm_a: back to wait

### Stage 3: 276.12 -> 395.24 (119.12 s)

-    0.00 -    5.57 (  5.57) module_arm_a: take module 6
-    5.57 -   13.55 (  7.98) module_arm_a: set module 6
-   13.55 -   18.48 (  4.93) pin_arm_a: locate 6/0
-   18.48 -   20.89 (  2.41) pin_arm_a: pin 6/0
-   20.89 -   26.11 (  5.22) pin_arm_a: locate 6/2
-   26.11 -   28.55 (  2.44) pin_arm_a: pin 6/2
-   28.55 -   29.80 (  1.25) pin_arm_a: wait on module_arm_a (passing) at retreat of pin 6/2 (pin_arm_a_tool_pin_tool_nose to module_arm_a_held_module_frame_long_a)
-   29.80 -   34.69 (  4.89) pin_arm_a: locate 6/3
-   34.69 -   37.13 (  2.44) pin_arm_a: pin 6/3
-   37.13 -   44.08 (  6.94) pin_arm_a: locate 6/1
-   44.08 -   46.50 (  2.42) pin_arm_a: pin 6/1
-   46.50 -   53.15 (  6.65) pin_arm_c: swage 6/1
-   53.15 -   67.90 ( 14.75) pin_arm_c: wait on pin_arm_b (passing) at retreat of swage 6/1 (pin_arm_c_arm_link_5_collision to pin_arm_b_arm_link_5_collision)
-   67.90 -   73.60 (  5.70) pin_arm_c: swage 6/3
-   73.60 -  101.60 ( 28.00) pin_arm_c: wait on pin_arm_b (passing) at retreat of swage 6/3 (pin_arm_c_arm_link_5_collision to pin_arm_b_arm_link_5_collision)
-  101.60 -  107.13 (  5.53) pin_arm_c: swage 7/3
-  107.13 -  112.25 (  5.12) pin_arm_c: swage 8/1
-  112.25 -  117.91 (  5.66) pin_arm_c: swage 8/3
-  117.91 -  119.12 (  1.21) pin_arm_c: back to wait

