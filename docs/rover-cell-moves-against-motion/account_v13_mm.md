# rover_cell_v13_mm: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 171.657 s; plan one_bay_s 417.78 s, cycle_s 417.78 s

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
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 37.25 | 2.00 | 45.00 | 84.25 |
| stage span (sum of the terms above) | plan events | 149.84 | 113.29 | 127.58 | 390.70 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **417.78** |

one_bay_s: plan 417.7773, terms 417.7753, difference -0.0020 s

floor of one bay: first in + last out + transfers + sum of w_s = 173.934 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 49.66 | 146.86 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 9.78 | -12.31 | -11.71 | -14.24 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 12.55 | 75.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 9.21 | 14.16 | 10.67 | 34.03 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 16.52 | 16.02 | 14.57 | 47.11 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 12.82 | 8.22 | 6.85 | 27.89 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 37.25 | 2.00 | 45.00 | 84.25 |
| stage span (sum of the terms above) | plan events | 149.84 | 113.29 | 127.58 | 390.70 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **415.50** |

cycle_s: plan 417.7773, terms 415.4980, difference -2.2793 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 149.84 | 113.29 | 127.58 |
| floor w_s | 47.55 | 49.66 | 49.66 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| pin arm waiting for another arm to pass | 84.25 | 84.25 |
| pin moves slower than the time model | 27.89 | 27.89 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 9.81 | 9.81 |
| module take on the path (module_arm_a) | 11.50 | 11.50 |

## Bay 0: who holds each stage's critical path (s)

| side | arm | kind | stage 1 | stage 2 | stage 3 | bay 0 |
|---|---|---|---:|---:|---:|---:|
| module side (module_arm_a) | module_arm_a | moves and legs | 6.78 | 9.90 | 10.49 | 27.17 |
| module side (module_arm_a) | module_arm_a | work | 3.00 | 5.00 | 5.00 | 13.00 |
| pin side | pin_arm_a | moves and legs | 27.99 | 38.39 | 13.20 | 79.58 |
| pin side | pin_arm_a | waits on module_arm_a (passing) | 0.00 | 0.00 | 0.75 | 0.75 |
| pin side | pin_arm_a | waits on pin_arm_b (passing) | 10.50 | 2.00 | 0.00 | 12.50 |
| pin side | pin_arm_a | work | 52.00 | 58.00 | 20.00 | 130.00 |
| pin side | pin_arm_b | moves and legs | 10.90 | 0.00 | 0.00 | 10.90 |
| pin side | pin_arm_b | work | 3.00 | 0.00 | 0.00 | 3.00 |
| pin side | pin_arm_c | moves and legs | 4.92 | 0.00 | 18.89 | 23.81 |
| pin side | pin_arm_c | waits on bolt_arm (passing) | 26.75 | 0.00 | 0.00 | 26.75 |
| pin side | pin_arm_c | waits on pin_arm_b (passing) | 0.00 | 0.00 | 44.25 | 44.25 |
| pin side | pin_arm_c | work | 4.00 | 0.00 | 15.00 | 19.00 |
| **module side (module_arm_a)** | | all | 9.78 | 14.90 | 15.49 | 40.17 |
| **pin side** | | all | 140.06 | 98.39 | 112.09 | 350.54 |
| **stage span** | | | 149.84 | 113.29 | 127.58 | 390.70 |
