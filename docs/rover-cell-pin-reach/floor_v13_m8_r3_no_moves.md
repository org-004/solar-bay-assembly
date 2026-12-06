# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); index 0.0 s; every pin-arm move 0 s

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 32.45, bound 27.43, gap 5.02 | 116.95 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 24 s process; last step pin_arm_c swage 0/2 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 32.45, bound 27.43, gap 5.02 | 90.45 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 24 s process; last step pin_arm_c swage 3/2 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 27.47 (proven) | 58.26 (proven) | 3; 3 (-1,+1; -1,+1) | pin_arm_b 16 s process; last step pin_arm_a swage 7/3 | 0.00 (pin_arm_a) | 16.00 |

Sum free: 92.37 (bound 82.32)

Sum as set: 265.67 (bound 265.67)

Sum process bound: 64.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3
- pin_arm_d: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 32.45 s (4 indexes)

-    0.37 -    5.37 pin_arm_a lp 2/0
-    0.37 -    5.37 pin_arm_b lp 0/0 [index -2 (plan at slot 2)]
-    0.37 -    5.37 pin_arm_c lp 1/0 [checker]
-    5.37 -   10.37 pin_arm_d lp 0/2 [checker]
-    6.06 -   11.06 pin_arm_c lp 2/2 [checker]
-    6.11 -   11.11 pin_arm_a lp 1/2
-   10.37 -   15.37 pin_arm_b lp 0/3 [index -1 (checker at slot 1)]
-   11.06 -   16.06 pin_arm_d lp 2/3
-   11.75 -   16.75 pin_arm_c lp 1/3
-   15.37 -   20.37 pin_arm_a lp 0/1
-   16.11 -   21.11 pin_arm_b lp 2/1
-   16.75 -   21.75 pin_arm_d lp 1/1
-   21.11 -   24.11 pin_arm_a swage 2/3 [index +1 (plan at slot 1)]
-   21.11 -   24.11 pin_arm_b swage 2/1
-   21.11 -   24.11 pin_arm_c swage 2/0 [checker]
-   21.75 -   24.75 pin_arm_d swage 1/1
-   24.80 -   27.80 pin_arm_b swage 2/2
-   24.84 -   27.84 pin_arm_a swage 1/3
-   25.44 -   28.44 pin_arm_c swage 0/1 [checker]
-   25.44 -   28.44 pin_arm_d swage 0/3 [checker]
-   28.50 -   31.50 pin_arm_b swage 0/0 [index -2 (plan at slot 2)]
-   28.58 -   31.58 pin_arm_a swage 1/2
-   29.13 -   32.13 pin_arm_c swage 0/2 [checker]
-   29.13 -   32.13 pin_arm_d swage 1/0 [checker]

## Stage 1, as set: 116.95 s (4 indexes)

-   45.76 -   50.76 pin_arm_b lp 0/0 [index -2 (plan at slot 2)]
-   50.76 -   55.76 pin_arm_c lp 0/2 [checker]
-   55.76 -   60.76 pin_arm_a lp 0/3
-   60.76 -   65.76 pin_arm_b lp 0/1 [index -2 (plan at slot 2)]
-   65.76 -   68.76 pin_arm_a swage 0/3
-   65.76 -   68.76 pin_arm_c swage 0/0 [checker]
-   65.76 -   68.76 pin_arm_d swage 0/1 [checker]
-   66.50 -   69.50 pin_arm_b swage 0/2 [index -1 (plan at slot 1)]
-   76.35 -   81.35 pin_arm_b lp 2/0
-   81.35 -   86.35 pin_arm_c lp 2/2 [checker]
-   86.35 -   91.35 pin_arm_d lp 2/3
-   91.35 -   96.35 pin_arm_b lp 2/1
-   93.59 -   98.59 pin_arm_a lp 1/0
-   96.35 -   99.35 pin_arm_b swage 2/1
-   96.35 -   99.35 pin_arm_c swage 2/3
-   98.59 -  103.59 pin_arm_d lp 1/2 [checker]
-   99.33 -  102.33 pin_arm_a swage 2/0
-  100.05 -  103.05 pin_arm_b swage 2/2
-  103.59 -  108.59 pin_arm_c lp 1/3
-  108.59 -  113.59 pin_arm_a lp 1/1
-  113.59 -  116.59 pin_arm_a swage 1/1
-  113.59 -  116.59 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-  113.59 -  116.59 pin_arm_c swage 1/3
-  113.59 -  116.59 pin_arm_d swage 1/2 [checker]

## Stage 2, free: 32.45 s (4 indexes)

-    0.37 -    5.37 pin_arm_a lp 5/0
-    0.37 -    5.37 pin_arm_b lp 3/0 [index -2 (plan at slot 2)]
-    0.37 -    5.37 pin_arm_c lp 4/0 [checker]
-    5.37 -   10.37 pin_arm_d lp 3/2 [checker]
-    6.06 -   11.06 pin_arm_c lp 5/2 [checker]
-    6.11 -   11.11 pin_arm_a lp 4/2
-   10.37 -   15.37 pin_arm_b lp 3/3 [index -1 (checker at slot 1)]
-   11.06 -   16.06 pin_arm_d lp 5/3
-   11.75 -   16.75 pin_arm_c lp 4/3
-   15.37 -   20.37 pin_arm_a lp 3/1
-   16.11 -   21.11 pin_arm_b lp 5/1
-   16.75 -   21.75 pin_arm_d lp 4/1
-   21.11 -   24.11 pin_arm_a swage 5/3 [index +1 (plan at slot 1)]
-   21.11 -   24.11 pin_arm_b swage 5/1
-   21.11 -   24.11 pin_arm_c swage 5/0 [checker]
-   21.75 -   24.75 pin_arm_d swage 4/1
-   24.80 -   27.80 pin_arm_b swage 5/2
-   24.84 -   27.84 pin_arm_a swage 4/3
-   25.44 -   28.44 pin_arm_c swage 3/1 [checker]
-   25.44 -   28.44 pin_arm_d swage 3/3 [checker]
-   28.50 -   31.50 pin_arm_b swage 3/0 [index -2 (plan at slot 2)]
-   28.58 -   31.58 pin_arm_a swage 4/2
-   29.13 -   32.13 pin_arm_c swage 3/2 [checker]
-   29.13 -   32.13 pin_arm_d swage 4/0 [checker]

## Stage 2, as set: 90.45 s (4 indexes)

-   15.22 -   20.22 pin_arm_d lp 3/0 [checker]
-   20.22 -   25.22 pin_arm_a lp 3/2
-   25.22 -   30.22 pin_arm_d lp 3/3 [checker]
-   30.91 -   35.91 pin_arm_d lp 3/1 [checker]
-   36.60 -   39.60 pin_arm_d swage 3/2 [checker]
-   46.61 -   51.61 pin_arm_d lp 5/0 [checker]
-   52.30 -   55.30 pin_arm_d swage 3/1 [checker]
-   55.99 -   60.99 pin_arm_d lp 5/2 [checker]
-   60.99 -   66.00 pin_arm_b lp 5/3
-   66.73 -   69.73 pin_arm_c swage 3/0 [checker]
-   67.09 -   72.09 pin_arm_b lp 4/0 [index -1 (plan at slot 2)]
-   72.09 -   77.09 pin_arm_c lp 4/2 [checker]
-   72.78 -   77.78 pin_arm_a lp 5/1
-   77.09 -   82.09 pin_arm_d lp 4/3
-   77.78 -   80.78 pin_arm_c swage 5/2 [checker]
-   78.47 -   81.47 pin_arm_b swage 3/3 [index -1 (checker at slot 1)]
-   81.48 -   84.48 pin_arm_a swage 5/0
-   82.09 -   87.09 pin_arm_c lp 4/1
-   82.17 -   85.17 pin_arm_b swage 5/3
-   82.78 -   85.78 pin_arm_d swage 5/1 [checker]
-   87.09 -   90.09 pin_arm_a swage 4/2
-   87.09 -   90.09 pin_arm_b swage 4/0 [index -1 (plan at slot 2)]
-   87.09 -   90.09 pin_arm_c swage 4/1
-   87.09 -   90.09 pin_arm_d swage 4/3

## Stage 3, free: 27.47 s (3 indexes)

-    0.37 -    5.37 pin_arm_b lp 7/0
-    0.37 -    5.37 pin_arm_d lp 6/0 [checker]
-    5.37 -   10.37 pin_arm_a lp 7/2 [index +1 (plan at slot 1)]
-    5.37 -   10.37 pin_arm_c lp 6/2 [checker]
-   10.37 -   15.37 pin_arm_b lp 7/3
-   10.37 -   15.37 pin_arm_d lp 6/3
-   15.37 -   20.37 pin_arm_a lp 7/1
-   15.37 -   20.37 pin_arm_c lp 6/1
-   20.37 -   23.37 pin_arm_a swage 7/1
-   20.37 -   23.37 pin_arm_b swage 6/0 [index -1 (plan at slot 2)]
-   20.37 -   23.37 pin_arm_c swage 6/1
-   20.37 -   23.37 pin_arm_d swage 7/2 [checker]
-   24.06 -   27.06 pin_arm_c swage 6/2 [checker]
-   24.06 -   27.06 pin_arm_d swage 6/3
-   24.07 -   27.07 pin_arm_b swage 7/0
-   24.11 -   27.11 pin_arm_a swage 7/3 [index +1 (plan at slot 1)]

## Stage 3, as set: 58.26 s (3 indexes)

-   16.51 -   21.51 pin_arm_c lp 6/0 [checker]
-   22.20 -   27.20 pin_arm_c lp 6/2 [checker]
-   27.89 -   32.89 pin_arm_c lp 6/3
-   32.89 -   37.89 pin_arm_b lp 6/1 [index -1 (plan at slot 2)]
-   34.90 -   39.90 pin_arm_d lp 7/0 [checker]
-   37.89 -   40.89 pin_arm_c swage 6/0 [checker]
-   38.62 -   41.62 pin_arm_b swage 6/3 [checker]
-   39.90 -   44.90 pin_arm_a lp 7/2 [index +1 (plan at slot 1)]
-   42.32 -   45.32 pin_arm_b swage 6/1 [index -1 (plan at slot 2)]
-   44.90 -   49.90 pin_arm_d lp 7/3
-   46.01 -   49.01 pin_arm_b swage 6/2
-   49.90 -   54.90 pin_arm_a lp 7/1
-   54.90 -   57.90 pin_arm_a swage 7/1
-   54.90 -   57.90 pin_arm_b swage 7/0
-   54.90 -   57.90 pin_arm_c swage 7/2 [checker]
-   54.90 -   57.90 pin_arm_d swage 7/3
