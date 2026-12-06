# rover_cell_v13_m8_c3: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 162.277 s; plan one_bay_s 386.62 s, cycle_s 378.98 s

## Bay 0 (one_bay_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| first in + last out (tube_in, clamp; bay_out) | parameter file `exchange` | | | | 11.83 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 40.27 | 137.48 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 9.78 | -12.31 | 17.26 | 14.73 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 5.55 | 68.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 9.14 | 14.16 | 6.81 | 30.10 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 16.66 | 16.02 | 8.46 | 41.13 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 17.02 | 8.21 | 9.30 | 34.53 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 32.25 | 6.75 | 4.75 | 43.75 |
| stage span (sum of the terms above) | plan events | 149.11 | 118.03 | 92.40 | 359.54 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **386.61** |

one_bay_s: plan 386.6152, terms 386.6142, difference -0.0010 s

floor of one bay: first in + last out + transfers + sum of w_s = 164.554 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 40.27 | 137.48 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 9.33 | -12.33 | 16.22 | 13.21 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 5.55 | 68.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 9.14 | 14.16 | 6.81 | 30.10 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 16.66 | 16.02 | 8.46 | 41.13 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 17.02 | 8.21 | 9.30 | 34.53 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 29.25 | 5.92 | 4.75 | 39.92 |
| stage span (sum of the terms above) | plan events | 145.66 | 117.17 | 91.36 | 354.18 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **378.98** |

cycle_s: plan 378.9795, terms 378.9790, difference -0.0006 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 149.11 | 118.03 | 92.40 |
| 1 | 143.31 | 116.95 | 91.62 |
| 2 | 144.56 | 116.52 | 90.04 |
| floor w_s | 47.55 | 49.66 | 40.27 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| pin arm waiting for another arm to pass | 43.75 | 37.25 | 38.75 | 39.92 |
| pin moves slower than the time model | 34.53 | 34.53 | 34.53 | 34.53 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 10.02 | 10.02 | 10.02 | 10.02 |
| module take on the path (module_arm_a) | 20.60 | 20.61 | 19.76 | 20.33 |

## Bay 0: who holds each stage's critical path (s)

| side | arm | kind | stage 1 | stage 2 | stage 3 | bay 0 |
|---|---|---|---:|---:|---:|---:|
| module side (module_arm_a) | module_arm_a | moves and legs | 6.78 | 9.90 | 24.58 | 41.26 |
| module side (module_arm_a) | module_arm_a | waits on pin_arm_a (passing) | 0.00 | 0.00 | 0.50 | 0.50 |
| module side (module_arm_a) | module_arm_a | work | 3.00 | 5.00 | 10.00 | 18.00 |
| pin side | pin_arm_a | moves and legs | 30.96 | 38.38 | 0.00 | 69.34 |
| pin side | pin_arm_a | waits on pin_arm_b (passing) | 5.50 | 6.75 | 0.00 | 12.25 |
| pin side | pin_arm_a | work | 52.00 | 58.00 | 0.00 | 110.00 |
| pin side | pin_arm_b | moves and legs | 12.21 | 0.00 | 24.57 | 36.78 |
| pin side | pin_arm_b | waits on pin_arm_a (passing) | 0.00 | 0.00 | 4.75 | 4.75 |
| pin side | pin_arm_b | work | 3.00 | 0.00 | 28.00 | 31.00 |
| pin side | pin_arm_c | moves and legs | 4.92 | 0.00 | 0.00 | 4.92 |
| pin side | pin_arm_c | waits on bolt_arm (passing) | 26.75 | 0.00 | 0.00 | 26.75 |
| pin side | pin_arm_c | work | 4.00 | 0.00 | 0.00 | 4.00 |
| **module side (module_arm_a)** | | all | 9.78 | 14.90 | 35.08 | 59.76 |
| **pin side** | | all | 139.33 | 103.13 | 57.32 | 299.78 |
| **stage span** | | | 149.11 | 118.03 | 92.40 | 359.54 |

## Bay 0: each stage's critical path (arm: what, from - to, s from the stage's opening)

### Stage 1: 8.42 -> 157.53 (149.11 s)

-    0.00 -   26.75 ( 26.75) pin_arm_c: wait on bolt_arm (passing)
-   26.75 -   33.68 (  6.93) pin_arm_c: take a pin magazine
-   33.68 -   35.67 (  1.99) pin_arm_c: swage 1/3
-   35.67 -   45.45 (  9.78) module_arm_a: set module 0
-   45.45 -   51.27 (  5.82) pin_arm_a: locate 0/0
-   51.27 -   53.65 (  2.38) pin_arm_a: pin 0/0
-   53.65 -   58.98 (  5.34) pin_arm_a: locate 0/2
-   58.98 -   61.35 (  2.37) pin_arm_a: pin 0/2
-   61.35 -   66.42 (  5.08) pin_arm_a: locate 0/3
-   66.42 -   68.82 (  2.40) pin_arm_a: pin 0/3
-   68.82 -   73.41 (  4.60) pin_arm_a: locate 0/1
-   73.41 -   75.41 (  2.00) pin_arm_a: pin 0/1
-   75.41 -   78.83 (  3.41) pin_arm_a: swage 0/1
-   78.83 -   83.81 (  4.98) pin_arm_a: swage 0/3
-   83.81 -   89.54 (  5.73) pin_arm_a: swage 0/2
-   89.54 -   95.28 (  5.74) pin_arm_a: swage 0/0
-   95.28 -  100.53 (  5.25) pin_arm_a: locate 1/0
-  100.53 -  102.89 (  2.36) pin_arm_a: pin 1/0
-  102.89 -  108.39 (  5.50) pin_arm_a: wait on pin_arm_b (passing)
-  108.39 -  114.36 (  5.97) pin_arm_a: locate 1/2
-  114.36 -  116.78 (  2.41) pin_arm_a: pin 1/2
-  116.78 -  122.16 (  5.38) pin_arm_a: locate 1/3
-  122.16 -  124.60 (  2.44) pin_arm_a: pin 1/3
-  124.60 -  131.90 (  7.30) pin_arm_a: locate 1/1
-  131.90 -  133.90 (  2.00) pin_arm_a: pin 1/1
-  133.90 -  146.01 ( 12.11) pin_arm_b: swage 1/2
-  146.01 -  149.11 (  3.10) pin_arm_b: back to wait

### Stage 2: 165.15 -> 283.18 (118.03 s)

-    0.00 -    5.71 (  5.71) module_arm_a: take module 3
-    5.71 -   14.90 (  9.19) module_arm_a: set module 3
-   14.90 -   21.63 (  6.74) pin_arm_a: locate 3/0
-   21.63 -   24.05 (  2.42) pin_arm_a: pin 3/0
-   24.05 -   30.42 (  6.37) pin_arm_a: locate 3/2
-   30.42 -   32.83 (  2.41) pin_arm_a: pin 3/2
-   32.83 -   38.46 (  5.63) pin_arm_a: locate 3/3
-   38.46 -   40.87 (  2.42) pin_arm_a: pin 3/3
-   40.87 -   45.31 (  4.44) pin_arm_a: locate 3/1
-   45.31 -   47.31 (  2.00) pin_arm_a: pin 3/1
-   47.31 -   50.72 (  3.41) pin_arm_a: swage 3/1
-   50.72 -   55.57 (  4.85) pin_arm_a: swage 3/3
-   55.57 -   61.38 (  5.81) pin_arm_a: swage 3/2
-   61.38 -   68.23 (  6.85) pin_arm_a: swage 3/0
-   68.23 -   74.78 (  6.55) pin_arm_a: locate 4/0
-   74.78 -   77.19 (  2.41) pin_arm_a: pin 4/0
-   77.19 -   83.94 (  6.75) pin_arm_a: wait on pin_arm_b (passing)
-   83.94 -   89.19 (  5.24) pin_arm_a: locate 4/2
-   89.19 -   91.69 (  2.50) pin_arm_a: pin 4/2
-   91.69 -   97.15 (  5.46) pin_arm_a: locate 4/3
-   97.15 -   99.62 (  2.47) pin_arm_a: pin 4/3
-   99.62 -  104.88 (  5.26) pin_arm_a: locate 4/1
-  104.88 -  106.88 (  2.00) pin_arm_a: pin 4/1
-  106.88 -  110.32 (  3.44) pin_arm_a: swage 4/1
-  110.32 -  116.10 (  5.79) pin_arm_a: swage 4/0
-  116.10 -  118.03 (  1.93) pin_arm_a: back to wait

### Stage 3: 290.80 -> 383.20 (92.40 s)

-    0.00 -    6.26 (  6.26) module_arm_a: take module 6
-    6.26 -   16.51 ( 10.24) module_arm_a: set module 6
-   16.51 -   25.14 (  8.63) module_arm_a: take module 7
-   25.14 -   25.64 (  0.50) module_arm_a: wait on pin_arm_a (passing)
-   25.64 -   35.08 (  9.45) module_arm_a: set module 7
-   35.08 -   42.27 (  7.18) pin_arm_b: locate 7/0
-   42.27 -   44.71 (  2.44) pin_arm_b: pin 7/0
-   44.71 -   50.65 (  5.94) pin_arm_b: locate 7/2
-   50.65 -   53.01 (  2.36) pin_arm_b: pin 7/2
-   53.01 -   58.48 (  5.47) pin_arm_b: locate 7/3
-   58.48 -   60.87 (  2.39) pin_arm_b: pin 7/3
-   60.87 -   65.52 (  4.65) pin_arm_b: locate 7/1
-   65.52 -   67.96 (  2.45) pin_arm_b: pin 7/1
-   67.96 -   73.72 (  5.75) pin_arm_b: swage 7/2
-   73.72 -   78.47 (  4.75) pin_arm_b: wait on pin_arm_a (passing)
-   78.47 -   85.09 (  6.63) pin_arm_b: locate 6/2
-   85.09 -   87.41 (  2.32) pin_arm_b: pin 6/2
-   87.41 -   92.40 (  4.99) pin_arm_b: back to wait

