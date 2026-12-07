Chain (task 251): V1: lp h0 then h2 in series, then h3 and h1 in any order and at once; swages after all four lp. R5: 888 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_d_50mm.json). pin_arm_d placed as rover_cell_v15_dcb_h13r (its own poses from reach_dcb.json, wait pose and track; every arm's poses within its track there).

# rover_cell_v15_legs, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 39.48, bound 28.88, gap 10.60 | 98.76 (proven) | 0; 0 (-; -) | pin_arm_a 27 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 39.35, bound 28.53, gap 10.83 | 73.05 (proven) | 0; 0 (-; -) | pin_arm_a 27 s process; last step pin_arm_b swage 5/2 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 13.66, 7: 31.28, 8: 47.65 | 39.41, bound 29.59, gap 9.81 | 74.31 (proven) | 0; 0 (-; -) | pin_arm_a 27 s process; last step pin_arm_a swage 6/0 | 8.00 (pin_arm_b) | 24.00 |

Sum free: 118.24 (bound 87.00)

Sum as set: 246.11 (bound 246.11)

Sum process bound: 72.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0; plan: 1/1 1/3 2/3 3/1 3/3
- pin_arm_d: placed: 0/3 1/1 1/3 2/1 2/3 3/1 3/3

## Stage 1, free: 39.48 s

-    1.87 -    6.87 pin_arm_c lp 0/0 [checker]
-    2.02 -    7.02 pin_arm_a lp 1/0
-    2.25 -    7.25 pin_arm_b lp 2/0
-    8.35 -   13.35 pin_arm_a lp 0/2
-    9.49 -   14.49 pin_arm_c lp 1/2 [checker]
-    9.54 -   14.54 pin_arm_b lp 2/2
-   14.49 -   19.49 pin_arm_d lp 1/3 [placed]
-   15.01 -   20.01 pin_arm_a lp 1/1
-   16.63 -   21.63 pin_arm_b lp 2/3
-   16.70 -   21.70 pin_arm_c lp 0/1 [checker]
-   20.01 -   23.01 pin_arm_a swage 1/1
-   20.01 -   23.01 pin_arm_d swage 1/3 [placed]
-   23.84 -   28.84 pin_arm_c lp 0/3 [checker]
-   23.84 -   26.84 pin_arm_b swage 1/2
-   24.36 -   29.36 pin_arm_d lp 2/1 [placed]
-   24.53 -   27.53 pin_arm_a swage 1/0
-   28.84 -   31.84 pin_arm_c swage 0/3 [checker]
-   29.04 -   32.04 pin_arm_a swage 0/1
-   29.36 -   32.36 pin_arm_b swage 2/0
-   29.36 -   32.36 pin_arm_d swage 2/1 [placed]
-   33.70 -   36.70 pin_arm_a swage 0/0
-   33.80 -   36.80 pin_arm_c swage 0/2 [checker]
-   34.58 -   37.58 pin_arm_d swage 2/3 [placed]
-   34.66 -   37.66 pin_arm_b swage 2/2

## Stage 1, as set: 98.76 s

-   41.55 -   46.55 pin_arm_a lp 0/0
-   46.55 -   51.55 pin_arm_c lp 0/2 [checker]
-   51.55 -   56.55 pin_arm_a lp 0/1
-   51.55 -   56.55 pin_arm_d lp 0/3 [placed]
-   56.55 -   59.55 pin_arm_a swage 0/1
-   59.55 -   62.55 pin_arm_c swage 0/0 [checker]
-   63.67 -   68.67 pin_arm_a lp 2/0
-   64.32 -   67.32 pin_arm_c swage 0/2 [checker]
-   68.67 -   73.67 pin_arm_b lp 2/2
-   69.28 -   72.28 pin_arm_c swage 0/3 [checker]
-   73.67 -   78.67 pin_arm_a lp 2/1
-   73.67 -   78.67 pin_arm_d lp 2/3 [placed]
-   78.28 -   83.28 pin_arm_c lp 1/0 [checker]
-   78.67 -   81.67 pin_arm_b swage 2/2
-   78.67 -   81.67 pin_arm_d swage 2/3 [placed]
-   83.28 -   88.28 pin_arm_a lp 1/2
-   83.88 -   86.88 pin_arm_d swage 2/1 [placed]
-   83.96 -   86.96 pin_arm_b swage 2/0
-   88.28 -   93.28 pin_arm_c lp 1/1
-   88.28 -   93.28 pin_arm_d lp 1/3 [placed]
-   93.28 -   96.28 pin_arm_a swage 1/0
-   93.28 -   96.28 pin_arm_b swage 1/2
-   93.28 -   96.28 pin_arm_c swage 1/1
-   93.28 -   96.28 pin_arm_d swage 1/3 [placed]

## Stage 2, free: 39.35 s

-    1.38 -    6.38 pin_arm_a lp 4/0
-    1.87 -    6.87 pin_arm_c lp 3/0 [checker]
-    2.18 -    7.18 pin_arm_b lp 5/0
-    8.61 -   13.61 pin_arm_a lp 4/2
-    8.63 -   13.63 pin_arm_c lp 3/2 [checker]
-    9.40 -   14.40 pin_arm_b lp 5/2
-   13.61 -   18.61 pin_arm_d lp 4/3 [placed]
-   15.27 -   20.27 pin_arm_a lp 3/1
-   15.60 -   20.60 pin_arm_c lp 3/3 [checker]
-   16.49 -   21.49 pin_arm_b lp 5/3
-   19.96 -   24.96 pin_arm_d lp 5/1 [placed]
-   20.60 -   23.60 pin_arm_a swage 3/1
-   22.61 -   27.61 pin_arm_c lp 4/1
-   24.96 -   27.96 pin_arm_b swage 5/0
-   24.96 -   27.96 pin_arm_d swage 5/1 [placed]
-   24.99 -   27.99 pin_arm_a swage 3/3
-   29.31 -   32.31 pin_arm_d swage 4/3 [placed]
-   29.46 -   32.46 pin_arm_b swage 4/2
-   29.61 -   32.62 pin_arm_c swage 3/0 [checker]
-   29.88 -   32.88 pin_arm_a swage 3/2
-   33.94 -   36.94 pin_arm_a swage 4/0
-   34.45 -   37.45 pin_arm_d swage 5/3 [placed]
-   34.62 -   37.62 pin_arm_c swage 4/1
-   34.75 -   37.75 pin_arm_b swage 5/2

## Stage 2, as set: 73.05 s

-   13.60 -   18.59 pin_arm_a lp 3/0
-   18.59 -   23.59 pin_arm_c lp 3/2 [checker]
-   23.59 -   28.59 pin_arm_a lp 3/1
-   23.59 -   28.59 pin_arm_d lp 3/3 [placed]
-   28.59 -   31.59 pin_arm_a swage 3/1
-   28.59 -   31.59 pin_arm_c swage 3/2 [checker]
-   32.99 -   35.99 pin_arm_a swage 3/3
-   36.16 -   41.16 pin_arm_b lp 5/0
-   41.16 -   46.16 pin_arm_c lp 5/2 [checker]
-   46.16 -   51.16 pin_arm_b lp 5/3
-   46.16 -   51.16 pin_arm_d lp 5/1 [placed]
-   51.16 -   54.16 pin_arm_d swage 5/1 [placed]
-   52.63 -   55.63 pin_arm_b swage 5/0
-   52.84 -   57.84 pin_arm_a lp 4/0
-   54.16 -   57.16 pin_arm_c swage 5/2 [checker]
-   57.16 -   60.16 pin_arm_d swage 5/3 [placed]
-   57.84 -   62.84 pin_arm_b lp 4/2
-   60.27 -   63.27 pin_arm_a swage 3/0
-   62.84 -   67.83 pin_arm_c lp 4/1
-   62.84 -   67.83 pin_arm_d lp 4/3 [placed]
-   67.83 -   70.83 pin_arm_a swage 4/0
-   67.83 -   70.83 pin_arm_b swage 4/2
-   67.83 -   70.83 pin_arm_c swage 4/1
-   67.83 -   70.83 pin_arm_d swage 4/3 [placed]

## Stage 3, free: 39.41 s

-    2.23 -    7.22 pin_arm_a lp 7/0
-    2.69 -    7.69 pin_arm_c lp 6/0 [checker]
-    2.73 -    7.73 pin_arm_b lp 8/0
-    8.32 -   13.32 pin_arm_a lp 6/2
-    9.64 -   14.64 pin_arm_b lp 8/2
-   10.31 -   15.31 pin_arm_c lp 7/2 [checker]
-   13.32 -   18.32 pin_arm_d lp 6/3 [placed]
-   15.20 -   20.20 pin_arm_a lp 6/1
-   16.20 -   21.20 pin_arm_b lp 8/1
-   17.32 -   22.32 pin_arm_c lp 8/3
-   20.20 -   23.20 pin_arm_a swage 6/1
-   20.20 -   23.20 pin_arm_d swage 6/3 [placed]
-   22.32 -   25.32 pin_arm_c swage 8/3
-   22.79 -   27.79 pin_arm_b lp 7/3
-   24.55 -   29.55 pin_arm_d lp 7/1 [placed]
-   25.08 -   28.08 pin_arm_a swage 6/2
-   27.08 -   30.08 pin_arm_c swage 8/0 [checker]
-   29.55 -   32.55 pin_arm_a swage 7/0
-   29.55 -   32.55 pin_arm_b swage 7/3
-   29.55 -   32.55 pin_arm_d swage 7/1 [placed]
-   32.55 -   35.55 pin_arm_c swage 7/2 [checker]
-   33.96 -   36.96 pin_arm_b swage 8/2
-   34.81 -   37.81 pin_arm_d swage 8/1 [placed]
-   34.85 -   37.85 pin_arm_a swage 6/0

## Stage 3, as set: 74.31 s

-   13.66 -   18.66 pin_arm_a lp 6/0
-   18.66 -   23.66 pin_arm_c lp 6/2 [checker]
-   23.66 -   28.66 pin_arm_b lp 6/3 [checker]
-   23.66 -   28.66 pin_arm_d lp 6/1 [placed]
-   28.66 -   31.66 pin_arm_c swage 6/1
-   30.74 -   33.74 pin_arm_b swage 6/2
-   31.28 -   36.28 pin_arm_a lp 7/0
-   35.82 -   38.82 pin_arm_b swage 6/3 [checker]
-   36.28 -   41.28 pin_arm_c lp 7/2 [checker]
-   41.28 -   46.28 pin_arm_a lp 7/1
-   41.28 -   46.28 pin_arm_b lp 7/3
-   47.65 -   52.65 pin_arm_c lp 8/0 [checker]
-   47.83 -   50.83 pin_arm_b swage 7/1
-   50.83 -   53.83 pin_arm_a swage 7/0
-   52.65 -   57.65 pin_arm_b lp 8/2
-   54.79 -   57.79 pin_arm_c swage 7/2 [checker]
-   56.13 -   59.13 pin_arm_a swage 6/0
-   57.65 -   62.65 pin_arm_d lp 8/1 [placed]
-   59.31 -   64.31 pin_arm_b lp 8/3
-   59.92 -   62.92 pin_arm_c swage 7/3
-   64.31 -   67.31 pin_arm_b swage 8/3
-   65.61 -   68.61 pin_arm_c swage 8/0 [checker]
-   68.61 -   71.61 pin_arm_d swage 8/1 [placed]
-   68.96 -   71.96 pin_arm_b swage 8/2
