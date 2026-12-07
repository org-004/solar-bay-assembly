# rover_cell_v14_m8: from cycle_bound's floor to the plan

floor (cycle_bound bound_s) 162.277 s; plan one_bay_s 359.92 s, cycle_s 352.71 s

## Bay 0 (one_bay_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| first in + last out (tube_in, clamp; bay_out) | parameter file `exchange` | | | | 11.83 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 40.27 | 137.48 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 26.83 | 12.92 | 29.46 |
| bolt_arm (strap bolts) on the path | plan path | 0.00 | 8.57 | 8.68 | 17.25 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 8.09 | -0.96 | -9.69 | -2.55 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 3.55 | 3.55 | 34.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 8.84 | 6.10 | 7.28 | 22.22 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.75 | 6.81 | 7.55 | 29.12 |
| pin moves against the time model (TOPP with the track lifted - model_s) | plan Segment.model_s; track_time free_s | 10.59 | 1.99 | 4.20 | 16.78 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 31.75 | 10.50 | 6.75 | 49.00 |
| stage span (sum of the terms above) | plan events | 138.28 | 113.05 | 81.52 | 332.85 |
| transfers beyond the least | plan events | | | | -0.00 |
| **one_bay_s** | sum of the rows |  | | | **359.92** |

one_bay_s: plan 359.9240, terms 359.9230, difference -0.0010 s

floor of one bay: first in + last out + transfers + sum of w_s = 164.554 s

## Three bays, the mean (cycle_s)

| term | source | stage 1 | stage 2 | stage 3 | total |
|---|---|---:|---:|---:|---:|
| exchange share (first_in + last_out + 2 between) / 3 | cycle_bound `exchange share` | | | | 9.56 |
| transfers between stages (two, at the least transfer) | cycle_bound `stages` | | | | 15.24 |
| floor w_s: cycle_bound's stage term (head + work / arms + moves + tail) | cycle_bound `stage N window` | 47.55 | 49.66 | 40.27 | 137.48 |
| module_arm (rails: take, set) on the path, less the floor's head where it is this arm's (rail_arm) | plan path; cycle_bound head | -10.29 | 8.94 | 12.92 | 11.58 |
| bolt_arm (strap bolts) on the path | plan path | 0.00 | 2.86 | 8.68 | 11.54 |
| module_arm_a (module take, hold, set) on the path, less the floor's head, work and moves where they are this arm's (group module_arm) | plan path; cycle_bound | 7.59 | -13.40 | -10.04 | -15.85 |
| pin process on the path, less the floor's even split of the stage's holes over the pin arms, or the floor's tail after the last set | plan path; process_s; cycle_bound | 27.00 | 24.88 | 3.55 | 55.43 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound work less process | 8.84 | 11.35 | 7.28 | 27.47 |
| pin moves at the time model (settle out), less the floor's moves | plan Segment.model_s; cycle_bound moves | 14.75 | 12.58 | 7.55 | 34.88 |
| pin moves against the time model (TOPP with the track lifted - model_s) | plan Segment.model_s; track_time free_s | 10.59 | 4.35 | 4.20 | 19.14 |
| pin arms waiting on the path (for another arm to pass, or on its step) | plan path | 28.83 | 10.67 | 6.75 | 46.25 |
| stage span (sum of the terms above) | plan events | 134.86 | 111.89 | 81.16 | 327.91 |
| transfers beyond the least | plan events | | | | -0.00 |
| **cycle_s** | sum of the rows |  | | | **352.71** |

cycle_s: plan 352.7099, terms 352.7094, difference -0.0006 s

## Stage spans per bay (s)

| bay | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| 0 | 138.28 | 113.05 | 81.52 |
| 1 | 133.22 | 111.52 | 81.01 |
| 2 | 133.09 | 111.10 | 80.95 |
| floor w_s | 47.55 | 49.66 | 40.27 |

## Pieces of the path a lever would remove (s; re-timed from the plan's step durations)

| piece | bay 0 | bay 1 | bay 2 | mean (cycle_s) |
|---|---:|---:|---:|---:|
| pin arm waiting for another arm to pass | 49.00 | 45.00 | 44.75 | 46.25 |
| pin moves against the time model (track lifted) | 16.78 | 20.33 | 20.33 | 19.14 |
| track-limited seconds, every arm's moves | 0.00 | 0.00 | 0.00 | 0.00 |
| legs on the path above the leg law at full speed (d x (1 - scale)) | 5.19 | 6.61 | 6.61 | 6.14 |
| module_arm_a moves on the path | 25.39 | 12.54 | 12.17 | 16.70 |
| first rail take of a stage on the path (module_arm) | 11.62 | 5.81 | 5.81 | 7.75 |
| strap bolt on the path (the set waits for its rails' bolts) | 17.25 | 8.68 | 8.68 | 11.54 |
| module take on the path (module_arm_a) | 7.76 | 0.00 | 0.00 | 2.59 |
| first module take of stages 2 and 3 on the path | 7.76 | 0.00 | 0.00 | 2.59 |
| pin arm back to its wait pose at a stage's end (transfer, bay_out wait) | 0.74 | 0.74 | 0.74 | 0.74 |

## Bay 0: who holds each stage's critical path (s)

| side | arm | kind | stage 1 | stage 2 | stage 3 | bay 0 |
|---|---|---|---:|---:|---:|---:|
| bolts (bolt_arm) | bolt_arm | moves and legs | 0.00 | 2.57 | 2.68 | 5.25 |
| bolts (bolt_arm) | bolt_arm | work | 0.00 | 6.00 | 6.00 | 12.00 |
| module side (module_arm_a) | module_arm_a | moves and legs | 5.09 | 18.25 | 5.14 | 28.47 |
| module side (module_arm_a) | module_arm_a | work | 3.00 | 8.00 | 3.00 | 14.00 |
| pin side | pin_arm_a | moves and legs | 28.74 | 14.90 | 6.40 | 50.04 |
| pin side | pin_arm_a | waits on pin_arm_b (passing) | 6.75 | 10.50 | 0.00 | 17.25 |
| pin side | pin_arm_a | waits on pin_arm_c (passing) | 0.00 | 0.00 | 3.75 | 3.75 |
| pin side | pin_arm_a | work | 52.00 | 26.00 | 6.00 | 84.00 |
| pin side | pin_arm_b | moves and legs | 5.99 | 0.00 | 12.63 | 18.63 |
| pin side | pin_arm_b | waits on pin_arm_a (passing) | 0.00 | 0.00 | 3.00 | 3.00 |
| pin side | pin_arm_b | work | 3.00 | 0.00 | 20.00 | 23.00 |
| pin side | pin_arm_c | moves and legs | 4.71 | 0.00 | 0.00 | 4.71 |
| pin side | pin_arm_c | waits on bolt_arm (passing) | 25.00 | 0.00 | 0.00 | 25.00 |
| pin side | pin_arm_c | work | 4.00 | 0.00 | 0.00 | 4.00 |
| rails (module_arm) | module_arm | moves and legs | 0.00 | 15.83 | 7.92 | 23.75 |
| rails (module_arm) | module_arm | waits on bolt_arm (passing) | 0.00 | 1.00 | 0.00 | 1.00 |
| rails (module_arm) | module_arm | work | 0.00 | 10.00 | 5.00 | 15.00 |
| **bolts (bolt_arm)** | | all | 0.00 | 8.57 | 8.68 | 17.25 |
| **module side (module_arm_a)** | | all | 8.09 | 26.25 | 8.14 | 42.47 |
| **pin side** | | all | 130.19 | 51.40 | 51.78 | 233.37 |
| **rails (module_arm)** | | all | 0.00 | 26.83 | 12.92 | 39.75 |
| **stage span** | | | 138.28 | 113.05 | 81.52 | 332.85 |
