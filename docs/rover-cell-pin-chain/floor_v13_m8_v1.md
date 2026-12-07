Chain (task 251): V1: lp h0 then h2 in series, then h3 and h1 in any order and at once; swages after all four lp.

# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 48.52, bound 29.55, gap 18.97 | 118.33 (proven) | 0; 0 (-; -) | pin_arm_a 34 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 46.87, bound 29.52, gap 17.35 | 91.46 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 4/0 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 35.81 (proven) | 59.83 (proven) | 0; 0 (-; -) | pin_arm_a 24 s process; last step pin_arm_a swage 7/0 | 0.00 (pin_arm_a) | 21.33 |

Sum free: 131.21 (bound 94.89)

Sum as set: 269.62 (bound 269.62)

Sum process bound: 85.33

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 48.52 s

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.09 -    7.09 pin_arm_a lp 1/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    8.57 -   13.57 pin_arm_a lp 0/2
-    9.68 -   14.68 pin_arm_c lp 1/2 [checker]
-    9.76 -   14.76 pin_arm_b lp 2/2
-   15.25 -   20.25 pin_arm_a lp 0/3
-   17.55 -   22.55 pin_arm_c lp 1/1
-   17.69 -   22.69 pin_arm_b lp 1/3 [checker]
-   22.06 -   27.06 pin_arm_a lp 0/1
-   22.69 -   25.69 pin_arm_b swage 1/3 [checker]
-   22.69 -   25.69 pin_arm_c swage 1/1
-   27.06 -   30.06 pin_arm_a swage 0/1
-   27.82 -   30.82 pin_arm_c swage 0/3 [checker]
-   27.99 -   30.99 pin_arm_b swage 1/2
-   32.44 -   35.44 pin_arm_c swage 0/0 [checker]
-   32.44 -   37.44 pin_arm_a lp 2/1
-   33.31 -   38.31 pin_arm_b lp 2/3
-   37.32 -   40.32 pin_arm_c swage 0/2 [checker]
-   38.31 -   41.31 pin_arm_a swage 2/1
-   38.31 -   41.31 pin_arm_b swage 2/3
-   42.58 -   45.58 pin_arm_c swage 1/0 [checker]
-   43.24 -   46.24 pin_arm_a swage 2/0
-   43.51 -   46.51 pin_arm_b swage 2/2

## Stage 1, as set: 118.33 s

-   45.76 -   50.76 pin_arm_c lp 0/0 [checker]
-   52.65 -   57.65 pin_arm_c lp 0/2 [checker]
-   57.65 -   62.65 pin_arm_a lp 0/3
-   59.27 -   64.27 pin_arm_c lp 0/1 [checker]
-   64.27 -   67.27 pin_arm_c swage 0/1 [checker]
-   69.52 -   72.52 pin_arm_c swage 0/3 [checker]
-   74.61 -   77.61 pin_arm_c swage 0/2 [checker]
-   76.35 -   81.35 pin_arm_a lp 2/0
-   79.49 -   82.49 pin_arm_c swage 0/0 [checker]
-   81.35 -   86.35 pin_arm_b lp 2/2
-   86.35 -   91.35 pin_arm_a lp 2/1
-   86.35 -   91.35 pin_arm_c lp 2/3
-   91.35 -   94.35 pin_arm_a swage 2/1
-   91.35 -   94.35 pin_arm_b swage 2/2
-   93.59 -   98.59 pin_arm_c lp 1/0 [checker]
-   96.28 -   99.28 pin_arm_a swage 2/0
-   98.59 -  103.59 pin_arm_b lp 1/2
-  103.59 -  108.59 pin_arm_a lp 1/1
-  103.59 -  108.59 pin_arm_c lp 1/3
-  105.95 -  108.95 pin_arm_b swage 2/3
-  108.59 -  111.59 pin_arm_a swage 1/1
-  108.59 -  111.59 pin_arm_c swage 1/3
-  111.28 -  114.28 pin_arm_b swage 1/2
-  113.26 -  116.26 pin_arm_a swage 1/0

## Stage 2, free: 46.87 s

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    2.31 -    7.31 pin_arm_b lp 5/0
-    8.82 -   13.82 pin_arm_c lp 3/2 [checker]
-    8.82 -   13.82 pin_arm_a lp 4/2
-    9.09 -   14.09 pin_arm_b lp 5/2
-   15.63 -   20.63 pin_arm_a lp 3/1
-   15.95 -   20.95 pin_arm_c lp 4/1
-   16.53 -   21.53 pin_arm_b lp 4/3 [checker]
-   21.53 -   24.53 pin_arm_b swage 4/3 [checker]
-   21.53 -   24.53 pin_arm_c swage 4/1
-   22.44 -   25.44 pin_arm_a swage 4/2
-   26.57 -   31.57 pin_arm_b lp 5/3
-   26.66 -   31.66 pin_arm_c lp 3/3 [checker]
-   27.48 -   32.48 pin_arm_a lp 5/1
-   31.66 -   34.66 pin_arm_c swage 3/3 [checker]
-   32.48 -   35.48 pin_arm_a swage 5/1
-   32.48 -   35.48 pin_arm_b swage 5/3
-   36.28 -   39.28 pin_arm_c swage 3/0 [checker]
-   37.06 -   40.06 pin_arm_b swage 5/0
-   38.20 -   41.20 pin_arm_a swage 3/2
-   41.37 -   44.37 pin_arm_c swage 3/1 [checker]
-   41.80 -   44.80 pin_arm_b swage 5/2
-   42.40 -   45.40 pin_arm_a swage 4/0

## Stage 2, as set: 91.46 s

-   15.22 -   20.22 pin_arm_a lp 3/0
-   22.80 -   27.80 pin_arm_a lp 3/2
-   27.80 -   32.80 pin_arm_c lp 3/1 [checker]
-   29.84 -   34.84 pin_arm_a lp 3/3
-   36.39 -   39.39 pin_arm_a swage 3/1
-   41.52 -   44.52 pin_arm_a swage 3/0
-   46.61 -   51.61 pin_arm_b lp 5/0
-   47.10 -   50.10 pin_arm_a swage 3/2
-   51.61 -   56.61 pin_arm_c lp 5/2 [checker]
-   56.61 -   61.61 pin_arm_a lp 5/1
-   56.61 -   61.61 pin_arm_b lp 5/3
-   61.61 -   64.61 pin_arm_b swage 5/3
-   61.61 -   64.61 pin_arm_c swage 5/0 [checker]
-   63.98 -   66.98 pin_arm_a swage 3/3
-   67.09 -   72.09 pin_arm_c lp 4/0 [checker]
-   69.36 -   72.36 pin_arm_a swage 5/1
-   72.09 -   77.09 pin_arm_b lp 4/2
-   77.09 -   82.09 pin_arm_a lp 4/1
-   77.09 -   82.09 pin_arm_c lp 4/3
-   79.14 -   82.14 pin_arm_b swage 5/2
-   82.09 -   85.09 pin_arm_a swage 4/1
-   82.09 -   85.09 pin_arm_c swage 4/3
-   84.16 -   87.16 pin_arm_b swage 4/2
-   87.02 -   90.02 pin_arm_a swage 4/0

## Stage 3, free: 35.81 s

-    2.29 -    7.29 pin_arm_a lp 7/0
-    2.76 -    7.76 pin_arm_c lp 6/0 [checker]
-    7.29 -   12.29 pin_arm_b lp 7/2
-    8.77 -   13.77 pin_arm_a lp 6/2
-   12.29 -   17.29 pin_arm_c lp 7/1 [checker]
-   14.04 -   19.04 pin_arm_b lp 6/3 [checker]
-   15.81 -   20.81 pin_arm_a lp 6/1
-   19.70 -   24.70 pin_arm_c lp 7/3
-   20.81 -   23.81 pin_arm_a swage 6/1
-   20.81 -   23.81 pin_arm_b swage 6/3 [checker]
-   24.70 -   27.70 pin_arm_c swage 7/3
-   25.52 -   28.52 pin_arm_b swage 7/2
-   25.84 -   28.84 pin_arm_a swage 6/2
-   29.87 -   32.87 pin_arm_c swage 6/0 [checker]
-   30.29 -   33.29 pin_arm_b swage 7/1
-   30.32 -   33.33 pin_arm_a swage 7/0

## Stage 3, as set: 59.83 s

-   16.51 -   21.51 pin_arm_a lp 6/0
-   21.51 -   26.51 pin_arm_b lp 6/2
-   26.51 -   31.51 pin_arm_a lp 6/1
-   26.51 -   31.51 pin_arm_c lp 6/3
-   31.51 -   34.51 pin_arm_a swage 6/1
-   33.63 -   36.63 pin_arm_c swage 6/0 [checker]
-   34.90 -   39.90 pin_arm_b lp 7/0
-   36.54 -   39.54 pin_arm_a swage 6/2
-   39.90 -   44.90 pin_arm_c lp 7/2 [checker]
-   44.90 -   49.90 pin_arm_a lp 7/1
-   44.90 -   49.90 pin_arm_b lp 7/3
-   49.90 -   52.90 pin_arm_a swage 7/1
-   49.90 -   52.90 pin_arm_b swage 7/3
-   52.16 -   55.16 pin_arm_c swage 7/2 [checker]
-   54.14 -   57.14 pin_arm_a swage 6/3
-   54.64 -   57.64 pin_arm_b swage 7/0
