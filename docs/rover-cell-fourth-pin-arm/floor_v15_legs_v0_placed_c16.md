Chain (task 251): V0: the serial chain, lp h0, h2, h3, h1 in turn, swages after lp h1 (247). R5: 888 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_d_50mm.json). pin_arm_d placed as rover_cell_v15_dcb_h13r (its own poses from reach_dcb.json, wait pose and track; every arm's poses within its track there).

# rover_cell_v15_legs, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 41.01, bound 31.97, gap 9.04 | 103.76 (proven) | 0; 0 (-; -) | pin_arm_a 29 s process; last step pin_arm_d swage 2/3 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 39.77, bound 32.06, gap 7.70 | 78.05 (proven) | 0; 0 (-; -) | pin_arm_a 29 s process; last step pin_arm_b swage 5/2 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 13.66, 7: 31.28, 8: 47.65 | 41.66, bound 34.03, gap 7.63 | 77.45 (proven) | 0; 0 (-; -) | pin_arm_a 29 s process; last step pin_arm_d swage 8/3 | 8.00 (pin_arm_b) | 24.00 |

Sum free: 122.44 (bound 98.07)

Sum as set: 259.26 (bound 259.26)

Sum process bound: 72.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0; plan: 1/1 1/3 2/3 3/1 3/3
- pin_arm_d: placed: 0/3 1/1 1/3 2/1 2/3 3/1 3/3

## Stage 1, free: 41.01 s

-    1.87 -    6.87 pin_arm_c lp 0/0 [checker]
-    2.02 -    7.02 pin_arm_a lp 1/0
-    2.25 -    7.25 pin_arm_b lp 2/0
-    8.35 -   13.35 pin_arm_a lp 0/2
-    9.40 -   14.40 pin_arm_b lp 1/2
-   10.29 -   15.29 pin_arm_c lp 2/2 [checker]
-   14.40 -   19.41 pin_arm_d lp 1/3 [placed]
-   14.88 -   19.88 pin_arm_a lp 0/3
-   16.62 -   21.62 pin_arm_b lp 2/3
-   19.41 -   24.41 pin_arm_c lp 1/1
-   21.54 -   26.54 pin_arm_a lp 0/1
-   21.62 -   26.62 pin_arm_d lp 2/1 [placed]
-   24.41 -   27.41 pin_arm_b swage 1/2
-   26.54 -   29.54 pin_arm_a swage 0/1
-   26.54 -   29.54 pin_arm_c swage 0/3 [checker]
-   26.62 -   29.62 pin_arm_d swage 2/1 [placed]
-   29.56 -   32.56 pin_arm_b swage 2/0
-   30.97 -   33.97 pin_arm_d swage 1/3 [placed]
-   31.05 -   34.05 pin_arm_c swage 0/0 [checker]
-   31.06 -   34.06 pin_arm_a swage 1/0
-   34.85 -   37.85 pin_arm_b swage 2/2
-   35.58 -   38.58 pin_arm_a swage 1/1
-   35.81 -   38.81 pin_arm_c swage 0/2 [checker]
-   36.10 -   39.10 pin_arm_d swage 2/3 [placed]

## Stage 1, as set: 103.76 s

-   41.55 -   46.55 pin_arm_c lp 0/0 [checker]
-   46.55 -   51.55 pin_arm_a lp 0/2
-   51.55 -   56.55 pin_arm_d lp 0/3 [placed]
-   56.55 -   61.55 pin_arm_c lp 0/1 [checker]
-   61.55 -   64.55 pin_arm_c swage 0/1 [checker]
-   63.67 -   68.67 pin_arm_a lp 2/0
-   66.06 -   69.06 pin_arm_c swage 0/2 [checker]
-   68.67 -   73.67 pin_arm_b lp 2/2
-   69.06 -   72.06 pin_arm_d swage 0/3 [placed]
-   70.82 -   73.82 pin_arm_c swage 0/0 [checker]
-   74.54 -   79.54 pin_arm_d lp 2/3 [placed]
-   78.28 -   83.28 pin_arm_c lp 1/0 [checker]
-   79.54 -   84.54 pin_arm_b lp 2/1
-   83.28 -   88.28 pin_arm_a lp 1/2
-   86.03 -   89.03 pin_arm_c swage 2/1 [checker]
-   86.66 -   89.66 pin_arm_b swage 2/3
-   88.28 -   93.28 pin_arm_d lp 1/3 [placed]
-   89.73 -   92.73 pin_arm_a swage 2/0
-   91.75 -   94.75 pin_arm_b swage 2/2
-   93.28 -   98.28 pin_arm_c lp 1/1
-   98.28 -  101.28 pin_arm_a swage 1/0
-   98.28 -  101.28 pin_arm_b swage 1/2
-   98.28 -  101.28 pin_arm_c swage 1/1
-   98.28 -  101.28 pin_arm_d swage 1/3 [placed]

## Stage 2, free: 39.77 s

-    1.38 -    6.38 pin_arm_a lp 4/0
-    1.87 -    6.87 pin_arm_c lp 3/0 [checker]
-    2.18 -    7.18 pin_arm_b lp 5/0
-    7.44 -   12.44 pin_arm_a lp 3/2
-    8.68 -   13.68 pin_arm_b lp 4/2
-   10.29 -   15.29 pin_arm_c lp 5/2 [checker]
-   13.68 -   18.68 pin_arm_d lp 4/3 [placed]
-   14.33 -   19.33 pin_arm_a lp 3/3
-   15.37 -   20.37 pin_arm_b lp 5/3
-   19.33 -   24.33 pin_arm_c lp 3/1 [checker]
-   20.37 -   25.37 pin_arm_d lp 5/1 [placed]
-   20.67 -   25.67 pin_arm_a lp 4/1
-   24.33 -   27.33 pin_arm_c swage 3/1 [checker]
-   25.37 -   28.37 pin_arm_b swage 5/0
-   25.37 -   28.37 pin_arm_d swage 5/1 [placed]
-   25.67 -   28.67 pin_arm_a swage 4/1
-   29.30 -   32.30 pin_arm_c swage 3/0 [checker]
-   29.73 -   32.73 pin_arm_d swage 4/3 [placed]
-   29.87 -   32.87 pin_arm_b swage 4/2
-   30.45 -   33.45 pin_arm_a swage 3/2
-   33.80 -   36.80 pin_arm_c swage 3/3 [checker]
-   34.51 -   37.51 pin_arm_a swage 4/0
-   34.86 -   37.86 pin_arm_d swage 5/3 [placed]
-   35.16 -   38.16 pin_arm_b swage 5/2

## Stage 2, as set: 78.05 s

-   13.60 -   18.59 pin_arm_c lp 3/0 [checker]
-   18.59 -   23.59 pin_arm_a lp 3/2
-   23.59 -   28.59 pin_arm_d lp 3/3 [placed]
-   28.59 -   33.59 pin_arm_a lp 3/1
-   33.59 -   36.59 pin_arm_c swage 3/0 [checker]
-   36.16 -   41.16 pin_arm_a lp 5/0
-   38.36 -   41.36 pin_arm_c swage 3/2 [checker]
-   41.16 -   46.16 pin_arm_b lp 5/2
-   41.36 -   44.36 pin_arm_d swage 3/3 [placed]
-   46.16 -   51.16 pin_arm_c lp 5/3
-   51.16 -   56.16 pin_arm_d lp 5/1 [placed]
-   52.84 -   57.84 pin_arm_a lp 4/0
-   56.16 -   59.16 pin_arm_b swage 5/3
-   56.16 -   59.16 pin_arm_d swage 5/1 [placed]
-   57.84 -   62.84 pin_arm_c lp 4/2 [checker]
-   59.81 -   62.81 pin_arm_a swage 3/1
-   61.25 -   64.25 pin_arm_b swage 5/2
-   62.84 -   67.83 pin_arm_d lp 4/3 [placed]
-   66.47 -   69.47 pin_arm_b swage 5/0
-   67.83 -   72.83 pin_arm_c lp 4/1
-   72.83 -   75.83 pin_arm_a swage 4/0
-   72.83 -   75.83 pin_arm_b swage 4/2
-   72.83 -   75.83 pin_arm_c swage 4/1
-   72.83 -   75.83 pin_arm_d swage 4/3 [placed]

## Stage 3, free: 41.66 s

-    2.23 -    7.22 pin_arm_a lp 7/0
-    2.69 -    7.69 pin_arm_c lp 6/0 [checker]
-    2.73 -    7.73 pin_arm_b lp 8/0
-    8.32 -   13.32 pin_arm_a lp 6/2
-    9.64 -   14.64 pin_arm_b lp 8/2
-   10.31 -   15.31 pin_arm_c lp 7/2 [checker]
-   14.64 -   19.64 pin_arm_d lp 8/3 [placed]
-   15.20 -   20.20 pin_arm_a lp 6/3
-   16.21 -   21.21 pin_arm_b lp 7/3
-   19.64 -   24.64 pin_arm_c lp 8/1
-   21.99 -   26.99 pin_arm_d lp 7/1 [placed]
-   22.50 -   27.50 pin_arm_a lp 6/1
-   24.64 -   27.64 pin_arm_b swage 8/2
-   24.64 -   27.64 pin_arm_c swage 8/1
-   26.99 -   29.99 pin_arm_d swage 7/1 [placed]
-   27.50 -   30.50 pin_arm_a swage 6/1
-   29.55 -   32.55 pin_arm_b swage 8/0
-   30.39 -   33.40 pin_arm_c swage 7/2 [checker]
-   31.35 -   34.35 pin_arm_d swage 6/3 [placed]
-   32.38 -   35.38 pin_arm_a swage 6/2
-   34.48 -   37.48 pin_arm_b swage 7/3
-   36.02 -   39.02 pin_arm_c swage 6/0 [checker]
-   36.47 -   39.47 pin_arm_a swage 7/0
-   36.69 -   39.69 pin_arm_d swage 8/3 [placed]

## Stage 3, as set: 77.45 s

-   13.66 -   18.66 pin_arm_c lp 6/0 [checker]
-   18.66 -   23.66 pin_arm_a lp 6/2
-   23.66 -   28.66 pin_arm_b lp 6/3 [checker]
-   28.66 -   33.66 pin_arm_d lp 6/1 [placed]
-   31.28 -   36.28 pin_arm_a lp 7/0
-   33.66 -   36.66 pin_arm_c swage 6/0 [checker]
-   36.28 -   41.28 pin_arm_b lp 7/2
-   37.38 -   40.38 pin_arm_a swage 6/2
-   39.21 -   42.21 pin_arm_c swage 6/1
-   43.19 -   48.19 pin_arm_b lp 7/3
-   47.65 -   52.65 pin_arm_c lp 8/0 [checker]
-   48.19 -   53.19 pin_arm_d lp 7/1 [placed]
-   52.65 -   57.65 pin_arm_b lp 8/2
-   53.19 -   56.19 pin_arm_a swage 7/1
-   55.40 -   58.40 pin_arm_d swage 7/3 [placed]
-   57.65 -   62.65 pin_arm_c lp 8/3
-   57.97 -   60.97 pin_arm_a swage 7/0
-   62.65 -   67.65 pin_arm_d lp 8/1 [placed]
-   62.85 -   65.85 pin_arm_a swage 6/3
-   64.66 -   67.66 pin_arm_c swage 7/2 [checker]
-   67.65 -   70.65 pin_arm_b swage 8/2
-   69.79 -   72.79 pin_arm_c swage 8/0 [checker]
-   72.31 -   75.31 pin_arm_b swage 8/3
-   72.79 -   75.79 pin_arm_d swage 8/1 [placed]
