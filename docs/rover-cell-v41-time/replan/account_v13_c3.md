# rover_cell_v13_c3: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 171.657 s; plan one_bay_s 416.54 s, cycle_s 412.08 s

## Bay 0 (one_bay_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| first in + last out (tube_in, clamp; bay_out) | parameter file `exchange` | | | | 11.83 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 49.66 | 146.86 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 9.78 | -12.31 | 7.88 | 5.35 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 31.55 | 94.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 9.21 | 14.16 | 13.49 | 36.85 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 16.52 | 16.02 | 14.50 | 47.04 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 12.82 | 8.22 | 8.01 | 29.05 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 37.25 | 2.75 | 0.50 | 40.50 |
| stage span (sum of the terms above) | plan events | 149.84 | 114.04 | 125.59 | 389.46 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **416.54** |

one_bay_s: plan 416.5371, terms 416.5351, difference -0.0020 s

floor of one bay: first in + last out + transfers + sum of w_s = 173.934 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 49.66 | 146.86 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 9.70 | -12.34 | 7.40 | 4.76 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 31.55 | 94.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 9.21 | 14.16 | 13.49 | 36.85 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 16.52 | 16.02 | 14.50 | 47.04 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 12.82 | 8.22 | 8.01 | 29.05 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 33.50 | 4.92 | 0.50 | 38.92 |
| stage span (sum of the terms above) | plan events | 146.01 | 116.17 | 125.11 | 387.29 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **412.08** |

cycle_s: plan 412.0828, terms 412.0812, difference -0.0016 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 149.84 | 114.04 | 125.59 |
| 1 | 144.07 | 117.60 | 125.32 |
| 2 | 144.12 | 116.87 | 124.43 |
| floor w_s | 47.55 | 49.66 | 49.66 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| pin arm waiting for another arm to pass | 40.50 | 38.00 | 38.25 | 38.92 |
| pin moves slower than the time model | 29.05 | 29.05 | 29.05 | 29.05 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 8.34 | 8.34 | 8.34 | 8.34 |
| module take on the path (module_arm_a) | 20.40 | 20.65 | 19.69 | 20.25 |

## Bay 0: who holds each stage's critical path (s)

| side | arm | kind | stage 1 | stage 2 | stage 3 | bay 0 |
|---|---|---|---:|---:|---:|---:|
| module side (module_arm_a) | module_arm_a | moves and legs | 6.78 | 9.90 | 23.33 | 40.01 |
| module side (module_arm_a) | module_arm_a | waits on pin_arm_a (passing) | 0.00 | 0.00 | 1.75 | 1.75 |
| module side (module_arm_a) | module_arm_a | work | 3.00 | 5.00 | 10.00 | 18.00 |
| pin side | pin_arm_a | moves and legs | 27.99 | 38.39 | 0.00 | 66.38 |
| pin side | pin_arm_a | waits on pin_arm_b (passing) | 10.50 | 2.75 | 0.00 | 13.25 |
| pin side | pin_arm_a | work | 52.00 | 58.00 | 0.00 | 110.00 |
| pin side | pin_arm_b | moves and legs | 10.90 | 0.00 | 36.00 | 46.91 |
| pin side | pin_arm_b | waits on module_arm_a (passing) | 0.00 | 0.00 | 0.50 | 0.50 |
| pin side | pin_arm_b | work | 3.00 | 0.00 | 54.00 | 57.00 |
| pin side | pin_arm_c | moves and legs | 4.92 | 0.00 | 0.00 | 4.92 |
| pin side | pin_arm_c | waits on bolt_arm (passing) | 26.75 | 0.00 | 0.00 | 26.75 |
| pin side | pin_arm_c | work | 4.00 | 0.00 | 0.00 | 4.00 |
| **module side (module_arm_a)** | | all | 9.78 | 14.90 | 35.08 | 59.76 |
| **pin side** | | all | 140.06 | 99.14 | 90.50 | 329.71 |
| **stage span** | | | 149.84 | 114.04 | 125.59 | 389.46 |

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

### Stage 3: 287.53 -> 413.12 (125.59 s)

-    0.00 -    5.79 (  5.79) module_arm_a: take module 6
-    5.79 -   15.81 ( 10.02) module_arm_a: set module 6
-   15.81 -   24.71 (  8.90) module_arm_a: take module 7
-   24.71 -   26.46 (  1.75) module_arm_a: wait on pin_arm_a (passing)
-   26.46 -   35.08 (  8.62) module_arm_a: set module 7
-   35.08 -   41.44 (  6.36) pin_arm_b: locate 7/0
-   41.44 -   43.89 (  2.44) pin_arm_b: pin 7/0
-   43.89 -   49.91 (  6.03) pin_arm_b: locate 7/2
-   49.91 -   52.28 (  2.36) pin_arm_b: pin 7/2
-   52.28 -   52.78 (  0.50) pin_arm_b: wait on module_arm_a (passing)
-   52.78 -   58.52 (  5.75) pin_arm_b: locate 7/3
-   58.52 -   60.91 (  2.39) pin_arm_b: pin 7/3
-   60.91 -   65.56 (  4.65) pin_arm_b: locate 7/1
-   65.56 -   68.01 (  2.45) pin_arm_b: pin 7/1
-   68.01 -   73.61 (  5.60) pin_arm_b: swage 7/2
-   73.61 -   77.84 (  4.24) pin_arm_b: locate 8/0
-   77.84 -   80.20 (  2.36) pin_arm_b: pin 8/0
-   80.20 -   85.05 (  4.84) pin_arm_b: locate 8/2
-   85.05 -   87.47 (  2.42) pin_arm_b: pin 8/2
-   87.47 -   92.72 (  5.25) pin_arm_b: locate 8/3
-   92.72 -   95.20 (  2.48) pin_arm_b: pin 8/3
-   95.20 -  100.03 (  4.83) pin_arm_b: locate 8/1
-  100.03 -  102.42 (  2.39) pin_arm_b: pin 8/1
-  102.42 -  107.81 (  5.39) pin_arm_b: swage 8/2
-  107.81 -  112.98 (  5.17) pin_arm_b: swage 8/0
-  112.98 -  119.95 (  6.98) pin_arm_b: locate 6/2
-  119.95 -  122.27 (  2.32) pin_arm_b: pin 6/2
-  122.27 -  125.59 (  3.31) pin_arm_b: back to wait

