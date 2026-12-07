Chain (task 251): V1: lp h0 then h2 in series, then h3 and h1 in any order and at once; swages after all four lp.

# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); index 0.0 s; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 37.73, bound 28.47, gap 9.26 | 114.02 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_c 26 s process; last step pin_arm_c swage 1/1 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 38.30, bound 28.49, gap 9.80 | 87.52 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 26 s process; last step pin_arm_c swage 3/2 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 30.05 (proven) | 56.34 (proven) | 3; 3 (-1,+1; -1,+1) | pin_arm_a 16 s process; last step pin_arm_d swage 6/1 | 0.00 (pin_arm_a) | 16.00 |

Sum free: 106.07 (bound 87.01)

Sum as set: 257.88 (bound 257.88)

Sum process bound: 64.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3
- pin_arm_d: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 37.73 s (4 indexes)

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.31 -    7.31 pin_arm_b lp 2/0
-    2.76 -    7.76 pin_arm_d lp 1/0 [checker]
-    7.31 -   12.31 pin_arm_a lp 2/2 [index +1 (plan at slot 1)]
-    8.82 -   13.82 pin_arm_c lp 0/2 [checker]
-    9.52 -   14.52 pin_arm_d lp 1/2 [checker]
-   12.31 -   17.31 pin_arm_b lp 2/1
-   14.24 -   19.24 pin_arm_a lp 2/3 [index +1 (plan at slot 1)]
-   15.45 -   20.45 pin_arm_c lp 0/1 [checker]
-   16.69 -   21.69 pin_arm_d lp 1/3
-   18.05 -   23.05 pin_arm_b lp 1/1 [index -1 (plan at slot 2)]
-   19.24 -   22.24 pin_arm_a swage 2/3 [index +1 (plan at slot 1)]
-   22.70 -   27.70 pin_arm_c lp 0/3 [checker]
-   23.05 -   26.05 pin_arm_d swage 1/3
-   23.84 -   26.84 pin_arm_a swage 2/1
-   24.98 -   27.98 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-   27.70 -   30.70 pin_arm_c swage 0/3 [checker]
-   27.71 -   30.71 pin_arm_d swage 0/1 [checker]
-   28.65 -   31.65 pin_arm_a swage 1/2
-   28.67 -   31.67 pin_arm_b swage 2/0
-   32.34 -   35.34 pin_arm_d swage 0/2 [checker]
-   32.36 -   35.36 pin_arm_b swage 0/0 [index -2 (plan at slot 2)]
-   32.38 -   35.38 pin_arm_a swage 2/2 [index +1 (plan at slot 1)]
-   32.83 -   35.83 pin_arm_c swage 1/1

## Stage 1, as set: 114.02 s (4 indexes)

-   45.76 -   50.76 pin_arm_c lp 0/0 [checker]
-   52.65 -   57.65 pin_arm_c lp 0/2 [checker]
-   57.65 -   62.65 pin_arm_a lp 0/3
-   64.46 -   69.46 pin_arm_a lp 0/1
-   69.46 -   72.46 pin_arm_a swage 0/1
-   74.27 -   77.27 pin_arm_a swage 0/0
-   76.35 -   81.35 pin_arm_d lp 2/0 [checker]
-   78.84 -   81.84 pin_arm_a swage 0/3
-   81.35 -   86.35 pin_arm_b lp 2/2
-   83.52 -   86.52 pin_arm_a swage 0/2
-   86.35 -   91.35 pin_arm_c lp 2/3
-   86.35 -   91.35 pin_arm_d lp 2/1 [checker]
-   91.35 -   94.35 pin_arm_a swage 2/1
-   93.59 -   98.59 pin_arm_c lp 1/0 [checker]
-   95.95 -   98.95 pin_arm_a swage 2/3 [index +1 (plan at slot 1)]
-   97.58 -  100.58 pin_arm_d swage 2/2 [checker]
-   98.59 -  103.59 pin_arm_b lp 1/2
-  100.99 -  103.99 pin_arm_a swage 2/0
-  103.59 -  108.59 pin_arm_c lp 1/1
-  103.59 -  108.59 pin_arm_d lp 1/3
-  108.59 -  111.59 pin_arm_a swage 1/2
-  108.59 -  111.59 pin_arm_c swage 1/1
-  108.59 -  111.59 pin_arm_d swage 1/3
-  108.59 -  111.59 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]

## Stage 2, free: 38.30 s (4 indexes)

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_d lp 3/0 [checker]
-    3.49 -    8.49 pin_arm_c lp 5/0 [checker]
-    6.45 -   11.45 pin_arm_b lp 4/2
-    8.82 -   13.82 pin_arm_d lp 3/2 [checker]
-    8.97 -   13.97 pin_arm_a lp 5/2 [index +1 (plan at slot 1)]
-   11.45 -   16.45 pin_arm_c lp 4/3
-   13.62 -   18.62 pin_arm_b lp 4/1 [index -1 (plan at slot 2)]
-   15.45 -   20.45 pin_arm_d lp 3/1 [checker]
-   15.90 -   20.90 pin_arm_a lp 5/3 [index +1 (plan at slot 1)]
-   18.62 -   21.62 pin_arm_b swage 4/1 [index -1 (plan at slot 2)]
-   18.62 -   21.62 pin_arm_c swage 4/2 [checker]
-   22.50 -   27.50 pin_arm_a lp 5/1
-   22.70 -   27.70 pin_arm_d lp 3/3 [checker]
-   23.39 -   26.39 pin_arm_c swage 4/0 [checker]
-   23.41 -   26.41 pin_arm_b swage 4/3 [checker]
-   27.50 -   30.50 pin_arm_a swage 5/1
-   27.70 -   30.70 pin_arm_d swage 3/3 [checker]
-   28.45 -   31.45 pin_arm_b swage 5/3
-   28.47 -   31.47 pin_arm_c swage 3/1 [checker]
-   32.31 -   35.31 pin_arm_a swage 5/2 [index +1 (plan at slot 1)]
-   32.32 -   35.32 pin_arm_d swage 3/0 [checker]
-   33.04 -   36.04 pin_arm_b swage 5/0
-   33.09 -   36.09 pin_arm_c swage 3/2 [checker]

## Stage 2, as set: 87.52 s (4 indexes)

-   15.22 -   20.22 pin_arm_b lp 3/0 [index -2 (plan at slot 2)]
-   20.22 -   25.22 pin_arm_d lp 3/2 [checker]
-   25.22 -   30.22 pin_arm_a lp 3/3
-   25.22 -   30.22 pin_arm_b lp 3/1 [index -2 (plan at slot 2)]
-   30.22 -   33.22 pin_arm_c swage 3/2 [checker]
-   35.10 -   38.10 pin_arm_c swage 3/0 [checker]
-   39.72 -   42.72 pin_arm_c swage 3/3 [checker]
-   44.98 -   47.98 pin_arm_c swage 3/1 [checker]
-   46.61 -   51.61 pin_arm_d lp 5/0 [checker]
-   51.61 -   56.61 pin_arm_c lp 5/2 [checker]
-   56.61 -   61.61 pin_arm_a lp 5/3 [index +1 (plan at slot 1)]
-   56.61 -   61.61 pin_arm_b lp 5/1
-   61.61 -   64.61 pin_arm_c swage 5/2 [checker]
-   63.65 -   66.65 pin_arm_b swage 5/0
-   66.23 -   69.23 pin_arm_c swage 5/1 [checker]
-   67.09 -   72.09 pin_arm_a lp 4/0
-   72.09 -   77.09 pin_arm_b lp 4/2
-   74.88 -   77.88 pin_arm_a swage 5/3 [index +1 (plan at slot 1)]
-   77.09 -   82.09 pin_arm_c lp 4/3
-   77.09 -   82.09 pin_arm_d lp 4/1
-   82.09 -   85.09 pin_arm_a swage 4/2
-   82.09 -   85.09 pin_arm_b swage 4/0 [index -1 (plan at slot 2)]
-   82.09 -   85.09 pin_arm_c swage 4/3
-   82.09 -   85.09 pin_arm_d swage 4/1

## Stage 3, free: 30.05 s (3 indexes)

-    2.29 -    7.29 pin_arm_a lp 7/0
-    2.76 -    7.76 pin_arm_c lp 6/0 [checker]
-    7.29 -   12.29 pin_arm_b lp 7/2
-    7.76 -   12.76 pin_arm_d lp 6/2 [checker]
-   12.29 -   17.29 pin_arm_c lp 7/3
-   12.76 -   17.76 pin_arm_a lp 6/1
-   14.10 -   19.10 pin_arm_b lp 7/1
-   14.93 -   19.93 pin_arm_d lp 6/3
-   19.10 -   22.10 pin_arm_b swage 7/1
-   19.10 -   22.10 pin_arm_c swage 7/3
-   19.93 -   22.93 pin_arm_a swage 6/2
-   19.93 -   22.93 pin_arm_d swage 6/3
-   23.87 -   26.87 pin_arm_b swage 7/2
-   24.27 -   27.27 pin_arm_c swage 6/0 [checker]
-   24.41 -   27.41 pin_arm_a swage 7/0
-   25.33 -   28.33 pin_arm_d swage 6/1

## Stage 3, as set: 56.34 s (3 indexes)

-   16.51 -   21.51 pin_arm_b lp 6/0 [index -1 (plan at slot 2)]
-   21.51 -   26.51 pin_arm_a lp 6/2
-   26.51 -   31.51 pin_arm_b lp 6/1 [index -1 (plan at slot 2)]
-   26.51 -   31.51 pin_arm_d lp 6/3
-   31.51 -   34.51 pin_arm_a swage 6/1
-   31.51 -   34.51 pin_arm_c swage 6/2 [checker]
-   33.44 -   36.44 pin_arm_b swage 6/0 [index -1 (plan at slot 2)]
-   34.90 -   39.90 pin_arm_d lp 7/0 [checker]
-   38.63 -   41.63 pin_arm_b swage 6/3 [checker]
-   39.90 -   44.90 pin_arm_a lp 7/2 [index +1 (plan at slot 1)]
-   44.90 -   49.90 pin_arm_b lp 7/1
-   44.90 -   49.90 pin_arm_d lp 7/3
-   49.90 -   52.90 pin_arm_a swage 7/2 [index +1 (plan at slot 1)]
-   49.90 -   52.90 pin_arm_b swage 7/1
-   49.90 -   52.90 pin_arm_c swage 7/0 [checker]
-   49.90 -   52.90 pin_arm_d swage 7/3
