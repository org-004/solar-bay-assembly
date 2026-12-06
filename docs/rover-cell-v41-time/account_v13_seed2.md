# rover_cell_v13: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 171.657 s; plan one_bay_s 422.24 s, cycle_s 414.75 s

## Bay 0 (one_bay_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| first in + last out (tube_in, clamp; bay_out) | parameter file `exchange` | | | | 11.83 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 49.66 | 146.86 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 9.72 | -12.34 | -11.20 | -13.82 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 12.55 | 75.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 9.21 | 14.16 | 10.67 | 34.03 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 16.52 | 16.02 | 14.57 | 47.11 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 14.18 | 8.08 | 6.92 | 29.18 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 37.50 | 3.00 | 46.50 | 87.00 |
| stage span (sum of the terms above) | plan events | 151.39 | 114.11 | 129.66 | 395.17 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **422.24** |

one_bay_s: plan 422.2417, terms 422.2397, difference -0.0020 s

floor of one bay: first in + last out + transfers + sum of w_s = 173.934 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 49.66 | 146.86 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 8.92 | -12.26 | -12.03 | -15.37 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 12.55 | 75.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 9.21 | 14.16 | 10.67 | 34.03 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 16.52 | 16.02 | 14.57 | 47.11 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 14.18 | 8.08 | 6.92 | 29.18 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 34.00 | 3.92 | 45.42 | 83.33 |
| stage span (sum of the terms above) | plan events | 147.10 | 115.11 | 127.74 | 389.95 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **414.75** |

cycle_s: plan 414.7467, terms 414.7452, difference -0.0016 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 151.39 | 114.11 | 129.66 |
| 1 | 145.28 | 115.14 | 127.29 |
| 2 | 144.62 | 116.07 | 126.28 |
| floor w_s | 47.55 | 49.66 | 49.66 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| pin arm waiting for another arm to pass | 87.00 | 81.25 | 81.75 | 83.33 |
| pin moves slower than the time model | 29.18 | 29.18 | 29.18 | 29.18 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 9.96 | 9.96 | 9.96 | 9.96 |
| module take on the path (module_arm_a) | 11.56 | 11.32 | 10.94 | 11.28 |

## Bay 0: who holds each stage's critical path (s)

| side | arm | kind | stage 1 | stage 2 | stage 3 | bay 0 |
|---|---|---|---:|---:|---:|---:|
| module side (module_arm_a) | module_arm_a | moves and legs | 6.72 | 9.86 | 11.01 | 27.59 |
| module side (module_arm_a) | module_arm_a | work | 3.00 | 5.00 | 5.00 | 13.00 |
| pin side | pin_arm_a | moves and legs | 29.13 | 38.25 | 13.35 | 80.73 |
| pin side | pin_arm_a | waits on module_arm_a (passing) | 0.00 | 0.00 | 0.50 | 0.50 |
| pin side | pin_arm_a | waits on pin_arm_b (passing) | 10.75 | 3.00 | 0.00 | 13.75 |
| pin side | pin_arm_a | work | 52.00 | 58.00 | 20.00 | 130.00 |
| pin side | pin_arm_b | moves and legs | 11.22 | 0.00 | 0.00 | 11.22 |
| pin side | pin_arm_b | work | 3.00 | 0.00 | 0.00 | 3.00 |
| pin side | pin_arm_c | moves and legs | 4.82 | 0.00 | 18.81 | 23.63 |
| pin side | pin_arm_c | waits on bolt_arm (passing) | 26.75 | 0.00 | 0.00 | 26.75 |
| pin side | pin_arm_c | waits on pin_arm_b (passing) | 0.00 | 0.00 | 46.00 | 46.00 |
| pin side | pin_arm_c | work | 4.00 | 0.00 | 15.00 | 19.00 |
| **module side (module_arm_a)** | | all | 9.72 | 14.86 | 16.01 | 40.59 |
| **pin side** | | all | 141.67 | 99.25 | 113.66 | 354.58 |
| **stage span** | | | 151.39 | 114.11 | 129.66 | 395.17 |

## Bay 0: each stage's critical path (arm: what, from - to, s from the stage's opening)

### Stage 1: 8.42 -> 159.81 (151.39 s)

-    0.00 -   26.75 ( 26.75) pin_arm_c: wait on bolt_arm (passing)
-   26.75 -   33.58 (  6.83) pin_arm_c: take a pin magazine
-   33.58 -   35.57 (  1.99) pin_arm_c: swage 1/3
-   35.57 -   45.29 (  9.72) module_arm_a: set module 0
-   45.29 -   51.77 (  6.48) pin_arm_a: locate 0/0
-   51.77 -   54.14 (  2.38) pin_arm_a: pin 0/0
-   54.14 -   59.64 (  5.49) pin_arm_a: locate 0/2
-   59.64 -   62.00 (  2.37) pin_arm_a: pin 0/2
-   62.00 -   67.18 (  5.18) pin_arm_a: locate 0/3
-   67.18 -   69.58 (  2.40) pin_arm_a: pin 0/3
-   69.58 -   74.17 (  4.60) pin_arm_a: locate 0/1
-   74.17 -   76.17 (  2.00) pin_arm_a: pin 0/1
-   76.17 -   79.59 (  3.41) pin_arm_a: swage 0/1
-   79.59 -   84.57 (  4.98) pin_arm_a: swage 0/3
-   84.57 -   90.14 (  5.57) pin_arm_a: swage 0/2
-   90.14 -   96.55 (  6.41) pin_arm_a: swage 0/0
-   96.55 -  102.20 (  5.65) pin_arm_a: locate 1/0
-  102.20 -  104.56 (  2.36) pin_arm_a: pin 1/0
-  104.56 -  115.31 ( 10.75) pin_arm_a: wait on pin_arm_b (passing)
-  115.31 -  120.02 (  4.71) pin_arm_a: locate 1/2
-  120.02 -  122.44 (  2.41) pin_arm_a: pin 1/2
-  122.44 -  127.90 (  5.47) pin_arm_a: locate 1/3
-  127.90 -  130.37 (  2.47) pin_arm_a: pin 1/3
-  130.37 -  135.17 (  4.80) pin_arm_a: locate 1/1
-  135.17 -  137.17 (  2.00) pin_arm_a: pin 1/1
-  137.17 -  147.64 ( 10.47) pin_arm_b: swage 1/2
-  147.64 -  151.39 (  3.75) pin_arm_b: back to wait

### Stage 2: 167.43 -> 281.54 (114.11 s)

-    0.00 -    5.77 (  5.77) module_arm_a: take module 3
-    5.77 -   14.86 (  9.10) module_arm_a: set module 3
-   14.86 -   21.78 (  6.91) pin_arm_a: locate 3/0
-   21.78 -   24.19 (  2.42) pin_arm_a: pin 3/0
-   24.19 -   30.68 (  6.49) pin_arm_a: locate 3/2
-   30.68 -   33.09 (  2.41) pin_arm_a: pin 3/2
-   33.09 -   38.70 (  5.62) pin_arm_a: locate 3/3
-   38.70 -   41.12 (  2.42) pin_arm_a: pin 3/3
-   41.12 -   45.55 (  4.44) pin_arm_a: locate 3/1
-   45.55 -   47.55 (  2.00) pin_arm_a: pin 3/1
-   47.55 -   50.97 (  3.41) pin_arm_a: swage 3/1
-   50.97 -   55.82 (  4.85) pin_arm_a: swage 3/3
-   55.82 -   61.79 (  5.97) pin_arm_a: swage 3/2
-   61.79 -   68.60 (  6.81) pin_arm_a: swage 3/0
-   68.60 -   75.05 (  6.45) pin_arm_a: locate 4/0
-   75.05 -   77.47 (  2.41) pin_arm_a: pin 4/0
-   77.47 -   80.47 (  3.00) pin_arm_a: wait on pin_arm_b (passing)
-   80.47 -   85.71 (  5.24) pin_arm_a: locate 4/2
-   85.71 -   88.21 (  2.50) pin_arm_a: pin 4/2
-   88.21 -   93.67 (  5.47) pin_arm_a: locate 4/3
-   93.67 -   96.15 (  2.47) pin_arm_a: pin 4/3
-   96.15 -  101.40 (  5.26) pin_arm_a: locate 4/1
-  101.40 -  103.40 (  2.00) pin_arm_a: pin 4/1
-  103.40 -  106.84 (  3.44) pin_arm_a: swage 4/1
-  106.84 -  112.50 (  5.66) pin_arm_a: swage 4/0
-  112.50 -  114.11 (  1.61) pin_arm_a: back to wait

### Stage 3: 289.16 -> 418.83 (129.66 s)

-    0.00 -    5.80 (  5.80) module_arm_a: take module 6
-    5.80 -   16.01 ( 10.21) module_arm_a: set module 6
-   16.01 -   21.38 (  5.37) pin_arm_a: locate 6/0
-   21.38 -   23.79 (  2.41) pin_arm_a: pin 6/0
-   23.79 -   29.09 (  5.30) pin_arm_a: locate 6/2
-   29.09 -   31.53 (  2.44) pin_arm_a: pin 6/2
-   31.53 -   32.03 (  0.50) pin_arm_a: wait on module_arm_a (passing)
-   32.03 -   37.57 (  5.54) pin_arm_a: locate 6/3
-   37.57 -   40.01 (  2.44) pin_arm_a: pin 6/3
-   40.01 -   47.43 (  7.42) pin_arm_a: locate 6/1
-   47.43 -   49.86 (  2.42) pin_arm_a: pin 6/1
-   49.86 -   56.67 (  6.82) pin_arm_c: swage 6/1
-   56.67 -   74.17 ( 17.50) pin_arm_c: wait on pin_arm_b (passing)
-   74.17 -   80.00 (  5.83) pin_arm_c: swage 6/3
-   80.00 -  108.50 ( 28.50) pin_arm_c: wait on pin_arm_b (passing)
-  108.50 -  114.08 (  5.58) pin_arm_c: swage 7/3
-  114.08 -  119.33 (  5.25) pin_arm_c: swage 8/1
-  119.33 -  125.06 (  5.73) pin_arm_c: swage 8/3
-  125.06 -  129.66 (  4.60) pin_arm_c: back to wait

