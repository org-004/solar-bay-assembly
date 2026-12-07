Chain (task 251): V1: lp h0 then h2 in series, then h3 and h1 in any order and at once; swages after all four lp.

# rover_cell_v15_legs, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); index 0.0 s; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 37.40, bound 28.12, gap 9.27 | 98.66 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_d 26 s process; last step pin_arm_d swage 1/1 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 38.01, bound 28.01, gap 10.00 | 73.22 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_d 26 s process; last step pin_arm_b swage 5/2 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 13.66, 7: 31.28, 8: 47.65 | 38.32, bound 28.49, gap 9.83 | 69.57 (proven) | 4; 4 (-1,+1,+2; -1,+1,+2) | pin_arm_a 27 s process; last step pin_arm_c swage 6/1 | 0.00 (pin_arm_a) | 24.00 |

Sum free: 113.73 (bound 84.63)

Sum as set: 241.44 (bound 241.44)

Sum process bound: 72.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; index +1 (plan at slot 2): 3/0 3/1; index +2 (plan at slot 1): 3/2 3/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3
- pin_arm_d: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 37.40 s (4 indexes)

-    1.87 -    6.87 pin_arm_d lp 0/0 [checker]
-    2.25 -    7.25 pin_arm_b lp 2/0
-    2.69 -    7.69 pin_arm_c lp 1/0 [checker]
-    7.25 -   12.24 pin_arm_a lp 2/2 [index +1 (plan at slot 1)]
-    8.63 -   13.63 pin_arm_d lp 0/2 [checker]
-   12.24 -   17.25 pin_arm_b lp 2/1
-   12.24 -   17.25 pin_arm_c lp 2/3
-   12.83 -   17.83 pin_arm_a lp 1/2
-   15.14 -   20.14 pin_arm_d lp 0/1 [checker]
-   17.25 -   20.25 pin_arm_b swage 2/1
-   17.25 -   20.25 pin_arm_c swage 2/3
-   18.41 -   21.41 pin_arm_a swage 2/2 [index +1 (plan at slot 1)]
-   20.83 -   25.83 pin_arm_b lp 1/1 [index -1 (plan at slot 2)]
-   22.27 -   27.27 pin_arm_d lp 0/3 [checker]
-   22.60 -   27.60 pin_arm_c lp 1/3
-   22.86 -   25.86 pin_arm_a swage 2/0
-   27.27 -   30.27 pin_arm_d swage 0/3 [checker]
-   27.47 -   30.47 pin_arm_a swage 0/0
-   27.60 -   30.60 pin_arm_c swage 1/3
-   27.98 -   30.98 pin_arm_b swage 0/2 [index -1 (plan at slot 1)]
-   31.56 -   34.56 pin_arm_b swage 1/2
-   31.95 -   34.95 pin_arm_a swage 1/0
-   32.15 -   35.15 pin_arm_c swage 0/1 [checker]
-   32.28 -   35.28 pin_arm_d swage 1/1

## Stage 1, as set: 98.66 s (4 indexes)

-   41.55 -   46.55 pin_arm_d lp 0/0 [checker]
-   48.32 -   53.32 pin_arm_d lp 0/2 [checker]
-   53.32 -   58.32 pin_arm_a lp 0/1
-   53.32 -   58.32 pin_arm_c lp 0/3 [checker]
-   58.32 -   61.32 pin_arm_b swage 0/0 [index -2 (plan at slot 2)]
-   63.20 -   66.20 pin_arm_b swage 0/1 [index -2 (plan at slot 2)]
-   63.67 -   68.67 pin_arm_d lp 2/0 [checker]
-   68.35 -   71.35 pin_arm_b swage 0/2 [index -1 (plan at slot 1)]
-   68.67 -   73.67 pin_arm_a lp 2/2 [index +1 (plan at slot 1)]
-   70.18 -   73.18 pin_arm_c swage 0/3 [checker]
-   73.67 -   78.67 pin_arm_b lp 2/1
-   73.67 -   78.67 pin_arm_d lp 2/3
-   78.28 -   83.28 pin_arm_c lp 1/0 [checker]
-   78.67 -   81.67 pin_arm_d swage 2/3
-   78.67 -   81.67 pin_arm_a swage 2/0
-   83.28 -   88.28 pin_arm_b lp 1/2
-   83.45 -   86.45 pin_arm_a swage 2/1
-   88.11 -   91.11 pin_arm_a swage 2/2 [index +1 (plan at slot 1)]
-   88.28 -   93.28 pin_arm_c lp 1/3
-   88.28 -   93.28 pin_arm_d lp 1/1
-   93.28 -   96.28 pin_arm_a swage 1/2
-   93.28 -   96.28 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-   93.28 -   96.28 pin_arm_c swage 1/3
-   93.28 -   96.28 pin_arm_d swage 1/1

## Stage 2, free: 38.01 s (4 indexes)

-    1.87 -    6.87 pin_arm_d lp 3/0 [checker]
-    2.18 -    7.18 pin_arm_b lp 5/0
-    2.69 -    7.69 pin_arm_c lp 4/0 [checker]
-    7.18 -   12.18 pin_arm_a lp 5/2 [index +1 (plan at slot 1)]
-    8.63 -   13.63 pin_arm_d lp 3/2 [checker]
-    9.33 -   14.33 pin_arm_c lp 4/2 [checker]
-   13.84 -   18.84 pin_arm_a lp 5/3 [index +1 (plan at slot 1)]
-   13.84 -   18.84 pin_arm_b lp 5/1
-   15.64 -   20.64 pin_arm_d lp 4/1
-   16.39 -   21.39 pin_arm_c lp 4/3
-   18.84 -   21.84 pin_arm_a swage 5/3 [index +1 (plan at slot 1)]
-   18.84 -   21.84 pin_arm_b swage 5/1
-   22.65 -   27.65 pin_arm_d lp 3/3 [checker]
-   22.73 -   25.73 pin_arm_a swage 4/3
-   23.39 -   28.39 pin_arm_c lp 3/1 [checker]
-   23.72 -   26.72 pin_arm_b swage 4/2
-   28.22 -   31.22 pin_arm_b swage 5/0
-   28.30 -   31.30 pin_arm_a swage 4/0
-   28.39 -   31.39 pin_arm_c swage 3/1 [checker]
-   28.39 -   31.39 pin_arm_d swage 3/3 [checker]
-   32.90 -   35.90 pin_arm_c swage 3/2 [checker]
-   32.90 -   35.90 pin_arm_d swage 3/0 [checker]
-   33.07 -   36.07 pin_arm_a swage 4/1
-   33.44 -   36.44 pin_arm_b swage 5/2

## Stage 2, as set: 73.22 s (4 indexes)

-   13.60 -   18.59 pin_arm_a lp 3/0
-   18.59 -   23.59 pin_arm_c lp 3/2 [checker]
-   23.59 -   28.59 pin_arm_b lp 3/1 [index -2 (plan at slot 2)]
-   23.59 -   28.59 pin_arm_d lp 3/3 [checker]
-   28.59 -   31.59 pin_arm_c swage 3/2 [checker]
-   28.59 -   31.59 pin_arm_d swage 3/3 [checker]
-   30.48 -   33.48 pin_arm_b swage 3/0 [index -2 (plan at slot 2)]
-   33.73 -   36.73 pin_arm_d swage 3/1 [checker]
-   36.16 -   41.16 pin_arm_c lp 5/0 [checker]
-   41.16 -   46.16 pin_arm_a lp 5/2 [index +1 (plan at slot 1)]
-   46.16 -   51.16 pin_arm_c lp 5/1 [checker]
-   46.16 -   51.16 pin_arm_d lp 5/3
-   51.16 -   54.16 pin_arm_b swage 5/1
-   51.16 -   54.16 pin_arm_d swage 5/3
-   52.67 -   55.67 pin_arm_c swage 5/2 [checker]
-   52.84 -   57.84 pin_arm_a lp 4/0
-   57.84 -   62.84 pin_arm_b lp 4/2
-   60.13 -   63.13 pin_arm_a swage 5/0
-   62.84 -   67.83 pin_arm_c lp 4/3
-   62.84 -   67.83 pin_arm_d lp 4/1
-   67.83 -   70.83 pin_arm_a swage 4/2
-   67.83 -   70.83 pin_arm_b swage 4/0 [index -1 (plan at slot 2)]
-   67.83 -   70.83 pin_arm_c swage 4/3
-   67.84 -   70.84 pin_arm_d swage 4/1

## Stage 3, free: 38.32 s (4 indexes)

-    2.23 -    7.22 pin_arm_a lp 8/0 [index +1 (plan at slot 2)]
-    2.69 -    7.69 pin_arm_c lp 6/0 [checker]
-    3.42 -    8.42 pin_arm_d lp 7/0 [checker]
-    7.22 -   12.22 pin_arm_b lp 8/2
-    8.32 -   13.32 pin_arm_a lp 6/2
-   12.22 -   17.23 pin_arm_c lp 8/3
-   12.22 -   17.23 pin_arm_d lp 8/1
-   14.24 -   19.25 pin_arm_b lp 6/1 [index -1 (plan at slot 2)]
-   14.77 -   19.77 pin_arm_a lp 7/2 [index +1 (plan at slot 1)]
-   17.23 -   20.23 pin_arm_c swage 8/3
-   17.23 -   20.23 pin_arm_d swage 8/1
-   20.35 -   23.35 pin_arm_a swage 8/2 [index +2 (plan at slot 1)]
-   21.27 -   26.27 pin_arm_b lp 7/1
-   21.81 -   26.81 pin_arm_d lp 7/3
-   23.38 -   28.38 pin_arm_c lp 6/3
-   24.80 -   27.80 pin_arm_a swage 8/0 [index +1 (plan at slot 2)]
-   26.81 -   29.81 pin_arm_b swage 7/1
-   26.81 -   29.81 pin_arm_d swage 7/3
-   28.38 -   31.38 pin_arm_c swage 6/3
-   28.38 -   31.38 pin_arm_a swage 7/0
-   31.47 -   34.47 pin_arm_b swage 7/2
-   31.86 -   34.87 pin_arm_d swage 6/0 [checker]
-   32.48 -   35.48 pin_arm_a swage 6/2
-   33.66 -   36.66 pin_arm_c swage 6/1

## Stage 3, as set: 69.57 s (4 indexes)

-   13.66 -   18.66 pin_arm_d lp 6/0 [checker]
-   18.66 -   23.66 pin_arm_c lp 6/2 [checker]
-   23.66 -   28.66 pin_arm_b lp 6/1 [index -1 (plan at slot 2)]
-   23.66 -   28.66 pin_arm_d lp 6/3
-   28.66 -   31.66 pin_arm_a swage 6/2
-   31.28 -   36.28 pin_arm_c lp 7/0 [checker]
-   33.54 -   36.54 pin_arm_a swage 6/3
-   36.28 -   41.28 pin_arm_b lp 7/2
-   39.18 -   42.18 pin_arm_a swage 6/0
-   41.28 -   46.28 pin_arm_c lp 7/3
-   41.28 -   46.28 pin_arm_d lp 7/1 [checker]
-   44.06 -   47.06 pin_arm_a swage 6/1
-   47.65 -   52.65 pin_arm_b lp 8/0
-   49.04 -   52.04 pin_arm_a swage 7/2 [index +1 (plan at slot 1)]
-   52.65 -   57.65 pin_arm_a lp 8/2 [index +2 (plan at slot 1)]
-   54.58 -   57.58 pin_arm_b swage 7/3
-   57.65 -   62.65 pin_arm_c lp 8/1
-   57.65 -   62.65 pin_arm_d lp 8/3
-   59.10 -   62.10 pin_arm_a swage 7/0
-   59.13 -   62.13 pin_arm_b swage 7/1
-   62.65 -   65.65 pin_arm_c swage 8/1
-   62.65 -   65.65 pin_arm_d swage 8/3
-   62.68 -   65.68 pin_arm_a swage 8/0 [index +1 (plan at slot 2)]
-   63.70 -   66.70 pin_arm_b swage 8/2
