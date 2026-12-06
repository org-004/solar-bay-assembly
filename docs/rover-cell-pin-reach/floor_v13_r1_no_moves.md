# rover_cell_v13, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; every pin-arm move 0 s

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 2 workers, interleaved, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 37.15, bound 28.36, gap 8.79 | 121.25 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 1/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 37.15, bound 28.36, gap 8.79 | 93.99 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 4/2 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 37.15, bound 28.37, gap 8.78 | 79.46 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 6/2 | 0.00 (pin_arm_a) | 32.00 |

Sum free: 111.44 (bound 85.08)

Sum as set: 294.70 (bound 294.70)

Sum process bound: 96.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 37.15 s

-    0.37 -    5.37 pin_arm_a lp 0/0
-    0.37 -    5.37 pin_arm_b lp 2/0
-    0.37 -    5.37 pin_arm_c lp 1/0 [checker]
-    6.06 -   11.06 pin_arm_c lp 1/2 [checker]
-    6.11 -   11.11 pin_arm_a lp 0/2
-    6.11 -   11.11 pin_arm_b lp 2/2
-   11.75 -   16.75 pin_arm_c lp 0/3 [checker]
-   11.84 -   16.84 pin_arm_a lp 1/3
-   11.84 -   16.84 pin_arm_b lp 2/3
-   17.44 -   22.44 pin_arm_c lp 0/1 [checker]
-   17.58 -   22.58 pin_arm_a lp 1/1
-   17.58 -   22.58 pin_arm_b lp 2/1
-   22.44 -   25.44 pin_arm_c swage 0/1 [checker]
-   22.58 -   25.58 pin_arm_a swage 1/1
-   22.58 -   25.58 pin_arm_b swage 2/1
-   26.13 -   29.13 pin_arm_c swage 0/0 [checker]
-   26.27 -   29.27 pin_arm_b swage 2/3
-   26.31 -   29.31 pin_arm_a swage 0/2
-   29.82 -   32.82 pin_arm_c swage 0/3 [checker]
-   29.97 -   32.97 pin_arm_b swage 2/0
-   30.05 -   33.05 pin_arm_a swage 1/3
-   33.51 -   36.51 pin_arm_c swage 1/0 [checker]
-   33.66 -   36.66 pin_arm_b swage 2/2
-   33.78 -   36.78 pin_arm_a swage 1/2

## Stage 1, as set: 121.25 s

-   45.77 -   50.77 pin_arm_a lp 0/0
-   51.50 -   56.50 pin_arm_a lp 0/2
-   56.50 -   61.50 pin_arm_c lp 0/3 [checker]
-   62.19 -   67.19 pin_arm_c lp 0/1 [checker]
-   67.88 -   70.88 pin_arm_c swage 0/3 [checker]
-   71.57 -   74.57 pin_arm_c swage 0/0 [checker]
-   77.01 -   82.01 pin_arm_a lp 2/0
-   82.01 -   87.01 pin_arm_c lp 2/2 [checker]
-   82.74 -   85.74 pin_arm_a swage 0/2
-   87.01 -   92.01 pin_arm_b lp 2/3
-   92.75 -   97.75 pin_arm_b lp 2/1
-   94.25 -   99.25 pin_arm_c lp 1/0 [checker]
-   98.48 -  101.48 pin_arm_b swage 2/3
-   99.25 -  104.25 pin_arm_a lp 1/2
-   99.94 -  102.94 pin_arm_c swage 2/0 [checker]
-  102.17 -  105.17 pin_arm_b swage 2/1
-  104.25 -  109.25 pin_arm_c lp 1/3
-  108.68 -  111.68 pin_arm_b swage 2/2
-  109.25 -  114.25 pin_arm_a lp 1/1
-  109.94 -  112.94 pin_arm_c swage 0/1 [checker]
-  114.25 -  117.25 pin_arm_b swage 1/3 [checker]
-  114.25 -  117.25 pin_arm_c swage 1/1
-  115.19 -  118.19 pin_arm_a swage 1/0
-  117.94 -  120.94 pin_arm_c swage 1/2 [checker]

## Stage 2, free: 37.15 s

-    0.37 -    5.37 pin_arm_a lp 3/0
-    0.37 -    5.37 pin_arm_b lp 5/0
-    0.37 -    5.37 pin_arm_c lp 4/0 [checker]
-    6.06 -   11.06 pin_arm_c lp 4/2 [checker]
-    6.11 -   11.11 pin_arm_a lp 3/2
-    6.11 -   11.11 pin_arm_b lp 5/2
-   11.75 -   16.75 pin_arm_c lp 3/3 [checker]
-   11.84 -   16.84 pin_arm_a lp 4/3
-   11.84 -   16.84 pin_arm_b lp 5/3
-   17.44 -   22.44 pin_arm_c lp 3/1 [checker]
-   17.58 -   22.58 pin_arm_a lp 4/1
-   17.58 -   22.58 pin_arm_b lp 5/1
-   22.44 -   25.44 pin_arm_c swage 3/1 [checker]
-   22.58 -   25.58 pin_arm_a swage 4/1
-   22.58 -   25.58 pin_arm_b swage 5/1
-   26.13 -   29.13 pin_arm_c swage 3/0 [checker]
-   26.27 -   29.27 pin_arm_b swage 5/3
-   26.31 -   29.31 pin_arm_a swage 3/2
-   29.82 -   32.82 pin_arm_c swage 3/3 [checker]
-   29.97 -   32.97 pin_arm_b swage 5/0
-   30.05 -   33.05 pin_arm_a swage 4/3
-   33.51 -   36.51 pin_arm_c swage 4/0 [checker]
-   33.66 -   36.66 pin_arm_b swage 5/2
-   33.78 -   36.78 pin_arm_a swage 4/2

## Stage 2, as set: 93.99 s

-   15.22 -   20.22 pin_arm_a lp 3/0
-   20.22 -   25.22 pin_arm_c lp 3/2 [checker]
-   25.22 -   30.22 pin_arm_a lp 3/3
-   30.22 -   35.22 pin_arm_c lp 3/1 [checker]
-   35.22 -   38.22 pin_arm_a swage 3/3
-   35.91 -   38.91 pin_arm_c swage 3/0 [checker]
-   46.50 -   51.50 pin_arm_c lp 5/0 [checker]
-   52.19 -   57.19 pin_arm_c lp 5/2 [checker]
-   57.88 -   62.88 pin_arm_c lp 5/3
-   62.88 -   67.88 pin_arm_b lp 5/1
-   63.57 -   66.57 pin_arm_c swage 3/2 [checker]
-   66.98 -   71.98 pin_arm_a lp 4/0
-   67.26 -   70.26 pin_arm_c swage 3/1 [checker]
-   70.95 -   73.95 pin_arm_c swage 5/3
-   71.98 -   76.98 pin_arm_b lp 4/2
-   72.72 -   75.72 pin_arm_a swage 5/1
-   76.45 -   79.45 pin_arm_a swage 5/0
-   76.98 -   81.98 pin_arm_c lp 4/3
-   81.98 -   86.98 pin_arm_a lp 4/1
-   82.67 -   85.67 pin_arm_c swage 5/2 [checker]
-   86.98 -   89.98 pin_arm_b swage 4/2
-   86.98 -   89.98 pin_arm_c swage 4/1
-   87.72 -   90.72 pin_arm_a swage 4/0
-   90.67 -   93.67 pin_arm_c swage 4/3

## Stage 3, free: 37.15 s

-    0.37 -    5.37 pin_arm_a lp 6/0
-    0.37 -    5.37 pin_arm_b lp 7/0
-    0.37 -    5.37 pin_arm_c lp 8/0 [checker]
-    6.06 -   11.06 pin_arm_c lp 8/2 [checker]
-    6.11 -   11.11 pin_arm_a lp 6/2
-    6.11 -   11.11 pin_arm_b lp 7/2
-   11.75 -   16.75 pin_arm_c lp 8/3
-   11.84 -   16.84 pin_arm_a lp 6/3
-   11.84 -   16.84 pin_arm_b lp 7/3
-   17.44 -   22.44 pin_arm_c lp 8/1
-   17.58 -   22.58 pin_arm_a lp 6/1
-   17.58 -   22.58 pin_arm_b lp 7/1
-   22.44 -   25.44 pin_arm_c swage 8/1
-   22.58 -   25.58 pin_arm_a swage 6/1
-   22.58 -   25.58 pin_arm_b swage 7/1
-   26.18 -   29.18 pin_arm_c swage 8/2 [checker]
-   26.27 -   29.27 pin_arm_b swage 8/0
-   26.31 -   29.31 pin_arm_a swage 6/3
-   29.87 -   32.87 pin_arm_c swage 7/3
-   29.97 -   32.97 pin_arm_b swage 8/3
-   30.05 -   33.05 pin_arm_a swage 6/0
-   33.56 -   36.56 pin_arm_c swage 7/2 [checker]
-   33.66 -   36.66 pin_arm_b swage 7/0
-   33.78 -   36.78 pin_arm_a swage 6/2

## Stage 3, as set: 79.46 s

-   15.81 -   20.81 pin_arm_c lp 6/0 [checker]
-   20.81 -   25.81 pin_arm_b lp 6/2
-   25.81 -   30.81 pin_arm_c lp 6/3
-   30.81 -   35.81 pin_arm_a lp 6/1
-   33.90 -   38.90 pin_arm_b lp 7/0
-   35.81 -   38.81 pin_arm_a swage 6/1
-   35.81 -   38.81 pin_arm_c swage 6/0 [checker]
-   39.50 -   42.50 pin_arm_c swage 6/3
-   39.54 -   42.54 pin_arm_a swage 6/2
-   39.64 -   44.64 pin_arm_b lp 7/2
-   44.64 -   49.64 pin_arm_c lp 7/3
-   50.33 -   55.33 pin_arm_c lp 7/1 [checker]
-   52.45 -   57.45 pin_arm_b lp 8/0
-   55.33 -   58.33 pin_arm_a swage 7/0
-   57.45 -   62.45 pin_arm_c lp 8/2 [checker]
-   58.19 -   61.19 pin_arm_b swage 7/3
-   62.45 -   67.45 pin_arm_b lp 8/3
-   63.14 -   66.14 pin_arm_c swage 7/2 [checker]
-   67.45 -   72.45 pin_arm_c lp 8/1
-   68.19 -   71.19 pin_arm_b swage 7/1
-   72.45 -   75.45 pin_arm_b swage 8/2
-   72.45 -   75.45 pin_arm_c swage 8/1
-   76.14 -   79.14 pin_arm_c swage 8/3
-   76.14 -   79.14 pin_arm_b swage 8/0
