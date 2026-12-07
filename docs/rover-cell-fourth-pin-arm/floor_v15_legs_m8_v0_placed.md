Chain (task 251): V0: the serial chain, lp h0, h2, h3, h1 in turn, swages after lp h1 (247). pin_arm_d placed as rover_cell_v15_dcb_h13r_m8 (its own poses from reach_dcb.json, wait pose and track; every arm's poses within its track there).

# rover_cell_v15_legs_m8, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 40.83, bound 31.89, gap 8.94 | 103.76 (proven) | 0; 0 (-; -) | pin_arm_a 29 s process; last step pin_arm_d swage 1/3 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 40.13, bound 31.83, gap 8.30 | 78.05 (proven) | 0; 0 (-; -) | pin_arm_a 27 s process; last step pin_arm_a swage 4/0 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2) | 6: 14.09, 7: 31.63 | 33.08 (proven) | 57.74 (proven) | 0; 0 (-; -) | pin_arm_a 21 s process; last step pin_arm_a swage 6/0 | 0.00 (pin_arm_a) | 16.00 |

Sum free: 114.03 (bound 96.80)

Sum as set: 239.55 (bound 239.55)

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
-    8.64 -   13.64 pin_arm_c lp 0/2 [checker]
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
-   29.66 -   32.66 pin_arm_b swage 1/2
-   30.70 -   33.70 pin_arm_c swage 0/0 [checker]
-   30.83 -   33.83 pin_arm_d swage 2/3 [placed]
-   31.51 -   34.51 pin_arm_a swage 0/2
-   35.20 -   38.20 pin_arm_c swage 0/3 [checker]
-   35.23 -   38.23 pin_arm_b swage 2/2
-   35.84 -   38.84 pin_arm_a swage 1/0
-   35.97 -   38.97 pin_arm_d swage 1/3 [placed]

## Stage 1, as set: 103.76 s

-   41.55 -   46.55 pin_arm_a lp 0/0
-   46.55 -   51.55 pin_arm_c lp 0/2 [checker]
-   51.55 -   56.55 pin_arm_a lp 0/3
-   56.55 -   61.55 pin_arm_c lp 0/1 [checker]
-   61.55 -   64.55 pin_arm_c swage 0/1 [checker]
-   63.67 -   68.67 pin_arm_a lp 2/0
-   66.52 -   69.52 pin_arm_c swage 0/0 [checker]
-   68.67 -   73.67 pin_arm_b lp 2/2
-   70.18 -   73.18 pin_arm_d swage 0/3 [placed]
-   70.45 -   73.45 pin_arm_a swage 0/2
-   73.67 -   78.67 pin_arm_c lp 2/3
-   78.28 -   83.28 pin_arm_a lp 1/0
-   78.67 -   83.67 pin_arm_d lp 2/1 [placed]
-   83.28 -   88.28 pin_arm_c lp 1/2 [checker]
-   83.67 -   86.67 pin_arm_b swage 2/2
-   86.67 -   89.67 pin_arm_d swage 2/1 [placed]
-   88.28 -   93.28 pin_arm_a lp 1/3
-   88.96 -   91.96 pin_arm_b swage 2/0
-   91.88 -   94.88 pin_arm_d swage 2/3 [placed]
-   93.28 -   98.28 pin_arm_c lp 1/1
-   98.28 -  101.28 pin_arm_a swage 1/0
-   98.28 -  101.28 pin_arm_b swage 1/2
-   98.28 -  101.28 pin_arm_d swage 1/3 [placed]
-   98.28 -  101.28 pin_arm_c swage 1/1

## Stage 2, free: 40.13 s

-    1.38 -    6.38 pin_arm_a lp 4/0
-    1.87 -    6.87 pin_arm_c lp 3/0 [checker]
-    2.25 -    7.25 pin_arm_b lp 5/0
-    7.44 -   12.44 pin_arm_a lp 3/2
-    8.87 -   13.87 pin_arm_b lp 5/2
-    9.49 -   14.49 pin_arm_c lp 4/2 [checker]
-   12.44 -   17.44 pin_arm_d lp 3/3 [placed]
-   15.01 -   20.01 pin_arm_a lp 4/3
-   16.49 -   21.49 pin_arm_b lp 5/3
-   17.44 -   22.44 pin_arm_c lp 3/1 [checker]
-   20.01 -   25.01 pin_arm_d lp 4/1 [placed]
-   22.44 -   25.44 pin_arm_a swage 3/1
-   23.17 -   28.17 pin_arm_b lp 5/1
-   25.01 -   28.01 pin_arm_c swage 4/2 [checker]
-   25.57 -   28.57 pin_arm_d swage 4/1 [placed]
-   26.83 -   29.83 pin_arm_a swage 3/3
-   30.06 -   33.06 pin_arm_c swage 4/3
-   30.21 -   33.21 pin_arm_d swage 5/3 [placed]
-   30.30 -   33.30 pin_arm_b swage 5/2
-   31.72 -   34.72 pin_arm_a swage 3/2
-   34.92 -   37.92 pin_arm_b swage 5/0
-   35.19 -   38.19 pin_arm_c swage 3/0 [checker]
-   35.43 -   38.43 pin_arm_d swage 5/1 [placed]
-   35.78 -   38.78 pin_arm_a swage 4/0

## Stage 2, as set: 78.05 s

-   13.60 -   18.59 pin_arm_a lp 3/0
-   18.59 -   23.59 pin_arm_c lp 3/2 [checker]
-   23.59 -   28.59 pin_arm_a lp 3/3
-   28.59 -   33.59 pin_arm_c lp 3/1 [checker]
-   33.59 -   36.59 pin_arm_a swage 3/0
-   33.59 -   36.59 pin_arm_c swage 3/1 [checker]
-   33.59 -   36.59 pin_arm_d swage 3/3 [placed]
-   36.16 -   41.16 pin_arm_b lp 5/0
-   38.10 -   41.10 pin_arm_c swage 3/2 [checker]
-   44.25 -   49.25 pin_arm_c lp 5/2 [checker]
-   49.25 -   54.25 pin_arm_b lp 5/3
-   52.84 -   57.84 pin_arm_a lp 4/0
-   54.25 -   59.25 pin_arm_c lp 5/1 [checker]
-   57.84 -   62.84 pin_arm_b lp 4/2
-   59.25 -   62.25 pin_arm_d swage 5/3 [placed]
-   61.22 -   64.22 pin_arm_c swage 5/0 [checker]
-   62.84 -   67.83 pin_arm_a lp 4/3
-   64.46 -   67.46 pin_arm_d swage 5/1 [placed]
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
-   22.23 -   25.23 pin_arm_b swage 7/0
-   22.23 -   25.23 pin_arm_c swage 7/3
-   22.23 -   25.23 pin_arm_d swage 7/1 [placed]
-   23.83 -   26.83 pin_arm_a swage 6/1
-   26.58 -   29.58 pin_arm_d swage 6/3 [placed]
-   27.23 -   30.23 pin_arm_c swage 6/2 [checker]
-   27.37 -   30.37 pin_arm_b swage 7/2
-   28.60 -   31.60 pin_arm_a swage 6/0

## Stage 3, as set: 57.74 s

-   14.09 -   19.09 pin_arm_a lp 6/0
-   19.09 -   24.09 pin_arm_b lp 6/2
-   24.09 -   29.09 pin_arm_c lp 6/3
-   29.09 -   34.09 pin_arm_d lp 6/1 [placed]
-   31.63 -   36.63 pin_arm_b lp 7/0
-   34.09 -   37.09 pin_arm_a swage 6/0
-   34.09 -   37.09 pin_arm_d swage 6/1 [placed]
-   36.63 -   41.63 pin_arm_c lp 7/2 [checker]
-   39.66 -   42.66 pin_arm_a swage 6/3
-   41.63 -   46.63 pin_arm_b lp 7/3
-   44.05 -   47.05 pin_arm_c swage 6/2 [checker]
-   46.63 -   51.63 pin_arm_d lp 7/1 [placed]
-   51.63 -   54.63 pin_arm_a swage 7/0
-   51.63 -   54.63 pin_arm_b swage 7/2
-   51.63 -   54.63 pin_arm_c swage 7/3
-   51.63 -   54.63 pin_arm_d swage 7/1 [placed]
