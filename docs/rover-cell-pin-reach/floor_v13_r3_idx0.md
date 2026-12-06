# rover_cell_v13, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); index 0.0 s; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 2 workers, interleaved, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 39.28, bound 31.62, gap 7.67 | 119.68 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 26 s process; last step pin_arm_b swage 2/3 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 39.63, bound 31.70, gap 7.93 | 92.41 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 27 s process; last step pin_arm_a swage 4/0 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 40.05, bound 32.00, gap 8.05 | 79.42 (proven) | 4; 4 (-1,+1,+2; -1,+1,+2) | pin_arm_a 27 s process; last step pin_arm_a swage 8/2 | 0.00 (pin_arm_a) | 24.00 |

Sum free: 118.96 (bound 95.31)

Sum as set: 291.51 (bound 291.51)

Sum process bound: 72.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; index +1 (plan at slot 2): 3/0 3/1; index +2 (plan at slot 1): 3/2 3/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3
- pin_arm_d: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 39.28 s (4 indexes)

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.09 -    7.09 pin_arm_a lp 1/0
-    3.49 -    8.49 pin_arm_d lp 2/0 [checker]
-    7.09 -   12.09 pin_arm_b lp 1/2
-    8.82 -   13.82 pin_arm_c lp 0/2 [checker]
-    9.02 -   14.02 pin_arm_a lp 2/2 [index +1 (plan at slot 1)]
-   12.09 -   17.09 pin_arm_d lp 1/3
-   14.43 -   19.43 pin_arm_b lp 0/3 [index -1 (checker at slot 1)]
-   15.83 -   20.83 pin_arm_a lp 2/3 [index +1 (plan at slot 1)]
-   17.09 -   22.09 pin_arm_c lp 1/1
-   19.43 -   24.43 pin_arm_d lp 0/1 [checker]
-   22.09 -   25.09 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-   22.09 -   25.09 pin_arm_c swage 1/1
-   22.43 -   27.43 pin_arm_a lp 2/1
-   24.43 -   27.43 pin_arm_d swage 0/1 [checker]
-   25.78 -   28.78 pin_arm_b swage 0/0 [index -2 (plan at slot 2)]
-   27.43 -   30.43 pin_arm_a swage 2/1
-   27.96 -   30.96 pin_arm_c swage 1/2 [checker]
-   29.05 -   32.05 pin_arm_d swage 0/2 [checker]
-   29.48 -   32.48 pin_arm_b swage 2/0
-   32.24 -   35.24 pin_arm_a swage 2/2 [index +1 (plan at slot 1)]
-   33.13 -   36.13 pin_arm_c swage 1/3
-   34.14 -   37.14 pin_arm_d swage 0/3 [checker]
-   34.21 -   37.21 pin_arm_b swage 2/3

## Stage 1, as set: 119.68 s (4 indexes)

-   45.76 -   50.76 pin_arm_c lp 0/0 [checker]
-   52.65 -   57.65 pin_arm_c lp 0/2 [checker]
-   57.65 -   62.65 pin_arm_b lp 0/3 [index -1 (checker at slot 1)]
-   62.65 -   67.65 pin_arm_c lp 0/1 [checker]
-   67.65 -   70.65 pin_arm_a swage 0/1
-   67.85 -   70.85 pin_arm_b swage 0/0 [index -2 (plan at slot 2)]
-   72.46 -   75.46 pin_arm_a swage 0/3
-   77.01 -   82.01 pin_arm_b lp 2/0
-   82.01 -   87.01 pin_arm_c lp 2/2 [checker]
-   87.01 -   92.01 pin_arm_d lp 2/3
-   92.01 -   97.01 pin_arm_b lp 2/1
-   94.25 -   99.25 pin_arm_a lp 1/0
-   97.01 -  100.01 pin_arm_c swage 2/1 [checker]
-   99.25 -  104.25 pin_arm_d lp 1/2 [checker]
-  101.17 -  104.17 pin_arm_a swage 2/2 [index +1 (plan at slot 1)]
-  102.09 -  105.09 pin_arm_c swage 2/0 [checker]
-  104.25 -  109.25 pin_arm_b lp 1/3 [checker]
-  106.21 -  109.21 pin_arm_a swage 0/2
-  107.22 -  110.22 pin_arm_c swage 2/3
-  109.25 -  114.25 pin_arm_d lp 1/1
-  114.25 -  117.25 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-  114.25 -  117.25 pin_arm_c swage 1/3
-  114.25 -  117.25 pin_arm_a swage 1/2
-  114.25 -  117.25 pin_arm_d swage 1/1

## Stage 2, free: 39.63 s (4 indexes)

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    3.49 -    8.49 pin_arm_b lp 5/0
-    6.45 -   11.45 pin_arm_d lp 4/2 [checker]
-    8.82 -   13.82 pin_arm_c lp 3/2 [checker]
-    8.97 -   13.97 pin_arm_a lp 5/2 [index +1 (plan at slot 1)]
-   11.45 -   16.45 pin_arm_b lp 4/3 [checker]
-   14.32 -   19.32 pin_arm_d lp 3/3 [checker]
-   16.45 -   21.45 pin_arm_a lp 4/1
-   16.56 -   21.56 pin_arm_c lp 5/3
-   19.32 -   24.32 pin_arm_b lp 3/1 [index -2 (plan at slot 2)]
-   21.45 -   24.45 pin_arm_a swage 4/1
-   23.13 -   28.13 pin_arm_d lp 5/1 [checker]
-   23.69 -   26.69 pin_arm_c swage 4/2 [checker]
-   24.32 -   27.32 pin_arm_b swage 3/1 [index -2 (plan at slot 2)]
-   25.94 -   28.94 pin_arm_a swage 3/3
-   28.13 -   31.13 pin_arm_d swage 5/1 [checker]
-   28.86 -   31.86 pin_arm_c swage 4/3
-   29.56 -   32.56 pin_arm_b swage 5/3
-   30.98 -   33.98 pin_arm_a swage 3/2
-   32.75 -   35.75 pin_arm_d swage 5/2 [checker]
-   34.12 -   37.12 pin_arm_c swage 3/0 [checker]
-   34.14 -   37.14 pin_arm_b swage 5/0
-   35.19 -   38.19 pin_arm_a swage 4/0

## Stage 2, as set: 92.41 s (4 indexes)

-   15.22 -   20.22 pin_arm_d lp 3/0 [checker]
-   20.22 -   25.22 pin_arm_b lp 3/2 [index -1 (plan at slot 1)]
-   25.22 -   30.22 pin_arm_d lp 3/3 [checker]
-   32.47 -   37.47 pin_arm_d lp 3/1 [checker]
-   37.47 -   40.47 pin_arm_a swage 3/0
-   42.69 -   45.69 pin_arm_a swage 3/3
-   46.50 -   51.50 pin_arm_c lp 5/0 [checker]
-   47.23 -   50.23 pin_arm_a swage 3/1
-   53.10 -   58.10 pin_arm_a lp 5/2 [index +1 (plan at slot 1)]
-   58.10 -   63.10 pin_arm_c lp 5/3
-   60.62 -   63.62 pin_arm_a swage 3/2
-   63.10 -   68.10 pin_arm_b lp 5/1
-   66.98 -   71.98 pin_arm_c lp 4/0 [checker]
-   70.19 -   73.19 pin_arm_d swage 5/0 [checker]
-   71.98 -   76.98 pin_arm_b lp 4/2
-   75.32 -   78.32 pin_arm_d swage 5/3
-   76.98 -   81.98 pin_arm_a lp 4/3
-   79.43 -   82.43 pin_arm_b swage 5/2
-   80.72 -   83.72 pin_arm_d swage 5/1 [checker]
-   81.98 -   86.98 pin_arm_c lp 4/1
-   86.98 -   89.98 pin_arm_a swage 4/2
-   86.98 -   89.98 pin_arm_b swage 4/0 [index -1 (plan at slot 2)]
-   86.98 -   89.98 pin_arm_c swage 4/1
-   86.98 -   89.98 pin_arm_d swage 4/3

## Stage 3, free: 40.05 s (4 indexes)

-    2.29 -    7.29 pin_arm_a lp 7/0
-    2.76 -    7.76 pin_arm_c lp 6/0 [checker]
-    2.80 -    7.80 pin_arm_b lp 8/0
-    7.29 -   12.29 pin_arm_d lp 7/2 [checker]
-    8.89 -   13.89 pin_arm_a lp 8/2 [index +2 (plan at slot 1)]
-    9.52 -   14.52 pin_arm_c lp 6/2 [checker]
-   12.29 -   17.29 pin_arm_b lp 7/3
-   14.42 -   19.42 pin_arm_d lp 8/3
-   15.82 -   20.82 pin_arm_a lp 6/3
-   17.29 -   22.29 pin_arm_c lp 7/1 [checker]
-   19.42 -   24.42 pin_arm_b lp 8/1
-   22.29 -   25.29 pin_arm_c swage 7/1 [checker]
-   22.42 -   25.42 pin_arm_a swage 7/3 [index +1 (plan at slot 1)]
-   23.36 -   28.36 pin_arm_d lp 6/1
-   24.42 -   27.42 pin_arm_b swage 8/1
-   26.16 -   29.16 pin_arm_a swage 8/3 [index +2 (plan at slot 1)]
-   28.36 -   31.36 pin_arm_c swage 6/2 [checker]
-   28.56 -   31.56 pin_arm_d swage 6/1
-   29.60 -   32.60 pin_arm_b swage 8/0
-   30.97 -   33.97 pin_arm_a swage 7/2 [index +1 (plan at slot 1)]
-   33.61 -   36.61 pin_arm_c swage 7/0 [checker]
-   34.23 -   37.23 pin_arm_d swage 6/0 [checker]
-   34.31 -   37.31 pin_arm_b swage 6/3 [checker]
-   34.70 -   37.70 pin_arm_a swage 8/2 [index +2 (plan at slot 1)]

## Stage 3, as set: 79.42 s (4 indexes)

-   15.81 -   20.81 pin_arm_a lp 6/0
-   20.81 -   25.81 pin_arm_c lp 6/2 [checker]
-   25.81 -   30.81 pin_arm_d lp 6/3
-   30.81 -   35.81 pin_arm_b lp 6/1 [index -1 (plan at slot 2)]
-   33.90 -   38.90 pin_arm_c lp 7/0 [checker]
-   35.81 -   38.81 pin_arm_d swage 6/0 [checker]
-   38.90 -   43.90 pin_arm_a lp 7/2 [index +1 (plan at slot 1)]
-   43.90 -   48.90 pin_arm_c lp 7/3
-   48.90 -   53.90 pin_arm_d lp 7/1 [checker]
-   52.45 -   57.45 pin_arm_a lp 8/0 [index +1 (plan at slot 2)]
-   53.90 -   56.90 pin_arm_b swage 7/2
-   53.90 -   56.90 pin_arm_c swage 7/1 [checker]
-   57.45 -   62.45 pin_arm_d lp 8/2 [checker]
-   58.19 -   61.19 pin_arm_a swage 7/0
-   60.04 -   63.04 pin_arm_c swage 6/3
-   62.45 -   67.45 pin_arm_b lp 8/3
-   63.22 -   66.22 pin_arm_a swage 6/1
-   67.45 -   72.45 pin_arm_c lp 8/1
-   68.60 -   71.60 pin_arm_a swage 7/3 [index +1 (plan at slot 1)]
-   69.19 -   72.19 pin_arm_b swage 6/2
-   72.45 -   75.45 pin_arm_d swage 8/3
-   72.45 -   75.45 pin_arm_c swage 8/1
-   73.70 -   76.70 pin_arm_a swage 8/0 [index +1 (plan at slot 2)]
-   73.97 -   76.97 pin_arm_b swage 8/2
