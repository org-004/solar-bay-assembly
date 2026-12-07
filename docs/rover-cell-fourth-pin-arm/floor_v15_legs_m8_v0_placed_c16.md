Chain (task 251): V0: the serial chain, lp h0, h2, h3, h1 in turn, swages after lp h1 (247). R5: 888 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_d_50mm.json). pin_arm_d placed as rover_cell_v15_dcb_h13r_m8 (its own poses from reach_dcb.json, wait pose and track; every arm's poses within its track there).

# rover_cell_v15_legs_m8, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 40.83, bound 31.94, gap 8.88 | 103.76 (proven) | 0; 0 (-; -) | pin_arm_a 29 s process; last step pin_arm_d swage 1/3 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 39.97, bound 31.86, gap 8.11 | 78.05 (proven) | 0; 0 (-; -) | pin_arm_a 29 s process; last step pin_arm_d swage 5/3 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2) | 6: 14.09, 7: 31.63 | 33.08 (proven) | 59.33 (proven) | 0; 0 (-; -) | pin_arm_a 21 s process; last step pin_arm_a swage 6/0 | 0.00 (pin_arm_a) | 16.00 |

Sum free: 113.88 (bound 96.89)

Sum as set: 241.13 (bound 241.13)

Sum process bound: 64.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3
- pin_arm_d: placed: 0/3 1/1 1/3 2/1 2/3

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
-   24.54 -   27.54 pin_arm_c swage 2/2 [checker]
-   26.19 -   29.19 pin_arm_d swage 1/1 [placed]
-   27.12 -   30.12 pin_arm_a swage 0/1
-   29.32 -   32.31 pin_arm_b swage 2/0
-   30.83 -   33.83 pin_arm_d swage 2/3 [placed]
-   31.09 -   34.09 pin_arm_c swage 0/3 [checker]
-   31.51 -   34.51 pin_arm_a swage 0/2
-   34.47 -   37.47 pin_arm_b swage 1/2
-   35.60 -   38.60 pin_arm_c swage 0/0 [checker]
-   35.84 -   38.84 pin_arm_a swage 1/0
-   35.97 -   38.97 pin_arm_d swage 1/3 [placed]

## Stage 1, as set: 103.76 s

-   41.55 -   46.55 pin_arm_c lp 0/0 [checker]
-   46.55 -   51.55 pin_arm_a lp 0/2
-   51.55 -   56.55 pin_arm_c lp 0/3 [checker]
-   56.55 -   61.55 pin_arm_a lp 0/1
-   61.55 -   64.55 pin_arm_c swage 0/1 [checker]
-   63.67 -   68.67 pin_arm_a lp 2/0
-   66.52 -   69.52 pin_arm_c swage 0/0 [checker]
-   68.67 -   73.67 pin_arm_b lp 2/2
-   70.17 -   73.17 pin_arm_a swage 0/3
-   73.67 -   78.67 pin_arm_d lp 2/3 [placed]
-   74.70 -   77.70 pin_arm_a swage 0/2
-   78.28 -   83.28 pin_arm_c lp 1/0 [checker]
-   78.67 -   83.67 pin_arm_b lp 2/1
-   83.28 -   88.28 pin_arm_a lp 1/2
-   85.33 -   88.33 pin_arm_c swage 2/3
-   85.44 -   88.44 pin_arm_b swage 2/0
-   88.28 -   93.28 pin_arm_d lp 1/3 [placed]
-   89.94 -   92.94 pin_arm_a swage 2/1
-   90.74 -   93.74 pin_arm_b swage 2/2
-   93.28 -   98.28 pin_arm_c lp 1/1
-   98.28 -  101.28 pin_arm_a swage 1/0
-   98.28 -  101.28 pin_arm_b swage 1/2
-   98.28 -  101.28 pin_arm_c swage 1/1
-   98.28 -  101.28 pin_arm_d swage 1/3 [placed]

## Stage 2, free: 39.97 s

-    1.38 -    6.38 pin_arm_a lp 4/0
-    1.87 -    6.87 pin_arm_c lp 3/0 [checker]
-    2.25 -    7.25 pin_arm_b lp 5/0
-    7.44 -   12.44 pin_arm_a lp 3/2
-    8.84 -   13.84 pin_arm_b lp 4/2
-   10.29 -   15.29 pin_arm_c lp 5/2 [checker]
-   13.84 -   18.84 pin_arm_d lp 4/3 [placed]
-   14.33 -   19.33 pin_arm_a lp 3/3
-   15.58 -   20.58 pin_arm_b lp 5/3
-   18.84 -   23.84 pin_arm_c lp 4/1
-   20.58 -   25.58 pin_arm_d lp 5/1 [placed]
-   20.72 -   25.72 pin_arm_a lp 3/1
-   23.84 -   26.84 pin_arm_b swage 4/2
-   23.84 -   26.84 pin_arm_c swage 4/1
-   25.58 -   28.58 pin_arm_d swage 5/1 [placed]
-   25.72 -   28.72 pin_arm_a swage 3/1
-   28.44 -   31.44 pin_arm_b swage 5/0
-   28.85 -   31.85 pin_arm_c swage 3/3 [checker]
-   29.93 -   32.93 pin_arm_d swage 4/3 [placed]
-   30.70 -   33.70 pin_arm_a swage 4/0
-   33.06 -   36.06 pin_arm_b swage 5/2
-   33.35 -   36.35 pin_arm_c swage 3/0 [checker]
-   34.76 -   37.76 pin_arm_a swage 3/2
-   35.06 -   38.06 pin_arm_d swage 5/3 [placed]

## Stage 2, as set: 78.05 s

-   13.60 -   18.59 pin_arm_c lp 3/0 [checker]
-   18.59 -   23.59 pin_arm_a lp 3/2
-   23.59 -   28.59 pin_arm_d lp 3/3 [placed]
-   28.59 -   33.59 pin_arm_c lp 3/1 [checker]
-   35.73 -   38.73 pin_arm_c swage 3/3 [checker]
-   36.16 -   41.16 pin_arm_a lp 5/0
-   40.23 -   43.23 pin_arm_c swage 3/0 [checker]
-   41.16 -   46.16 pin_arm_b lp 5/2
-   43.46 -   46.46 pin_arm_a swage 3/2
-   45.20 -   48.20 pin_arm_c swage 3/1 [checker]
-   46.16 -   51.16 pin_arm_d lp 5/3 [placed]
-   51.35 -   56.35 pin_arm_c lp 5/1 [checker]
-   52.84 -   57.84 pin_arm_a lp 4/0
-   56.35 -   59.35 pin_arm_c swage 5/1 [checker]
-   57.84 -   62.84 pin_arm_b lp 4/2
-   61.32 -   64.32 pin_arm_c swage 5/0 [checker]
-   62.84 -   67.83 pin_arm_a lp 4/3
-   64.32 -   67.32 pin_arm_d swage 5/3 [placed]
-   64.73 -   67.73 pin_arm_b swage 5/2
-   67.83 -   72.83 pin_arm_c lp 4/1
-   72.83 -   75.83 pin_arm_a swage 4/0
-   72.83 -   75.83 pin_arm_b swage 4/2
-   72.83 -   75.83 pin_arm_c swage 4/1
-   72.83 -   75.83 pin_arm_d swage 4/3 [placed]

## Stage 3, free: 33.08 s

-    2.23 -    7.22 pin_arm_a lp 7/0
-    2.69 -    7.69 pin_arm_c lp 6/0 [checker]
-    7.22 -   12.22 pin_arm_b lp 7/2
-    8.55 -   13.55 pin_arm_a lp 6/2
-   12.22 -   17.23 pin_arm_c lp 7/3
-   13.83 -   18.83 pin_arm_b lp 6/3 [checker]
-   17.23 -   22.23 pin_arm_d lp 7/1 [placed]
-   18.83 -   23.83 pin_arm_a lp 6/1
-   22.23 -   25.23 pin_arm_b swage 7/2
-   22.23 -   25.23 pin_arm_c swage 7/3
-   23.83 -   26.83 pin_arm_a swage 6/1
-   23.83 -   26.83 pin_arm_d swage 6/3 [placed]
-   27.23 -   30.23 pin_arm_c swage 6/2 [checker]
-   27.37 -   30.37 pin_arm_b swage 7/0
-   28.18 -   31.18 pin_arm_d swage 7/1 [placed]
-   28.60 -   31.60 pin_arm_a swage 6/0

## Stage 3, as set: 59.33 s

-   14.09 -   19.09 pin_arm_a lp 6/0
-   19.09 -   24.09 pin_arm_b lp 6/2
-   24.09 -   29.09 pin_arm_d lp 6/3 [placed]
-   29.09 -   34.09 pin_arm_a lp 6/1
-   31.63 -   36.63 pin_arm_b lp 7/0
-   34.09 -   37.09 pin_arm_d swage 6/3 [placed]
-   36.63 -   41.63 pin_arm_c lp 7/2 [checker]
-   36.66 -   39.66 pin_arm_a swage 6/2
-   39.44 -   42.44 pin_arm_d swage 6/1 [placed]
-   41.63 -   46.63 pin_arm_b lp 7/3
-   41.89 -   44.89 pin_arm_a swage 6/0
-   46.63 -   51.63 pin_arm_d lp 7/1 [placed]
-   51.63 -   54.63 pin_arm_c swage 7/3
-   51.63 -   54.63 pin_arm_a swage 7/0
-   51.70 -   54.70 pin_arm_b swage 7/2
-   54.63 -   57.63 pin_arm_d swage 7/1 [placed]
