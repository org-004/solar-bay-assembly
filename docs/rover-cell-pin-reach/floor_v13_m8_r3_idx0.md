# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); index 0.0 s; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 2 workers, interleaved, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 39.77, bound 31.66, gap 8.10 | 119.02 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_c 26 s process; last step pin_arm_c swage 0/3 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 40.02, bound 31.83, gap 8.19 | 92.52 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 26 s process; last step pin_arm_d swage 3/0 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 32.84 (proven) | 61.34 (proven) | 3; 3 (-1,+1; -1,+1) | pin_arm_a 21 s process; last step pin_arm_a swage 7/2 | 0.00 (pin_arm_a) | 16.00 |

Sum free: 112.63 (bound 96.33)

Sum as set: 272.88 (bound 272.88)

Sum process bound: 64.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3
- pin_arm_d: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 39.77 s (4 indexes)

-    2.16 -    7.16 pin_arm_a lp 0/0
-    2.76 -    7.76 pin_arm_c lp 1/0 [checker]
-    3.49 -    8.49 pin_arm_d lp 2/0 [checker]
-    7.16 -   12.16 pin_arm_b lp 0/2 [index -1 (plan at slot 1)]
-    9.52 -   14.52 pin_arm_c lp 1/2 [checker]
-   10.38 -   15.38 pin_arm_d lp 2/2 [checker]
-   12.16 -   17.16 pin_arm_a lp 0/3
-   15.38 -   20.38 pin_arm_b lp 2/3
-   17.16 -   22.16 pin_arm_c lp 0/1 [checker]
-   18.38 -   23.38 pin_arm_d lp 1/3
-   20.38 -   25.38 pin_arm_a lp 2/1
-   22.16 -   25.16 pin_arm_b swage 0/0 [index -2 (plan at slot 2)]
-   24.41 -   29.41 pin_arm_c lp 1/1
-   25.05 -   28.05 pin_arm_d swage 0/1 [checker]
-   25.38 -   28.38 pin_arm_a swage 2/1
-   25.85 -   28.85 pin_arm_b swage 2/0
-   29.41 -   32.41 pin_arm_c swage 1/1
-   29.72 -   32.72 pin_arm_d swage 1/3
-   29.96 -   32.96 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-   30.18 -   33.18 pin_arm_a swage 2/2 [index +1 (plan at slot 1)]
-   33.92 -   36.92 pin_arm_a swage 1/2
-   34.60 -   37.60 pin_arm_d swage 0/2 [checker]
-   34.70 -   37.70 pin_arm_b swage 2/3
-   34.86 -   37.86 pin_arm_c swage 0/3 [checker]

## Stage 1, as set: 119.02 s (4 indexes)

-   45.76 -   50.76 pin_arm_c lp 0/0 [checker]
-   50.76 -   55.76 pin_arm_d lp 0/2 [checker]
-   55.76 -   60.76 pin_arm_b lp 0/3 [index -1 (checker at slot 1)]
-   60.76 -   65.76 pin_arm_d lp 0/1 [checker]
-   65.76 -   68.76 pin_arm_a swage 0/3
-   65.76 -   68.76 pin_arm_b swage 0/0 [index -2 (plan at slot 2)]
-   65.77 -   68.77 pin_arm_c swage 0/2 [checker]
-   70.58 -   73.58 pin_arm_a swage 0/1
-   76.35 -   81.35 pin_arm_a lp 2/0
-   81.35 -   86.35 pin_arm_d lp 2/2 [checker]
-   86.35 -   91.35 pin_arm_b lp 2/3
-   91.35 -   96.35 pin_arm_c lp 2/1 [checker]
-   93.59 -   98.59 pin_arm_d lp 1/0 [checker]
-   97.97 -  100.97 pin_arm_c swage 2/2 [checker]
-   98.59 -  103.59 pin_arm_b lp 1/2
-  101.46 -  104.46 pin_arm_d swage 2/1 [checker]
-  102.86 -  105.86 pin_arm_c swage 2/0 [checker]
-  103.59 -  108.59 pin_arm_a lp 1/3
-  107.98 -  110.98 pin_arm_c swage 2/3
-  108.59 -  113.59 pin_arm_d lp 1/1
-  113.59 -  116.59 pin_arm_a swage 1/2
-  113.59 -  116.59 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-  113.59 -  116.59 pin_arm_c swage 1/3
-  113.59 -  116.59 pin_arm_d swage 1/1

## Stage 2, free: 40.02 s (4 indexes)

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    3.49 -    8.49 pin_arm_d lp 5/0 [checker]
-    6.45 -   11.45 pin_arm_b lp 4/2
-    8.68 -   13.68 pin_arm_a lp 3/2
-   10.38 -   15.38 pin_arm_d lp 5/2 [checker]
-   11.45 -   16.45 pin_arm_c lp 4/3
-   13.68 -   18.68 pin_arm_b lp 3/3 [index -1 (checker at slot 1)]
-   16.45 -   21.45 pin_arm_a lp 4/1
-   17.63 -   22.63 pin_arm_d lp 5/3
-   18.68 -   23.68 pin_arm_c lp 3/1 [checker]
-   21.45 -   24.45 pin_arm_b swage 4/3 [checker]
-   23.68 -   26.68 pin_arm_c swage 3/1 [checker]
-   23.90 -   28.90 pin_arm_a lp 5/1
-   24.76 -   27.76 pin_arm_d swage 4/2 [checker]
-   25.14 -   28.14 pin_arm_b swage 3/3 [index -1 (checker at slot 1)]
-   28.31 -   31.31 pin_arm_c swage 3/2 [checker]
-   28.90 -   31.90 pin_arm_a swage 5/1
-   29.52 -   32.52 pin_arm_d swage 4/0 [checker]
-   30.18 -   33.18 pin_arm_b swage 5/3
-   33.43 -   36.43 pin_arm_c swage 4/1
-   33.71 -   36.71 pin_arm_a swage 5/2 [index +1 (plan at slot 1)]
-   34.77 -   37.77 pin_arm_b swage 5/0
-   35.06 -   38.06 pin_arm_d swage 3/0 [checker]

## Stage 2, as set: 92.52 s (4 indexes)

-   15.22 -   20.22 pin_arm_d lp 3/0 [checker]
-   20.22 -   25.22 pin_arm_a lp 3/2
-   25.22 -   30.22 pin_arm_b lp 3/3 [index -1 (checker at slot 1)]
-   30.22 -   35.22 pin_arm_d lp 3/1 [checker]
-   35.22 -   38.22 pin_arm_a swage 3/3
-   35.22 -   38.22 pin_arm_c swage 3/1 [checker]
-   37.30 -   40.30 pin_arm_d swage 3/0 [checker]
-   46.61 -   51.61 pin_arm_d lp 5/0 [checker]
-   51.61 -   56.61 pin_arm_c lp 5/2 [checker]
-   58.87 -   63.87 pin_arm_c lp 5/3
-   63.87 -   68.87 pin_arm_d lp 5/1 [checker]
-   67.09 -   72.09 pin_arm_b lp 4/0 [index -1 (plan at slot 2)]
-   68.87 -   71.87 pin_arm_a swage 5/0
-   68.87 -   71.87 pin_arm_d swage 5/1 [checker]
-   72.09 -   77.09 pin_arm_c lp 4/2 [checker]
-   74.27 -   77.27 pin_arm_d swage 5/3
-   74.32 -   77.32 pin_arm_a swage 3/2
-   77.09 -   82.09 pin_arm_b lp 4/3 [checker]
-   79.53 -   82.53 pin_arm_d swage 5/2 [checker]
-   82.09 -   87.09 pin_arm_c lp 4/1
-   87.09 -   90.09 pin_arm_a swage 4/0
-   87.09 -   90.09 pin_arm_b swage 4/2
-   87.09 -   90.09 pin_arm_c swage 4/1
-   87.09 -   90.09 pin_arm_d swage 4/3

## Stage 3, free: 32.84 s (3 indexes)

-    1.45 -    6.45 pin_arm_a lp 6/0
-    2.29 -    7.29 pin_arm_b lp 7/0
-    6.45 -   11.45 pin_arm_d lp 6/2 [checker]
-    7.29 -   12.29 pin_arm_c lp 7/2 [checker]
-   11.45 -   16.45 pin_arm_a lp 6/3
-   12.29 -   17.29 pin_arm_b lp 7/3
-   16.45 -   21.45 pin_arm_c lp 6/1
-   17.68 -   22.68 pin_arm_a lp 7/1
-   21.45 -   24.45 pin_arm_c swage 6/1
-   22.31 -   25.31 pin_arm_d swage 6/2 [checker]
-   22.68 -   25.68 pin_arm_a swage 7/1
-   22.68 -   25.68 pin_arm_b swage 7/0
-   27.01 -   30.01 pin_arm_c swage 6/3
-   27.08 -   30.08 pin_arm_d swage 6/0 [checker]
-   27.42 -   30.42 pin_arm_b swage 7/3
-   27.49 -   30.49 pin_arm_a swage 7/2 [index +1 (plan at slot 1)]

## Stage 3, as set: 61.34 s (3 indexes)

-   16.51 -   21.51 pin_arm_c lp 6/0 [checker]
-   21.51 -   26.51 pin_arm_d lp 6/2 [checker]
-   26.51 -   31.51 pin_arm_b lp 6/3 [checker]
-   31.51 -   36.51 pin_arm_a lp 6/1
-   34.90 -   39.90 pin_arm_d lp 7/0 [checker]
-   36.51 -   39.51 pin_arm_a swage 6/1
-   36.51 -   39.51 pin_arm_b swage 6/3 [checker]
-   39.90 -   44.90 pin_arm_c lp 7/2 [checker]
-   41.70 -   44.70 pin_arm_b swage 6/0 [index -1 (plan at slot 2)]
-   44.90 -   49.90 pin_arm_a lp 7/3 [index +1 (plan at slot 1)]
-   47.44 -   50.44 pin_arm_c swage 6/2 [checker]
-   49.90 -   54.90 pin_arm_b lp 7/1
-   54.90 -   57.90 pin_arm_a swage 7/2 [index +1 (plan at slot 1)]
-   54.90 -   57.90 pin_arm_b swage 7/1
-   54.90 -   57.90 pin_arm_d swage 7/0 [checker]
-   54.90 -   57.90 pin_arm_c swage 7/3
