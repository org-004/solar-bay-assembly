# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 3 pin arms; index 6.5 s; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 2 workers, interleaved, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 48.77, bound 28.47, gap 20.31 | 123.33 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 47.47, bound 28.26, gap 19.20 | 96.46 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 4/0 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 37.24 (proven) | 64.83 (proven) | 0; 0 (-; -) | pin_arm_a 24 s process; last step pin_arm_a swage 6/0 | 0.00 (pin_arm_a) | 21.33 |

Sum free: 133.47 (bound 93.97)

Sum as set: 284.62 (bound 284.62)

Sum process bound: 85.33

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 48.77 s

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.31 -    7.31 pin_arm_b lp 2/0
-    2.76 -    7.76 pin_arm_a lp 1/0
-    8.82 -   13.82 pin_arm_c lp 0/2 [checker]
-    9.69 -   14.69 pin_arm_a lp 1/2
-    9.76 -   14.76 pin_arm_b lp 2/2
-   15.71 -   20.71 pin_arm_c lp 1/3
-   16.49 -   21.49 pin_arm_a lp 0/3
-   17.00 -   22.00 pin_arm_b lp 2/3
-   22.38 -   27.38 pin_arm_c lp 0/1 [checker]
-   22.96 -   27.96 pin_arm_a lp 1/1
-   24.20 -   29.20 pin_arm_b lp 2/1
-   27.38 -   30.38 pin_arm_c swage 0/1 [checker]
-   27.96 -   30.96 pin_arm_a swage 1/1
-   29.20 -   32.20 pin_arm_b swage 2/1
-   32.46 -   35.46 pin_arm_c swage 1/0 [checker]
-   32.77 -   35.77 pin_arm_a swage 0/2
-   34.08 -   37.08 pin_arm_b swage 2/0
-   37.34 -   40.34 pin_arm_c swage 1/3
-   37.44 -   40.44 pin_arm_a swage 0/3
-   38.82 -   41.82 pin_arm_b swage 2/3
-   42.01 -   45.01 pin_arm_a swage 0/0
-   42.52 -   45.52 pin_arm_c swage 1/2 [checker]
-   44.02 -   47.02 pin_arm_b swage 2/2

## Stage 1, as set: 123.33 s

-   45.76 -   50.76 pin_arm_a lp 0/0
-   52.43 -   57.43 pin_arm_a lp 0/2
-   59.73 -   64.73 pin_arm_c lp 0/3 [checker]
-   64.73 -   69.73 pin_arm_a lp 0/1
-   69.73 -   72.73 pin_arm_c swage 0/0 [checker]
-   71.28 -   74.28 pin_arm_a swage 0/2
-   74.82 -   77.82 pin_arm_c swage 0/1 [checker]
-   76.35 -   81.35 pin_arm_a lp 2/0
-   81.35 -   86.35 pin_arm_c lp 2/2 [checker]
-   83.01 -   86.01 pin_arm_a swage 0/3
-   86.35 -   91.35 pin_arm_b lp 2/3
-   91.35 -   96.35 pin_arm_a lp 2/1
-   93.59 -   98.59 pin_arm_c lp 1/0 [checker]
-   96.35 -   99.35 pin_arm_b swage 2/2
-   98.59 -  103.59 pin_arm_a lp 1/2
-  103.09 -  106.09 pin_arm_b swage 2/3
-  103.59 -  108.59 pin_arm_c lp 1/3
-  107.83 -  110.83 pin_arm_b swage 2/0
-  108.59 -  113.59 pin_arm_a lp 1/1
-  111.73 -  114.73 pin_arm_c swage 2/1 [checker]
-  113.59 -  116.59 pin_arm_a swage 1/1
-  113.59 -  116.59 pin_arm_b swage 1/2
-  117.87 -  120.87 pin_arm_c swage 1/3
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

-   15.22 -   20.22 pin_arm_a lp 3/0
-   20.22 -   25.22 pin_arm_c lp 3/2 [checker]
-   25.22 -   30.22 pin_arm_a lp 3/3
-   30.22 -   35.22 pin_arm_c lp 3/1 [checker]
-   35.22 -   38.22 pin_arm_a swage 3/3
-   37.31 -   40.31 pin_arm_c swage 3/1 [checker]
-   40.26 -   43.26 pin_arm_a swage 3/2
-   45.84 -   48.84 pin_arm_a swage 3/0
-   46.61 -   51.61 pin_arm_c lp 5/0 [checker]
-   51.61 -   56.61 pin_arm_b lp 5/2
-   56.61 -   61.61 pin_arm_c lp 5/3
-   61.61 -   66.61 pin_arm_b lp 5/1
-   66.61 -   69.61 pin_arm_b swage 5/1
-   66.61 -   69.61 pin_arm_c swage 5/0 [checker]
-   67.09 -   72.09 pin_arm_a lp 4/0
-   71.85 -   74.85 pin_arm_b swage 5/2
-   72.09 -   77.09 pin_arm_c lp 4/2 [checker]
-   76.79 -   79.79 pin_arm_b swage 5/3
-   77.09 -   82.09 pin_arm_a lp 4/3
-   82.09 -   87.09 pin_arm_c lp 4/1
-   87.09 -   90.09 pin_arm_a swage 4/1
-   87.09 -   90.09 pin_arm_b swage 4/2
-   89.50 -   92.50 pin_arm_c swage 4/3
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
-   27.31 -   30.31 pin_arm_b swage 7/3
-   27.33 -   30.33 pin_arm_a swage 6/2
-   30.84 -   33.84 pin_arm_c swage 6/3
-   32.05 -   35.05 pin_arm_b swage 7/0
-   32.70 -   35.70 pin_arm_a swage 6/0

## Stage 3, as set: 64.83 s

-   16.51 -   21.51 pin_arm_a lp 6/0
-   21.51 -   26.51 pin_arm_c lp 6/2 [checker]
-   26.51 -   31.51 pin_arm_b lp 6/3 [checker]
-   31.51 -   36.51 pin_arm_c lp 6/1
-   34.90 -   39.90 pin_arm_a lp 7/0
-   36.51 -   39.51 pin_arm_c swage 6/1
-   39.90 -   44.90 pin_arm_b lp 7/2
-   42.35 -   45.35 pin_arm_a swage 6/0
-   44.90 -   49.90 pin_arm_c lp 7/3
-   47.12 -   50.12 pin_arm_b swage 6/2
-   49.90 -   54.90 pin_arm_a lp 7/1
-   54.90 -   57.90 pin_arm_a swage 7/1
-   54.90 -   57.90 pin_arm_b swage 7/3
-   54.90 -   57.90 pin_arm_c swage 7/2 [checker]
-   59.14 -   62.14 pin_arm_a swage 6/3
-   59.64 -   62.64 pin_arm_b swage 7/0
