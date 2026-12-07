Chain (task 251): V0: the serial chain, lp h0, h2, h3, h1 in turn, swages after lp h1 (247). R5: 888 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_d_50mm.json). pin_arm_d placed as rover_cell_v15_dcb_h13r_m8 (its own poses from reach_dcb.json, wait pose and track; every arm's poses within its track there); the plan's split: every step on the arm v44's rows give it, none on pin_arm_d.

# rover_cell_v15_legs_m8, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 78.94 (proven) | 118.83 (proven) | 0; 0 (-; -) | pin_arm_a 58 s process; last step pin_arm_a swage 1/0 | 58.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 79.78 (proven) | 92.73 (proven) | 0; 0 (-; -) | pin_arm_a 58 s process; last step pin_arm_a swage 4/0 | 58.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2) | 6: 14.09, 7: 31.63 | 48.69 (proven) | 67.20 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 6/0 | 32.00 (pin_arm_a) | 16.00 |

Sum free: 207.41 (bound 207.41)

Sum as set: 278.76 (bound 278.76)

Sum process bound: 148.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3
- pin_arm_b: plan: 2/0 2/1 2/2 2/3
- pin_arm_c: 
- pin_arm_d: 

## Stage 1, free: 78.94 s

-    2.09 -    7.09 pin_arm_a lp 0/0
-    2.25 -    7.25 pin_arm_b lp 2/0
-    8.61 -   13.61 pin_arm_a lp 0/2
-    9.54 -   14.54 pin_arm_b lp 2/2
-   14.94 -   19.94 pin_arm_a lp 1/0
-   16.63 -   21.63 pin_arm_b lp 2/3
-   21.29 -   26.29 pin_arm_a lp 0/3
-   23.67 -   28.67 pin_arm_b lp 2/1
-   27.96 -   32.96 pin_arm_a lp 0/1
-   28.67 -   31.67 pin_arm_b swage 2/1
-   32.96 -   35.96 pin_arm_a swage 0/1
-   33.71 -   36.71 pin_arm_b swage 2/3
-   37.35 -   40.35 pin_arm_a swage 0/2
-   38.33 -   41.33 pin_arm_b swage 2/0
-   41.86 -   44.86 pin_arm_a swage 0/0
-   43.62 -   46.62 pin_arm_b swage 2/2
-   46.52 -   51.52 pin_arm_a lp 1/2
-   53.30 -   58.30 pin_arm_a lp 1/3
-   60.28 -   65.28 pin_arm_a lp 1/1
-   65.28 -   68.28 pin_arm_a swage 1/1
-   65.28 -   68.28 pin_arm_b swage 1/2
-   65.28 -   68.28 pin_arm_c swage 1/3
-   69.59 -   72.59 pin_arm_a swage 0/3
-   73.95 -   76.95 pin_arm_a swage 1/0

## Stage 1, as set: 118.83 s

-   41.55 -   46.55 pin_arm_a lp 0/0
-   48.07 -   53.07 pin_arm_a lp 0/2
-   54.59 -   59.59 pin_arm_a lp 0/3
-   61.26 -   66.26 pin_arm_a lp 0/1
-   63.67 -   68.67 pin_arm_b lp 2/0
-   66.26 -   69.26 pin_arm_a swage 0/1
-   70.65 -   73.65 pin_arm_a swage 0/2
-   70.97 -   75.97 pin_arm_b lp 2/2
-   75.17 -   78.17 pin_arm_a swage 0/0
-   78.05 -   83.05 pin_arm_b lp 2/3
-   79.64 -   84.64 pin_arm_a lp 1/0
-   85.09 -   90.09 pin_arm_b lp 2/1
-   86.42 -   91.42 pin_arm_a lp 1/2
-   90.09 -   93.09 pin_arm_b swage 2/1
-   93.20 -   98.20 pin_arm_a lp 1/3
-   95.14 -   98.14 pin_arm_b swage 2/3
-   99.75 -  102.75 pin_arm_b swage 2/0
-  100.17 -  105.17 pin_arm_a lp 1/1
-  105.05 -  108.05 pin_arm_b swage 2/2
-  105.17 -  108.17 pin_arm_a swage 1/1
-  108.04 -  111.04 pin_arm_c swage 1/3
-  109.49 -  112.49 pin_arm_a swage 0/3
-  110.61 -  113.61 pin_arm_b swage 1/2
-  113.84 -  116.84 pin_arm_a swage 1/0

## Stage 2, free: 79.78 s

-    2.25 -    7.25 pin_arm_b lp 5/0
-    2.36 -    7.36 pin_arm_a lp 3/0
-    8.87 -   13.87 pin_arm_b lp 5/2
-    9.79 -   14.79 pin_arm_a lp 3/2
-   15.70 -   20.70 pin_arm_b lp 5/3
-   15.85 -   20.85 pin_arm_a lp 4/0
-   22.39 -   27.39 pin_arm_b lp 5/1
-   22.74 -   27.74 pin_arm_a lp 3/3
-   29.07 -   32.07 pin_arm_b swage 5/3
-   29.13 -   34.13 pin_arm_a lp 3/1
-   33.90 -   36.90 pin_arm_b swage 5/2
-   34.13 -   37.13 pin_arm_a swage 3/1
-   38.79 -   43.79 pin_arm_a lp 4/2
-   39.02 -   42.02 pin_arm_b swage 5/1
-   43.90 -   46.90 pin_arm_b swage 5/0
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
-   42.78 -   47.78 pin_arm_b lp 5/2
-   43.70 -   46.70 pin_arm_a swage 3/3
-   48.59 -   51.59 pin_arm_a swage 3/2
-   49.62 -   54.62 pin_arm_b lp 5/3
-   52.84 -   57.84 pin_arm_a lp 4/0
-   56.30 -   61.30 pin_arm_b lp 5/1
-   60.06 -   65.06 pin_arm_a lp 4/2
-   61.30 -   64.30 pin_arm_b swage 5/1
-   65.99 -   68.99 pin_arm_b swage 5/3
-   66.73 -   69.73 pin_arm_a swage 3/0
-   70.46 -   73.46 pin_arm_b swage 5/0
-   71.30 -   76.30 pin_arm_a lp 4/3
-   75.08 -   78.08 pin_arm_b swage 5/2
-   78.60 -   83.60 pin_arm_a lp 4/1
-   83.60 -   86.60 pin_arm_a swage 4/1
-   83.60 -   86.60 pin_arm_b swage 4/2
-   83.60 -   86.60 pin_arm_c swage 4/3
-   88.38 -   91.38 pin_arm_a swage 4/0

## Stage 3, free: 48.69 s

-    1.38 -    6.38 pin_arm_a lp 6/0
-    2.18 -    7.18 pin_arm_b lp 7/0
-    8.61 -   13.61 pin_arm_a lp 6/2
-    9.32 -   14.32 pin_arm_b lp 7/2
-   15.49 -   20.49 pin_arm_a lp 6/3
-   16.23 -   21.23 pin_arm_b lp 7/3
-   22.78 -   27.78 pin_arm_b lp 7/1
-   22.79 -   27.79 pin_arm_a lp 6/1
-   27.79 -   30.79 pin_arm_c swage 6/1
-   29.44 -   32.44 pin_arm_b swage 7/2
-   29.67 -   32.67 pin_arm_a swage 6/2
-   33.07 -   36.07 pin_arm_c swage 6/3
-   34.00 -   37.00 pin_arm_a swage 7/0
-   38.42 -   41.42 pin_arm_c swage 7/3
-   38.78 -   41.78 pin_arm_a swage 7/1
-   44.34 -   47.34 pin_arm_a swage 6/0

## Stage 3, as set: 67.20 s

-   14.09 -   19.09 pin_arm_a lp 6/0
-   21.31 -   26.31 pin_arm_a lp 6/2
-   28.20 -   33.20 pin_arm_a lp 6/3
-   31.63 -   36.63 pin_arm_b lp 7/0
-   35.49 -   40.49 pin_arm_a lp 6/1
-   38.77 -   43.77 pin_arm_b lp 7/2
-   40.49 -   43.49 pin_arm_c swage 6/1
-   42.27 -   45.27 pin_arm_a swage 6/0
-   45.68 -   50.68 pin_arm_b lp 7/3
-   45.78 -   48.78 pin_arm_c swage 6/3
-   47.50 -   50.50 pin_arm_a swage 6/2
-   52.23 -   57.23 pin_arm_b lp 7/1
-   57.23 -   60.23 pin_arm_a swage 7/1
-   57.23 -   60.23 pin_arm_c swage 7/3
-   60.23 -   63.23 pin_arm_b swage 7/2
-   62.01 -   65.01 pin_arm_a swage 7/0
