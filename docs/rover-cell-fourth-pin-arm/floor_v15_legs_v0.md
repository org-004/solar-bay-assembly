Chain (task 251): V0: the serial chain, lp h0, h2, h3, h1 in turn, swages after lp h1 (247).

# rover_cell_v15_legs, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 48.05, bound 33.57, gap 14.48 | 107.79 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 47.36, bound 33.23, gap 14.13 | 81.96 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_b swage 5/2 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 13.66, 7: 31.28, 8: 47.65 | 48.76, bound 33.23, gap 15.54 | 81.11, bound 79.19, gap 1.93 | 0; 0 (-; -) | pin_arm_b 32 s process; last step pin_arm_c swage 6/1 | 0.00 (pin_arm_a) | 32.00 |

Sum free: 144.18 (bound 100.03)

Sum as set: 270.86 (bound 268.94)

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
-   28.06 -   31.06 pin_arm_a swage 1/0
-   28.09 -   31.09 pin_arm_c swage 0/1 [checker]
-   28.76 -   31.76 pin_arm_b swage 2/1
-   32.58 -   35.58 pin_arm_a swage 1/1
-   33.06 -   36.06 pin_arm_c swage 0/0 [checker]
-   33.64 -   36.64 pin_arm_b swage 2/0
-   37.09 -   40.09 pin_arm_a swage 1/2
-   37.82 -   40.82 pin_arm_c swage 0/2 [checker]
-   38.26 -   41.26 pin_arm_b swage 2/3
-   41.74 -   44.74 pin_arm_a swage 0/3
-   42.59 -   45.59 pin_arm_c swage 1/3
-   43.34 -   46.34 pin_arm_b swage 2/2

## Stage 1, as set: 107.79 s

-   41.55 -   46.55 pin_arm_c lp 0/0 [checker]
-   46.55 -   51.55 pin_arm_a lp 0/2
-   51.55 -   56.55 pin_arm_c lp 0/3 [checker]
-   56.55 -   61.55 pin_arm_a lp 0/1
-   62.94 -   65.94 pin_arm_a swage 0/2
-   63.67 -   68.67 pin_arm_b lp 2/0
-   67.47 -   70.47 pin_arm_a swage 0/3
-   68.67 -   73.67 pin_arm_c lp 2/2 [checker]
-   71.88 -   74.88 pin_arm_a swage 0/0
-   73.67 -   78.67 pin_arm_b lp 2/3
-   76.54 -   79.54 pin_arm_a swage 0/1
-   78.28 -   83.28 pin_arm_c lp 1/0 [checker]
-   81.77 -   86.77 pin_arm_a lp 2/1
-   83.28 -   88.28 pin_arm_b lp 1/2
-   88.28 -   93.28 pin_arm_c lp 1/3
-   88.54 -   91.54 pin_arm_a swage 2/0
-   90.44 -   93.44 pin_arm_b swage 2/1
-   93.28 -   98.28 pin_arm_a lp 1/1
-   95.56 -   98.56 pin_arm_b swage 2/3
-   96.17 -   99.17 pin_arm_c swage 2/2 [checker]
-   98.28 -  101.28 pin_arm_a swage 1/1
-  100.85 -  103.85 pin_arm_b swage 1/3 [checker]
-  101.59 -  104.59 pin_arm_c swage 1/2 [checker]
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
-   21.77 -   26.77 pin_arm_a lp 3/1
-   22.93 -   27.93 pin_arm_c lp 4/1
-   23.54 -   28.54 pin_arm_b lp 5/1
-   26.77 -   29.77 pin_arm_a swage 3/1
-   27.93 -   30.93 pin_arm_c swage 4/1
-   28.54 -   31.54 pin_arm_b swage 5/1
-   32.28 -   35.28 pin_arm_a swage 4/3
-   32.93 -   35.93 pin_arm_c swage 3/3 [checker]
-   33.42 -   36.42 pin_arm_b swage 5/0
-   37.16 -   40.16 pin_arm_a swage 4/2
-   37.44 -   40.44 pin_arm_c swage 3/0 [checker]
-   37.89 -   40.89 pin_arm_b swage 5/3
-   42.20 -   45.20 pin_arm_c swage 3/2 [checker]
-   42.39 -   45.39 pin_arm_a swage 4/0
-   42.97 -   45.97 pin_arm_b swage 5/2

## Stage 2, as set: 81.96 s

-   13.60 -   18.59 pin_arm_a lp 3/0
-   18.60 -   23.60 pin_arm_c lp 3/2 [checker]
-   23.60 -   28.60 pin_arm_a lp 3/3
-   28.60 -   33.60 pin_arm_c lp 3/1 [checker]
-   33.60 -   36.60 pin_arm_a swage 3/0
-   33.60 -   36.60 pin_arm_c swage 3/1 [checker]
-   36.16 -   41.16 pin_arm_b lp 5/0
-   39.03 -   42.03 pin_arm_a swage 3/2
-   41.16 -   46.16 pin_arm_c lp 5/2 [checker]
-   43.92 -   46.92 pin_arm_a swage 3/3
-   46.16 -   51.16 pin_arm_b lp 5/3
-   52.84 -   57.84 pin_arm_c lp 4/0 [checker]
-   53.21 -   58.21 pin_arm_b lp 5/1
-   57.84 -   62.84 pin_arm_a lp 4/2
-   60.59 -   63.59 pin_arm_c swage 5/1 [checker]
-   62.84 -   67.83 pin_arm_b lp 4/3 [checker]
-   65.87 -   68.87 pin_arm_c swage 5/3
-   67.83 -   72.83 pin_arm_a lp 4/1
-   70.61 -   73.61 pin_arm_b swage 5/2
-   70.88 -   73.88 pin_arm_c swage 5/0 [checker]
-   72.83 -   75.83 pin_arm_a swage 4/1
-   75.91 -   78.91 pin_arm_b swage 4/2
-   76.50 -   79.50 pin_arm_c swage 4/3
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
-   29.84 -   32.84 pin_arm_b swage 7/2
-   30.16 -   33.16 pin_arm_a swage 6/3
-   33.50 -   36.50 pin_arm_c swage 7/3
-   33.95 -   36.95 pin_arm_b swage 8/0
-   34.49 -   37.49 pin_arm_a swage 7/1
-   38.55 -   41.55 pin_arm_c swage 6/0 [checker]
-   38.86 -   41.86 pin_arm_b swage 8/2
-   39.27 -   42.27 pin_arm_a swage 6/2
-   43.36 -   46.36 pin_arm_a swage 7/0
-   43.52 -   46.52 pin_arm_b swage 8/3
-   44.10 -   47.10 pin_arm_c swage 6/1

## Stage 3, as set: 81.11 s

-   13.66 -   18.66 pin_arm_c lp 6/0 [checker]
-   18.66 -   23.66 pin_arm_a lp 6/2
-   25.54 -   30.54 pin_arm_a lp 6/3
-   31.28 -   36.28 pin_arm_b lp 7/0
-   32.84 -   37.84 pin_arm_a lp 6/1
-   37.84 -   40.84 pin_arm_a swage 6/1
-   38.43 -   43.43 pin_arm_b lp 7/2
-   43.14 -   46.14 pin_arm_a swage 6/3
-   43.43 -   48.43 pin_arm_c lp 7/3
-   47.65 -   52.65 pin_arm_b lp 8/0
-   48.43 -   53.43 pin_arm_a lp 7/1
-   52.65 -   57.65 pin_arm_c lp 8/2 [checker]
-   53.77 -   56.77 pin_arm_b swage 7/2
-   55.21 -   58.21 pin_arm_a swage 7/0
-   58.92 -   63.92 pin_arm_b lp 8/3
-   59.30 -   62.30 pin_arm_a swage 6/2
-   63.92 -   68.92 pin_arm_c lp 8/1
-   64.08 -   67.08 pin_arm_a swage 7/1
-   65.54 -   68.54 pin_arm_b swage 7/3
-   68.92 -   71.92 pin_arm_c swage 8/1
-   69.64 -   72.64 pin_arm_a swage 6/0
-   70.47 -   73.47 pin_arm_b swage 8/0
-   74.20 -   77.20 pin_arm_c swage 8/3
-   75.38 -   78.38 pin_arm_b swage 8/2
