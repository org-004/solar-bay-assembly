# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; every pin-arm move 0 s

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 2 workers, interleaved, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 37.15, bound 28.36, gap 8.78 | 120.59 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 1/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 37.15, bound 28.36, gap 8.78 | 94.10 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 4/2 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 31.08 (proven) | 61.91 (proven) | 0; 0 (-; -) | pin_arm_c 24 s process; last step pin_arm_b swage 7/0 | 0.00 (pin_arm_a) | 21.33 |

Sum free: 105.37 (bound 87.80)

Sum as set: 276.60 (bound 276.60)

Sum process bound: 85.33

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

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

## Stage 1, as set: 120.59 s

-   45.76 -   50.76 pin_arm_a lp 0/0
-   50.76 -   55.76 pin_arm_c lp 0/2 [checker]
-   55.76 -   60.76 pin_arm_a lp 0/3
-   60.76 -   65.76 pin_arm_c lp 0/1 [checker]
-   65.76 -   68.76 pin_arm_a swage 0/0
-   66.45 -   69.45 pin_arm_c swage 0/2 [checker]
-   70.14 -   73.14 pin_arm_c swage 0/3 [checker]
-   76.35 -   81.35 pin_arm_a lp 2/0
-   81.35 -   86.35 pin_arm_c lp 2/2 [checker]
-   86.35 -   91.35 pin_arm_b lp 2/3
-   87.04 -   90.04 pin_arm_c swage 0/1 [checker]
-   91.35 -   96.35 pin_arm_c lp 2/1 [checker]
-   93.59 -   98.59 pin_arm_a lp 1/0
-   96.35 -   99.35 pin_arm_b swage 2/3
-   98.59 -  103.59 pin_arm_c lp 1/2 [checker]
-   99.33 -  102.33 pin_arm_a swage 2/1
-  100.05 -  103.05 pin_arm_b swage 2/0
-  103.59 -  108.59 pin_arm_a lp 1/3
-  104.28 -  107.28 pin_arm_c swage 2/2 [checker]
-  108.59 -  113.59 pin_arm_c lp 1/1
-  113.59 -  116.59 pin_arm_a swage 1/3
-  113.59 -  116.59 pin_arm_b swage 1/2
-  113.59 -  116.59 pin_arm_c swage 1/1
-  117.28 -  120.28 pin_arm_c swage 1/0 [checker]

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

## Stage 2, as set: 94.10 s

-   15.22 -   20.22 pin_arm_a lp 3/0
-   20.22 -   25.22 pin_arm_c lp 3/2 [checker]
-   25.22 -   30.22 pin_arm_a lp 3/3
-   30.22 -   35.22 pin_arm_c lp 3/1 [checker]
-   35.22 -   38.22 pin_arm_a swage 3/1
-   35.91 -   38.91 pin_arm_c swage 3/3 [checker]
-   38.95 -   41.95 pin_arm_a swage 3/0
-   39.60 -   42.60 pin_arm_c swage 3/2 [checker]
-   46.61 -   51.61 pin_arm_a lp 5/0
-   51.61 -   56.61 pin_arm_b lp 5/2
-   56.61 -   61.61 pin_arm_c lp 5/3
-   61.61 -   66.61 pin_arm_a lp 5/1
-   66.61 -   69.61 pin_arm_a swage 5/1
-   66.61 -   69.61 pin_arm_b swage 5/0
-   67.09 -   72.09 pin_arm_c lp 4/0 [checker]
-   70.31 -   73.31 pin_arm_b swage 5/3
-   72.09 -   77.09 pin_arm_a lp 4/2
-   72.78 -   75.78 pin_arm_c swage 5/2 [checker]
-   77.09 -   82.09 pin_arm_b lp 4/3 [checker]
-   82.09 -   87.09 pin_arm_a lp 4/1
-   87.09 -   90.09 pin_arm_b swage 4/2
-   87.09 -   90.09 pin_arm_c swage 4/0 [checker]
-   87.83 -   90.83 pin_arm_a swage 4/3
-   90.78 -   93.78 pin_arm_c swage 4/1

## Stage 3, free: 31.08 s

-    0.37 -    5.37 pin_arm_a lp 6/0
-    0.42 -    5.42 pin_arm_c lp 7/0 [checker]
-    5.37 -   10.37 pin_arm_b lp 6/2
-    6.11 -   11.11 pin_arm_c lp 7/2 [checker]
-   10.37 -   15.37 pin_arm_a lp 6/3
-   11.11 -   16.11 pin_arm_b lp 7/3
-   15.37 -   20.37 pin_arm_c lp 6/1
-   16.11 -   21.11 pin_arm_a lp 7/1
-   20.37 -   23.37 pin_arm_b swage 6/2
-   20.37 -   23.37 pin_arm_c swage 6/1
-   21.84 -   24.84 pin_arm_a swage 6/0
-   24.06 -   27.06 pin_arm_c swage 6/3
-   24.07 -   27.07 pin_arm_b swage 7/3
-   25.58 -   28.58 pin_arm_a swage 7/1
-   27.75 -   30.75 pin_arm_c swage 7/2 [checker]
-   27.76 -   30.76 pin_arm_b swage 7/0

## Stage 3, as set: 61.91 s

-   16.51 -   21.51 pin_arm_c lp 6/0 [checker]
-   21.51 -   26.51 pin_arm_b lp 6/2
-   27.24 -   32.24 pin_arm_b lp 6/3 [checker]
-   32.24 -   37.24 pin_arm_c lp 6/1
-   34.90 -   39.90 pin_arm_b lp 7/0
-   37.24 -   40.24 pin_arm_a swage 6/0
-   39.90 -   44.90 pin_arm_c lp 7/2 [checker]
-   40.64 -   43.64 pin_arm_b swage 6/3 [checker]
-   40.98 -   43.98 pin_arm_a swage 6/1
-   44.90 -   49.90 pin_arm_b lp 7/3
-   45.59 -   48.59 pin_arm_c swage 6/2 [checker]
-   49.90 -   54.90 pin_arm_c lp 7/1 [checker]
-   54.90 -   57.90 pin_arm_b swage 7/2
-   54.90 -   57.90 pin_arm_c swage 7/1 [checker]
-   57.11 -   60.11 pin_arm_a swage 7/0
-   58.59 -   61.59 pin_arm_c swage 7/3
