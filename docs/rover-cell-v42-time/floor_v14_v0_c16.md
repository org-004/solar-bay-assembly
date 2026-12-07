Chain (task 251): V0: the serial chain, lp h0, h2, h3, h1 in turn, swages after lp h1 (247). R5: 188 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_50mm.json).

# rover_cell_v14, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 42.12, 1: 87.97, 2: 73.15 | 48.96, bound 32.99, gap 15.98 | 117.71 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.80, 4: 61.90, 5: 45.02 | 48.27, bound 33.39, gap 14.88 | 91.26 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_b swage 5/2 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 13.87, 7: 31.79, 8: 48.36 | 49.72, bound 33.56, gap 16.16 | 82.26 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_c swage 6/1 | 0.00 (pin_arm_a) | 32.00 |

Sum free: 146.95 (bound 99.94)

Sum as set: 291.24 (bound 291.24)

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

## Stage 1, as set: 117.71 s

-   42.12 -   47.12 pin_arm_a lp 0/0
-   47.12 -   52.12 pin_arm_c lp 0/2 [checker]
-   54.20 -   59.20 pin_arm_c lp 0/3 [checker]
-   59.20 -   64.20 pin_arm_a lp 0/1
-   64.20 -   67.20 pin_arm_c swage 0/0 [checker]
-   66.02 -   69.02 pin_arm_a swage 0/3
-   69.29 -   72.29 pin_arm_c swage 0/1 [checker]
-   70.69 -   73.69 pin_arm_a swage 0/2
-   73.15 -   78.15 pin_arm_b lp 2/0
-   78.15 -   83.15 pin_arm_c lp 2/2 [checker]
-   83.15 -   88.15 pin_arm_b lp 2/3
-   87.97 -   92.97 pin_arm_c lp 1/0 [checker]
-   90.42 -   95.42 pin_arm_b lp 2/1
-   92.97 -   97.97 pin_arm_a lp 1/2
-   95.42 -   98.42 pin_arm_c swage 2/3
-   97.97 -  102.97 pin_arm_b lp 1/3 [checker]
-  100.55 -  103.55 pin_arm_c swage 2/0 [checker]
-  102.97 -  107.97 pin_arm_a lp 1/1
-  104.72 -  107.72 pin_arm_b swage 2/1
-  105.44 -  108.44 pin_arm_c swage 2/2 [checker]
-  107.97 -  110.97 pin_arm_a swage 1/1
-  109.99 -  112.99 pin_arm_b swage 1/2
-  111.44 -  114.44 pin_arm_c swage 1/3
-  112.64 -  115.64 pin_arm_a swage 1/0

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

## Stage 2, as set: 91.26 s

-   13.80 -   18.80 pin_arm_a lp 3/0
-   18.80 -   23.80 pin_arm_c lp 3/2 [checker]
-   23.80 -   28.80 pin_arm_a lp 3/3
-   30.35 -   35.35 pin_arm_a lp 3/1
-   35.35 -   38.35 pin_arm_c swage 3/1 [checker]
-   36.89 -   39.89 pin_arm_a swage 3/3
-   42.11 -   45.11 pin_arm_a swage 3/0
-   46.93 -   51.93 pin_arm_a lp 5/0
-   51.93 -   56.93 pin_arm_c lp 5/2 [checker]
-   54.38 -   57.38 pin_arm_a swage 3/2
-   56.93 -   61.93 pin_arm_b lp 5/3
-   61.90 -   66.90 pin_arm_c lp 4/0 [checker]
-   61.93 -   66.93 pin_arm_a lp 5/1
-   66.90 -   71.90 pin_arm_b lp 4/2
-   66.93 -   69.93 pin_arm_a swage 5/1
-   69.64 -   72.64 pin_arm_c swage 5/2 [checker]
-   71.90 -   76.90 pin_arm_a lp 4/3
-   73.74 -   76.74 pin_arm_b swage 5/3
-   76.90 -   81.90 pin_arm_c lp 4/1
-   78.33 -   81.33 pin_arm_b swage 5/0
-   81.90 -   84.90 pin_arm_a swage 4/1
-   82.94 -   85.94 pin_arm_b swage 4/2
-   84.30 -   87.30 pin_arm_c swage 4/3
-   86.83 -   89.83 pin_arm_a swage 4/0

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

## Stage 3, as set: 82.26 s

-   13.87 -   18.87 pin_arm_a lp 6/0
-   18.87 -   23.87 pin_arm_c lp 6/2 [checker]
-   23.87 -   28.87 pin_arm_b lp 6/3 [checker]
-   28.87 -   33.87 pin_arm_c lp 6/1
-   31.79 -   36.79 pin_arm_b lp 7/0
-   33.87 -   36.87 pin_arm_a swage 6/2
-   33.87 -   36.87 pin_arm_c swage 6/1
-   38.90 -   41.90 pin_arm_a swage 6/3
-   39.09 -   44.09 pin_arm_b lp 7/2
-   44.09 -   49.09 pin_arm_c lp 7/3
-   48.37 -   53.37 pin_arm_b lp 8/0
-   49.09 -   54.09 pin_arm_a lp 7/1
-   53.37 -   58.37 pin_arm_c lp 8/2 [checker]
-   54.64 -   57.64 pin_arm_b swage 7/2
-   57.64 -   60.64 pin_arm_a swage 7/1
-   59.90 -   64.89 pin_arm_b lp 8/3
-   63.35 -   66.35 pin_arm_a swage 6/0
-   64.89 -   69.89 pin_arm_c lp 8/1
-   66.67 -   69.67 pin_arm_b swage 7/3
-   68.80 -   71.80 pin_arm_a swage 7/0
-   69.89 -   72.89 pin_arm_c swage 8/1
-   71.72 -   74.72 pin_arm_b swage 8/0
-   75.30 -   78.30 pin_arm_c swage 8/3
-   76.74 -   79.74 pin_arm_b swage 8/2
