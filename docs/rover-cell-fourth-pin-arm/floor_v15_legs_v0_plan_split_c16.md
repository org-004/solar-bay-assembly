Chain (task 251): V0: the serial chain, lp h0, h2, h3, h1 in turn, swages after lp h1 (247). R5: 888 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_d_50mm.json). pin_arm_d placed as rover_cell_v15_dcb_h13r (its own poses from reach_dcb.json, wait pose and track; every arm's poses within its track there); the plan's split: every step on the arm v44's rows give it, none on pin_arm_d.

# rover_cell_v15_legs, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 78.72 (proven) | 118.62 (proven) | 0; 0 (-; -) | pin_arm_a 58 s process; last step pin_arm_a swage 1/0 | 58.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 79.78 (proven) | 92.73 (proven) | 0; 0 (-; -) | pin_arm_a 58 s process; last step pin_arm_a swage 4/0 | 58.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 13.66, 7: 31.28, 8: 47.65 | 69.56 (proven) | 100.05 (proven) | 0; 0 (-; -) | pin_arm_b 49 s process; last step pin_arm_b swage 8/2 | 49.00 (pin_arm_b) | 24.00 |

Sum free: 228.06 (bound 228.06)

Sum as set: 311.40 (bound 311.40)

Sum process bound: 165.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3
- pin_arm_b: plan: 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: 
- pin_arm_d: 

## Stage 1, free: 78.72 s

-    2.09 -    7.09 pin_arm_a lp 0/0
-    2.25 -    7.25 pin_arm_b lp 2/0
-    8.61 -   13.61 pin_arm_a lp 0/2
-    9.54 -   14.54 pin_arm_b lp 2/2
-   14.94 -   19.94 pin_arm_a lp 1/0
-   16.63 -   21.63 pin_arm_b lp 2/3
-   21.29 -   26.29 pin_arm_a lp 0/3
-   23.76 -   28.76 pin_arm_b lp 2/1
-   27.96 -   32.96 pin_arm_a lp 0/1
-   31.39 -   34.39 pin_arm_b swage 2/2
-   32.96 -   35.96 pin_arm_a swage 0/1
-   36.47 -   39.47 pin_arm_b swage 2/3
-   37.35 -   40.35 pin_arm_a swage 0/2
-   41.09 -   44.09 pin_arm_b swage 2/0
-   41.86 -   44.86 pin_arm_a swage 0/0
-   45.97 -   48.97 pin_arm_b swage 2/1
-   46.52 -   51.52 pin_arm_a lp 1/2
-   53.18 -   58.18 pin_arm_a lp 1/3
-   60.06 -   65.06 pin_arm_a lp 1/1
-   65.06 -   68.06 pin_arm_a swage 1/1
-   65.06 -   68.06 pin_arm_b swage 1/2
-   65.06 -   68.06 pin_arm_c swage 1/3
-   69.38 -   72.38 pin_arm_a swage 0/3
-   73.73 -   76.73 pin_arm_a swage 1/0

## Stage 1, as set: 118.62 s

-   41.55 -   46.55 pin_arm_a lp 0/0
-   48.07 -   53.07 pin_arm_a lp 0/2
-   54.59 -   59.59 pin_arm_a lp 0/3
-   61.26 -   66.26 pin_arm_a lp 0/1
-   63.67 -   68.67 pin_arm_b lp 2/0
-   66.26 -   69.26 pin_arm_a swage 0/1
-   70.65 -   73.65 pin_arm_a swage 0/2
-   70.97 -   75.97 pin_arm_b lp 2/2
-   75.17 -   78.17 pin_arm_a swage 0/0
-   78.06 -   83.06 pin_arm_b lp 2/3
-   79.64 -   84.64 pin_arm_a lp 1/0
-   85.18 -   90.18 pin_arm_b lp 2/1
-   86.42 -   91.42 pin_arm_a lp 1/2
-   92.81 -   95.81 pin_arm_b swage 2/2
-   93.08 -   98.08 pin_arm_a lp 1/3
-   97.90 -  100.90 pin_arm_b swage 2/3
-   99.96 -  104.96 pin_arm_a lp 1/1
-  103.02 -  106.02 pin_arm_b swage 2/1
-  104.96 -  107.96 pin_arm_a swage 1/1
-  104.96 -  107.96 pin_arm_c swage 1/3
-  107.90 -  110.90 pin_arm_b swage 2/0
-  109.28 -  112.28 pin_arm_a swage 0/3
-  113.06 -  116.06 pin_arm_b swage 1/2
-  113.63 -  116.63 pin_arm_a swage 1/0

## Stage 2, free: 79.78 s

-    2.18 -    7.18 pin_arm_b lp 5/0
-    2.36 -    7.36 pin_arm_a lp 3/0
-    9.40 -   14.40 pin_arm_b lp 5/2
-    9.79 -   14.79 pin_arm_a lp 3/2
-   15.85 -   20.85 pin_arm_a lp 4/0
-   16.49 -   21.49 pin_arm_b lp 5/3
-   22.74 -   27.74 pin_arm_a lp 3/3
-   23.54 -   28.54 pin_arm_b lp 5/1
-   28.54 -   31.54 pin_arm_b swage 5/1
-   29.13 -   34.13 pin_arm_a lp 3/1
-   33.42 -   36.42 pin_arm_b swage 5/0
-   34.13 -   37.13 pin_arm_a swage 3/1
-   37.89 -   40.89 pin_arm_b swage 5/3
-   38.79 -   43.79 pin_arm_a lp 4/2
-   42.97 -   45.97 pin_arm_b swage 5/2
-   45.46 -   48.46 pin_arm_a swage 3/0
-   50.03 -   55.03 pin_arm_a lp 4/3
-   57.25 -   60.25 pin_arm_a swage 3/3
-   61.60 -   66.60 pin_arm_a lp 4/1
-   66.60 -   69.60 pin_arm_a swage 4/1
-   66.60 -   69.60 pin_arm_b swage 4/2
-   66.60 -   69.60 pin_arm_c swage 4/3
-   71.37 -   74.37 pin_arm_a swage 3/2
-   75.43 -   78.43 pin_arm_a swage 4/0

## Stage 2, as set: 92.73 s

-   13.60 -   18.59 pin_arm_a lp 3/0
-   21.03 -   26.03 pin_arm_a lp 3/2
-   27.92 -   32.92 pin_arm_a lp 3/3
-   34.31 -   39.31 pin_arm_a lp 3/1
-   36.16 -   41.16 pin_arm_b lp 5/0
-   39.31 -   42.31 pin_arm_a swage 3/1
-   43.39 -   48.39 pin_arm_b lp 5/2
-   43.70 -   46.70 pin_arm_a swage 3/3
-   48.59 -   51.59 pin_arm_a swage 3/2
-   50.48 -   55.48 pin_arm_b lp 5/3
-   52.84 -   57.84 pin_arm_a lp 4/0
-   57.52 -   62.52 pin_arm_b lp 5/1
-   60.06 -   65.06 pin_arm_a lp 4/2
-   65.08 -   68.08 pin_arm_b swage 5/2
-   66.73 -   69.73 pin_arm_a swage 3/0
-   70.31 -   73.31 pin_arm_b swage 5/0
-   71.30 -   76.30 pin_arm_a lp 4/3
-   74.78 -   77.78 pin_arm_b swage 5/3
-   78.60 -   83.60 pin_arm_a lp 4/1
-   79.82 -   82.82 pin_arm_b swage 5/1
-   83.60 -   86.60 pin_arm_a swage 4/1
-   85.15 -   88.15 pin_arm_b swage 4/2
-   85.15 -   88.15 pin_arm_c swage 4/3
-   88.38 -   91.38 pin_arm_a swage 4/0

## Stage 3, free: 69.56 s

-    1.38 -    6.38 pin_arm_a lp 6/0
-    2.18 -    7.18 pin_arm_b lp 7/0
-    8.68 -   13.68 pin_arm_a lp 6/2
-    9.35 -   14.35 pin_arm_b lp 8/0
-   15.47 -   20.47 pin_arm_b lp 7/2
-   15.56 -   20.56 pin_arm_a lp 6/3
-   22.35 -   27.35 pin_arm_b lp 8/2
-   22.86 -   27.86 pin_arm_a lp 6/1
-   27.86 -   30.86 pin_arm_c swage 6/3
-   29.01 -   34.01 pin_arm_b lp 8/3
-   29.74 -   32.74 pin_arm_a swage 6/2
-   33.14 -   36.14 pin_arm_c swage 6/1
-   35.04 -   38.04 pin_arm_a swage 6/0
-   35.64 -   40.64 pin_arm_b lp 7/3
-   42.19 -   47.19 pin_arm_b lp 7/1
-   47.19 -   50.19 pin_arm_a swage 7/0
-   47.19 -   50.19 pin_arm_c swage 7/3
-   48.57 -   53.57 pin_arm_b lp 8/1
-   51.97 -   54.97 pin_arm_a swage 7/1
-   53.57 -   56.57 pin_arm_c swage 8/3
-   55.19 -   58.19 pin_arm_b swage 7/2
-   58.86 -   61.86 pin_arm_c swage 8/1
-   59.31 -   62.31 pin_arm_b swage 8/0
-   64.22 -   67.22 pin_arm_b swage 8/2

## Stage 3, as set: 100.05 s

-   13.66 -   18.66 pin_arm_a lp 6/0
-   20.96 -   25.96 pin_arm_a lp 6/2
-   27.84 -   32.84 pin_arm_a lp 6/3
-   31.28 -   36.28 pin_arm_b lp 7/0
-   35.14 -   40.14 pin_arm_a lp 6/1
-   38.43 -   43.43 pin_arm_b lp 7/2
-   40.14 -   43.14 pin_arm_c swage 6/3
-   45.34 -   50.34 pin_arm_b lp 7/3
-   51.89 -   56.89 pin_arm_b lp 7/1
-   56.89 -   59.89 pin_arm_a swage 7/0
-   56.89 -   59.89 pin_arm_c swage 7/3
-   58.58 -   63.58 pin_arm_b lp 8/0
-   62.19 -   65.19 pin_arm_a swage 6/0
-   62.91 -   65.91 pin_arm_c swage 6/1
-   65.50 -   70.50 pin_arm_b lp 8/2
-   67.48 -   70.48 pin_arm_a swage 6/2
-   72.15 -   77.15 pin_arm_b lp 8/3
-   72.26 -   75.26 pin_arm_a swage 7/1
-   79.06 -   84.06 pin_arm_b lp 8/1
-   84.06 -   87.06 pin_arm_c swage 8/3
-   85.68 -   88.68 pin_arm_b swage 7/2
-   89.35 -   92.35 pin_arm_c swage 8/1
-   89.80 -   92.80 pin_arm_b swage 8/0
-   94.71 -   97.71 pin_arm_b swage 8/2
