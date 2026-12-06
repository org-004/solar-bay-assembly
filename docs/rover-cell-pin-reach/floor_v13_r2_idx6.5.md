# rover_cell_v13, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 3 pin arms; index 6.5 s; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 2 workers, interleaved, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 48.96, bound 28.11, gap 20.85 | 123.99 (proven) | 0; 0 (-; -) | pin_arm_b 32 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 48.27, bound 28.13, gap 20.13 | 96.34 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_b swage 5/2 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 49.72, bound 30.03, gap 19.70 | 86.35, bound 82.76, gap 3.59 | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_b swage 8/3 | 0.00 (pin_arm_a) | 32.00 |

Sum free: 146.95 (bound 86.27)

Sum as set: 306.68 (bound 303.09)

Sum process bound: 96.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; index +1 (plan at slot 2): 3/0 3/1; index +2 (plan at slot 1): 3/2 3/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 48.96 s

-    2.16 -    7.16 pin_arm_a lp 0/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    2.76 -    7.76 pin_arm_c lp 1/0 [checker]
-    8.97 -   13.97 pin_arm_a lp 1/2
-    9.76 -   14.76 pin_arm_b lp 2/2
-   10.01 -   15.01 pin_arm_c lp 0/2 [checker]
-   15.78 -   20.77 pin_arm_a lp 1/3
-   17.00 -   22.00 pin_arm_b lp 2/3
-   17.10 -   22.10 pin_arm_c lp 0/3 [checker]
-   22.81 -   27.81 pin_arm_a lp 1/1
-   24.28 -   29.28 pin_arm_b lp 2/1
-   24.35 -   29.35 pin_arm_c lp 0/1 [checker]
-   29.28 -   32.28 pin_arm_b swage 2/1
-   29.35 -   32.35 pin_arm_c swage 0/1 [checker]
-   29.37 -   32.37 pin_arm_a swage 0/0
-   34.02 -   37.02 pin_arm_c swage 1/3
-   34.18 -   37.18 pin_arm_a swage 1/2
-   34.27 -   37.27 pin_arm_b swage 2/0
-   38.90 -   41.90 pin_arm_c swage 0/2 [checker]
-   38.98 -   41.98 pin_arm_a swage 0/3
-   39.01 -   42.01 pin_arm_b swage 2/3
-   43.48 -   46.48 pin_arm_a swage 1/0
-   44.03 -   47.03 pin_arm_c swage 1/1
-   44.21 -   47.21 pin_arm_b swage 2/2

## Stage 1, as set: 123.99 s

-   45.76 -   50.76 pin_arm_c lp 0/0 [checker]
-   50.76 -   55.76 pin_arm_a lp 0/2
-   55.76 -   60.76 pin_arm_c lp 0/3 [checker]
-   60.76 -   65.76 pin_arm_a lp 0/1
-   65.76 -   68.76 pin_arm_a swage 0/1
-   65.76 -   68.76 pin_arm_c swage 0/2 [checker]
-   70.65 -   73.65 pin_arm_c swage 0/0 [checker]
-   75.27 -   78.27 pin_arm_c swage 0/3 [checker]
-   77.01 -   82.01 pin_arm_a lp 2/0
-   82.01 -   87.01 pin_arm_c lp 2/2 [checker]
-   87.01 -   92.01 pin_arm_b lp 2/3
-   92.01 -   97.01 pin_arm_a lp 2/1
-   94.25 -   99.25 pin_arm_c lp 1/0 [checker]
-   97.01 -  100.01 pin_arm_b swage 2/3
-   99.25 -  104.25 pin_arm_a lp 1/2
-  101.99 -  104.99 pin_arm_c swage 2/2 [checker]
-  104.25 -  109.25 pin_arm_b lp 1/3 [checker]
-  105.85 -  108.85 pin_arm_a swage 2/0
-  109.25 -  114.25 pin_arm_c lp 1/1
-  111.00 -  114.00 pin_arm_b swage 2/1
-  114.25 -  117.25 pin_arm_a swage 1/1
-  116.27 -  119.27 pin_arm_b swage 1/2
-  116.65 -  119.65 pin_arm_c swage 1/3
-  118.91 -  121.91 pin_arm_a swage 1/0

## Stage 2, free: 48.27 s

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    2.24 -    7.24 pin_arm_b lp 5/0
-    8.82 -   13.82 pin_arm_c lp 3/2 [checker]
-    8.82 -   13.82 pin_arm_a lp 4/2
-    9.62 -   14.62 pin_arm_b lp 5/2
-   15.86 -   20.86 pin_arm_a lp 4/3
-   15.91 -   20.91 pin_arm_c lp 3/3 [checker]
-   16.86 -   21.86 pin_arm_b lp 5/3
-   23.04 -   28.04 pin_arm_c lp 4/1
-   24.02 -   29.02 pin_arm_a lp 3/1
-   24.06 -   29.06 pin_arm_b lp 5/1
-   28.04 -   31.04 pin_arm_c swage 4/1
-   29.02 -   32.02 pin_arm_a swage 3/1
-   29.06 -   32.06 pin_arm_b swage 5/1
-   33.44 -   36.44 pin_arm_c swage 4/3
-   33.83 -   36.83 pin_arm_a swage 4/2
-   34.05 -   37.05 pin_arm_b swage 5/0
-   38.63 -   41.63 pin_arm_b swage 5/3
-   38.69 -   41.69 pin_arm_c swage 3/0 [checker]
-   39.21 -   42.21 pin_arm_a swage 3/2
-   43.31 -   46.31 pin_arm_c swage 3/3 [checker]
-   43.41 -   46.41 pin_arm_a swage 4/0
-   43.83 -   46.83 pin_arm_b swage 5/2

## Stage 2, as set: 96.34 s

-   15.22 -   20.22 pin_arm_a lp 3/0
-   22.80 -   27.80 pin_arm_a lp 3/2
-   29.84 -   34.84 pin_arm_a lp 3/3
-   36.39 -   41.39 pin_arm_a lp 3/1
-   41.39 -   44.39 pin_arm_a swage 3/1
-   41.39 -   44.39 pin_arm_c swage 3/0 [checker]
-   45.93 -   48.93 pin_arm_a swage 3/3
-   46.50 -   51.50 pin_arm_b lp 5/0
-   50.98 -   53.98 pin_arm_a swage 3/2
-   51.50 -   56.50 pin_arm_c lp 5/2 [checker]
-   58.39 -   63.39 pin_arm_b lp 5/3
-   63.39 -   68.39 pin_arm_c lp 5/1 [checker]
-   66.98 -   71.98 pin_arm_a lp 4/0
-   70.01 -   73.01 pin_arm_c swage 5/2 [checker]
-   71.98 -   76.98 pin_arm_b lp 4/2
-   76.98 -   81.98 pin_arm_c lp 4/3
-   78.91 -   81.91 pin_arm_b swage 5/1
-   81.98 -   86.98 pin_arm_a lp 4/1
-   84.06 -   87.06 pin_arm_b swage 5/3
-   84.72 -   87.72 pin_arm_c swage 5/0 [checker]
-   86.98 -   89.98 pin_arm_a swage 4/1
-   90.46 -   93.46 pin_arm_c swage 4/3
-   91.05 -   94.05 pin_arm_b swage 4/2
-   91.91 -   94.91 pin_arm_a swage 4/0

## Stage 3, free: 49.72 s

-    1.45 -    6.45 pin_arm_a lp 6/0
-    2.80 -    7.80 pin_arm_b lp 8/0
-    3.49 -    8.49 pin_arm_c lp 7/0 [checker]
-    8.90 -   13.90 pin_arm_a lp 6/2
-    9.86 -   14.86 pin_arm_b lp 8/2
-   10.38 -   15.38 pin_arm_c lp 7/2 [checker]
-   15.93 -   20.93 pin_arm_a lp 6/3
-   16.67 -   21.67 pin_arm_b lp 8/3
-   17.63 -   22.63 pin_arm_c lp 7/3
-   23.38 -   28.38 pin_arm_a lp 6/1
-   23.70 -   28.70 pin_arm_b lp 7/1
-   24.34 -   29.34 pin_arm_c lp 8/1
-   28.38 -   31.38 pin_arm_a swage 6/1
-   29.34 -   32.34 pin_arm_c swage 8/1
-   30.51 -   33.51 pin_arm_b swage 7/2
-   33.83 -   36.83 pin_arm_a swage 6/3
-   34.04 -   37.04 pin_arm_c swage 7/3
-   34.74 -   37.74 pin_arm_b swage 8/0
-   38.87 -   41.87 pin_arm_a swage 7/0
-   39.17 -   42.17 pin_arm_c swage 6/2 [checker]
-   39.76 -   42.76 pin_arm_b swage 8/2
-   43.80 -   46.80 pin_arm_a swage 7/1
-   43.93 -   46.93 pin_arm_c swage 6/0 [checker]
-   44.53 -   47.53 pin_arm_b swage 8/3

## Stage 3, as set: 86.35 s

-   15.81 -   20.81 pin_arm_c lp 6/0 [checker]
-   20.81 -   25.81 pin_arm_a lp 6/2
-   25.81 -   30.81 pin_arm_b lp 6/3 [checker]
-   33.90 -   38.90 pin_arm_b lp 7/0
-   38.69 -   43.69 pin_arm_a lp 6/1
-   38.90 -   43.90 pin_arm_c lp 7/2 [checker]
-   43.90 -   48.90 pin_arm_b lp 7/3
-   46.13 -   49.13 pin_arm_a swage 6/3
-   48.90 -   53.90 pin_arm_c lp 7/1 [checker]
-   51.17 -   54.17 pin_arm_a swage 6/2
-   52.45 -   57.45 pin_arm_b lp 8/0
-   56.62 -   59.62 pin_arm_a swage 6/0
-   57.45 -   62.45 pin_arm_c lp 8/2 [checker]
-   58.72 -   61.72 pin_arm_b swage 7/2
-   63.98 -   68.98 pin_arm_b lp 8/3
-   65.08 -   68.08 pin_arm_a swage 7/1
-   68.98 -   73.98 pin_arm_c lp 8/1
-   70.01 -   73.01 pin_arm_a swage 7/0
-   70.76 -   73.76 pin_arm_b swage 7/3
-   73.98 -   76.98 pin_arm_c swage 8/1
-   75.04 -   78.04 pin_arm_a swage 6/1
-   75.28 -   78.28 pin_arm_b swage 8/2
-   79.38 -   82.38 pin_arm_c swage 8/3
-   80.30 -   83.30 pin_arm_b swage 8/0
