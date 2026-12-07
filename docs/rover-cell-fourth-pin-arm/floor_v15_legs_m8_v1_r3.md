Chain (task 251): V1: lp h0 then h2 in series, then h3 and h1 in any order and at once; swages after all four lp.

# rover_cell_v15_legs_m8, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); index 0.0 s; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 38.21, bound 28.14, gap 10.08 | 98.66 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 27 s process; last step pin_arm_d swage 0/3 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 38.03, bound 28.11, gap 9.92 | 73.22 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_c 26 s process; last step pin_arm_d swage 3/2 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2) | 6: 14.09, 7: 31.63 | 29.69 (proven) | 53.01 (proven) | 3; 3 (-1,+1; -1,+1) | pin_arm_a 16 s process; last step pin_arm_c swage 6/1 | 0.00 (pin_arm_a) | 16.00 |

Sum free: 105.93 (bound 85.94)

Sum as set: 224.89 (bound 224.89)

Sum process bound: 64.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3
- pin_arm_d: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 38.21 s (4 indexes)

-    1.87 -    6.87 pin_arm_c lp 0/0 [checker]
-    2.23 -    7.22 pin_arm_a lp 2/0
-    2.69 -    7.69 pin_arm_d lp 1/0 [checker]
-    6.87 -   11.87 pin_arm_b lp 0/2 [index -1 (plan at slot 1)]
-    8.68 -   13.68 pin_arm_a lp 2/2 [index +1 (plan at slot 1)]
-    9.33 -   14.33 pin_arm_d lp 1/2 [checker]
-   14.08 -   19.08 pin_arm_b lp 2/3
-   14.33 -   19.33 pin_arm_c lp 1/1
-   15.33 -   20.33 pin_arm_a lp 2/1
-   16.55 -   21.55 pin_arm_d lp 0/1 [checker]
-   20.33 -   23.33 pin_arm_a swage 2/1
-   20.33 -   23.33 pin_arm_b swage 2/3
-   21.34 -   26.34 pin_arm_c lp 0/3 [checker]
-   23.09 -   28.09 pin_arm_d lp 1/3
-   24.99 -   27.99 pin_arm_a swage 2/2 [index +1 (plan at slot 1)]
-   25.11 -   28.11 pin_arm_b swage 2/0
-   28.09 -   31.09 pin_arm_d swage 1/3
-   28.31 -   31.31 pin_arm_c swage 0/2 [checker]
-   28.57 -   31.57 pin_arm_a swage 1/2
-   28.69 -   31.69 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-   32.27 -   35.27 pin_arm_b swage 0/0 [index -2 (plan at slot 2)]
-   32.81 -   35.81 pin_arm_c swage 0/1 [checker]
-   33.09 -   36.09 pin_arm_a swage 1/1
-   33.38 -   36.38 pin_arm_d swage 0/3 [checker]

## Stage 1, as set: 98.66 s (4 indexes)

-   41.55 -   46.55 pin_arm_a lp 0/0
-   46.55 -   51.55 pin_arm_d lp 0/2 [checker]
-   51.55 -   56.55 pin_arm_a lp 0/3
-   51.55 -   56.55 pin_arm_b lp 0/1 [index -2 (plan at slot 2)]
-   56.55 -   59.55 pin_arm_c swage 0/2 [checker]
-   56.55 -   59.55 pin_arm_d swage 0/1 [checker]
-   61.32 -   64.32 pin_arm_c swage 0/0 [checker]
-   63.67 -   68.67 pin_arm_b lp 2/0
-   65.82 -   68.82 pin_arm_c swage 0/3 [checker]
-   68.67 -   73.67 pin_arm_a lp 2/2 [index +1 (plan at slot 1)]
-   73.67 -   78.67 pin_arm_c lp 2/1 [checker]
-   75.45 -   80.45 pin_arm_a lp 2/3 [index +1 (plan at slot 1)]
-   78.28 -   83.28 pin_arm_b lp 1/0 [index -1 (plan at slot 2)]
-   80.45 -   83.45 pin_arm_c swage 2/1 [checker]
-   80.45 -   83.45 pin_arm_d swage 2/2 [checker]
-   83.28 -   88.28 pin_arm_a lp 1/2
-   83.86 -   86.86 pin_arm_b swage 2/0
-   88.28 -   93.28 pin_arm_c lp 1/1
-   88.28 -   93.28 pin_arm_d lp 1/3
-   88.48 -   91.48 pin_arm_b swage 2/3
-   93.28 -   96.28 pin_arm_a swage 1/2
-   93.28 -   96.28 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-   93.28 -   96.28 pin_arm_c swage 1/1
-   93.28 -   96.28 pin_arm_d swage 1/3

## Stage 2, free: 38.03 s (4 indexes)

-    1.38 -    6.38 pin_arm_a lp 4/0
-    1.87 -    6.87 pin_arm_c lp 3/0 [checker]
-    2.25 -    7.25 pin_arm_b lp 5/0
-    6.38 -   11.38 pin_arm_d lp 4/2 [checker]
-    8.63 -   13.63 pin_arm_c lp 3/2 [checker]
-    8.75 -   13.75 pin_arm_a lp 5/2 [index +1 (plan at slot 1)]
-   11.38 -   16.38 pin_arm_b lp 4/1 [index -1 (plan at slot 2)]
-   13.44 -   18.44 pin_arm_d lp 4/3
-   15.14 -   20.14 pin_arm_c lp 3/1 [checker]
-   15.41 -   20.41 pin_arm_a lp 5/1
-   18.40 -   23.40 pin_arm_b lp 5/3
-   18.44 -   21.44 pin_arm_d swage 4/3
-   22.27 -   27.27 pin_arm_c lp 3/3 [checker]
-   22.29 -   25.29 pin_arm_a swage 4/2
-   23.40 -   26.40 pin_arm_b swage 5/3
-   23.44 -   26.44 pin_arm_d swage 4/0 [checker]
-   27.17 -   30.17 pin_arm_a swage 5/1
-   27.27 -   30.27 pin_arm_c swage 3/3 [checker]
-   27.88 -   30.88 pin_arm_b swage 5/0
-   28.41 -   31.41 pin_arm_d swage 3/1 [checker]
-   32.40 -   35.40 pin_arm_c swage 3/0 [checker]
-   32.47 -   35.47 pin_arm_a swage 4/1
-   32.49 -   35.49 pin_arm_b swage 5/2
-   32.91 -   35.91 pin_arm_d swage 3/2 [checker]

## Stage 2, as set: 73.22 s (4 indexes)

-   13.60 -   18.59 pin_arm_d lp 3/0 [checker]
-   18.59 -   23.59 pin_arm_c lp 3/2 [checker]
-   23.59 -   28.59 pin_arm_b lp 3/3 [index -1 (checker at slot 1)]
-   30.28 -   35.28 pin_arm_b lp 3/1 [index -2 (plan at slot 2)]
-   35.28 -   38.28 pin_arm_a swage 3/2
-   35.28 -   38.28 pin_arm_b swage 3/1 [index -2 (plan at slot 2)]
-   36.16 -   41.16 pin_arm_d lp 5/0 [checker]
-   39.96 -   42.96 pin_arm_b swage 3/3 [index -1 (checker at slot 1)]
-   40.71 -   43.71 pin_arm_a swage 3/0
-   41.16 -   46.16 pin_arm_c lp 5/2 [checker]
-   46.16 -   51.16 pin_arm_a lp 5/3 [index +1 (plan at slot 1)]
-   46.16 -   51.16 pin_arm_d lp 5/1 [checker]
-   52.84 -   57.84 pin_arm_c lp 4/0 [checker]
-   53.05 -   56.05 pin_arm_a swage 5/0
-   53.45 -   56.45 pin_arm_d swage 5/3
-   57.82 -   60.82 pin_arm_a swage 5/1
-   57.84 -   62.84 pin_arm_b lp 4/2
-   62.48 -   65.48 pin_arm_a swage 5/2 [index +1 (plan at slot 1)]
-   62.84 -   67.83 pin_arm_c lp 4/1
-   62.84 -   67.83 pin_arm_d lp 4/3
-   67.83 -   70.83 pin_arm_a swage 4/2
-   67.83 -   70.83 pin_arm_b swage 4/0 [index -1 (plan at slot 2)]
-   67.83 -   70.83 pin_arm_c swage 4/1
-   67.83 -   70.83 pin_arm_d swage 4/3

## Stage 3, free: 29.69 s (3 indexes)

-    2.23 -    7.22 pin_arm_a lp 7/0
-    2.69 -    7.69 pin_arm_d lp 6/0 [checker]
-    7.22 -   12.22 pin_arm_b lp 7/2
-    7.69 -   12.69 pin_arm_c lp 6/2 [checker]
-   12.22 -   17.23 pin_arm_d lp 7/3
-   12.69 -   17.69 pin_arm_a lp 6/1
-   13.88 -   18.88 pin_arm_b lp 7/1
-   14.74 -   19.74 pin_arm_c lp 6/3
-   18.88 -   21.88 pin_arm_b swage 7/1
-   18.88 -   21.88 pin_arm_d swage 7/3
-   19.74 -   22.74 pin_arm_a swage 6/2
-   19.74 -   22.74 pin_arm_c swage 6/3
-   23.76 -   26.76 pin_arm_b swage 7/0
-   23.93 -   26.93 pin_arm_d swage 6/0 [checker]
-   24.26 -   27.26 pin_arm_a swage 7/2 [index +1 (plan at slot 1)]
-   25.03 -   28.03 pin_arm_c swage 6/1

## Stage 3, as set: 53.01 s (3 indexes)

-   14.09 -   19.09 pin_arm_d lp 6/0 [checker]
-   19.09 -   24.09 pin_arm_a lp 6/2
-   24.09 -   29.09 pin_arm_b lp 6/1 [index -1 (plan at slot 2)]
-   24.09 -   29.09 pin_arm_d lp 6/3
-   29.09 -   32.09 pin_arm_a swage 6/0
-   29.09 -   32.09 pin_arm_c swage 6/2 [checker]
-   29.09 -   32.09 pin_arm_d swage 6/3
-   31.63 -   36.63 pin_arm_b lp 7/0
-   34.37 -   37.37 pin_arm_d swage 6/1
-   36.63 -   41.63 pin_arm_c lp 7/2 [checker]
-   41.63 -   46.63 pin_arm_a lp 7/1
-   41.63 -   46.63 pin_arm_d lp 7/3
-   46.63 -   49.63 pin_arm_a swage 7/1
-   46.63 -   49.63 pin_arm_b swage 7/2
-   46.63 -   49.63 pin_arm_c swage 7/0 [checker]
-   46.63 -   49.63 pin_arm_d swage 7/3
