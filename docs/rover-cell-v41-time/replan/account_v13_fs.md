# rover_cell_v13_fs: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 171.657 s; plan one_bay_s 413.68 s, cycle_s 405.38 s

## Bay 0 (one_bay_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| first in + last out (tube_in, clamp; bay_out) | parameter file `exchange` | | | | 11.83 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 49.66 | 146.86 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 8.13 | -14.16 | -13.82 | -19.84 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 12.55 | 75.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 9.21 | 14.16 | 10.67 | 34.03 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 16.52 | 16.02 | 14.57 | 47.11 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 12.82 | 8.22 | 6.85 | 27.89 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 37.50 | 5.25 | 43.00 | 85.75 |
| stage span (sum of the terms above) | plan events | 148.45 | 114.68 | 123.47 | 386.60 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **413.68** |

one_bay_s: plan 413.6795, terms 413.6775, difference -0.0020 s

floor of one bay: first in + last out + transfers + sum of w_s = 173.934 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 49.66 | 146.86 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 7.90 | -14.52 | -14.49 | -21.11 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 12.55 | 75.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 9.21 | 14.16 | 10.67 | 34.03 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 16.52 | 16.02 | 14.57 | 47.11 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 12.82 | 8.22 | 6.85 | 27.89 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 34.00 | 3.92 | 43.08 | 81.00 |
| stage span (sum of the terms above) | plan events | 144.71 | 112.99 | 122.89 | 380.59 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **405.38** |

cycle_s: plan 405.3841, terms 405.3825, difference -0.0016 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 148.45 | 114.69 | 123.48 |
| 1 | 142.92 | 112.31 | 123.34 |
| 2 | 142.76 | 111.98 | 121.85 |
| floor w_s | 47.55 | 49.66 | 49.66 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| pin arm waiting for another arm to pass | 85.75 | 78.75 | 78.50 | 81.00 |
| pin moves slower than the time model | 27.89 | 27.89 | 27.89 | 27.89 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 9.81 | 9.81 | 9.81 | 9.81 |
| module take on the path (module_arm_a) | 10.48 | 10.36 | 9.57 | 10.14 |

## Bay 0: who holds each stage's critical path (s)

| side | arm | kind | stage 1 | stage 2 | stage 3 | bay 0 |
|---|---|---|---:|---:|---:|---:|
| module side (module_arm_a) | module_arm_a | moves and legs | 5.13 | 8.05 | 8.39 | 21.57 |
| module side (module_arm_a) | module_arm_a | work | 3.00 | 5.00 | 5.00 | 13.00 |
| pin side | pin_arm_a | moves and legs | 27.99 | 38.39 | 13.20 | 79.58 |
| pin side | pin_arm_a | waits on module_arm_a (passing) | 0.00 | 5.25 | 0.75 | 6.00 |
| pin side | pin_arm_a | waits on pin_arm_b (passing) | 10.75 | 0.00 | 0.00 | 10.75 |
| pin side | pin_arm_a | work | 52.00 | 58.00 | 20.00 | 130.00 |
| pin side | pin_arm_b | moves and legs | 10.90 | 0.00 | 0.00 | 10.90 |
| pin side | pin_arm_b | work | 3.00 | 0.00 | 0.00 | 3.00 |
| pin side | pin_arm_c | moves and legs | 4.92 | 0.00 | 18.89 | 23.81 |
| pin side | pin_arm_c | waits on bolt_arm (passing) | 26.75 | 0.00 | 0.00 | 26.75 |
| pin side | pin_arm_c | waits on pin_arm_b (passing) | 0.00 | 0.00 | 42.25 | 42.25 |
| pin side | pin_arm_c | work | 4.00 | 0.00 | 15.00 | 19.00 |
| **module side (module_arm_a)** | | all | 8.13 | 13.05 | 13.39 | 34.57 |
| **pin side** | | all | 140.31 | 101.64 | 110.09 | 352.04 |
| **stage span** | | | 148.45 | 114.69 | 123.48 | 386.61 |

## Bay 0: each stage's critical path (arm: what, from - to, s from the stage's opening)

### Stage 1: 8.42 -> 156.86 (148.45 s)

-    0.00 -   26.75 ( 26.75) pin_arm_c: wait on bolt_arm (passing)
-   26.75 -   33.68 (  6.93) pin_arm_c: take a pin magazine
-   33.68 -   35.67 (  1.99) pin_arm_c: swage 1/3
-   35.67 -   43.80 (  8.13) module_arm_a: set module 0
-   43.80 -   49.97 (  6.17) pin_arm_a: locate 0/0
-   49.97 -   52.34 (  2.38) pin_arm_a: pin 0/0
-   52.34 -   57.91 (  5.57) pin_arm_a: locate 0/2
-   57.91 -   60.28 (  2.37) pin_arm_a: pin 0/2
-   60.28 -   65.33 (  5.05) pin_arm_a: locate 0/3
-   65.33 -   67.73 (  2.40) pin_arm_a: pin 0/3
-   67.73 -   72.32 (  4.60) pin_arm_a: locate 0/1
-   72.32 -   74.32 (  2.00) pin_arm_a: pin 0/1
-   74.32 -   77.74 (  3.41) pin_arm_a: swage 0/1
-   77.74 -   82.72 (  4.98) pin_arm_a: swage 0/3
-   82.72 -   88.02 (  5.30) pin_arm_a: swage 0/2
-   88.02 -   94.11 (  6.09) pin_arm_a: swage 0/0
-   94.11 -   99.82 (  5.71) pin_arm_a: locate 1/0
-   99.82 -  102.18 (  2.36) pin_arm_a: pin 1/0
-  102.18 -  112.93 ( 10.75) pin_arm_a: wait on pin_arm_b (passing)
-  112.93 -  117.65 (  4.71) pin_arm_a: locate 1/2
-  117.65 -  120.06 (  2.41) pin_arm_a: pin 1/2
-  120.06 -  125.27 (  5.21) pin_arm_a: locate 1/3
-  125.27 -  127.74 (  2.47) pin_arm_a: pin 1/3
-  127.74 -  132.54 (  4.80) pin_arm_a: locate 1/1
-  132.54 -  134.54 (  2.00) pin_arm_a: pin 1/1
-  134.54 -  145.34 ( 10.80) pin_arm_b: swage 1/2
-  145.34 -  148.45 (  3.10) pin_arm_b: back to wait

### Stage 2: 164.48 -> 279.17 (114.69 s)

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
-   53.72 -   58.97 (  5.25) pin_arm_a: wait on module_arm_a (passing)
-   58.97 -   64.78 (  5.81) pin_arm_a: swage 3/2
-   64.78 -   71.63 (  6.85) pin_arm_a: swage 3/0
-   71.63 -   78.19 (  6.55) pin_arm_a: locate 4/0
-   78.19 -   80.60 (  2.41) pin_arm_a: pin 4/0
-   80.60 -   85.84 (  5.24) pin_arm_a: locate 4/2
-   85.84 -   88.34 (  2.50) pin_arm_a: pin 4/2
-   88.34 -   93.80 (  5.46) pin_arm_a: locate 4/3
-   93.80 -   96.28 (  2.47) pin_arm_a: pin 4/3
-   96.28 -  101.53 (  5.26) pin_arm_a: locate 4/1
-  101.53 -  103.53 (  2.00) pin_arm_a: pin 4/1
-  103.53 -  106.97 (  3.44) pin_arm_a: swage 4/1
-  106.97 -  112.76 (  5.79) pin_arm_a: swage 4/0
-  112.76 -  114.69 (  1.93) pin_arm_a: back to wait

### Stage 3: 286.79 -> 410.26 (123.48 s)

-    0.00 -    5.25 (  5.25) module_arm_a: take module 6
-    5.25 -   13.39 (  8.14) module_arm_a: set module 6
-   13.39 -   18.43 (  5.04) pin_arm_a: locate 6/0
-   18.43 -   20.84 (  2.41) pin_arm_a: pin 6/0
-   20.84 -   26.14 (  5.30) pin_arm_a: locate 6/2
-   26.14 -   28.58 (  2.44) pin_arm_a: pin 6/2
-   28.58 -   29.33 (  0.75) pin_arm_a: wait on module_arm_a (passing)
-   29.33 -   34.70 (  5.38) pin_arm_a: locate 6/3
-   34.70 -   37.14 (  2.44) pin_arm_a: pin 6/3
-   37.14 -   44.91 (  7.77) pin_arm_a: locate 6/1
-   44.91 -   47.34 (  2.42) pin_arm_a: pin 6/1
-   47.34 -   54.09 (  6.76) pin_arm_c: swage 6/1
-   54.09 -   67.84 ( 13.75) pin_arm_c: wait on pin_arm_b (passing)
-   67.84 -   73.63 (  5.79) pin_arm_c: swage 6/3
-   73.63 -  102.13 ( 28.50) pin_arm_c: wait on pin_arm_b (passing)
-  102.13 -  107.71 (  5.58) pin_arm_c: swage 7/3
-  107.71 -  112.96 (  5.24) pin_arm_c: swage 8/1
-  112.96 -  118.69 (  5.73) pin_arm_c: swage 8/3
-  118.69 -  123.48 (  4.79) pin_arm_c: back to wait

