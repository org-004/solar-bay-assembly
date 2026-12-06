# rover_cell_v13, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 2 workers, interleaved, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 48.96, bound 33.49, gap 15.47 | 123.99 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 48.27, bound 33.37, gap 14.90 | 96.34 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_b swage 5/2 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 49.72, bound 33.39, gap 16.34 | 86.35 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_b swage 8/3 | 0.00 (pin_arm_a) | 32.00 |

Sum free: 146.95 (bound 100.25)

Sum as set: 306.68 (bound 306.68)

Sum process bound: 96.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 48.96 s

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.09 -    7.09 pin_arm_a lp 1/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    8.57 -   13.57 pin_arm_a lp 0/2
-    9.68 -   14.68 pin_arm_c lp 1/2 [checker]
-    9.76 -   14.76 pin_arm_b lp 2/2
-   15.25 -   20.25 pin_arm_a lp 0/3
-   16.85 -   21.85 pin_arm_c lp 1/3
-   17.00 -   22.00 pin_arm_b lp 2/3
-   22.06 -   27.06 pin_arm_a lp 0/1
-   24.26 -   29.26 pin_arm_c lp 1/1
-   24.28 -   29.28 pin_arm_b lp 2/1
-   29.26 -   32.26 pin_arm_c swage 1/1
-   29.28 -   32.28 pin_arm_b swage 2/1
-   29.44 -   32.44 pin_arm_a swage 1/3
-   34.25 -   37.25 pin_arm_a swage 1/2
-   34.27 -   37.27 pin_arm_b swage 2/0
-   34.51 -   37.51 pin_arm_c swage 0/1 [checker]
-   39.01 -   42.01 pin_arm_b swage 2/3
-   39.05 -   42.05 pin_arm_a swage 0/3
-   39.13 -   42.13 pin_arm_c swage 0/2 [checker]
-   43.55 -   46.55 pin_arm_a swage 1/0
-   44.02 -   47.02 pin_arm_c swage 0/0 [checker]
-   44.21 -   47.21 pin_arm_b swage 2/2

## Stage 1, as set: 123.99 s

-   45.76 -   50.76 pin_arm_c lp 0/0 [checker]
-   50.76 -   55.76 pin_arm_a lp 0/2
-   57.44 -   62.44 pin_arm_a lp 0/3
-   62.44 -   67.44 pin_arm_c lp 0/1 [checker]
-   67.44 -   70.44 pin_arm_a swage 0/3
-   67.44 -   70.44 pin_arm_c swage 0/1 [checker]
-   77.01 -   82.01 pin_arm_a lp 2/0
-   82.01 -   87.01 pin_arm_b lp 2/2
-   83.77 -   86.77 pin_arm_a swage 0/0
-   87.01 -   92.01 pin_arm_c lp 2/3
-   92.01 -   97.01 pin_arm_b lp 2/1
-   94.25 -   99.25 pin_arm_a lp 1/0
-   97.01 -  100.01 pin_arm_b swage 2/1
-   99.25 -  104.25 pin_arm_c lp 1/2 [checker]
-  100.73 -  103.73 pin_arm_a swage 0/2
-  104.25 -  109.25 pin_arm_b lp 1/3 [checker]
-  106.50 -  109.50 pin_arm_c swage 2/0 [checker]
-  109.25 -  114.25 pin_arm_a lp 1/1
-  111.38 -  114.38 pin_arm_c swage 2/2 [checker]
-  111.69 -  114.69 pin_arm_b swage 2/3
-  114.25 -  117.25 pin_arm_a swage 1/1
-  117.39 -  120.39 pin_arm_c swage 1/3
-  117.65 -  120.65 pin_arm_b swage 1/2
-  118.91 -  121.91 pin_arm_a swage 1/0

## Stage 2, free: 48.27 s

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    2.24 -    7.24 pin_arm_b lp 5/0
-    8.82 -   13.82 pin_arm_c lp 3/2 [checker]
-    8.82 -   13.82 pin_arm_a lp 4/2
-    9.62 -   14.62 pin_arm_b lp 5/2
-   15.75 -   20.75 pin_arm_a lp 3/3
-   15.95 -   20.95 pin_arm_c lp 4/3
-   16.86 -   21.86 pin_arm_b lp 5/3
-   22.29 -   27.29 pin_arm_a lp 3/1
-   23.35 -   28.35 pin_arm_c lp 4/1
-   24.06 -   29.06 pin_arm_b lp 5/1
-   27.29 -   30.29 pin_arm_a swage 3/1
-   28.35 -   31.35 pin_arm_c swage 4/1
-   29.06 -   32.06 pin_arm_b swage 5/1
-   32.59 -   35.59 pin_arm_a swage 4/3
-   33.48 -   36.48 pin_arm_c swage 3/2 [checker]
-   34.05 -   37.05 pin_arm_b swage 5/0
-   37.63 -   40.63 pin_arm_a swage 4/2
-   38.57 -   41.57 pin_arm_c swage 3/3 [checker]
-   38.63 -   41.63 pin_arm_b swage 5/3
-   43.00 -   46.00 pin_arm_a swage 4/0
-   43.19 -   46.19 pin_arm_c swage 3/0 [checker]
-   43.83 -   46.83 pin_arm_b swage 5/2

## Stage 2, as set: 96.34 s

-   15.22 -   20.22 pin_arm_a lp 3/0
-   20.22 -   25.22 pin_arm_c lp 3/2 [checker]
-   25.22 -   30.22 pin_arm_a lp 3/3
-   30.22 -   35.22 pin_arm_c lp 3/1 [checker]
-   35.22 -   38.22 pin_arm_a swage 3/2
-   40.26 -   43.26 pin_arm_a swage 3/3
-   46.50 -   51.50 pin_arm_a lp 5/0
-   51.50 -   56.50 pin_arm_c lp 5/2 [checker]
-   53.43 -   56.43 pin_arm_a swage 3/1
-   56.50 -   61.50 pin_arm_b lp 5/3
-   58.56 -   61.56 pin_arm_a swage 3/0
-   63.70 -   68.70 pin_arm_b lp 5/1
-   66.98 -   71.98 pin_arm_c lp 4/0 [checker]
-   68.70 -   71.70 pin_arm_a swage 5/0
-   71.98 -   76.98 pin_arm_b lp 4/2
-   73.63 -   76.63 pin_arm_a swage 5/1
-   76.98 -   81.98 pin_arm_c lp 4/3
-   80.24 -   83.24 pin_arm_b swage 5/2
-   81.98 -   86.98 pin_arm_a lp 4/1
-   85.44 -   88.44 pin_arm_b swage 5/3
-   86.98 -   89.98 pin_arm_a swage 4/1
-   86.98 -   89.98 pin_arm_c swage 4/3
-   90.25 -   93.25 pin_arm_b swage 4/2
-   91.91 -   94.91 pin_arm_a swage 4/0

## Stage 3, free: 49.72 s

-    1.45 -    6.45 pin_arm_a lp 6/0
-    2.80 -    7.80 pin_arm_b lp 8/0
-    3.49 -    8.49 pin_arm_c lp 7/0 [checker]
-    8.90 -   13.90 pin_arm_a lp 6/2
-    9.86 -   14.86 pin_arm_b lp 8/2
-   10.38 -   15.38 pin_arm_c lp 7/2 [checker]
-   15.93 -   20.93 pin_arm_a lp 6/3
-   16.67 -   21.67 pin_arm_b lp 8/3
-   17.63 -   22.63 pin_arm_c lp 7/3
-   23.38 -   28.38 pin_arm_a lp 6/1
-   23.70 -   28.70 pin_arm_b lp 7/1
-   24.34 -   29.34 pin_arm_c lp 8/1
-   28.38 -   31.38 pin_arm_a swage 6/1
-   29.34 -   32.34 pin_arm_c swage 8/1
-   30.51 -   33.51 pin_arm_b swage 7/2
-   33.76 -   36.76 pin_arm_a swage 7/1
-   34.04 -   37.04 pin_arm_c swage 7/3
-   34.74 -   37.74 pin_arm_b swage 8/0
-   38.69 -   41.69 pin_arm_a swage 7/0
-   39.17 -   42.17 pin_arm_c swage 6/2 [checker]
-   39.76 -   42.76 pin_arm_b swage 8/2
-   43.72 -   46.72 pin_arm_a swage 6/3
-   43.93 -   46.93 pin_arm_c swage 6/0 [checker]
-   44.53 -   47.53 pin_arm_b swage 8/3

## Stage 3, as set: 86.35 s

-   15.81 -   20.81 pin_arm_a lp 6/0
-   20.81 -   25.81 pin_arm_b lp 6/2
-   25.81 -   30.81 pin_arm_c lp 6/3
-   30.81 -   35.81 pin_arm_a lp 6/1
-   33.90 -   38.90 pin_arm_b lp 7/0
-   35.81 -   38.81 pin_arm_c swage 6/2 [checker]
-   38.26 -   41.26 pin_arm_a swage 6/3
-   41.20 -   46.20 pin_arm_b lp 7/2
-   41.68 -   44.68 pin_arm_c swage 6/1
-   47.82 -   52.82 pin_arm_c lp 7/3
-   52.45 -   57.45 pin_arm_b lp 8/0
-   52.82 -   57.82 pin_arm_a lp 7/1
-   57.45 -   62.45 pin_arm_c lp 8/2 [checker]
-   58.72 -   61.72 pin_arm_b swage 7/2
-   59.75 -   62.75 pin_arm_a swage 7/0
-   63.98 -   68.98 pin_arm_b lp 8/3
-   64.68 -   67.68 pin_arm_a swage 7/1
-   68.98 -   73.98 pin_arm_c lp 8/1
-   70.40 -   73.40 pin_arm_a swage 6/0
-   70.76 -   73.76 pin_arm_b swage 7/3
-   73.98 -   76.98 pin_arm_c swage 8/1
-   75.28 -   78.28 pin_arm_b swage 8/2
-   79.38 -   82.38 pin_arm_c swage 8/3
-   80.30 -   83.30 pin_arm_b swage 8/0
