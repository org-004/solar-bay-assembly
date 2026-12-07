# rover_cell_v14: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 171.657 s; plan one_bay_s 387.65 s, cycle_s 379.97 s

## Bay 0 (one_bay_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| first in + last out (tube_in, clamp; bay_out) | parameter file `exchange` | | | | 11.83 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 49.66 | 146.86 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 8.09 | -13.72 | -13.65 | -19.28 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 12.55 | 75.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 8.91 | 13.98 | 10.45 | 33.34 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.62 | 15.46 | 12.09 | 42.17 |
| pin moves against the time model (TOPP with the track lifted - model_s) | plan Segment.model_s; track_time free_s | 7.76 | 5.65 | 4.03 | 17.43 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 28.00 | 3.50 | 43.75 | 75.25 |
| stage span (sum of the terms above) | plan events | 131.64 | 110.07 | 118.87 | 360.58 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **387.65** |

one_bay_s: plan 387.6540, terms 387.6520, difference -0.0020 s

floor of one bay: first in + last out + transfers + sum of w_s = 173.934 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 49.66 | 146.86 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 0.00 | 0.00 | -10.29 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 8.12 | -13.94 | -13.86 | -19.68 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 35.55 | 12.55 | 75.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 8.91 | 13.98 | 10.45 | 33.34 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.62 | 15.46 | 12.09 | 42.17 |
| pin moves against the time model (TOPP with the track lifted - model_s) | plan Segment.model_s; track_time free_s | 7.76 | 5.65 | 4.03 | 17.43 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 24.50 | 2.17 | 43.58 | 70.25 |
| stage span (sum of the terms above) | plan events | 128.17 | 108.52 | 118.49 | 355.18 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **379.97** |

cycle_s: plan 379.9740, terms 379.9725, difference -0.0016 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 131.64 | 110.07 | 118.87 |
| 1 | 127.23 | 107.72 | 118.88 |
| 2 | 125.63 | 107.77 | 117.72 |
| floor w_s | 47.55 | 49.66 | 49.66 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| pin arm waiting for another arm to pass | 75.25 | 68.50 | 67.00 | 70.25 |
| pin moves against the time model (track lifted) | 17.43 | 17.43 | 17.43 | 17.43 |
| track-limited seconds, every arm's moves | 0.00 | 0.00 | 0.00 | 0.00 |
| legs on the path above the leg law at full speed (d x (1 - scale)) | 7.76 | 7.83 | 7.92 | 7.84 |
| module_arm_a moves on the path | 18.47 | 18.44 | 17.13 | 18.01 |
| module take on the path (module_arm_a) | 10.99 | 10.94 | 10.32 | 10.75 |
| first module take of stages 2 and 3 on the path | 10.99 | 10.94 | 10.32 | 10.75 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 1.95 | 1.95 | 1.95 | 1.95 |

## Bay 0: who holds each stage's critical path (s)

| side | arm | kind | stage 1 | stage 2 | stage 3 | bay 0 |
|---|---|---|---:|---:|---:|---:|
| module side (module_arm_a) | module_arm_a | moves and legs | 5.09 | 8.49 | 8.55 | 22.13 |
| module side (module_arm_a) | module_arm_a | work | 3.00 | 5.00 | 5.00 | 13.00 |
| pin side | pin_arm_a | moves and legs | 25.31 | 35.09 | 11.70 | 72.10 |
| pin side | pin_arm_a | waits on module_arm_a (passing) | 3.00 | 3.50 | 1.25 | 7.75 |
| pin side | pin_arm_a | work | 52.00 | 58.00 | 20.00 | 130.00 |
| pin side | pin_arm_b | moves and legs | 6.53 | 0.00 | 0.00 | 6.53 |
| pin side | pin_arm_b | work | 3.00 | 0.00 | 0.00 | 3.00 |
| pin side | pin_arm_c | moves and legs | 4.71 | 0.00 | 14.87 | 19.58 |
| pin side | pin_arm_c | waits on bolt_arm (passing) | 25.00 | 0.00 | 0.00 | 25.00 |
| pin side | pin_arm_c | waits on pin_arm_b (passing) | 0.00 | 0.00 | 42.50 | 42.50 |
| pin side | pin_arm_c | work | 4.00 | 0.00 | 15.00 | 19.00 |
| **module side (module_arm_a)** | | all | 8.09 | 13.49 | 13.55 | 35.13 |
| **pin side** | | all | 123.55 | 96.59 | 105.32 | 325.45 |
| **stage span** | | | 131.64 | 110.07 | 118.87 | 360.58 |
