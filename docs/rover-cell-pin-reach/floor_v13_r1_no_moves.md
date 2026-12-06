# rover_cell_v13, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; every pin-arm move 0 s

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 37.15, bound 27.86, gap 9.29 | 121.25 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 1/3 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 37.15, bound 27.86, gap 9.29 | 93.99 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 4/3 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 37.15, bound 27.64, gap 9.50 | 79.46 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 6/0 | 0.00 (pin_arm_a) | 32.00 |

Sum free: 111.44 (bound 83.35)

Sum as set: 294.70 (bound 294.70)

Sum process bound: 96.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 37.15 s

-    0.37 -    5.37 pin_arm_a lp 1/0
-    0.37 -    5.37 pin_arm_b lp 2/0
-    0.37 -    5.37 pin_arm_c lp 0/0 [checker]
-    6.06 -   11.06 pin_arm_c lp 0/2 [checker]
-    6.11 -   11.11 pin_arm_a lp 1/2
-    6.11 -   11.11 pin_arm_b lp 2/2
-   11.75 -   16.75 pin_arm_c lp 1/3
-   11.84 -   16.84 pin_arm_a lp 0/3
-   11.84 -   16.84 pin_arm_b lp 2/3
-   17.44 -   22.44 pin_arm_c lp 0/1 [checker]
-   17.58 -   22.58 pin_arm_a lp 1/1
-   17.58 -   22.58 pin_arm_b lp 2/1
-   22.44 -   25.44 pin_arm_c swage 0/1 [checker]
-   22.58 -   25.58 pin_arm_a swage 1/1
-   22.58 -   25.58 pin_arm_b swage 2/1
-   26.13 -   29.13 pin_arm_c swage 1/0 [checker]
-   26.27 -   29.27 pin_arm_b swage 2/3
-   26.31 -   29.31 pin_arm_a swage 0/3
-   29.82 -   32.82 pin_arm_c swage 2/0 [checker]
-   29.97 -   32.97 pin_arm_b swage 1/2
-   30.05 -   33.05 pin_arm_a swage 0/2
-   33.51 -   36.51 pin_arm_c swage 0/0 [checker]
-   33.66 -   36.66 pin_arm_b swage 2/2
-   33.78 -   36.78 pin_arm_a swage 1/3

## Stage 1, as set: 121.25 s

-   45.76 -   50.76 pin_arm_c lp 0/0 [checker]
-   51.45 -   56.45 pin_arm_c lp 0/2 [checker]
-   57.14 -   62.14 pin_arm_c lp 0/3 [checker]
-   62.83 -   67.83 pin_arm_c lp 0/1 [checker]
-   68.52 -   71.52 pin_arm_c swage 0/3 [checker]
-   72.21 -   75.21 pin_arm_c swage 0/2 [checker]
-   75.90 -   78.90 pin_arm_c swage 0/0 [checker]
-   77.01 -   82.01 pin_arm_b lp 2/0
-   82.74 -   87.74 pin_arm_b lp 2/2
-   87.74 -   92.74 pin_arm_c lp 2/3
-   92.74 -   97.74 pin_arm_a lp 2/1
-   94.25 -   99.25 pin_arm_c lp 1/0 [checker]
-   97.74 -  100.74 pin_arm_b swage 2/2
-   99.25 -  104.25 pin_arm_a lp 1/2
-   99.94 -  102.94 pin_arm_c swage 2/1 [checker]
-  103.63 -  106.63 pin_arm_c swage 2/0 [checker]
-  104.25 -  109.25 pin_arm_b lp 1/3 [checker]
-  107.32 -  110.32 pin_arm_c swage 0/1 [checker]
-  109.25 -  114.25 pin_arm_a lp 1/1
-  109.98 -  112.98 pin_arm_b swage 2/3
-  114.25 -  117.25 pin_arm_a swage 1/1
-  114.25 -  117.25 pin_arm_b swage 1/2
-  114.25 -  117.25 pin_arm_c swage 1/0 [checker]
-  117.94 -  120.94 pin_arm_c swage 1/3

## Stage 2, free: 37.15 s

-    0.37 -    5.37 pin_arm_a lp 4/0
-    0.37 -    5.37 pin_arm_b lp 5/0
-    0.37 -    5.37 pin_arm_c lp 3/0 [checker]
-    6.06 -   11.06 pin_arm_c lp 3/2 [checker]
-    6.11 -   11.11 pin_arm_a lp 4/2
-    6.11 -   11.11 pin_arm_b lp 5/2
-   11.75 -   16.75 pin_arm_c lp 4/3
-   11.84 -   16.84 pin_arm_a lp 3/3
-   11.84 -   16.84 pin_arm_b lp 5/3
-   17.44 -   22.44 pin_arm_c lp 3/1 [checker]
-   17.58 -   22.58 pin_arm_a lp 4/1
-   17.58 -   22.58 pin_arm_b lp 5/1
-   22.44 -   25.44 pin_arm_c swage 3/1 [checker]
-   22.58 -   25.58 pin_arm_a swage 4/1
-   22.58 -   25.58 pin_arm_b swage 5/1
-   26.13 -   29.13 pin_arm_c swage 4/0 [checker]
-   26.27 -   29.27 pin_arm_b swage 5/3
-   26.31 -   29.31 pin_arm_a swage 3/3
-   29.82 -   32.82 pin_arm_c swage 5/0 [checker]
-   29.97 -   32.97 pin_arm_b swage 4/2
-   30.05 -   33.05 pin_arm_a swage 3/2
-   33.51 -   36.51 pin_arm_c swage 3/0 [checker]
-   33.66 -   36.66 pin_arm_b swage 5/2
-   33.78 -   36.78 pin_arm_a swage 4/3

## Stage 2, as set: 93.99 s

-   15.22 -   20.22 pin_arm_c lp 3/0 [checker]
-   20.22 -   25.22 pin_arm_a lp 3/2
-   25.22 -   30.22 pin_arm_c lp 3/3 [checker]
-   30.22 -   35.22 pin_arm_a lp 3/1
-   35.22 -   38.22 pin_arm_c swage 3/0 [checker]
-   35.95 -   38.95 pin_arm_a swage 3/3
-   39.69 -   42.69 pin_arm_a swage 3/1
-   46.50 -   51.50 pin_arm_a lp 5/0
-   51.50 -   56.50 pin_arm_b lp 5/2
-   56.50 -   61.50 pin_arm_c lp 5/3
-   61.50 -   66.50 pin_arm_b lp 5/1
-   66.50 -   69.50 pin_arm_c swage 5/2 [checker]
-   66.98 -   71.98 pin_arm_a lp 4/0
-   67.24 -   70.24 pin_arm_b swage 5/0
-   70.19 -   73.19 pin_arm_c swage 5/3
-   71.98 -   76.98 pin_arm_b lp 4/2
-   76.98 -   81.98 pin_arm_c lp 4/3
-   77.72 -   80.72 pin_arm_b swage 5/1
-   81.98 -   86.98 pin_arm_a lp 4/1
-   82.68 -   85.68 pin_arm_c swage 3/2 [checker]
-   86.98 -   89.98 pin_arm_b swage 4/3 [checker]
-   86.98 -   89.98 pin_arm_c swage 4/1
-   87.72 -   90.72 pin_arm_a swage 4/2
-   90.67 -   93.67 pin_arm_c swage 4/0 [checker]

## Stage 3, free: 37.15 s

-    0.37 -    5.37 pin_arm_a lp 6/0
-    0.37 -    5.37 pin_arm_b lp 7/0
-    0.37 -    5.37 pin_arm_c lp 8/0 [checker]
-    6.06 -   11.06 pin_arm_c lp 7/2 [checker]
-    6.11 -   11.11 pin_arm_a lp 6/2
-    6.11 -   11.11 pin_arm_b lp 8/2
-   11.76 -   16.75 pin_arm_c lp 8/3
-   11.84 -   16.84 pin_arm_a lp 6/3
-   11.84 -   16.84 pin_arm_b lp 7/3
-   17.45 -   22.45 pin_arm_c lp 8/1
-   17.58 -   22.58 pin_arm_a lp 6/1
-   17.58 -   22.58 pin_arm_b lp 7/1
-   22.45 -   25.45 pin_arm_c swage 8/1
-   22.58 -   25.58 pin_arm_a swage 6/1
-   22.58 -   25.58 pin_arm_b swage 7/1
-   26.14 -   29.14 pin_arm_c swage 8/3
-   26.27 -   29.27 pin_arm_b swage 6/2
-   26.31 -   29.31 pin_arm_a swage 7/0
-   29.82 -   32.83 pin_arm_c swage 8/0 [checker]
-   29.97 -   32.97 pin_arm_b swage 7/2
-   30.05 -   33.05 pin_arm_a swage 6/3
-   33.52 -   36.52 pin_arm_c swage 8/2 [checker]
-   33.66 -   36.66 pin_arm_b swage 7/3
-   33.78 -   36.78 pin_arm_a swage 6/0

## Stage 3, as set: 79.46 s

-   15.81 -   20.81 pin_arm_c lp 6/0 [checker]
-   21.50 -   26.50 pin_arm_c lp 6/2 [checker]
-   26.50 -   31.50 pin_arm_a lp 6/3
-   31.50 -   36.50 pin_arm_c lp 6/1
-   33.90 -   38.90 pin_arm_a lp 7/0
-   37.19 -   40.19 pin_arm_c swage 6/2 [checker]
-   40.88 -   45.88 pin_arm_c lp 7/2 [checker]
-   45.88 -   50.88 pin_arm_b lp 7/3
-   46.57 -   49.57 pin_arm_c swage 6/0 [checker]
-   50.26 -   53.26 pin_arm_c swage 6/3
-   50.88 -   55.88 pin_arm_a lp 7/1
-   52.45 -   57.45 pin_arm_b lp 8/0
-   56.61 -   59.61 pin_arm_a swage 6/1
-   57.45 -   62.45 pin_arm_c lp 8/2 [checker]
-   58.19 -   61.19 pin_arm_b swage 7/2
-   60.35 -   63.35 pin_arm_a swage 7/1
-   62.45 -   67.45 pin_arm_b lp 8/3
-   63.14 -   66.14 pin_arm_c swage 7/0 [checker]
-   67.45 -   72.45 pin_arm_c lp 8/1
-   68.19 -   71.19 pin_arm_b swage 7/3
-   72.45 -   75.45 pin_arm_b swage 8/2
-   72.45 -   75.45 pin_arm_c swage 8/1
-   76.14 -   79.14 pin_arm_c swage 8/3
-   76.14 -   79.14 pin_arm_b swage 8/0
