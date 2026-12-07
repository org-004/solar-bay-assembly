Chain (task 251): V1: lp h0 then h2 in series, then h3 and h1 in any order and at once; swages after all four lp. pin_arm_d placed as rover_cell_v15_dcb_h13r (its own poses from reach_dcb.json, wait pose and track; every arm's poses within its track there).

# rover_cell_v15_legs, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 39.36, bound 28.91, gap 10.45 | 98.76 (proven) | 0; 0 (-; -) | pin_arm_a 27 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 39.11, bound 28.44, gap 10.67 | 73.05 (proven) | 0; 0 (-; -) | pin_arm_a 29 s process; last step pin_arm_b swage 5/2 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 13.66, 7: 31.28, 8: 47.65 | 40.15, bound 29.35, gap 10.80 | 72.39 (proven) | 0; 0 (-; -) | pin_arm_a 27 s process; last step pin_arm_d swage 8/1 | 8.00 (pin_arm_b) | 24.00 |

Sum free: 118.62 (bound 86.70)

Sum as set: 244.19 (bound 244.19)

Sum process bound: 72.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0; plan: 1/1 1/3 2/3 3/1 3/3
- pin_arm_d: placed: 0/3 1/1 1/3 2/1 2/3 3/1 3/3

## Stage 1, free: 39.36 s

-    1.87 -    6.87 pin_arm_c lp 0/0 [checker]
-    2.02 -    7.02 pin_arm_a lp 1/0
-    2.25 -    7.25 pin_arm_b lp 2/0
-    8.63 -   13.63 pin_arm_c lp 0/2 [checker]
-    8.80 -   13.80 pin_arm_a lp 1/2
-    9.54 -   14.54 pin_arm_b lp 2/2
-   13.80 -   18.80 pin_arm_d lp 1/1 [placed]
-   15.14 -   20.14 pin_arm_c lp 0/1 [checker]
-   15.45 -   20.45 pin_arm_a lp 0/3
-   17.32 -   22.32 pin_arm_b lp 1/3 [checker]
-   20.45 -   25.45 pin_arm_d lp 2/3 [placed]
-   20.45 -   23.45 pin_arm_a swage 0/3
-   20.45 -   23.45 pin_arm_c swage 0/1 [checker]
-   23.93 -   28.93 pin_arm_b lp 2/1
-   25.00 -   28.00 pin_arm_c swage 1/3
-   25.10 -   28.10 pin_arm_a swage 1/2
-   27.09 -   30.09 pin_arm_d swage 1/1 [placed]
-   28.93 -   31.93 pin_arm_b swage 2/1
-   29.55 -   32.55 pin_arm_a swage 2/0
-   29.77 -   32.77 pin_arm_c swage 0/2 [checker]
-   31.74 -   34.74 pin_arm_d swage 2/3 [placed]
-   34.21 -   37.21 pin_arm_a swage 1/0
-   34.53 -   37.53 pin_arm_c swage 0/0 [checker]
-   34.55 -   37.55 pin_arm_b swage 2/2

## Stage 1, as set: 98.76 s

-   41.55 -   46.55 pin_arm_c lp 0/0 [checker]
-   48.32 -   53.32 pin_arm_c lp 0/2 [checker]
-   53.32 -   58.32 pin_arm_a lp 0/1
-   53.32 -   58.32 pin_arm_d lp 0/3 [placed]
-   58.32 -   61.32 pin_arm_a swage 0/1
-   58.32 -   61.32 pin_arm_c swage 0/0 [checker]
-   63.08 -   66.08 pin_arm_c swage 0/2 [checker]
-   63.67 -   68.67 pin_arm_a lp 2/0
-   68.05 -   71.05 pin_arm_c swage 0/3 [checker]
-   68.67 -   73.67 pin_arm_b lp 2/2
-   73.67 -   78.67 pin_arm_a lp 2/1
-   73.67 -   78.67 pin_arm_d lp 2/3 [placed]
-   78.28 -   83.28 pin_arm_c lp 1/0 [checker]
-   78.67 -   81.67 pin_arm_d swage 2/3 [placed]
-   80.45 -   83.45 pin_arm_b swage 2/0
-   83.28 -   88.28 pin_arm_a lp 1/2
-   83.88 -   86.88 pin_arm_d swage 2/1 [placed]
-   85.74 -   88.74 pin_arm_b swage 2/2
-   88.28 -   93.28 pin_arm_c lp 1/1
-   88.28 -   93.28 pin_arm_d lp 1/3 [placed]
-   93.28 -   96.28 pin_arm_b swage 1/2
-   93.28 -   96.28 pin_arm_a swage 1/0
-   93.28 -   96.28 pin_arm_c swage 1/1
-   93.28 -   96.28 pin_arm_d swage 1/3 [placed]

## Stage 2, free: 39.11 s

-    1.38 -    6.38 pin_arm_a lp 4/0
-    1.87 -    6.87 pin_arm_c lp 3/0 [checker]
-    2.18 -    7.18 pin_arm_b lp 5/0
-    7.44 -   12.44 pin_arm_a lp 3/2
-    9.40 -   14.40 pin_arm_b lp 5/2
-    9.49 -   14.49 pin_arm_c lp 4/2 [checker]
-   12.44 -   17.44 pin_arm_d lp 3/3 [placed]
-   14.42 -   19.42 pin_arm_a lp 3/1
-   16.54 -   21.54 pin_arm_c lp 4/3
-   16.97 -   21.97 pin_arm_b lp 5/1
-   19.42 -   22.42 pin_arm_a swage 3/1
-   19.92 -   24.92 pin_arm_d lp 5/3 [placed]
-   23.68 -   26.68 pin_arm_c swage 3/0 [checker]
-   23.93 -   28.93 pin_arm_a lp 4/1
-   24.92 -   27.92 pin_arm_b swage 5/0
-   24.92 -   27.92 pin_arm_d swage 5/3 [placed]
-   28.18 -   31.18 pin_arm_c swage 3/3 [checker]
-   28.93 -   31.93 pin_arm_a swage 4/1
-   29.42 -   32.42 pin_arm_b swage 4/2
-   30.06 -   33.06 pin_arm_d swage 4/3 [placed]
-   33.15 -   36.15 pin_arm_c swage 3/2 [checker]
-   34.27 -   37.27 pin_arm_a swage 4/0
-   34.41 -   37.41 pin_arm_d swage 5/1 [placed]
-   34.72 -   37.72 pin_arm_b swage 5/2

## Stage 2, as set: 73.05 s

-   13.60 -   18.59 pin_arm_c lp 3/0 [checker]
-   18.59 -   23.59 pin_arm_a lp 3/2
-   23.59 -   28.59 pin_arm_c lp 3/1 [checker]
-   23.59 -   28.59 pin_arm_d lp 3/3 [placed]
-   28.59 -   31.59 pin_arm_a swage 3/3
-   30.10 -   33.10 pin_arm_c swage 3/2 [checker]
-   32.99 -   35.99 pin_arm_a swage 3/1
-   36.16 -   41.16 pin_arm_c lp 5/0 [checker]
-   41.16 -   46.16 pin_arm_b lp 5/2
-   44.32 -   47.32 pin_arm_c swage 3/0 [checker]
-   46.16 -   51.16 pin_arm_a lp 5/1
-   46.16 -   51.16 pin_arm_d lp 5/3 [placed]
-   51.16 -   54.16 pin_arm_a swage 5/1
-   51.16 -   54.16 pin_arm_b swage 5/3
-   52.84 -   57.84 pin_arm_c lp 4/0 [checker]
-   55.63 -   58.63 pin_arm_b swage 5/0
-   57.84 -   62.84 pin_arm_a lp 4/2
-   60.85 -   63.85 pin_arm_b swage 5/2
-   62.84 -   67.83 pin_arm_c lp 4/1
-   62.84 -   67.83 pin_arm_d lp 4/3 [placed]
-   67.83 -   70.83 pin_arm_a swage 4/0
-   67.83 -   70.83 pin_arm_b swage 4/2
-   67.83 -   70.83 pin_arm_c swage 4/1
-   67.83 -   70.83 pin_arm_d swage 4/3 [placed]

## Stage 3, free: 40.15 s

-    2.23 -    7.22 pin_arm_a lp 7/0
-    2.69 -    7.69 pin_arm_c lp 6/0 [checker]
-    2.73 -    7.73 pin_arm_b lp 8/0
-    8.32 -   13.32 pin_arm_a lp 6/2
-    9.64 -   14.64 pin_arm_b lp 8/2
-   10.31 -   15.31 pin_arm_c lp 7/2 [checker]
-   13.32 -   18.32 pin_arm_d lp 6/3 [placed]
-   15.20 -   20.20 pin_arm_a lp 6/1
-   16.05 -   21.05 pin_arm_b lp 7/3
-   16.81 -   21.81 pin_arm_c lp 7/1 [checker]
-   20.20 -   23.20 pin_arm_a swage 6/1
-   20.20 -   23.20 pin_arm_d swage 6/3 [placed]
-   22.00 -   25.00 pin_arm_c swage 7/1 [checker]
-   22.65 -   27.65 pin_arm_b lp 8/1
-   25.08 -   28.08 pin_arm_a swage 6/2
-   25.55 -   30.55 pin_arm_d lp 8/3 [placed]
-   27.28 -   30.28 pin_arm_c swage 7/3
-   29.18 -   32.17 pin_arm_a swage 7/0
-   29.27 -   32.27 pin_arm_b swage 7/2
-   30.55 -   33.55 pin_arm_d swage 8/3 [placed]
-   32.97 -   35.97 pin_arm_c swage 8/0 [checker]
-   34.15 -   37.15 pin_arm_b swage 8/2
-   34.47 -   37.47 pin_arm_a swage 6/0
-   35.55 -   38.55 pin_arm_d swage 8/1 [placed]

## Stage 3, as set: 72.39 s

-   13.66 -   18.66 pin_arm_c lp 6/0 [checker]
-   18.66 -   23.66 pin_arm_a lp 6/2
-   23.66 -   28.66 pin_arm_d lp 6/1 [placed]
-   25.54 -   30.54 pin_arm_a lp 6/3
-   30.54 -   33.54 pin_arm_b swage 6/2
-   30.54 -   33.54 pin_arm_c swage 6/1
-   32.42 -   37.42 pin_arm_a lp 7/0
-   35.83 -   38.83 pin_arm_c swage 6/3
-   37.42 -   42.42 pin_arm_b lp 7/2
-   40.83 -   43.83 pin_arm_c swage 6/0 [checker]
-   42.42 -   47.42 pin_arm_a lp 7/1
-   42.42 -   47.42 pin_arm_d lp 7/3 [placed]
-   47.42 -   50.42 pin_arm_b swage 7/2
-   47.42 -   50.42 pin_arm_d swage 7/3 [placed]
-   47.65 -   52.65 pin_arm_c lp 8/0 [checker]
-   49.20 -   52.20 pin_arm_a swage 7/0
-   52.65 -   57.65 pin_arm_b lp 8/2
-   53.98 -   56.98 pin_arm_a swage 7/1
-   57.65 -   62.65 pin_arm_c lp 8/1
-   57.65 -   62.65 pin_arm_d lp 8/3 [placed]
-   62.65 -   65.65 pin_arm_b swage 8/2
-   62.65 -   65.65 pin_arm_d swage 8/3 [placed]
-   65.20 -   68.20 pin_arm_c swage 8/0 [checker]
-   67.66 -   70.66 pin_arm_d swage 8/1 [placed]
