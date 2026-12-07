Chain (task 251): V1: lp h0 then h2 in series, then h3 and h1 in any order and at once; swages after all four lp. R5: 888 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_d_50mm.json). pin_arm_d placed as rover_cell_v15_dcb_h13r (its own poses from reach_dcb.json, wait pose and track; every arm's poses within its track there); V1 alone split between pin_arm_a and pin_arm_d: every step on the plan's arm, lp h1 and h3 of pin_arm_a's modules also on pin_arm_d.

# rover_cell_v15_legs, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 60.22 (proven) | 115.17 (proven) | 0; 0 (-; -) | pin_arm_a 43 s process; last step pin_arm_a swage 0/0 | 43.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 62.26 (proven) | 86.10 (proven) | 0; 0 (-; -) | pin_arm_a 43 s process; last step pin_arm_a swage 3/2 | 43.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 13.66, 7: 31.28, 8: 47.65 | 69.56 (proven) | 99.56 (proven) | 0; 0 (-; -) | pin_arm_b 49 s process; last step pin_arm_b swage 8/2 | 49.00 (pin_arm_b) | 24.00 |

Sum free: 192.04 (bound 192.04)

Sum as set: 300.83 (bound 300.83)

Sum process bound: 135.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3
- pin_arm_b: plan: 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: 
- pin_arm_d: placed: 0/3 1/1 1/3

## Stage 1, free: 60.22 s

-    2.02 -    7.02 pin_arm_a lp 1/0
-    2.25 -    7.25 pin_arm_b lp 2/0
-    8.80 -   13.80 pin_arm_a lp 1/2
-    9.54 -   14.54 pin_arm_b lp 2/2
-   15.46 -   20.46 pin_arm_a lp 0/0
-   17.18 -   22.18 pin_arm_b lp 2/1
-   18.96 -   23.96 pin_arm_d lp 1/3 [placed]
-   21.98 -   26.98 pin_arm_a lp 0/2
-   24.30 -   29.30 pin_arm_b lp 2/3
-   26.98 -   31.98 pin_arm_d lp 0/3 [placed]
-   28.37 -   33.37 pin_arm_a lp 0/1
-   31.43 -   34.43 pin_arm_b swage 2/1
-   33.37 -   36.37 pin_arm_a swage 0/1
-   35.38 -   40.38 pin_arm_d lp 1/1 [placed]
-   36.55 -   39.55 pin_arm_b swage 2/3
-   37.76 -   40.76 pin_arm_a swage 0/2
-   41.17 -   44.17 pin_arm_b swage 2/0
-   42.09 -   45.09 pin_arm_a swage 1/0
-   44.75 -   47.75 pin_arm_c swage 1/3
-   46.44 -   49.44 pin_arm_a swage 0/3
-   46.47 -   49.47 pin_arm_b swage 2/2
-   50.76 -   53.76 pin_arm_a swage 1/1
-   52.03 -   55.03 pin_arm_b swage 1/2
-   55.16 -   58.16 pin_arm_a swage 0/0

## Stage 1, as set: 115.17 s

-   41.55 -   46.55 pin_arm_a lp 0/0
-   48.07 -   53.07 pin_arm_a lp 0/2
-   53.07 -   58.07 pin_arm_d lp 0/3 [placed]
-   54.46 -   59.46 pin_arm_a lp 0/1
-   59.46 -   62.46 pin_arm_a swage 0/1
-   63.67 -   68.67 pin_arm_b lp 2/0
-   64.12 -   67.12 pin_arm_a swage 0/3
-   68.54 -   71.54 pin_arm_a swage 0/0
-   70.97 -   75.97 pin_arm_b lp 2/2
-   78.06 -   83.06 pin_arm_b lp 2/3
-   78.28 -   83.28 pin_arm_a lp 1/0
-   85.06 -   90.06 pin_arm_a lp 1/2
-   85.18 -   90.18 pin_arm_b lp 2/1
-   90.18 -   93.18 pin_arm_b swage 2/1
-   91.72 -   96.72 pin_arm_a lp 1/3
-   95.06 -   98.06 pin_arm_b swage 2/0
-   98.87 -  101.87 pin_arm_a swage 0/2
-   99.68 -  102.68 pin_arm_b swage 2/3
-   99.89 -  104.89 pin_arm_d lp 1/1 [placed]
-  104.89 -  107.89 pin_arm_a swage 1/1
-  104.89 -  107.89 pin_arm_b swage 1/2
-  104.89 -  107.89 pin_arm_c swage 1/3
-  109.41 -  112.41 pin_arm_a swage 1/0
-  110.45 -  113.45 pin_arm_b swage 2/2

## Stage 2, free: 62.26 s

-    1.38 -    6.38 pin_arm_a lp 4/0
-    2.18 -    7.18 pin_arm_b lp 5/0
-    8.61 -   13.61 pin_arm_a lp 4/2
-    9.40 -   14.40 pin_arm_b lp 5/2
-   15.28 -   20.28 pin_arm_a lp 3/0
-   16.97 -   21.97 pin_arm_b lp 5/1
-   22.38 -   27.38 pin_arm_d lp 4/1 [placed]
-   22.72 -   27.72 pin_arm_a lp 3/2
-   24.02 -   29.02 pin_arm_b lp 5/3
-   29.66 -   34.66 pin_arm_d lp 3/3 [placed]
-   29.70 -   34.70 pin_arm_a lp 3/1
-   34.70 -   37.70 pin_arm_a swage 3/1
-   35.94 -   38.94 pin_arm_b swage 5/0
-   37.67 -   42.67 pin_arm_d lp 4/3 [placed]
-   39.67 -   42.67 pin_arm_a swage 3/0
-   40.41 -   43.41 pin_arm_b swage 5/3
-   44.73 -   47.73 pin_arm_a swage 3/3
-   45.10 -   48.10 pin_arm_b swage 4/2
-   47.54 -   50.54 pin_arm_c swage 4/3
-   49.08 -   52.08 pin_arm_a swage 4/1
-   49.87 -   52.87 pin_arm_b swage 5/1
-   53.86 -   56.86 pin_arm_a swage 4/0
-   55.43 -   58.43 pin_arm_b swage 5/2
-   57.91 -   60.91 pin_arm_a swage 3/2

## Stage 2, as set: 86.10 s

-   13.60 -   18.59 pin_arm_a lp 3/0
-   21.03 -   26.03 pin_arm_a lp 3/2
-   26.03 -   31.03 pin_arm_d lp 3/3 [placed]
-   28.01 -   33.01 pin_arm_a lp 3/1
-   34.99 -   37.99 pin_arm_a swage 3/0
-   36.16 -   41.16 pin_arm_b lp 5/0
-   39.97 -   42.97 pin_arm_a swage 3/1
-   43.39 -   48.39 pin_arm_b lp 5/2
-   44.36 -   47.36 pin_arm_a swage 3/3
-   50.48 -   55.48 pin_arm_b lp 5/3
-   52.84 -   57.84 pin_arm_a lp 4/0
-   57.52 -   62.52 pin_arm_b lp 5/1
-   60.06 -   65.06 pin_arm_a lp 4/2
-   62.52 -   65.52 pin_arm_b swage 5/1
-   66.94 -   71.94 pin_arm_a lp 4/1
-   66.94 -   71.94 pin_arm_d lp 4/3 [placed]
-   67.40 -   70.40 pin_arm_b swage 5/0
-   71.94 -   74.94 pin_arm_a swage 4/1
-   71.94 -   74.94 pin_arm_b swage 4/2
-   71.94 -   74.94 pin_arm_c swage 4/3
-   76.63 -   79.63 pin_arm_b swage 5/3
-   76.72 -   79.72 pin_arm_a swage 3/2
-   80.78 -   83.78 pin_arm_a swage 4/0
-   81.72 -   84.72 pin_arm_b swage 5/2

## Stage 3, free: 69.56 s

-    1.38 -    6.38 pin_arm_a lp 6/0
-    2.18 -    7.18 pin_arm_b lp 7/0
-    9.35 -   14.35 pin_arm_b lp 8/0
-   12.83 -   17.83 pin_arm_a lp 6/2
-   15.47 -   20.47 pin_arm_b lp 7/2
-   17.83 -   22.83 pin_arm_d lp 6/1 [placed]
-   22.35 -   27.35 pin_arm_b lp 8/2
-   25.18 -   30.18 pin_arm_d lp 6/3 [placed]
-   29.01 -   34.01 pin_arm_b lp 8/3
-   30.18 -   33.18 pin_arm_c swage 6/1
-   35.47 -   38.47 pin_arm_c swage 6/3
-   35.64 -   40.64 pin_arm_b lp 7/3
-   42.19 -   47.19 pin_arm_b lp 7/1
-   47.19 -   50.19 pin_arm_a swage 7/1
-   47.19 -   50.19 pin_arm_c swage 7/3
-   48.57 -   53.57 pin_arm_b lp 8/1
-   51.97 -   54.97 pin_arm_a swage 7/0
-   53.57 -   56.57 pin_arm_c swage 8/1
-   55.19 -   58.19 pin_arm_b swage 7/2
-   57.26 -   60.26 pin_arm_a swage 6/0
-   58.86 -   61.86 pin_arm_c swage 8/3
-   59.31 -   62.31 pin_arm_b swage 8/0
-   62.56 -   65.56 pin_arm_a swage 6/2
-   64.22 -   67.22 pin_arm_b swage 8/2

## Stage 3, as set: 99.56 s

-   13.66 -   18.66 pin_arm_a lp 6/0
-   20.96 -   25.96 pin_arm_a lp 6/2
-   27.84 -   32.84 pin_arm_a lp 6/3
-   29.72 -   34.72 pin_arm_d lp 6/1 [placed]
-   31.28 -   36.28 pin_arm_b lp 7/0
-   34.72 -   37.72 pin_arm_a swage 6/2
-   34.72 -   37.72 pin_arm_c swage 6/1
-   38.43 -   43.43 pin_arm_b lp 7/2
-   40.01 -   43.01 pin_arm_c swage 6/3
-   40.02 -   43.02 pin_arm_a swage 6/0
-   45.09 -   50.09 pin_arm_b lp 7/1
-   51.78 -   56.78 pin_arm_b lp 8/0
-   58.69 -   63.69 pin_arm_b lp 8/2
-   65.35 -   70.35 pin_arm_b lp 8/3
-   71.98 -   76.98 pin_arm_b lp 7/3
-   76.98 -   79.98 pin_arm_a swage 7/0
-   78.57 -   83.57 pin_arm_b lp 8/1
-   81.75 -   84.75 pin_arm_a swage 7/1
-   83.57 -   86.57 pin_arm_c swage 8/3
-   85.19 -   88.19 pin_arm_b swage 7/2
-   88.85 -   91.85 pin_arm_c swage 8/1
-   89.31 -   92.31 pin_arm_b swage 8/0
-   93.44 -   96.44 pin_arm_c swage 7/3
-   94.21 -   97.21 pin_arm_b swage 8/2
