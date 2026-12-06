# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; every pin-arm move 0 s

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 37.15, bound 27.86, gap 9.29 | 120.59 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 1/3 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 37.15, bound 27.86, gap 9.29 | 94.10 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 4/3 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 31.08 (proven) | 61.91 (proven) | 0; 0 (-; -) | pin_arm_b 24 s process; last step pin_arm_b swage 7/2 | 0.00 (pin_arm_a) | 21.33 |

Sum free: 105.37 (bound 86.80)

Sum as set: 276.60 (bound 276.60)

Sum process bound: 85.33

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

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

## Stage 1, as set: 120.59 s

-   45.76 -   50.76 pin_arm_c lp 0/0 [checker]
-   51.45 -   56.45 pin_arm_c lp 0/2 [checker]
-   57.14 -   62.14 pin_arm_c lp 0/3 [checker]
-   62.83 -   67.83 pin_arm_c lp 0/1 [checker]
-   68.52 -   71.52 pin_arm_c swage 0/2 [checker]
-   72.21 -   75.21 pin_arm_c swage 0/1 [checker]
-   76.35 -   81.35 pin_arm_a lp 2/0
-   81.35 -   86.35 pin_arm_b lp 2/2
-   86.35 -   91.35 pin_arm_c lp 2/3
-   91.35 -   96.35 pin_arm_b lp 2/1
-   92.04 -   95.04 pin_arm_c swage 0/0 [checker]
-   93.59 -   98.59 pin_arm_a lp 1/0
-   96.35 -   99.35 pin_arm_c swage 2/2 [checker]
-   98.59 -  103.59 pin_arm_b lp 1/2
-   99.33 -  102.33 pin_arm_a swage 2/0
-  100.04 -  103.04 pin_arm_c swage 2/1 [checker]
-  103.59 -  108.59 pin_arm_a lp 1/3
-  103.73 -  106.73 pin_arm_c swage 2/3
-  108.59 -  113.59 pin_arm_c lp 1/1
-  109.33 -  112.33 pin_arm_a swage 0/3
-  113.59 -  116.59 pin_arm_a swage 1/0
-  113.59 -  116.59 pin_arm_b swage 1/2
-  113.59 -  116.59 pin_arm_c swage 1/1
-  117.28 -  120.28 pin_arm_c swage 1/3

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

## Stage 2, as set: 94.10 s

-   15.22 -   20.22 pin_arm_c lp 3/0 [checker]
-   20.91 -   25.91 pin_arm_c lp 3/2 [checker]
-   25.91 -   30.91 pin_arm_a lp 3/3
-   30.91 -   35.91 pin_arm_c lp 3/1 [checker]
-   35.91 -   38.91 pin_arm_a swage 3/2
-   39.64 -   42.64 pin_arm_a swage 3/0
-   46.61 -   51.61 pin_arm_a lp 5/0
-   51.61 -   56.61 pin_arm_c lp 5/2 [checker]
-   56.61 -   61.61 pin_arm_b lp 5/3
-   62.35 -   67.35 pin_arm_a lp 5/1
-   67.09 -   72.09 pin_arm_c lp 4/0 [checker]
-   67.35 -   70.35 pin_arm_b swage 5/2
-   68.08 -   71.08 pin_arm_a swage 5/0
-   72.09 -   77.09 pin_arm_a lp 4/2
-   72.78 -   75.78 pin_arm_c swage 5/3
-   76.47 -   79.47 pin_arm_c swage 3/1 [checker]
-   77.09 -   82.09 pin_arm_b lp 4/3 [checker]
-   80.16 -   83.16 pin_arm_c swage 3/3 [checker]
-   82.09 -   87.09 pin_arm_a lp 4/1
-   82.83 -   85.83 pin_arm_b swage 5/1
-   87.09 -   90.09 pin_arm_a swage 4/1
-   87.09 -   90.09 pin_arm_b swage 4/3 [checker]
-   87.09 -   90.09 pin_arm_c swage 4/0 [checker]
-   90.78 -   93.78 pin_arm_c swage 4/2 [checker]

## Stage 3, free: 31.08 s

-    0.37 -    5.37 pin_arm_a lp 6/0
-    0.37 -    5.37 pin_arm_b lp 7/0
-    5.37 -   10.37 pin_arm_c lp 6/2 [checker]
-    6.11 -   11.11 pin_arm_b lp 7/2
-   10.37 -   15.37 pin_arm_a lp 6/3
-   11.84 -   16.84 pin_arm_b lp 7/3
-   15.37 -   20.37 pin_arm_c lp 6/1
-   16.84 -   21.84 pin_arm_a lp 7/1
-   20.37 -   23.37 pin_arm_b swage 6/2
-   20.37 -   23.37 pin_arm_c swage 6/1
-   21.84 -   24.84 pin_arm_a swage 7/1
-   24.06 -   27.06 pin_arm_c swage 7/3
-   24.07 -   27.07 pin_arm_b swage 7/0
-   25.58 -   28.58 pin_arm_a swage 6/3
-   27.75 -   30.75 pin_arm_c swage 6/0 [checker]
-   27.76 -   30.76 pin_arm_b swage 7/2

## Stage 3, as set: 61.91 s

-   16.51 -   21.51 pin_arm_c lp 6/0 [checker]
-   21.51 -   26.51 pin_arm_a lp 6/2
-   26.51 -   31.51 pin_arm_b lp 6/3 [checker]
-   31.51 -   36.51 pin_arm_c lp 6/1
-   34.90 -   39.90 pin_arm_b lp 7/0
-   36.51 -   39.51 pin_arm_a swage 6/1
-   39.90 -   44.90 pin_arm_c lp 7/2 [checker]
-   40.64 -   43.64 pin_arm_b swage 6/2
-   44.90 -   49.90 pin_arm_b lp 7/3
-   45.59 -   48.59 pin_arm_c swage 6/0 [checker]
-   49.90 -   54.90 pin_arm_a lp 7/1
-   50.64 -   53.64 pin_arm_b swage 6/3 [checker]
-   54.90 -   57.90 pin_arm_a swage 7/1
-   54.90 -   57.90 pin_arm_b swage 7/0
-   54.90 -   57.90 pin_arm_c swage 7/3
-   58.59 -   61.59 pin_arm_c swage 7/2 [checker]
