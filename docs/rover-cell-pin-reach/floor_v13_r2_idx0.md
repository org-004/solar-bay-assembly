# rover_cell_v13, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 3 pin arms; index 0.0 s; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 46.53, bound 31.80, gap 14.72 | 123.99 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 32 s process; last step pin_arm_c swage 0/3 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 47.23, bound 31.96, gap 15.27 | 96.34 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 32 s process; last step pin_arm_b swage 5/2 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 49.15, bound 32.20, gap 16.95 | 82.33 (proven) | 4; 4 (-1,+1,+2; -1,+1,+2) | pin_arm_a 35 s process; last step pin_arm_a swage 7/3 | 0.00 (pin_arm_a) | 32.00 |

Sum free: 142.91 (bound 95.96)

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
-   28.90 -   31.90 pin_arm_a swage 1/3
-   32.00 -   35.00 pin_arm_c swage 0/2 [checker]
-   32.41 -   35.41 pin_arm_b swage 2/1
-   32.64 -   35.64 pin_arm_a swage 2/3 [index +1 (plan at slot 1)]
-   36.88 -   39.88 pin_arm_c swage 0/0 [checker]
-   37.41 -   40.41 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-   37.45 -   40.45 pin_arm_a swage 2/2 [index +1 (plan at slot 1)]
-   41.10 -   44.10 pin_arm_b swage 2/0
-   41.18 -   44.18 pin_arm_a swage 1/2
-   41.50 -   44.50 pin_arm_c swage 0/3 [checker]

## Stage 1, as set: 123.99 s (4 indexes)

-   45.76 -   50.76 pin_arm_a lp 0/0
-   50.76 -   55.76 pin_arm_c lp 0/2 [checker]
-   55.76 -   60.76 pin_arm_a lp 0/3
-   60.76 -   65.76 pin_arm_b lp 0/1 [index -2 (plan at slot 2)]
-   65.76 -   68.76 pin_arm_c swage 0/1 [checker]
-   70.85 -   73.85 pin_arm_c swage 0/0 [checker]
-   75.73 -   78.73 pin_arm_c swage 0/2 [checker]
-   77.01 -   82.01 pin_arm_a lp 2/0
-   80.82 -   83.82 pin_arm_c swage 0/3 [checker]
-   82.01 -   87.01 pin_arm_b lp 2/2
-   87.01 -   92.01 pin_arm_c lp 2/3
-   92.01 -   97.01 pin_arm_a lp 2/1
-   94.25 -   99.25 pin_arm_c lp 1/0 [checker]
-   97.01 -  100.01 pin_arm_b swage 2/3
-   99.25 -  104.25 pin_arm_a lp 1/2
-  101.72 -  104.72 pin_arm_c swage 2/0 [checker]
-  104.25 -  109.25 pin_arm_b lp 1/3 [checker]
-  106.06 -  109.06 pin_arm_a swage 2/1
-  109.25 -  114.25 pin_arm_c lp 1/1
-  112.18 -  115.18 pin_arm_b swage 2/2
-  114.25 -  117.25 pin_arm_a swage 1/1
-  117.12 -  120.12 pin_arm_c swage 1/2 [checker]
-  118.07 -  121.07 pin_arm_b swage 1/3 [checker]
-  118.91 -  121.91 pin_arm_a swage 1/0

## Stage 2, free: 47.23 s (4 indexes)

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    2.24 -    7.24 pin_arm_b lp 5/0
-    8.82 -   13.82 pin_arm_c lp 3/2 [checker]
-    8.90 -   13.90 pin_arm_b lp 4/2
-    9.23 -   14.23 pin_arm_a lp 5/2 [index +1 (plan at slot 1)]
-   15.91 -   20.91 pin_arm_c lp 3/3 [checker]
-   16.04 -   21.04 pin_arm_a lp 5/3 [index +1 (plan at slot 1)]
-   16.13 -   21.13 pin_arm_b lp 4/3 [checker]
-   22.64 -   27.64 pin_arm_a lp 5/1
-   22.88 -   27.88 pin_arm_b lp 4/1 [index -1 (plan at slot 2)]
-   23.16 -   28.16 pin_arm_c lp 3/1 [checker]
-   27.64 -   30.64 pin_arm_a swage 5/1
-   27.88 -   30.88 pin_arm_b swage 4/1 [index -1 (plan at slot 2)]
-   28.16 -   31.16 pin_arm_c swage 3/1 [checker]
-   32.24 -   35.24 pin_arm_a swage 4/3
-   32.78 -   35.78 pin_arm_c swage 3/2 [checker]
-   33.02 -   36.02 pin_arm_b swage 5/0
-   37.27 -   40.27 pin_arm_a swage 4/2
-   37.60 -   40.60 pin_arm_b swage 5/3
-   37.67 -   40.67 pin_arm_c swage 3/0 [checker]
-   42.29 -   45.29 pin_arm_c swage 3/3 [checker]
-   42.65 -   45.65 pin_arm_a swage 4/0
-   42.80 -   45.80 pin_arm_b swage 5/2

## Stage 2, as set: 96.34 s (4 indexes)

-   15.22 -   20.22 pin_arm_a lp 3/0
-   20.22 -   25.22 pin_arm_b lp 3/2 [index -1 (plan at slot 1)]
-   25.22 -   30.22 pin_arm_a lp 3/3
-   30.22 -   35.22 pin_arm_b lp 3/1 [index -2 (plan at slot 2)]
-   35.22 -   38.22 pin_arm_a swage 3/0
-   35.22 -   38.22 pin_arm_c swage 3/1 [checker]
-   36.97 -   39.97 pin_arm_b swage 3/3 [index -1 (checker at slot 1)]
-   40.80 -   43.80 pin_arm_a swage 3/2
-   46.50 -   51.50 pin_arm_a lp 5/0
-   51.50 -   56.50 pin_arm_b lp 5/2
-   56.50 -   61.50 pin_arm_a lp 5/3 [index +1 (plan at slot 1)]
-   61.50 -   66.50 pin_arm_b lp 5/1
-   66.50 -   69.50 pin_arm_b swage 5/1
-   66.50 -   69.50 pin_arm_c swage 5/0 [checker]
-   66.98 -   71.98 pin_arm_a lp 4/0
-   71.63 -   74.63 pin_arm_c swage 5/3
-   71.98 -   76.98 pin_arm_b lp 4/2
-   76.98 -   81.98 pin_arm_a lp 4/3
-   79.43 -   82.43 pin_arm_b swage 5/2
-   81.98 -   86.98 pin_arm_c lp 4/1
-   86.98 -   89.98 pin_arm_a swage 4/1
-   86.98 -   89.98 pin_arm_b swage 4/2
-   89.39 -   92.39 pin_arm_c swage 4/3
-   91.91 -   94.91 pin_arm_a swage 4/0

## Stage 3, free: 49.15 s (4 indexes)

-    2.29 -    7.29 pin_arm_a lp 8/0 [index +1 (plan at slot 2)]
-    2.31 -    7.31 pin_arm_b lp 6/0 [index -1 (plan at slot 2)]
-    3.49 -    8.49 pin_arm_c lp 7/0 [checker]
-    8.54 -   13.54 pin_arm_a lp 6/2
-    9.48 -   14.48 pin_arm_b lp 8/2
-   10.38 -   15.38 pin_arm_c lp 7/2 [checker]
-   15.57 -   20.57 pin_arm_a lp 6/3
-   16.29 -   21.29 pin_arm_b lp 8/3
-   17.63 -   22.63 pin_arm_c lp 7/3
-   22.05 -   27.05 pin_arm_a lp 8/1 [index +1 (plan at slot 2)]
-   23.46 -   28.46 pin_arm_b lp 6/1 [index -1 (plan at slot 2)]
-   25.03 -   30.03 pin_arm_c lp 7/1 [checker]
-   27.05 -   30.05 pin_arm_a swage 8/1 [index +1 (plan at slot 2)]
-   28.46 -   31.46 pin_arm_b swage 6/1 [index -1 (plan at slot 2)]
-   30.79 -   33.79 pin_arm_a swage 7/1
-   32.37 -   35.37 pin_arm_c swage 8/2 [checker]
-   33.59 -   36.59 pin_arm_b swage 6/2
-   35.27 -   38.27 pin_arm_a swage 6/3
-   37.13 -   40.13 pin_arm_c swage 8/0 [checker]
-   38.21 -   41.21 pin_arm_b swage 7/0
-   39.87 -   42.87 pin_arm_a swage 8/3 [index +2 (plan at slot 1)]
-   42.38 -   45.38 pin_arm_c swage 7/2 [checker]
-   43.34 -   46.34 pin_arm_b swage 6/0 [index -1 (plan at slot 2)]
-   43.60 -   46.60 pin_arm_a swage 7/3 [index +1 (plan at slot 1)]

## Stage 3, as set: 82.33 s (4 indexes)

-   15.81 -   20.81 pin_arm_a lp 6/0
-   20.81 -   25.81 pin_arm_b lp 6/2
-   25.81 -   30.81 pin_arm_a lp 6/3
-   30.81 -   35.81 pin_arm_c lp 6/1
-   33.90 -   38.90 pin_arm_b lp 7/0
-   35.81 -   38.81 pin_arm_a swage 6/2
-   35.81 -   38.81 pin_arm_c swage 6/1
-   41.20 -   46.20 pin_arm_b lp 7/2
-   41.26 -   44.26 pin_arm_a swage 6/0
-   46.20 -   51.20 pin_arm_c lp 7/3
-   47.04 -   50.04 pin_arm_a swage 6/3
-   51.20 -   56.20 pin_arm_b lp 7/1
-   52.45 -   57.45 pin_arm_a lp 8/0 [index +1 (plan at slot 2)]
-   57.45 -   62.45 pin_arm_c lp 8/2 [checker]
-   58.19 -   61.19 pin_arm_a swage 7/0
-   62.45 -   67.45 pin_arm_b lp 8/3
-   63.11 -   66.11 pin_arm_a swage 7/3 [index +1 (plan at slot 1)]
-   67.45 -   72.45 pin_arm_c lp 8/1
-   67.92 -   70.92 pin_arm_a swage 7/2 [index +1 (plan at slot 1)]
-   69.48 -   72.48 pin_arm_b swage 7/1
-   72.45 -   75.45 pin_arm_a swage 8/2 [index +2 (plan at slot 1)]
-   72.45 -   75.45 pin_arm_c swage 8/1
-   74.48 -   77.48 pin_arm_b swage 8/3
-   77.05 -   80.05 pin_arm_a swage 8/0 [index +1 (plan at slot 2)]
