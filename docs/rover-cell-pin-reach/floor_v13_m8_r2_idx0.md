# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 3 pin arms; index 0.0 s; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 46.77, bound 31.78, gap 14.98 | 123.33 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 32 s process; last step pin_arm_c swage 0/3 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 47.38, bound 32.13, gap 15.25 | 96.46 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 32 s process; last step pin_arm_a swage 4/0 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 36.41 (proven) | 64.78 (proven) | 3; 3 (-1,+1; -1,+1) | pin_arm_a 24 s process; last step pin_arm_a swage 6/0 | 0.00 (pin_arm_a) | 21.33 |

Sum free: 130.56 (bound 100.33)

Sum as set: 284.57 (bound 284.57)

Sum process bound: 85.33

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 46.77 s (4 indexes)

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.29 -    7.29 pin_arm_a lp 2/0
-    2.31 -    7.31 pin_arm_b lp 1/0 [index -1 (plan at slot 2)]
-    8.82 -   13.82 pin_arm_c lp 0/2 [checker]
-    8.89 -   13.89 pin_arm_a lp 2/2 [index +1 (plan at slot 1)]
-    9.62 -   14.62 pin_arm_b lp 1/2
-   15.71 -   20.71 pin_arm_c lp 1/3
-   15.82 -   20.82 pin_arm_a lp 2/3 [index +1 (plan at slot 1)]
-   16.96 -   21.96 pin_arm_b lp 0/3 [index -1 (checker at slot 1)]
-   22.38 -   27.38 pin_arm_c lp 0/1 [checker]
-   22.42 -   27.42 pin_arm_a lp 2/1
-   23.80 -   28.80 pin_arm_b lp 1/1 [index -1 (plan at slot 2)]
-   27.38 -   30.38 pin_arm_c swage 0/1 [checker]
-   28.80 -   31.80 pin_arm_b swage 1/1 [index -1 (plan at slot 2)]
-   29.02 -   32.02 pin_arm_a swage 2/3 [index +1 (plan at slot 1)]
-   32.00 -   35.00 pin_arm_c swage 0/2 [checker]
-   32.50 -   35.50 pin_arm_b swage 2/1
-   32.76 -   35.76 pin_arm_a swage 1/3
-   36.88 -   39.88 pin_arm_c swage 0/0 [checker]
-   37.38 -   40.38 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-   37.69 -   40.69 pin_arm_a swage 2/2 [index +1 (plan at slot 1)]
-   41.08 -   44.08 pin_arm_b swage 2/0
-   41.42 -   44.42 pin_arm_a swage 1/2
-   41.50 -   44.50 pin_arm_c swage 0/3 [checker]

## Stage 1, as set: 123.33 s (4 indexes)

-   45.76 -   50.76 pin_arm_b lp 0/0 [index -2 (plan at slot 2)]
-   50.76 -   55.76 pin_arm_a lp 0/2
-   55.76 -   60.76 pin_arm_b lp 0/3 [index -1 (checker at slot 1)]
-   60.76 -   65.76 pin_arm_a lp 0/1
-   65.76 -   68.76 pin_arm_b swage 0/0 [index -2 (plan at slot 2)]
-   70.65 -   73.65 pin_arm_a swage 0/2
-   75.73 -   78.73 pin_arm_b swage 0/3 [index -1 (checker at slot 1)]
-   76.35 -   81.35 pin_arm_a lp 2/0
-   81.35 -   86.35 pin_arm_c lp 2/2 [checker]
-   83.39 -   86.39 pin_arm_b swage 0/1 [index -2 (plan at slot 2)]
-   88.61 -   93.61 pin_arm_c lp 2/3
-   93.59 -   98.59 pin_arm_a lp 1/0
-   93.61 -   98.61 pin_arm_b lp 2/1
-   98.59 -  103.59 pin_arm_c lp 1/2 [checker]
-   98.61 -  101.61 pin_arm_b swage 2/1
-  103.59 -  106.59 pin_arm_a swage 2/2 [index +1 (plan at slot 1)]
-  103.59 -  108.59 pin_arm_b lp 1/3 [checker]
-  108.19 -  111.19 pin_arm_a swage 2/0
-  108.59 -  113.59 pin_arm_c lp 1/1
-  111.03 -  114.03 pin_arm_b swage 2/3
-  113.59 -  116.59 pin_arm_a swage 1/1
-  116.46 -  119.46 pin_arm_c swage 1/2 [checker]
-  117.15 -  120.15 pin_arm_b swage 1/3 [checker]
-  118.26 -  121.26 pin_arm_a swage 1/0

## Stage 2, free: 47.38 s (4 indexes)

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    2.31 -    7.31 pin_arm_b lp 5/0
-    8.82 -   13.82 pin_arm_c lp 3/2 [checker]
-    8.97 -   13.97 pin_arm_a lp 5/2 [index +1 (plan at slot 1)]
-    9.06 -   14.06 pin_arm_b lp 4/2
-   15.95 -   20.95 pin_arm_b lp 5/3
-   15.95 -   20.95 pin_arm_c lp 4/3
-   16.09 -   21.09 pin_arm_a lp 3/3
-   22.59 -   27.59 pin_arm_a lp 4/1
-   22.79 -   27.79 pin_arm_b lp 5/1
-   23.08 -   28.08 pin_arm_c lp 3/1 [checker]
-   27.73 -   30.73 pin_arm_a swage 4/1
-   27.79 -   30.79 pin_arm_b swage 5/1
-   28.08 -   31.08 pin_arm_c swage 3/1 [checker]
-   32.50 -   35.50 pin_arm_b swage 4/3 [checker]
-   32.70 -   35.70 pin_arm_c swage 3/2 [checker]
-   32.76 -   35.76 pin_arm_a swage 4/2
-   37.43 -   40.43 pin_arm_a swage 5/2 [index +1 (plan at slot 1)]
-   37.54 -   40.54 pin_arm_b swage 5/3
-   37.78 -   40.78 pin_arm_c swage 3/3 [checker]
-   42.12 -   45.12 pin_arm_b swage 5/0
-   42.41 -   45.41 pin_arm_c swage 3/0 [checker]
-   42.95 -   45.95 pin_arm_a swage 4/0

## Stage 2, as set: 96.46 s (4 indexes)

-   15.22 -   20.22 pin_arm_c lp 3/0 [checker]
-   20.22 -   25.22 pin_arm_b lp 3/2 [index -1 (plan at slot 1)]
-   25.22 -   30.22 pin_arm_a lp 3/3
-   30.22 -   35.22 pin_arm_c lp 3/1 [checker]
-   35.22 -   38.22 pin_arm_b swage 3/1 [index -2 (plan at slot 2)]
-   36.84 -   39.84 pin_arm_c swage 3/2 [checker]
-   40.10 -   43.10 pin_arm_b swage 3/0 [index -2 (plan at slot 2)]
-   41.92 -   44.92 pin_arm_c swage 3/3 [checker]
-   46.61 -   51.61 pin_arm_b lp 5/0
-   51.61 -   56.61 pin_arm_a lp 5/2 [index +1 (plan at slot 1)]
-   56.61 -   61.61 pin_arm_b lp 5/3
-   61.61 -   66.61 pin_arm_c lp 5/1 [checker]
-   66.61 -   69.61 pin_arm_b swage 5/2
-   67.09 -   72.09 pin_arm_a lp 4/0
-   69.02 -   72.02 pin_arm_c swage 5/3
-   72.09 -   77.09 pin_arm_b lp 4/2
-   74.42 -   77.42 pin_arm_c swage 5/1 [checker]
-   77.09 -   82.09 pin_arm_a lp 4/3
-   78.84 -   81.84 pin_arm_b swage 5/0
-   82.09 -   87.09 pin_arm_c lp 4/1
-   87.09 -   90.09 pin_arm_a swage 4/1
-   89.97 -   92.97 pin_arm_c swage 4/2 [checker]
-   90.64 -   93.64 pin_arm_b swage 4/3 [checker]
-   92.02 -   95.02 pin_arm_a swage 4/0

## Stage 3, free: 36.41 s (3 indexes)

-    1.45 -    6.45 pin_arm_a lp 6/0
-    3.49 -    8.49 pin_arm_c lp 7/0 [checker]
-    6.45 -   11.45 pin_arm_b lp 6/2
-    8.97 -   13.97 pin_arm_a lp 7/2 [index +1 (plan at slot 1)]
-   11.45 -   16.45 pin_arm_c lp 6/3
-   13.97 -   18.97 pin_arm_b lp 7/3
-   16.45 -   21.45 pin_arm_a lp 6/1
-   19.59 -   24.59 pin_arm_c lp 7/1 [checker]
-   21.45 -   24.45 pin_arm_a swage 6/1
-   21.45 -   24.45 pin_arm_b swage 6/3 [checker]
-   24.59 -   27.59 pin_arm_c swage 7/1 [checker]
-   26.48 -   29.48 pin_arm_a swage 6/2
-   26.49 -   29.49 pin_arm_b swage 7/3
-   29.21 -   32.21 pin_arm_c swage 7/2 [checker]
-   31.22 -   34.22 pin_arm_b swage 7/0
-   31.86 -   34.86 pin_arm_a swage 6/0

## Stage 3, as set: 64.78 s (3 indexes)

-   16.51 -   21.51 pin_arm_a lp 6/0
-   21.51 -   26.51 pin_arm_b lp 6/2
-   26.51 -   31.51 pin_arm_c lp 6/3
-   31.51 -   36.51 pin_arm_a lp 6/1
-   34.90 -   39.90 pin_arm_b lp 7/0
-   38.68 -   41.68 pin_arm_c swage 6/2 [checker]
-   39.90 -   44.90 pin_arm_a lp 7/2 [index +1 (plan at slot 1)]
-   43.45 -   46.45 pin_arm_c swage 6/0 [checker]
-   44.90 -   49.90 pin_arm_b lp 7/3
-   46.71 -   49.71 pin_arm_a swage 6/3
-   49.90 -   54.90 pin_arm_c lp 7/1 [checker]
-   52.08 -   55.08 pin_arm_b swage 6/1 [index -1 (plan at slot 2)]
-   54.90 -   57.90 pin_arm_a swage 7/2 [index +1 (plan at slot 1)]
-   57.21 -   60.21 pin_arm_b swage 7/3
-   57.21 -   60.21 pin_arm_c swage 7/1 [checker]
-   59.50 -   62.50 pin_arm_a swage 7/0
