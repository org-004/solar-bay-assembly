# rover_cell_v11_pt16: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 215.355 s; plan one_bay_s 453.61 s, cycle_s 446.79 s

## Bay 0 (one_bay_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| first in + last out (tube_in, clamp; bay_out) | parameter file `exchange` | | | | 11.83 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + pin work / 2 + moves + tail) | cycle_bound `stage N window` | 66.21 | 62.18 | 62.18 | 190.56 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (group rail_arm) | plan path; cycle_bound head | 20.16 | 13.04 | 25.12 | 58.33 |
| bolt_arm (strap bolts) on the path | plan path | 8.57 | 10.25 | 8.57 | 27.39 |
| module_arm_a (module take, hold, set) on the path, less the floor's head where it is this arm's (group module_arm) | plan path; cycle_bound head | 8.90 | 2.71 | 2.78 | 14.38 |
| pin process on the path, less the floor's even split of the stage's holes | plan path; parameter file process_s | 10.00 | 10.00 | 10.00 | 30.00 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 4.96 | 5.00 | 5.35 | 15.32 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.30 | 17.41 | 15.81 | 47.52 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 7.85 | 9.17 | 5.27 | 22.29 |
| pin arms waiting on the path (on module_arm_a, on each other) | plan path | 4.75 | 1.00 | 15.00 | 20.75 |
| stage span (sum of the terms above) | plan events | 145.70 | 130.77 | 150.08 | 426.54 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **453.61** |

one_bay_s: plan 453.6142, terms 453.6142, difference 0.0000 s

floor of one bay: first in + last out + transfers + sum of w_s = 217.634 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + pin work / 2 + moves + tail) | cycle_bound `stage N window` | 66.21 | 62.18 | 62.18 | 190.56 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (group rail_arm) | plan path; cycle_bound head | 16.83 | 13.04 | 25.12 | 55.00 |
| bolt_arm (strap bolts) on the path | plan path | 8.57 | 10.25 | 8.57 | 27.39 |
| module_arm_a (module take, hold, set) on the path, less the floor's head where it is this arm's (group module_arm) | plan path; cycle_bound head | 8.43 | 2.47 | 9.01 | 19.91 |
| pin process on the path, less the floor's even split of the stage's holes | plan path; parameter file process_s | 10.00 | 10.00 | 3.33 | 23.33 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 4.96 | 5.00 | 4.02 | 13.99 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.30 | 17.41 | 14.83 | 46.54 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 7.85 | 9.17 | 6.84 | 23.86 |
| pin arms waiting on the path (on module_arm_a, on each other) | plan path | 4.83 | 3.92 | 12.67 | 21.42 |
| stage span (sum of the terms above) | plan events | 141.97 | 133.44 | 146.58 | 422.00 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **446.79** |

cycle_s: plan 446.7926, terms 446.7931, difference 0.0004 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 145.70 | 130.77 | 150.08 |
| 1 | 139.95 | 134.21 | 150.53 |
| 2 | 140.28 | 135.36 | 139.13 |
| floor w_s | 66.21 | 62.18 | 62.18 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| first rail take of a stage on the path (module_arm) | 17.51 | 12.51 | 12.51 | 14.17 |
| strap bolt on the path (the set waits for its rails' bolts) | 27.39 | 27.39 | 27.39 | 27.39 |
| pin moves slower than the time model | 22.29 | 22.29 | 27.02 | 23.86 |
| pin arm waiting for another arm to pass | 20.75 | 24.75 | 18.75 | 21.42 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 8.80 | 8.80 | 8.35 | 8.65 |
| module take on the path (module_arm_a) | 0.00 | 0.00 | 8.96 | 2.99 |
