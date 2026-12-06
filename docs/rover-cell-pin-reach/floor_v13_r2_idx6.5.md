# rover_cell_v13, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 3 pin arms; index 6.5 s; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 48.96, bound 28.46, gap 20.51 | 123.99 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 48.27, bound 28.41, gap 19.86 | 96.34 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_b swage 5/2 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 50.25, bound 28.84, gap 21.41 | 86.35, bound 82.77, gap 3.58 | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_b swage 8/2 | 0.00 (pin_arm_a) | 32.00 |

Sum free: 147.48 (bound 85.70)

Sum as set: 306.68 (bound 303.10)

Sum process bound: 96.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; index +1 (plan at slot 2): 3/0 3/1; index +2 (plan at slot 1): 3/2 3/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 48.96 s

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.09 -    7.09 pin_arm_a lp 1/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    8.82 -   13.82 pin_arm_c lp 0/2 [checker]
-    9.02 -   14.02 pin_arm_a lp 1/2
-    9.76 -   14.76 pin_arm_b lp 2/2
-   15.71 -   20.71 pin_arm_c lp 1/3
-   15.82 -   20.82 pin_arm_a lp 0/3
-   17.00 -   22.00 pin_arm_b lp 2/3
-   22.29 -   27.29 pin_arm_a lp 1/1
-   22.38 -   27.38 pin_arm_c lp 0/1 [checker]
-   24.28 -   29.28 pin_arm_b lp 2/1
-   27.29 -   30.29 pin_arm_a swage 1/1
-   27.38 -   30.38 pin_arm_c swage 0/1 [checker]
-   29.28 -   32.28 pin_arm_b swage 2/1
-   31.75 -   34.76 pin_arm_a swage 0/3
-   32.05 -   35.05 pin_arm_c swage 1/3
-   34.27 -   37.27 pin_arm_b swage 2/0
-   36.26 -   39.26 pin_arm_a swage 1/0
-   37.22 -   40.22 pin_arm_c swage 1/2 [checker]
-   39.01 -   42.01 pin_arm_b swage 2/3
-   40.74 -   43.74 pin_arm_a swage 0/2
-   42.96 -   45.96 pin_arm_c swage 0/0 [checker]
-   44.21 -   47.21 pin_arm_b swage 2/2

## Stage 1, as set: 123.99 s

-   45.76 -   50.76 pin_arm_c lp 0/0 [checker]
-   52.65 -   57.65 pin_arm_c lp 0/2 [checker]
-   59.73 -   64.73 pin_arm_c lp 0/3 [checker]
-   64.73 -   69.73 pin_arm_a lp 0/1
-   69.73 -   72.73 pin_arm_c swage 0/2 [checker]
-   71.55 -   74.55 pin_arm_a swage 0/3
-   76.12 -   79.12 pin_arm_a swage 0/0
-   77.01 -   82.01 pin_arm_c lp 2/0 [checker]
-   80.92 -   83.92 pin_arm_a swage 0/1
-   82.01 -   87.01 pin_arm_b lp 2/2
-   89.25 -   94.25 pin_arm_b lp 2/3
-   94.25 -   99.25 pin_arm_c lp 1/0 [checker]
-   94.25 -   99.25 pin_arm_a lp 2/1
-   99.25 -  104.25 pin_arm_b lp 1/2
-   99.25 -  102.25 pin_arm_a swage 2/1
-  104.18 -  107.18 pin_arm_a swage 2/0
-  104.25 -  109.25 pin_arm_c lp 1/3
-  106.61 -  109.61 pin_arm_b swage 2/3
-  109.25 -  114.25 pin_arm_a lp 1/1
-  111.81 -  114.81 pin_arm_b swage 2/2
-  114.25 -  117.25 pin_arm_a swage 1/1
-  114.94 -  117.94 pin_arm_c swage 1/2 [checker]
-  117.70 -  120.70 pin_arm_b swage 1/3 [checker]
-  118.91 -  121.91 pin_arm_a swage 1/0

## Stage 2, free: 48.27 s

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    2.24 -    7.24 pin_arm_b lp 5/0
-    7.66 -   12.66 pin_arm_a lp 3/2
-    9.62 -   14.62 pin_arm_b lp 5/2
-    9.68 -   14.68 pin_arm_c lp 4/2 [checker]
-   14.70 -   19.70 pin_arm_a lp 3/3
-   16.85 -   21.85 pin_arm_c lp 4/3
-   16.86 -   21.86 pin_arm_b lp 5/3
-   21.85 -   26.85 pin_arm_a lp 4/1
-   23.98 -   28.98 pin_arm_c lp 3/1 [checker]
-   24.06 -   29.06 pin_arm_b lp 5/1
-   26.85 -   29.85 pin_arm_a swage 4/1
-   28.98 -   31.98 pin_arm_c swage 3/1 [checker]
-   29.06 -   32.06 pin_arm_b swage 5/1
-   32.30 -   35.30 pin_arm_a swage 4/3
-   33.60 -   36.60 pin_arm_c swage 3/2 [checker]
-   34.05 -   37.05 pin_arm_b swage 5/0
-   37.34 -   40.34 pin_arm_a swage 4/2
-   38.48 -   41.48 pin_arm_c swage 3/0 [checker]
-   38.63 -   41.63 pin_arm_b swage 5/3
-   42.71 -   45.71 pin_arm_a swage 4/0
-   43.11 -   46.11 pin_arm_c swage 3/3 [checker]
-   43.83 -   46.83 pin_arm_b swage 5/2

## Stage 2, as set: 96.34 s

-   15.22 -   20.22 pin_arm_c lp 3/0 [checker]
-   20.22 -   25.22 pin_arm_a lp 3/2
-   25.22 -   30.22 pin_arm_c lp 3/3 [checker]
-   30.22 -   35.22 pin_arm_a lp 3/1
-   35.22 -   38.22 pin_arm_a swage 3/1
-   40.35 -   43.35 pin_arm_a swage 3/0
-   46.50 -   51.50 pin_arm_a lp 5/0
-   51.50 -   56.50 pin_arm_c lp 5/2 [checker]
-   53.95 -   56.95 pin_arm_a swage 3/2
-   56.50 -   61.50 pin_arm_b lp 5/3
-   60.17 -   63.17 pin_arm_c swage 3/3 [checker]
-   61.50 -   66.50 pin_arm_a lp 5/1
-   66.50 -   69.50 pin_arm_a swage 5/1
-   66.50 -   69.50 pin_arm_b swage 5/2
-   66.98 -   71.98 pin_arm_c lp 4/0 [checker]
-   71.43 -   74.43 pin_arm_a swage 5/0
-   71.98 -   76.98 pin_arm_b lp 4/2
-   76.98 -   81.98 pin_arm_c lp 4/3
-   78.83 -   81.83 pin_arm_b swage 5/3
-   81.98 -   86.98 pin_arm_a lp 4/1
-   86.98 -   89.98 pin_arm_a swage 4/1
-   86.98 -   89.98 pin_arm_b swage 4/2
-   86.98 -   89.98 pin_arm_c swage 4/3
-   91.91 -   94.91 pin_arm_a swage 4/0

## Stage 3, free: 50.25 s

-    1.45 -    6.45 pin_arm_a lp 6/0
-    2.80 -    7.80 pin_arm_b lp 8/0
-    3.49 -    8.49 pin_arm_c lp 7/0 [checker]
-    8.90 -   13.90 pin_arm_a lp 6/2
-    9.86 -   14.86 pin_arm_b lp 8/2
-   10.38 -   15.38 pin_arm_c lp 7/2 [checker]
-   15.93 -   20.93 pin_arm_a lp 6/3
-   16.42 -   21.42 pin_arm_b lp 7/3
-   17.50 -   22.50 pin_arm_c lp 8/3
-   23.17 -   28.17 pin_arm_b lp 8/1
-   23.38 -   28.38 pin_arm_a lp 6/1
-   24.63 -   29.63 pin_arm_c lp 7/1 [checker]
-   28.38 -   31.38 pin_arm_a swage 6/1
-   29.63 -   32.63 pin_arm_c swage 7/1 [checker]
-   29.98 -   32.98 pin_arm_b swage 8/0
-   33.42 -   36.42 pin_arm_a swage 6/0
-   34.25 -   37.25 pin_arm_c swage 7/2 [checker]
-   35.26 -   38.26 pin_arm_b swage 7/0
-   39.20 -   42.20 pin_arm_a swage 6/3
-   39.38 -   42.38 pin_arm_c swage 8/1
-   39.96 -   42.96 pin_arm_b swage 8/3
-   44.08 -   47.08 pin_arm_c swage 7/3
-   44.24 -   47.24 pin_arm_a swage 6/2
-   44.73 -   47.73 pin_arm_b swage 8/2

## Stage 3, as set: 86.35 s

-   15.81 -   20.81 pin_arm_c lp 6/0 [checker]
-   22.57 -   27.57 pin_arm_c lp 6/2 [checker]
-   27.57 -   32.57 pin_arm_b lp 6/3 [checker]
-   32.57 -   37.57 pin_arm_a lp 6/1
-   33.90 -   38.90 pin_arm_c lp 7/0 [checker]
-   39.61 -   42.61 pin_arm_a swage 6/0
-   40.03 -   45.03 pin_arm_b lp 7/2
-   42.31 -   45.31 pin_arm_c swage 6/1
-   47.25 -   50.25 pin_arm_b swage 6/2
-   48.45 -   53.45 pin_arm_c lp 7/3
-   52.45 -   57.45 pin_arm_b lp 8/0
-   53.45 -   58.45 pin_arm_a lp 7/1
-   57.45 -   62.45 pin_arm_c lp 8/2 [checker]
-   58.45 -   61.45 pin_arm_a swage 7/1
-   58.72 -   61.72 pin_arm_b swage 7/2
-   63.38 -   66.38 pin_arm_a swage 7/0
-   63.98 -   68.98 pin_arm_b lp 8/3
-   68.41 -   71.41 pin_arm_a swage 6/3
-   68.98 -   73.98 pin_arm_c lp 8/1
-   70.76 -   73.76 pin_arm_b swage 7/3
-   73.98 -   76.98 pin_arm_c swage 8/1
-   75.28 -   78.28 pin_arm_b swage 8/2
-   79.38 -   82.38 pin_arm_c swage 8/3
-   80.30 -   83.30 pin_arm_b swage 8/0
