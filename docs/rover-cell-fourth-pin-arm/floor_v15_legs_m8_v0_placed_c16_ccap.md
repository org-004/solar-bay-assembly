Chain (task 251): V0: the serial chain, lp h0, h2, h3, h1 in turn, swages after lp h1 (247). R5: 888 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_d_50mm.json). pin_arm_d placed as rover_cell_v15_dcb_h13r_m8 (its own poses from reach_dcb.json, wait pose and track; every arm's poses within its track there; pin_arm_c's track at most 0.40).

# rover_cell_v15_legs_m8, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 41.02, bound 33.49, gap 7.53 | 103.76 (proven) | 0; 0 (-; -) | pin_arm_a 29 s process; last step pin_arm_d swage 2/3 | 8.00 (pin_arm_b) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 40.12, bound 32.93, gap 7.19 | 78.05 (proven) | 0; 0 (-; -) | pin_arm_a 29 s process; last step pin_arm_a swage 3/2 | 8.00 (pin_arm_b) | 24.00 |
| 3 | 6 (1), 7 (2) | 6: 14.09, 7: 31.63 | 33.08 (proven) | 59.33 (proven) | 0; 0 (-; -) | pin_arm_a 21 s process; last step pin_arm_a swage 6/0 | 8.00 (pin_arm_b) | 16.00 |

Sum free: 114.22 (bound 99.50)

Sum as set: 241.13 (bound 241.13)

Sum process bound: 64.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0; plan: 1/1 1/3 2/3
- pin_arm_d: placed: 0/3 1/1 1/3 2/1 2/3

## Stage 1, free: 41.02 s

-    2.09 -    7.09 pin_arm_a lp 0/0
-    2.25 -    7.25 pin_arm_b lp 2/0
-    2.69 -    7.69 pin_arm_c lp 1/0 [checker]
-    8.61 -   13.61 pin_arm_a lp 0/2
-    9.33 -   14.33 pin_arm_c lp 1/2 [checker]
-    9.54 -   14.54 pin_arm_b lp 2/2
-   14.33 -   19.33 pin_arm_d lp 1/3 [placed]
-   15.13 -   20.13 pin_arm_a lp 0/3
-   16.63 -   21.63 pin_arm_b lp 2/3
-   19.33 -   24.33 pin_arm_c lp 1/1
-   21.63 -   26.63 pin_arm_d lp 2/1 [placed]
-   21.80 -   26.80 pin_arm_a lp 0/1
-   24.33 -   27.33 pin_arm_b swage 1/2
-   24.33 -   27.33 pin_arm_c swage 1/1
-   26.63 -   29.63 pin_arm_d swage 2/1 [placed]
-   26.80 -   29.80 pin_arm_a swage 0/1
-   29.34 -   32.34 pin_arm_c swage 0/3 [checker]
-   29.90 -   32.90 pin_arm_b swage 2/2
-   30.98 -   33.98 pin_arm_d swage 1/3 [placed]
-   31.31 -   34.31 pin_arm_a swage 1/0
-   33.84 -   36.84 pin_arm_c swage 0/0 [checker]
-   35.19 -   38.19 pin_arm_b swage 2/0
-   35.64 -   38.64 pin_arm_a swage 0/2
-   36.12 -   39.12 pin_arm_d swage 2/3 [placed]

## Stage 1, as set: 103.76 s

-   41.55 -   46.55 pin_arm_c lp 0/0 [checker]
-   46.55 -   51.55 pin_arm_a lp 0/2
-   51.55 -   56.55 pin_arm_d lp 0/3 [placed]
-   56.55 -   61.55 pin_arm_a lp 0/1
-   61.55 -   64.55 pin_arm_c swage 0/0 [checker]
-   63.67 -   68.67 pin_arm_a lp 2/0
-   66.52 -   69.52 pin_arm_c swage 0/1 [checker]
-   68.67 -   73.67 pin_arm_b lp 2/2
-   71.65 -   74.65 pin_arm_c swage 0/3 [checker]
-   73.67 -   78.67 pin_arm_d lp 2/3 [placed]
-   76.62 -   79.62 pin_arm_c swage 0/2 [checker]
-   78.28 -   83.28 pin_arm_a lp 1/0
-   78.67 -   83.67 pin_arm_b lp 2/1
-   83.28 -   88.28 pin_arm_c lp 1/2 [checker]
-   83.67 -   86.67 pin_arm_d swage 2/1 [placed]
-   84.94 -   87.94 pin_arm_a swage 2/0
-   85.71 -   88.71 pin_arm_b swage 2/3
-   88.28 -   93.28 pin_arm_d lp 1/3 [placed]
-   90.79 -   93.79 pin_arm_b swage 2/2
-   93.28 -   98.28 pin_arm_c lp 1/1
-   98.28 -  101.28 pin_arm_a swage 1/0
-   98.28 -  101.28 pin_arm_b swage 1/2
-   98.28 -  101.28 pin_arm_c swage 1/1
-   98.28 -  101.28 pin_arm_d swage 1/3 [placed]

## Stage 2, free: 40.12 s

-    1.38 -    6.38 pin_arm_a lp 4/0
-    1.87 -    6.87 pin_arm_c lp 3/0 [checker]
-    2.25 -    7.25 pin_arm_b lp 5/0
-    8.61 -   13.61 pin_arm_a lp 4/2
-    8.63 -   13.63 pin_arm_c lp 3/2 [checker]
-    8.87 -   13.87 pin_arm_b lp 5/2
-   13.61 -   18.61 pin_arm_d lp 4/3 [placed]
-   15.38 -   20.38 pin_arm_a lp 3/3
-   15.70 -   20.70 pin_arm_b lp 5/3
-   20.38 -   25.38 pin_arm_c lp 3/1 [checker]
-   20.70 -   25.70 pin_arm_d lp 5/1 [placed]
-   21.72 -   26.72 pin_arm_a lp 4/1
-   25.38 -   28.38 pin_arm_c swage 3/1 [checker]
-   25.70 -   28.70 pin_arm_b swage 5/2
-   25.70 -   28.70 pin_arm_d swage 5/1 [placed]
-   26.72 -   29.72 pin_arm_a swage 4/1
-   30.05 -   33.05 pin_arm_d swage 4/3 [placed]
-   30.32 -   33.32 pin_arm_b swage 5/0
-   30.51 -   33.51 pin_arm_c swage 3/3 [checker]
-   31.50 -   34.50 pin_arm_a swage 4/0
-   34.91 -   37.91 pin_arm_b swage 4/2
-   35.02 -   38.02 pin_arm_c swage 3/0 [checker]
-   35.19 -   38.19 pin_arm_d swage 5/3 [placed]
-   35.56 -   38.56 pin_arm_a swage 3/2

## Stage 2, as set: 78.05 s

-   13.60 -   18.59 pin_arm_a lp 3/0
-   18.59 -   23.59 pin_arm_c lp 3/2 [checker]
-   23.59 -   28.59 pin_arm_d lp 3/3 [placed]
-   28.59 -   33.59 pin_arm_a lp 3/1
-   33.59 -   36.59 pin_arm_a swage 3/1
-   36.16 -   41.16 pin_arm_c lp 5/0 [checker]
-   37.99 -   40.99 pin_arm_a swage 3/3
-   41.16 -   46.16 pin_arm_b lp 5/2
-   44.05 -   47.05 pin_arm_c swage 3/2 [checker]
-   46.16 -   51.16 pin_arm_d lp 5/3 [placed]
-   50.88 -   53.88 pin_arm_c swage 3/0 [checker]
-   51.16 -   56.16 pin_arm_b lp 5/1
-   52.84 -   57.84 pin_arm_a lp 4/0
-   56.16 -   59.16 pin_arm_d swage 5/3 [placed]
-   57.84 -   62.84 pin_arm_c lp 4/2 [checker]
-   58.29 -   61.29 pin_arm_b swage 5/2
-   60.40 -   63.40 pin_arm_a swage 5/1
-   62.84 -   67.83 pin_arm_d lp 4/3 [placed]
-   66.24 -   69.24 pin_arm_a swage 5/0
-   67.83 -   72.83 pin_arm_c lp 4/1
-   72.83 -   75.83 pin_arm_a swage 4/0
-   72.83 -   75.83 pin_arm_b swage 4/2
-   72.83 -   75.83 pin_arm_d swage 4/3 [placed]
-   72.84 -   75.84 pin_arm_c swage 4/1

## Stage 3, free: 33.08 s

-    2.23 -    7.22 pin_arm_a lp 7/0
-    2.69 -    7.69 pin_arm_c lp 6/0 [checker]
-    7.22 -   12.22 pin_arm_b lp 7/2
-    8.55 -   13.55 pin_arm_a lp 6/2
-   12.22 -   17.23 pin_arm_c lp 7/3
-   13.83 -   18.83 pin_arm_b lp 6/3 [checker]
-   17.23 -   22.23 pin_arm_d lp 7/1 [placed]
-   18.83 -   23.83 pin_arm_a lp 6/1
-   22.23 -   25.23 pin_arm_b swage 7/0
-   22.23 -   25.23 pin_arm_c swage 7/3
-   23.83 -   26.83 pin_arm_a swage 6/1
-   23.83 -   26.83 pin_arm_d swage 6/3 [placed]
-   27.23 -   30.23 pin_arm_c swage 6/2 [checker]
-   27.37 -   30.37 pin_arm_b swage 7/2
-   28.18 -   31.18 pin_arm_d swage 7/1 [placed]
-   28.60 -   31.60 pin_arm_a swage 6/0

## Stage 3, as set: 59.33 s

-   14.09 -   19.09 pin_arm_c lp 6/0 [checker]
-   19.09 -   24.09 pin_arm_a lp 6/2
-   24.09 -   29.09 pin_arm_d lp 6/3 [placed]
-   29.09 -   34.09 pin_arm_c lp 6/1
-   31.63 -   36.63 pin_arm_a lp 7/0
-   34.09 -   37.09 pin_arm_c swage 6/1
-   36.63 -   41.63 pin_arm_b lp 7/2
-   37.96 -   40.96 pin_arm_a swage 6/2
-   39.37 -   42.37 pin_arm_c swage 6/3
-   41.63 -   46.63 pin_arm_d lp 7/3 [placed]
-   44.38 -   47.38 pin_arm_c swage 6/0 [checker]
-   46.63 -   51.63 pin_arm_b lp 7/1
-   51.63 -   54.63 pin_arm_a swage 7/0
-   51.63 -   54.63 pin_arm_c swage 7/3
-   53.28 -   56.28 pin_arm_b swage 7/2
-   54.63 -   57.63 pin_arm_d swage 7/1 [placed]
