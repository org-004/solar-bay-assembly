# rover_cell_v13_m8_mm: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 162.277 s; plan one_bay_s 384.25 s, cycle_s 384.25 s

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
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 32.25 | 6.25 | 6.50 | 45.00 |
| stage span (sum of the terms above) | plan events | 149.11 | 117.53 | 90.53 | 357.17 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **384.25** |

one_bay_s: plan 384.2460, terms 384.2450, difference -0.0010 s

floor of one bay: first in + last out + transfers + sum of w_s = 164.554 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 40.27 | 137.48 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 9.78 | -12.31 | 16.76 | 14.23 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 3.55 | 66.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 9.14 | 14.16 | 7.58 | 30.87 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 16.66 | 16.02 | 9.17 | 41.84 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 17.02 | 8.21 | 6.70 | 31.94 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 32.25 | 6.25 | 6.50 | 45.00 |
| stage span (sum of the terms above) | plan events | 149.11 | 117.53 | 90.53 | 357.17 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **381.97** |

cycle_s: plan 384.2460, terms 381.9677, difference -2.2783 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 149.11 | 117.53 | 90.53 |
| floor w_s | 47.55 | 49.66 | 40.27 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| pin arm waiting for another arm to pass | 45.00 | 45.00 |
| pin moves slower than the time model | 31.94 | 31.94 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 8.13 | 8.13 |
| module take on the path (module_arm_a) | 20.60 | 20.60 |

## Bay 0: who holds each stage's critical path (s)

| side | arm | kind | stage 1 | stage 2 | stage 3 | bay 0 |
|---|---|---|---:|---:|---:|---:|
| module side (module_arm_a) | module_arm_a | moves and legs | 6.78 | 9.90 | 24.58 | 41.26 |
| module side (module_arm_a) | module_arm_a | work | 3.00 | 5.00 | 10.00 | 18.00 |
| pin side | pin_arm_a | moves and legs | 30.96 | 38.38 | 10.01 | 79.35 |
| pin side | pin_arm_a | waits on pin_arm_b (passing) | 5.50 | 6.25 | 0.00 | 11.75 |
| pin side | pin_arm_a | waits on pin_arm_c (passing) | 0.00 | 0.00 | 3.50 | 3.50 |
| pin side | pin_arm_a | work | 52.00 | 58.00 | 6.00 | 116.00 |
| pin side | pin_arm_b | moves and legs | 12.21 | 0.00 | 13.43 | 25.64 |
| pin side | pin_arm_b | waits on pin_arm_a (passing) | 0.00 | 0.00 | 3.00 | 3.00 |
| pin side | pin_arm_b | work | 3.00 | 0.00 | 20.00 | 23.00 |
| pin side | pin_arm_c | moves and legs | 4.92 | 0.00 | 0.00 | 4.92 |
| pin side | pin_arm_c | waits on bolt_arm (passing) | 26.75 | 0.00 | 0.00 | 26.75 |
| pin side | pin_arm_c | work | 4.00 | 0.00 | 0.00 | 4.00 |
| **module side (module_arm_a)** | | all | 9.78 | 14.90 | 34.58 | 59.26 |
| **pin side** | | all | 139.33 | 102.63 | 55.95 | 297.91 |
| **stage span** | | | 149.11 | 117.53 | 90.53 | 357.17 |
