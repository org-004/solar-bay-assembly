Chain (task 251): V1: lp h0 then h2 in series, then h3 and h1 in any order and at once; swages after all four lp. R5: 188 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_50mm.json).

# rover_cell_v13, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 48.95, bound 29.54, gap 19.41 | 118.99 (proven) | 0; 0 (-; -) | pin_arm_b 32 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 47.34, bound 29.52, gap 17.83 | 91.34 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_b swage 5/2 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 48.60, bound 30.30, gap 18.30 | 81.33 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_c swage 6/1 | 0.00 (pin_arm_a) | 32.00 |

Sum free: 144.89 (bound 89.36)

Sum as set: 291.66 (bound 291.66)

Sum process bound: 96.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 48.95 s

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.09 -    7.09 pin_arm_a lp 1/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    8.57 -   13.57 pin_arm_a lp 0/2
-    9.62 -   14.62 pin_arm_b lp 1/2
-   10.48 -   15.48 pin_arm_c lp 2/2 [checker]
-   15.25 -   20.25 pin_arm_a lp 0/3
-   16.98 -   21.98 pin_arm_b lp 2/3
-   18.62 -   23.62 pin_arm_c lp 0/1 [checker]
-   23.62 -   26.62 pin_arm_a swage 0/3
-   23.62 -   26.62 pin_arm_c swage 0/1 [checker]
-   24.26 -   29.26 pin_arm_b lp 2/1
-   28.29 -   33.29 pin_arm_a lp 1/1
-   28.29 -   33.29 pin_arm_c lp 1/3
-   29.26 -   32.26 pin_arm_b swage 2/1
-   33.29 -   36.29 pin_arm_a swage 1/1
-   33.29 -   36.29 pin_arm_c swage 1/3
-   34.26 -   37.26 pin_arm_b swage 2/0
-   38.10 -   41.10 pin_arm_a swage 0/2
-   38.17 -   41.17 pin_arm_c swage 1/0 [checker]
-   38.99 -   41.99 pin_arm_b swage 2/3
-   43.13 -   46.13 pin_arm_a swage 1/2
-   43.71 -   46.71 pin_arm_c swage 0/0 [checker]
-   44.19 -   47.19 pin_arm_b swage 2/2

## Stage 1, as set: 118.99 s

-   45.76 -   50.76 pin_arm_c lp 0/0 [checker]
-   50.76 -   55.76 pin_arm_a lp 0/2
-   55.76 -   60.76 pin_arm_c lp 0/3 [checker]
-   57.30 -   62.30 pin_arm_a lp 0/1
-   62.85 -   65.85 pin_arm_c swage 0/2 [checker]
-   64.11 -   67.11 pin_arm_a swage 0/0
-   68.92 -   71.92 pin_arm_a swage 0/1
-   73.74 -   76.74 pin_arm_a swage 0/3
-   77.01 -   82.01 pin_arm_c lp 2/0 [checker]
-   82.01 -   87.01 pin_arm_b lp 2/2
-   87.01 -   92.01 pin_arm_a lp 2/1
-   87.01 -   92.01 pin_arm_c lp 2/3
-   93.79 -   96.79 pin_arm_b swage 2/3
-   93.94 -   96.94 pin_arm_a swage 2/0
-   94.25 -   99.25 pin_arm_c lp 1/0 [checker]
-   98.87 -  101.87 pin_arm_a swage 2/1
-   99.25 -  104.25 pin_arm_b lp 1/2
-  104.25 -  109.25 pin_arm_a lp 1/1
-  104.25 -  109.25 pin_arm_c lp 1/3
-  106.96 -  109.96 pin_arm_b swage 2/2
-  109.25 -  112.25 pin_arm_a swage 1/1
-  109.25 -  112.25 pin_arm_c swage 1/3
-  112.64 -  115.64 pin_arm_b swage 1/2
-  113.91 -  116.91 pin_arm_a swage 1/0

## Stage 2, free: 47.34 s

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    2.24 -    7.24 pin_arm_b lp 5/0
-    8.82 -   13.82 pin_arm_c lp 3/2 [checker]
-    8.82 -   13.82 pin_arm_a lp 4/2
-    9.62 -   14.62 pin_arm_b lp 5/2
-   15.86 -   20.86 pin_arm_a lp 5/1
-   15.91 -   20.91 pin_arm_c lp 3/3 [checker]
-   16.86 -   21.86 pin_arm_b lp 5/3
-   21.86 -   24.86 pin_arm_a swage 5/1
-   21.86 -   24.86 pin_arm_b swage 5/3
-   23.16 -   28.16 pin_arm_c lp 3/1 [checker]
-   27.26 -   32.26 pin_arm_b lp 4/3 [checker]
-   27.31 -   32.31 pin_arm_a lp 4/1
-   28.16 -   31.16 pin_arm_c swage 3/1 [checker]
-   32.31 -   35.31 pin_arm_a swage 4/1
-   32.31 -   35.31 pin_arm_b swage 4/3 [checker]
-   32.78 -   35.78 pin_arm_c swage 3/2 [checker]
-   37.44 -   40.44 pin_arm_a swage 5/0
-   37.50 -   40.50 pin_arm_b swage 4/2
-   37.67 -   40.67 pin_arm_c swage 3/0 [checker]
-   42.29 -   45.29 pin_arm_c swage 3/3 [checker]
-   42.89 -   45.89 pin_arm_a swage 4/0
-   42.91 -   45.91 pin_arm_b swage 5/2

## Stage 2, as set: 91.34 s

-   15.22 -   20.22 pin_arm_c lp 3/0 [checker]
-   20.22 -   25.22 pin_arm_a lp 3/2
-   25.22 -   30.22 pin_arm_c lp 3/1 [checker]
-   32.47 -   37.47 pin_arm_c lp 3/3 [checker]
-   37.47 -   40.47 pin_arm_a swage 3/0
-   42.68 -   45.68 pin_arm_a swage 3/3
-   46.50 -   51.50 pin_arm_b lp 5/0
-   47.73 -   50.73 pin_arm_a swage 3/2
-   51.50 -   56.50 pin_arm_c lp 5/2 [checker]
-   52.85 -   55.85 pin_arm_a swage 3/1
-   56.50 -   61.50 pin_arm_b lp 5/3
-   58.16 -   63.16 pin_arm_a lp 5/1
-   63.16 -   66.16 pin_arm_c swage 5/3
-   63.70 -   66.70 pin_arm_b swage 5/1
-   66.98 -   71.98 pin_arm_a lp 4/0
-   68.28 -   71.28 pin_arm_c swage 5/0 [checker]
-   71.98 -   76.98 pin_arm_b lp 4/2
-   76.98 -   81.98 pin_arm_a lp 4/1
-   76.98 -   81.98 pin_arm_c lp 4/3
-   79.43 -   82.43 pin_arm_b swage 5/2
-   81.98 -   84.98 pin_arm_a swage 4/1
-   81.98 -   84.98 pin_arm_c swage 4/3
-   84.84 -   87.84 pin_arm_b swage 4/2
-   86.91 -   89.91 pin_arm_a swage 4/0

## Stage 3, free: 48.60 s

-    1.45 -    6.45 pin_arm_a lp 6/0
-    2.80 -    7.80 pin_arm_b lp 8/0
-    3.49 -    8.49 pin_arm_c lp 7/0 [checker]
-    8.90 -   13.90 pin_arm_a lp 6/2
-    9.86 -   14.86 pin_arm_b lp 8/2
-   10.38 -   15.38 pin_arm_c lp 7/2 [checker]
-   15.93 -   20.93 pin_arm_a lp 6/1
-   16.57 -   21.57 pin_arm_b lp 8/1
-   17.50 -   22.50 pin_arm_c lp 8/3
-   22.50 -   25.50 pin_arm_c swage 8/3
-   22.50 -   25.50 pin_arm_b swage 8/1
-   23.38 -   28.38 pin_arm_a lp 6/3
-   27.00 -   32.00 pin_arm_b lp 7/1
-   28.04 -   33.04 pin_arm_c lp 7/3
-   28.38 -   31.38 pin_arm_a swage 6/3
-   33.04 -   36.04 pin_arm_c swage 7/3
-   33.42 -   36.42 pin_arm_a swage 6/2
-   33.84 -   36.84 pin_arm_b swage 8/0
-   37.66 -   40.66 pin_arm_a swage 7/0
-   38.07 -   41.07 pin_arm_b swage 7/2
-   38.22 -   41.22 pin_arm_c swage 6/0 [checker]
-   42.59 -   45.59 pin_arm_a swage 7/1
-   43.07 -   46.07 pin_arm_b swage 8/2
-   43.89 -   46.89 pin_arm_c swage 6/1

## Stage 3, as set: 81.33 s

-   15.81 -   20.81 pin_arm_a lp 6/0
-   20.81 -   25.81 pin_arm_b lp 6/2
-   25.81 -   30.81 pin_arm_a lp 6/1
-   25.81 -   30.81 pin_arm_c lp 6/3
-   30.81 -   33.81 pin_arm_b swage 6/3 [checker]
-   32.94 -   35.94 pin_arm_c swage 6/0 [checker]
-   33.90 -   38.90 pin_arm_a lp 7/0
-   38.90 -   43.90 pin_arm_c lp 7/2 [checker]
-   43.90 -   48.90 pin_arm_a lp 7/1
-   43.90 -   48.90 pin_arm_b lp 7/3
-   51.44 -   54.44 pin_arm_c swage 7/3
-   52.45 -   57.45 pin_arm_b lp 8/0
-   53.83 -   56.83 pin_arm_a swage 7/0
-   57.45 -   62.45 pin_arm_c lp 8/2 [checker]
-   58.72 -   61.72 pin_arm_b swage 7/2
-   58.87 -   61.87 pin_arm_a swage 6/1
-   63.45 -   68.45 pin_arm_b lp 8/1
-   63.90 -   66.90 pin_arm_a swage 6/2
-   64.62 -   69.62 pin_arm_c lp 8/3
-   68.83 -   71.83 pin_arm_a swage 7/1
-   69.62 -   72.62 pin_arm_c swage 8/3
-   70.26 -   73.26 pin_arm_b swage 8/0
-   75.03 -   78.03 pin_arm_c swage 8/1
-   75.28 -   78.28 pin_arm_b swage 8/2
