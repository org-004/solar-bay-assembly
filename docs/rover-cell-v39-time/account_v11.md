# rover_cell_v11: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 215.355 s; plan one_bay_s 462.62 s, cycle_s 451.72 s

## Bay 0 (one_bay_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| first in + last out (tube_in, clamp; bay_out) | parameter file `exchange` | | | | 11.83 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + pin work / 2 + moves + tail) | cycle_bound `stage N window` | 66.21 | 62.18 | 62.18 | 190.56 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (group rail_arm) | plan path; cycle_bound head | 20.16 | 13.04 | 25.12 | 58.33 |
| bolt_arm (strap bolts) on the path | plan path | 8.57 | 10.25 | 8.57 | 27.39 |
| module_arm_a (module take, hold, set) on the path, less the floor's head where it is this arm's (group module_arm) | plan path; cycle_bound head | 8.29 | 2.56 | 2.72 | 13.58 |
| pin process on the path, less the floor's even split of the stage's holes | plan path; parameter file process_s | 10.00 | 10.00 | 10.00 | 30.00 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 4.96 | 5.00 | 5.35 | 15.32 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.30 | 17.41 | 15.81 | 47.52 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 8.70 | 10.90 | 6.24 | 25.84 |
| pin arms waiting on the path (on module_arm_a, on each other) | plan path | 5.00 | 6.00 | 16.00 | 27.00 |
| stage span (sum of the terms above) | plan events | 146.20 | 137.35 | 152.00 | 435.54 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **462.62** |

one_bay_s: plan 462.6161, terms 462.6161, difference 0.0000 s

floor of one bay: first in + last out + transfers + sum of w_s = 217.634 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + pin work / 2 + moves + tail) | cycle_bound `stage N window` | 66.21 | 62.18 | 62.18 | 190.56 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (group rail_arm) | plan path; cycle_bound head | 16.83 | 13.04 | 25.12 | 55.00 |
| bolt_arm (strap bolts) on the path | plan path | 8.57 | 10.25 | 8.57 | 27.39 |
| module_arm_a (module take, hold, set) on the path, less the floor's head where it is this arm's (group module_arm) | plan path; cycle_bound head | 8.39 | 2.51 | 9.59 | 20.48 |
| pin process on the path, less the floor's even split of the stage's holes | plan path; parameter file process_s | 10.00 | 10.00 | 3.33 | 23.33 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 4.96 | 5.00 | 4.02 | 13.99 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.30 | 17.41 | 14.83 | 46.54 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 8.70 | 10.90 | 7.61 | 27.21 |
| pin arms waiting on the path (on module_arm_a, on each other) | plan path | 4.75 | 4.17 | 13.50 | 22.42 |
| stage span (sum of the terms above) | plan events | 142.71 | 135.46 | 148.75 | 426.93 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **451.72** |

cycle_s: plan 451.7211, terms 451.7216, difference 0.0004 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 146.20 | 137.35 | 152.00 |
| 1 | 140.85 | 132.24 | 152.94 |
| 2 | 141.07 | 136.81 | 141.33 |
| floor w_s | 66.21 | 62.18 | 62.18 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| first rail take of a stage on the path (module_arm) | 17.51 | 12.51 | 12.51 | 14.17 |
| strap bolt on the path (the set waits for its rails' bolts) | 27.39 | 27.39 | 27.39 | 27.39 |
| pin moves slower than the time model | 25.84 | 25.84 | 29.95 | 27.21 |
| pin arm waiting for another arm to pass | 27.00 | 21.75 | 18.50 | 22.42 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 9.95 | 9.95 | 8.91 | 9.60 |
| module take on the path (module_arm_a) | 0.00 | 0.00 | 8.01 | 2.67 |

## Bay 0: each stage's critical path (arm: what, from - to, s from the stage's opening)

### Stage 1: 8.42 -> 154.61 (146.20 s)

-    0.00 -    5.84 (  5.84) module_arm: take rail 0
-    5.84 -   14.12 (  8.28) module_arm: set rail 0
-   14.12 -   15.87 (  1.75) module_arm: wait on bolt_arm (passing)
-   15.87 -   23.24 (  7.38) module_arm: take rail 1
-   23.24 -   30.45 (  7.21) module_arm: set rail 1
-   30.45 -   39.02 (  8.57) bolt_arm: bolt rail 1
-   39.02 -   47.32 (  8.29) module_arm_a: set module 0
-   47.32 -   53.45 (  6.13) pin_arm_a: locate 0/0
-   53.45 -   55.74 (  2.29) pin_arm_a: pin 0/0
-   55.74 -   61.40 (  5.66) pin_arm_a: locate 0/2
-   61.40 -   63.71 (  2.31) pin_arm_a: pin 0/2
-   63.71 -   68.92 (  5.21) pin_arm_a: locate 0/3
-   68.92 -   71.21 (  2.29) pin_arm_a: pin 0/3
-   71.21 -   75.77 (  4.56) pin_arm_a: locate 0/1
-   75.77 -   77.77 (  2.00) pin_arm_a: pin 0/1
-   77.77 -   81.06 (  3.29) pin_arm_a: swage 0/1
-   81.06 -   85.92 (  4.85) pin_arm_a: swage 0/3
-   85.92 -   90.42 (  4.50) pin_arm_a: wait on module_arm_a (passing)
-   90.42 -   95.88 (  5.46) pin_arm_a: swage 0/2
-   95.88 -  101.90 (  6.02) pin_arm_a: swage 0/0
-  101.90 -  107.70 (  5.80) pin_arm_a: locate 1/0
-  107.70 -  110.01 (  2.31) pin_arm_a: pin 1/0
-  110.01 -  110.51 (  0.50) pin_arm_a: wait on pin_arm_b (passing)
-  110.51 -  115.18 (  4.67) pin_arm_a: locate 1/2
-  115.18 -  117.47 (  2.29) pin_arm_a: pin 1/2
-  117.47 -  122.91 (  5.44) pin_arm_a: locate 1/3
-  122.91 -  125.22 (  2.31) pin_arm_a: pin 1/3
-  125.22 -  130.00 (  4.78) pin_arm_a: locate 1/1
-  130.00 -  132.00 (  2.00) pin_arm_a: pin 1/1
-  132.00 -  137.72 (  5.72) pin_arm_b: swage 1/3
-  137.72 -  143.53 (  5.81) pin_arm_b: swage 1/2
-  143.53 -  146.20 (  2.66) pin_arm_b: back to wait

### Stage 2: 162.23 -> 299.58 (137.35 s)

-    0.00 -    5.84 (  5.84) module_arm: take rail 4
-    5.84 -   13.04 (  7.21) module_arm: set rail 4
-   13.04 -   23.29 ( 10.25) bolt_arm: bolt rail 4
-   23.29 -   32.11 (  8.82) module_arm_a: set module 3
-   32.11 -   39.32 (  7.21) pin_arm_a: locate 3/0
-   39.32 -   41.61 (  2.29) pin_arm_a: pin 3/0
-   41.61 -   48.13 (  6.51) pin_arm_a: locate 3/2
-   48.13 -   50.42 (  2.29) pin_arm_a: pin 3/2
-   50.42 -   56.08 (  5.66) pin_arm_a: locate 3/3
-   56.08 -   58.37 (  2.29) pin_arm_a: pin 3/3
-   58.37 -   62.66 (  4.29) pin_arm_a: locate 3/1
-   62.66 -   64.66 (  2.00) pin_arm_a: pin 3/1
-   64.66 -   67.95 (  3.29) pin_arm_a: swage 3/1
-   67.95 -   73.95 (  6.00) pin_arm_a: wait on module_arm_a (passing)
-   73.95 -   78.54 (  4.58) pin_arm_a: swage 3/3
-   78.54 -   84.52 (  5.98) pin_arm_a: swage 3/2
-   84.52 -   91.28 (  6.75) pin_arm_a: swage 3/0
-   91.28 -   97.86 (  6.59) pin_arm_a: locate 4/0
-   97.86 -  100.15 (  2.29) pin_arm_a: pin 4/0
-  100.15 -  105.27 (  5.12) pin_arm_a: locate 4/2
-  105.27 -  107.60 (  2.33) pin_arm_a: pin 4/2
-  107.60 -  113.02 (  5.42) pin_arm_a: locate 4/3
-  113.02 -  115.33 (  2.31) pin_arm_a: pin 4/3
-  115.33 -  120.53 (  5.19) pin_arm_a: locate 4/1
-  120.53 -  122.53 (  2.00) pin_arm_a: pin 4/1
-  122.53 -  128.18 (  5.65) pin_arm_b: swage 4/3
-  128.18 -  133.85 (  5.67) pin_arm_b: swage 4/2
-  133.85 -  137.35 (  3.50) pin_arm_b: back to wait

### Stage 3: 307.20 -> 459.20 (152.00 s)

-    0.00 -    5.84 (  5.84) module_arm: take rail 7
-    5.84 -   12.59 (  6.75) module_arm: set rail 7
-   12.59 -   13.59 (  1.00) module_arm: wait on bolt_arm (passing)
-   13.59 -   19.44 (  5.85) module_arm: take rail 8
-   19.44 -   25.12 (  5.68) module_arm: set rail 8
-   25.12 -   33.70 (  8.57) bolt_arm: bolt rail 8
-   33.70 -   42.68 (  8.98) module_arm_a: set module 7
-   42.68 -   49.19 (  6.52) pin_arm_b: locate 7/0
-   49.19 -   51.55 (  2.35) pin_arm_b: pin 7/0
-   51.55 -   57.75 (  6.20) pin_arm_b: locate 7/2
-   57.75 -   60.05 (  2.31) pin_arm_b: pin 7/2
-   60.05 -   65.81 (  5.76) pin_arm_b: locate 7/3
-   65.81 -   68.10 (  2.29) pin_arm_b: pin 7/3
-   68.10 -   84.10 ( 16.00) pin_arm_b: wait on pin_arm_a (passing)
-   84.10 -   88.55 (  4.45) pin_arm_b: locate 7/1
-   88.55 -   90.87 (  2.32) pin_arm_b: pin 7/1
-   90.87 -   95.61 (  4.74) pin_arm_b: swage 7/3
-   95.61 -  101.30 (  5.69) pin_arm_b: swage 7/2
-  101.30 -  105.33 (  4.03) pin_arm_b: locate 8/0
-  105.33 -  107.63 (  2.30) pin_arm_b: pin 8/0
-  107.63 -  112.44 (  4.81) pin_arm_b: locate 8/2
-  112.44 -  114.73 (  2.29) pin_arm_b: pin 8/2
-  114.73 -  120.05 (  5.32) pin_arm_b: locate 8/3
-  120.05 -  122.36 (  2.31) pin_arm_b: pin 8/3
-  122.36 -  127.17 (  4.81) pin_arm_b: locate 8/1
-  127.17 -  129.17 (  2.00) pin_arm_b: pin 8/1
-  129.17 -  132.46 (  3.29) pin_arm_b: swage 8/1
-  132.46 -  137.58 (  5.12) pin_arm_b: swage 8/3
-  137.58 -  143.10 (  5.52) pin_arm_b: swage 8/2
-  143.10 -  148.21 (  5.11) pin_arm_b: swage 8/0
-  148.21 -  152.00 (  3.79) pin_arm_b: back to wait

