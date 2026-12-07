Chain (task 251): V1: lp h0 then h2 in series, then h3 and h1 in any order and at once; swages after all four lp. R5: 188 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_50mm.json).

# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 48.76, bound 29.59, gap 19.16 | 118.33 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 46.91, bound 29.40, gap 17.50 | 91.46 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 4/0 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 35.81 (proven) | 59.83 (proven) | 0; 0 (-; -) | pin_arm_a 24 s process; last step pin_arm_a swage 6/2 | 0.00 (pin_arm_a) | 21.33 |

Sum free: 131.48 (bound 94.81)

Sum as set: 269.62 (bound 269.62)

Sum process bound: 85.33

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 48.76 s

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.09 -    7.09 pin_arm_a lp 1/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    8.57 -   13.57 pin_arm_a lp 0/2
-    9.62 -   14.62 pin_arm_b lp 1/2
-   10.48 -   15.48 pin_arm_c lp 2/2 [checker]
-   15.45 -   20.45 pin_arm_a lp 0/3
-   16.98 -   21.98 pin_arm_b lp 2/3
-   18.62 -   23.62 pin_arm_c lp 0/1 [checker]
-   21.92 -   26.92 pin_arm_a lp 1/1
-   23.62 -   26.62 pin_arm_c swage 0/1 [checker]
-   24.18 -   29.18 pin_arm_b lp 2/1
-   28.29 -   33.29 pin_arm_c lp 1/3
-   28.48 -   31.48 pin_arm_a swage 0/0
-   29.18 -   32.18 pin_arm_b swage 2/1
-   33.29 -   36.29 pin_arm_a swage 1/2
-   33.29 -   36.29 pin_arm_c swage 1/3
-   34.07 -   37.07 pin_arm_b swage 2/0
-   38.22 -   41.22 pin_arm_a swage 1/0
-   38.69 -   41.69 pin_arm_c swage 1/1
-   38.80 -   41.80 pin_arm_b swage 2/3
-   42.70 -   45.70 pin_arm_a swage 0/2
-   43.82 -   46.82 pin_arm_c swage 0/3 [checker]
-   44.00 -   47.00 pin_arm_b swage 2/2

## Stage 1, as set: 118.33 s

-   45.76 -   50.76 pin_arm_a lp 0/0
-   50.76 -   55.76 pin_arm_c lp 0/2 [checker]
-   55.76 -   60.76 pin_arm_a lp 0/3
-   57.38 -   62.38 pin_arm_c lp 0/1 [checker]
-   64.47 -   67.47 pin_arm_c swage 0/0 [checker]
-   67.47 -   70.47 pin_arm_a swage 0/1
-   69.09 -   72.09 pin_arm_c swage 0/3 [checker]
-   72.01 -   75.01 pin_arm_a swage 0/2
-   76.35 -   81.35 pin_arm_b lp 2/0
-   81.35 -   86.35 pin_arm_c lp 2/2 [checker]
-   86.35 -   91.35 pin_arm_a lp 2/1
-   86.35 -   91.35 pin_arm_b lp 2/3
-   91.35 -   94.35 pin_arm_b swage 2/3
-   93.28 -   96.28 pin_arm_c swage 2/0 [checker]
-   93.59 -   98.59 pin_arm_a lp 1/0
-   96.51 -   99.51 pin_arm_b swage 2/1
-   98.59 -  103.59 pin_arm_c lp 1/2 [checker]
-  103.59 -  108.59 pin_arm_a lp 1/1
-  103.59 -  108.59 pin_arm_b lp 1/3 [checker]
-  106.31 -  109.31 pin_arm_c swage 2/2 [checker]
-  108.59 -  111.59 pin_arm_a swage 1/1
-  108.59 -  111.59 pin_arm_b swage 1/3 [checker]
-  111.99 -  114.99 pin_arm_c swage 1/2 [checker]
-  113.26 -  116.26 pin_arm_a swage 1/0

## Stage 2, free: 46.91 s

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    2.31 -    7.31 pin_arm_b lp 5/0
-    7.66 -   12.66 pin_arm_a lp 3/2
-    9.09 -   14.09 pin_arm_b lp 5/2
-    9.68 -   14.68 pin_arm_c lp 4/2 [checker]
-   14.68 -   19.68 pin_arm_a lp 4/1
-   16.36 -   21.36 pin_arm_b lp 5/1
-   16.81 -   21.81 pin_arm_c lp 5/3
-   21.17 -   26.17 pin_arm_a lp 3/3
-   21.81 -   24.81 pin_arm_b swage 5/1
-   21.81 -   24.81 pin_arm_c swage 5/3
-   26.52 -   31.52 pin_arm_b lp 4/3 [checker]
-   27.41 -   32.41 pin_arm_c lp 3/1 [checker]
-   28.20 -   31.20 pin_arm_a swage 5/0
-   31.52 -   34.52 pin_arm_b swage 4/3 [checker]
-   32.41 -   35.41 pin_arm_c swage 3/1 [checker]
-   33.33 -   36.33 pin_arm_a swage 4/1
-   36.71 -   39.71 pin_arm_b swage 4/2
-   37.50 -   40.50 pin_arm_c swage 3/0 [checker]
-   38.26 -   41.26 pin_arm_a swage 3/2
-   41.73 -   44.73 pin_arm_b swage 5/2
-   42.12 -   45.12 pin_arm_c swage 3/3 [checker]
-   42.47 -   45.47 pin_arm_a swage 4/0

## Stage 2, as set: 91.46 s

-   15.22 -   20.22 pin_arm_c lp 3/0 [checker]
-   20.22 -   25.22 pin_arm_a lp 3/2
-   25.22 -   30.22 pin_arm_c lp 3/1 [checker]
-   32.47 -   37.47 pin_arm_c lp 3/3 [checker]
-   37.47 -   40.47 pin_arm_a swage 3/0
-   43.06 -   46.06 pin_arm_a swage 3/2
-   46.61 -   51.61 pin_arm_c lp 5/0 [checker]
-   48.19 -   51.19 pin_arm_a swage 3/1
-   51.61 -   56.61 pin_arm_b lp 5/2
-   56.61 -   61.61 pin_arm_a lp 5/1
-   56.61 -   61.61 pin_arm_c lp 5/3
-   61.61 -   64.61 pin_arm_b swage 5/1
-   61.61 -   64.61 pin_arm_c swage 5/3
-   63.98 -   66.98 pin_arm_a swage 3/3
-   66.61 -   69.61 pin_arm_b swage 5/0
-   67.09 -   72.09 pin_arm_c lp 4/0 [checker]
-   71.34 -   74.34 pin_arm_b swage 5/2
-   72.09 -   77.09 pin_arm_a lp 4/2
-   77.09 -   82.09 pin_arm_b lp 4/3 [checker]
-   77.09 -   82.09 pin_arm_c lp 4/1
-   82.09 -   85.09 pin_arm_a swage 4/1
-   82.09 -   85.09 pin_arm_b swage 4/3 [checker]
-   85.09 -   88.09 pin_arm_c swage 4/2 [checker]
-   87.02 -   90.02 pin_arm_a swage 4/0

## Stage 3, free: 35.81 s

-    2.29 -    7.29 pin_arm_a lp 7/0
-    2.76 -    7.76 pin_arm_c lp 6/0 [checker]
-    7.29 -   12.29 pin_arm_b lp 7/2
-    8.77 -   13.77 pin_arm_a lp 6/2
-   12.29 -   17.29 pin_arm_c lp 7/1 [checker]
-   14.04 -   19.04 pin_arm_b lp 6/3 [checker]
-   15.81 -   20.81 pin_arm_a lp 6/1
-   19.70 -   24.70 pin_arm_c lp 7/3
-   20.81 -   23.81 pin_arm_a swage 6/1
-   20.81 -   23.81 pin_arm_b swage 6/3 [checker]
-   24.70 -   27.70 pin_arm_c swage 7/3
-   25.52 -   28.52 pin_arm_b swage 7/2
-   25.94 -   28.94 pin_arm_a swage 7/0
-   29.87 -   32.87 pin_arm_c swage 6/0 [checker]
-   30.29 -   33.29 pin_arm_b swage 7/1
-   30.42 -   33.42 pin_arm_a swage 6/2

## Stage 3, as set: 59.83 s

-   16.51 -   21.51 pin_arm_c lp 6/0 [checker]
-   21.51 -   26.51 pin_arm_a lp 6/2
-   26.51 -   31.51 pin_arm_b lp 6/3 [checker]
-   28.54 -   33.54 pin_arm_a lp 6/1
-   33.54 -   36.54 pin_arm_a swage 6/1
-   34.90 -   39.90 pin_arm_b lp 7/0
-   38.92 -   41.92 pin_arm_a swage 6/0
-   39.90 -   44.90 pin_arm_c lp 7/2 [checker]
-   44.90 -   49.90 pin_arm_a lp 7/1
-   44.90 -   49.90 pin_arm_b lp 7/3
-   47.44 -   50.44 pin_arm_c swage 6/2 [checker]
-   49.90 -   52.90 pin_arm_a swage 7/1
-   49.90 -   52.90 pin_arm_b swage 7/3
-   52.98 -   55.98 pin_arm_c swage 7/2 [checker]
-   54.14 -   57.14 pin_arm_a swage 6/3
-   54.64 -   57.64 pin_arm_b swage 7/0
