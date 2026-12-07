# rover_cell_v14: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 171.657 s; plan one_bay_s 393.85 s, cycle_s 386.95 s

## Bay 0 (one_bay_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| first in + last out (tube_in, clamp; bay_out) | parameter file `exchange` | | | | 11.83 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 49.66 | 146.86 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 26.83 | 0.00 | 16.54 |
| bolt_arm (strap bolts) on the path | plan path | 0.00 | 8.50 | 0.00 | 8.50 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 8.09 | -0.96 | -19.22 | -12.09 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 3.55 | 12.55 | 43.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 8.91 | 6.10 | 10.45 | 25.46 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.62 | 6.81 | 12.09 | 33.52 |
| pin moves against the time model (TOPP with the track lifted - model_s) | plan Segment.model_s; track_time free_s | 7.76 | 2.10 | 4.03 | 13.89 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 35.75 | 7.75 | 47.50 | 91.00 |
| stage span (sum of the terms above) | plan events | 139.39 | 110.34 | 117.05 | 366.78 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **393.85** |

one_bay_s: plan 393.8529, terms 393.8509, difference -0.0020 s

floor of one bay: first in + last out + transfers + sum of w_s = 173.934 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 49.66 | 146.86 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 8.94 | 0.00 | -1.34 |
| bolt_arm (strap bolts) on the path | plan path | 0.00 | 2.83 | 0.00 | 2.83 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 8.12 | -13.26 | -19.23 | -24.37 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 24.88 | 12.55 | 64.43 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 8.91 | 11.35 | 10.45 | 30.71 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.62 | 12.58 | 12.09 | 39.29 |
| pin moves against the time model (TOPP with the track lifted - model_s) | plan Segment.model_s; track_time free_s | 7.76 | 4.46 | 4.03 | 16.25 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 32.25 | 8.00 | 47.25 | 87.50 |
| stage span (sum of the terms above) | plan events | 135.92 | 109.45 | 116.78 | 362.16 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **386.95** |

cycle_s: plan 386.9530, terms 386.9515, difference -0.0016 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 139.39 | 110.34 | 117.05 |
| 1 | 134.23 | 109.16 | 117.25 |
| 2 | 134.13 | 108.86 | 116.06 |
| floor w_s | 47.55 | 49.66 | 49.66 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| pin arm waiting for another arm to pass | 91.00 | 86.25 | 85.25 | 87.50 |
| pin moves against the time model (track lifted) | 13.89 | 17.43 | 17.43 | 16.25 |
| track-limited seconds, every arm's moves | 0.00 | 0.00 | 0.00 | 0.00 |
| legs on the path above the leg law at full speed (d x (1 - scale)) | 5.84 | 7.26 | 7.26 | 6.79 |
| module_arm_a moves on the path | 25.24 | 14.02 | 13.44 | 17.57 |
| first rail take of a stage on the path (module_arm) | 5.81 | 0.00 | 0.00 | 1.94 |
| strap bolt on the path (the set waits for its rails' bolts) | 8.50 | 0.00 | 0.00 | 2.83 |
| module take on the path (module_arm_a) | 7.76 | 0.00 | 0.00 | 2.59 |
| first module take of stages 2 and 3 on the path | 7.76 | 0.00 | 0.00 | 2.59 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 1.95 | 1.95 | 1.95 | 1.95 |

## Bay 0: who holds each stage's critical path (s)

| side | arm | kind | stage 1 | stage 2 | stage 3 | bay 0 |
|---|---|---|---:|---:|---:|---:|
| bolts (bolt_arm) | bolt_arm | moves and legs | 0.00 | 2.50 | 0.00 | 2.50 |
| bolts (bolt_arm) | bolt_arm | work | 0.00 | 6.00 | 0.00 | 6.00 |
| module side (module_arm_a) | module_arm_a | moves and legs | 5.09 | 18.25 | 4.98 | 28.32 |
| module side (module_arm_a) | module_arm_a | work | 3.00 | 8.00 | 3.00 | 14.00 |
| pin side | pin_arm_a | moves and legs | 25.31 | 15.01 | 11.70 | 52.02 |
| pin side | pin_arm_a | waits on module_arm_a (passing) | 0.00 | 0.00 | 5.00 | 5.00 |
| pin side | pin_arm_a | waits on pin_arm_b (passing) | 10.75 | 7.75 | 0.00 | 18.50 |
| pin side | pin_arm_a | work | 52.00 | 26.00 | 20.00 | 98.00 |
| pin side | pin_arm_b | moves and legs | 6.53 | 0.00 | 0.00 | 6.53 |
| pin side | pin_arm_b | work | 3.00 | 0.00 | 0.00 | 3.00 |
| pin side | pin_arm_c | moves and legs | 4.71 | 0.00 | 14.87 | 19.58 |
| pin side | pin_arm_c | waits on bolt_arm (passing) | 25.00 | 0.00 | 0.00 | 25.00 |
| pin side | pin_arm_c | waits on pin_arm_b (passing) | 0.00 | 0.00 | 42.50 | 42.50 |
| pin side | pin_arm_c | work | 4.00 | 0.00 | 15.00 | 19.00 |
| rails (module_arm) | module_arm | moves and legs | 0.00 | 15.83 | 0.00 | 15.83 |
| rails (module_arm) | module_arm | waits on bolt_arm (passing) | 0.00 | 1.00 | 0.00 | 1.00 |
| rails (module_arm) | module_arm | work | 0.00 | 10.00 | 0.00 | 10.00 |
| **bolts (bolt_arm)** | | all | 0.00 | 8.50 | 0.00 | 8.50 |
| **module side (module_arm_a)** | | all | 8.09 | 26.25 | 7.98 | 42.32 |
| **pin side** | | all | 131.30 | 48.76 | 109.07 | 289.13 |
| **rails (module_arm)** | | all | 0.00 | 26.83 | 0.00 | 26.83 |
| **stage span** | | | 139.39 | 110.34 | 117.05 | 366.78 |
