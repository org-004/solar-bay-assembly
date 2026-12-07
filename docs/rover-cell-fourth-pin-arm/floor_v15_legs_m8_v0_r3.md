Chain (task 251): V0: the serial chain, lp h0, h2, h3, h1 in turn, swages after lp h1 (247).

# rover_cell_v15_legs_m8, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); index 0.0 s; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 39.08, bound 31.36, gap 7.72 | 103.66 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_b 27 s process; last step pin_arm_c swage 0/3 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 38.83, bound 31.58, gap 7.25 | 78.22 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_c 24 s process; last step pin_arm_a swage 3/2 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2) | 6: 14.09, 7: 31.63 | 32.38 (proven) | 58.01 (proven) | 3; 3 (-1,+1; -1,+1) | pin_arm_a 21 s process; last step pin_arm_a swage 7/2 | 0.00 (pin_arm_a) | 16.00 |

Sum free: 110.28 (bound 95.32)

Sum as set: 239.89 (bound 239.89)

Sum process bound: 64.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3
- pin_arm_d: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 39.08 s (4 indexes)

-    1.87 -    6.87 pin_arm_c lp 0/0 [checker]
-    2.23 -    7.22 pin_arm_a lp 2/0
-    2.25 -    7.25 pin_arm_b lp 1/0 [index -1 (plan at slot 2)]
-    6.87 -   11.87 pin_arm_d lp 0/2 [checker]
-    8.68 -   13.68 pin_arm_a lp 2/2 [index +1 (plan at slot 1)]
-    9.40 -   14.40 pin_arm_b lp 1/2
-   11.87 -   16.87 pin_arm_c lp 0/3 [checker]
-   14.40 -   19.40 pin_arm_d lp 1/3
-   15.45 -   20.45 pin_arm_a lp 2/3 [index +1 (plan at slot 1)]
-   16.87 -   21.87 pin_arm_b lp 0/1 [index -2 (plan at slot 2)]
-   19.40 -   24.40 pin_arm_c lp 1/1
-   21.87 -   24.87 pin_arm_b swage 0/1 [index -2 (plan at slot 2)]
-   22.42 -   27.42 pin_arm_d lp 2/1 [checker]
-   24.40 -   27.40 pin_arm_a swage 1/3
-   24.40 -   27.40 pin_arm_c swage 1/1
-   26.64 -   29.64 pin_arm_b swage 0/0 [index -2 (plan at slot 2)]
-   27.42 -   30.42 pin_arm_d swage 2/1 [checker]
-   29.18 -   32.18 pin_arm_a swage 1/2
-   29.41 -   32.41 pin_arm_c swage 0/2 [checker]
-   30.22 -   33.22 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-   32.71 -   35.71 pin_arm_d swage 2/3
-   33.76 -   36.76 pin_arm_a swage 2/2 [index +1 (plan at slot 1)]
-   33.80 -   36.80 pin_arm_b swage 2/0
-   34.38 -   37.38 pin_arm_c swage 0/3 [checker]

## Stage 1, as set: 103.66 s (4 indexes)

-   41.55 -   46.55 pin_arm_a lp 0/0
-   46.55 -   51.55 pin_arm_c lp 0/2 [checker]
-   51.55 -   56.55 pin_arm_b lp 0/3 [index -1 (checker at slot 1)]
-   56.55 -   61.55 pin_arm_a lp 0/1
-   61.55 -   64.55 pin_arm_b swage 0/1 [index -2 (plan at slot 2)]
-   63.67 -   68.67 pin_arm_a lp 2/0
-   66.33 -   69.33 pin_arm_b swage 0/0 [index -2 (plan at slot 2)]
-   68.67 -   73.67 pin_arm_d lp 2/2 [checker]
-   71.48 -   74.48 pin_arm_b swage 0/2 [index -1 (plan at slot 1)]
-   73.67 -   78.67 pin_arm_c lp 2/3
-   78.28 -   83.28 pin_arm_b lp 1/0 [index -1 (plan at slot 2)]
-   78.67 -   83.67 pin_arm_a lp 2/1
-   83.28 -   88.28 pin_arm_d lp 1/2 [checker]
-   83.67 -   86.67 pin_arm_a swage 2/1
-   83.67 -   86.67 pin_arm_c swage 2/0 [checker]
-   84.90 -   87.90 pin_arm_b swage 2/3
-   88.28 -   93.28 pin_arm_a lp 1/3
-   88.43 -   91.43 pin_arm_c swage 2/2 [checker]
-   90.19 -   93.19 pin_arm_b swage 0/3 [index -1 (checker at slot 1)]
-   93.28 -   98.28 pin_arm_d lp 1/1
-   98.28 -  101.28 pin_arm_c swage 1/3
-   98.28 -  101.28 pin_arm_a swage 1/2
-   98.28 -  101.28 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-   98.28 -  101.28 pin_arm_d swage 1/1

## Stage 2, free: 38.83 s (4 indexes)

-    1.87 -    6.87 pin_arm_c lp 3/0 [checker]
-    2.25 -    7.25 pin_arm_b lp 5/0
-    2.69 -    7.69 pin_arm_d lp 4/0 [checker]
-    7.25 -   12.24 pin_arm_a lp 5/2 [index +1 (plan at slot 1)]
-    8.63 -   13.63 pin_arm_c lp 3/2 [checker]
-    9.33 -   14.33 pin_arm_d lp 4/2 [checker]
-   12.24 -   17.25 pin_arm_b lp 5/3
-   14.22 -   19.22 pin_arm_a lp 3/3
-   15.64 -   20.64 pin_arm_c lp 4/3
-   17.25 -   22.25 pin_arm_d lp 5/1 [checker]
-   19.26 -   24.26 pin_arm_b lp 3/1 [index -2 (plan at slot 2)]
-   20.64 -   25.64 pin_arm_a lp 4/1
-   22.25 -   25.25 pin_arm_d swage 5/1 [checker]
-   23.00 -   26.00 pin_arm_c swage 5/3
-   24.26 -   27.26 pin_arm_b swage 3/1 [index -2 (plan at slot 2)]
-   25.64 -   28.64 pin_arm_a swage 4/1
-   27.21 -   30.21 pin_arm_d swage 5/0 [checker]
-   28.00 -   31.00 pin_arm_c swage 4/2 [checker]
-   28.94 -   31.94 pin_arm_b swage 4/3 [checker]
-   30.42 -   33.42 pin_arm_a swage 4/0
-   31.98 -   34.98 pin_arm_d swage 5/2 [checker]
-   32.52 -   35.52 pin_arm_b swage 3/3 [index -1 (checker at slot 1)]
-   33.62 -   36.62 pin_arm_c swage 3/0 [checker]
-   34.48 -   37.48 pin_arm_a swage 3/2

## Stage 2, as set: 78.22 s (4 indexes)

-   13.60 -   18.59 pin_arm_b lp 3/0 [index -2 (plan at slot 2)]
-   18.59 -   23.59 pin_arm_c lp 3/2 [checker]
-   23.59 -   28.59 pin_arm_d lp 3/3 [checker]
-   28.59 -   33.59 pin_arm_a lp 3/1
-   33.59 -   36.59 pin_arm_d swage 3/3 [checker]
-   35.57 -   38.57 pin_arm_a swage 3/2
-   36.16 -   41.16 pin_arm_b lp 5/0
-   38.10 -   41.10 pin_arm_d swage 3/0 [checker]
-   41.16 -   46.16 pin_arm_a lp 5/2 [index +1 (plan at slot 1)]
-   46.16 -   51.16 pin_arm_d lp 5/3
-   51.16 -   56.16 pin_arm_a lp 5/1
-   52.84 -   57.84 pin_arm_c lp 4/0 [checker]
-   56.16 -   59.16 pin_arm_b swage 5/0
-   57.61 -   60.61 pin_arm_a swage 5/3 [index +1 (plan at slot 1)]
-   57.84 -   62.84 pin_arm_d lp 4/2 [checker]
-   60.59 -   63.59 pin_arm_c swage 5/1 [checker]
-   62.39 -   65.39 pin_arm_a swage 5/2 [index +1 (plan at slot 1)]
-   62.84 -   67.83 pin_arm_b lp 4/3 [checker]
-   65.05 -   68.05 pin_arm_d swage 3/1 [checker]
-   67.83 -   72.83 pin_arm_c lp 4/1
-   72.83 -   75.83 pin_arm_a swage 4/0
-   72.83 -   75.83 pin_arm_b swage 4/2
-   72.83 -   75.83 pin_arm_c swage 4/1
-   72.83 -   75.83 pin_arm_d swage 4/3

## Stage 3, free: 32.38 s (3 indexes)

-    1.38 -    6.38 pin_arm_a lp 6/0
-    2.23 -    7.22 pin_arm_b lp 7/0
-    6.38 -   11.38 pin_arm_c lp 6/2 [checker]
-    7.22 -   12.22 pin_arm_d lp 7/2 [checker]
-   11.38 -   16.38 pin_arm_a lp 6/3
-   12.22 -   17.23 pin_arm_b lp 7/3
-   16.38 -   21.38 pin_arm_d lp 6/1
-   17.46 -   22.46 pin_arm_a lp 7/1
-   21.38 -   24.38 pin_arm_c swage 6/0 [checker]
-   21.38 -   24.38 pin_arm_d swage 6/1
-   22.46 -   25.46 pin_arm_a swage 7/1
-   22.46 -   25.46 pin_arm_b swage 7/3
-   26.03 -   29.03 pin_arm_c swage 6/2 [checker]
-   26.67 -   29.67 pin_arm_d swage 6/3
-   27.09 -   30.09 pin_arm_b swage 7/0
-   27.12 -   30.12 pin_arm_a swage 7/2 [index +1 (plan at slot 1)]

## Stage 3, as set: 58.01 s (3 indexes)

-   14.09 -   19.09 pin_arm_a lp 6/0
-   19.09 -   24.09 pin_arm_d lp 6/2 [checker]
-   24.09 -   29.09 pin_arm_a lp 6/3
-   29.09 -   34.09 pin_arm_b lp 6/1 [index -1 (plan at slot 2)]
-   31.63 -   36.63 pin_arm_a lp 7/0
-   34.09 -   37.09 pin_arm_b swage 6/1 [index -1 (plan at slot 2)]
-   34.09 -   37.09 pin_arm_d swage 6/0 [checker]
-   36.63 -   41.63 pin_arm_c lp 7/2 [checker]
-   38.41 -   41.41 pin_arm_a swage 6/3
-   41.63 -   46.63 pin_arm_d lp 7/3
-   44.05 -   47.05 pin_arm_c swage 6/2 [checker]
-   46.63 -   51.63 pin_arm_b lp 7/1
-   51.63 -   54.63 pin_arm_a swage 7/2 [index +1 (plan at slot 1)]
-   51.63 -   54.63 pin_arm_b swage 7/1
-   51.63 -   54.63 pin_arm_c swage 7/0 [checker]
-   51.63 -   54.63 pin_arm_d swage 7/3
