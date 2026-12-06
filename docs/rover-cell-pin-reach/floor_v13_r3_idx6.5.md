# rover_cell_v13, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); index 6.5 s; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 40.54, bound 32.25, gap 8.30 | 119.77 (proven) | 0; 0 (-; -) | pin_arm_a 27 s process; last step pin_arm_a swage 0/2 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 39.63, bound 31.88, gap 7.75 | 92.41 (proven) | 0; 0 (-; -) | pin_arm_a 27 s process; last step pin_arm_a swage 4/0 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 41.37, bound 32.89, gap 8.49 | 82.41 (proven) | 0; 0 (-; -) | pin_arm_b 27 s process; last step pin_arm_a swage 6/0 | 0.00 (pin_arm_a) | 24.00 |

Sum free: 121.55 (bound 97.01)

Sum as set: 294.59 (bound 294.59)

Sum process bound: 72.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; index +1 (plan at slot 2): 3/0 3/1; index +2 (plan at slot 1): 3/2 3/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3
- pin_arm_d: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 40.54 s

-    1.94 -    6.94 pin_arm_d lp 0/0 [checker]
-    2.09 -    7.09 pin_arm_a lp 1/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    7.09 -   12.09 pin_arm_c lp 1/2 [checker]
-    8.57 -   13.57 pin_arm_a lp 0/2
-    9.76 -   14.76 pin_arm_b lp 2/2
-   12.09 -   17.09 pin_arm_d lp 1/3
-   14.96 -   19.96 pin_arm_c lp 0/3 [checker]
-   17.00 -   22.00 pin_arm_b lp 2/3
-   17.09 -   22.09 pin_arm_a lp 1/1
-   19.96 -   24.96 pin_arm_d lp 0/1 [checker]
-   22.09 -   25.09 pin_arm_a swage 1/1
-   23.77 -   28.77 pin_arm_c lp 2/1 [checker]
-   24.36 -   27.36 pin_arm_b swage 1/2
-   24.96 -   27.96 pin_arm_d swage 0/1 [checker]
-   26.56 -   29.56 pin_arm_a swage 0/3
-   28.77 -   31.77 pin_arm_c swage 2/1 [checker]
-   29.63 -   32.63 pin_arm_d swage 1/3
-   29.63 -   32.63 pin_arm_b swage 2/0
-   31.06 -   34.06 pin_arm_a swage 1/0
-   34.17 -   37.17 pin_arm_c swage 2/3
-   34.88 -   37.88 pin_arm_d swage 0/0 [checker]
-   35.04 -   38.04 pin_arm_b swage 2/2
-   35.54 -   38.54 pin_arm_a swage 0/2

## Stage 1, as set: 119.77 s

-   45.76 -   50.76 pin_arm_a lp 0/0
-   50.76 -   55.76 pin_arm_c lp 0/2 [checker]
-   55.76 -   60.76 pin_arm_a lp 0/3
-   60.76 -   65.76 pin_arm_c lp 0/1 [checker]
-   65.76 -   68.76 pin_arm_a swage 0/1
-   70.57 -   73.57 pin_arm_a swage 0/0
-   77.01 -   82.01 pin_arm_a lp 2/0
-   82.01 -   87.01 pin_arm_d lp 2/2 [checker]
-   83.94 -   86.94 pin_arm_a swage 0/2
-   87.01 -   92.01 pin_arm_b lp 2/3
-   88.61 -   91.61 pin_arm_a swage 0/3
-   94.25 -   99.25 pin_arm_d lp 1/0 [checker]
-   94.29 -   99.29 pin_arm_b lp 2/1
-   99.25 -  104.25 pin_arm_a lp 1/2
-   99.29 -  102.29 pin_arm_b swage 2/1
-   99.41 -  102.41 pin_arm_c swage 2/3
-  101.99 -  104.99 pin_arm_d swage 2/2 [checker]
-  104.25 -  109.25 pin_arm_b lp 1/3 [checker]
-  106.87 -  109.87 pin_arm_d swage 2/0 [checker]
-  109.25 -  114.25 pin_arm_c lp 1/1
-  114.25 -  117.25 pin_arm_a swage 1/0
-  114.25 -  117.25 pin_arm_b swage 1/2
-  114.25 -  117.25 pin_arm_c swage 1/1
-  114.25 -  117.25 pin_arm_d swage 1/3

## Stage 2, free: 39.63 s

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_d lp 3/0 [checker]
-    2.24 -    7.24 pin_arm_b lp 5/0
-    6.45 -   11.45 pin_arm_c lp 4/2 [checker]
-    7.66 -   12.66 pin_arm_a lp 3/2
-    9.62 -   14.62 pin_arm_b lp 5/2
-   11.45 -   16.45 pin_arm_d lp 4/3
-   14.32 -   19.32 pin_arm_c lp 3/3 [checker]
-   16.45 -   21.45 pin_arm_a lp 4/1
-   16.86 -   21.86 pin_arm_b lp 5/3
-   19.32 -   24.32 pin_arm_d lp 3/1 [checker]
-   21.45 -   24.45 pin_arm_a swage 4/1
-   23.13 -   28.13 pin_arm_c lp 5/1 [checker]
-   23.70 -   26.70 pin_arm_b swage 4/2
-   24.32 -   27.32 pin_arm_d swage 3/1 [checker]
-   25.94 -   28.94 pin_arm_a swage 3/3
-   28.13 -   31.13 pin_arm_c swage 5/1 [checker]
-   28.32 -   31.32 pin_arm_b swage 5/0
-   29.45 -   32.45 pin_arm_d swage 4/3
-   30.98 -   33.98 pin_arm_a swage 3/2
-   32.75 -   35.75 pin_arm_c swage 5/2 [checker]
-   32.90 -   35.90 pin_arm_b swage 5/3
-   34.70 -   37.70 pin_arm_d swage 3/0 [checker]
-   35.19 -   38.19 pin_arm_a swage 4/0

## Stage 2, as set: 92.41 s

-   15.22 -   20.22 pin_arm_a lp 3/0
-   20.22 -   25.22 pin_arm_c lp 3/2 [checker]
-   25.22 -   30.22 pin_arm_a lp 3/3
-   30.22 -   35.22 pin_arm_c lp 3/1 [checker]
-   35.22 -   38.22 pin_arm_a swage 3/0
-   35.22 -   38.22 pin_arm_c swage 3/1 [checker]
-   35.22 -   38.22 pin_arm_d swage 3/3 [checker]
-   40.80 -   43.80 pin_arm_a swage 3/2
-   46.50 -   51.50 pin_arm_a lp 5/0
-   51.50 -   56.50 pin_arm_b lp 5/2
-   56.50 -   61.50 pin_arm_d lp 5/3
-   61.50 -   66.50 pin_arm_a lp 5/1
-   66.50 -   69.50 pin_arm_b swage 5/3
-   66.50 -   69.50 pin_arm_c swage 5/1 [checker]
-   66.98 -   71.98 pin_arm_d lp 4/0 [checker]
-   68.43 -   71.43 pin_arm_a swage 5/0
-   71.98 -   76.98 pin_arm_b lp 4/2
-   76.98 -   81.98 pin_arm_a lp 4/3
-   79.43 -   82.43 pin_arm_b swage 5/2
-   81.98 -   86.98 pin_arm_d lp 4/1
-   86.98 -   89.98 pin_arm_a swage 4/0
-   86.98 -   89.98 pin_arm_b swage 4/2
-   86.98 -   89.98 pin_arm_c swage 4/3
-   86.98 -   89.98 pin_arm_d swage 4/1

## Stage 3, free: 41.37 s

-    1.45 -    6.45 pin_arm_a lp 6/0
-    2.24 -    7.24 pin_arm_b lp 7/0
-    4.29 -    9.29 pin_arm_c lp 8/0 [checker]
-    7.24 -   12.24 pin_arm_d lp 7/2 [checker]
-    8.90 -   13.90 pin_arm_a lp 6/2
-    9.29 -   14.29 pin_arm_b lp 8/2
-   12.24 -   17.24 pin_arm_c lp 7/3
-   14.37 -   19.37 pin_arm_d lp 8/3
-   15.93 -   20.93 pin_arm_a lp 6/3
-   17.24 -   22.24 pin_arm_b lp 7/1
-   19.37 -   24.37 pin_arm_c lp 8/1
-   22.24 -   25.24 pin_arm_b swage 7/1
-   23.38 -   28.38 pin_arm_a lp 6/1
-   24.37 -   27.37 pin_arm_c swage 8/1
-   24.37 -   27.37 pin_arm_d swage 8/0 [checker]
-   26.92 -   29.92 pin_arm_b swage 8/2
-   29.50 -   32.50 pin_arm_c swage 6/2 [checker]
-   29.63 -   32.63 pin_arm_d swage 7/2 [checker]
-   30.83 -   33.83 pin_arm_a swage 6/3
-   31.45 -   34.45 pin_arm_b swage 7/3
-   34.75 -   37.75 pin_arm_c swage 7/0 [checker]
-   36.18 -   39.18 pin_arm_b swage 8/3
-   36.30 -   39.30 pin_arm_d swage 6/1
-   36.62 -   39.62 pin_arm_a swage 6/0

## Stage 3, as set: 82.41 s

-   15.81 -   20.81 pin_arm_c lp 6/0 [checker]
-   20.81 -   25.81 pin_arm_a lp 6/2
-   25.81 -   30.81 pin_arm_c lp 6/3
-   33.90 -   38.90 pin_arm_a lp 7/0
-   38.90 -   43.90 pin_arm_b lp 7/2
-   40.94 -   45.94 pin_arm_a lp 6/1
-   45.94 -   48.94 pin_arm_c swage 6/1
-   45.96 -   50.96 pin_arm_b lp 7/3
-   47.97 -   50.97 pin_arm_a swage 6/2
-   52.45 -   57.45 pin_arm_d lp 8/0 [checker]
-   52.90 -   57.90 pin_arm_a lp 7/1
-   57.45 -   62.45 pin_arm_c lp 8/2 [checker]
-   57.90 -   60.90 pin_arm_a swage 7/1
-   57.90 -   60.90 pin_arm_b swage 7/2
-   62.45 -   67.45 pin_arm_d lp 8/3
-   62.92 -   65.92 pin_arm_b swage 7/3
-   63.62 -   66.62 pin_arm_a swage 6/0
-   67.45 -   72.45 pin_arm_c lp 8/1
-   71.48 -   74.48 pin_arm_a swage 7/0
-   72.45 -   75.45 pin_arm_b swage 8/2
-   72.45 -   75.45 pin_arm_c swage 8/1
-   72.45 -   75.45 pin_arm_d swage 8/0 [checker]
-   76.51 -   79.51 pin_arm_a swage 6/3
-   77.22 -   80.22 pin_arm_b swage 8/3
