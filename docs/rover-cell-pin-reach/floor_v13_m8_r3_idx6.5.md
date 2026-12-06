# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); index 6.5 s; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 40.62, bound 28.22, gap 12.39 | 119.11 (proven) | 0; 0 (-; -) | pin_arm_a 27 s process; last step pin_arm_a swage 0/3 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 39.63, bound 31.93, gap 7.70 | 92.52 (proven) | 0; 0 (-; -) | pin_arm_a 27 s process; last step pin_arm_a swage 4/0 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 32.89 (proven) | 61.34 (proven) | 0; 0 (-; -) | pin_arm_a 21 s process; last step pin_arm_a swage 7/0 | 0.00 (pin_arm_a) | 16.00 |

Sum free: 113.13 (bound 93.04)

Sum as set: 272.97 (bound 272.97)

Sum process bound: 64.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3
- pin_arm_d: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 40.62 s

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.09 -    7.09 pin_arm_a lp 1/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    6.94 -   11.94 pin_arm_d lp 0/2 [checker]
-    9.02 -   14.02 pin_arm_a lp 1/2
-    9.76 -   14.76 pin_arm_b lp 2/2
-   11.94 -   16.94 pin_arm_c lp 0/3 [checker]
-   14.02 -   19.02 pin_arm_d lp 1/3
-   16.94 -   21.94 pin_arm_a lp 0/1
-   17.00 -   22.00 pin_arm_b lp 2/3
-   19.07 -   24.07 pin_arm_c lp 1/1
-   21.94 -   24.94 pin_arm_a swage 0/1
-   22.55 -   27.55 pin_arm_d lp 2/1 [checker]
-   24.07 -   27.07 pin_arm_c swage 1/1
-   24.69 -   27.69 pin_arm_b swage 1/2
-   26.48 -   29.48 pin_arm_a swage 0/2
-   28.49 -   31.49 pin_arm_d swage 2/1 [checker]
-   29.19 -   32.19 pin_arm_c swage 0/0 [checker]
-   29.96 -   32.96 pin_arm_b swage 2/0
-   30.96 -   33.96 pin_arm_a swage 1/0
-   33.90 -   36.90 pin_arm_d swage 2/3
-   34.45 -   37.45 pin_arm_c swage 1/3
-   35.37 -   38.37 pin_arm_b swage 2/2
-   35.47 -   38.47 pin_arm_a swage 0/3

## Stage 1, as set: 119.11 s

-   45.76 -   50.76 pin_arm_a lp 0/0
-   52.43 -   57.43 pin_arm_a lp 0/2
-   59.11 -   64.11 pin_arm_a lp 0/3
-   64.11 -   69.11 pin_arm_d lp 0/1 [checker]
-   69.11 -   72.11 pin_arm_c swage 0/1 [checker]
-   76.35 -   81.35 pin_arm_a lp 2/0
-   81.35 -   86.35 pin_arm_b lp 2/2
-   83.01 -   86.01 pin_arm_a swage 0/3
-   86.35 -   91.35 pin_arm_c lp 2/3
-   87.58 -   90.58 pin_arm_a swage 0/0
-   91.35 -   96.35 pin_arm_b lp 2/1
-   93.59 -   98.59 pin_arm_c lp 1/0 [checker]
-   96.35 -   99.35 pin_arm_a swage 2/0
-   96.35 -   99.35 pin_arm_b swage 2/1
-   98.59 -  103.59 pin_arm_d lp 1/2 [checker]
-  101.28 -  104.28 pin_arm_a swage 0/2
-  102.03 -  105.03 pin_arm_b swage 2/2
-  103.59 -  108.59 pin_arm_c lp 1/3
-  107.23 -  110.23 pin_arm_b swage 2/3
-  108.59 -  113.59 pin_arm_d lp 1/1
-  113.59 -  116.59 pin_arm_a swage 1/0
-  113.59 -  116.59 pin_arm_b swage 1/2
-  113.59 -  116.59 pin_arm_c swage 1/3
-  114.03 -  117.03 pin_arm_d swage 1/1

## Stage 2, free: 39.63 s

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    2.31 -    7.31 pin_arm_b lp 5/0
-    6.45 -   11.45 pin_arm_d lp 4/2 [checker]
-    7.66 -   12.66 pin_arm_a lp 3/2
-    9.09 -   14.09 pin_arm_b lp 5/2
-   11.45 -   16.45 pin_arm_c lp 4/3
-   14.32 -   19.32 pin_arm_d lp 3/3 [checker]
-   16.07 -   21.07 pin_arm_b lp 5/3
-   16.45 -   21.45 pin_arm_a lp 4/1
-   19.32 -   24.32 pin_arm_c lp 3/1 [checker]
-   21.45 -   24.45 pin_arm_a swage 4/1
-   22.20 -   25.20 pin_arm_d swage 4/2 [checker]
-   22.91 -   27.91 pin_arm_b lp 5/1
-   24.32 -   27.32 pin_arm_c swage 3/1 [checker]
-   25.94 -   28.94 pin_arm_a swage 3/3
-   27.91 -   30.91 pin_arm_b swage 5/1
-   27.91 -   30.91 pin_arm_d swage 5/2 [checker]
-   29.45 -   32.45 pin_arm_c swage 4/3
-   30.98 -   33.98 pin_arm_a swage 3/2
-   32.71 -   35.71 pin_arm_b swage 5/3
-   32.79 -   35.79 pin_arm_d swage 5/0 [checker]
-   34.70 -   37.70 pin_arm_c swage 3/0 [checker]
-   35.19 -   38.19 pin_arm_a swage 4/0

## Stage 2, as set: 92.52 s

-   15.22 -   20.22 pin_arm_a lp 3/0
-   20.22 -   25.22 pin_arm_c lp 3/2 [checker]
-   25.22 -   30.22 pin_arm_a lp 3/3
-   30.22 -   35.22 pin_arm_c lp 3/1 [checker]
-   35.22 -   38.22 pin_arm_a swage 3/0
-   35.22 -   38.22 pin_arm_c swage 3/1 [checker]
-   35.22 -   38.22 pin_arm_d swage 3/3 [checker]
-   40.80 -   43.80 pin_arm_a swage 3/2
-   46.61 -   51.61 pin_arm_a lp 5/0
-   51.61 -   56.61 pin_arm_b lp 5/2
-   56.61 -   61.61 pin_arm_c lp 5/3
-   61.61 -   66.61 pin_arm_a lp 5/1
-   66.61 -   69.61 pin_arm_b swage 5/1
-   66.61 -   69.61 pin_arm_d swage 5/3
-   67.09 -   72.09 pin_arm_c lp 4/0 [checker]
-   68.54 -   71.54 pin_arm_a swage 5/0
-   72.09 -   77.09 pin_arm_b lp 4/2
-   77.09 -   82.09 pin_arm_a lp 4/3
-   79.14 -   82.14 pin_arm_b swage 5/2
-   82.09 -   87.09 pin_arm_d lp 4/1
-   87.09 -   90.09 pin_arm_a swage 4/0
-   87.09 -   90.09 pin_arm_b swage 4/2
-   87.09 -   90.09 pin_arm_c swage 4/3
-   87.09 -   90.09 pin_arm_d swage 4/1

## Stage 3, free: 32.89 s

-    1.45 -    6.45 pin_arm_a lp 6/0
-    2.24 -    7.24 pin_arm_b lp 7/0
-    6.45 -   11.45 pin_arm_c lp 6/2 [checker]
-    7.24 -   12.24 pin_arm_d lp 7/2 [checker]
-   11.45 -   16.45 pin_arm_a lp 6/3
-   12.24 -   17.24 pin_arm_b lp 7/3
-   16.45 -   21.45 pin_arm_c lp 6/1
-   17.68 -   22.68 pin_arm_a lp 7/1
-   21.45 -   24.45 pin_arm_b swage 6/3 [checker]
-   21.45 -   24.45 pin_arm_c swage 6/1
-   21.45 -   24.45 pin_arm_d swage 6/2 [checker]
-   22.68 -   25.68 pin_arm_a swage 7/1
-   26.16 -   29.16 pin_arm_b swage 7/2
-   26.58 -   29.58 pin_arm_d swage 7/3
-   27.12 -   30.12 pin_arm_c swage 6/0 [checker]
-   27.61 -   30.61 pin_arm_a swage 7/0

## Stage 3, as set: 61.34 s

-   16.51 -   21.51 pin_arm_d lp 6/0 [checker]
-   21.51 -   26.51 pin_arm_b lp 6/2
-   26.51 -   31.51 pin_arm_d lp 6/3
-   31.51 -   36.51 pin_arm_a lp 6/1
-   34.90 -   39.90 pin_arm_d lp 7/0 [checker]
-   36.51 -   39.51 pin_arm_c swage 6/3
-   38.54 -   41.54 pin_arm_a swage 6/2
-   39.90 -   44.90 pin_arm_b lp 7/2
-   41.63 -   44.63 pin_arm_c swage 6/0 [checker]
-   43.58 -   46.58 pin_arm_a swage 6/1
-   44.90 -   49.90 pin_arm_d lp 7/3
-   49.90 -   54.90 pin_arm_a lp 7/1
-   54.90 -   57.90 pin_arm_a swage 7/1
-   54.90 -   57.90 pin_arm_b swage 7/2
-   54.90 -   57.90 pin_arm_c swage 7/3
-   54.90 -   57.90 pin_arm_d swage 7/0 [checker]
