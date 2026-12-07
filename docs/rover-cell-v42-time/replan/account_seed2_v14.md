# rover_cell_v14: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 171.657 s; plan one_bay_s 399.16 s, cycle_s 390.09 s

## Bay 0 (one_bay_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| first in + last out (tube_in, clamp; bay_out) | parameter file `exchange` | | | | 11.83 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 49.66 | 146.86 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 7.86 | -14.55 | -13.21 | -19.90 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 12.55 | 75.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 8.91 | 13.86 | 10.44 | 33.21 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.62 | 15.14 | 12.01 | 41.77 |
| pin moves against the time model (TOPP with the track lifted - model_s) | plan Segment.model_s; track_time free_s | 4.95 | -1.78 | -1.24 | 1.93 |
| track-limited seconds of every arm's moves on the path (planned - TOPP with the track's acceleration, speed and force lifted) | track_time.cc (ToppTime twice) | 4.26 | 8.05 | 6.35 | 18.66 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 36.00 | 5.50 | 43.25 | 84.75 |
| stage span (sum of the terms above) | plan events | 140.85 | 111.42 | 119.81 | 372.08 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **399.16** |

one_bay_s: plan 399.1580, terms 399.1560, difference -0.0020 s

floor of one bay: first in + last out + transfers + sum of w_s = 173.934 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 49.66 | 146.86 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 7.50 | -13.76 | -13.75 | -20.02 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 12.55 | 75.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 8.91 | 13.86 | 10.44 | 33.21 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.62 | 15.14 | 12.01 | 41.77 |
| pin moves against the time model (TOPP with the track lifted - model_s) | plan Segment.model_s; track_time free_s | 4.95 | -1.78 | -1.24 | 1.93 |
| track-limited seconds of every arm's moves on the path (planned - TOPP with the track's acceleration, speed and force lifted) | track_time.cc (ToppTime twice) | 4.28 | 7.89 | 6.32 | 18.49 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 32.42 | 3.00 | 42.83 | 78.25 |
| stage span (sum of the terms above) | plan events | 136.93 | 109.55 | 118.82 | 365.29 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **390.09** |

cycle_s: plan 390.0899, terms 390.0884, difference -0.0016 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 140.85 | 111.42 | 119.81 |
| 1 | 135.20 | 108.77 | 118.35 |
| 2 | 134.73 | 108.45 | 118.30 |
| floor w_s | 47.55 | 49.66 | 49.66 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| pin arm waiting for another arm to pass | 84.75 | 75.50 | 74.50 | 78.25 |
| pin moves against the time model (track lifted) | 1.93 | 1.93 | 1.93 | 1.93 |
| track-limited seconds, every arm's moves | 18.66 | 18.90 | 17.91 | 18.49 |
| legs on the path above the leg law at full speed (d x (1 - scale)) | 7.76 | 7.83 | 7.92 | 7.84 |
| module_arm_a moves on the path | 18.74 | 18.19 | 18.25 | 18.39 |
| module take on the path (module_arm_a) | 11.04 | 10.60 | 10.32 | 10.65 |
| first module take of stages 2 and 3 on the path | 11.04 | 10.60 | 10.32 | 10.65 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 1.15 | 1.15 | 1.15 | 1.15 |

## Bay 0: who holds each stage's critical path (s)

| side | arm | kind | stage 1 | stage 2 | stage 3 | bay 0 |
|---|---|---|---:|---:|---:|---:|
| module side (module_arm_a) | module_arm_a | moves and legs | 5.04 | 8.25 | 9.10 | 22.39 |
| module side (module_arm_a) | module_arm_a | work | 3.00 | 5.00 | 5.00 | 13.00 |
| pin side | pin_arm_a | moves and legs | 26.63 | 34.67 | 12.63 | 73.93 |
| pin side | pin_arm_a | waits on module_arm_a (passing) | 0.00 | 5.50 | 1.00 | 6.50 |
| pin side | pin_arm_a | waits on pin_arm_b (passing) | 11.00 | 0.00 | 0.00 | 11.00 |
| pin side | pin_arm_a | work | 52.00 | 58.00 | 20.00 | 130.00 |
| pin side | pin_arm_b | moves and legs | 6.58 | 0.00 | 0.00 | 6.58 |
| pin side | pin_arm_b | work | 3.00 | 0.00 | 0.00 | 3.00 |
| pin side | pin_arm_c | moves and legs | 4.59 | 0.00 | 14.83 | 19.43 |
| pin side | pin_arm_c | waits on bolt_arm (passing) | 25.00 | 0.00 | 0.00 | 25.00 |
| pin side | pin_arm_c | waits on pin_arm_b (passing) | 0.00 | 0.00 | 42.25 | 42.25 |
| pin side | pin_arm_c | work | 4.00 | 0.00 | 15.00 | 19.00 |
| **module side (module_arm_a)** | | all | 8.04 | 13.25 | 14.10 | 35.39 |
| **pin side** | | all | 132.81 | 98.17 | 105.71 | 336.69 |
| **stage span** | | | 140.85 | 111.42 | 119.81 | 372.08 |

## Bay 0: each stage's critical path (arm: what, from - to, s from the stage's opening)

### Stage 1: 8.42 -> 149.27 (140.85 s)

-    0.00 -   25.00 ( 25.00) pin_arm_c: wait on bolt_arm (passing) at its wait pose (pin_arm_c_arm_link_3_collision to bolt_arm_arm_link_1_collision)
-   25.00 -   31.74 (  6.74) pin_arm_c: take a pin magazine
-   31.74 -   33.59 (  1.85) pin_arm_c: swage 1/3
-   33.59 -   41.64 (  8.04) module_arm_a: set module 0
-   41.64 -   47.96 (  6.33) pin_arm_a: locate 0/0
-   47.96 -   50.34 (  2.38) pin_arm_a: pin 0/0
-   50.34 -   55.46 (  5.12) pin_arm_a: locate 0/2
-   55.46 -   57.82 (  2.37) pin_arm_a: pin 0/2
-   57.82 -   62.68 (  4.85) pin_arm_a: locate 0/3
-   62.68 -   65.07 (  2.40) pin_arm_a: pin 0/3
-   65.07 -   69.60 (  4.53) pin_arm_a: locate 0/1
-   69.60 -   71.60 (  2.00) pin_arm_a: pin 0/1
-   71.60 -   75.02 (  3.41) pin_arm_a: swage 0/1
-   75.02 -   79.93 (  4.92) pin_arm_a: swage 0/3
-   79.93 -   85.17 (  5.24) pin_arm_a: swage 0/2
-   85.17 -   91.17 (  6.00) pin_arm_a: swage 0/0
-   91.17 -   96.47 (  5.30) pin_arm_a: locate 1/0
-   96.47 -   98.83 (  2.36) pin_arm_a: pin 1/0
-   98.83 -  109.83 ( 11.00) pin_arm_a: wait on pin_arm_b (passing) at retreat of pin 1/0 (pin_arm_a_arm_link_5_collision to pin_arm_b_arm_link_5_collision)
-  109.83 -  114.49 (  4.66) pin_arm_a: locate 1/2
-  114.49 -  116.91 (  2.41) pin_arm_a: pin 1/2
-  116.91 -  122.06 (  5.15) pin_arm_a: locate 1/3
-  122.06 -  124.53 (  2.47) pin_arm_a: pin 1/3
-  124.53 -  129.27 (  4.74) pin_arm_a: locate 1/1
-  129.27 -  131.27 (  2.00) pin_arm_a: pin 1/1
-  131.27 -  140.85 (  9.58) pin_arm_b: swage 1/2

### Stage 2: 156.89 -> 268.31 (111.42 s)

-    0.00 -    5.47 (  5.47) module_arm_a: take module 3
-    5.47 -   13.25 (  7.78) module_arm_a: set module 3
-   13.25 -   20.01 (  6.75) pin_arm_a: locate 3/0
-   20.01 -   22.42 (  2.42) pin_arm_a: pin 3/0
-   22.42 -   28.68 (  6.26) pin_arm_a: locate 3/2
-   28.68 -   31.09 (  2.41) pin_arm_a: pin 3/2
-   31.09 -   36.49 (  5.40) pin_arm_a: locate 3/3
-   36.49 -   38.90 (  2.42) pin_arm_a: pin 3/3
-   38.90 -   43.26 (  4.36) pin_arm_a: locate 3/1
-   43.26 -   45.26 (  2.00) pin_arm_a: pin 3/1
-   45.26 -   48.68 (  3.41) pin_arm_a: swage 3/1
-   48.68 -   53.45 (  4.78) pin_arm_a: swage 3/3
-   53.45 -   58.95 (  5.50) pin_arm_a: wait on module_arm_a (passing) at retreat of swage 3/3 (pin_arm_a_tool_pin_tool_nose to module_arm_a_held_module_flange_long_a)
-   58.95 -   64.94 (  5.99) pin_arm_a: swage 3/2
-   64.94 -   71.60 (  6.66) pin_arm_a: swage 3/0
-   71.60 -   77.84 (  6.24) pin_arm_a: locate 4/0
-   77.84 -   80.25 (  2.41) pin_arm_a: pin 4/0
-   80.25 -   85.42 (  5.17) pin_arm_a: locate 4/2
-   85.42 -   87.92 (  2.50) pin_arm_a: pin 4/2
-   87.92 -   93.01 (  5.08) pin_arm_a: locate 4/3
-   93.01 -   95.48 (  2.47) pin_arm_a: pin 4/3
-   95.48 -  100.66 (  5.18) pin_arm_a: locate 4/1
-  100.66 -  102.66 (  2.00) pin_arm_a: pin 4/1
-  102.66 -  106.10 (  3.44) pin_arm_a: swage 4/1
-  106.10 -  111.34 (  5.24) pin_arm_a: swage 4/0
-  111.34 -  111.42 (  0.08) pin_arm_a: back to wait

### Stage 3: 275.93 -> 395.74 (119.81 s)

-    0.00 -    5.57 (  5.57) module_arm_a: take module 6
-    5.57 -   14.10 (  8.53) module_arm_a: set module 6
-   14.10 -   19.32 (  5.22) pin_arm_a: locate 6/0
-   19.32 -   21.74 (  2.41) pin_arm_a: pin 6/0
-   21.74 -   26.95 (  5.21) pin_arm_a: locate 6/2
-   26.95 -   29.38 (  2.44) pin_arm_a: pin 6/2
-   29.38 -   30.38 (  1.00) pin_arm_a: wait on module_arm_a (passing) at retreat of pin 6/2 (pin_arm_a_tool_pin_tool_nose to module_arm_a_held_module_frame_long_a)
-   30.38 -   35.64 (  5.26) pin_arm_a: locate 6/3
-   35.64 -   38.08 (  2.44) pin_arm_a: pin 6/3
-   38.08 -   45.31 (  7.23) pin_arm_a: locate 6/1
-   45.31 -   47.73 (  2.42) pin_arm_a: pin 6/1
-   47.73 -   54.47 (  6.74) pin_arm_c: swage 6/1
-   54.47 -   68.97 ( 14.50) pin_arm_c: wait on pin_arm_b (passing) at retreat of swage 6/1 (pin_arm_c_arm_link_5_collision to pin_arm_b_arm_link_5_collision)
-   68.97 -   74.69 (  5.72) pin_arm_c: swage 6/3
-   74.69 -  102.44 ( 27.75) pin_arm_c: wait on pin_arm_b (passing) at retreat of swage 6/3 (pin_arm_c_arm_link_5_collision to pin_arm_b_arm_link_5_collision)
-  102.44 -  107.97 (  5.53) pin_arm_c: swage 7/3
-  107.97 -  113.09 (  5.12) pin_arm_c: swage 8/1
-  113.09 -  118.75 (  5.66) pin_arm_c: swage 8/3
-  118.75 -  119.81 (  1.07) pin_arm_c: back to wait

