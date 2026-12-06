# rover_cell_v13_m8: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 162.277 s; plan one_bay_s 384.75 s, cycle_s 377.11 s

## Bay 0 (one_bay_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| first in + last out (tube_in, clamp; bay_out) | parameter file `exchange` | | | | 11.83 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 40.27 | 137.48 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 9.78 | -12.31 | 16.76 | 14.23 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 3.55 | 66.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 9.14 | 14.16 | 7.58 | 30.87 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 16.66 | 16.02 | 9.17 | 41.84 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 17.02 | 8.21 | 6.70 | 31.94 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 32.25 | 6.75 | 6.50 | 45.50 |
| stage span (sum of the terms above) | plan events | 149.11 | 118.03 | 90.53 | 357.67 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **384.75** |

one_bay_s: plan 384.7460, terms 384.7450, difference -0.0010 s

floor of one bay: first in + last out + transfers + sum of w_s = 164.554 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 40.27 | 137.48 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 9.33 | -12.33 | 15.72 | 12.71 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 3.55 | 66.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 9.14 | 14.16 | 7.58 | 30.87 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 16.66 | 16.02 | 9.17 | 41.84 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 17.02 | 8.21 | 6.70 | 31.94 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 29.25 | 5.92 | 6.50 | 41.67 |
| stage span (sum of the terms above) | plan events | 145.66 | 117.17 | 89.49 | 352.31 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **377.11** |

cycle_s: plan 377.1103, terms 377.1098, difference -0.0006 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 149.11 | 118.03 | 90.53 |
| 1 | 143.31 | 116.95 | 90.01 |
| 2 | 144.56 | 116.52 | 87.92 |
| floor w_s | 47.55 | 49.66 | 40.27 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| pin arm waiting for another arm to pass | 45.50 | 39.00 | 40.50 | 41.67 |
| pin moves slower than the time model | 31.94 | 31.94 | 31.94 | 31.94 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 8.13 | 8.13 | 8.13 | 8.13 |
| module take on the path (module_arm_a) | 20.60 | 20.61 | 19.76 | 20.33 |

## Bay 0: who holds each stage's critical path (s)

| side | arm | kind | stage 1 | stage 2 | stage 3 | bay 0 |
|---|---|---|---:|---:|---:|---:|
| module side (module_arm_a) | module_arm_a | moves and legs | 6.78 | 9.90 | 24.58 | 41.26 |
| module side (module_arm_a) | module_arm_a | work | 3.00 | 5.00 | 10.00 | 18.00 |
| pin side | pin_arm_a | moves and legs | 30.96 | 38.38 | 10.01 | 79.35 |
| pin side | pin_arm_a | waits on pin_arm_b (passing) | 5.50 | 6.75 | 0.00 | 12.25 |
| pin side | pin_arm_a | waits on pin_arm_c (passing) | 0.00 | 0.00 | 3.50 | 3.50 |
| pin side | pin_arm_a | work | 52.00 | 58.00 | 6.00 | 116.00 |
| pin side | pin_arm_b | moves and legs | 12.21 | 0.00 | 13.43 | 25.64 |
| pin side | pin_arm_b | waits on pin_arm_a (passing) | 0.00 | 0.00 | 3.00 | 3.00 |
| pin side | pin_arm_b | work | 3.00 | 0.00 | 20.00 | 23.00 |
| pin side | pin_arm_c | moves and legs | 4.92 | 0.00 | 0.00 | 4.92 |
| pin side | pin_arm_c | waits on bolt_arm (passing) | 26.75 | 0.00 | 0.00 | 26.75 |
| pin side | pin_arm_c | work | 4.00 | 0.00 | 0.00 | 4.00 |
| **module side (module_arm_a)** | | all | 9.78 | 14.90 | 34.58 | 59.26 |
| **pin side** | | all | 139.33 | 103.13 | 55.95 | 298.41 |
| **stage span** | | | 149.11 | 118.03 | 90.53 | 357.67 |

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

### Stage 3: 290.80 -> 381.33 (90.53 s)

-    0.00 -    6.26 (  6.26) module_arm_a: take module 6
-    6.26 -   16.51 ( 10.24) module_arm_a: set module 6
-   16.51 -   25.14 (  8.63) module_arm_a: take module 7
-   25.14 -   34.58 (  9.45) module_arm_a: set module 7
-   34.58 -   37.58 (  3.00) pin_arm_b: wait on pin_arm_a (passing)
-   37.58 -   44.92 (  7.33) pin_arm_b: locate 7/0
-   44.92 -   47.45 (  2.53) pin_arm_b: pin 7/0
-   47.45 -   53.61 (  6.16) pin_arm_b: locate 7/2
-   53.61 -   55.97 (  2.36) pin_arm_b: pin 7/2
-   55.97 -   61.59 (  5.62) pin_arm_b: locate 7/3
-   61.59 -   63.98 (  2.39) pin_arm_b: pin 7/3
-   63.98 -   68.54 (  4.56) pin_arm_b: locate 7/1
-   68.54 -   71.02 (  2.48) pin_arm_b: pin 7/1
-   71.02 -   74.52 (  3.50) pin_arm_a: wait on pin_arm_c (passing)
-   74.52 -   81.39 (  6.87) pin_arm_a: swage 7/1
-   81.39 -   87.43 (  6.04) pin_arm_a: swage 7/0
-   87.43 -   90.53 (  3.10) pin_arm_a: back to wait

