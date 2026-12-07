Chain (task 251): V1: lp h0 then h2 in series, then h3 and h1 in any order and at once; swages after all four lp. pin_arm_d placed as rover_cell_v15_dcb_h13r_m8 (its own poses from reach_dcb.json, wait pose and track; every arm's poses within its track there).

# rover_cell_v15_legs_m8, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 39.48, bound 28.91, gap 10.57 | 98.76 (proven) | 0; 0 (-; -) | pin_arm_a 27 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 39.38, bound 28.54, gap 10.84 | 73.05 (proven) | 0; 0 (-; -) | pin_arm_a 29 s process; last step pin_arm_a swage 3/2 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2) | 6: 14.09, 7: 31.63 | 30.17 (proven) | 52.74 (proven) | 0; 0 (-; -) | pin_arm_a 21 s process; last step pin_arm_a swage 6/0 | 0.00 (pin_arm_a) | 16.00 |

Sum free: 109.03 (bound 87.62)

Sum as set: 224.55 (bound 224.55)

Sum process bound: 64.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3
- pin_arm_d: placed: 0/3 1/1 1/3 2/1 2/3

## Stage 1, free: 39.48 s

-    1.87 -    6.87 pin_arm_c lp 0/0 [checker]
-    2.02 -    7.02 pin_arm_a lp 1/0
-    2.25 -    7.25 pin_arm_b lp 2/0
-    8.35 -   13.35 pin_arm_a lp 0/2
-    9.49 -   14.49 pin_arm_c lp 1/2 [checker]
-    9.54 -   14.54 pin_arm_b lp 2/2
-   14.49 -   19.49 pin_arm_d lp 1/3 [placed]
-   15.01 -   20.01 pin_arm_a lp 1/1
-   16.63 -   21.63 pin_arm_b lp 2/3
-   17.24 -   22.24 pin_arm_c lp 0/3 [checker]
-   20.01 -   23.01 pin_arm_a swage 1/1
-   20.01 -   23.01 pin_arm_d swage 1/3 [placed]
-   23.84 -   26.84 pin_arm_b swage 1/2
-   24.36 -   29.36 pin_arm_d lp 2/1 [placed]
-   24.38 -   29.38 pin_arm_c lp 0/1 [checker]
-   24.53 -   27.53 pin_arm_a swage 1/0
-   29.36 -   32.36 pin_arm_b swage 2/0
-   29.36 -   32.36 pin_arm_d swage 2/1 [placed]
-   29.38 -   32.38 pin_arm_a swage 0/3
-   29.56 -   32.56 pin_arm_c swage 0/1 [checker]
-   33.79 -   36.79 pin_arm_a swage 0/0
-   34.07 -   37.07 pin_arm_c swage 0/2 [checker]
-   34.58 -   37.58 pin_arm_d swage 2/3 [placed]
-   34.66 -   37.66 pin_arm_b swage 2/2

## Stage 1, as set: 98.76 s

-   41.55 -   46.55 pin_arm_c lp 0/0 [checker]
-   46.55 -   51.55 pin_arm_a lp 0/2
-   51.55 -   56.55 pin_arm_d lp 0/3 [placed]
-   52.94 -   57.94 pin_arm_a lp 0/1
-   59.61 -   62.61 pin_arm_a swage 0/3
-   63.67 -   68.67 pin_arm_c lp 2/0 [checker]
-   64.13 -   67.13 pin_arm_a swage 0/2
-   68.52 -   71.52 pin_arm_a swage 0/1
-   68.67 -   73.67 pin_arm_b lp 2/2
-   73.18 -   76.18 pin_arm_a swage 0/0
-   73.67 -   78.67 pin_arm_c lp 2/1 [checker]
-   73.67 -   78.67 pin_arm_d lp 2/3 [placed]
-   78.28 -   83.28 pin_arm_a lp 1/0
-   78.67 -   81.67 pin_arm_d swage 2/3 [placed]
-   80.17 -   83.17 pin_arm_c swage 2/2 [checker]
-   83.28 -   88.28 pin_arm_b lp 1/2
-   83.88 -   86.88 pin_arm_d swage 2/1 [placed]
-   84.94 -   87.94 pin_arm_a swage 2/0
-   88.28 -   93.28 pin_arm_c lp 1/1
-   88.28 -   93.28 pin_arm_d lp 1/3 [placed]
-   93.28 -   96.28 pin_arm_a swage 1/0
-   93.28 -   96.28 pin_arm_b swage 1/2
-   93.28 -   96.28 pin_arm_c swage 1/1
-   93.28 -   96.28 pin_arm_d swage 1/3 [placed]

## Stage 2, free: 39.38 s

-    1.38 -    6.38 pin_arm_a lp 4/0
-    1.87 -    6.87 pin_arm_c lp 3/0 [checker]
-    2.25 -    7.25 pin_arm_b lp 5/0
-    7.44 -   12.44 pin_arm_a lp 3/2
-    8.84 -   13.84 pin_arm_b lp 4/2
-   13.84 -   18.84 pin_arm_c lp 4/3
-   13.84 -   18.84 pin_arm_d lp 4/1 [placed]
-   14.33 -   19.33 pin_arm_a lp 3/3
-   15.74 -   20.74 pin_arm_b lp 5/2
-   18.84 -   21.84 pin_arm_c swage 4/3
-   18.84 -   21.84 pin_arm_d swage 4/1 [placed]
-   20.72 -   25.72 pin_arm_a lp 3/1
-   22.57 -   27.57 pin_arm_b lp 5/3
-   23.89 -   26.89 pin_arm_c swage 4/2 [checker]
-   24.26 -   29.26 pin_arm_d lp 5/1 [placed]
-   25.72 -   28.72 pin_arm_a swage 3/1
-   29.26 -   32.26 pin_arm_d swage 5/1 [placed]
-   29.40 -   32.40 pin_arm_b swage 5/2
-   29.51 -   32.51 pin_arm_c swage 3/0 [checker]
-   30.70 -   33.70 pin_arm_a swage 4/0
-   34.02 -   37.02 pin_arm_c swage 3/3 [checker]
-   34.02 -   37.02 pin_arm_b swage 5/0
-   34.47 -   37.47 pin_arm_d swage 5/3 [placed]
-   34.76 -   37.76 pin_arm_a swage 3/2

## Stage 2, as set: 73.05 s

-   13.60 -   18.59 pin_arm_a lp 3/0
-   18.59 -   23.59 pin_arm_c lp 3/2 [checker]
-   23.59 -   28.59 pin_arm_a lp 3/1
-   23.59 -   28.59 pin_arm_d lp 3/3 [placed]
-   28.59 -   31.59 pin_arm_c swage 3/0 [checker]
-   33.36 -   36.36 pin_arm_c swage 3/2 [checker]
-   36.16 -   41.16 pin_arm_a lp 5/0
-   41.16 -   46.16 pin_arm_b lp 5/2
-   42.94 -   45.94 pin_arm_a swage 3/1
-   46.16 -   51.16 pin_arm_c lp 5/3
-   46.16 -   51.16 pin_arm_d lp 5/1 [placed]
-   51.16 -   54.16 pin_arm_b swage 5/2
-   51.16 -   54.16 pin_arm_c swage 5/3
-   51.16 -   54.16 pin_arm_d swage 5/1 [placed]
-   52.84 -   57.84 pin_arm_a lp 4/0
-   57.18 -   60.18 pin_arm_c swage 3/3 [checker]
-   57.84 -   62.84 pin_arm_b lp 4/2
-   60.13 -   63.13 pin_arm_a swage 5/0
-   62.84 -   67.83 pin_arm_c lp 4/1
-   62.84 -   67.83 pin_arm_d lp 4/3 [placed]
-   67.83 -   70.83 pin_arm_a swage 4/0
-   67.83 -   70.83 pin_arm_b swage 4/2
-   67.83 -   70.83 pin_arm_c swage 4/1
-   67.83 -   70.83 pin_arm_d swage 4/3 [placed]

## Stage 3, free: 30.17 s

-    1.38 -    6.38 pin_arm_a lp 6/0
-    2.18 -    7.18 pin_arm_b lp 7/0
-    7.18 -   12.18 pin_arm_c lp 7/2 [checker]
-    8.61 -   13.61 pin_arm_a lp 6/2
-   12.18 -   17.18 pin_arm_b lp 7/1
-   13.61 -   18.61 pin_arm_d lp 6/3 [placed]
-   14.31 -   19.31 pin_arm_c lp 7/3
-   15.49 -   20.49 pin_arm_a lp 6/1
-   19.31 -   22.31 pin_arm_b swage 7/2
-   19.31 -   22.31 pin_arm_c swage 7/3
-   19.96 -   22.96 pin_arm_d swage 7/1 [placed]
-   20.49 -   23.49 pin_arm_a swage 6/1
-   24.31 -   27.31 pin_arm_d swage 6/3 [placed]
-   24.32 -   27.32 pin_arm_c swage 6/2 [checker]
-   24.46 -   27.46 pin_arm_b swage 7/0
-   25.27 -   28.27 pin_arm_a swage 6/0

## Stage 3, as set: 52.74 s

-   14.09 -   19.09 pin_arm_c lp 6/0 [checker]
-   19.09 -   24.09 pin_arm_b lp 6/2
-   24.09 -   29.09 pin_arm_a lp 6/3
-   24.09 -   29.09 pin_arm_c lp 6/1
-   29.09 -   32.09 pin_arm_b swage 6/2
-   29.09 -   32.09 pin_arm_c swage 6/1
-   29.09 -   32.09 pin_arm_d swage 6/3 [placed]
-   31.63 -   36.63 pin_arm_a lp 7/0
-   36.63 -   41.63 pin_arm_b lp 7/2
-   38.92 -   41.92 pin_arm_a swage 6/0
-   41.63 -   46.63 pin_arm_c lp 7/3
-   41.63 -   46.63 pin_arm_d lp 7/1 [placed]
-   46.63 -   49.63 pin_arm_a swage 7/0
-   46.63 -   49.63 pin_arm_b swage 7/2
-   46.63 -   49.63 pin_arm_c swage 7/3
-   46.63 -   49.63 pin_arm_d swage 7/1 [placed]
