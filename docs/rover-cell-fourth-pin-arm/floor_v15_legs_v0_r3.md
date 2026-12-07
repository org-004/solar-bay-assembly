Chain (task 251): V0: the serial chain, lp h0, h2, h3, h1 in turn, swages after lp h1 (247).

# rover_cell_v15_legs, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); index 0.0 s; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 38.76, bound 31.33, gap 7.43 | 103.66 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_c 24 s process; last step pin_arm_a swage 2/2 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 38.83, bound 31.42, gap 7.41 | 78.22 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_d 24 s process; last step pin_arm_a swage 3/2 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 13.66, 7: 31.28, 8: 47.65 | 39.43, bound 31.85, gap 7.58 | 74.57 (proven) | 4; 4 (-1,+1,+2; -1,+1,+2) | pin_arm_a 27 s process; last step pin_arm_b swage 8/3 | 0.00 (pin_arm_a) | 24.00 |

Sum free: 117.01 (bound 94.60)

Sum as set: 256.44 (bound 256.44)

Sum process bound: 72.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; index +1 (plan at slot 2): 3/0 3/1; index +2 (plan at slot 1): 3/2 3/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3
- pin_arm_d: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 38.76 s (4 indexes)

-    1.87 -    6.87 pin_arm_c lp 0/0 [checker]
-    2.25 -    7.25 pin_arm_b lp 2/0
-    2.69 -    7.69 pin_arm_d lp 1/0 [checker]
-    7.25 -   12.24 pin_arm_a lp 2/2 [index +1 (plan at slot 1)]
-    8.63 -   13.63 pin_arm_c lp 0/2 [checker]
-    9.49 -   14.49 pin_arm_d lp 1/2 [checker]
-   12.24 -   17.25 pin_arm_b lp 2/3
-   13.89 -   18.89 pin_arm_a lp 0/3
-   15.40 -   20.40 pin_arm_c lp 1/3
-   17.25 -   22.25 pin_arm_d lp 2/1 [checker]
-   19.37 -   24.37 pin_arm_b lp 0/1 [index -2 (plan at slot 2)]
-   20.40 -   25.40 pin_arm_a lp 1/1
-   22.25 -   25.25 pin_arm_d swage 2/1 [checker]
-   22.75 -   25.75 pin_arm_c swage 2/3
-   24.37 -   27.37 pin_arm_b swage 0/1 [index -2 (plan at slot 2)]
-   25.40 -   28.40 pin_arm_a swage 1/1
-   27.21 -   30.21 pin_arm_d swage 2/0 [checker]
-   28.37 -   31.37 pin_arm_c swage 0/2 [checker]
-   29.48 -   32.48 pin_arm_b swage 0/3 [index -1 (checker at slot 1)]
-   29.92 -   32.92 pin_arm_a swage 1/2
-   32.56 -   35.56 pin_arm_d swage 1/0 [checker]
-   33.06 -   36.06 pin_arm_b swage 1/3 [checker]
-   33.14 -   36.14 pin_arm_c swage 0/0 [checker]
-   33.50 -   36.50 pin_arm_a swage 2/2 [index +1 (plan at slot 1)]

## Stage 1, as set: 103.66 s (4 indexes)

-   41.55 -   46.55 pin_arm_b lp 0/0 [index -2 (plan at slot 2)]
-   46.55 -   51.55 pin_arm_d lp 0/2 [checker]
-   51.55 -   56.55 pin_arm_b lp 0/3 [index -1 (checker at slot 1)]
-   56.55 -   61.55 pin_arm_a lp 0/1
-   61.55 -   64.55 pin_arm_a swage 0/1
-   61.55 -   64.55 pin_arm_c swage 0/2 [checker]
-   63.67 -   68.67 pin_arm_b lp 2/0
-   66.52 -   69.52 pin_arm_c swage 0/3 [checker]
-   68.67 -   73.67 pin_arm_a lp 2/2 [index +1 (plan at slot 1)]
-   71.02 -   74.02 pin_arm_c swage 0/0 [checker]
-   73.67 -   78.67 pin_arm_d lp 2/3
-   78.28 -   83.28 pin_arm_a lp 1/0
-   78.67 -   83.67 pin_arm_b lp 2/1
-   83.28 -   88.28 pin_arm_d lp 1/2 [checker]
-   83.67 -   86.67 pin_arm_b swage 2/1
-   83.67 -   86.67 pin_arm_c swage 2/3
-   85.06 -   88.06 pin_arm_a swage 2/2 [index +1 (plan at slot 1)]
-   88.28 -   93.28 pin_arm_b lp 1/3 [checker]
-   90.42 -   93.42 pin_arm_d swage 2/0 [checker]
-   93.28 -   98.28 pin_arm_c lp 1/1
-   98.28 -  101.28 pin_arm_a swage 1/2
-   98.28 -  101.28 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-   98.28 -  101.28 pin_arm_c swage 1/1
-   98.28 -  101.28 pin_arm_d swage 1/3

## Stage 2, free: 38.83 s (4 indexes)

-    1.87 -    6.87 pin_arm_d lp 3/0 [checker]
-    2.18 -    7.18 pin_arm_b lp 5/0
-    2.69 -    7.69 pin_arm_c lp 4/0 [checker]
-    7.18 -   12.18 pin_arm_a lp 5/2 [index +1 (plan at slot 1)]
-    8.63 -   13.63 pin_arm_d lp 3/2 [checker]
-    9.33 -   14.33 pin_arm_c lp 4/2 [checker]
-   12.18 -   17.18 pin_arm_b lp 5/3
-   14.15 -   19.15 pin_arm_a lp 3/3
-   15.64 -   20.64 pin_arm_d lp 4/3
-   17.18 -   22.18 pin_arm_c lp 5/1 [checker]
-   19.31 -   24.31 pin_arm_b lp 3/1 [index -2 (plan at slot 2)]
-   20.64 -   25.64 pin_arm_a lp 4/1
-   22.18 -   25.18 pin_arm_c swage 5/1 [checker]
-   23.00 -   26.00 pin_arm_d swage 5/3
-   24.31 -   27.31 pin_arm_b swage 3/1 [index -2 (plan at slot 2)]
-   25.64 -   28.64 pin_arm_a swage 4/1
-   27.14 -   30.14 pin_arm_c swage 5/0 [checker]
-   28.00 -   31.00 pin_arm_d swage 4/2 [checker]
-   28.91 -   31.91 pin_arm_b swage 3/3 [index -1 (checker at slot 1)]
-   30.42 -   33.42 pin_arm_a swage 4/0
-   31.91 -   34.91 pin_arm_c swage 5/2 [checker]
-   32.48 -   35.48 pin_arm_b swage 4/3 [checker]
-   33.62 -   36.62 pin_arm_d swage 3/0 [checker]
-   34.48 -   37.48 pin_arm_a swage 3/2

## Stage 2, as set: 78.22 s (4 indexes)

-   13.60 -   18.59 pin_arm_c lp 3/0 [checker]
-   18.59 -   23.59 pin_arm_d lp 3/2 [checker]
-   23.59 -   28.59 pin_arm_a lp 3/3
-   28.59 -   33.59 pin_arm_d lp 3/1 [checker]
-   33.59 -   36.59 pin_arm_a swage 3/0
-   33.59 -   36.59 pin_arm_b swage 3/3 [index -1 (checker at slot 1)]
-   36.16 -   41.16 pin_arm_c lp 5/0 [checker]
-   42.93 -   47.93 pin_arm_c lp 5/2 [checker]
-   47.93 -   52.93 pin_arm_a lp 5/3 [index +1 (plan at slot 1)]
-   52.84 -   57.84 pin_arm_d lp 4/0 [checker]
-   52.93 -   57.93 pin_arm_b lp 5/1
-   55.49 -   58.49 pin_arm_a swage 3/2
-   57.84 -   62.84 pin_arm_c lp 4/2 [checker]
-   57.93 -   60.93 pin_arm_b swage 5/1
-   60.19 -   63.19 pin_arm_d swage 5/0 [checker]
-   61.06 -   64.06 pin_arm_a swage 5/3 [index +1 (plan at slot 1)]
-   62.84 -   67.83 pin_arm_b lp 4/3 [checker]
-   65.25 -   68.25 pin_arm_c swage 5/2 [checker]
-   66.21 -   69.21 pin_arm_a swage 3/1
-   67.83 -   72.83 pin_arm_d lp 4/1
-   72.83 -   75.83 pin_arm_a swage 4/2
-   72.83 -   75.83 pin_arm_b swage 4/0 [index -1 (plan at slot 2)]
-   72.83 -   75.83 pin_arm_c swage 4/3
-   72.83 -   75.83 pin_arm_d swage 4/1

## Stage 3, free: 39.43 s (4 indexes)

-    2.18 -    7.18 pin_arm_b lp 7/0
-    2.23 -    7.22 pin_arm_a lp 8/0 [index +1 (plan at slot 2)]
-    2.69 -    7.69 pin_arm_d lp 6/0 [checker]
-    7.22 -   12.22 pin_arm_c lp 8/2 [checker]
-    8.68 -   13.68 pin_arm_a lp 7/2 [index +1 (plan at slot 1)]
-    9.33 -   14.33 pin_arm_d lp 6/2 [checker]
-   12.23 -   17.23 pin_arm_b lp 8/3
-   15.11 -   20.11 pin_arm_c lp 7/3
-   15.45 -   20.45 pin_arm_a lp 6/3
-   17.23 -   22.23 pin_arm_d lp 8/1
-   20.11 -   25.11 pin_arm_b lp 7/1
-   22.23 -   25.23 pin_arm_a swage 8/2 [index +2 (plan at slot 1)]
-   23.13 -   28.13 pin_arm_c lp 6/1
-   23.85 -   26.85 pin_arm_d swage 8/1
-   25.11 -   28.11 pin_arm_b swage 7/1
-   25.81 -   28.81 pin_arm_a swage 7/2 [index +1 (plan at slot 1)]
-   28.13 -   31.13 pin_arm_c swage 6/1
-   28.86 -   31.86 pin_arm_d swage 6/2 [checker]
-   29.66 -   32.66 pin_arm_b swage 7/3
-   30.26 -   33.26 pin_arm_a swage 8/0 [index +1 (plan at slot 2)]
-   33.42 -   36.42 pin_arm_c swage 6/3
-   33.51 -   36.51 pin_arm_d swage 6/0 [checker]
-   34.02 -   37.02 pin_arm_a swage 7/0
-   34.28 -   37.28 pin_arm_b swage 8/3

## Stage 3, as set: 74.57 s (4 indexes)

-   13.66 -   18.66 pin_arm_b lp 6/0 [index -1 (plan at slot 2)]
-   18.66 -   23.66 pin_arm_a lp 6/2
-   23.66 -   28.66 pin_arm_b lp 6/3 [checker]
-   28.66 -   33.66 pin_arm_c lp 6/1
-   31.28 -   36.28 pin_arm_a lp 7/0
-   33.66 -   36.66 pin_arm_c swage 6/1
-   36.28 -   41.28 pin_arm_b lp 7/2
-   38.58 -   41.58 pin_arm_a swage 6/0
-   43.19 -   48.19 pin_arm_b lp 7/3
-   44.21 -   47.21 pin_arm_a swage 6/3
-   47.65 -   52.65 pin_arm_d lp 8/0 [checker]
-   48.19 -   53.19 pin_arm_c lp 7/1 [checker]
-   49.10 -   52.10 pin_arm_a swage 6/2
-   52.65 -   57.65 pin_arm_b lp 8/2
-   53.19 -   56.19 pin_arm_a swage 7/0
-   57.65 -   62.65 pin_arm_c lp 8/3
-   57.97 -   60.97 pin_arm_a swage 7/3 [index +1 (plan at slot 1)]
-   59.22 -   62.22 pin_arm_b swage 7/1
-   62.65 -   67.65 pin_arm_d lp 8/1
-   63.87 -   66.87 pin_arm_b swage 7/2
-   67.65 -   70.65 pin_arm_a swage 8/2 [index +2 (plan at slot 1)]
-   67.65 -   70.65 pin_arm_c swage 8/3
-   67.65 -   70.65 pin_arm_d swage 8/1
-   67.99 -   70.99 pin_arm_b swage 8/0
