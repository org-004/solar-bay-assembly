# rover_cell_v13, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 3 pin arms; index 0.0 s; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 2 workers, interleaved, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 46.53, bound 31.80, gap 14.72 | 123.99 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 32 s process; last step pin_arm_c swage 0/3 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 47.23, bound 31.94, gap 15.29 | 96.34 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 32 s process; last step pin_arm_b swage 5/2 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 49.09, bound 32.21, gap 16.88 | 82.33 (proven) | 4; 4 (-1,+1,+2; -1,+1,+2) | pin_arm_a 35 s process; last step pin_arm_a swage 7/0 | 0.00 (pin_arm_a) | 32.00 |

Sum free: 142.85 (bound 95.95)

Sum as set: 302.66 (bound 302.66)

Sum process bound: 96.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; index +1 (plan at slot 2): 3/0 3/1; index +2 (plan at slot 1): 3/2 3/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 46.53 s (4 indexes)

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.29 -    7.29 pin_arm_a lp 2/0
-    2.31 -    7.31 pin_arm_b lp 1/0 [index -1 (plan at slot 2)]
-    8.82 -   13.82 pin_arm_c lp 0/2 [checker]
-    8.89 -   13.89 pin_arm_a lp 2/2 [index +1 (plan at slot 1)]
-    9.62 -   14.62 pin_arm_b lp 1/2
-   15.70 -   20.70 pin_arm_a lp 2/3 [index +1 (plan at slot 1)]
-   15.71 -   20.71 pin_arm_c lp 1/3
-   16.96 -   21.96 pin_arm_b lp 0/3 [index -1 (checker at slot 1)]
-   22.30 -   27.30 pin_arm_a lp 2/1
-   22.38 -   27.38 pin_arm_c lp 0/1 [checker]
-   23.72 -   28.72 pin_arm_b lp 1/1 [index -1 (plan at slot 2)]
-   27.38 -   30.38 pin_arm_c swage 0/1 [checker]
-   28.72 -   31.72 pin_arm_b swage 1/1 [index -1 (plan at slot 2)]
-   28.90 -   31.90 pin_arm_a swage 2/3 [index +1 (plan at slot 1)]
-   32.00 -   35.00 pin_arm_c swage 0/2 [checker]
-   32.41 -   35.41 pin_arm_b swage 2/1
-   32.64 -   35.64 pin_arm_a swage 1/3
-   36.88 -   39.88 pin_arm_c swage 0/0 [checker]
-   37.41 -   40.41 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-   37.45 -   40.45 pin_arm_a swage 2/2 [index +1 (plan at slot 1)]
-   41.10 -   44.10 pin_arm_b swage 2/0
-   41.18 -   44.18 pin_arm_a swage 1/2
-   41.50 -   44.50 pin_arm_c swage 0/3 [checker]

## Stage 1, as set: 123.99 s (4 indexes)

-   45.76 -   50.76 pin_arm_a lp 0/0
-   50.76 -   55.76 pin_arm_b lp 0/2 [index -1 (plan at slot 1)]
-   55.76 -   60.76 pin_arm_c lp 0/3 [checker]
-   60.76 -   65.76 pin_arm_b lp 0/1 [index -2 (plan at slot 2)]
-   65.76 -   68.76 pin_arm_c swage 0/2 [checker]
-   67.52 -   70.52 pin_arm_b swage 0/3 [index -1 (checker at slot 1)]
-   70.65 -   73.65 pin_arm_c swage 0/0 [checker]
-   72.23 -   75.23 pin_arm_b swage 0/1 [index -2 (plan at slot 2)]
-   77.01 -   82.01 pin_arm_c lp 2/0 [checker]
-   82.01 -   87.01 pin_arm_b lp 2/2
-   87.01 -   92.01 pin_arm_c lp 2/3
-   92.01 -   97.01 pin_arm_a lp 2/1
-   94.25 -   99.25 pin_arm_b lp 1/0 [index -1 (plan at slot 2)]
-   98.61 -  101.61 pin_arm_a swage 2/3 [index +1 (plan at slot 1)]
-   99.25 -  104.25 pin_arm_c lp 1/2 [checker]
-  103.21 -  106.21 pin_arm_a swage 2/1
-  104.25 -  109.25 pin_arm_b lp 1/3 [checker]
-  106.50 -  109.50 pin_arm_c swage 2/0 [checker]
-  109.25 -  114.25 pin_arm_a lp 1/1
-  111.38 -  114.38 pin_arm_c swage 2/2 [checker]
-  114.25 -  117.25 pin_arm_a swage 1/1
-  117.39 -  120.39 pin_arm_c swage 1/3
-  118.26 -  121.26 pin_arm_b swage 1/2
-  118.91 -  121.91 pin_arm_a swage 1/0

## Stage 2, free: 47.23 s (4 indexes)

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    2.24 -    7.24 pin_arm_b lp 5/0
-    8.82 -   13.82 pin_arm_c lp 3/2 [checker]
-    8.90 -   13.90 pin_arm_b lp 4/2
-    8.97 -   13.97 pin_arm_a lp 5/2 [index +1 (plan at slot 1)]
-   15.78 -   20.78 pin_arm_a lp 5/3 [index +1 (plan at slot 1)]
-   15.95 -   20.95 pin_arm_c lp 4/3
-   16.13 -   21.13 pin_arm_b lp 3/3 [index -1 (checker at slot 1)]
-   22.38 -   27.38 pin_arm_a lp 5/1
-   22.88 -   27.88 pin_arm_b lp 4/1 [index -1 (plan at slot 2)]
-   23.08 -   28.08 pin_arm_c lp 3/1 [checker]
-   27.38 -   30.38 pin_arm_a swage 5/1
-   27.88 -   30.88 pin_arm_b swage 4/1 [index -1 (plan at slot 2)]
-   28.08 -   31.08 pin_arm_c swage 3/1 [checker]
-   31.98 -   34.98 pin_arm_a swage 4/3
-   32.70 -   35.70 pin_arm_c swage 3/2 [checker]
-   33.02 -   36.02 pin_arm_b swage 5/0
-   37.01 -   40.01 pin_arm_a swage 4/2
-   37.58 -   40.58 pin_arm_c swage 3/0 [checker]
-   37.60 -   40.60 pin_arm_b swage 5/3
-   42.20 -   45.20 pin_arm_c swage 3/3 [checker]
-   42.39 -   45.39 pin_arm_a swage 4/0
-   42.80 -   45.80 pin_arm_b swage 5/2

## Stage 2, as set: 96.34 s (4 indexes)

-   15.22 -   20.22 pin_arm_a lp 3/0
-   20.22 -   25.22 pin_arm_c lp 3/2 [checker]
-   25.22 -   30.22 pin_arm_b lp 3/3 [index -1 (checker at slot 1)]
-   30.22 -   35.22 pin_arm_c lp 3/1 [checker]
-   35.22 -   38.22 pin_arm_a swage 3/2
-   35.22 -   38.22 pin_arm_b swage 3/1 [index -2 (plan at slot 2)]
-   37.47 -   40.47 pin_arm_c swage 3/3 [checker]
-   40.21 -   43.21 pin_arm_b swage 3/0 [index -2 (plan at slot 2)]
-   46.50 -   51.50 pin_arm_a lp 5/0
-   51.50 -   56.50 pin_arm_b lp 5/2
-   56.50 -   61.50 pin_arm_a lp 5/3 [index +1 (plan at slot 1)]
-   61.50 -   66.50 pin_arm_b lp 5/1
-   66.50 -   69.50 pin_arm_a swage 5/0
-   66.50 -   69.50 pin_arm_b swage 5/1
-   66.98 -   71.98 pin_arm_c lp 4/0 [checker]
-   71.43 -   74.43 pin_arm_a swage 5/3 [index +1 (plan at slot 1)]
-   71.98 -   76.98 pin_arm_b lp 4/2
-   74.72 -   77.72 pin_arm_c swage 5/2 [checker]
-   76.98 -   81.98 pin_arm_a lp 4/3
-   81.98 -   86.98 pin_arm_b lp 4/1 [index -1 (plan at slot 2)]
-   86.98 -   89.98 pin_arm_a swage 4/1
-   86.98 -   89.98 pin_arm_c swage 4/2 [checker]
-   88.73 -   91.73 pin_arm_b swage 4/3 [checker]
-   91.91 -   94.91 pin_arm_a swage 4/0

## Stage 3, free: 49.09 s (4 indexes)

-    2.29 -    7.29 pin_arm_a lp 7/0
-    2.31 -    7.31 pin_arm_b lp 6/0 [index -1 (plan at slot 2)]
-    4.29 -    9.29 pin_arm_c lp 8/0 [checker]
-    8.54 -   13.54 pin_arm_a lp 6/2
-    9.48 -   14.48 pin_arm_b lp 8/2
-   12.31 -   17.32 pin_arm_c lp 7/2 [checker]
-   15.46 -   20.46 pin_arm_a lp 8/3 [index +2 (plan at slot 1)]
-   16.54 -   21.54 pin_arm_b lp 6/3 [checker]
-   20.46 -   25.46 pin_arm_c lp 8/1
-   21.20 -   26.20 pin_arm_a lp 7/3 [index +1 (plan at slot 1)]
-   23.74 -   28.74 pin_arm_b lp 6/1 [index -1 (plan at slot 2)]
-   26.93 -   29.93 pin_arm_a swage 8/3 [index +2 (plan at slot 1)]
-   27.72 -   32.72 pin_arm_c lp 7/1 [checker]
-   28.74 -   31.74 pin_arm_b swage 6/1 [index -1 (plan at slot 2)]
-   31.74 -   34.74 pin_arm_a swage 8/2 [index +2 (plan at slot 1)]
-   32.72 -   35.72 pin_arm_c swage 7/1 [checker]
-   33.87 -   36.87 pin_arm_b swage 7/3
-   35.48 -   38.48 pin_arm_a swage 7/2 [index +1 (plan at slot 1)]
-   38.39 -   41.39 pin_arm_c swage 6/2 [checker]
-   38.57 -   41.57 pin_arm_b swage 8/1
-   40.08 -   43.08 pin_arm_a swage 8/0 [index +1 (plan at slot 2)]
-   43.56 -   46.56 pin_arm_c swage 6/3
-   43.70 -   46.70 pin_arm_b swage 6/0 [index -1 (plan at slot 2)]
-   43.81 -   46.81 pin_arm_a swage 7/0

## Stage 3, as set: 82.33 s (4 indexes)

-   15.81 -   20.81 pin_arm_a lp 6/0
-   20.81 -   25.81 pin_arm_b lp 6/2
-   25.81 -   30.81 pin_arm_a lp 6/3
-   30.81 -   35.81 pin_arm_b lp 6/1 [index -1 (plan at slot 2)]
-   33.90 -   38.90 pin_arm_a lp 7/0
-   35.81 -   38.81 pin_arm_b swage 6/1 [index -1 (plan at slot 2)]
-   38.90 -   43.90 pin_arm_c lp 7/2 [checker]
-   40.15 -   43.15 pin_arm_a swage 6/2
-   40.80 -   43.80 pin_arm_b swage 6/0 [index -1 (plan at slot 2)]
-   45.07 -   50.07 pin_arm_a lp 7/3 [index +1 (plan at slot 1)]
-   46.00 -   49.00 pin_arm_b swage 6/3 [checker]
-   50.07 -   55.07 pin_arm_c lp 7/1 [checker]
-   52.45 -   57.45 pin_arm_b lp 8/0
-   56.70 -   59.70 pin_arm_c swage 7/2 [checker]
-   57.45 -   62.45 pin_arm_a lp 8/2 [index +2 (plan at slot 1)]
-   59.54 -   62.54 pin_arm_b swage 7/3
-   62.45 -   67.45 pin_arm_c lp 8/3
-   64.05 -   67.05 pin_arm_a swage 7/0
-   67.45 -   72.45 pin_arm_b lp 8/1
-   69.58 -   72.58 pin_arm_c swage 7/1 [checker]
-   72.45 -   75.45 pin_arm_a swage 8/2 [index +2 (plan at slot 1)]
-   74.51 -   77.51 pin_arm_b swage 8/3
-   74.83 -   77.83 pin_arm_c swage 8/1
-   77.05 -   80.05 pin_arm_a swage 8/0 [index +1 (plan at slot 2)]
