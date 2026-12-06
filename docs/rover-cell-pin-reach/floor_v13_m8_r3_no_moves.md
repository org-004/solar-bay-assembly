# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); index 0.0 s; every pin-arm move 0 s

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 2 workers, interleaved, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 32.45, bound 27.43, gap 5.02 | 116.95 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 24 s process; last step pin_arm_c swage 0/1 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 32.45, bound 27.43, gap 5.02 | 90.45 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 24 s process; last step pin_arm_c swage 3/1 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 27.47 (proven) | 58.26 (proven) | 3; 3 (-1,+1; -1,+1) | pin_arm_b 16 s process; last step pin_arm_d swage 7/3 | 0.00 (pin_arm_a) | 16.00 |

Sum free: 92.37 (bound 82.33)

Sum as set: 265.67 (bound 265.67)

Sum process bound: 64.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3
- pin_arm_d: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 32.45 s (4 indexes)

-    0.37 -    5.37 pin_arm_a lp 0/0
-    0.37 -    5.37 pin_arm_b lp 2/0
-    0.37 -    5.37 pin_arm_c lp 1/0 [checker]
-    5.37 -   10.37 pin_arm_d lp 0/2 [checker]
-    6.06 -   11.06 pin_arm_c lp 2/2 [checker]
-    6.11 -   11.11 pin_arm_b lp 1/2
-   10.37 -   15.37 pin_arm_a lp 0/3
-   11.06 -   16.06 pin_arm_d lp 2/3
-   11.75 -   16.75 pin_arm_c lp 1/3
-   15.37 -   20.37 pin_arm_b lp 0/1 [index -2 (plan at slot 2)]
-   16.11 -   21.11 pin_arm_a lp 2/1
-   16.75 -   21.75 pin_arm_d lp 1/1
-   21.11 -   24.11 pin_arm_a swage 2/1
-   21.11 -   24.11 pin_arm_b swage 2/3
-   21.75 -   24.75 pin_arm_c swage 1/2 [checker]
-   21.75 -   24.75 pin_arm_d swage 1/1
-   24.80 -   27.80 pin_arm_b swage 0/0 [index -2 (plan at slot 2)]
-   24.84 -   27.84 pin_arm_a swage 1/3
-   25.44 -   28.44 pin_arm_c swage 1/0 [checker]
-   25.44 -   28.44 pin_arm_d swage 0/2 [checker]
-   28.50 -   31.50 pin_arm_b swage 2/0
-   28.58 -   31.58 pin_arm_a swage 0/3
-   29.13 -   32.13 pin_arm_c swage 0/1 [checker]
-   29.13 -   32.13 pin_arm_d swage 2/2 [checker]

## Stage 1, as set: 116.95 s (4 indexes)

-   45.76 -   50.76 pin_arm_b lp 0/0 [index -2 (plan at slot 2)]
-   50.76 -   55.76 pin_arm_d lp 0/2 [checker]
-   55.76 -   60.76 pin_arm_b lp 0/3 [index -1 (checker at slot 1)]
-   60.76 -   65.76 pin_arm_a lp 0/1
-   65.76 -   68.76 pin_arm_b swage 0/1 [index -2 (plan at slot 2)]
-   65.76 -   68.76 pin_arm_c swage 0/3 [checker]
-   66.50 -   69.50 pin_arm_a swage 0/0
-   69.45 -   72.45 pin_arm_c swage 0/2 [checker]
-   76.35 -   81.35 pin_arm_c lp 2/0 [checker]
-   81.35 -   86.35 pin_arm_d lp 2/2 [checker]
-   86.35 -   91.35 pin_arm_c lp 2/3
-   91.35 -   96.35 pin_arm_a lp 2/1
-   93.59 -   98.59 pin_arm_d lp 1/0 [checker]
-   96.35 -   99.35 pin_arm_b swage 2/0
-   97.09 -  100.09 pin_arm_a swage 2/3 [index +1 (plan at slot 1)]
-   98.59 -  103.59 pin_arm_c lp 1/2 [checker]
-   99.28 -  102.28 pin_arm_d swage 2/1 [checker]
-  102.97 -  105.97 pin_arm_d swage 2/2 [checker]
-  103.59 -  108.59 pin_arm_a lp 1/3
-  108.59 -  113.59 pin_arm_b lp 1/1 [index -1 (plan at slot 2)]
-  113.59 -  116.59 pin_arm_a swage 1/0
-  113.59 -  116.59 pin_arm_b swage 1/1 [index -1 (plan at slot 2)]
-  113.59 -  116.59 pin_arm_c swage 1/3
-  113.59 -  116.59 pin_arm_d swage 1/2 [checker]

## Stage 2, free: 32.45 s (4 indexes)

-    0.37 -    5.37 pin_arm_a lp 3/0
-    0.37 -    5.37 pin_arm_b lp 5/0
-    0.37 -    5.37 pin_arm_c lp 4/0 [checker]
-    5.37 -   10.37 pin_arm_d lp 3/2 [checker]
-    6.06 -   11.06 pin_arm_c lp 5/2 [checker]
-    6.11 -   11.11 pin_arm_b lp 4/2
-   10.37 -   15.37 pin_arm_a lp 3/3
-   11.06 -   16.06 pin_arm_d lp 5/3
-   11.75 -   16.75 pin_arm_c lp 4/3
-   15.37 -   20.37 pin_arm_b lp 3/1 [index -2 (plan at slot 2)]
-   16.11 -   21.11 pin_arm_a lp 5/1
-   16.75 -   21.75 pin_arm_d lp 4/1
-   21.11 -   24.11 pin_arm_a swage 5/1
-   21.11 -   24.11 pin_arm_b swage 5/3
-   21.75 -   24.75 pin_arm_c swage 4/2 [checker]
-   21.75 -   24.75 pin_arm_d swage 4/1
-   24.80 -   27.80 pin_arm_b swage 3/0 [index -2 (plan at slot 2)]
-   24.84 -   27.84 pin_arm_a swage 4/3
-   25.44 -   28.44 pin_arm_c swage 4/0 [checker]
-   25.44 -   28.44 pin_arm_d swage 3/2 [checker]
-   28.50 -   31.50 pin_arm_b swage 5/0
-   28.58 -   31.58 pin_arm_a swage 3/3
-   29.13 -   32.13 pin_arm_c swage 3/1 [checker]
-   29.13 -   32.13 pin_arm_d swage 5/2 [checker]

## Stage 2, as set: 90.45 s (4 indexes)

-   15.22 -   20.22 pin_arm_c lp 3/0 [checker]
-   20.91 -   25.91 pin_arm_d lp 3/2 [checker]
-   25.91 -   30.91 pin_arm_a lp 3/3
-   30.91 -   35.91 pin_arm_c lp 3/1 [checker]
-   36.60 -   39.60 pin_arm_c swage 3/0 [checker]
-   46.61 -   51.61 pin_arm_a lp 5/0
-   51.61 -   56.61 pin_arm_d lp 5/2 [checker]
-   52.35 -   55.35 pin_arm_a swage 3/2
-   56.61 -   61.61 pin_arm_a lp 5/3 [index +1 (plan at slot 1)]
-   57.30 -   60.30 pin_arm_d swage 3/3 [checker]
-   61.61 -   66.61 pin_arm_c lp 5/1 [checker]
-   66.61 -   69.61 pin_arm_a swage 5/3 [index +1 (plan at slot 1)]
-   67.09 -   72.09 pin_arm_b lp 4/0 [index -1 (plan at slot 2)]
-   72.09 -   77.09 pin_arm_a lp 4/2
-   72.83 -   75.83 pin_arm_b swage 5/0
-   76.52 -   79.52 pin_arm_b swage 5/2
-   77.09 -   82.09 pin_arm_d lp 4/3
-   77.83 -   80.83 pin_arm_a swage 3/1
-   82.09 -   87.09 pin_arm_a lp 4/1
-   82.78 -   85.78 pin_arm_b swage 5/1
-   87.09 -   90.09 pin_arm_a swage 4/1
-   87.09 -   90.09 pin_arm_b swage 4/3 [checker]
-   87.09 -   90.09 pin_arm_c swage 4/2 [checker]
-   87.09 -   90.09 pin_arm_d swage 4/0 [checker]

## Stage 3, free: 27.47 s (3 indexes)

-    0.37 -    5.37 pin_arm_b lp 6/0 [index -1 (plan at slot 2)]
-    0.37 -    5.37 pin_arm_c lp 7/0 [checker]
-    5.37 -   10.37 pin_arm_a lp 7/2 [index +1 (plan at slot 1)]
-    5.37 -   10.37 pin_arm_d lp 6/2 [checker]
-   10.37 -   15.37 pin_arm_b lp 6/3 [checker]
-   10.37 -   15.37 pin_arm_c lp 7/3
-   15.37 -   20.37 pin_arm_a lp 6/1
-   15.37 -   20.37 pin_arm_d lp 7/1 [checker]
-   20.37 -   23.37 pin_arm_a swage 6/1
-   20.37 -   23.37 pin_arm_b swage 6/0 [index -1 (plan at slot 2)]
-   20.37 -   23.37 pin_arm_c swage 6/2 [checker]
-   20.38 -   23.38 pin_arm_d swage 7/1 [checker]
-   24.06 -   27.06 pin_arm_c swage 6/3
-   24.07 -   27.07 pin_arm_b swage 7/0
-   24.11 -   27.11 pin_arm_a swage 7/2 [index +1 (plan at slot 1)]
-   24.11 -   27.11 pin_arm_d swage 7/3

## Stage 3, as set: 58.26 s (3 indexes)

-   16.51 -   21.51 pin_arm_a lp 6/0
-   21.51 -   26.51 pin_arm_c lp 6/2 [checker]
-   26.51 -   31.51 pin_arm_a lp 6/3
-   31.51 -   36.51 pin_arm_b lp 6/1 [index -1 (plan at slot 2)]
-   34.90 -   39.90 pin_arm_c lp 7/0 [checker]
-   36.51 -   39.51 pin_arm_b swage 6/1 [index -1 (plan at slot 2)]
-   36.51 -   39.51 pin_arm_d swage 6/3
-   39.90 -   44.90 pin_arm_a lp 7/2 [index +1 (plan at slot 1)]
-   44.90 -   49.90 pin_arm_c lp 7/3
-   45.64 -   48.64 pin_arm_a swage 6/2
-   49.37 -   52.37 pin_arm_a swage 6/0
-   49.90 -   54.90 pin_arm_b lp 7/1
-   54.90 -   57.90 pin_arm_a swage 7/2 [index +1 (plan at slot 1)]
-   54.90 -   57.90 pin_arm_b swage 7/1
-   54.90 -   57.90 pin_arm_c swage 7/3
-   54.90 -   57.90 pin_arm_d swage 7/0 [checker]
