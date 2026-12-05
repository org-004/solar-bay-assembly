# rover_cell_v11_m8: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 196.700 s; plan one_bay_s 413.45 s, cycle_s 406.10 s

## Bay 0 (one_bay_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| first in + last out (tube_in, clamp; bay_out) | parameter file `exchange` | | | | 11.83 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + pin work / 2 + moves + tail) | cycle_bound `stage N window` | 66.21 | 62.18 | 43.52 | 171.91 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (group rail_arm) | plan path; cycle_bound head | 20.16 | 13.04 | 12.28 | 45.48 |
| bolt_arm (strap bolts) on the path | plan path | 8.57 | 10.25 | 9.49 | 28.31 |
| module_arm_a (module take, hold, set) on the path, less the floor's head where it is this arm's (group module_arm) | plan path; cycle_bound head | 8.29 | 2.56 | 21.50 | 32.35 |
| pin process on the path, less the floor's even split of the stage's holes | plan path; parameter file process_s | 10.00 | 10.00 | -6.00 | 14.00 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 4.94 | 5.00 | 1.13 | 11.08 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.43 | 17.41 | 9.02 | 40.87 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 11.88 | 10.63 | 6.11 | 28.62 |
| pin arms waiting on the path (on module_arm_a, on each other) | plan path | 4.00 | 6.50 | 3.25 | 13.75 |
| stage span (sum of the terms above) | plan events | 148.48 | 137.58 | 100.31 | 386.37 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **413.45** |

one_bay_s: plan 413.4470, terms 413.4470, difference 0.0000 s

floor of one bay: first in + last out + transfers + sum of w_s = 198.978 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + pin work / 2 + moves + tail) | cycle_bound `stage N window` | 66.21 | 62.18 | 43.52 | 171.90 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (group rail_arm) | plan path; cycle_bound head | 16.83 | 13.04 | 12.28 | 42.15 |
| bolt_arm (strap bolts) on the path | plan path | 8.57 | 10.25 | 9.49 | 28.31 |
| module_arm_a (module take, hold, set) on the path, less the floor's head where it is this arm's (group module_arm) | plan path; cycle_bound head | 8.29 | 2.70 | 21.62 | 32.62 |
| pin process on the path, less the floor's even split of the stage's holes | plan path; parameter file process_s | 10.00 | 10.00 | -6.00 | 14.00 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 4.94 | 5.00 | 1.13 | 11.08 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.43 | 17.41 | 9.02 | 40.87 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 11.88 | 10.63 | 6.11 | 28.62 |
| pin arms waiting on the path (on module_arm_a, on each other) | plan path | 3.67 | 4.67 | 3.42 | 11.75 |
| stage span (sum of the terms above) | plan events | 144.82 | 135.89 | 100.60 | 381.30 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **406.10** |

cycle_s: plan 406.0982, terms 406.0987, difference 0.0004 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 148.48 | 137.58 | 100.31 |
| 1 | 142.79 | 136.82 | 100.51 |
| 2 | 143.18 | 133.25 | 100.98 |
| floor w_s | 66.21 | 62.18 | 43.52 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| first rail take of a stage on the path (module_arm) | 17.51 | 12.51 | 12.51 | 14.17 |
| strap bolt on the path (the set waits for its rails' bolts) | 28.31 | 28.31 | 28.31 | 28.31 |
| pin moves slower than the time model | 28.62 | 28.62 | 28.62 | 28.62 |
| pin arm waiting for another arm to pass | 13.75 | 12.75 | 8.75 | 11.75 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 8.78 | 8.78 | 8.78 | 8.78 |
| module take on the path (module_arm_a) | 7.90 | 8.84 | 9.39 | 8.71 |

## Bay 0: each stage's critical path (arm: what, from - to, s from the stage's opening)

### Stage 1: 8.42 -> 156.90 (148.48 s)

-    0.00 -    5.84 (  5.84) module_arm: take rail 0
-    5.84 -   14.12 (  8.28) module_arm: set rail 0
-   14.12 -   15.87 (  1.75) module_arm: wait on bolt_arm (passing)
-   15.87 -   23.24 (  7.38) module_arm: take rail 1
-   23.24 -   30.45 (  7.21) module_arm: set rail 1
-   30.45 -   39.02 (  8.57) bolt_arm: bolt rail 1
-   39.02 -   47.32 (  8.29) module_arm_a: set module 0
-   47.32 -   52.98 (  5.66) pin_arm_a: locate 0/0
-   52.98 -   55.27 (  2.29) pin_arm_a: pin 0/0
-   55.27 -   60.94 (  5.67) pin_arm_a: locate 0/2
-   60.94 -   63.25 (  2.31) pin_arm_a: pin 0/2
-   63.25 -   68.57 (  5.32) pin_arm_a: locate 0/3
-   68.57 -   70.86 (  2.29) pin_arm_a: pin 0/3
-   70.86 -   75.42 (  4.56) pin_arm_a: locate 0/1
-   75.42 -   77.42 (  2.00) pin_arm_a: pin 0/1
-   77.42 -   80.71 (  3.29) pin_arm_a: swage 0/1
-   80.71 -   85.57 (  4.85) pin_arm_a: swage 0/3
-   85.57 -   89.57 (  4.00) pin_arm_a: wait on module_arm_a (passing)
-   89.57 -   95.34 (  5.77) pin_arm_a: swage 0/2
-   95.34 -  101.20 (  5.86) pin_arm_a: swage 0/0
-  101.20 -  106.16 (  4.96) pin_arm_a: locate 1/0
-  106.16 -  108.47 (  2.31) pin_arm_a: pin 1/0
-  108.47 -  114.63 (  6.16) pin_arm_a: locate 1/2
-  114.63 -  116.92 (  2.29) pin_arm_a: pin 1/2
-  116.92 -  122.56 (  5.64) pin_arm_a: locate 1/3
-  122.56 -  124.85 (  2.29) pin_arm_a: pin 1/3
-  124.85 -  132.83 (  7.98) pin_arm_a: locate 1/1
-  132.83 -  134.83 (  2.00) pin_arm_a: pin 1/1
-  134.83 -  140.55 (  5.72) pin_arm_b: swage 1/3
-  140.55 -  146.15 (  5.60) pin_arm_b: swage 1/2
-  146.15 -  148.48 (  2.33) pin_arm_b: back to wait

### Stage 2: 164.52 -> 302.10 (137.58 s)

-    0.00 -    5.84 (  5.84) module_arm: take rail 4
-    5.84 -   13.04 (  7.21) module_arm: set rail 4
-   13.04 -   23.29 ( 10.25) bolt_arm: bolt rail 4
-   23.29 -   32.11 (  8.82) module_arm_a: set module 3
-   32.11 -   39.26 (  7.15) pin_arm_a: locate 3/0
-   39.26 -   41.55 (  2.29) pin_arm_a: pin 3/0
-   41.55 -   48.07 (  6.51) pin_arm_a: locate 3/2
-   48.07 -   50.36 (  2.29) pin_arm_a: pin 3/2
-   50.36 -   56.02 (  5.66) pin_arm_a: locate 3/3
-   56.02 -   58.31 (  2.29) pin_arm_a: pin 3/3
-   58.31 -   62.60 (  4.29) pin_arm_a: locate 3/1
-   62.60 -   64.60 (  2.00) pin_arm_a: pin 3/1
-   64.60 -   67.89 (  3.29) pin_arm_a: swage 3/1
-   67.89 -   74.39 (  6.50) pin_arm_a: wait on module_arm_a (passing)
-   74.39 -   78.98 (  4.58) pin_arm_a: swage 3/3
-   78.98 -   84.96 (  5.98) pin_arm_a: swage 3/2
-   84.96 -   91.90 (  6.94) pin_arm_a: swage 3/0
-   91.90 -   98.49 (  6.59) pin_arm_a: locate 4/0
-   98.49 -  100.78 (  2.29) pin_arm_a: pin 4/0
-  100.78 -  105.90 (  5.12) pin_arm_a: locate 4/2
-  105.90 -  108.23 (  2.33) pin_arm_a: pin 4/2
-  108.23 -  113.65 (  5.42) pin_arm_a: locate 4/3
-  113.65 -  115.96 (  2.31) pin_arm_a: pin 4/3
-  115.96 -  121.15 (  5.19) pin_arm_a: locate 4/1
-  121.15 -  123.15 (  2.00) pin_arm_a: pin 4/1
-  123.15 -  128.80 (  5.65) pin_arm_b: swage 4/3
-  128.80 -  134.48 (  5.67) pin_arm_b: swage 4/2
-  134.48 -  137.58 (  3.10) pin_arm_b: back to wait

### Stage 3: 309.72 -> 410.03 (100.31 s)

-    0.00 -    5.84 (  5.84) module_arm: take rail 7
-    5.84 -   12.28 (  6.44) module_arm: set rail 7
-   12.28 -   21.77 (  9.49) bolt_arm: bolt rail 7
-   21.77 -   31.91 ( 10.14) module_arm_a: set module 6
-   31.91 -   39.81 (  7.90) module_arm_a: take module 7
-   39.81 -   40.56 (  0.75) module_arm_a: wait on pin_arm_a (passing)
-   40.56 -   49.53 (  8.97) module_arm_a: set module 7
-   49.53 -   52.78 (  3.25) pin_arm_b: wait on pin_arm_a (passing)
-   52.78 -   59.19 (  6.41) pin_arm_b: locate 7/0
-   59.19 -   61.54 (  2.35) pin_arm_b: pin 7/0
-   61.54 -   67.73 (  6.19) pin_arm_b: locate 7/2
-   67.73 -   70.03 (  2.31) pin_arm_b: pin 7/2
-   70.03 -   75.58 (  5.54) pin_arm_b: locate 7/3
-   75.58 -   77.86 (  2.29) pin_arm_b: pin 7/3
-   77.86 -   82.32 (  4.45) pin_arm_b: locate 7/1
-   82.32 -   84.63 (  2.32) pin_arm_b: pin 7/1
-   84.63 -   91.09 (  6.46) pin_arm_a: swage 7/1
-   91.09 -   96.96 (  5.88) pin_arm_a: swage 7/0
-   96.96 -  100.31 (  3.35) pin_arm_a: back to wait

