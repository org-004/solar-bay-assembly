Chain (task 251): V1: lp h0 then h2 in series, then h3 and h1 in any order and at once; swages after all four lp.

# rover_cell_v15_legs_m8, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 46.87, bound 29.41, gap 17.47 | 103.38 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 46.19, bound 29.14, gap 17.05 | 76.96 (proven) | 0; 0 (-; -) | pin_arm_b 32 s process; last step pin_arm_a swage 3/2 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2) | 6: 14.09, 7: 31.63 | 35.21 (proven) | 56.39 (proven) | 0; 0 (-; -) | pin_arm_a 24 s process; last step pin_arm_a swage 6/2 | 0.00 (pin_arm_a) | 21.33 |

Sum free: 128.27 (bound 93.76)

Sum as set: 236.74 (bound 236.74)

Sum process bound: 85.33

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 46.87 s

-    1.87 -    6.87 pin_arm_c lp 0/0 [checker]
-    2.02 -    7.02 pin_arm_a lp 1/0
-    2.25 -    7.25 pin_arm_b lp 2/0
-    8.63 -   13.63 pin_arm_c lp 0/2 [checker]
-    8.80 -   13.80 pin_arm_a lp 1/2
-    9.54 -   14.54 pin_arm_b lp 2/2
-   15.46 -   20.46 pin_arm_a lp 2/1
-   15.60 -   20.60 pin_arm_c lp 0/3 [checker]
-   16.63 -   21.63 pin_arm_b lp 2/3
-   21.63 -   24.63 pin_arm_b swage 2/3
-   22.24 -   25.24 pin_arm_a swage 2/0
-   22.74 -   27.74 pin_arm_c lp 0/1 [checker]
-   26.69 -   31.69 pin_arm_a lp 1/1
-   26.92 -   31.92 pin_arm_b lp 1/3 [checker]
-   27.74 -   30.74 pin_arm_c swage 0/1 [checker]
-   31.92 -   34.92 pin_arm_a swage 1/1
-   31.92 -   34.92 pin_arm_b swage 1/3 [checker]
-   32.24 -   35.24 pin_arm_c swage 0/2 [checker]
-   36.44 -   39.44 pin_arm_a swage 1/2
-   36.60 -   39.60 pin_arm_b swage 2/1
-   37.00 -   40.00 pin_arm_c swage 0/0 [checker]
-   41.21 -   44.21 pin_arm_a swage 1/0
-   41.51 -   44.51 pin_arm_c swage 0/3 [checker]
-   42.16 -   45.16 pin_arm_b swage 2/2

## Stage 1, as set: 103.38 s

-   41.55 -   46.55 pin_arm_c lp 0/0 [checker]
-   46.55 -   51.55 pin_arm_a lp 0/2
-   51.55 -   56.55 pin_arm_c lp 0/3 [checker]
-   52.94 -   57.94 pin_arm_a lp 0/1
-   57.94 -   60.94 pin_arm_c swage 0/3 [checker]
-   59.56 -   62.56 pin_arm_a swage 0/2
-   63.67 -   68.67 pin_arm_b lp 2/0
-   63.95 -   66.95 pin_arm_a swage 0/1
-   68.61 -   71.61 pin_arm_a swage 0/0
-   68.67 -   73.67 pin_arm_c lp 2/2 [checker]
-   73.67 -   78.67 pin_arm_a lp 2/1
-   73.67 -   78.67 pin_arm_b lp 2/3
-   78.28 -   83.28 pin_arm_c lp 1/0 [checker]
-   78.67 -   81.67 pin_arm_b swage 2/3
-   79.10 -   82.10 pin_arm_a swage 2/1
-   83.88 -   88.88 pin_arm_b lp 1/2
-   83.88 -   86.88 pin_arm_a swage 2/0
-   88.88 -   93.88 pin_arm_a lp 1/1
-   88.88 -   93.88 pin_arm_c lp 1/3
-   91.44 -   94.44 pin_arm_b swage 2/2
-   93.88 -   96.88 pin_arm_a swage 1/1
-   97.15 -  100.15 pin_arm_c swage 1/2 [checker]
-   97.22 -  100.22 pin_arm_b swage 1/3 [checker]
-   98.39 -  101.39 pin_arm_a swage 1/0

## Stage 2, free: 46.19 s

-    1.38 -    6.38 pin_arm_a lp 4/0
-    1.87 -    6.87 pin_arm_c lp 3/0 [checker]
-    2.25 -    7.25 pin_arm_b lp 5/0
-    7.44 -   12.44 pin_arm_a lp 3/2
-    8.87 -   13.87 pin_arm_b lp 5/2
-    9.49 -   14.49 pin_arm_c lp 4/2 [checker]
-   14.49 -   19.49 pin_arm_a lp 4/1
-   15.70 -   20.70 pin_arm_b lp 5/3
-   16.54 -   21.54 pin_arm_c lp 4/3
-   21.54 -   24.54 pin_arm_a swage 4/0
-   21.54 -   24.54 pin_arm_c swage 4/3
-   22.39 -   27.39 pin_arm_b lp 5/1
-   26.43 -   31.43 pin_arm_a lp 3/3
-   26.55 -   31.55 pin_arm_c lp 3/1 [checker]
-   27.39 -   30.39 pin_arm_b swage 5/1
-   31.55 -   34.55 pin_arm_a swage 3/3
-   31.55 -   34.55 pin_arm_c swage 3/1 [checker]
-   32.07 -   35.07 pin_arm_b swage 5/3
-   36.32 -   39.32 pin_arm_a swage 4/2
-   36.52 -   39.52 pin_arm_c swage 3/0 [checker]
-   36.54 -   39.54 pin_arm_b swage 5/0
-   41.16 -   44.16 pin_arm_b swage 5/2
-   41.52 -   44.52 pin_arm_c swage 4/1
-   41.55 -   44.55 pin_arm_a swage 3/2

## Stage 2, as set: 76.96 s

-   13.60 -   18.59 pin_arm_a lp 3/0
-   18.59 -   23.59 pin_arm_c lp 3/2 [checker]
-   23.59 -   28.59 pin_arm_a lp 3/3
-   25.10 -   30.10 pin_arm_c lp 3/1 [checker]
-   30.48 -   33.48 pin_arm_a swage 3/2
-   35.92 -   38.92 pin_arm_a swage 3/0
-   36.16 -   41.16 pin_arm_c lp 5/0 [checker]
-   40.98 -   43.98 pin_arm_a swage 3/3
-   41.16 -   46.16 pin_arm_b lp 5/2
-   43.92 -   46.92 pin_arm_c swage 3/1 [checker]
-   46.20 -   51.20 pin_arm_a lp 5/1
-   47.99 -   52.99 pin_arm_b lp 5/3
-   52.84 -   57.84 pin_arm_c lp 4/0 [checker]
-   52.99 -   55.99 pin_arm_a swage 5/1
-   52.99 -   55.99 pin_arm_b swage 5/3
-   57.77 -   60.77 pin_arm_a swage 5/0
-   57.84 -   62.84 pin_arm_b lp 4/2
-   62.84 -   67.83 pin_arm_a lp 4/1
-   62.84 -   67.83 pin_arm_c lp 4/3
-   64.73 -   67.73 pin_arm_b swage 5/2
-   67.83 -   70.83 pin_arm_a swage 4/1
-   69.89 -   72.89 pin_arm_c swage 4/2 [checker]
-   70.02 -   73.02 pin_arm_b swage 4/3 [checker]
-   72.61 -   75.61 pin_arm_a swage 4/0

## Stage 3, free: 35.21 s

-    2.23 -    7.22 pin_arm_a lp 7/0
-    2.69 -    7.69 pin_arm_c lp 6/0 [checker]
-    7.22 -   12.22 pin_arm_b lp 7/2
-    8.55 -   13.55 pin_arm_a lp 6/2
-   12.22 -   17.23 pin_arm_c lp 7/1 [checker]
-   13.83 -   18.83 pin_arm_b lp 6/3 [checker]
-   15.44 -   20.44 pin_arm_a lp 6/1
-   19.51 -   24.51 pin_arm_c lp 7/3
-   20.44 -   23.44 pin_arm_a swage 6/1
-   20.44 -   23.44 pin_arm_b swage 6/3 [checker]
-   24.51 -   27.51 pin_arm_c swage 7/3
-   25.04 -   28.04 pin_arm_b swage 7/2
-   25.42 -   28.42 pin_arm_a swage 7/0
-   29.56 -   32.56 pin_arm_c swage 6/0 [checker]
-   29.69 -   32.69 pin_arm_b swage 7/1
-   29.75 -   32.75 pin_arm_a swage 6/2

## Stage 3, as set: 56.39 s

-   14.09 -   19.09 pin_arm_a lp 6/0
-   19.09 -   24.09 pin_arm_c lp 6/2 [checker]
-   24.09 -   29.09 pin_arm_a lp 6/1
-   24.09 -   29.09 pin_arm_b lp 6/3 [checker]
-   29.09 -   32.09 pin_arm_c swage 6/0 [checker]
-   30.97 -   33.97 pin_arm_a swage 6/2
-   31.63 -   36.63 pin_arm_b lp 7/0
-   35.85 -   38.85 pin_arm_a swage 6/1
-   36.63 -   41.63 pin_arm_c lp 7/2 [checker]
-   41.63 -   46.63 pin_arm_a lp 7/1
-   41.63 -   46.63 pin_arm_b lp 7/3
-   46.63 -   49.63 pin_arm_a swage 7/1
-   46.63 -   49.63 pin_arm_b swage 7/3
-   46.63 -   49.63 pin_arm_c swage 7/2 [checker]
-   50.71 -   53.71 pin_arm_a swage 6/3
-   51.25 -   54.25 pin_arm_b swage 7/0
