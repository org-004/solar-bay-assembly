Chain (task 251): V0: the serial chain, lp h0, h2, h3, h1 in turn, swages after lp h1 (247). R5: 188 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_50mm.json).

# rover_cell_v15_legs_m8, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 47.86, bound 33.63, gap 14.23 | 107.79 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 46.40, bound 33.20, gap 13.21 | 81.96 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 4/0 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2) | 6: 14.09, 7: 31.63 | 37.40 (proven) | 61.39 (proven) | 0; 0 (-; -) | pin_arm_a 24 s process; last step pin_arm_a swage 6/0 | 0.00 (pin_arm_a) | 21.33 |

Sum free: 131.67 (bound 104.23)

Sum as set: 251.14 (bound 251.14)

Sum process bound: 85.33

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 47.86 s

-    1.87 -    6.87 pin_arm_c lp 0/0 [checker]
-    2.02 -    7.02 pin_arm_a lp 1/0
-    2.25 -    7.25 pin_arm_b lp 2/0
-    8.63 -   13.63 pin_arm_c lp 0/2 [checker]
-    8.80 -   13.80 pin_arm_a lp 1/2
-    9.54 -   14.54 pin_arm_b lp 2/2
-   15.40 -   20.40 pin_arm_c lp 1/3
-   15.45 -   20.45 pin_arm_a lp 0/3
-   16.63 -   21.63 pin_arm_b lp 2/3
-   21.77 -   26.77 pin_arm_a lp 1/1
-   21.95 -   26.95 pin_arm_c lp 0/1 [checker]
-   23.67 -   28.67 pin_arm_b lp 2/1
-   26.77 -   29.77 pin_arm_a swage 1/1
-   26.95 -   29.95 pin_arm_c swage 0/1 [checker]
-   28.67 -   31.67 pin_arm_b swage 2/1
-   31.28 -   34.28 pin_arm_a swage 1/2
-   32.08 -   35.08 pin_arm_c swage 0/3 [checker]
-   33.45 -   36.45 pin_arm_b swage 2/0
-   36.06 -   39.06 pin_arm_a swage 1/3
-   37.05 -   40.05 pin_arm_c swage 0/2 [checker]
-   38.06 -   41.06 pin_arm_b swage 2/3
-   41.13 -   44.13 pin_arm_a swage 0/0
-   42.19 -   45.19 pin_arm_c swage 1/0 [checker]
-   43.15 -   46.15 pin_arm_b swage 2/2

## Stage 1, as set: 107.79 s

-   41.55 -   46.55 pin_arm_c lp 0/0 [checker]
-   46.55 -   51.55 pin_arm_a lp 0/2
-   51.55 -   56.55 pin_arm_c lp 0/3 [checker]
-   56.55 -   61.55 pin_arm_a lp 0/1
-   61.55 -   64.55 pin_arm_a swage 0/1
-   61.55 -   64.55 pin_arm_c swage 0/2 [checker]
-   63.67 -   68.67 pin_arm_b lp 2/0
-   66.22 -   69.22 pin_arm_a swage 0/3
-   68.67 -   73.67 pin_arm_c lp 2/2 [checker]
-   70.63 -   73.63 pin_arm_a swage 0/0
-   73.67 -   78.67 pin_arm_b lp 2/3
-   78.28 -   83.28 pin_arm_c lp 1/0 [checker]
-   78.67 -   83.67 pin_arm_a lp 2/1
-   83.28 -   88.28 pin_arm_b lp 1/2
-   83.67 -   86.67 pin_arm_a swage 2/1
-   85.33 -   88.33 pin_arm_c swage 2/3
-   88.28 -   93.28 pin_arm_a lp 1/3
-   90.84 -   93.84 pin_arm_b swage 2/2
-   93.28 -   98.28 pin_arm_c lp 1/1
-   96.14 -   99.14 pin_arm_b swage 2/0
-   98.28 -  101.28 pin_arm_a swage 1/1
-  100.57 -  103.57 pin_arm_c swage 1/3
-  101.30 -  104.30 pin_arm_b swage 1/2
-  102.80 -  105.80 pin_arm_a swage 1/0

## Stage 2, free: 46.40 s

-    1.38 -    6.38 pin_arm_a lp 4/0
-    1.87 -    6.87 pin_arm_c lp 3/0 [checker]
-    2.25 -    7.25 pin_arm_b lp 5/0
-    8.61 -   13.61 pin_arm_a lp 4/2
-    8.63 -   13.63 pin_arm_c lp 3/2 [checker]
-    8.87 -   13.87 pin_arm_b lp 5/2
-   15.38 -   20.38 pin_arm_a lp 3/3
-   15.64 -   20.64 pin_arm_c lp 4/3
-   15.70 -   20.70 pin_arm_b lp 5/3
-   21.72 -   26.72 pin_arm_a lp 4/1
-   22.39 -   27.39 pin_arm_b lp 5/1
-   22.65 -   27.65 pin_arm_c lp 3/1 [checker]
-   26.72 -   29.72 pin_arm_a swage 4/1
-   27.39 -   30.39 pin_arm_b swage 5/1
-   27.65 -   30.65 pin_arm_c swage 3/1 [checker]
-   31.61 -   34.61 pin_arm_a swage 4/2
-   32.07 -   35.07 pin_arm_b swage 5/3
-   32.15 -   35.15 pin_arm_c swage 3/2 [checker]
-   36.49 -   39.49 pin_arm_a swage 4/3
-   36.54 -   39.54 pin_arm_b swage 5/0
-   36.92 -   39.92 pin_arm_c swage 3/0 [checker]
-   41.16 -   44.16 pin_arm_b swage 5/2
-   41.42 -   44.42 pin_arm_c swage 3/3 [checker]
-   42.05 -   45.05 pin_arm_a swage 4/0

## Stage 2, as set: 81.96 s

-   13.60 -   18.59 pin_arm_c lp 3/0 [checker]
-   18.59 -   23.59 pin_arm_a lp 3/2
-   23.59 -   28.59 pin_arm_c lp 3/3 [checker]
-   28.59 -   33.59 pin_arm_a lp 3/1
-   33.59 -   36.59 pin_arm_a swage 3/1
-   36.16 -   41.16 pin_arm_c lp 5/0 [checker]
-   37.99 -   40.99 pin_arm_a swage 3/3
-   41.16 -   46.16 pin_arm_b lp 5/2
-   42.88 -   45.88 pin_arm_a swage 3/2
-   44.32 -   47.32 pin_arm_c swage 3/0 [checker]
-   47.99 -   52.99 pin_arm_b lp 5/3
-   52.84 -   57.84 pin_arm_c lp 4/0 [checker]
-   52.99 -   57.99 pin_arm_a lp 5/1
-   57.84 -   62.84 pin_arm_b lp 4/2
-   57.99 -   60.99 pin_arm_a swage 5/1
-   60.99 -   63.99 pin_arm_c swage 5/0 [checker]
-   62.84 -   67.83 pin_arm_a lp 4/3
-   64.73 -   67.73 pin_arm_b swage 5/2
-   67.83 -   72.83 pin_arm_c lp 4/1
-   69.56 -   72.56 pin_arm_b swage 5/3
-   72.83 -   75.83 pin_arm_a swage 4/1
-   75.12 -   78.12 pin_arm_c swage 4/3
-   75.70 -   78.70 pin_arm_b swage 4/2
-   77.61 -   80.61 pin_arm_a swage 4/0

## Stage 3, free: 37.40 s

-    2.23 -    7.22 pin_arm_a lp 7/0
-    2.69 -    7.69 pin_arm_c lp 6/0 [checker]
-    7.22 -   12.22 pin_arm_b lp 7/2
-    8.55 -   13.55 pin_arm_a lp 6/2
-   12.22 -   17.23 pin_arm_c lp 7/3
-   13.83 -   18.83 pin_arm_b lp 6/3 [checker]
-   17.23 -   22.23 pin_arm_a lp 7/1
-   20.25 -   25.25 pin_arm_c lp 6/1
-   22.23 -   25.23 pin_arm_b swage 7/3
-   22.23 -   25.23 pin_arm_a swage 7/1
-   25.25 -   28.25 pin_arm_c swage 6/1
-   27.13 -   30.13 pin_arm_b swage 7/2
-   27.19 -   30.19 pin_arm_a swage 7/0
-   30.53 -   33.53 pin_arm_c swage 6/3
-   32.19 -   35.19 pin_arm_b swage 6/2
-   32.57 -   35.57 pin_arm_a swage 6/0

## Stage 3, as set: 61.39 s

-   14.09 -   19.09 pin_arm_c lp 6/0 [checker]
-   19.09 -   24.09 pin_arm_a lp 6/2
-   24.09 -   29.09 pin_arm_b lp 6/3 [checker]
-   29.09 -   34.09 pin_arm_a lp 6/1
-   31.63 -   36.63 pin_arm_b lp 7/0
-   34.09 -   37.09 pin_arm_a swage 6/1
-   36.63 -   41.63 pin_arm_c lp 7/2 [checker]
-   38.87 -   41.87 pin_arm_a swage 6/0
-   41.63 -   46.63 pin_arm_b lp 7/3
-   44.05 -   47.05 pin_arm_c swage 6/2 [checker]
-   46.63 -   51.63 pin_arm_a lp 7/1
-   51.63 -   54.63 pin_arm_a swage 7/1
-   51.63 -   54.63 pin_arm_b swage 7/3
-   54.63 -   57.63 pin_arm_c swage 7/2 [checker]
-   55.71 -   58.71 pin_arm_a swage 6/3
-   56.25 -   59.25 pin_arm_b swage 7/0
