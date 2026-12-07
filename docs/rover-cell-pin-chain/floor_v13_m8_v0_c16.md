Chain (task 251): V0: the serial chain, lp h0, h2, h3, h1 in turn, swages after lp h1 (247). R5: 188 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_50mm.json).

# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 48.77, bound 32.76, gap 16.01 | 123.33 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 47.47, bound 33.78, gap 13.68 | 96.46 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 4/0 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 37.74 (proven) | 64.83 (proven) | 0; 0 (-; -) | pin_arm_a 24 s process; last step pin_arm_b swage 6/2 | 0.00 (pin_arm_a) | 21.33 |

Sum free: 133.98 (bound 104.28)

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
-    8.57 -   13.57 pin_arm_a lp 0/2
-    9.68 -   14.68 pin_arm_c lp 1/2 [checker]
-    9.76 -   14.76 pin_arm_b lp 2/2
-   15.25 -   20.25 pin_arm_a lp 0/3
-   16.85 -   21.85 pin_arm_c lp 1/3
-   17.00 -   22.00 pin_arm_b lp 2/3
-   22.06 -   27.06 pin_arm_a lp 0/1
-   24.20 -   29.20 pin_arm_b lp 2/1
-   24.26 -   29.26 pin_arm_c lp 1/1
-   27.06 -   30.06 pin_arm_a swage 0/1
-   29.20 -   32.20 pin_arm_b swage 2/1
-   29.26 -   32.26 pin_arm_c swage 1/1
-   32.51 -   35.51 pin_arm_a swage 1/3
-   34.08 -   37.08 pin_arm_b swage 2/0
-   34.38 -   37.38 pin_arm_c swage 0/2 [checker]
-   37.44 -   40.44 pin_arm_a swage 1/2
-   38.82 -   41.82 pin_arm_b swage 2/3
-   39.27 -   42.27 pin_arm_c swage 0/0 [checker]
-   42.37 -   45.37 pin_arm_a swage 1/0
-   43.89 -   46.89 pin_arm_c swage 0/3 [checker]
-   44.02 -   47.02 pin_arm_b swage 2/2

## Stage 1, as set: 123.33 s

-   45.76 -   50.76 pin_arm_c lp 0/0 [checker]
-   52.65 -   57.65 pin_arm_c lp 0/2 [checker]
-   59.73 -   64.73 pin_arm_c lp 0/3 [checker]
-   64.73 -   69.73 pin_arm_a lp 0/1
-   69.73 -   72.73 pin_arm_c swage 0/0 [checker]
-   74.62 -   77.62 pin_arm_c swage 0/2 [checker]
-   76.35 -   81.35 pin_arm_a lp 2/0
-   79.24 -   82.24 pin_arm_c swage 0/1 [checker]
-   81.35 -   86.35 pin_arm_b lp 2/2
-   83.01 -   86.01 pin_arm_a swage 0/3
-   86.35 -   91.35 pin_arm_c lp 2/3
-   91.35 -   96.35 pin_arm_a lp 2/1
-   93.59 -   98.59 pin_arm_c lp 1/0 [checker]
-   96.35 -   99.35 pin_arm_b swage 2/3
-   98.59 -  103.59 pin_arm_a lp 1/2
-  101.33 -  104.33 pin_arm_c swage 2/2 [checker]
-  103.59 -  108.59 pin_arm_b lp 1/3 [checker]
-  105.40 -  108.40 pin_arm_a swage 2/1
-  108.59 -  113.59 pin_arm_c lp 1/1
-  110.83 -  113.83 pin_arm_b swage 2/0
-  113.59 -  116.59 pin_arm_a swage 1/1
-  115.99 -  118.99 pin_arm_c swage 1/3
-  116.09 -  119.09 pin_arm_b swage 1/2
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
-   37.58 -   40.58 pin_arm_c swage 3/0 [checker]
-   42.03 -   45.03 pin_arm_b swage 5/2
-   42.20 -   45.20 pin_arm_c swage 3/3 [checker]
-   43.03 -   46.03 pin_arm_a swage 4/0

## Stage 2, as set: 96.46 s

-   15.22 -   20.22 pin_arm_c lp 3/0 [checker]
-   20.22 -   25.22 pin_arm_a lp 3/2
-   25.22 -   30.22 pin_arm_c lp 3/3 [checker]
-   30.22 -   35.22 pin_arm_a lp 3/1
-   35.22 -   38.22 pin_arm_a swage 3/1
-   35.22 -   38.22 pin_arm_c swage 3/3 [checker]
-   40.35 -   43.35 pin_arm_a swage 3/2
-   46.61 -   51.61 pin_arm_a lp 5/0
-   51.61 -   56.61 pin_arm_b lp 5/2
-   56.61 -   61.61 pin_arm_c lp 5/3
-   61.61 -   66.61 pin_arm_a lp 5/1
-   66.61 -   69.61 pin_arm_a swage 5/1
-   66.61 -   69.61 pin_arm_b swage 5/3
-   67.09 -   72.09 pin_arm_c lp 4/0 [checker]
-   71.56 -   74.56 pin_arm_b swage 5/2
-   72.09 -   77.09 pin_arm_a lp 4/2
-   74.63 -   77.63 pin_arm_c swage 3/0 [checker]
-   77.09 -   82.09 pin_arm_b lp 4/3 [checker]
-   78.69 -   81.69 pin_arm_a swage 5/0
-   82.09 -   87.09 pin_arm_c lp 4/1
-   87.09 -   90.09 pin_arm_a swage 4/1
-   87.09 -   90.09 pin_arm_b swage 4/3 [checker]
-   90.09 -   93.09 pin_arm_c swage 4/2 [checker]
-   92.02 -   95.02 pin_arm_a swage 4/0

## Stage 3, free: 37.74 s

-    2.29 -    7.29 pin_arm_a lp 7/0
-    2.76 -    7.76 pin_arm_c lp 6/0 [checker]
-    7.29 -   12.29 pin_arm_b lp 7/2
-    8.77 -   13.77 pin_arm_a lp 6/2
-   12.29 -   17.29 pin_arm_c lp 7/3
-   14.04 -   19.04 pin_arm_b lp 6/3 [checker]
-   17.29 -   22.29 pin_arm_a lp 7/1
-   20.43 -   25.43 pin_arm_c lp 6/1
-   22.29 -   25.29 pin_arm_a swage 7/1
-   22.29 -   25.29 pin_arm_b swage 7/3
-   25.43 -   28.43 pin_arm_c swage 6/1
-   26.52 -   29.52 pin_arm_a swage 6/3
-   27.31 -   30.31 pin_arm_b swage 7/2
-   31.10 -   34.10 pin_arm_c swage 6/0 [checker]
-   31.45 -   34.45 pin_arm_a swage 7/0
-   32.49 -   35.49 pin_arm_b swage 6/2

## Stage 3, as set: 64.83 s

-   16.51 -   21.51 pin_arm_a lp 6/0
-   21.51 -   26.51 pin_arm_c lp 6/2 [checker]
-   26.51 -   31.51 pin_arm_a lp 6/3
-   31.51 -   36.51 pin_arm_c lp 6/1
-   34.90 -   39.90 pin_arm_a lp 7/0
-   39.38 -   42.38 pin_arm_c swage 6/2 [checker]
-   39.90 -   44.90 pin_arm_b lp 7/2
-   42.03 -   45.03 pin_arm_a swage 6/1
-   44.90 -   49.90 pin_arm_c lp 7/3
-   49.90 -   54.90 pin_arm_a lp 7/1
-   52.08 -   55.08 pin_arm_c swage 6/0 [checker]
-   54.90 -   57.90 pin_arm_a swage 7/1
-   54.90 -   57.90 pin_arm_b swage 7/3
-   57.90 -   60.90 pin_arm_c swage 7/2 [checker]
-   59.14 -   62.14 pin_arm_a swage 6/3
-   59.64 -   62.64 pin_arm_b swage 7/0
