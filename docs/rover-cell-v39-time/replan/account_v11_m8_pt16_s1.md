# rover_cell_v11_m8_pt16: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 196.700 s; plan one_bay_s 409.88 s, cycle_s 404.42 s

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
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 9.97 | 10.44 | 5.14 | 25.56 |
| pin arms waiting on the path (on module_arm_a, on each other) | plan path | 3.75 | 6.00 | 3.50 | 13.25 |
| stage span (sum of the terms above) | plan events | 146.33 | 136.89 | 99.59 | 382.81 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **409.88** |

one_bay_s: plan 409.8833, terms 409.8833, difference -0.0000 s

floor of one bay: first in + last out + transfers + sum of w_s = 198.978 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + pin work / 2 + moves + tail) | cycle_bound `stage N window` | 66.21 | 62.18 | 43.52 | 171.90 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (group rail_arm) | plan path; cycle_bound head | 16.83 | 13.04 | 12.28 | 42.15 |
| bolt_arm (strap bolts) on the path | plan path | 8.57 | 10.25 | 9.49 | 28.31 |
| module_arm_a (module take, hold, set) on the path, less the floor's head where it is this arm's (group module_arm) | plan path; cycle_bound head | 8.13 | 2.70 | 21.59 | 32.42 |
| pin process on the path, less the floor's even split of the stage's holes | plan path; parameter file process_s | 10.00 | 10.00 | -6.00 | 14.00 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 4.94 | 5.00 | 1.13 | 11.08 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.43 | 17.41 | 9.02 | 40.87 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 9.97 | 10.44 | 5.14 | 25.56 |
| pin arms waiting on the path (on module_arm_a, on each other) | plan path | 4.00 | 5.92 | 3.42 | 13.33 |
| stage span (sum of the terms above) | plan events | 143.08 | 136.95 | 99.60 | 379.62 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **404.42** |

cycle_s: plan 404.4183, terms 404.4187, difference 0.0004 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 146.33 | 136.89 | 99.59 |
| 1 | 141.63 | 136.89 | 99.54 |
| 2 | 141.27 | 137.06 | 99.66 |
| floor w_s | 66.21 | 62.18 | 43.52 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| first rail take of a stage on the path (module_arm) | 17.51 | 12.51 | 12.51 | 14.17 |
| strap bolt on the path (the set waits for its rails' bolts) | 28.31 | 28.31 | 28.31 | 28.31 |
| pin moves slower than the time model | 25.56 | 25.56 | 25.56 | 25.56 |
| pin arm waiting for another arm to pass | 13.25 | 13.75 | 13.00 | 13.33 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 8.28 | 8.28 | 8.28 | 8.28 |
| module take on the path (module_arm_a) | 7.90 | 8.84 | 9.09 | 8.61 |
