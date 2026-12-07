Chain (task 251): V1: lp h0 then h2 in series, then h3 and h1 in any order and at once; swages after all four lp.

# rover_cell_v15_legs, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 41.55, 1: 78.28, 2: 63.67 | 47.22, bound 29.22, gap 17.99 | 103.39 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_c swage 0/3 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.59, 4: 52.84, 5: 36.16 | 46.55, bound 29.17, gap 17.38 | 76.96 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_b swage 5/2 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 13.66, 7: 31.28, 8: 47.65 | 47.92, bound 30.08, gap 17.84 | 76.24 (proven) | 0; 0 (-; -) | pin_arm_a 34 s process; last step pin_arm_b swage 8/3 | 0.00 (pin_arm_a) | 32.00 |

Sum free: 141.69 (bound 88.47)

Sum as set: 256.58 (bound 256.58)

Sum process bound: 96.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 47.22 s

-    1.87 -    6.87 pin_arm_c lp 0/0 [checker]
-    2.02 -    7.02 pin_arm_a lp 1/0
-    2.25 -    7.25 pin_arm_b lp 2/0
-    8.63 -   13.63 pin_arm_c lp 0/2 [checker]
-    8.80 -   13.80 pin_arm_a lp 1/2
-    9.54 -   14.54 pin_arm_b lp 2/2
-   15.45 -   20.45 pin_arm_a lp 0/3
-   16.25 -   21.25 pin_arm_c lp 2/3
-   17.18 -   22.18 pin_arm_b lp 2/1
-   21.77 -   26.77 pin_arm_a lp 1/1
-   22.18 -   25.18 pin_arm_b swage 2/1
-   23.74 -   28.74 pin_arm_c lp 0/1 [checker]
-   26.78 -   31.78 pin_arm_b lp 1/3 [checker]
-   28.22 -   31.22 pin_arm_a swage 2/0
-   28.74 -   31.74 pin_arm_c swage 0/1 [checker]
-   31.78 -   34.78 pin_arm_b swage 1/3 [checker]
-   32.67 -   35.67 pin_arm_a swage 1/2
-   33.24 -   36.24 pin_arm_c swage 0/2 [checker]
-   37.07 -   40.07 pin_arm_b swage 2/3
-   37.45 -   40.45 pin_arm_a swage 1/0
-   38.01 -   41.01 pin_arm_c swage 0/0 [checker]
-   41.96 -   44.96 pin_arm_a swage 1/1
-   42.15 -   45.15 pin_arm_b swage 2/2
-   42.51 -   45.51 pin_arm_c swage 0/3 [checker]

## Stage 1, as set: 103.39 s

-   41.55 -   46.55 pin_arm_a lp 0/0
-   46.55 -   51.55 pin_arm_c lp 0/2 [checker]
-   51.55 -   56.55 pin_arm_a lp 0/3
-   53.05 -   58.05 pin_arm_c lp 0/1 [checker]
-   58.05 -   61.05 pin_arm_a swage 0/0
-   60.19 -   63.19 pin_arm_c swage 0/3 [checker]
-   62.57 -   65.57 pin_arm_a swage 0/2
-   63.67 -   68.67 pin_arm_b lp 2/0
-   66.96 -   69.96 pin_arm_a swage 0/1
-   68.67 -   73.67 pin_arm_c lp 2/2 [checker]
-   73.67 -   78.67 pin_arm_a lp 2/1
-   73.67 -   78.67 pin_arm_b lp 2/3
-   78.28 -   83.28 pin_arm_c lp 1/0 [checker]
-   78.67 -   81.67 pin_arm_a swage 2/1
-   78.67 -   81.67 pin_arm_b swage 2/3
-   83.45 -   86.45 pin_arm_a swage 2/0
-   83.88 -   88.88 pin_arm_b lp 1/2
-   88.88 -   93.88 pin_arm_a lp 1/1
-   88.88 -   93.88 pin_arm_c lp 1/3
-   91.44 -   94.44 pin_arm_b swage 2/2
-   93.88 -   96.88 pin_arm_a swage 1/1
-   96.08 -   99.08 pin_arm_c swage 1/2 [checker]
-   97.22 -  100.22 pin_arm_b swage 1/3 [checker]
-   98.40 -  101.40 pin_arm_a swage 1/0

## Stage 2, free: 46.55 s

-    1.38 -    6.38 pin_arm_a lp 4/0
-    1.87 -    6.87 pin_arm_c lp 3/0 [checker]
-    2.18 -    7.18 pin_arm_b lp 5/0
-    8.61 -   13.61 pin_arm_a lp 4/2
-    8.63 -   13.63 pin_arm_c lp 3/2 [checker]
-    9.40 -   14.40 pin_arm_b lp 5/2
-   15.49 -   20.49 pin_arm_a lp 5/1
-   15.60 -   20.60 pin_arm_c lp 3/3 [checker]
-   16.49 -   21.49 pin_arm_b lp 5/3
-   21.49 -   24.49 pin_arm_a swage 5/1
-   21.49 -   24.49 pin_arm_b swage 5/3
-   22.74 -   27.74 pin_arm_c lp 3/1 [checker]
-   26.79 -   31.79 pin_arm_b lp 4/3 [checker]
-   26.79 -   31.79 pin_arm_a lp 4/1
-   27.74 -   30.74 pin_arm_c swage 3/1 [checker]
-   31.79 -   34.79 pin_arm_a swage 4/1
-   31.79 -   34.79 pin_arm_b swage 4/3 [checker]
-   32.24 -   35.24 pin_arm_c swage 3/2 [checker]
-   36.77 -   39.77 pin_arm_a swage 5/0
-   36.87 -   39.87 pin_arm_b swage 4/2
-   37.00 -   40.00 pin_arm_c swage 3/0 [checker]
-   41.51 -   44.51 pin_arm_c swage 3/3 [checker]
-   42.06 -   45.06 pin_arm_a swage 4/0
-   42.16 -   45.16 pin_arm_b swage 5/2

## Stage 2, as set: 76.96 s

-   13.60 -   18.59 pin_arm_c lp 3/0 [checker]
-   18.59 -   23.59 pin_arm_a lp 3/2
-   23.59 -   28.59 pin_arm_c lp 3/1 [checker]
-   25.48 -   30.48 pin_arm_a lp 3/3
-   30.56 -   33.56 pin_arm_c swage 3/0 [checker]
-   31.88 -   34.88 pin_arm_a swage 3/1
-   35.33 -   38.33 pin_arm_c swage 3/2 [checker]
-   36.16 -   41.16 pin_arm_b lp 5/0
-   36.27 -   39.27 pin_arm_a swage 3/3
-   41.48 -   46.48 pin_arm_c lp 5/2 [checker]
-   46.48 -   51.48 pin_arm_a lp 5/1
-   46.48 -   51.48 pin_arm_b lp 5/3
-   51.48 -   54.48 pin_arm_a swage 5/1
-   51.48 -   54.48 pin_arm_b swage 5/3
-   52.84 -   57.84 pin_arm_c lp 4/0 [checker]
-   56.26 -   59.26 pin_arm_a swage 5/0
-   57.84 -   62.84 pin_arm_b lp 4/2
-   62.84 -   67.83 pin_arm_a lp 4/1
-   62.84 -   67.83 pin_arm_c lp 4/3
-   65.13 -   68.13 pin_arm_b swage 5/2
-   67.83 -   70.83 pin_arm_a swage 4/1
-   67.98 -   70.98 pin_arm_c swage 4/3
-   70.42 -   73.42 pin_arm_b swage 4/2
-   72.61 -   75.61 pin_arm_a swage 4/0

## Stage 3, free: 47.92 s

-    2.23 -    7.22 pin_arm_a lp 7/0
-    2.69 -    7.69 pin_arm_c lp 6/0 [checker]
-    2.73 -    7.73 pin_arm_b lp 8/0
-    8.32 -   13.32 pin_arm_a lp 6/2
-    9.64 -   14.64 pin_arm_b lp 8/2
-   10.31 -   15.31 pin_arm_c lp 7/2 [checker]
-   15.20 -   20.20 pin_arm_a lp 6/1
-   16.30 -   21.30 pin_arm_b lp 8/3
-   17.32 -   22.32 pin_arm_c lp 8/1
-   22.32 -   25.32 pin_arm_c swage 8/1
-   22.43 -   27.43 pin_arm_a lp 7/1
-   23.38 -   26.38 pin_arm_b swage 8/2
-   26.90 -   31.90 pin_arm_c lp 7/3
-   28.29 -   31.29 pin_arm_b swage 8/0
-   28.75 -   33.76 pin_arm_a lp 6/3
-   31.90 -   34.90 pin_arm_c swage 7/3
-   32.98 -   35.98 pin_arm_b swage 7/1
-   33.76 -   36.76 pin_arm_a swage 6/3
-   36.96 -   39.96 pin_arm_c swage 6/0 [checker]
-   37.63 -   40.63 pin_arm_b swage 7/2
-   38.64 -   41.64 pin_arm_a swage 7/0
-   42.51 -   45.51 pin_arm_c swage 6/1
-   42.73 -   45.73 pin_arm_a swage 6/2
-   42.78 -   45.78 pin_arm_b swage 8/3

## Stage 3, as set: 76.24 s

-   13.66 -   18.66 pin_arm_c lp 6/0 [checker]
-   18.66 -   23.66 pin_arm_b lp 6/2
-   23.66 -   28.66 pin_arm_a lp 6/1
-   25.74 -   30.74 pin_arm_b lp 6/3 [checker]
-   30.74 -   33.74 pin_arm_c swage 6/0 [checker]
-   31.28 -   36.28 pin_arm_a lp 7/0
-   35.39 -   38.39 pin_arm_c swage 6/2 [checker]
-   36.28 -   41.28 pin_arm_b lp 7/2
-   41.28 -   46.28 pin_arm_a lp 7/1
-   41.28 -   46.28 pin_arm_c lp 7/3
-   46.28 -   49.28 pin_arm_a swage 7/1
-   46.28 -   49.28 pin_arm_c swage 7/3
-   47.65 -   52.65 pin_arm_b lp 8/0
-   51.51 -   54.51 pin_arm_a swage 6/1
-   52.65 -   57.65 pin_arm_c lp 8/2 [checker]
-   53.77 -   56.77 pin_arm_b swage 7/2
-   56.39 -   59.39 pin_arm_a swage 7/0
-   58.39 -   63.39 pin_arm_b lp 8/1
-   59.70 -   64.70 pin_arm_c lp 8/3
-   61.27 -   64.27 pin_arm_a swage 6/3
-   64.70 -   67.70 pin_arm_c swage 8/3
-   64.94 -   67.94 pin_arm_b swage 8/2
-   69.85 -   72.85 pin_arm_b swage 8/0
-   69.99 -   72.99 pin_arm_c swage 8/1
