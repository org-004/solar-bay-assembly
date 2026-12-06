# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); index 0.0 s; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 39.45, bound 31.68, gap 7.77 | 119.02 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 24 s process; last step pin_arm_b swage 1/0 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 39.52, bound 31.83, gap 7.69 | 92.52 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_c 24 s process; last step pin_arm_a swage 3/2 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 32.84 (proven) | 61.34 (proven) | 3; 3 (-1,+1; -1,+1) | pin_arm_a 21 s process; last step pin_arm_a swage 7/2 | 0.00 (pin_arm_a) | 16.00 |

Sum free: 111.81 (bound 96.35)

Sum as set: 272.88 (bound 272.88)

Sum process bound: 64.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3
- pin_arm_d: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 39.45 s (4 indexes)

-    1.94 -    6.94 pin_arm_d lp 0/0 [checker]
-    2.31 -    7.31 pin_arm_b lp 2/0
-    2.76 -    7.76 pin_arm_c lp 1/0 [checker]
-    7.31 -   12.31 pin_arm_a lp 2/2 [index +1 (plan at slot 1)]
-    8.82 -   13.82 pin_arm_d lp 0/2 [checker]
-    9.52 -   14.52 pin_arm_c lp 1/2 [checker]
-   12.31 -   17.31 pin_arm_b lp 2/3
-   14.11 -   19.11 pin_arm_a lp 0/3
-   15.71 -   20.71 pin_arm_d lp 1/3
-   17.31 -   22.31 pin_arm_c lp 2/1 [checker]
-   19.51 -   24.51 pin_arm_b lp 0/1 [index -2 (plan at slot 2)]
-   20.71 -   25.71 pin_arm_a lp 1/1
-   22.31 -   25.31 pin_arm_c swage 2/1 [checker]
-   23.18 -   26.18 pin_arm_d swage 2/3
-   25.71 -   28.71 pin_arm_a swage 1/1
-   26.81 -   29.81 pin_arm_b swage 2/0
-   28.79 -   31.79 pin_arm_d swage 0/1 [checker]
-   29.05 -   32.05 pin_arm_c swage 0/2 [checker]
-   30.37 -   33.37 pin_arm_a swage 1/2
-   30.50 -   33.50 pin_arm_b swage 0/0 [index -2 (plan at slot 2)]
-   33.45 -   36.45 pin_arm_d swage 1/3
-   34.11 -   37.11 pin_arm_a swage 2/2 [index +1 (plan at slot 1)]
-   34.13 -   37.13 pin_arm_c swage 0/3 [checker]
-   34.20 -   37.20 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]

## Stage 1, as set: 119.02 s (4 indexes)

-   45.76 -   50.76 pin_arm_b lp 0/0 [index -2 (plan at slot 2)]
-   50.76 -   55.76 pin_arm_c lp 0/2 [checker]
-   55.76 -   60.76 pin_arm_b lp 0/3 [index -1 (checker at slot 1)]
-   60.76 -   65.76 pin_arm_c lp 0/1 [checker]
-   65.76 -   68.76 pin_arm_a swage 0/2
-   65.76 -   68.76 pin_arm_d swage 0/0 [checker]
-   68.78 -   71.78 pin_arm_b swage 0/1 [index -2 (plan at slot 2)]
-   76.35 -   81.35 pin_arm_d lp 2/0 [checker]
-   81.35 -   86.35 pin_arm_b lp 2/2
-   86.35 -   91.35 pin_arm_a lp 2/3 [index +1 (plan at slot 1)]
-   91.35 -   96.35 pin_arm_b lp 2/1
-   93.59 -   98.59 pin_arm_c lp 1/0 [checker]
-   96.35 -   99.35 pin_arm_d swage 2/2 [checker]
-   96.35 -   99.35 pin_arm_b swage 2/1
-   98.59 -  103.59 pin_arm_a lp 1/2
-  101.24 -  104.24 pin_arm_d swage 2/0 [checker]
-  101.26 -  104.26 pin_arm_c swage 0/3 [checker]
-  103.59 -  108.59 pin_arm_b lp 1/3 [checker]
-  107.40 -  110.40 pin_arm_c swage 2/3
-  108.59 -  113.59 pin_arm_d lp 1/1
-  113.59 -  116.59 pin_arm_a swage 1/2
-  113.59 -  116.59 pin_arm_c swage 1/3
-  113.59 -  116.59 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-  113.59 -  116.59 pin_arm_d swage 1/1

## Stage 2, free: 39.52 s (4 indexes)

-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    2.31 -    7.31 pin_arm_b lp 5/0
-    2.76 -    7.76 pin_arm_d lp 4/0 [checker]
-    7.31 -   12.31 pin_arm_a lp 5/2 [index +1 (plan at slot 1)]
-    8.82 -   13.82 pin_arm_c lp 3/2 [checker]
-    9.52 -   14.52 pin_arm_d lp 4/2 [checker]
-   12.31 -   17.31 pin_arm_b lp 5/3
-   14.44 -   19.44 pin_arm_a lp 3/3
-   15.95 -   20.95 pin_arm_c lp 4/3
-   17.31 -   22.31 pin_arm_d lp 5/1 [checker]
-   19.48 -   24.48 pin_arm_b lp 3/1 [index -2 (plan at slot 2)]
-   20.95 -   25.95 pin_arm_a lp 4/1
-   22.31 -   25.31 pin_arm_d swage 5/1 [checker]
-   23.42 -   26.42 pin_arm_c swage 5/3
-   24.48 -   27.48 pin_arm_b swage 3/1 [index -2 (plan at slot 2)]
-   25.95 -   28.95 pin_arm_a swage 4/1
-   27.98 -   30.98 pin_arm_d swage 4/2 [checker]
-   29.61 -   32.61 pin_arm_b swage 5/0
-   30.15 -   33.15 pin_arm_c swage 3/0 [checker]
-   30.88 -   33.88 pin_arm_a swage 4/0
-   33.16 -   36.16 pin_arm_d swage 4/3
-   34.35 -   37.35 pin_arm_b swage 5/2
-   34.77 -   37.77 pin_arm_c swage 3/3 [checker]
-   35.09 -   38.09 pin_arm_a swage 3/2

## Stage 2, as set: 92.52 s (4 indexes)

-   15.22 -   20.22 pin_arm_a lp 3/0
-   20.22 -   25.22 pin_arm_d lp 3/2 [checker]
-   25.22 -   30.22 pin_arm_c lp 3/3 [checker]
-   30.22 -   35.22 pin_arm_a lp 3/1
-   35.22 -   38.22 pin_arm_a swage 3/1
-   35.22 -   38.22 pin_arm_d swage 3/2 [checker]
-   46.61 -   51.61 pin_arm_b lp 5/0
-   51.61 -   56.61 pin_arm_d lp 5/2 [checker]
-   56.61 -   61.61 pin_arm_c lp 5/3
-   61.61 -   66.61 pin_arm_a lp 5/1
-   66.61 -   69.61 pin_arm_a swage 5/1
-   66.61 -   69.61 pin_arm_c swage 5/0 [checker]
-   66.61 -   69.61 pin_arm_d swage 5/3
-   67.09 -   72.09 pin_arm_b lp 4/0 [index -1 (plan at slot 2)]
-   71.98 -   74.98 pin_arm_a swage 3/3
-   72.09 -   77.09 pin_arm_c lp 4/2 [checker]
-   74.26 -   77.26 pin_arm_b swage 5/2
-   77.09 -   82.09 pin_arm_d lp 4/3
-   79.39 -   82.39 pin_arm_b swage 3/0 [index -2 (plan at slot 2)]
-   82.09 -   87.09 pin_arm_c lp 4/1
-   87.09 -   90.09 pin_arm_a swage 4/0
-   87.09 -   90.09 pin_arm_b swage 4/2
-   87.09 -   90.09 pin_arm_c swage 4/1
-   87.09 -   90.09 pin_arm_d swage 4/3

## Stage 3, free: 32.84 s (3 indexes)

-    1.45 -    6.45 pin_arm_a lp 6/0
-    2.29 -    7.29 pin_arm_b lp 7/0
-    6.45 -   11.45 pin_arm_c lp 6/2 [checker]
-    7.29 -   12.29 pin_arm_d lp 7/2 [checker]
-   11.45 -   16.45 pin_arm_a lp 6/3
-   12.29 -   17.29 pin_arm_b lp 7/3
-   16.45 -   21.45 pin_arm_d lp 6/1
-   17.68 -   22.68 pin_arm_a lp 7/1
-   21.45 -   24.45 pin_arm_c swage 6/2 [checker]
-   21.45 -   24.45 pin_arm_d swage 6/1
-   22.68 -   25.68 pin_arm_a swage 7/1
-   22.68 -   25.68 pin_arm_b swage 7/3
-   26.21 -   29.21 pin_arm_c swage 6/0 [checker]
-   26.85 -   29.85 pin_arm_d swage 6/3
-   27.42 -   30.42 pin_arm_b swage 7/0
-   27.49 -   30.49 pin_arm_a swage 7/2 [index +1 (plan at slot 1)]

## Stage 3, as set: 61.34 s (3 indexes)

-   16.51 -   21.51 pin_arm_c lp 6/0 [checker]
-   21.51 -   26.51 pin_arm_d lp 6/2 [checker]
-   26.51 -   31.51 pin_arm_c lp 6/3
-   31.51 -   36.51 pin_arm_d lp 6/1
-   34.90 -   39.90 pin_arm_a lp 7/0
-   36.51 -   39.51 pin_arm_b swage 6/1 [index -1 (plan at slot 2)]
-   39.38 -   42.38 pin_arm_d swage 6/2 [checker]
-   39.90 -   44.90 pin_arm_c lp 7/2 [checker]
-   41.40 -   44.40 pin_arm_b swage 6/0 [index -1 (plan at slot 2)]
-   44.90 -   49.90 pin_arm_d lp 7/3
-   47.91 -   50.91 pin_arm_c swage 6/3
-   49.90 -   54.90 pin_arm_a lp 7/1
-   54.90 -   57.90 pin_arm_a swage 7/1
-   54.90 -   57.90 pin_arm_b swage 7/2
-   54.90 -   57.90 pin_arm_c swage 7/3
-   54.90 -   57.90 pin_arm_d swage 7/0 [checker]
