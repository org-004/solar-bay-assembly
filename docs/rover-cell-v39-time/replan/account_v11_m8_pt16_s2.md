# rover_cell_v11_m8_pt16: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 196.700 s; plan one_bay_s 404.41 s, cycle_s 399.94 s

## Bay 0 (one_bay_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| first in + last out (tube_in, clamp; bay_out) | parameter file `exchange` | | | | 11.83 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + pin work / 2 + moves + tail) | cycle_bound `stage N window` | 66.21 | 62.18 | 43.52 | 171.91 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (group rail_arm) | plan path; cycle_bound head | 20.16 | 13.04 | 12.28 | 45.48 |
| bolt_arm (strap bolts) on the path | plan path | 8.57 | 10.25 | 9.49 | 28.31 |
| module_arm_a (module take, hold, set) on the path, less the floor's head where it is this arm's (group module_arm) | plan path; cycle_bound head | 8.90 | 2.71 | 20.95 | 32.55 |
| pin process on the path, less the floor's even split of the stage's holes | plan path; parameter file process_s | 10.00 | 10.00 | -6.00 | 14.00 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 4.94 | 5.00 | 1.13 | 11.08 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.43 | 17.41 | 9.02 | 40.87 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 9.18 | 8.86 | 5.36 | 23.39 |
| pin arms waiting on the path (on module_arm_a, on each other) | plan path | 4.00 | 2.50 | 3.25 | 9.75 |
| stage span (sum of the terms above) | plan events | 146.39 | 131.95 | 99.00 | 377.34 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **404.41** |

one_bay_s: plan 404.4142, terms 404.4142, difference -0.0000 s

floor of one bay: first in + last out + transfers + sum of w_s = 198.978 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + pin work / 2 + moves + tail) | cycle_bound `stage N window` | 66.21 | 62.18 | 43.52 | 171.90 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (group rail_arm) | plan path; cycle_bound head | 16.83 | 13.04 | 12.28 | 42.15 |
| bolt_arm (strap bolts) on the path | plan path | 8.57 | 10.25 | 9.49 | 28.31 |
| module_arm_a (module take, hold, set) on the path, less the floor's head where it is this arm's (group module_arm) | plan path; cycle_bound head | 8.89 | 2.15 | 20.73 | 31.77 |
| pin process on the path, less the floor's even split of the stage's holes | plan path; parameter file process_s | 10.00 | 10.00 | -6.00 | 14.00 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 4.94 | 5.00 | 1.13 | 11.08 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.43 | 17.41 | 9.02 | 40.87 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 9.18 | 8.86 | 5.36 | 23.39 |
| pin arms waiting on the path (on module_arm_a, on each other) | plan path | 3.50 | 4.92 | 3.25 | 11.67 |
| stage span (sum of the terms above) | plan events | 142.55 | 133.81 | 98.78 | 375.14 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **399.94** |

cycle_s: plan 399.9393, terms 399.9398, difference 0.0004 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 146.39 | 131.95 | 99.00 |
| 1 | 140.02 | 134.79 | 99.05 |
| 2 | 141.23 | 134.70 | 98.31 |
| floor w_s | 66.21 | 62.18 | 43.52 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| first rail take of a stage on the path (module_arm) | 17.51 | 12.51 | 12.51 | 14.17 |
| strap bolt on the path (the set waits for its rails' bolts) | 28.31 | 28.31 | 28.31 | 28.31 |
| pin moves slower than the time model | 23.39 | 23.39 | 23.39 | 23.39 |
| pin arm waiting for another arm to pass | 9.75 | 12.00 | 13.25 | 11.67 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 7.88 | 7.88 | 7.88 | 7.88 |
| module take on the path (module_arm_a) | 8.28 | 9.09 | 8.41 | 8.59 |
