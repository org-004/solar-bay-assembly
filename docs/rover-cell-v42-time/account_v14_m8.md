# rover_cell_v14_m8: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 162.277 s; plan one_bay_s 362.08 s, cycle_s 354.86 s

## Bay 0 (one_bay_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| first in + last out (tube_in, clamp; bay_out) | parameter file `exchange` | | | | 11.83 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 40.27 | 137.48 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 7.81 | -14.48 | 14.19 | 7.52 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 3.55 | 66.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 8.84 | 13.98 | 7.28 | 30.10 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.75 | 15.46 | 7.55 | 37.77 |
| pin moves against the time model (TOPP with the track lifted - model_s) | plan Segment.model_s; track_time free_s | 5.49 | -2.09 | 0.78 | 4.18 |
| track-limited seconds of every arm's moves on the path (planned - TOPP with the track's acceleration, speed and force lifted) | track_time.cc (ToppTime twice) | 5.37 | 8.39 | 3.39 | 17.15 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 31.75 | 6.50 | 6.75 | 45.00 |
| stage span (sum of the terms above) | plan events | 138.28 | 112.96 | 83.76 | 335.00 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **362.08** |

one_bay_s: plan 362.0786, terms 362.0776, difference -0.0010 s

floor of one bay: first in + last out + transfers + sum of w_s = 164.554 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 40.27 | 137.48 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 3.47 | -6.82 |
| bolt_arm (strap bolts) on the path | plan path | 0.00 | 0.00 | 2.63 | 2.63 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 7.44 | -14.56 | 6.36 | -0.76 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 3.55 | 66.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 8.84 | 13.98 | 7.28 | 30.10 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.75 | 15.46 | 7.55 | 37.77 |
| pin moves against the time model (TOPP with the track lifted - model_s) | plan Segment.model_s; track_time free_s | 5.49 | -2.09 | 0.78 | 4.18 |
| track-limited seconds of every arm's moves on the path (planned - TOPP with the track's acceleration, speed and force lifted) | track_time.cc (ToppTime twice) | 5.25 | 8.19 | 4.54 | 17.98 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 28.83 | 5.67 | 6.92 | 41.42 |
| stage span (sum of the terms above) | plan events | 134.86 | 111.85 | 83.34 | 330.06 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **354.86** |

cycle_s: plan 354.8581, terms 354.8576, difference -0.0006 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 138.28 | 112.96 | 83.76 |
| 1 | 133.22 | 111.58 | 83.82 |
| 2 | 133.09 | 111.02 | 82.45 |
| floor w_s | 47.55 | 49.66 | 40.27 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| pin arm waiting for another arm to pass | 45.00 | 39.75 | 39.50 | 41.42 |
| pin moves against the time model (track lifted) | 4.18 | 4.18 | 4.18 | 4.18 |
| track-limited seconds, every arm's moves | 17.15 | 16.66 | 20.12 | 17.98 |
| legs on the path above the leg law at full speed (d x (1 - scale)) | 7.32 | 7.39 | 6.94 | 7.21 |
| module_arm_a moves on the path | 27.93 | 26.52 | 14.29 | 22.91 |
| module take on the path (module_arm_a) | 18.64 | 18.69 | 5.42 | 14.25 |
| first module take of stages 2 and 3 on the path | 11.10 | 11.01 | 5.42 | 9.18 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 0.74 | 0.74 | 0.74 | 0.74 |
| first rail take of a stage on the path (module_arm) | 0.00 | 0.00 | 5.81 | 1.94 |
| strap bolt on the path (the set waits for its rails' bolts) | 0.00 | 0.00 | 8.68 | 2.89 |

## Bay 0: who holds each stage's critical path (s)

| side | arm | kind | stage 1 | stage 2 | stage 3 | bay 0 |
|---|---|---|---:|---:|---:|---:|
| module side (module_arm_a) | module_arm_a | moves and legs | 5.09 | 8.49 | 19.98 | 33.55 |
| module side (module_arm_a) | module_arm_a | waits on pin_arm_a (passing) | 0.00 | 0.00 | 2.00 | 2.00 |
| module side (module_arm_a) | module_arm_a | work | 3.00 | 5.00 | 10.00 | 18.00 |
| pin side | pin_arm_a | moves and legs | 28.74 | 34.98 | 6.40 | 70.12 |
| pin side | pin_arm_a | waits on module_arm_a (passing) | 0.00 | 6.50 | 0.00 | 6.50 |
| pin side | pin_arm_a | waits on pin_arm_b (passing) | 6.75 | 0.00 | 0.00 | 6.75 |
| pin side | pin_arm_a | waits on pin_arm_c (passing) | 0.00 | 0.00 | 3.50 | 3.50 |
| pin side | pin_arm_a | work | 52.00 | 58.00 | 6.00 | 116.00 |
| pin side | pin_arm_b | moves and legs | 5.99 | 0.00 | 12.63 | 18.63 |
| pin side | pin_arm_b | waits on pin_arm_a (passing) | 0.00 | 0.00 | 3.25 | 3.25 |
| pin side | pin_arm_b | work | 3.00 | 0.00 | 20.00 | 23.00 |
| pin side | pin_arm_c | moves and legs | 4.71 | 0.00 | 0.00 | 4.71 |
| pin side | pin_arm_c | waits on bolt_arm (passing) | 25.00 | 0.00 | 0.00 | 25.00 |
| pin side | pin_arm_c | work | 4.00 | 0.00 | 0.00 | 4.00 |
| **module side (module_arm_a)** | | all | 8.09 | 13.49 | 31.98 | 53.55 |
| **pin side** | | all | 130.19 | 99.48 | 51.78 | 281.45 |
| **stage span** | | | 138.28 | 112.96 | 83.76 | 335.01 |

## Bay 0: each stage's critical path (arm: what, from - to, s from the stage's opening)

### Stage 1: 8.42 -> 146.70 (138.28 s)

-    0.00 -   25.00 ( 25.00) pin_arm_c: wait on bolt_arm (passing) at its wait pose (pin_arm_c_arm_link_3_collision to bolt_arm_arm_link_1_collision)
-   25.00 -   31.84 (  6.84) pin_arm_c: take a pin magazine
-   31.84 -   33.71 (  1.87) pin_arm_c: swage 1/3
-   33.71 -   41.80 (  8.09) module_arm_a: set module 0
-   41.80 -   47.51 (  5.71) pin_arm_a: locate 0/0
-   47.51 -   49.88 (  2.38) pin_arm_a: pin 0/0
-   49.88 -   54.89 (  5.01) pin_arm_a: locate 0/2
-   54.89 -   57.26 (  2.37) pin_arm_a: pin 0/2
-   57.26 -   62.15 (  4.89) pin_arm_a: locate 0/3
-   62.15 -   64.55 (  2.40) pin_arm_a: pin 0/3
-   64.55 -   69.08 (  4.53) pin_arm_a: locate 0/1
-   69.08 -   71.08 (  2.00) pin_arm_a: pin 0/1
-   71.08 -   74.50 (  3.41) pin_arm_a: swage 0/1
-   74.50 -   79.41 (  4.92) pin_arm_a: swage 0/3
-   79.41 -   84.87 (  5.46) pin_arm_a: swage 0/2
-   84.87 -   90.29 (  5.42) pin_arm_a: swage 0/0
-   90.29 -   95.27 (  4.98) pin_arm_a: locate 1/0
-   95.27 -   97.63 (  2.36) pin_arm_a: pin 1/0
-   97.63 -  104.38 (  6.75) pin_arm_a: wait on pin_arm_b (passing) at retreat of pin 1/0 (pin_arm_a_arm_link_5_collision to pin_arm_b_arm_link_3_collision)
-  104.38 -  110.15 (  5.77) pin_arm_a: locate 1/2
-  110.15 -  112.57 (  2.41) pin_arm_a: pin 1/2
-  112.57 -  117.73 (  5.16) pin_arm_a: locate 1/3
-  117.73 -  120.17 (  2.44) pin_arm_a: pin 1/3
-  120.17 -  127.29 (  7.12) pin_arm_a: locate 1/1
-  127.29 -  129.29 (  2.00) pin_arm_a: pin 1/1
-  129.29 -  138.28 (  8.99) pin_arm_b: swage 1/2

### Stage 2: 154.32 -> 267.28 (112.96 s)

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
-   72.06 -   78.35 (  6.28) pin_arm_a: locate 4/0
-   78.35 -   80.76 (  2.41) pin_arm_a: pin 4/0
-   80.76 -   85.93 (  5.17) pin_arm_a: locate 4/2
-   85.93 -   88.43 (  2.50) pin_arm_a: pin 4/2
-   88.43 -   93.66 (  5.22) pin_arm_a: locate 4/3
-   93.66 -   96.13 (  2.47) pin_arm_a: pin 4/3
-   96.13 -  101.31 (  5.18) pin_arm_a: locate 4/1
-  101.31 -  103.31 (  2.00) pin_arm_a: pin 4/1
-  103.31 -  106.75 (  3.44) pin_arm_a: swage 4/1
-  106.75 -  112.22 (  5.47) pin_arm_a: swage 4/0
-  112.22 -  112.96 (  0.74) pin_arm_a: back to wait

### Stage 3: 274.90 -> 358.66 (83.76 s)

-    0.00 -    5.67 (  5.67) module_arm_a: take module 6
-    5.67 -   14.30 (  8.62) module_arm_a: set module 6
-   14.30 -   21.84 (  7.54) module_arm_a: take module 7
-   21.84 -   23.84 (  2.00) module_arm_a: wait on pin_arm_a (passing) at retreat of take module 7 (module_arm_a_held_module_flange_long_a to pin_arm_a_tool_pin_tool_nose)
-   23.84 -   31.98 (  8.14) module_arm_a: set module 7
-   31.98 -   35.23 (  3.25) pin_arm_b: wait on pin_arm_a (passing) at wait (pin_arm_b_tool_pin_tool_body to pin_arm_a_arm_link_3_collision)
-   35.23 -   42.27 (  7.04) pin_arm_b: locate 7/0
-   42.27 -   44.80 (  2.53) pin_arm_b: pin 7/0
-   44.80 -   50.81 (  6.01) pin_arm_b: locate 7/2
-   50.81 -   53.17 (  2.36) pin_arm_b: pin 7/2
-   53.17 -   58.49 (  5.32) pin_arm_b: locate 7/3
-   58.49 -   60.88 (  2.39) pin_arm_b: pin 7/3
-   60.88 -   65.38 (  4.51) pin_arm_b: locate 7/1
-   65.38 -   67.86 (  2.48) pin_arm_b: pin 7/1
-   67.86 -   71.36 (  3.50) pin_arm_a: wait on pin_arm_c (passing) at retreat of swage 6/0 (pin_arm_a_tool_pin_tool_body to pin_arm_c_arm_link_5_collision)
-   71.36 -   78.03 (  6.66) pin_arm_a: swage 7/1
-   78.03 -   83.76 (  5.73) pin_arm_a: swage 7/0

