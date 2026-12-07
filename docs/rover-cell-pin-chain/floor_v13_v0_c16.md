Chain (task 251): V0: the serial chain, lp h0, h2, h3, h1 in turn, swages after lp h1 (247). R5: 188 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_50mm.json).

# rover_cell_v13, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 48.96, bound 32.99, gap 15.98 | 123.99 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 48.27, bound 33.39, gap 14.88 | 96.34 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_b swage 5/2 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 49.72, bound 33.56, gap 16.16 | 86.35, bound 84.19, gap 2.16 | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_c swage 6/1 | 0.00 (pin_arm_a) | 32.00 |

Sum free: 146.95 (bound 99.94)

Sum as set: 306.68 (bound 304.53)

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
-   27.06 -   30.06 pin_arm_a swage 0/1
-   29.26 -   32.26 pin_arm_c swage 1/1
-   29.28 -   32.28 pin_arm_b swage 2/1
-   31.73 -   34.73 pin_arm_a swage 1/0
-   34.27 -   37.27 pin_arm_b swage 2/0
-   34.38 -   37.38 pin_arm_c swage 0/2 [checker]
-   36.95 -   39.95 pin_arm_a swage 1/3
-   39.01 -   42.01 pin_arm_b swage 2/3
-   39.27 -   42.27 pin_arm_c swage 0/0 [checker]
-   41.76 -   44.76 pin_arm_a swage 1/2
-   43.89 -   46.89 pin_arm_c swage 0/3 [checker]
-   44.21 -   47.21 pin_arm_b swage 2/2

## Stage 1, as set: 123.99 s

-   45.76 -   50.76 pin_arm_c lp 0/0 [checker]
-   50.76 -   55.76 pin_arm_a lp 0/2
-   55.76 -   60.76 pin_arm_c lp 0/3 [checker]
-   60.76 -   65.76 pin_arm_a lp 0/1
-   65.76 -   68.76 pin_arm_a swage 0/1
-   68.76 -   71.76 pin_arm_c swage 0/0 [checker]
-   73.39 -   76.39 pin_arm_c swage 0/3 [checker]
-   77.01 -   82.01 pin_arm_a lp 2/0
-   78.47 -   81.47 pin_arm_c swage 0/2 [checker]
-   82.01 -   87.01 pin_arm_b lp 2/2
-   87.01 -   92.01 pin_arm_c lp 2/3
-   92.01 -   97.01 pin_arm_a lp 2/1
-   94.25 -   99.25 pin_arm_c lp 1/0 [checker]
-   97.01 -  100.01 pin_arm_b swage 2/0
-   99.25 -  104.25 pin_arm_a lp 1/2
-  102.12 -  105.12 pin_arm_c swage 2/1 [checker]
-  104.25 -  109.25 pin_arm_b lp 1/3 [checker]
-  106.74 -  109.74 pin_arm_c swage 2/2 [checker]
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
-    8.82 -   13.82 pin_arm_c lp 3/2 [checker]
-    8.82 -   13.82 pin_arm_a lp 4/2
-    9.62 -   14.62 pin_arm_b lp 5/2
-   15.75 -   20.75 pin_arm_a lp 3/3
-   15.95 -   20.95 pin_arm_c lp 4/3
-   16.86 -   21.86 pin_arm_b lp 5/3
-   22.24 -   27.24 pin_arm_a lp 4/1
-   23.08 -   28.08 pin_arm_c lp 3/1 [checker]
-   24.06 -   29.06 pin_arm_b lp 5/1
-   27.24 -   30.24 pin_arm_a swage 4/1
-   28.08 -   31.08 pin_arm_c swage 3/1 [checker]
-   29.06 -   32.06 pin_arm_b swage 5/1
-   32.69 -   35.69 pin_arm_a swage 4/3
-   32.70 -   35.70 pin_arm_c swage 3/2 [checker]
-   34.05 -   37.05 pin_arm_b swage 5/0
-   37.58 -   40.58 pin_arm_c swage 3/0 [checker]
-   37.73 -   40.73 pin_arm_a swage 4/2
-   38.63 -   41.63 pin_arm_b swage 5/3
-   42.20 -   45.20 pin_arm_c swage 3/3 [checker]
-   43.10 -   46.10 pin_arm_a swage 4/0
-   43.83 -   46.83 pin_arm_b swage 5/2

## Stage 2, as set: 96.34 s

-   15.22 -   20.22 pin_arm_c lp 3/0 [checker]
-   20.22 -   25.22 pin_arm_a lp 3/2
-   25.22 -   30.22 pin_arm_c lp 3/3 [checker]
-   30.22 -   35.22 pin_arm_a lp 3/1
-   46.50 -   51.50 pin_arm_a lp 5/0
-   51.50 -   56.50 pin_arm_c lp 5/2 [checker]
-   53.53 -   56.53 pin_arm_a swage 3/3
-   56.50 -   61.50 pin_arm_b lp 5/3
-   58.74 -   61.74 pin_arm_a swage 3/0
-   61.50 -   66.50 pin_arm_c lp 5/1 [checker]
-   66.50 -   69.50 pin_arm_b swage 5/2
-   66.50 -   69.50 pin_arm_c swage 5/1 [checker]
-   66.98 -   71.98 pin_arm_a lp 4/0
-   71.98 -   76.98 pin_arm_b lp 4/2
-   74.11 -   77.11 pin_arm_a swage 3/1
-   76.98 -   81.98 pin_arm_c lp 4/3
-   78.63 -   81.63 pin_arm_b swage 5/0
-   81.98 -   86.98 pin_arm_a lp 4/1
-   83.22 -   86.22 pin_arm_b swage 5/3
-   84.11 -   87.11 pin_arm_c swage 3/2 [checker]
-   86.98 -   89.98 pin_arm_a swage 4/1
-   88.02 -   91.02 pin_arm_b swage 4/2
-   89.23 -   92.23 pin_arm_c swage 4/3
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
-   29.34 -   32.34 pin_arm_c swage 8/1
-   30.42 -   33.42 pin_arm_a swage 7/0
-   30.51 -   33.51 pin_arm_b swage 7/2
-   34.04 -   37.04 pin_arm_c swage 7/3
-   34.66 -   37.66 pin_arm_a swage 6/2
-   34.74 -   37.74 pin_arm_b swage 8/0
-   39.21 -   42.21 pin_arm_c swage 6/0 [checker]
-   39.70 -   42.70 pin_arm_a swage 6/3
-   39.76 -   42.76 pin_arm_b swage 8/2
-   44.18 -   47.18 pin_arm_a swage 7/1
-   44.53 -   47.53 pin_arm_b swage 8/3
-   44.89 -   47.89 pin_arm_c swage 6/1

## Stage 3, as set: 86.35 s

-   15.81 -   20.81 pin_arm_a lp 6/0
-   20.81 -   25.81 pin_arm_b lp 6/2
-   25.81 -   30.81 pin_arm_a lp 6/3
-   30.81 -   35.81 pin_arm_c lp 6/1
-   33.90 -   38.90 pin_arm_a lp 7/0
-   35.81 -   38.81 pin_arm_c swage 6/1
-   38.90 -   43.90 pin_arm_b lp 7/2
-   41.48 -   44.48 pin_arm_c swage 6/0 [checker]
-   46.66 -   51.66 pin_arm_c lp 7/3
-   51.66 -   56.66 pin_arm_a lp 7/1
-   52.45 -   57.45 pin_arm_b lp 8/0
-   57.45 -   62.45 pin_arm_c lp 8/2 [checker]
-   58.14 -   61.14 pin_arm_a swage 6/3
-   58.72 -   61.72 pin_arm_b swage 7/2
-   63.17 -   66.17 pin_arm_a swage 6/2
-   63.98 -   68.98 pin_arm_b lp 8/3
-   67.42 -   70.42 pin_arm_a swage 7/0
-   68.98 -   73.98 pin_arm_c lp 8/1
-   70.76 -   73.76 pin_arm_b swage 7/3
-   72.34 -   75.34 pin_arm_a swage 7/1
-   73.98 -   76.98 pin_arm_c swage 8/1
-   75.28 -   78.28 pin_arm_b swage 8/2
-   79.38 -   82.38 pin_arm_c swage 8/3
-   80.30 -   83.30 pin_arm_b swage 8/0
