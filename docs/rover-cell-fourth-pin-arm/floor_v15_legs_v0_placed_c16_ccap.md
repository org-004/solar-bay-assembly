Chain (task 251): V0: the serial chain, lp h0, h2, h3, h1 in turn, swages after lp h1 (247). R5: 888 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_d_50mm.json). pin_arm_d placed as rover_cell_v15_dcb_h13r (its own poses from reach_dcb.json, wait pose and track; every arm's poses within its track there; pin_arm_c's track at most 0.40).

# rover_cell_v15_legs, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 41.02, bound 33.21, gap 7.81 | 103.76 (proven) | 0; 0 (-; -) | pin_arm_a 29 s process; last step pin_arm_d swage 1/3 | 8.00 (pin_arm_b) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 40.46, bound 33.50, gap 6.96 | 78.05 (proven) | 0; 0 (-; -) | pin_arm_a 29 s process; last step pin_arm_b swage 5/2 | 8.00 (pin_arm_b) | 24.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 13.66, 7: 31.28, 8: 47.65 | 43.12 (proven) | 79.81 (proven) | 0; 0 (-; -) | pin_arm_a 27 s process; last step pin_arm_a swage 6/0 | 24.00 (pin_arm_b) | 24.00 |

Sum free: 124.61 (bound 109.83)

Sum as set: 261.62 (bound 261.62)

Sum process bound: 72.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0; plan: 1/1 1/3 2/3 3/1
- pin_arm_d: placed: 0/3 1/1 1/3 2/1 2/3 3/1 3/3

## Stage 1, free: 41.02 s

-    1.87 -    6.87 pin_arm_c lp 0/0 [checker]
-    2.02 -    7.02 pin_arm_a lp 1/0
-    2.25 -    7.25 pin_arm_b lp 2/0
-    8.35 -   13.35 pin_arm_a lp 0/2
-    9.49 -   14.49 pin_arm_c lp 1/2 [checker]
-    9.54 -   14.54 pin_arm_b lp 2/2
-   14.54 -   19.54 pin_arm_d lp 2/3 [placed]
-   14.88 -   19.88 pin_arm_a lp 0/3
-   16.54 -   21.54 pin_arm_c lp 1/3
-   19.54 -   24.54 pin_arm_b lp 2/1
-   21.54 -   26.54 pin_arm_a lp 0/1
-   21.54 -   26.54 pin_arm_d lp 1/1 [placed]
-   24.54 -   27.54 pin_arm_b swage 2/1
-   26.54 -   29.54 pin_arm_a swage 0/1
-   26.54 -   29.54 pin_arm_c swage 0/2 [checker]
-   26.54 -   29.54 pin_arm_d swage 1/1 [placed]
-   29.70 -   32.70 pin_arm_b swage 1/2
-   31.06 -   34.06 pin_arm_a swage 1/0
-   31.19 -   34.19 pin_arm_d swage 2/3 [placed]
-   31.51 -   34.51 pin_arm_c swage 0/3 [checker]
-   35.26 -   38.26 pin_arm_b swage 2/2
-   35.72 -   38.72 pin_arm_a swage 2/0
-   36.01 -   39.01 pin_arm_c swage 0/0 [checker]
-   36.32 -   39.32 pin_arm_d swage 1/3 [placed]

## Stage 1, as set: 103.76 s

-   41.55 -   46.55 pin_arm_c lp 0/0 [checker]
-   46.55 -   51.55 pin_arm_a lp 0/2
-   51.55 -   56.55 pin_arm_d lp 0/3 [placed]
-   56.55 -   61.55 pin_arm_a lp 0/1
-   63.21 -   66.21 pin_arm_a swage 0/0
-   63.67 -   68.67 pin_arm_c lp 2/0 [checker]
-   67.73 -   70.73 pin_arm_a swage 0/2
-   68.67 -   73.67 pin_arm_b lp 2/2
-   72.12 -   75.12 pin_arm_a swage 0/1
-   73.67 -   78.67 pin_arm_d lp 2/3 [placed]
-   78.28 -   83.28 pin_arm_c lp 1/0 [checker]
-   78.67 -   83.67 pin_arm_a lp 2/1
-   83.28 -   88.28 pin_arm_b lp 1/2
-   85.33 -   88.33 pin_arm_c swage 2/3
-   85.64 -   88.64 pin_arm_a swage 0/3
-   88.28 -   93.28 pin_arm_d lp 1/3 [placed]
-   90.84 -   93.84 pin_arm_b swage 2/2
-   92.06 -   95.06 pin_arm_a swage 2/0
-   93.28 -   98.28 pin_arm_c lp 1/1
-   94.64 -   97.64 pin_arm_d swage 2/1 [placed]
-   98.28 -  101.28 pin_arm_a swage 1/0
-   98.28 -  101.28 pin_arm_b swage 1/2
-   98.28 -  101.28 pin_arm_c swage 1/1
-   98.99 -  101.99 pin_arm_d swage 1/3 [placed]

## Stage 2, free: 40.46 s

-    1.38 -    6.38 pin_arm_a lp 4/0
-    1.87 -    6.87 pin_arm_c lp 3/0 [checker]
-    2.18 -    7.18 pin_arm_b lp 5/0
-    8.61 -   13.61 pin_arm_a lp 4/2
-    8.63 -   13.63 pin_arm_c lp 3/2 [checker]
-    9.40 -   14.40 pin_arm_b lp 5/2
-   14.40 -   19.40 pin_arm_d lp 5/3 [placed]
-   15.38 -   20.38 pin_arm_a lp 3/3
-   15.64 -   20.64 pin_arm_c lp 4/3
-   19.40 -   24.40 pin_arm_b lp 5/1
-   21.05 -   26.05 pin_arm_d lp 4/1 [placed]
-   21.77 -   26.77 pin_arm_a lp 3/1
-   24.40 -   27.40 pin_arm_c swage 5/0 [checker]
-   26.05 -   29.05 pin_arm_d swage 4/1 [placed]
-   26.18 -   29.18 pin_arm_b swage 4/2
-   26.77 -   29.77 pin_arm_a swage 3/1
-   30.69 -   33.69 pin_arm_c swage 3/3 [checker]
-   30.87 -   33.87 pin_arm_b swage 5/3
-   31.40 -   34.40 pin_arm_d swage 4/3 [placed]
-   31.75 -   34.75 pin_arm_a swage 3/2
-   35.19 -   38.19 pin_arm_c swage 3/0 [checker]
-   35.76 -   38.76 pin_arm_d swage 5/1 [placed]
-   35.81 -   38.81 pin_arm_a swage 4/0
-   35.95 -   38.95 pin_arm_b swage 5/2

## Stage 2, as set: 78.05 s

-   13.60 -   18.59 pin_arm_a lp 3/0
-   18.59 -   23.59 pin_arm_c lp 3/2 [checker]
-   23.59 -   28.59 pin_arm_a lp 3/3
-   28.59 -   33.59 pin_arm_c lp 3/1 [checker]
-   35.56 -   38.56 pin_arm_c swage 3/0 [checker]
-   36.16 -   41.16 pin_arm_a lp 5/0
-   40.33 -   43.33 pin_arm_c swage 3/2 [checker]
-   41.16 -   46.16 pin_arm_b lp 5/2
-   42.94 -   45.94 pin_arm_a swage 3/1
-   46.16 -   51.16 pin_arm_c lp 5/3
-   47.33 -   50.33 pin_arm_a swage 3/3
-   51.16 -   56.16 pin_arm_d lp 5/1 [placed]
-   52.84 -   57.84 pin_arm_a lp 4/0
-   56.16 -   59.16 pin_arm_b swage 5/2
-   57.84 -   62.84 pin_arm_c lp 4/2 [checker]
-   60.13 -   63.13 pin_arm_a swage 5/0
-   62.84 -   67.83 pin_arm_b lp 4/3 [checker]
-   64.53 -   67.53 pin_arm_d swage 5/3 [placed]
-   64.91 -   67.91 pin_arm_a swage 5/1
-   67.83 -   72.83 pin_arm_c lp 4/1
-   72.83 -   75.83 pin_arm_b swage 4/2
-   72.84 -   75.84 pin_arm_a swage 4/0
-   72.84 -   75.84 pin_arm_d swage 4/3 [placed]
-   72.84 -   75.84 pin_arm_c swage 4/1

## Stage 3, free: 43.12 s

-    2.23 -    7.22 pin_arm_a lp 7/0
-    2.69 -    7.69 pin_arm_c lp 6/0 [checker]
-    2.73 -    7.73 pin_arm_b lp 8/0
-    8.32 -   13.32 pin_arm_a lp 6/2
-    8.85 -   13.85 pin_arm_b lp 7/2
-   13.32 -   18.32 pin_arm_d lp 6/3 [placed]
-   13.85 -   18.85 pin_arm_c lp 7/3
-   15.73 -   20.73 pin_arm_b lp 8/2
-   18.85 -   23.85 pin_arm_a lp 7/1
-   20.73 -   25.73 pin_arm_d lp 8/3 [placed]
-   21.87 -   26.87 pin_arm_c lp 6/1
-   23.85 -   26.85 pin_arm_a swage 7/1
-   23.85 -   26.85 pin_arm_b swage 7/3
-   26.87 -   29.87 pin_arm_c swage 6/1
-   27.74 -   32.74 pin_arm_d lp 8/1 [placed]
-   28.63 -   31.63 pin_arm_a swage 7/0
-   28.75 -   31.75 pin_arm_b swage 7/2
-   32.16 -   35.16 pin_arm_c swage 6/3
-   32.72 -   35.72 pin_arm_a swage 6/2
-   32.74 -   35.74 pin_arm_d swage 8/1 [placed]
-   32.87 -   35.87 pin_arm_b swage 8/0
-   37.75 -   40.75 pin_arm_d swage 8/3 [placed]
-   37.78 -   40.78 pin_arm_b swage 8/2
-   38.02 -   41.02 pin_arm_a swage 6/0

## Stage 3, as set: 79.81 s

-   13.66 -   18.66 pin_arm_c lp 6/0 [checker]
-   18.66 -   23.66 pin_arm_b lp 6/2
-   23.66 -   28.66 pin_arm_c lp 6/3
-   28.66 -   33.66 pin_arm_d lp 6/1 [placed]
-   31.28 -   36.28 pin_arm_c lp 7/0 [checker]
-   33.66 -   36.66 pin_arm_a swage 6/0
-   36.28 -   41.28 pin_arm_b lp 7/2
-   38.54 -   41.54 pin_arm_a swage 6/1
-   41.28 -   46.28 pin_arm_c lp 7/3
-   42.88 -   45.88 pin_arm_b swage 6/3 [checker]
-   45.88 -   48.88 pin_arm_a swage 6/2
-   46.28 -   51.28 pin_arm_d lp 7/1 [placed]
-   47.65 -   52.65 pin_arm_b lp 8/0
-   51.28 -   54.28 pin_arm_d swage 7/1 [placed]
-   54.28 -   57.28 pin_arm_c swage 7/3
-   54.56 -   59.56 pin_arm_b lp 8/2
-   59.56 -   64.56 pin_arm_d lp 8/3 [placed]
-   61.44 -   64.44 pin_arm_b swage 7/2
-   64.56 -   69.56 pin_arm_c lp 8/1
-   69.56 -   72.56 pin_arm_b swage 8/0
-   69.56 -   72.56 pin_arm_d swage 8/3 [placed]
-   74.47 -   77.47 pin_arm_b swage 8/2
-   74.62 -   77.62 pin_arm_a swage 7/0
-   75.22 -   78.22 pin_arm_d swage 8/1 [placed]
