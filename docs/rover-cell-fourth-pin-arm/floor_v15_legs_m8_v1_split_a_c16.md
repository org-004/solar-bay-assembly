Chain (task 251): V1: lp h0 then h2 in series, then h3 and h1 in any order and at once; swages after all four lp. R5: 888 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_d_50mm.json). pin_arm_d placed as rover_cell_v15_dcb_h13r_m8 (its own poses from reach_dcb.json, wait pose and track; every arm's poses within its track there); V1 alone split between pin_arm_a and pin_arm_d: every step on the plan's arm, lp h1 and h3 of pin_arm_a's modules also on pin_arm_d.

# rover_cell_v15_legs_m8, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 60.22 (proven) | 114.97 (proven) | 0; 0 (-; -) | pin_arm_a 43 s process; last step pin_arm_a swage 0/0 | 43.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 62.26 (proven) | 84.98 (proven) | 0; 0 (-; -) | pin_arm_a 43 s process; last step pin_arm_a swage 4/0 | 43.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2) | 6: 14.09, 7: 31.63 | 41.96 (proven) | 66.95 (proven) | 0; 0 (-; -) | pin_arm_a 27 s process; last step pin_arm_a swage 6/0 | 23.00 (pin_arm_b) | 16.00 |

Sum free: 164.44 (bound 164.44)

Sum as set: 266.90 (bound 266.90)

Sum process bound: 109.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3
- pin_arm_b: plan: 2/0 2/1 2/2 2/3
- pin_arm_c: 
- pin_arm_d: placed: 0/3 1/1 1/3

## Stage 1, free: 60.22 s

-    2.02 -    7.02 pin_arm_a lp 1/0
-    2.25 -    7.25 pin_arm_b lp 2/0
-    8.80 -   13.80 pin_arm_a lp 1/2
-    9.54 -   14.54 pin_arm_b lp 2/2
-   15.46 -   20.46 pin_arm_a lp 0/0
-   17.11 -   22.11 pin_arm_b lp 2/1
-   20.16 -   25.16 pin_arm_d lp 1/1 [placed]
-   21.98 -   26.98 pin_arm_a lp 0/2
-   24.15 -   29.15 pin_arm_b lp 2/3
-   27.44 -   32.44 pin_arm_d lp 0/3 [placed]
-   28.37 -   33.37 pin_arm_a lp 0/1
-   31.19 -   34.19 pin_arm_b swage 2/1
-   33.37 -   36.37 pin_arm_a swage 0/1
-   35.45 -   40.45 pin_arm_d lp 1/3 [placed]
-   35.96 -   38.96 pin_arm_b swage 2/0
-   37.76 -   40.76 pin_arm_a swage 0/2
-   41.26 -   44.26 pin_arm_b swage 2/2
-   42.09 -   45.09 pin_arm_a swage 1/0
-   46.34 -   49.34 pin_arm_b swage 2/3
-   46.44 -   49.44 pin_arm_a swage 0/3
-   50.76 -   53.76 pin_arm_a swage 1/1
-   50.80 -   53.80 pin_arm_c swage 1/3
-   51.55 -   54.55 pin_arm_b swage 1/2
-   55.16 -   58.16 pin_arm_a swage 0/0

## Stage 1, as set: 114.97 s

-   41.55 -   46.55 pin_arm_a lp 0/0
-   48.07 -   53.07 pin_arm_a lp 0/2
-   53.07 -   58.07 pin_arm_d lp 0/3 [placed]
-   54.46 -   59.46 pin_arm_a lp 0/1
-   61.12 -   64.12 pin_arm_a swage 0/3
-   63.67 -   68.67 pin_arm_b lp 2/0
-   65.65 -   68.65 pin_arm_a swage 0/2
-   70.17 -   73.17 pin_arm_a swage 0/0
-   70.97 -   75.97 pin_arm_b lp 2/2
-   78.05 -   83.05 pin_arm_b lp 2/3
-   78.28 -   83.28 pin_arm_a lp 1/0
-   85.06 -   90.06 pin_arm_a lp 1/2
-   85.09 -   90.09 pin_arm_b lp 2/1
-   90.06 -   95.06 pin_arm_d lp 1/1 [placed]
-   90.09 -   93.09 pin_arm_b swage 2/1
-   92.04 -   95.04 pin_arm_a swage 0/1
-   94.87 -   97.87 pin_arm_b swage 2/0
-   97.34 -  102.34 pin_arm_a lp 1/3
-   99.49 -  102.49 pin_arm_b swage 2/3
-  102.34 -  105.34 pin_arm_c swage 1/3
-  104.48 -  107.48 pin_arm_a swage 1/0
-  104.70 -  107.70 pin_arm_b swage 1/2
-  109.00 -  112.00 pin_arm_a swage 1/1
-  110.26 -  113.26 pin_arm_b swage 2/2

## Stage 2, free: 62.26 s

-    1.38 -    6.38 pin_arm_a lp 4/0
-    2.25 -    7.25 pin_arm_b lp 5/0
-    8.82 -   13.82 pin_arm_a lp 3/0
-    8.87 -   13.87 pin_arm_b lp 5/2
-   15.49 -   20.49 pin_arm_a lp 4/2
-   15.99 -   20.99 pin_arm_b lp 5/1
-   22.68 -   27.68 pin_arm_b lp 5/3
-   22.72 -   27.72 pin_arm_a lp 3/2
-   27.72 -   32.72 pin_arm_d lp 3/3 [placed]
-   29.36 -   32.36 pin_arm_b swage 5/1
-   29.70 -   34.70 pin_arm_a lp 3/1
-   34.24 -   37.24 pin_arm_b swage 5/0
-   34.70 -   37.70 pin_arm_a swage 3/1
-   35.00 -   40.00 pin_arm_d lp 4/1 [placed]
-   38.86 -   41.86 pin_arm_b swage 5/2
-   39.67 -   42.67 pin_arm_a swage 3/0
-   42.35 -   47.35 pin_arm_d lp 4/3 [placed]
-   43.69 -   46.69 pin_arm_b swage 5/3
-   44.73 -   47.73 pin_arm_a swage 3/3
-   48.42 -   51.42 pin_arm_b swage 4/2
-   49.08 -   52.08 pin_arm_a swage 4/1
-   53.14 -   56.14 pin_arm_c swage 4/3
-   53.86 -   56.86 pin_arm_a swage 3/2
-   57.91 -   60.91 pin_arm_a swage 4/0

## Stage 2, as set: 84.98 s

-   13.60 -   18.59 pin_arm_a lp 3/0
-   21.03 -   26.03 pin_arm_a lp 3/2
-   26.03 -   31.03 pin_arm_d lp 3/3 [placed]
-   28.01 -   33.01 pin_arm_a lp 3/1
-   34.40 -   37.40 pin_arm_a swage 3/3
-   36.16 -   41.16 pin_arm_b lp 5/0
-   39.29 -   42.29 pin_arm_a swage 3/2
-   42.78 -   47.78 pin_arm_b lp 5/2
-   44.72 -   47.72 pin_arm_a swage 3/0
-   49.62 -   54.62 pin_arm_b lp 5/3
-   49.70 -   52.70 pin_arm_a swage 3/1
-   54.68 -   59.68 pin_arm_a lp 4/0
-   56.30 -   61.30 pin_arm_b lp 5/1
-   61.30 -   64.30 pin_arm_b swage 5/1
-   61.91 -   66.91 pin_arm_a lp 4/2
-   65.99 -   68.99 pin_arm_b swage 5/3
-   68.79 -   73.79 pin_arm_a lp 4/1
-   68.79 -   73.79 pin_arm_d lp 4/3 [placed]
-   70.46 -   73.46 pin_arm_b swage 5/0
-   73.79 -   76.79 pin_arm_a swage 4/1
-   75.05 -   78.05 pin_arm_b swage 4/2
-   77.42 -   80.42 pin_arm_c swage 4/3
-   78.57 -   81.57 pin_arm_a swage 4/0
-   79.95 -   82.95 pin_arm_b swage 5/2

## Stage 3, free: 41.96 s

-    1.38 -    6.38 pin_arm_a lp 6/0
-    2.18 -    7.18 pin_arm_b lp 7/0
-    8.61 -   13.61 pin_arm_a lp 6/2
-    9.32 -   14.32 pin_arm_b lp 7/2
-   15.49 -   20.49 pin_arm_a lp 6/3
-   15.98 -   20.98 pin_arm_b lp 7/1
-   17.37 -   22.37 pin_arm_d lp 6/1 [placed]
-   22.37 -   25.37 pin_arm_a swage 6/2
-   22.37 -   25.37 pin_arm_c swage 6/3
-   22.53 -   27.53 pin_arm_b lp 7/3
-   27.53 -   30.53 pin_arm_a swage 7/1
-   27.73 -   30.73 pin_arm_c swage 7/3
-   30.53 -   33.53 pin_arm_b swage 7/2
-   32.31 -   35.31 pin_arm_a swage 7/0
-   33.75 -   36.75 pin_arm_c swage 6/1
-   37.61 -   40.61 pin_arm_a swage 6/0

## Stage 3, as set: 66.95 s

-   14.09 -   19.09 pin_arm_a lp 6/0
-   21.31 -   26.31 pin_arm_a lp 6/2
-   28.20 -   33.20 pin_arm_a lp 6/1
-   28.20 -   33.20 pin_arm_d lp 6/3 [placed]
-   31.63 -   36.63 pin_arm_b lp 7/0
-   33.20 -   36.20 pin_arm_c swage 6/3
-   34.98 -   37.98 pin_arm_a swage 6/0
-   38.48 -   41.48 pin_arm_c swage 6/1
-   38.77 -   43.77 pin_arm_b lp 7/2
-   40.20 -   43.20 pin_arm_a swage 6/2
-   45.43 -   50.43 pin_arm_b lp 7/1
-   51.98 -   56.98 pin_arm_b lp 7/3
-   56.98 -   59.98 pin_arm_a swage 7/1
-   56.98 -   59.98 pin_arm_c swage 7/3
-   59.98 -   62.98 pin_arm_b swage 7/2
-   61.76 -   64.76 pin_arm_a swage 7/0
