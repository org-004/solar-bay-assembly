# rover_cell_v14_m8: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 162.277 s; plan one_bay_s 360.33 s, cycle_s 353.32 s

## Bay 0 (one_bay_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| first in + last out (tube_in, clamp; bay_out) | parameter file `exchange` | | | | 11.83 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 40.27 | 137.48 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 8.07 | -13.72 | 13.98 | 8.33 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 3.55 | 66.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 8.84 | 13.98 | 7.28 | 30.10 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.76 | 15.46 | 7.55 | 37.77 |
| pin moves against the time model (TOPP with the track lifted - model_s) | plan Segment.model_s; track_time free_s | 10.21 | 5.01 | 3.80 | 19.02 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 31.75 | 6.25 | 6.75 | 44.75 |
| stage span (sum of the terms above) | plan events | 137.89 | 112.19 | 83.18 | 333.26 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **360.33** |

one_bay_s: plan 360.3332, terms 360.3322, difference -0.0010 s

floor of one bay: first in + last out + transfers + sum of w_s = 164.554 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 40.27 | 137.48 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 8.61 | -1.67 |
| bolt_arm (strap bolts) on the path | plan path | 0.00 | 0.00 | 5.79 | 5.79 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 7.58 | -14.07 | -1.07 | -7.56 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 3.55 | 66.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 8.84 | 13.98 | 7.28 | 30.10 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.76 | 15.46 | 7.55 | 37.77 |
| pin moves against the time model (TOPP with the track lifted - model_s) | plan Segment.model_s; track_time free_s | 10.21 | 5.01 | 3.80 | 19.02 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 28.83 | 5.75 | 6.92 | 41.50 |
| stage span (sum of the terms above) | plan events | 134.49 | 111.34 | 82.69 | 328.52 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **353.32** |

cycle_s: plan 353.3156, terms 353.3150, difference -0.0006 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 137.89 | 112.19 | 83.18 |
| 1 | 132.85 | 111.02 | 82.86 |
| 2 | 132.72 | 110.82 | 82.04 |
| floor w_s | 47.55 | 49.66 | 40.27 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| pin arm waiting for another arm to pass | 44.75 | 39.75 | 40.00 | 41.50 |
| pin moves against the time model (track lifted) | 19.02 | 19.02 | 19.02 | 19.02 |
| track-limited seconds, every arm's moves | 0.00 | 0.00 | 0.00 | 0.00 |
| legs on the path above the leg law at full speed (d x (1 - scale)) | 7.32 | 6.89 | 6.94 | 7.05 |
| module_arm_a moves on the path | 27.49 | 14.80 | 14.11 | 18.80 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 0.75 | 0.75 | 0.75 | 0.75 |
| module take on the path (module_arm_a) | 18.64 | 5.52 | 5.24 | 9.80 |
| first module take of stages 2 and 3 on the path | 11.10 | 5.52 | 5.24 | 7.29 |
| first rail take of a stage on the path (module_arm) | 0.00 | 5.81 | 5.81 | 3.87 |
| strap bolt on the path (the set waits for its rails' bolts) | 0.00 | 8.68 | 8.68 | 5.79 |

## Bay 0: who holds each stage's critical path (s)

| side | arm | kind | stage 1 | stage 2 | stage 3 | bay 0 |
|---|---|---|---:|---:|---:|---:|
| module side (module_arm_a) | module_arm_a | moves and legs | 5.07 | 8.49 | 19.55 | 33.11 |
| module side (module_arm_a) | module_arm_a | waits on pin_arm_a (passing) | 0.00 | 0.00 | 2.25 | 2.25 |
| module side (module_arm_a) | module_arm_a | work | 3.00 | 5.00 | 10.00 | 18.00 |
| pin side | pin_arm_a | moves and legs | 28.58 | 34.45 | 6.40 | 69.43 |
| pin side | pin_arm_a | waits on module_arm_a (passing) | 0.00 | 6.00 | 0.00 | 6.00 |
| pin side | pin_arm_a | waits on pin_arm_b (passing) | 6.75 | 0.25 | 0.00 | 7.00 |
| pin side | pin_arm_a | waits on pin_arm_c (passing) | 0.00 | 0.00 | 3.50 | 3.50 |
| pin side | pin_arm_a | work | 52.00 | 58.00 | 6.00 | 116.00 |
| pin side | pin_arm_b | moves and legs | 5.80 | 0.00 | 12.23 | 18.03 |
| pin side | pin_arm_b | waits on pin_arm_a (passing) | 0.00 | 0.00 | 3.25 | 3.25 |
| pin side | pin_arm_b | work | 3.00 | 0.00 | 20.00 | 23.00 |
| pin side | pin_arm_c | moves and legs | 4.69 | 0.00 | 0.00 | 4.69 |
| pin side | pin_arm_c | waits on bolt_arm (passing) | 25.00 | 0.00 | 0.00 | 25.00 |
| pin side | pin_arm_c | work | 4.00 | 0.00 | 0.00 | 4.00 |
| **module side (module_arm_a)** | | all | 8.07 | 13.49 | 31.80 | 53.36 |
| **pin side** | | all | 129.82 | 98.70 | 51.37 | 279.90 |
| **stage span** | | | 137.89 | 112.19 | 83.18 | 333.26 |
