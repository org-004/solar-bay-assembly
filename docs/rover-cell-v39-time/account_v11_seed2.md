# rover_cell_v11: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 215.355 s; plan one_bay_s 461.03 s, cycle_s 447.05 s

## Bay 0 (one_bay_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| first in + last out (tube_in, clamp; bay_out) | parameter file `exchange` | | | | 11.83 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + pin work / 2 + moves + tail) | cycle_bound `stage N window` | 66.21 | 62.18 | 62.18 | 190.56 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (group rail_arm) | plan path; cycle_bound head | 20.16 | 13.04 | 25.12 | 58.33 |
| bolt_arm (strap bolts) on the path | plan path | 8.57 | 10.25 | 8.57 | 27.39 |
| module_arm_a (module take, hold, set) on the path, less the floor's head where it is this arm's (group module_arm) | plan path; cycle_bound head | 8.90 | 2.71 | 2.90 | 14.50 |
| pin process on the path, less the floor's even split of the stage's holes | plan path; parameter file process_s | 10.00 | 10.00 | 10.00 | 30.00 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 4.96 | 5.00 | 5.35 | 15.32 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.30 | 17.41 | 15.81 | 47.52 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 8.62 | 10.68 | 5.79 | 25.08 |
| pin arms waiting on the path (on module_arm_a, on each other) | plan path | 4.25 | 5.75 | 15.25 | 25.25 |
| stage span (sum of the terms above) | plan events | 145.97 | 137.02 | 150.97 | 433.95 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **461.03** |

one_bay_s: plan 461.0278, terms 461.0278, difference 0.0000 s

floor of one bay: first in + last out + transfers + sum of w_s = 217.634 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + pin work / 2 + moves + tail) | cycle_bound `stage N window` | 66.21 | 62.18 | 62.18 | 190.56 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (group rail_arm) | plan path; cycle_bound head | 16.83 | 13.04 | 25.12 | 55.00 |
| bolt_arm (strap bolts) on the path | plan path | 8.57 | 10.25 | 8.57 | 27.39 |
| module_arm_a (module take, hold, set) on the path, less the floor's head where it is this arm's (group module_arm) | plan path; cycle_bound head | 8.84 | 2.54 | 14.87 | 26.26 |
| pin process on the path, less the floor's even split of the stage's holes | plan path; parameter file process_s | 10.00 | 10.00 | -3.33 | 16.67 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 4.96 | 5.00 | 2.70 | 12.66 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.30 | 17.41 | 13.84 | 45.55 |
| pin moves slower than the time model (planned - model_s) | plan Segment.planned_s - model_s | 8.62 | 10.68 | 9.12 | 28.41 |
| pin arms waiting on the path (on module_arm_a, on each other) | plan path | 4.50 | 4.17 | 11.08 | 19.75 |
| stage span (sum of the terms above) | plan events | 142.83 | 135.27 | 144.15 | 422.25 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **447.05** |

cycle_s: plan 447.0473, terms 447.0477, difference 0.0004 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 145.97 | 137.02 | 150.97 |
| 1 | 141.38 | 132.21 | 140.33 |
| 2 | 141.14 | 136.58 | 141.16 |
| floor w_s | 66.21 | 62.18 | 62.18 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| first rail take of a stage on the path (module_arm) | 17.51 | 12.51 | 12.51 | 14.17 |
| strap bolt on the path (the set waits for its rails' bolts) | 27.39 | 27.39 | 27.39 | 27.39 |
| pin moves slower than the time model | 25.08 | 30.08 | 30.08 | 28.41 |
| pin arm waiting for another arm to pass | 25.25 | 15.25 | 18.75 | 19.75 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 9.09 | 8.47 | 8.47 | 8.68 |
| module take on the path (module_arm_a) | 0.00 | 8.35 | 8.96 | 5.77 |
