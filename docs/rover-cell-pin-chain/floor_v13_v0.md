Chain (task 251): V0: the serial chain, lp h0, h2, h3, h1 in turn, swages after lp h1 (247).

# rover_cell_v13, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 48.96, bound 32.75, gap 16.21 | 123.99 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 48.27, bound 33.28, gap 14.98 | 96.34 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_b swage 5/2 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 49.72, bound 33.43, gap 16.29 | 86.35, bound 82.83, gap 3.52 | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_b swage 8/3 | 0.00 (pin_arm_a) | 32.00 |

Sum free: 146.95 (bound 99.47)

Sum as set: 306.68 (bound 303.16)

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
-   21.85 -   26.85 pin_arm_a lp 1/1
-   23.52 -   28.52 pin_arm_c lp 0/1 [checker]
-   24.28 -   29.28 pin_arm_b lp 2/1
-   28.52 -   31.52 pin_arm_a swage 1/0
-   28.52 -   31.52 pin_arm_c swage 0/1 [checker]
-   29.28 -   32.28 pin_arm_b swage 2/1
-   33.02 -   36.02 pin_arm_a swage 0/3
-   33.19 -   36.19 pin_arm_c swage 1/3
-   34.27 -   37.27 pin_arm_b swage 2/0
-   37.59 -   40.59 pin_arm_a swage 0/0
-   38.07 -   41.07 pin_arm_c swage 0/2 [checker]
-   39.01 -   42.01 pin_arm_b swage 2/3
-   42.40 -   45.40 pin_arm_a swage 1/2
-   43.20 -   46.20 pin_arm_c swage 1/1
-   44.21 -   47.21 pin_arm_b swage 2/2

## Stage 1, as set: 123.99 s

-   45.76 -   50.76 pin_arm_c lp 0/0 [checker]
-   50.76 -   55.76 pin_arm_a lp 0/2
-   55.76 -   60.76 pin_arm_c lp 0/3 [checker]
-   60.76 -   65.76 pin_arm_a lp 0/1
-   65.76 -   68.76 pin_arm_c swage 0/2 [checker]
-   70.39 -   73.39 pin_arm_c swage 0/1 [checker]
-   75.47 -   78.47 pin_arm_c swage 0/0 [checker]
-   77.01 -   82.01 pin_arm_a lp 2/0
-   80.09 -   83.09 pin_arm_c swage 0/3 [checker]
-   82.01 -   87.01 pin_arm_b lp 2/2
-   87.01 -   92.01 pin_arm_c lp 2/3
-   92.01 -   97.01 pin_arm_b lp 2/1
-   94.25 -   99.25 pin_arm_a lp 1/0
-   99.04 -  102.04 pin_arm_b swage 2/0
-   99.25 -  104.25 pin_arm_c lp 1/2 [checker]
-  101.46 -  104.46 pin_arm_a swage 2/1
-  104.25 -  109.25 pin_arm_b lp 1/3 [checker]
-  106.79 -  109.79 pin_arm_c swage 2/2 [checker]
-  109.25 -  114.25 pin_arm_a lp 1/1
-  111.69 -  114.69 pin_arm_b swage 2/3
-  114.25 -  117.25 pin_arm_a swage 1/1
-  114.25 -  117.25 pin_arm_c swage 1/3
-  117.01 -  120.01 pin_arm_b swage 1/2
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
-   38.49 -   41.49 pin_arm_c swage 3/0 [checker]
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
-   35.22 -   38.22 pin_arm_c swage 3/2 [checker]
-   40.30 -   43.30 pin_arm_c swage 3/3 [checker]
-   44.92 -   47.92 pin_arm_c swage 3/0 [checker]
-   46.50 -   51.50 pin_arm_b lp 5/0
-   51.50 -   56.50 pin_arm_c lp 5/2 [checker]
-   56.50 -   61.50 pin_arm_b lp 5/3
-   61.50 -   66.50 pin_arm_a lp 5/1
-   66.50 -   69.50 pin_arm_a swage 5/1
-   66.98 -   71.98 pin_arm_c lp 4/0 [checker]
-   69.50 -   72.50 pin_arm_b swage 5/3
-   71.98 -   76.98 pin_arm_a lp 4/2
-   76.98 -   81.98 pin_arm_b lp 4/3 [checker]
-   77.03 -   80.03 pin_arm_c swage 5/0 [checker]
-   81.92 -   84.92 pin_arm_c swage 5/2 [checker]
-   81.98 -   86.98 pin_arm_a lp 4/1
-   86.98 -   89.98 pin_arm_a swage 4/1
-   86.98 -   89.98 pin_arm_b swage 4/2
-   87.92 -   90.92 pin_arm_c swage 4/3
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
-   33.83 -   36.83 pin_arm_a swage 6/3
-   34.04 -   37.04 pin_arm_c swage 7/3
-   34.74 -   37.74 pin_arm_b swage 8/0
-   38.87 -   41.87 pin_arm_a swage 7/0
-   39.17 -   42.17 pin_arm_c swage 6/2 [checker]
-   39.76 -   42.76 pin_arm_b swage 8/2
-   43.80 -   46.80 pin_arm_a swage 7/1
-   43.93 -   46.93 pin_arm_c swage 6/0 [checker]
-   44.53 -   47.53 pin_arm_b swage 8/3

## Stage 3, as set: 86.35 s

-   15.81 -   20.81 pin_arm_a lp 6/0
-   20.81 -   25.81 pin_arm_b lp 6/2
-   25.81 -   30.81 pin_arm_a lp 6/3
-   33.26 -   38.26 pin_arm_a lp 6/1
-   33.90 -   38.90 pin_arm_c lp 7/0 [checker]
-   38.26 -   41.26 pin_arm_a swage 6/1
-   38.90 -   43.90 pin_arm_b lp 7/2
-   43.90 -   48.90 pin_arm_c lp 7/3
-   48.90 -   53.90 pin_arm_a lp 7/1
-   52.45 -   57.45 pin_arm_b lp 8/0
-   55.83 -   58.83 pin_arm_a swage 6/2
-   57.45 -   62.45 pin_arm_c lp 8/2 [checker]
-   58.72 -   61.72 pin_arm_b swage 7/2
-   61.28 -   64.28 pin_arm_a swage 6/0
-   63.98 -   68.98 pin_arm_b lp 8/3
-   67.06 -   70.06 pin_arm_a swage 6/3
-   68.98 -   73.98 pin_arm_c lp 8/1
-   70.76 -   73.76 pin_arm_b swage 7/3
-   72.10 -   75.10 pin_arm_a swage 7/0
-   73.98 -   76.98 pin_arm_c swage 8/1
-   75.80 -   78.80 pin_arm_b swage 8/0
-   77.03 -   80.03 pin_arm_a swage 7/1
-   79.38 -   82.38 pin_arm_c swage 8/3
-   80.83 -   83.83 pin_arm_b swage 8/2
