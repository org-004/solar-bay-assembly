# rover_cell_v13, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); index 6.5 s; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 2 workers, interleaved, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 40.76, bound 32.27, gap 8.49 | 119.77 (proven) | 0; 0 (-; -) | pin_arm_a 29 s process; last step pin_arm_a swage 1/0 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 39.77, bound 31.78, gap 7.98 | 92.41 (proven) | 0; 0 (-; -) | pin_arm_a 29 s process; last step pin_arm_a swage 3/2 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 41.69, bound 32.90, gap 8.79 | 82.41 (proven) | 0; 0 (-; -) | pin_arm_a 27 s process; last step pin_arm_b swage 8/3 | 0.00 (pin_arm_a) | 24.00 |

Sum free: 122.22 (bound 96.96)

Sum as set: 294.59 (bound 294.59)

Sum process bound: 72.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; index +1 (plan at slot 2): 3/0 3/1; index +2 (plan at slot 1): 3/2 3/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3
- pin_arm_d: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 40.76 s

-    1.94 -    6.94 pin_arm_d lp 0/0 [checker]
-    2.09 -    7.09 pin_arm_a lp 1/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    7.31 -   12.31 pin_arm_c lp 2/2 [checker]
-    8.57 -   13.57 pin_arm_a lp 0/2
-    9.62 -   14.62 pin_arm_b lp 1/2
-   12.31 -   17.31 pin_arm_d lp 2/3
-   15.25 -   20.25 pin_arm_a lp 0/3
-   15.32 -   20.32 pin_arm_c lp 1/3
-   17.31 -   22.31 pin_arm_b lp 2/1
-   20.25 -   25.25 pin_arm_d lp 0/1 [checker]
-   21.71 -   26.71 pin_arm_a lp 1/1
-   22.79 -   25.79 pin_arm_c swage 2/3
-   24.35 -   27.35 pin_arm_b swage 2/0
-   25.25 -   28.25 pin_arm_d swage 0/1 [checker]
-   26.71 -   29.71 pin_arm_a swage 1/1
-   28.80 -   31.80 pin_arm_c swage 0/0 [checker]
-   29.34 -   32.34 pin_arm_b swage 2/1
-   29.92 -   32.92 pin_arm_d swage 1/3
-   31.18 -   34.18 pin_arm_a swage 0/3
-   34.54 -   37.54 pin_arm_c swage 1/2 [checker]
-   34.80 -   37.80 pin_arm_d swage 0/2 [checker]
-   35.08 -   38.08 pin_arm_b swage 2/2
-   35.69 -   38.69 pin_arm_a swage 1/0

## Stage 1, as set: 119.77 s

-   45.76 -   50.76 pin_arm_c lp 0/0 [checker]
-   50.76 -   55.76 pin_arm_a lp 0/2
-   57.44 -   62.44 pin_arm_a lp 0/3
-   62.44 -   67.44 pin_arm_d lp 0/1 [checker]
-   67.44 -   70.44 pin_arm_a swage 0/1
-   67.44 -   70.44 pin_arm_c swage 0/2 [checker]
-   69.53 -   72.53 pin_arm_d swage 0/0 [checker]
-   74.15 -   77.15 pin_arm_d swage 0/3 [checker]
-   77.01 -   82.01 pin_arm_a lp 2/0
-   82.01 -   87.01 pin_arm_d lp 2/2 [checker]
-   87.01 -   92.01 pin_arm_c lp 2/3
-   92.01 -   97.01 pin_arm_a lp 2/1
-   94.25 -   99.25 pin_arm_d lp 1/0 [checker]
-   97.01 -  100.01 pin_arm_c swage 2/2 [checker]
-   97.01 -  100.01 pin_arm_b swage 2/3
-   99.25 -  104.25 pin_arm_a lp 1/2
-  101.75 -  104.75 pin_arm_b swage 2/0
-  102.25 -  105.25 pin_arm_c swage 2/1 [checker]
-  104.25 -  109.25 pin_arm_d lp 1/3
-  109.25 -  114.25 pin_arm_c lp 1/1
-  114.25 -  117.25 pin_arm_a swage 1/0
-  114.25 -  117.25 pin_arm_b swage 1/2
-  114.25 -  117.25 pin_arm_c swage 1/1
-  114.25 -  117.25 pin_arm_d swage 1/3

## Stage 2, free: 39.77 s

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    2.24 -    7.24 pin_arm_b lp 5/0
-    7.24 -   12.24 pin_arm_d lp 5/2 [checker]
-    7.66 -   12.66 pin_arm_a lp 3/2
-    9.35 -   14.35 pin_arm_b lp 4/2
-   12.24 -   17.24 pin_arm_c lp 5/3
-   14.70 -   19.70 pin_arm_a lp 3/3
-   15.25 -   20.25 pin_arm_d lp 4/3
-   17.24 -   22.24 pin_arm_b lp 5/1
-   19.85 -   24.85 pin_arm_c lp 3/1 [checker]
-   21.19 -   26.19 pin_arm_a lp 4/1
-   22.25 -   25.25 pin_arm_b swage 5/1
-   23.22 -   26.22 pin_arm_d swage 5/3
-   24.85 -   27.85 pin_arm_c swage 3/1 [checker]
-   26.19 -   29.19 pin_arm_a swage 4/1
-   27.92 -   30.92 pin_arm_b swage 5/2
-   28.69 -   31.69 pin_arm_d swage 4/3
-   29.93 -   32.94 pin_arm_c swage 3/0 [checker]
-   31.12 -   34.12 pin_arm_a swage 4/0
-   33.26 -   36.26 pin_arm_b swage 5/0
-   33.87 -   36.87 pin_arm_d swage 4/2 [checker]
-   34.56 -   37.56 pin_arm_c swage 3/3 [checker]
-   35.33 -   38.33 pin_arm_a swage 3/2

## Stage 2, as set: 92.41 s

-   15.22 -   20.22 pin_arm_a lp 3/0
-   22.80 -   27.80 pin_arm_a lp 3/2
-   29.84 -   34.84 pin_arm_a lp 3/3
-   34.84 -   39.84 pin_arm_c lp 3/1 [checker]
-   39.84 -   42.84 pin_arm_a swage 3/0
-   46.50 -   51.50 pin_arm_a lp 5/0
-   51.50 -   56.50 pin_arm_c lp 5/2 [checker]
-   53.53 -   56.53 pin_arm_a swage 3/3
-   56.50 -   61.50 pin_arm_b lp 5/3
-   58.57 -   61.57 pin_arm_a swage 3/2
-   61.50 -   66.50 pin_arm_d lp 5/1 [checker]
-   66.50 -   69.50 pin_arm_a swage 5/0
-   66.50 -   69.50 pin_arm_b swage 5/3
-   66.98 -   71.98 pin_arm_c lp 4/0 [checker]
-   68.12 -   71.12 pin_arm_d swage 5/2 [checker]
-   71.66 -   74.66 pin_arm_b swage 5/1
-   71.98 -   76.98 pin_arm_a lp 4/2
-   76.98 -   81.98 pin_arm_b lp 4/3 [checker]
-   78.79 -   81.79 pin_arm_a swage 3/1
-   81.98 -   86.98 pin_arm_d lp 4/1
-   86.98 -   89.98 pin_arm_a swage 4/0
-   86.98 -   89.98 pin_arm_b swage 4/2
-   86.98 -   89.98 pin_arm_c swage 4/3
-   86.98 -   89.98 pin_arm_d swage 4/1

## Stage 3, free: 41.69 s

-    1.45 -    6.45 pin_arm_a lp 6/0
-    2.80 -    7.80 pin_arm_b lp 8/0
-    6.45 -   11.45 pin_arm_d lp 6/2 [checker]
-    7.80 -   12.80 pin_arm_c lp 8/2 [checker]
-    8.90 -   13.90 pin_arm_a lp 7/0
-   11.45 -   16.45 pin_arm_b lp 6/3 [checker]
-   13.99 -   18.99 pin_arm_d lp 7/2 [checker]
-   14.97 -   19.97 pin_arm_c lp 8/3
-   16.45 -   21.45 pin_arm_a lp 6/1
-   18.99 -   23.99 pin_arm_b lp 7/3
-   21.12 -   26.12 pin_arm_d lp 8/1
-   21.45 -   24.45 pin_arm_a swage 6/1
-   23.99 -   28.99 pin_arm_c lp 7/1 [checker]
-   26.12 -   29.12 pin_arm_b swage 8/2
-   26.12 -   29.12 pin_arm_d swage 8/1
-   26.90 -   29.90 pin_arm_a swage 6/3
-   28.99 -   31.99 pin_arm_c swage 7/1 [checker]
-   30.82 -   33.82 pin_arm_d swage 7/3
-   31.14 -   34.14 pin_arm_b swage 8/0
-   31.93 -   34.93 pin_arm_a swage 7/0
-   33.61 -   36.61 pin_arm_c swage 7/2 [checker]
-   35.99 -   38.99 pin_arm_d swage 6/0 [checker]
-   36.18 -   39.18 pin_arm_a swage 6/2
-   36.42 -   39.42 pin_arm_b swage 8/3

## Stage 3, as set: 82.41 s

-   15.81 -   20.81 pin_arm_a lp 6/0
-   20.81 -   25.81 pin_arm_d lp 6/2 [checker]
-   25.81 -   30.81 pin_arm_b lp 6/3 [checker]
-   30.81 -   35.81 pin_arm_a lp 6/1
-   33.90 -   38.90 pin_arm_b lp 7/0
-   35.81 -   38.81 pin_arm_d swage 6/1
-   37.84 -   40.84 pin_arm_a swage 6/2
-   41.20 -   46.20 pin_arm_b lp 7/2
-   41.48 -   44.48 pin_arm_d swage 6/0 [checker]
-   46.66 -   51.66 pin_arm_d lp 7/3
-   47.95 -   50.95 pin_arm_b swage 6/3 [checker]
-   51.66 -   56.66 pin_arm_a lp 7/1
-   52.45 -   57.45 pin_arm_c lp 8/0 [checker]
-   56.66 -   59.66 pin_arm_a swage 7/1
-   56.66 -   59.66 pin_arm_d swage 7/2 [checker]
-   57.45 -   62.45 pin_arm_b lp 8/2
-   61.54 -   64.54 pin_arm_d swage 7/0 [checker]
-   62.45 -   67.45 pin_arm_c lp 8/3
-   64.02 -   67.02 pin_arm_b swage 7/3
-   67.45 -   72.45 pin_arm_d lp 8/1
-   72.45 -   75.45 pin_arm_b swage 8/2
-   72.45 -   75.45 pin_arm_c swage 8/0 [checker]
-   72.45 -   75.45 pin_arm_d swage 8/1
-   77.22 -   80.22 pin_arm_b swage 8/3
