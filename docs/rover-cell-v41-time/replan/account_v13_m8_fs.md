# rover_cell_v13_m8_fs: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 162.277 s; plan one_bay_s 379.21 s, cycle_s 371.47 s

## Bay 0 (one_bay_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| first in + last out (tube_in, clamp; bay_out) | parameter file `exchange` | | | | 11.83 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 40.27 | 137.48 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 13.06 | 2.77 |
| bolt_arm (strap bolts) on the path | plan path | 0.00 | 0.00 | 8.73 | 8.73 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 8.13 | -14.16 | -7.82 | -13.84 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 3.55 | 66.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 9.14 | 14.16 | 7.58 | 30.87 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 16.66 | 16.02 | 9.17 | 41.84 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 17.02 | 8.21 | 6.70 | 31.94 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 32.50 | 7.25 | 6.50 | 46.25 |
| stage span (sum of the terms above) | plan events | 147.72 | 116.68 | 87.74 | 352.13 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **379.21** |

one_bay_s: plan 379.2084, terms 379.2074, difference -0.0010 s

floor of one bay: first in + last out + transfers + sum of w_s = 164.554 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 40.27 | 137.48 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 13.06 | 2.77 |
| bolt_arm (strap bolts) on the path | plan path | 0.00 | 0.00 | 8.73 | 8.73 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 7.71 | -14.41 | -8.77 | -15.46 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 3.55 | 66.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 9.14 | 14.16 | 7.58 | 30.87 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 16.66 | 16.02 | 9.17 | 41.84 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 17.02 | 8.21 | 6.70 | 31.94 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 29.42 | 6.50 | 6.50 | 42.42 |
| stage span (sum of the terms above) | plan events | 144.21 | 115.68 | 86.79 | 346.68 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **371.47** |

cycle_s: plan 371.4741, terms 371.4735, difference -0.0006 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 147.72 | 116.68 | 87.74 |
| 1 | 142.32 | 115.31 | 86.84 |
| 2 | 142.60 | 115.05 | 85.78 |
| floor w_s | 47.55 | 49.66 | 40.27 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| pin arm waiting for another arm to pass | 46.25 | 40.25 | 40.75 | 42.42 |
| pin moves slower than the time model | 31.94 | 31.94 | 31.94 | 31.94 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 8.13 | 8.13 | 8.13 | 8.13 |
| module take on the path (module_arm_a) | 5.23 | 5.22 | 5.07 | 5.17 |
| first rail take of a stage on the path (module_arm) | 5.88 | 5.88 | 5.88 | 5.88 |
| strap bolt on the path (the set waits for its rails' bolts) | 8.73 | 8.73 | 8.73 | 8.73 |

## Bay 0: who holds each stage's critical path (s)

| side | arm | kind | stage 1 | stage 2 | stage 3 | bay 0 |
|---|---|---|---:|---:|---:|---:|
| bolts (bolt_arm) | bolt_arm | moves and legs | 0.00 | 0.00 | 2.73 | 2.73 |
| bolts (bolt_arm) | bolt_arm | work | 0.00 | 0.00 | 6.00 | 6.00 |
| module side (module_arm_a) | module_arm_a | moves and legs | 5.13 | 8.05 | 5.01 | 18.19 |
| module side (module_arm_a) | module_arm_a | waits on pin_arm_a (passing) | 0.00 | 0.00 | 2.00 | 2.00 |
| module side (module_arm_a) | module_arm_a | work | 3.00 | 5.00 | 3.00 | 11.00 |
| pin side | pin_arm_a | moves and legs | 30.96 | 38.38 | 10.01 | 79.35 |
| pin side | pin_arm_a | waits on module_arm_a (passing) | 0.00 | 5.50 | 0.00 | 5.50 |
| pin side | pin_arm_a | waits on pin_arm_b (passing) | 5.75 | 1.75 | 0.00 | 7.50 |
| pin side | pin_arm_a | waits on pin_arm_c (passing) | 0.00 | 0.00 | 3.75 | 3.75 |
| pin side | pin_arm_a | work | 52.00 | 58.00 | 6.00 | 116.00 |
| pin side | pin_arm_b | moves and legs | 12.21 | 0.00 | 13.43 | 25.64 |
| pin side | pin_arm_b | waits on pin_arm_a (passing) | 0.00 | 0.00 | 2.75 | 2.75 |
| pin side | pin_arm_b | work | 3.00 | 0.00 | 20.00 | 23.00 |
| pin side | pin_arm_c | moves and legs | 4.92 | 0.00 | 0.00 | 4.92 |
| pin side | pin_arm_c | waits on bolt_arm (passing) | 26.75 | 0.00 | 0.00 | 26.75 |
| pin side | pin_arm_c | work | 4.00 | 0.00 | 0.00 | 4.00 |
| rails (module_arm) | module_arm | moves and legs | 0.00 | 0.00 | 8.06 | 8.06 |
| rails (module_arm) | module_arm | work | 0.00 | 0.00 | 5.00 | 5.00 |
| **bolts (bolt_arm)** | | all | 0.00 | 0.00 | 8.73 | 8.73 |
| **module side (module_arm_a)** | | all | 8.13 | 13.05 | 10.01 | 31.19 |
| **pin side** | | all | 139.58 | 103.63 | 55.95 | 299.16 |
| **rails (module_arm)** | | all | 0.00 | 0.00 | 13.06 | 13.06 |
| **stage span** | | | 147.72 | 116.68 | 87.74 | 352.14 |

## Bay 0: each stage's critical path (arm: what, from - to, s from the stage's opening)

### Stage 1: 8.42 -> 156.13 (147.72 s)

-    0.00 -   26.75 ( 26.75) pin_arm_c: wait on bolt_arm (passing)
-   26.75 -   33.68 (  6.93) pin_arm_c: take a pin magazine
-   33.68 -   35.67 (  1.99) pin_arm_c: swage 1/3
-   35.67 -   43.80 (  8.13) module_arm_a: set module 0
-   43.80 -   49.62 (  5.82) pin_arm_a: locate 0/0
-   49.62 -   52.00 (  2.38) pin_arm_a: pin 0/0
-   52.00 -   57.34 (  5.34) pin_arm_a: locate 0/2
-   57.34 -   59.70 (  2.37) pin_arm_a: pin 0/2
-   59.70 -   64.78 (  5.08) pin_arm_a: locate 0/3
-   64.78 -   67.17 (  2.40) pin_arm_a: pin 0/3
-   67.17 -   71.77 (  4.60) pin_arm_a: locate 0/1
-   71.77 -   73.77 (  2.00) pin_arm_a: pin 0/1
-   73.77 -   77.18 (  3.41) pin_arm_a: swage 0/1
-   77.18 -   82.16 (  4.98) pin_arm_a: swage 0/3
-   82.16 -   87.89 (  5.73) pin_arm_a: swage 0/2
-   87.89 -   93.64 (  5.74) pin_arm_a: swage 0/0
-   93.64 -   98.89 (  5.25) pin_arm_a: locate 1/0
-   98.89 -  101.25 (  2.36) pin_arm_a: pin 1/0
-  101.25 -  107.00 (  5.75) pin_arm_a: wait on pin_arm_b (passing)
-  107.00 -  112.97 (  5.97) pin_arm_a: locate 1/2
-  112.97 -  115.38 (  2.41) pin_arm_a: pin 1/2
-  115.38 -  120.76 (  5.38) pin_arm_a: locate 1/3
-  120.76 -  123.20 (  2.44) pin_arm_a: pin 1/3
-  123.20 -  130.51 (  7.30) pin_arm_a: locate 1/1
-  130.51 -  132.51 (  2.00) pin_arm_a: pin 1/1
-  132.51 -  144.61 ( 12.11) pin_arm_b: swage 1/2
-  144.61 -  147.72 (  3.10) pin_arm_b: back to wait

### Stage 2: 163.75 -> 280.43 (116.68 s)

-    0.00 -    5.23 (  5.23) module_arm_a: take module 3
-    5.23 -   13.05 (  7.82) module_arm_a: set module 3
-   13.05 -   19.78 (  6.74) pin_arm_a: locate 3/0
-   19.78 -   22.20 (  2.42) pin_arm_a: pin 3/0
-   22.20 -   28.57 (  6.37) pin_arm_a: locate 3/2
-   28.57 -   30.97 (  2.41) pin_arm_a: pin 3/2
-   30.97 -   36.60 (  5.63) pin_arm_a: locate 3/3
-   36.60 -   39.02 (  2.42) pin_arm_a: pin 3/3
-   39.02 -   43.46 (  4.44) pin_arm_a: locate 3/1
-   43.46 -   45.46 (  2.00) pin_arm_a: pin 3/1
-   45.46 -   48.87 (  3.41) pin_arm_a: swage 3/1
-   48.87 -   53.72 (  4.85) pin_arm_a: swage 3/3
-   53.72 -   59.22 (  5.50) pin_arm_a: wait on module_arm_a (passing)
-   59.22 -   65.03 (  5.81) pin_arm_a: swage 3/2
-   65.03 -   71.88 (  6.85) pin_arm_a: swage 3/0
-   71.88 -   78.43 (  6.55) pin_arm_a: locate 4/0
-   78.43 -   80.84 (  2.41) pin_arm_a: pin 4/0
-   80.84 -   82.59 (  1.75) pin_arm_a: wait on pin_arm_b (passing)
-   82.59 -   87.84 (  5.24) pin_arm_a: locate 4/2
-   87.84 -   90.33 (  2.50) pin_arm_a: pin 4/2
-   90.33 -   95.80 (  5.46) pin_arm_a: locate 4/3
-   95.80 -   98.27 (  2.47) pin_arm_a: pin 4/3
-   98.27 -  103.53 (  5.26) pin_arm_a: locate 4/1
-  103.53 -  105.53 (  2.00) pin_arm_a: pin 4/1
-  105.53 -  108.97 (  3.44) pin_arm_a: swage 4/1
-  108.97 -  114.75 (  5.79) pin_arm_a: swage 4/0
-  114.75 -  116.68 (  1.93) pin_arm_a: back to wait

### Stage 3: 288.05 -> 375.79 (87.74 s)

-    0.00 -    5.88 (  5.88) module_arm: take rail 8
-    5.88 -   13.06 (  7.17) module_arm: set rail 8
-   13.06 -   21.79 (  8.73) bolt_arm: bolt rail 8
-   21.79 -   23.79 (  2.00) module_arm_a: wait on pin_arm_a (passing)
-   23.79 -   31.79 (  8.01) module_arm_a: set module 7
-   31.79 -   34.54 (  2.75) pin_arm_b: wait on pin_arm_a (passing)
-   34.54 -   41.88 (  7.33) pin_arm_b: locate 7/0
-   41.88 -   44.41 (  2.53) pin_arm_b: pin 7/0
-   44.41 -   50.57 (  6.16) pin_arm_b: locate 7/2
-   50.57 -   52.93 (  2.36) pin_arm_b: pin 7/2
-   52.93 -   58.55 (  5.62) pin_arm_b: locate 7/3
-   58.55 -   60.94 (  2.39) pin_arm_b: pin 7/3
-   60.94 -   65.50 (  4.56) pin_arm_b: locate 7/1
-   65.50 -   67.98 (  2.48) pin_arm_b: pin 7/1
-   67.98 -   71.73 (  3.75) pin_arm_a: wait on pin_arm_c (passing)
-   71.73 -   78.60 (  6.87) pin_arm_a: swage 7/1
-   78.60 -   84.64 (  6.04) pin_arm_a: swage 7/0
-   84.64 -   87.74 (  3.10) pin_arm_a: back to wait

