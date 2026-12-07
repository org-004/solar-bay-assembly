Chain (task 251): V0: the serial chain, lp h0, h2, h3, h1 in turn, swages after lp h1 (247). pin_arm_d placed as rover_cell_v15_dcb_h13r (its own poses from reach_dcb.json, wait pose and track; every arm's poses within its track there).

# rover_cell_v15_legs, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 40.83, bound 31.84, gap 8.99 | 103.76 (proven) | 0; 0 (-; -) | pin_arm_a 29 s process; last step pin_arm_d swage 1/3 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 39.77, bound 31.76, gap 8.01 | 78.05 (proven) | 0; 0 (-; -) | pin_arm_a 29 s process; last step pin_arm_b swage 5/2 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 13.66, 7: 31.28, 8: 47.65 | 41.65, bound 34.05, gap 7.60 | 77.25 (proven) | 0; 0 (-; -) | pin_arm_a 29 s process; last step pin_arm_a swage 6/0 | 8.00 (pin_arm_b) | 24.00 |

Sum free: 122.24 (bound 97.65)

Sum as set: 259.06 (bound 259.06)

Sum process bound: 72.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0; plan: 1/1 1/3 2/3 3/1 3/3
- pin_arm_d: placed: 0/3 1/1 1/3 2/1 2/3 3/1 3/3

## Stage 1, free: 40.83 s

-    1.87 -    6.87 pin_arm_c lp 0/0 [checker]
-    2.02 -    7.02 pin_arm_a lp 1/0
-    2.25 -    7.25 pin_arm_b lp 2/0
-    8.63 -   13.63 pin_arm_c lp 0/2 [checker]
-    8.80 -   13.80 pin_arm_a lp 1/2
-    9.54 -   14.54 pin_arm_b lp 2/2
-   14.54 -   19.54 pin_arm_d lp 2/3 [placed]
-   15.40 -   20.40 pin_arm_c lp 1/3
-   15.45 -   20.45 pin_arm_a lp 0/3
-   19.54 -   24.54 pin_arm_b lp 2/1
-   21.19 -   26.19 pin_arm_d lp 1/1 [placed]
-   22.12 -   27.12 pin_arm_a lp 0/1
-   24.54 -   27.54 pin_arm_b swage 2/1
-   24.54 -   27.54 pin_arm_c swage 2/0 [checker]
-   26.19 -   29.19 pin_arm_d swage 1/1 [placed]
-   27.12 -   30.12 pin_arm_a swage 0/1
-   29.70 -   32.70 pin_arm_b swage 1/2
-   30.83 -   33.83 pin_arm_c swage 0/3 [checker]
-   30.83 -   33.83 pin_arm_d swage 2/3 [placed]
-   31.51 -   34.51 pin_arm_a swage 0/2
-   35.26 -   38.26 pin_arm_b swage 2/2
-   35.33 -   38.33 pin_arm_c swage 0/0 [checker]
-   35.84 -   38.84 pin_arm_a swage 1/0
-   35.97 -   38.97 pin_arm_d swage 1/3 [placed]

## Stage 1, as set: 103.76 s

-   41.55 -   46.55 pin_arm_a lp 0/0
-   48.07 -   53.07 pin_arm_a lp 0/2
-   53.07 -   58.07 pin_arm_d lp 0/3 [placed]
-   58.07 -   63.07 pin_arm_c lp 0/1 [checker]
-   63.07 -   66.07 pin_arm_a swage 0/3
-   63.67 -   68.67 pin_arm_b lp 2/0
-   67.48 -   70.48 pin_arm_a swage 0/0
-   68.67 -   73.67 pin_arm_c lp 2/2 [checker]
-   72.00 -   75.00 pin_arm_a swage 0/2
-   73.67 -   78.67 pin_arm_b lp 2/3
-   76.39 -   79.39 pin_arm_a swage 0/1
-   78.28 -   83.28 pin_arm_c lp 1/0 [checker]
-   78.67 -   83.67 pin_arm_d lp 2/1 [placed]
-   83.28 -   88.28 pin_arm_b lp 1/2
-   83.67 -   86.67 pin_arm_a swage 2/1
-   85.64 -   88.64 pin_arm_c swage 2/0 [checker]
-   88.28 -   93.28 pin_arm_a lp 1/3
-   90.40 -   93.40 pin_arm_c swage 2/2 [checker]
-   90.49 -   93.49 pin_arm_b swage 2/3
-   93.28 -   98.28 pin_arm_d lp 1/1 [placed]
-   98.28 -  101.28 pin_arm_a swage 1/0
-   98.28 -  101.28 pin_arm_b swage 1/2
-   98.28 -  101.28 pin_arm_c swage 1/3
-   98.28 -  101.28 pin_arm_d swage 1/1 [placed]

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
-   30.02 -   33.02 pin_arm_a swage 3/3
-   34.06 -   37.06 pin_arm_c swage 3/2 [checker]
-   34.86 -   37.86 pin_arm_d swage 5/3 [placed]
-   34.91 -   37.91 pin_arm_a swage 4/0
-   35.16 -   38.16 pin_arm_b swage 5/2

## Stage 2, as set: 78.05 s

-   13.60 -   18.59 pin_arm_c lp 3/0 [checker]
-   18.59 -   23.59 pin_arm_a lp 3/2
-   23.59 -   28.59 pin_arm_d lp 3/3 [placed]
-   28.59 -   33.59 pin_arm_a lp 3/1
-   33.59 -   36.59 pin_arm_a swage 3/1
-   33.59 -   36.59 pin_arm_c swage 3/0 [checker]
-   36.16 -   41.16 pin_arm_b lp 5/0
-   37.99 -   40.99 pin_arm_a swage 3/3
-   41.16 -   46.16 pin_arm_c lp 5/2 [checker]
-   46.16 -   51.16 pin_arm_b lp 5/3
-   51.16 -   56.16 pin_arm_d lp 5/1 [placed]
-   52.84 -   57.84 pin_arm_c lp 4/0 [checker]
-   56.16 -   59.16 pin_arm_b swage 5/3
-   56.16 -   59.16 pin_arm_d swage 5/1 [placed]
-   57.84 -   62.84 pin_arm_a lp 4/2
-   60.45 -   63.45 pin_arm_c swage 5/2 [checker]
-   62.84 -   67.83 pin_arm_d lp 4/3 [placed]
-   64.28 -   67.28 pin_arm_a swage 5/0
-   67.83 -   72.83 pin_arm_c lp 4/1
-   69.58 -   72.58 pin_arm_a swage 3/2
-   72.83 -   75.83 pin_arm_b swage 4/2
-   72.83 -   75.83 pin_arm_c swage 4/1
-   72.83 -   75.83 pin_arm_d swage 4/3 [placed]
-   73.64 -   76.64 pin_arm_a swage 4/0

## Stage 3, free: 41.65 s

-    1.38 -    6.38 pin_arm_a lp 6/0
-    2.55 -    7.55 pin_arm_b lp 7/0
-    4.22 -    9.22 pin_arm_c lp 8/0 [checker]
-    8.68 -   13.68 pin_arm_a lp 6/2
-    9.22 -   14.22 pin_arm_b lp 8/2
-   11.36 -   16.36 pin_arm_c lp 7/2 [checker]
-   14.22 -   19.22 pin_arm_d lp 8/3 [placed]
-   15.56 -   20.56 pin_arm_a lp 6/3
-   16.36 -   21.36 pin_arm_b lp 7/3
-   19.30 -   24.30 pin_arm_c lp 8/1
-   21.89 -   26.89 pin_arm_a lp 7/1
-   22.17 -   27.17 pin_arm_d lp 6/1 [placed]
-   24.30 -   27.30 pin_arm_b swage 8/2
-   24.30 -   27.30 pin_arm_c swage 8/1
-   26.89 -   29.89 pin_arm_a swage 7/1
-   27.17 -   30.17 pin_arm_d swage 6/1 [placed]
-   29.18 -   32.17 pin_arm_b swage 7/2
-   29.85 -   32.85 pin_arm_c swage 8/0 [checker]
-   31.67 -   34.67 pin_arm_a swage 6/2
-   31.81 -   34.81 pin_arm_d swage 7/3 [placed]
-   34.32 -   37.32 pin_arm_b swage 8/3
-   35.27 -   38.27 pin_arm_c swage 7/0 [checker]
-   36.95 -   39.95 pin_arm_d swage 6/3 [placed]
-   36.97 -   39.97 pin_arm_a swage 6/0

## Stage 3, as set: 77.25 s

-   13.66 -   18.66 pin_arm_c lp 6/0 [checker]
-   18.66 -   23.66 pin_arm_a lp 6/2
-   23.66 -   28.66 pin_arm_d lp 6/3 [placed]
-   28.66 -   33.66 pin_arm_a lp 6/1
-   31.28 -   36.28 pin_arm_b lp 7/0
-   33.66 -   36.66 pin_arm_a swage 6/1
-   33.66 -   36.66 pin_arm_c swage 6/2 [checker]
-   33.66 -   36.66 pin_arm_d swage 6/3 [placed]
-   38.43 -   43.43 pin_arm_b lp 7/2
-   38.54 -   41.54 pin_arm_a swage 6/0
-   45.34 -   50.34 pin_arm_b lp 7/3
-   47.65 -   52.65 pin_arm_c lp 8/0 [checker]
-   50.34 -   55.34 pin_arm_a lp 7/1
-   52.65 -   57.65 pin_arm_b lp 8/2
-   55.34 -   58.34 pin_arm_a swage 7/1
-   57.65 -   62.65 pin_arm_c lp 8/3
-   60.12 -   63.12 pin_arm_a swage 7/0
-   61.91 -   64.91 pin_arm_d swage 7/3 [placed]
-   62.65 -   67.65 pin_arm_b lp 8/1
-   64.66 -   67.66 pin_arm_c swage 7/2 [checker]
-   67.65 -   70.65 pin_arm_d swage 8/3 [placed]
-   69.21 -   72.21 pin_arm_b swage 8/2
-   69.79 -   72.79 pin_arm_c swage 8/0 [checker]
-   72.66 -   75.66 pin_arm_d swage 8/1 [placed]
