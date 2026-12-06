# rover_cell_v13: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 171.657 s; plan one_bay_s 418.53 s, cycle_s 414.51 s

## Bay 0 (one_bay_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| first in + last out (tube_in, clamp; bay_out) | parameter file `exchange` | | | | 11.83 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 49.66 | 146.86 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 9.78 | -12.31 | -11.71 | -14.24 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 12.55 | 75.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 9.21 | 14.16 | 10.67 | 34.03 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 16.52 | 16.02 | 14.57 | 47.11 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 12.82 | 8.22 | 6.85 | 27.89 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 37.25 | 2.75 | 45.00 | 85.00 |
| stage span (sum of the terms above) | plan events | 149.84 | 114.04 | 127.58 | 391.45 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **418.53** |

one_bay_s: plan 418.5273, terms 418.5253, difference -0.0020 s

floor of one bay: first in + last out + transfers + sum of w_s = 173.934 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 49.66 | 146.86 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 9.70 | -12.34 | -12.17 | -14.81 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 12.55 | 75.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 9.21 | 14.16 | 10.67 | 34.03 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 16.52 | 16.02 | 14.57 | 47.11 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 12.82 | 8.22 | 6.85 | 27.89 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 33.50 | 4.92 | 45.42 | 83.83 |
| stage span (sum of the terms above) | plan events | 146.01 | 116.17 | 127.54 | 389.71 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **414.51** |

cycle_s: plan 414.5113, terms 414.5097, difference -0.0016 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 149.84 | 114.04 | 127.58 |
| 1 | 144.07 | 117.60 | 129.06 |
| 2 | 144.12 | 116.87 | 125.97 |
| floor w_s | 47.55 | 49.66 | 49.66 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| pin arm waiting for another arm to pass | 85.00 | 84.25 | 82.25 | 83.83 |
| pin moves slower than the time model | 27.89 | 27.89 | 27.89 | 27.89 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 9.81 | 9.81 | 9.81 | 9.81 |
| module take on the path (module_arm_a) | 11.50 | 12.01 | 10.94 | 11.48 |

## Bay 0: who holds each stage's critical path (s)

| side | arm | kind | stage 1 | stage 2 | stage 3 | bay 0 |
|---|---|---|---:|---:|---:|---:|
| module side (module_arm_a) | module_arm_a | moves and legs | 6.78 | 9.90 | 10.49 | 27.17 |
| module side (module_arm_a) | module_arm_a | work | 3.00 | 5.00 | 5.00 | 13.00 |
| pin side | pin_arm_a | moves and legs | 27.99 | 38.39 | 13.20 | 79.58 |
| pin side | pin_arm_a | waits on module_arm_a (passing) | 0.00 | 0.00 | 0.75 | 0.75 |
| pin side | pin_arm_a | waits on pin_arm_b (passing) | 10.50 | 2.75 | 0.00 | 13.25 |
| pin side | pin_arm_a | work | 52.00 | 58.00 | 20.00 | 130.00 |
| pin side | pin_arm_b | moves and legs | 10.90 | 0.00 | 0.00 | 10.90 |
| pin side | pin_arm_b | work | 3.00 | 0.00 | 0.00 | 3.00 |
| pin side | pin_arm_c | moves and legs | 4.92 | 0.00 | 18.89 | 23.81 |
| pin side | pin_arm_c | waits on bolt_arm (passing) | 26.75 | 0.00 | 0.00 | 26.75 |
| pin side | pin_arm_c | waits on pin_arm_b (passing) | 0.00 | 0.00 | 44.25 | 44.25 |
| pin side | pin_arm_c | work | 4.00 | 0.00 | 15.00 | 19.00 |
| **module side (module_arm_a)** | | all | 9.78 | 14.90 | 15.49 | 40.17 |
| **pin side** | | all | 140.06 | 99.14 | 112.09 | 351.29 |
| **stage span** | | | 149.84 | 114.04 | 127.58 | 391.45 |

## Bay 0: each stage's critical path (arm: what, from - to, s from the stage's opening)

### Stage 1: 8.42 -> 158.26 (149.84 s)

-    0.00 -   26.75 ( 26.75) pin_arm_c: wait on bolt_arm (passing)
-   26.75 -   33.68 (  6.93) pin_arm_c: take a pin magazine
-   33.68 -   35.67 (  1.99) pin_arm_c: swage 1/3
-   35.67 -   45.45 (  9.78) module_arm_a: set module 0
-   45.45 -   51.61 (  6.17) pin_arm_a: locate 0/0
-   51.61 -   53.99 (  2.38) pin_arm_a: pin 0/0
-   53.99 -   59.56 (  5.57) pin_arm_a: locate 0/2
-   59.56 -   61.92 (  2.37) pin_arm_a: pin 0/2
-   61.92 -   66.98 (  5.05) pin_arm_a: locate 0/3
-   66.98 -   69.37 (  2.40) pin_arm_a: pin 0/3
-   69.37 -   73.97 (  4.60) pin_arm_a: locate 0/1
-   73.97 -   75.97 (  2.00) pin_arm_a: pin 0/1
-   75.97 -   79.38 (  3.41) pin_arm_a: swage 0/1
-   79.38 -   84.36 (  4.98) pin_arm_a: swage 0/3
-   84.36 -   89.66 (  5.30) pin_arm_a: swage 0/2
-   89.66 -   95.75 (  6.09) pin_arm_a: swage 0/0
-   95.75 -  101.47 (  5.71) pin_arm_a: locate 1/0
-  101.47 -  103.83 (  2.36) pin_arm_a: pin 1/0
-  103.83 -  114.33 ( 10.50) pin_arm_a: wait on pin_arm_b (passing)
-  114.33 -  119.04 (  4.71) pin_arm_a: locate 1/2
-  119.04 -  121.45 (  2.41) pin_arm_a: pin 1/2
-  121.45 -  126.66 (  5.21) pin_arm_a: locate 1/3
-  126.66 -  129.13 (  2.47) pin_arm_a: pin 1/3
-  129.13 -  133.93 (  4.80) pin_arm_a: locate 1/1
-  133.93 -  135.93 (  2.00) pin_arm_a: pin 1/1
-  135.93 -  146.74 ( 10.80) pin_arm_b: swage 1/2
-  146.74 -  149.84 (  3.10) pin_arm_b: back to wait

### Stage 2: 165.88 -> 279.91 (114.04 s)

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
-   68.23 -   74.79 (  6.55) pin_arm_a: locate 4/0
-   74.79 -   77.20 (  2.41) pin_arm_a: pin 4/0
-   77.20 -   79.95 (  2.75) pin_arm_a: wait on pin_arm_b (passing)
-   79.95 -   85.19 (  5.24) pin_arm_a: locate 4/2
-   85.19 -   87.69 (  2.50) pin_arm_a: pin 4/2
-   87.69 -   93.15 (  5.46) pin_arm_a: locate 4/3
-   93.15 -   95.63 (  2.47) pin_arm_a: pin 4/3
-   95.63 -  100.89 (  5.26) pin_arm_a: locate 4/1
-  100.89 -  102.89 (  2.00) pin_arm_a: pin 4/1
-  102.89 -  106.33 (  3.44) pin_arm_a: swage 4/1
-  106.33 -  112.11 (  5.79) pin_arm_a: swage 4/0
-  112.11 -  114.04 (  1.93) pin_arm_a: back to wait

### Stage 3: 287.53 -> 415.11 (127.58 s)

-    0.00 -    5.79 (  5.79) module_arm_a: take module 6
-    5.79 -   15.49 (  9.70) module_arm_a: set module 6
-   15.49 -   20.53 (  5.04) pin_arm_a: locate 6/0
-   20.53 -   22.94 (  2.41) pin_arm_a: pin 6/0
-   22.94 -   28.24 (  5.30) pin_arm_a: locate 6/2
-   28.24 -   30.68 (  2.44) pin_arm_a: pin 6/2
-   30.68 -   31.43 (  0.75) pin_arm_a: wait on module_arm_a (passing)
-   31.43 -   36.81 (  5.38) pin_arm_a: locate 6/3
-   36.81 -   39.25 (  2.44) pin_arm_a: pin 6/3
-   39.25 -   47.02 (  7.77) pin_arm_a: locate 6/1
-   47.02 -   49.44 (  2.42) pin_arm_a: pin 6/1
-   49.44 -   56.20 (  6.76) pin_arm_c: swage 6/1
-   56.20 -   72.20 ( 16.00) pin_arm_c: wait on pin_arm_b (passing)
-   72.20 -   77.99 (  5.79) pin_arm_c: swage 6/3
-   77.99 -  106.24 ( 28.25) pin_arm_c: wait on pin_arm_b (passing)
-  106.24 -  111.82 (  5.58) pin_arm_c: swage 7/3
-  111.82 -  117.06 (  5.24) pin_arm_c: swage 8/1
-  117.06 -  122.79 (  5.73) pin_arm_c: swage 8/3
-  122.79 -  127.58 (  4.79) pin_arm_c: back to wait

