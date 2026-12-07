Chain (task 251): V0: the serial chain, lp h0, h2, h3, h1 in turn, swages after lp h1 (247).

# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 48.77, bound 33.85, gap 14.93 | 123.33 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 47.47, bound 33.64, gap 13.83 | 96.46 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 4/0 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 37.24 (proven) | 64.83 (proven) | 0; 0 (-; -) | pin_arm_a 24 s process; last step pin_arm_a swage 6/0 | 0.00 (pin_arm_a) | 21.33 |

Sum free: 133.47 (bound 104.72)

Sum as set: 284.62 (bound 284.62)

Sum process bound: 85.33

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 48.77 s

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
-   24.20 -   29.20 pin_arm_b lp 2/1
-   27.29 -   30.29 pin_arm_a swage 1/1
-   27.38 -   30.38 pin_arm_c swage 0/1 [checker]
-   29.20 -   32.20 pin_arm_b swage 2/1
-   32.42 -   35.42 pin_arm_a swage 1/3
-   32.71 -   35.71 pin_arm_c swage 1/2 [checker]
-   34.08 -   37.08 pin_arm_b swage 2/0
-   37.47 -   40.47 pin_arm_c swage 1/0 [checker]
-   37.63 -   40.63 pin_arm_a swage 0/0
-   38.82 -   41.82 pin_arm_b swage 2/3
-   42.63 -   45.63 pin_arm_a swage 0/3
-   43.58 -   46.58 pin_arm_c swage 0/2 [checker]
-   44.02 -   47.02 pin_arm_b swage 2/2

## Stage 1, as set: 123.33 s

-   45.76 -   50.76 pin_arm_c lp 0/0 [checker]
-   50.76 -   55.76 pin_arm_a lp 0/2
-   55.76 -   60.76 pin_arm_c lp 0/3 [checker]
-   60.76 -   65.76 pin_arm_a lp 0/1
-   65.76 -   68.76 pin_arm_c swage 0/3 [checker]
-   67.57 -   70.57 pin_arm_a swage 0/0
-   70.85 -   73.85 pin_arm_c swage 0/2 [checker]
-   76.85 -   81.85 pin_arm_c lp 2/0 [checker]
-   81.85 -   86.85 pin_arm_b lp 2/2
-   84.73 -   87.73 pin_arm_c swage 0/1 [checker]
-   89.09 -   94.09 pin_arm_b lp 2/3
-   93.59 -   98.59 pin_arm_a lp 1/0
-   96.29 -  101.29 pin_arm_b lp 2/1
-   98.59 -  103.59 pin_arm_c lp 1/2 [checker]
-  101.29 -  104.29 pin_arm_a swage 2/1
-  103.59 -  108.59 pin_arm_b lp 1/3 [checker]
-  106.13 -  109.13 pin_arm_c swage 2/2 [checker]
-  108.59 -  113.59 pin_arm_a lp 1/1
-  111.01 -  114.01 pin_arm_c swage 2/0 [checker]
-  111.33 -  114.33 pin_arm_b swage 2/3
-  113.59 -  116.59 pin_arm_a swage 1/1
-  116.72 -  119.72 pin_arm_c swage 1/2 [checker]
-  116.74 -  119.74 pin_arm_b swage 1/3 [checker]
-  118.26 -  121.26 pin_arm_a swage 1/0

## Stage 2, free: 47.47 s

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    2.31 -    7.31 pin_arm_b lp 5/0
-    8.82 -   13.82 pin_arm_c lp 3/2 [checker]
-    8.82 -   13.82 pin_arm_a lp 4/2
-    9.09 -   14.09 pin_arm_b lp 5/2
-   15.75 -   20.75 pin_arm_a lp 3/3
-   15.95 -   20.95 pin_arm_c lp 4/3
-   16.07 -   21.07 pin_arm_b lp 5/3
-   22.24 -   27.24 pin_arm_a lp 4/1
-   22.91 -   27.91 pin_arm_b lp 5/1
-   23.08 -   28.08 pin_arm_c lp 3/1 [checker]
-   27.24 -   30.24 pin_arm_a swage 4/1
-   27.91 -   30.91 pin_arm_b swage 5/1
-   28.08 -   31.08 pin_arm_c swage 3/1 [checker]
-   32.28 -   35.28 pin_arm_a swage 4/2
-   32.70 -   35.70 pin_arm_c swage 3/2 [checker]
-   32.71 -   35.71 pin_arm_b swage 5/3
-   37.30 -   40.30 pin_arm_b swage 5/0
-   37.31 -   40.31 pin_arm_a swage 4/3
-   37.78 -   40.78 pin_arm_c swage 3/3 [checker]
-   42.03 -   45.03 pin_arm_b swage 5/2
-   42.41 -   45.41 pin_arm_c swage 3/0 [checker]
-   43.03 -   46.03 pin_arm_a swage 4/0

## Stage 2, as set: 96.46 s

-   15.22 -   20.22 pin_arm_c lp 3/0 [checker]
-   22.10 -   27.10 pin_arm_c lp 3/2 [checker]
-   29.19 -   34.19 pin_arm_c lp 3/3 [checker]
-   36.44 -   41.44 pin_arm_c lp 3/1 [checker]
-   41.44 -   44.44 pin_arm_a swage 3/1
-   46.57 -   49.57 pin_arm_a swage 3/0
-   46.61 -   51.61 pin_arm_b lp 5/0
-   51.61 -   56.61 pin_arm_c lp 5/2 [checker]
-   56.61 -   61.61 pin_arm_b lp 5/3
-   60.29 -   63.29 pin_arm_c swage 3/3 [checker]
-   61.61 -   66.61 pin_arm_a lp 5/1
-   66.61 -   69.61 pin_arm_b swage 5/3
-   67.09 -   72.09 pin_arm_c lp 4/0 [checker]
-   69.33 -   72.33 pin_arm_a swage 3/2
-   72.09 -   77.09 pin_arm_b lp 4/2
-   74.78 -   77.78 pin_arm_a swage 5/0
-   77.09 -   82.09 pin_arm_c lp 4/3
-   79.13 -   82.13 pin_arm_b swage 5/1
-   82.09 -   87.09 pin_arm_a lp 4/1
-   84.36 -   87.36 pin_arm_b swage 5/2
-   87.09 -   90.09 pin_arm_a swage 4/1
-   87.09 -   90.09 pin_arm_c swage 4/3
-   89.38 -   92.38 pin_arm_b swage 4/2
-   92.02 -   95.02 pin_arm_a swage 4/0

## Stage 3, free: 37.24 s

-    2.29 -    7.29 pin_arm_a lp 7/0
-    2.76 -    7.76 pin_arm_c lp 6/0 [checker]
-    7.29 -   12.29 pin_arm_b lp 7/2
-    8.77 -   13.77 pin_arm_a lp 6/2
-   12.29 -   17.29 pin_arm_c lp 7/3
-   14.04 -   19.04 pin_arm_b lp 6/3 [checker]
-   17.29 -   22.29 pin_arm_a lp 7/1
-   20.43 -   25.43 pin_arm_c lp 6/1
-   22.29 -   25.29 pin_arm_a swage 7/1
-   22.29 -   25.29 pin_arm_b swage 7/2
-   25.43 -   28.43 pin_arm_c swage 6/1
-   26.52 -   29.52 pin_arm_a swage 6/3
-   27.31 -   30.31 pin_arm_b swage 7/3
-   31.30 -   34.30 pin_arm_c swage 6/2 [checker]
-   32.05 -   35.05 pin_arm_b swage 7/0
-   32.24 -   35.24 pin_arm_a swage 6/0

## Stage 3, as set: 64.83 s

-   16.51 -   21.51 pin_arm_c lp 6/0 [checker]
-   21.51 -   26.51 pin_arm_a lp 6/2
-   26.51 -   31.51 pin_arm_c lp 6/3
-   31.51 -   36.51 pin_arm_a lp 6/1
-   34.90 -   39.90 pin_arm_b lp 7/0
-   36.51 -   39.51 pin_arm_a swage 6/1
-   39.90 -   44.90 pin_arm_c lp 7/2 [checker]
-   41.44 -   44.44 pin_arm_a swage 6/0
-   44.90 -   49.90 pin_arm_b lp 7/3
-   47.44 -   50.44 pin_arm_c swage 6/2 [checker]
-   49.90 -   54.90 pin_arm_a lp 7/1
-   54.90 -   57.90 pin_arm_a swage 7/1
-   54.90 -   57.90 pin_arm_b swage 7/3
-   54.90 -   57.90 pin_arm_c swage 7/2 [checker]
-   59.14 -   62.14 pin_arm_a swage 6/3
-   59.64 -   62.64 pin_arm_b swage 7/0
