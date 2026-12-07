Chain (task 251): V0: the serial chain, lp h0, h2, h3, h1 in turn, swages after lp h1 (247). R5: 188 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_50mm.json).

# rover_cell_v15_legs, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 48.05, bound 33.73, gap 14.33 | 107.79 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 47.36, bound 32.61, gap 14.75 | 81.96 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_b swage 5/2 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 13.66, 7: 31.28, 8: 47.65 | 48.76, bound 33.21, gap 15.55 | 81.11, bound 77.93, gap 3.19 | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_c swage 6/1 | 0.00 (pin_arm_a) | 32.00 |

Sum free: 144.18 (bound 99.55)

Sum as set: 270.86 (bound 267.68)

Sum process bound: 96.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 48.05 s

-    1.87 -    6.87 pin_arm_c lp 0/0 [checker]
-    2.02 -    7.02 pin_arm_a lp 1/0
-    2.25 -    7.25 pin_arm_b lp 2/0
-    8.35 -   13.35 pin_arm_a lp 0/2
-    9.49 -   14.49 pin_arm_c lp 1/2 [checker]
-    9.54 -   14.54 pin_arm_b lp 2/2
-   14.88 -   19.88 pin_arm_a lp 0/3
-   16.54 -   21.54 pin_arm_c lp 1/3
-   16.63 -   21.63 pin_arm_b lp 2/3
-   21.54 -   26.54 pin_arm_a lp 1/1
-   23.09 -   28.09 pin_arm_c lp 0/1 [checker]
-   23.76 -   28.76 pin_arm_b lp 2/1
-   28.09 -   31.09 pin_arm_c swage 0/1 [checker]
-   28.43 -   31.43 pin_arm_a swage 1/3
-   28.76 -   31.76 pin_arm_b swage 2/1
-   33.23 -   36.23 pin_arm_c swage 1/1
-   33.49 -   36.49 pin_arm_a swage 1/0
-   33.64 -   36.64 pin_arm_b swage 2/0
-   37.82 -   40.82 pin_arm_a swage 0/2
-   38.23 -   41.23 pin_arm_c swage 0/0 [checker]
-   38.26 -   41.26 pin_arm_b swage 2/3
-   42.70 -   45.70 pin_arm_a swage 1/2
-   42.74 -   45.74 pin_arm_c swage 0/3 [checker]
-   43.34 -   46.34 pin_arm_b swage 2/2

## Stage 1, as set: 107.79 s

-   41.55 -   46.55 pin_arm_a lp 0/0
-   46.55 -   51.55 pin_arm_c lp 0/2 [checker]
-   51.55 -   56.55 pin_arm_a lp 0/3
-   56.55 -   61.55 pin_arm_c lp 0/1 [checker]
-   61.55 -   64.55 pin_arm_c swage 0/1 [checker]
-   61.55 -   64.55 pin_arm_a swage 0/3
-   66.06 -   71.06 pin_arm_a lp 2/0
-   66.52 -   69.52 pin_arm_c swage 0/0 [checker]
-   71.06 -   76.06 pin_arm_b lp 2/2
-   72.84 -   75.84 pin_arm_a swage 0/2
-   76.06 -   81.06 pin_arm_c lp 2/3
-   78.28 -   83.28 pin_arm_a lp 1/0
-   81.06 -   86.06 pin_arm_b lp 2/1
-   83.28 -   88.28 pin_arm_c lp 1/2 [checker]
-   86.67 -   89.67 pin_arm_a swage 2/0
-   88.28 -   93.28 pin_arm_b lp 1/3 [checker]
-   90.29 -   93.29 pin_arm_c swage 2/3
-   93.28 -   98.28 pin_arm_a lp 1/1
-   94.88 -   97.88 pin_arm_b swage 2/1
-   95.43 -   98.43 pin_arm_c swage 2/2 [checker]
-   98.28 -  101.28 pin_arm_a swage 1/1
-  100.43 -  103.43 pin_arm_b swage 1/2
-  101.31 -  104.31 pin_arm_c swage 1/3
-  102.80 -  105.80 pin_arm_a swage 1/0

## Stage 2, free: 47.36 s

-    1.38 -    6.38 pin_arm_a lp 4/0
-    1.87 -    6.87 pin_arm_c lp 3/0 [checker]
-    2.18 -    7.18 pin_arm_b lp 5/0
-    8.61 -   13.61 pin_arm_a lp 4/2
-    8.63 -   13.63 pin_arm_c lp 3/2 [checker]
-    9.40 -   14.40 pin_arm_b lp 5/2
-   15.38 -   20.38 pin_arm_a lp 3/3
-   15.64 -   20.64 pin_arm_c lp 4/3
-   16.49 -   21.49 pin_arm_b lp 5/3
-   21.72 -   26.72 pin_arm_a lp 4/1
-   22.65 -   27.65 pin_arm_c lp 3/1 [checker]
-   23.54 -   28.54 pin_arm_b lp 5/1
-   27.65 -   30.65 pin_arm_c swage 3/1 [checker]
-   28.07 -   31.07 pin_arm_a swage 3/3
-   28.54 -   31.54 pin_arm_b swage 5/1
-   32.66 -   35.66 pin_arm_c swage 4/3
-   32.84 -   35.84 pin_arm_a swage 4/2
-   33.42 -   36.42 pin_arm_b swage 5/0
-   37.51 -   40.51 pin_arm_a swage 3/0
-   37.66 -   40.66 pin_arm_c swage 3/2 [checker]
-   37.89 -   40.89 pin_arm_b swage 5/3
-   42.67 -   45.67 pin_arm_c swage 4/1
-   42.95 -   45.95 pin_arm_a swage 4/0
-   42.97 -   45.97 pin_arm_b swage 5/2

## Stage 2, as set: 81.96 s

-   13.60 -   18.59 pin_arm_a lp 3/0
-   18.59 -   23.59 pin_arm_c lp 3/2 [checker]
-   23.59 -   28.59 pin_arm_a lp 3/3
-   28.59 -   33.59 pin_arm_c lp 3/1 [checker]
-   33.59 -   36.59 pin_arm_c swage 3/1 [checker]
-   36.16 -   41.16 pin_arm_a lp 5/0
-   38.73 -   41.73 pin_arm_c swage 3/3 [checker]
-   41.16 -   46.16 pin_arm_b lp 5/2
-   42.83 -   45.83 pin_arm_a swage 3/0
-   46.16 -   51.16 pin_arm_c lp 5/3
-   48.27 -   51.27 pin_arm_a swage 3/2
-   51.16 -   56.16 pin_arm_b lp 5/1
-   52.84 -   57.84 pin_arm_a lp 4/0
-   56.16 -   59.16 pin_arm_b swage 5/1
-   57.84 -   62.84 pin_arm_c lp 4/2 [checker]
-   60.13 -   63.13 pin_arm_a swage 5/0
-   62.84 -   67.83 pin_arm_b lp 4/3 [checker]
-   65.25 -   68.25 pin_arm_c swage 5/2 [checker]
-   67.83 -   72.83 pin_arm_a lp 4/1
-   70.13 -   73.13 pin_arm_b swage 5/3
-   72.83 -   75.83 pin_arm_a swage 4/1
-   72.83 -   75.83 pin_arm_c swage 4/3
-   74.81 -   77.81 pin_arm_b swage 4/2
-   77.61 -   80.61 pin_arm_a swage 4/0

## Stage 3, free: 48.76 s

-    1.38 -    6.38 pin_arm_a lp 6/0
-    2.73 -    7.73 pin_arm_b lp 8/0
-    3.42 -    8.42 pin_arm_c lp 7/0 [checker]
-    8.68 -   13.68 pin_arm_a lp 6/2
-    9.64 -   14.64 pin_arm_b lp 8/2
-   10.19 -   15.19 pin_arm_c lp 7/2 [checker]
-   15.56 -   20.56 pin_arm_a lp 6/3
-   16.30 -   21.30 pin_arm_b lp 8/3
-   17.32 -   22.32 pin_arm_c lp 7/3
-   22.86 -   27.86 pin_arm_a lp 6/1
-   23.18 -   28.18 pin_arm_b lp 7/1
-   23.91 -   28.91 pin_arm_c lp 8/1
-   28.91 -   31.91 pin_arm_c swage 8/1
-   29.87 -   32.87 pin_arm_b swage 8/0
-   30.09 -   33.09 pin_arm_a swage 7/1
-   33.50 -   36.50 pin_arm_c swage 7/3
-   33.99 -   36.99 pin_arm_b swage 7/2
-   34.41 -   37.41 pin_arm_a swage 6/3
-   38.55 -   41.55 pin_arm_c swage 6/0 [checker]
-   38.87 -   41.87 pin_arm_b swage 8/2
-   39.30 -   42.30 pin_arm_a swage 6/2
-   43.39 -   46.39 pin_arm_a swage 7/0
-   43.52 -   46.52 pin_arm_b swage 8/3
-   44.10 -   47.10 pin_arm_c swage 6/1

## Stage 3, as set: 81.11 s

-   13.66 -   18.66 pin_arm_c lp 6/0 [checker]
-   18.66 -   23.66 pin_arm_b lp 6/2
-   23.66 -   28.66 pin_arm_a lp 6/3
-   28.66 -   33.66 pin_arm_c lp 6/1
-   31.28 -   36.28 pin_arm_a lp 7/0
-   36.21 -   39.21 pin_arm_c swage 6/0 [checker]
-   36.28 -   41.28 pin_arm_b lp 7/2
-   39.21 -   42.21 pin_arm_a swage 6/1
-   41.28 -   46.28 pin_arm_c lp 7/3
-   46.28 -   51.28 pin_arm_a lp 7/1
-   47.65 -   52.65 pin_arm_b lp 8/0
-   52.65 -   57.65 pin_arm_c lp 8/2 [checker]
-   53.77 -   56.77 pin_arm_b swage 7/2
-   56.77 -   59.77 pin_arm_a swage 7/1
-   58.92 -   63.92 pin_arm_b lp 8/3
-   61.55 -   64.55 pin_arm_a swage 7/0
-   63.92 -   68.92 pin_arm_c lp 8/1
-   65.54 -   68.54 pin_arm_b swage 7/3
-   66.43 -   69.43 pin_arm_a swage 6/3
-   68.92 -   71.92 pin_arm_c swage 8/1
-   69.95 -   72.95 pin_arm_b swage 8/2
-   71.31 -   74.31 pin_arm_a swage 6/2
-   74.20 -   77.20 pin_arm_c swage 8/3
-   74.86 -   77.86 pin_arm_b swage 8/0
