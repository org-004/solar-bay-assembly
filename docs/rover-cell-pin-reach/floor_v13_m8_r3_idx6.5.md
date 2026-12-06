# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); index 6.5 s; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 2 workers, interleaved, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 40.76, bound 32.22, gap 8.54 | 119.11 (proven) | 0; 0 (-; -) | pin_arm_a 29 s process; last step pin_arm_a swage 1/0 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 39.77, bound 31.96, gap 7.80 | 92.52 (proven) | 0; 0 (-; -) | pin_arm_a 29 s process; last step pin_arm_a swage 4/0 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 32.89 (proven) | 61.34 (proven) | 0; 0 (-; -) | pin_arm_a 21 s process; last step pin_arm_a swage 7/0 | 0.00 (pin_arm_a) | 16.00 |

Sum free: 113.41 (bound 97.07)

Sum as set: 272.97 (bound 272.97)

Sum process bound: 64.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3
- pin_arm_d: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 40.76 s

-    2.09 -    7.09 pin_arm_a lp 1/0
-    2.16 -    7.16 pin_arm_d lp 0/0 [checker]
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
-   22.31 -   25.31 pin_arm_b swage 2/1
-   23.06 -   26.06 pin_arm_c swage 2/0 [checker]
-   25.25 -   28.25 pin_arm_d swage 0/1 [checker]
-   26.71 -   29.71 pin_arm_a swage 1/1
-   27.55 -   30.55 pin_arm_b swage 1/2
-   28.18 -   31.18 pin_arm_c swage 2/3
-   30.17 -   33.17 pin_arm_d swage 1/3
-   31.18 -   34.18 pin_arm_a swage 0/3
-   33.23 -   36.23 pin_arm_b swage 2/2
-   34.18 -   37.18 pin_arm_c swage 0/2 [checker]
-   35.42 -   38.42 pin_arm_d swage 0/0 [checker]
-   35.69 -   38.69 pin_arm_a swage 1/0

## Stage 1, as set: 119.11 s

-   45.76 -   50.76 pin_arm_a lp 0/0
-   50.76 -   55.76 pin_arm_c lp 0/2 [checker]
-   55.76 -   60.76 pin_arm_d lp 0/3 [checker]
-   60.76 -   65.76 pin_arm_a lp 0/1
-   65.76 -   68.76 pin_arm_d swage 0/2 [checker]
-   67.58 -   70.58 pin_arm_a swage 0/3
-   70.65 -   73.65 pin_arm_d swage 0/0 [checker]
-   76.35 -   81.35 pin_arm_a lp 2/0
-   81.35 -   86.35 pin_arm_b lp 2/2
-   83.39 -   86.39 pin_arm_a swage 0/1
-   86.35 -   91.35 pin_arm_c lp 2/3
-   91.35 -   96.35 pin_arm_a lp 2/1
-   93.59 -   98.59 pin_arm_d lp 1/0 [checker]
-   96.36 -   99.36 pin_arm_b swage 2/3
-   98.59 -  103.59 pin_arm_c lp 1/2 [checker]
-  101.33 -  104.33 pin_arm_d swage 2/2 [checker]
-  101.51 -  104.51 pin_arm_a swage 2/1
-  103.59 -  108.59 pin_arm_b lp 1/3 [checker]
-  106.21 -  109.21 pin_arm_d swage 2/0 [checker]
-  108.59 -  113.59 pin_arm_c lp 1/1
-  113.59 -  116.59 pin_arm_a swage 1/0
-  113.59 -  116.59 pin_arm_b swage 1/2
-  113.59 -  116.59 pin_arm_d swage 1/3
-  114.03 -  117.03 pin_arm_c swage 1/1

## Stage 2, free: 39.77 s

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_d lp 3/0 [checker]
-    2.31 -    7.31 pin_arm_b lp 5/0
-    7.31 -   12.31 pin_arm_c lp 5/2 [checker]
-    7.66 -   12.66 pin_arm_a lp 3/2
-    9.06 -   14.06 pin_arm_b lp 4/2
-   12.31 -   17.31 pin_arm_d lp 5/3
-   14.70 -   19.70 pin_arm_a lp 3/3
-   15.32 -   20.32 pin_arm_c lp 4/3
-   17.31 -   22.31 pin_arm_b lp 5/1
-   19.92 -   24.92 pin_arm_d lp 3/1 [checker]
-   21.19 -   26.19 pin_arm_a lp 4/1
-   22.31 -   25.31 pin_arm_b swage 5/1
-   22.79 -   25.79 pin_arm_c swage 5/3
-   24.92 -   27.92 pin_arm_d swage 3/1 [checker]
-   26.19 -   29.19 pin_arm_a swage 4/1
-   27.92 -   30.92 pin_arm_c swage 4/2 [checker]
-   29.32 -   32.32 pin_arm_b swage 5/2
-   30.17 -   33.17 pin_arm_d swage 3/3 [checker]
-   31.12 -   34.12 pin_arm_a swage 3/2
-   33.09 -   36.09 pin_arm_c swage 4/3
-   34.06 -   37.06 pin_arm_b swage 5/0
-   34.79 -   37.79 pin_arm_d swage 3/0 [checker]
-   35.33 -   38.33 pin_arm_a swage 4/0

## Stage 2, as set: 92.52 s

-   15.22 -   20.22 pin_arm_a lp 3/0
-   22.80 -   27.80 pin_arm_a lp 3/2
-   29.84 -   34.84 pin_arm_a lp 3/3
-   34.84 -   39.84 pin_arm_c lp 3/1 [checker]
-   39.84 -   42.84 pin_arm_a swage 3/3
-   44.39 -   47.39 pin_arm_a swage 3/1
-   46.61 -   51.61 pin_arm_d lp 5/0 [checker]
-   49.52 -   52.52 pin_arm_a swage 3/0
-   51.61 -   56.61 pin_arm_c lp 5/2 [checker]
-   56.61 -   61.61 pin_arm_b lp 5/3
-   61.61 -   66.61 pin_arm_c lp 5/1 [checker]
-   66.61 -   69.61 pin_arm_a swage 5/0
-   66.61 -   69.61 pin_arm_b swage 5/3
-   67.09 -   72.09 pin_arm_d lp 4/0 [checker]
-   71.56 -   74.56 pin_arm_b swage 5/2
-   72.06 -   75.06 pin_arm_a swage 3/2
-   72.09 -   77.09 pin_arm_c lp 4/2 [checker]
-   74.97 -   77.97 pin_arm_d swage 5/1 [checker]
-   77.09 -   82.09 pin_arm_b lp 4/3 [checker]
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
-   26.62 -   29.62 pin_arm_d swage 7/3
-   27.12 -   30.12 pin_arm_c swage 6/0 [checker]
-   27.61 -   30.61 pin_arm_a swage 7/0

## Stage 3, as set: 61.34 s

-   16.51 -   21.51 pin_arm_a lp 6/0
-   21.51 -   26.51 pin_arm_d lp 6/2 [checker]
-   26.51 -   31.51 pin_arm_b lp 6/3 [checker]
-   31.51 -   36.51 pin_arm_d lp 6/1
-   34.90 -   39.90 pin_arm_a lp 7/0
-   36.51 -   39.51 pin_arm_c swage 6/2 [checker]
-   39.90 -   44.90 pin_arm_b lp 7/2
-   41.68 -   44.68 pin_arm_c swage 6/3
-   42.35 -   45.35 pin_arm_a swage 6/0
-   44.90 -   49.90 pin_arm_d lp 7/3
-   47.09 -   50.09 pin_arm_c swage 6/1
-   49.90 -   54.90 pin_arm_a lp 7/1
-   54.90 -   57.90 pin_arm_a swage 7/1
-   54.90 -   57.90 pin_arm_b swage 7/2
-   54.90 -   57.90 pin_arm_c swage 7/0 [checker]
-   54.90 -   57.90 pin_arm_d swage 7/3
