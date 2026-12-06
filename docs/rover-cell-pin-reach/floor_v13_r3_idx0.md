# rover_cell_v13, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); index 0.0 s; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 40.18, bound 31.57, gap 8.61 | 119.68 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_b 27 s process; last step pin_arm_c swage 0/3 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 39.52, bound 31.72, gap 7.80 | 92.41 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_b 24 s process; last step pin_arm_a swage 3/2 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 39.83, bound 32.01, gap 7.82 | 79.42 (proven) | 4; 4 (-1,+1,+2; -1,+1,+2) | pin_arm_a 27 s process; last step pin_arm_a swage 6/2 | 0.00 (pin_arm_a) | 24.00 |

Sum free: 119.54 (bound 95.30)

Sum as set: 291.51 (bound 291.51)

Sum process bound: 72.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; index +1 (plan at slot 2): 3/0 3/1; index +2 (plan at slot 1): 3/2 3/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3
- pin_arm_d: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 40.18 s (4 indexes)

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.09 -    7.09 pin_arm_a lp 1/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    6.94 -   11.94 pin_arm_d lp 0/2 [checker]
-    9.68 -   14.68 pin_arm_c lp 1/2 [checker]
-    9.76 -   14.76 pin_arm_b lp 2/2
-   11.94 -   16.94 pin_arm_a lp 0/3
-   14.76 -   19.76 pin_arm_d lp 2/3
-   16.85 -   21.85 pin_arm_c lp 1/3
-   17.55 -   22.55 pin_arm_b lp 0/1 [index -2 (plan at slot 2)]
-   19.76 -   24.76 pin_arm_a lp 2/1
-   22.55 -   25.55 pin_arm_b swage 0/1 [index -2 (plan at slot 2)]
-   22.90 -   27.90 pin_arm_d lp 1/1
-   23.74 -   26.74 pin_arm_c swage 0/2 [checker]
-   24.76 -   27.76 pin_arm_a swage 2/1
-   27.54 -   30.54 pin_arm_b swage 2/0
-   27.90 -   30.90 pin_arm_d swage 1/1
-   29.21 -   32.21 pin_arm_c swage 1/2 [checker]
-   29.36 -   32.36 pin_arm_a swage 2/3 [index +1 (plan at slot 1)]
-   31.23 -   34.23 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-   33.30 -   36.30 pin_arm_d swage 1/3
-   34.17 -   37.17 pin_arm_a swage 2/2 [index +1 (plan at slot 1)]
-   34.93 -   37.93 pin_arm_b swage 0/0 [index -2 (plan at slot 2)]
-   35.08 -   38.08 pin_arm_c swage 0/3 [checker]

## Stage 1, as set: 119.68 s (4 indexes)

-   45.76 -   50.76 pin_arm_d lp 0/0 [checker]
-   50.76 -   55.76 pin_arm_c lp 0/2 [checker]
-   55.76 -   60.76 pin_arm_b lp 0/3 [index -1 (checker at slot 1)]
-   60.76 -   65.76 pin_arm_a lp 0/1
-   65.76 -   68.76 pin_arm_b swage 0/0 [index -2 (plan at slot 2)]
-   65.76 -   68.76 pin_arm_c swage 0/3 [checker]
-   77.01 -   82.01 pin_arm_a lp 2/0
-   82.01 -   87.01 pin_arm_d lp 2/2 [checker]
-   84.04 -   87.04 pin_arm_a swage 0/1
-   87.01 -   92.01 pin_arm_b lp 2/3
-   92.01 -   97.01 pin_arm_c lp 2/1 [checker]
-   94.25 -   99.25 pin_arm_b lp 1/0 [index -1 (plan at slot 2)]
-   97.01 -  100.01 pin_arm_d swage 2/0 [checker]
-   99.25 -  104.25 pin_arm_a lp 1/2
-  100.42 -  103.42 pin_arm_c swage 0/2 [checker]
-  101.89 -  104.89 pin_arm_d swage 2/2 [checker]
-  104.25 -  109.25 pin_arm_b lp 1/3 [checker]
-  106.06 -  109.06 pin_arm_a swage 2/3 [index +1 (plan at slot 1)]
-  106.52 -  109.52 pin_arm_d swage 2/1 [checker]
-  109.25 -  114.25 pin_arm_c lp 1/1
-  114.25 -  117.25 pin_arm_a swage 1/2
-  114.25 -  117.25 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-  114.25 -  117.25 pin_arm_c swage 1/1
-  114.25 -  117.25 pin_arm_d swage 1/3

## Stage 2, free: 39.52 s (4 indexes)

-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    2.24 -    7.24 pin_arm_b lp 5/0
-    2.76 -    7.76 pin_arm_d lp 4/0 [checker]
-    7.24 -   12.24 pin_arm_a lp 5/2 [index +1 (plan at slot 1)]
-    8.82 -   13.82 pin_arm_c lp 3/2 [checker]
-    9.52 -   14.52 pin_arm_d lp 4/2 [checker]
-   12.24 -   17.24 pin_arm_b lp 5/3
-   14.37 -   19.37 pin_arm_a lp 3/3
-   15.95 -   20.95 pin_arm_c lp 4/3
-   17.24 -   22.24 pin_arm_d lp 5/1 [checker]
-   19.52 -   24.52 pin_arm_b lp 3/1 [index -2 (plan at slot 2)]
-   20.95 -   25.95 pin_arm_a lp 4/1
-   22.24 -   25.24 pin_arm_d swage 5/1 [checker]
-   23.42 -   26.42 pin_arm_c swage 5/3
-   24.52 -   27.52 pin_arm_b swage 3/1 [index -2 (plan at slot 2)]
-   25.95 -   28.95 pin_arm_a swage 4/1
-   27.33 -   30.33 pin_arm_d swage 5/0 [checker]
-   28.90 -   31.90 pin_arm_c swage 4/3
-   29.65 -   32.65 pin_arm_b swage 4/2
-   30.88 -   33.88 pin_arm_a swage 4/0
-   33.60 -   36.60 pin_arm_d swage 3/0 [checker]
-   34.30 -   37.30 pin_arm_c swage 3/3 [checker]
-   35.06 -   38.06 pin_arm_b swage 5/2
-   35.09 -   38.09 pin_arm_a swage 3/2

## Stage 2, as set: 92.41 s (4 indexes)

-   15.22 -   20.22 pin_arm_a lp 3/0
-   20.22 -   25.22 pin_arm_b lp 3/2 [index -1 (plan at slot 1)]
-   25.22 -   30.22 pin_arm_a lp 3/3
-   30.22 -   35.22 pin_arm_b lp 3/1 [index -2 (plan at slot 2)]
-   35.22 -   38.22 pin_arm_a swage 3/1
-   35.22 -   38.22 pin_arm_c swage 3/3 [checker]
-   35.22 -   38.22 pin_arm_d swage 3/0 [checker]
-   37.53 -   40.53 pin_arm_b swage 3/2 [index -1 (plan at slot 1)]
-   46.50 -   51.50 pin_arm_a lp 5/0
-   51.50 -   56.50 pin_arm_b lp 5/2
-   56.50 -   61.50 pin_arm_a lp 5/3 [index +1 (plan at slot 1)]
-   61.50 -   66.50 pin_arm_b lp 5/1
-   66.50 -   69.50 pin_arm_c swage 5/1 [checker]
-   66.50 -   69.50 pin_arm_d swage 5/3
-   66.98 -   71.98 pin_arm_a lp 4/0
-   68.54 -   71.54 pin_arm_b swage 5/0
-   71.12 -   74.12 pin_arm_c swage 5/2 [checker]
-   71.98 -   76.98 pin_arm_d lp 4/2 [checker]
-   76.98 -   81.98 pin_arm_a lp 4/3
-   81.98 -   86.98 pin_arm_d lp 4/1
-   86.98 -   89.98 pin_arm_a swage 4/0
-   86.98 -   89.98 pin_arm_b swage 4/2
-   86.98 -   89.98 pin_arm_c swage 4/3
-   86.98 -   89.98 pin_arm_d swage 4/1

## Stage 3, free: 39.83 s (4 indexes)

-    1.45 -    6.45 pin_arm_a lp 6/0
-    2.80 -    7.80 pin_arm_b lp 8/0
-    3.49 -    8.49 pin_arm_c lp 7/0 [checker]
-    6.45 -   11.45 pin_arm_d lp 6/2 [checker]
-    8.97 -   13.97 pin_arm_a lp 8/2 [index +2 (plan at slot 1)]
-    9.07 -   14.07 pin_arm_b lp 7/2
-   11.45 -   16.45 pin_arm_c lp 6/3
-   14.26 -   19.25 pin_arm_d lp 8/3
-   16.13 -   21.13 pin_arm_b lp 7/3
-   16.45 -   21.45 pin_arm_a lp 6/1
-   19.25 -   24.25 pin_arm_c lp 8/1
-   21.38 -   26.38 pin_arm_d lp 7/1 [checker]
-   21.45 -   24.45 pin_arm_a swage 6/1
-   23.20 -   26.20 pin_arm_b swage 6/3 [checker]
-   24.25 -   27.25 pin_arm_c swage 8/1
-   26.38 -   29.38 pin_arm_d swage 7/1 [checker]
-   26.48 -   29.48 pin_arm_a swage 8/0 [index +1 (plan at slot 2)]
-   27.92 -   30.92 pin_arm_b swage 7/2
-   28.96 -   31.96 pin_arm_c swage 7/3
-   30.22 -   33.22 pin_arm_a swage 7/0
-   31.71 -   34.71 pin_arm_d swage 8/2 [checker]
-   33.18 -   36.18 pin_arm_b swage 8/3
-   34.13 -   37.13 pin_arm_c swage 6/0 [checker]
-   34.46 -   37.46 pin_arm_a swage 6/2

## Stage 3, as set: 79.42 s (4 indexes)

-   15.81 -   20.81 pin_arm_d lp 6/0 [checker]
-   20.81 -   25.81 pin_arm_a lp 6/2
-   25.81 -   30.81 pin_arm_b lp 6/3 [checker]
-   30.81 -   35.81 pin_arm_d lp 6/1
-   33.90 -   38.90 pin_arm_c lp 7/0 [checker]
-   36.85 -   39.85 pin_arm_a swage 6/2
-   39.48 -   44.48 pin_arm_d lp 7/2 [checker]
-   44.48 -   49.48 pin_arm_a lp 7/3 [index +1 (plan at slot 1)]
-   48.16 -   51.16 pin_arm_d swage 6/1
-   49.48 -   54.48 pin_arm_b lp 7/1
-   52.45 -   57.45 pin_arm_a lp 8/0 [index +1 (plan at slot 2)]
-   54.83 -   57.83 pin_arm_d swage 7/2 [checker]
-   57.45 -   62.45 pin_arm_b lp 8/2
-   58.78 -   61.78 pin_arm_c swage 7/0 [checker]
-   60.08 -   63.08 pin_arm_d swage 7/3
-   62.45 -   67.45 pin_arm_a lp 8/3 [index +2 (plan at slot 1)]
-   64.53 -   67.53 pin_arm_c swage 6/3
-   64.62 -   67.62 pin_arm_b swage 6/0 [index -1 (plan at slot 2)]
-   67.45 -   72.45 pin_arm_d lp 8/1
-   69.05 -   72.05 pin_arm_a swage 7/1
-   72.45 -   75.45 pin_arm_b swage 8/2
-   72.45 -   75.45 pin_arm_c swage 8/3
-   72.45 -   75.45 pin_arm_d swage 8/1
-   73.98 -   76.98 pin_arm_a swage 8/0 [index +1 (plan at slot 2)]
