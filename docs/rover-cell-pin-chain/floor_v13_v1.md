Chain (task 251): V1: lp h0 then h2 in series, then h3 and h1 in any order and at once; swages after all four lp.

# rover_cell_v13, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 47.85, bound 29.72, gap 18.13 | 118.99 (proven) | 0; 0 (-; -) | pin_arm_a 34 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 47.41, bound 29.41, gap 18.00 | 91.34 (proven) | 0; 0 (-; -) | pin_arm_a 34 s process; last step pin_arm_c swage 3/0 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 48.69, bound 30.25, gap 18.44 | 81.33 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_c swage 6/3 | 0.00 (pin_arm_a) | 32.00 |

Sum free: 143.95 (bound 89.39)

Sum as set: 291.66 (bound 291.66)

Sum process bound: 96.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 47.85 s

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.09 -    7.09 pin_arm_a lp 1/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    8.82 -   13.82 pin_arm_c lp 0/2 [checker]
-    9.02 -   14.02 pin_arm_a lp 1/2
-    9.76 -   14.76 pin_arm_b lp 2/2
-   15.71 -   20.71 pin_arm_c lp 1/3
-   15.83 -   20.83 pin_arm_a lp 2/1
-   17.00 -   22.00 pin_arm_b lp 2/3
-   22.00 -   25.00 pin_arm_b swage 2/3
-   22.38 -   27.38 pin_arm_c lp 0/1 [checker]
-   22.95 -   27.95 pin_arm_a lp 0/3
-   26.73 -   29.73 pin_arm_b swage 2/0
-   27.95 -   30.95 pin_arm_a swage 0/3
-   27.95 -   30.95 pin_arm_c swage 0/1 [checker]
-   31.73 -   34.73 pin_arm_b swage 2/1
-   32.42 -   37.42 pin_arm_a lp 1/1
-   32.57 -   35.57 pin_arm_c swage 0/2 [checker]
-   37.42 -   40.42 pin_arm_a swage 1/1
-   37.42 -   40.42 pin_arm_b swage 1/2
-   37.46 -   40.46 pin_arm_c swage 1/3
-   42.09 -   45.09 pin_arm_a swage 1/0
-   42.71 -   45.71 pin_arm_c swage 0/0 [checker]
-   43.10 -   46.10 pin_arm_b swage 2/2

## Stage 1, as set: 118.99 s

-   45.76 -   50.76 pin_arm_c lp 0/0 [checker]
-   50.76 -   55.76 pin_arm_a lp 0/2
-   55.76 -   60.76 pin_arm_c lp 0/1 [checker]
-   57.44 -   62.44 pin_arm_a lp 0/3
-   62.44 -   65.44 pin_arm_a swage 0/3
-   62.44 -   65.44 pin_arm_c swage 0/2 [checker]
-   67.26 -   70.26 pin_arm_a swage 0/1
-   72.07 -   75.07 pin_arm_a swage 0/0
-   77.01 -   82.01 pin_arm_a lp 2/0
-   82.01 -   87.01 pin_arm_b lp 2/2
-   87.01 -   92.01 pin_arm_a lp 2/1
-   87.01 -   92.01 pin_arm_c lp 2/3
-   92.01 -   95.01 pin_arm_a swage 2/1
-   92.01 -   95.01 pin_arm_b swage 2/2
-   94.25 -   99.25 pin_arm_c lp 1/0 [checker]
-   96.94 -   99.94 pin_arm_a swage 2/0
-   99.25 -  104.25 pin_arm_b lp 1/2
-  104.25 -  109.25 pin_arm_a lp 1/1
-  104.25 -  109.25 pin_arm_c lp 1/3
-  106.61 -  109.61 pin_arm_b swage 2/3
-  109.25 -  112.25 pin_arm_a swage 1/1
-  109.25 -  112.25 pin_arm_c swage 1/3
-  111.93 -  114.93 pin_arm_b swage 1/2
-  113.91 -  116.91 pin_arm_a swage 1/0

## Stage 2, free: 47.41 s

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    2.24 -    7.24 pin_arm_b lp 5/0
-    7.66 -   12.66 pin_arm_a lp 3/2
-    8.90 -   13.90 pin_arm_b lp 4/2
-   10.48 -   15.48 pin_arm_c lp 5/2 [checker]
-   14.79 -   19.79 pin_arm_a lp 3/1
-   15.74 -   20.74 pin_arm_b lp 5/3
-   17.10 -   22.10 pin_arm_c lp 5/1 [checker]
-   21.33 -   26.33 pin_arm_a lp 3/3
-   22.10 -   25.10 pin_arm_b swage 5/3
-   22.10 -   25.10 pin_arm_c swage 5/1 [checker]
-   26.33 -   29.33 pin_arm_a swage 3/3
-   26.68 -   29.68 pin_arm_b swage 5/0
-   26.72 -   29.72 pin_arm_c swage 5/2 [checker]
-   30.83 -   35.83 pin_arm_a lp 4/1
-   31.96 -   36.96 pin_arm_b lp 4/3 [checker]
-   32.86 -   35.86 pin_arm_c swage 3/1 [checker]
-   36.96 -   39.96 pin_arm_a swage 4/1
-   36.96 -   39.96 pin_arm_b swage 4/3 [checker]
-   37.48 -   40.48 pin_arm_c swage 3/2 [checker]
-   41.89 -   44.89 pin_arm_a swage 4/0
-   42.15 -   45.15 pin_arm_b swage 4/2
-   42.37 -   45.37 pin_arm_c swage 3/0 [checker]

## Stage 2, as set: 91.34 s

-   15.22 -   20.22 pin_arm_a lp 3/0
-   20.22 -   25.22 pin_arm_c lp 3/2 [checker]
-   25.22 -   30.22 pin_arm_a lp 3/3
-   26.84 -   31.84 pin_arm_c lp 3/1 [checker]
-   32.43 -   35.43 pin_arm_a swage 3/0
-   37.56 -   40.56 pin_arm_a swage 3/1
-   42.10 -   45.10 pin_arm_a swage 3/3
-   46.50 -   51.50 pin_arm_b lp 5/0
-   47.15 -   50.15 pin_arm_a swage 3/2
-   51.50 -   56.50 pin_arm_c lp 5/2 [checker]
-   56.50 -   61.50 pin_arm_b lp 5/3
-   58.12 -   63.12 pin_arm_c lp 5/1 [checker]
-   63.12 -   66.12 pin_arm_a swage 5/0
-   63.74 -   66.74 pin_arm_b swage 5/2
-   66.98 -   71.98 pin_arm_c lp 4/0 [checker]
-   68.05 -   71.05 pin_arm_a swage 5/1
-   71.98 -   76.98 pin_arm_b lp 4/2
-   76.98 -   81.98 pin_arm_a lp 4/1
-   76.98 -   81.98 pin_arm_c lp 4/3
-   78.83 -   81.83 pin_arm_b swage 5/3
-   81.98 -   84.98 pin_arm_a swage 4/1
-   81.98 -   84.98 pin_arm_c swage 4/3
-   83.63 -   86.63 pin_arm_b swage 4/2
-   86.91 -   89.91 pin_arm_a swage 4/0

## Stage 3, free: 48.69 s

-    1.45 -    6.45 pin_arm_a lp 6/0
-    2.80 -    7.80 pin_arm_b lp 8/0
-    3.49 -    8.49 pin_arm_c lp 7/0 [checker]
-    8.90 -   13.90 pin_arm_a lp 6/2
-    9.86 -   14.86 pin_arm_b lp 8/2
-   10.38 -   15.38 pin_arm_c lp 7/2 [checker]
-   15.93 -   20.93 pin_arm_a lp 6/3
-   16.57 -   21.57 pin_arm_b lp 8/1
-   17.50 -   22.50 pin_arm_c lp 8/3
-   22.50 -   25.50 pin_arm_b swage 8/1
-   22.50 -   25.50 pin_arm_c swage 8/3
-   23.38 -   28.38 pin_arm_a lp 6/1
-   27.24 -   32.24 pin_arm_b lp 7/3
-   27.63 -   32.63 pin_arm_c lp 7/1 [checker]
-   28.38 -   31.38 pin_arm_a swage 6/1
-   32.63 -   35.63 pin_arm_b swage 7/3
-   32.63 -   35.63 pin_arm_c swage 7/1 [checker]
-   33.42 -   36.42 pin_arm_a swage 7/0
-   37.25 -   40.25 pin_arm_c swage 7/2 [checker]
-   37.66 -   40.66 pin_arm_a swage 6/2
-   37.80 -   40.80 pin_arm_b swage 8/0
-   42.82 -   45.82 pin_arm_b swage 8/2
-   43.12 -   46.12 pin_arm_a swage 6/0
-   43.26 -   46.26 pin_arm_c swage 6/3

## Stage 3, as set: 81.33 s

-   15.81 -   20.81 pin_arm_a lp 6/0
-   20.81 -   25.81 pin_arm_b lp 6/2
-   25.81 -   30.81 pin_arm_a lp 6/1
-   28.04 -   33.04 pin_arm_b lp 6/3 [checker]
-   33.04 -   36.04 pin_arm_c swage 6/0 [checker]
-   33.90 -   38.90 pin_arm_a lp 7/0
-   38.90 -   43.90 pin_arm_c lp 7/2 [checker]
-   43.90 -   48.90 pin_arm_a lp 7/1
-   43.90 -   48.90 pin_arm_b lp 7/3
-   48.90 -   51.90 pin_arm_c swage 7/3
-   48.90 -   51.90 pin_arm_a swage 7/1
-   52.45 -   57.45 pin_arm_b lp 8/0
-   53.38 -   56.38 pin_arm_a swage 6/3
-   57.45 -   62.45 pin_arm_c lp 8/2 [checker]
-   58.72 -   61.72 pin_arm_b swage 7/2
-   58.83 -   61.83 pin_arm_a swage 6/1
-   63.45 -   68.45 pin_arm_b lp 8/1
-   63.87 -   66.87 pin_arm_a swage 6/2
-   64.62 -   69.62 pin_arm_c lp 8/3
-   68.11 -   71.11 pin_arm_a swage 7/0
-   69.62 -   72.62 pin_arm_c swage 8/3
-   70.26 -   73.26 pin_arm_b swage 8/0
-   75.03 -   78.03 pin_arm_c swage 8/1
-   75.28 -   78.28 pin_arm_b swage 8/2
