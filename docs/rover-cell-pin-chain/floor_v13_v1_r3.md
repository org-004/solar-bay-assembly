Chain (task 251): V1: lp h0 then h2 in series, then h3 and h1 in any order and at once; swages after all four lp.

# rover_cell_v13, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); index 0.0 s; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 37.54, bound 28.48, gap 9.07 | 114.68 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_c 26 s process; last step pin_arm_d swage 0/2 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 38.34, bound 28.31, gap 10.03 | 87.41 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_d 26 s process; last step pin_arm_a swage 3/2 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 39.49, bound 28.81, gap 10.68 | 74.42 (proven) | 4; 4 (-1,+1,+2; -1,+1,+2) | pin_arm_a 27 s process; last step pin_arm_c swage 6/1 | 0.00 (pin_arm_a) | 24.00 |

Sum free: 115.37 (bound 85.60)

Sum as set: 276.51 (bound 276.51)

Sum process bound: 72.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; index +1 (plan at slot 2): 3/0 3/1; index +2 (plan at slot 1): 3/2 3/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3
- pin_arm_d: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 37.54 s (4 indexes)

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.31 -    7.31 pin_arm_b lp 2/0
-    2.76 -    7.76 pin_arm_d lp 1/0 [checker]
-    7.31 -   12.31 pin_arm_a lp 2/2 [index +1 (plan at slot 1)]
-    8.82 -   13.82 pin_arm_c lp 0/2 [checker]
-    9.52 -   14.52 pin_arm_d lp 1/2 [checker]
-   12.31 -   17.31 pin_arm_b lp 2/1
-   14.12 -   19.12 pin_arm_a lp 2/3 [index +1 (plan at slot 1)]
-   15.45 -   20.45 pin_arm_c lp 0/1 [checker]
-   16.70 -   21.70 pin_arm_d lp 1/3
-   18.05 -   23.05 pin_arm_b lp 1/1 [index -1 (plan at slot 2)]
-   19.12 -   22.12 pin_arm_a swage 2/3 [index +1 (plan at slot 1)]
-   22.70 -   27.70 pin_arm_c lp 0/3 [checker]
-   23.05 -   26.05 pin_arm_b swage 1/1 [index -1 (plan at slot 2)]
-   23.05 -   26.05 pin_arm_d swage 1/3
-   23.93 -   26.93 pin_arm_a swage 2/2 [index +1 (plan at slot 1)]
-   26.74 -   29.74 pin_arm_b swage 2/1
-   27.66 -   30.66 pin_arm_a swage 1/2
-   27.70 -   30.70 pin_arm_c swage 0/3 [checker]
-   27.71 -   30.71 pin_arm_d swage 0/1 [checker]
-   31.73 -   34.73 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-   32.27 -   35.27 pin_arm_a swage 2/0
-   32.32 -   35.32 pin_arm_c swage 0/0 [checker]
-   32.34 -   35.34 pin_arm_d swage 0/2 [checker]

## Stage 1, as set: 114.68 s (4 indexes)

-   45.76 -   50.76 pin_arm_b lp 0/0 [index -2 (plan at slot 2)]
-   50.76 -   55.76 pin_arm_c lp 0/2 [checker]
-   55.76 -   60.76 pin_arm_d lp 0/3 [checker]
-   57.38 -   62.38 pin_arm_c lp 0/1 [checker]
-   62.38 -   65.39 pin_arm_a swage 0/0
-   67.05 -   70.05 pin_arm_a swage 0/2
-   71.73 -   74.73 pin_arm_a swage 0/3
-   77.01 -   82.01 pin_arm_a lp 2/0
-   82.01 -   87.01 pin_arm_b lp 2/2
-   84.04 -   87.04 pin_arm_a swage 0/1
-   87.01 -   92.01 pin_arm_c lp 2/3
-   87.01 -   92.01 pin_arm_d lp 2/1 [checker]
-   92.01 -   95.01 pin_arm_a swage 2/0
-   92.01 -   95.01 pin_arm_b swage 2/2
-   92.01 -   95.01 pin_arm_d swage 2/1 [checker]
-   94.25 -   99.25 pin_arm_c lp 1/0 [checker]
-   96.94 -   99.94 pin_arm_a swage 2/3 [index +1 (plan at slot 1)]
-   99.25 -  104.25 pin_arm_b lp 1/2
-  104.25 -  109.25 pin_arm_c lp 1/3
-  104.25 -  109.25 pin_arm_d lp 1/1
-  109.25 -  112.25 pin_arm_a swage 1/2
-  109.25 -  112.25 pin_arm_c swage 1/3
-  109.25 -  112.25 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-  109.25 -  112.25 pin_arm_d swage 1/1

## Stage 2, free: 38.34 s (4 indexes)

-    1.94 -    6.94 pin_arm_d lp 3/0 [checker]
-    2.24 -    7.24 pin_arm_b lp 5/0
-    2.76 -    7.76 pin_arm_c lp 4/0 [checker]
-    7.24 -   12.24 pin_arm_a lp 5/2 [index +1 (plan at slot 1)]
-    8.82 -   13.82 pin_arm_d lp 3/2 [checker]
-    9.52 -   14.52 pin_arm_c lp 4/2 [checker]
-   12.24 -   17.24 pin_arm_b lp 5/1
-   14.05 -   19.05 pin_arm_a lp 5/3 [index +1 (plan at slot 1)]
-   15.95 -   20.95 pin_arm_d lp 4/1
-   16.69 -   21.69 pin_arm_c lp 4/3
-   19.05 -   22.05 pin_arm_a swage 5/3 [index +1 (plan at slot 1)]
-   19.05 -   22.05 pin_arm_b swage 5/1
-   21.69 -   24.69 pin_arm_c swage 4/3
-   21.69 -   24.69 pin_arm_d swage 4/1
-   23.86 -   26.86 pin_arm_a swage 5/2 [index +1 (plan at slot 1)]
-   24.05 -   27.05 pin_arm_b swage 5/0
-   26.82 -   31.82 pin_arm_c lp 3/1 [checker]
-   26.82 -   31.82 pin_arm_d lp 3/3 [checker]
-   28.53 -   31.53 pin_arm_a swage 4/2
-   29.18 -   32.18 pin_arm_b swage 4/0 [index -1 (plan at slot 2)]
-   31.82 -   34.82 pin_arm_c swage 3/1 [checker]
-   31.82 -   34.82 pin_arm_d swage 3/3 [checker]
-   32.87 -   35.87 pin_arm_b swage 3/0 [index -2 (plan at slot 2)]
-   33.91 -   36.91 pin_arm_a swage 3/2

## Stage 2, as set: 87.41 s (4 indexes)

-   15.22 -   20.22 pin_arm_d lp 3/0 [checker]
-   20.22 -   25.22 pin_arm_b lp 3/2 [index -1 (plan at slot 1)]
-   25.22 -   30.22 pin_arm_c lp 3/3 [checker]
-   27.53 -   32.53 pin_arm_b lp 3/1 [index -2 (plan at slot 2)]
-   34.84 -   37.84 pin_arm_b swage 3/2 [index -1 (plan at slot 1)]
-   46.50 -   51.50 pin_arm_b lp 5/0
-   51.50 -   56.50 pin_arm_a lp 5/2 [index +1 (plan at slot 1)]
-   53.82 -   56.82 pin_arm_b swage 3/3 [index -1 (checker at slot 1)]
-   56.50 -   61.50 pin_arm_c lp 5/1 [checker]
-   56.50 -   61.50 pin_arm_d lp 5/3
-   59.01 -   62.01 pin_arm_b swage 3/0 [index -2 (plan at slot 2)]
-   61.50 -   64.50 pin_arm_c swage 5/1 [checker]
-   64.11 -   67.11 pin_arm_d swage 3/1 [checker]
-   64.14 -   67.14 pin_arm_b swage 5/3
-   66.12 -   69.12 pin_arm_c swage 5/2 [checker]
-   66.98 -   71.98 pin_arm_a lp 4/0
-   69.98 -   72.98 pin_arm_d swage 5/0 [checker]
-   71.98 -   76.98 pin_arm_b lp 4/2
-   76.98 -   81.98 pin_arm_c lp 4/3
-   76.98 -   81.98 pin_arm_d lp 4/1
-   81.98 -   84.98 pin_arm_a swage 4/2
-   81.98 -   84.98 pin_arm_c swage 4/3
-   81.98 -   84.98 pin_arm_d swage 4/1
-   82.11 -   85.11 pin_arm_b swage 4/0 [index -1 (plan at slot 2)]

## Stage 3, free: 39.49 s (4 indexes)

-    2.24 -    7.24 pin_arm_b lp 7/0
-    2.29 -    7.29 pin_arm_a lp 8/0 [index +1 (plan at slot 2)]
-    2.76 -    7.76 pin_arm_d lp 6/0 [checker]
-    7.24 -   12.24 pin_arm_c lp 7/2 [checker]
-    8.54 -   13.54 pin_arm_a lp 6/2
-    9.07 -   14.07 pin_arm_b lp 8/2
-   12.24 -   17.24 pin_arm_d lp 7/3
-   13.87 -   18.87 pin_arm_c lp 7/1 [checker]
-   15.46 -   20.46 pin_arm_a lp 8/3 [index +2 (plan at slot 1)]
-   15.78 -   20.78 pin_arm_b lp 8/1
-   18.87 -   21.87 pin_arm_c swage 7/1 [checker]
-   20.38 -   25.38 pin_arm_d lp 6/1
-   21.20 -   24.20 pin_arm_a swage 7/3 [index +1 (plan at slot 1)]
-   22.58 -   27.58 pin_arm_b lp 6/3 [checker]
-   23.49 -   26.49 pin_arm_c swage 7/2 [checker]
-   24.93 -   27.93 pin_arm_a swage 8/3 [index +2 (plan at slot 1)]
-   27.79 -   30.79 pin_arm_d swage 6/3
-   28.37 -   31.37 pin_arm_c swage 7/0 [checker]
-   29.38 -   32.38 pin_arm_b swage 8/1
-   29.86 -   32.86 pin_arm_a swage 6/2
-   32.91 -   35.91 pin_arm_d swage 6/0 [checker]
-   34.05 -   37.05 pin_arm_b swage 8/2
-   34.11 -   37.11 pin_arm_a swage 8/0 [index +1 (plan at slot 2)]
-   34.78 -   37.78 pin_arm_c swage 6/1

## Stage 3, as set: 74.42 s (4 indexes)

-   15.81 -   20.81 pin_arm_d lp 6/0 [checker]
-   20.81 -   25.81 pin_arm_a lp 6/2
-   25.81 -   30.81 pin_arm_b lp 6/1 [index -1 (plan at slot 2)]
-   25.81 -   30.81 pin_arm_c lp 6/3
-   30.81 -   33.81 pin_arm_a swage 6/1
-   30.81 -   33.81 pin_arm_c swage 6/3
-   33.90 -   38.90 pin_arm_b lp 7/0
-   35.84 -   38.84 pin_arm_a swage 6/0
-   38.90 -   43.90 pin_arm_c lp 7/2 [checker]
-   43.90 -   48.90 pin_arm_a lp 7/1
-   46.16 -   51.16 pin_arm_c lp 7/3
-   51.16 -   54.16 pin_arm_a swage 7/1
-   51.16 -   54.16 pin_arm_c swage 7/3
-   51.16 -   54.16 pin_arm_d swage 7/2 [checker]
-   52.45 -   57.45 pin_arm_b lp 8/0
-   56.28 -   59.28 pin_arm_c swage 7/0 [checker]
-   57.45 -   62.45 pin_arm_a lp 8/2 [index +2 (plan at slot 1)]
-   62.45 -   67.45 pin_arm_c lp 8/1
-   62.45 -   67.45 pin_arm_d lp 8/3
-   64.05 -   67.05 pin_arm_a swage 6/2
-   67.45 -   70.45 pin_arm_b swage 8/2
-   67.45 -   70.45 pin_arm_c swage 8/1
-   67.45 -   70.45 pin_arm_d swage 8/3
-   68.30 -   71.30 pin_arm_a swage 8/0 [index +1 (plan at slot 2)]
