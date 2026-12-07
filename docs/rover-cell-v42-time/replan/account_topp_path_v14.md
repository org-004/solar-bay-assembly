# rover_cell_v14: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 171.657 s; plan one_bay_s 397.36 s, cycle_s 389.38 s

## Bay 0 (one_bay_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| first in + last out (tube_in, clamp; bay_out) | parameter file `exchange` | | | | 11.83 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 49.66 | 146.86 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 8.07 | -13.72 | -13.65 | -19.30 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 12.55 | 75.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 8.91 | 13.98 | 10.45 | 33.34 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.62 | 15.46 | 12.09 | 42.17 |
| pin moves against the time model (TOPP with the track lifted - model_s) | plan Segment.model_s; track_time free_s | 7.57 | 5.07 | 4.02 | 16.65 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 36.50 | 6.00 | 43.25 | 85.75 |
| stage span (sum of the terms above) | plan events | 139.92 | 112.00 | 118.35 | 370.28 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **397.35** |

one_bay_s: plan 397.3550, terms 397.3530, difference -0.0020 s

floor of one bay: first in + last out + transfers + sum of w_s = 173.934 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 49.66 | 146.86 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 7.86 | -14.11 | -13.92 | -20.16 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 12.55 | 75.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 8.91 | 13.98 | 10.45 | 33.34 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.62 | 15.46 | 12.09 | 42.17 |
| pin moves against the time model (TOPP with the track lifted - model_s) | plan Segment.model_s; track_time free_s | 7.57 | 5.07 | 4.02 | 16.65 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 33.17 | 4.50 | 43.25 | 80.92 |
| stage span (sum of the terms above) | plan events | 136.38 | 110.11 | 118.09 | 364.59 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **389.38** |

cycle_s: plan 389.3850, terms 389.3834, difference -0.0016 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 139.92 | 112.00 | 118.35 |
| 1 | 134.68 | 109.29 | 118.45 |
| 2 | 134.55 | 109.05 | 117.46 |
| floor w_s | 47.55 | 49.66 | 49.66 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| pin arm waiting for another arm to pass | 85.75 | 78.50 | 78.50 | 80.92 |
| pin moves against the time model (track lifted) | 16.65 | 16.65 | 16.65 | 16.65 |
| track-limited seconds, every arm's moves | 0.00 | 0.00 | 0.00 | 0.00 |
| legs on the path above the leg law at full speed (d x (1 - scale)) | 7.76 | 7.83 | 7.92 | 7.84 |
| module_arm_a moves on the path | 18.45 | 17.81 | 16.35 | 17.54 |
| module take on the path (module_arm_a) | 10.99 | 10.83 | 10.32 | 10.71 |
| first module take of stages 2 and 3 on the path | 10.99 | 10.83 | 10.32 | 10.71 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 1.95 | 1.95 | 1.95 | 1.95 |

## Bay 0: who holds each stage's critical path (s)

| side | arm | kind | stage 1 | stage 2 | stage 3 | bay 0 |
|---|---|---|---:|---:|---:|---:|
| module side (module_arm_a) | module_arm_a | moves and legs | 5.07 | 8.49 | 8.55 | 22.11 |
| module side (module_arm_a) | module_arm_a | work | 3.00 | 5.00 | 5.00 | 13.00 |
| pin side | pin_arm_a | moves and legs | 25.27 | 34.52 | 11.69 | 71.48 |
| pin side | pin_arm_a | waits on module_arm_a (passing) | 0.00 | 6.00 | 1.25 | 7.25 |
| pin side | pin_arm_a | waits on pin_arm_b (passing) | 11.50 | 0.00 | 0.00 | 11.50 |
| pin side | pin_arm_a | work | 52.00 | 58.00 | 20.00 | 130.00 |
| pin side | pin_arm_b | moves and legs | 6.39 | 0.00 | 0.00 | 6.39 |
| pin side | pin_arm_b | work | 3.00 | 0.00 | 0.00 | 3.00 |
| pin side | pin_arm_c | moves and legs | 4.69 | 0.00 | 14.86 | 19.55 |
| pin side | pin_arm_c | waits on bolt_arm (passing) | 25.00 | 0.00 | 0.00 | 25.00 |
| pin side | pin_arm_c | waits on pin_arm_b (passing) | 0.00 | 0.00 | 42.00 | 42.00 |
| pin side | pin_arm_c | work | 4.00 | 0.00 | 15.00 | 19.00 |
| **module side (module_arm_a)** | | all | 8.07 | 13.49 | 13.55 | 35.11 |
| **pin side** | | all | 131.85 | 98.52 | 104.81 | 335.18 |
| **stage span** | | | 139.92 | 112.00 | 118.35 | 370.28 |
