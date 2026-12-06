# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 3 pin arms; index 0.0 s; every pin-arm move 0 s

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 37.15, bound 27.43, gap 9.72 | 120.59 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 32 s process; last step pin_arm_a swage 0/0 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 37.15, bound 27.43, gap 9.72 | 94.10 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 32 s process; last step pin_arm_a swage 3/0 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 31.08 (proven) | 61.91 (proven) | 3; 3 (-1,+1; -1,+1) | pin_arm_a 26 s process; last step pin_arm_b swage 7/2 | 0.00 (pin_arm_a) | 21.33 |

Sum free: 105.37 (bound 85.94)

Sum as set: 276.60 (bound 276.60)

Sum process bound: 85.33

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 37.15 s (4 indexes)

-    0.37 -    5.37 pin_arm_a lp 1/0
-    0.37 -    5.37 pin_arm_b lp 0/0 [index -2 (plan at slot 2)]
-    0.37 -    5.37 pin_arm_c lp 2/0 [checker]
-    6.06 -   11.06 pin_arm_c lp 2/2 [checker]
-    6.11 -   11.11 pin_arm_a lp 1/2
-    6.11 -   11.11 pin_arm_b lp 0/2 [index -1 (plan at slot 1)]
-   11.75 -   16.75 pin_arm_c lp 0/3 [checker]
-   11.84 -   16.84 pin_arm_a lp 1/3
-   11.84 -   16.84 pin_arm_b lp 2/3
-   17.44 -   22.44 pin_arm_c lp 2/1 [checker]
-   17.58 -   22.58 pin_arm_a lp 1/1
-   17.58 -   22.58 pin_arm_b lp 0/1 [index -2 (plan at slot 2)]
-   22.44 -   25.44 pin_arm_c swage 2/1 [checker]
-   22.58 -   25.58 pin_arm_a swage 1/1
-   22.58 -   25.58 pin_arm_b swage 0/1 [index -2 (plan at slot 2)]
-   26.13 -   29.13 pin_arm_c swage 0/3 [checker]
-   26.27 -   29.27 pin_arm_b swage 1/2
-   26.31 -   29.31 pin_arm_a swage 2/2 [index +1 (plan at slot 1)]
-   29.82 -   32.82 pin_arm_c swage 0/2 [checker]
-   29.97 -   32.97 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-   30.05 -   33.05 pin_arm_a swage 2/0
-   33.51 -   36.51 pin_arm_c swage 2/3
-   33.66 -   36.66 pin_arm_b swage 1/3 [checker]
-   33.78 -   36.78 pin_arm_a swage 0/0

## Stage 1, as set: 120.59 s (4 indexes)

-   45.76 -   50.76 pin_arm_b lp 0/0 [index -2 (plan at slot 2)]
-   50.76 -   55.76 pin_arm_a lp 0/2
-   55.76 -   60.76 pin_arm_c lp 0/3 [checker]
-   60.76 -   65.76 pin_arm_b lp 0/1 [index -2 (plan at slot 2)]
-   65.76 -   68.76 pin_arm_b swage 0/1 [index -2 (plan at slot 2)]
-   65.76 -   68.76 pin_arm_c swage 0/0 [checker]
-   69.45 -   72.45 pin_arm_c swage 0/3 [checker]
-   76.35 -   81.35 pin_arm_a lp 2/0
-   81.35 -   86.35 pin_arm_b lp 2/2
-   86.35 -   91.35 pin_arm_c lp 2/3
-   91.35 -   96.35 pin_arm_a lp 2/1
-   93.59 -   98.59 pin_arm_c lp 1/0 [checker]
-   96.35 -   99.35 pin_arm_a swage 2/1
-   98.59 -  103.59 pin_arm_b lp 1/2
-   99.28 -  102.28 pin_arm_c swage 0/2 [checker]
-  100.09 -  103.09 pin_arm_a swage 2/0
-  103.59 -  108.59 pin_arm_c lp 1/3
-  104.33 -  107.33 pin_arm_b swage 2/3
-  108.02 -  111.02 pin_arm_b swage 2/2
-  108.59 -  113.59 pin_arm_a lp 1/1
-  113.59 -  116.59 pin_arm_a swage 1/1
-  113.59 -  116.59 pin_arm_c swage 1/2 [checker]
-  116.59 -  119.59 pin_arm_b swage 1/3 [checker]
-  117.28 -  120.28 pin_arm_c swage 1/0 [checker]

## Stage 2, free: 37.15 s (4 indexes)

-    0.37 -    5.37 pin_arm_a lp 4/0
-    0.37 -    5.37 pin_arm_b lp 3/0 [index -2 (plan at slot 2)]
-    0.37 -    5.37 pin_arm_c lp 5/0 [checker]
-    6.06 -   11.06 pin_arm_c lp 5/2 [checker]
-    6.11 -   11.11 pin_arm_a lp 4/2
-    6.11 -   11.11 pin_arm_b lp 3/2 [index -1 (plan at slot 1)]
-   11.75 -   16.75 pin_arm_c lp 3/3 [checker]
-   11.84 -   16.84 pin_arm_a lp 4/3
-   11.84 -   16.84 pin_arm_b lp 5/3
-   17.44 -   22.44 pin_arm_c lp 5/1 [checker]
-   17.58 -   22.58 pin_arm_a lp 4/1
-   17.58 -   22.58 pin_arm_b lp 3/1 [index -2 (plan at slot 2)]
-   22.44 -   25.44 pin_arm_c swage 5/1 [checker]
-   22.58 -   25.58 pin_arm_a swage 4/1
-   22.58 -   25.58 pin_arm_b swage 3/1 [index -2 (plan at slot 2)]
-   26.13 -   29.13 pin_arm_c swage 3/3 [checker]
-   26.27 -   29.27 pin_arm_b swage 4/2
-   26.31 -   29.31 pin_arm_a swage 5/2 [index +1 (plan at slot 1)]
-   29.82 -   32.82 pin_arm_c swage 3/2 [checker]
-   29.97 -   32.97 pin_arm_b swage 4/0 [index -1 (plan at slot 2)]
-   30.05 -   33.05 pin_arm_a swage 5/0
-   33.51 -   36.51 pin_arm_c swage 5/3
-   33.66 -   36.66 pin_arm_b swage 4/3 [checker]
-   33.78 -   36.78 pin_arm_a swage 3/0

## Stage 2, as set: 94.10 s (4 indexes)

-   15.22 -   20.22 pin_arm_b lp 3/0 [index -2 (plan at slot 2)]
-   20.22 -   25.22 pin_arm_c lp 3/2 [checker]
-   25.22 -   30.22 pin_arm_a lp 3/3
-   30.22 -   35.22 pin_arm_c lp 3/1 [checker]
-   35.22 -   38.22 pin_arm_a swage 3/1
-   38.95 -   41.95 pin_arm_a swage 3/2
-   42.69 -   45.69 pin_arm_a swage 3/3
-   46.61 -   51.61 pin_arm_b lp 5/0
-   51.61 -   56.61 pin_arm_a lp 5/2 [index +1 (plan at slot 1)]
-   56.61 -   61.61 pin_arm_b lp 5/3
-   61.61 -   66.61 pin_arm_a lp 5/1
-   66.61 -   69.61 pin_arm_a swage 5/1
-   66.61 -   69.61 pin_arm_b swage 5/2
-   67.09 -   72.09 pin_arm_c lp 4/0 [checker]
-   72.09 -   77.09 pin_arm_b lp 4/2
-   72.99 -   75.99 pin_arm_c swage 5/3
-   76.68 -   79.68 pin_arm_c swage 5/0 [checker]
-   77.09 -   82.09 pin_arm_a lp 4/3
-   77.83 -   80.83 pin_arm_b swage 3/0 [index -2 (plan at slot 2)]
-   82.09 -   87.09 pin_arm_c lp 4/1
-   87.09 -   90.09 pin_arm_a swage 4/2
-   87.09 -   90.09 pin_arm_b swage 4/0 [index -1 (plan at slot 2)]
-   87.09 -   90.09 pin_arm_c swage 4/1
-   90.78 -   93.78 pin_arm_c swage 4/3

## Stage 3, free: 31.08 s (3 indexes)

-    0.37 -    5.37 pin_arm_a lp 7/0
-    0.37 -    5.37 pin_arm_b lp 6/0 [index -1 (plan at slot 2)]
-    5.37 -   10.37 pin_arm_c lp 6/2 [checker]
-    6.11 -   11.11 pin_arm_a lp 7/2 [index +1 (plan at slot 1)]
-   10.37 -   15.37 pin_arm_b lp 6/3 [checker]
-   11.84 -   16.84 pin_arm_a lp 7/3 [index +1 (plan at slot 1)]
-   15.37 -   20.37 pin_arm_c lp 6/1
-   17.58 -   22.58 pin_arm_a lp 7/1
-   20.37 -   23.37 pin_arm_b swage 6/0 [index -1 (plan at slot 2)]
-   20.37 -   23.37 pin_arm_c swage 6/1
-   22.58 -   25.58 pin_arm_a swage 7/1
-   24.06 -   27.06 pin_arm_c swage 6/3
-   24.07 -   27.07 pin_arm_b swage 7/3
-   26.31 -   29.31 pin_arm_a swage 6/2
-   27.75 -   30.75 pin_arm_c swage 7/0 [checker]
-   27.76 -   30.76 pin_arm_b swage 7/2

## Stage 3, as set: 61.91 s (3 indexes)

-   16.51 -   21.51 pin_arm_c lp 6/0 [checker]
-   22.20 -   27.20 pin_arm_c lp 6/2 [checker]
-   27.89 -   32.89 pin_arm_c lp 6/3
-   32.89 -   37.89 pin_arm_b lp 6/1 [index -1 (plan at slot 2)]
-   34.90 -   39.90 pin_arm_a lp 7/0
-   39.90 -   44.90 pin_arm_c lp 7/2 [checker]
-   40.20 -   43.20 pin_arm_b swage 6/0 [index -1 (plan at slot 2)]
-   40.64 -   43.64 pin_arm_a swage 6/3
-   43.90 -   46.90 pin_arm_b swage 6/1 [index -1 (plan at slot 2)]
-   44.90 -   49.90 pin_arm_a lp 7/3 [index +1 (plan at slot 1)]
-   49.90 -   54.90 pin_arm_c lp 7/1 [checker]
-   50.93 -   53.93 pin_arm_b swage 6/2
-   54.90 -   57.90 pin_arm_a swage 7/0
-   54.90 -   57.90 pin_arm_b swage 7/2
-   54.90 -   57.90 pin_arm_c swage 7/1 [checker]
-   58.59 -   61.59 pin_arm_c swage 7/3
