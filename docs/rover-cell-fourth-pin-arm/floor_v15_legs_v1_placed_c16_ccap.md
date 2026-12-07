Chain (task 251): V1: lp h0 then h2 in series, then h3 and h1 in any order and at once; swages after all four lp. R5: 888 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_d_50mm.json). pin_arm_d placed as rover_cell_v15_dcb_h13r (its own poses from reach_dcb.json, wait pose and track; every arm's poses within its track there; pin_arm_c's track at most 0.40).

# rover_cell_v15_legs, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 39.36, bound 29.17, gap 10.19 | 98.76 (proven) | 0; 0 (-; -) | pin_arm_c 27 s process; last step pin_arm_b swage 2/2 | 8.00 (pin_arm_b) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 39.11, bound 28.88, gap 10.23 | 73.05 (proven) | 0; 0 (-; -) | pin_arm_a 27 s process; last step pin_arm_b swage 5/2 | 8.00 (pin_arm_b) | 24.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 13.66, 7: 31.28, 8: 47.65 | 41.32, bound 33.66, gap 7.66 | 79.81 (proven) | 0; 0 (-; -) | pin_arm_a 29 s process; last step pin_arm_b swage 8/2 | 24.00 (pin_arm_b) | 24.00 |

Sum free: 119.80 (bound 91.72)

Sum as set: 251.62 (bound 251.62)

Sum process bound: 72.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0; plan: 1/1 1/3 2/3 3/1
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
-   24.80 -   27.80 pin_arm_a swage 1/0
-   25.00 -   28.00 pin_arm_c swage 1/3
-   28.00 -   31.00 pin_arm_d swage 1/1 [placed]
-   28.93 -   31.93 pin_arm_b swage 2/1
-   29.58 -   32.58 pin_arm_a swage 1/2
-   29.77 -   32.77 pin_arm_c swage 0/2 [checker]
-   32.65 -   35.65 pin_arm_d swage 2/3 [placed]
-   34.03 -   37.03 pin_arm_a swage 2/0
-   34.53 -   37.53 pin_arm_c swage 0/0 [checker]
-   34.55 -   37.55 pin_arm_b swage 2/2

## Stage 1, as set: 98.76 s

-   41.55 -   46.55 pin_arm_a lp 0/0
-   46.55 -   51.55 pin_arm_c lp 0/2 [checker]
-   51.55 -   56.55 pin_arm_a lp 0/1
-   51.55 -   56.55 pin_arm_d lp 0/3 [placed]
-   56.55 -   59.55 pin_arm_c swage 0/1 [checker]
-   58.21 -   61.21 pin_arm_a swage 0/0
-   62.62 -   65.62 pin_arm_a swage 0/3
-   63.67 -   68.67 pin_arm_c lp 2/0 [checker]
-   67.15 -   70.15 pin_arm_a swage 0/2
-   68.67 -   73.67 pin_arm_b lp 2/2
-   73.67 -   78.67 pin_arm_a lp 2/1
-   73.67 -   78.67 pin_arm_d lp 2/3 [placed]
-   78.28 -   83.28 pin_arm_c lp 1/0 [checker]
-   78.67 -   81.67 pin_arm_b swage 2/2
-   78.67 -   81.67 pin_arm_d swage 2/3 [placed]
-   83.28 -   88.28 pin_arm_a lp 1/2
-   83.88 -   86.88 pin_arm_d swage 2/1 [placed]
-   85.64 -   88.64 pin_arm_b swage 2/0
-   88.28 -   93.28 pin_arm_c lp 1/1
-   88.28 -   93.28 pin_arm_d lp 1/3 [placed]
-   93.28 -   96.28 pin_arm_b swage 1/2
-   93.33 -   96.33 pin_arm_a swage 1/0
-   93.49 -   96.49 pin_arm_c swage 1/1
-   93.49 -   96.49 pin_arm_d swage 1/3 [placed]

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
-   23.83 -   28.83 pin_arm_c lp 4/1
-   24.40 -   27.40 pin_arm_a swage 3/0
-   24.92 -   27.92 pin_arm_b swage 5/0
-   24.92 -   27.92 pin_arm_d swage 5/3 [placed]
-   28.83 -   31.83 pin_arm_c swage 4/1
-   29.42 -   32.42 pin_arm_b swage 4/2
-   29.83 -   32.83 pin_arm_a swage 4/0
-   30.06 -   33.06 pin_arm_d swage 4/3 [placed]
-   33.83 -   36.83 pin_arm_c swage 3/3 [checker]
-   33.89 -   36.89 pin_arm_a swage 3/2
-   34.41 -   37.41 pin_arm_d swage 5/1 [placed]
-   34.72 -   37.72 pin_arm_b swage 5/2

## Stage 2, as set: 73.05 s

-   13.60 -   18.59 pin_arm_a lp 3/0
-   18.59 -   23.59 pin_arm_c lp 3/2 [checker]
-   23.59 -   28.59 pin_arm_a lp 3/3
-   25.10 -   30.10 pin_arm_c lp 3/1 [checker]
-   30.10 -   33.10 pin_arm_c swage 3/1 [checker]
-   33.10 -   36.10 pin_arm_d swage 3/3 [placed]
-   35.06 -   38.06 pin_arm_c swage 3/0 [checker]
-   36.16 -   41.16 pin_arm_a lp 5/0
-   39.83 -   42.83 pin_arm_c swage 3/2 [checker]
-   41.16 -   46.16 pin_arm_b lp 5/2
-   46.16 -   51.16 pin_arm_d lp 5/3 [placed]
-   46.16 -   51.16 pin_arm_a lp 5/1
-   51.16 -   54.16 pin_arm_b swage 5/1
-   52.84 -   57.84 pin_arm_c lp 4/0 [checker]
-   53.38 -   56.38 pin_arm_d swage 5/3 [placed]
-   56.73 -   59.73 pin_arm_b swage 5/2
-   57.84 -   62.84 pin_arm_a lp 4/2
-   61.95 -   64.95 pin_arm_b swage 5/0
-   62.84 -   67.83 pin_arm_c lp 4/1
-   62.84 -   67.83 pin_arm_d lp 4/3 [placed]
-   67.83 -   70.83 pin_arm_b swage 4/2
-   67.84 -   70.84 pin_arm_c swage 4/1
-   67.84 -   70.84 pin_arm_d swage 4/3 [placed]
-   68.39 -   71.39 pin_arm_a swage 4/0

## Stage 3, free: 41.32 s

-    2.23 -    7.22 pin_arm_a lp 7/0
-    2.69 -    7.69 pin_arm_c lp 6/0 [checker]
-    2.73 -    7.73 pin_arm_b lp 8/0
-    8.32 -   13.32 pin_arm_a lp 6/2
-    8.85 -   13.85 pin_arm_b lp 7/2
-   13.32 -   18.32 pin_arm_d lp 6/1 [placed]
-   13.85 -   18.85 pin_arm_c lp 7/3
-   15.10 -   20.09 pin_arm_a lp 7/1
-   15.73 -   20.73 pin_arm_b lp 8/2
-   20.09 -   23.09 pin_arm_d swage 7/3 [placed]
-   20.73 -   25.73 pin_arm_c lp 8/1
-   21.43 -   26.43 pin_arm_a lp 6/3
-   22.30 -   25.30 pin_arm_b swage 7/1
-   25.84 -   30.84 pin_arm_d lp 8/3 [placed]
-   26.43 -   29.43 pin_arm_a swage 6/3
-   26.95 -   29.95 pin_arm_b swage 7/2
-   28.89 -   31.89 pin_arm_c swage 6/1
-   30.84 -   33.84 pin_arm_d swage 8/3 [placed]
-   31.07 -   34.07 pin_arm_b swage 8/0
-   31.31 -   34.31 pin_arm_a swage 7/0
-   34.44 -   37.44 pin_arm_c swage 6/0 [checker]
-   35.40 -   38.40 pin_arm_a swage 6/2
-   35.85 -   38.85 pin_arm_d swage 8/1 [placed]
-   35.98 -   38.98 pin_arm_b swage 8/2

## Stage 3, as set: 79.81 s

-   13.66 -   18.66 pin_arm_a lp 6/0
-   18.66 -   23.66 pin_arm_b lp 6/2
-   23.66 -   28.66 pin_arm_a lp 6/1
-   23.66 -   28.66 pin_arm_d lp 6/3 [placed]
-   28.66 -   31.66 pin_arm_b swage 6/2
-   28.66 -   31.66 pin_arm_c swage 6/1
-   31.66 -   34.66 pin_arm_a swage 6/3
-   33.16 -   38.16 pin_arm_b lp 7/0
-   37.29 -   40.29 pin_arm_a swage 6/0
-   40.31 -   45.31 pin_arm_b lp 7/2
-   45.31 -   50.31 pin_arm_a lp 7/1
-   45.31 -   50.31 pin_arm_c lp 7/3
-   47.65 -   52.65 pin_arm_b lp 8/0
-   50.31 -   53.31 pin_arm_c swage 7/3
-   53.31 -   56.31 pin_arm_d swage 7/1 [placed]
-   54.56 -   59.56 pin_arm_b lp 8/2
-   56.31 -   59.31 pin_arm_c swage 7/0 [checker]
-   59.56 -   64.56 pin_arm_d lp 8/3 [placed]
-   61.44 -   64.44 pin_arm_b swage 7/2
-   64.56 -   69.56 pin_arm_c lp 8/1
-   69.56 -   72.56 pin_arm_b swage 8/0
-   69.56 -   72.56 pin_arm_d swage 8/3 [placed]
-   72.56 -   75.56 pin_arm_c swage 8/1
-   74.47 -   77.47 pin_arm_b swage 8/2
