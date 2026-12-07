Chain (task 251): V2: lp h0 then h2 in series, then h3 and h1 in any order and at once; each swage after its own lp.

# rover_cell_v13, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 43.53, bound 27.31, gap 16.22 | 114.68 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_c swage 1/1 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 43.46, bound 27.31, gap 16.15 | 87.41 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_c swage 3/3 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 43.92, bound 28.30, gap 15.63 | 77.41 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 6/1 | 0.00 (pin_arm_a) | 32.00 |

Sum free: 130.91 (bound 82.92)

Sum as set: 279.50 (bound 279.50)

Sum process bound: 96.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 43.53 s

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.09 -    7.09 pin_arm_a lp 1/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    7.09 -   10.09 pin_arm_a swage 1/0
-    7.31 -   10.31 pin_arm_b swage 2/0
-    8.82 -   13.82 pin_arm_c lp 0/2 [checker]
-   11.71 -   14.71 pin_arm_a swage 0/0
-   12.58 -   17.58 pin_arm_b lp 1/2
-   13.82 -   16.82 pin_arm_c swage 0/2 [checker]
-   16.28 -   21.28 pin_arm_a lp 0/3
-   17.58 -   20.58 pin_arm_b swage 1/2
-   18.45 -   23.45 pin_arm_c lp 0/1 [checker]
-   21.28 -   24.28 pin_arm_a swage 0/3
-   23.26 -   28.26 pin_arm_b lp 2/2
-   23.45 -   26.45 pin_arm_c swage 0/1 [checker]
-   25.75 -   30.75 pin_arm_a lp 1/1
-   28.11 -   33.11 pin_arm_c lp 1/3
-   28.26 -   31.26 pin_arm_b swage 2/2
-   32.78 -   37.78 pin_arm_a lp 2/1
-   33.11 -   36.11 pin_arm_c swage 1/3
-   33.46 -   38.46 pin_arm_b lp 2/3
-   37.78 -   40.78 pin_arm_a swage 2/1
-   38.46 -   41.46 pin_arm_b swage 2/3
-   38.52 -   41.52 pin_arm_c swage 1/1

## Stage 1, as set: 114.68 s

-   45.76 -   50.76 pin_arm_a lp 0/0
-   50.76 -   53.76 pin_arm_a swage 0/0
-   50.76 -   55.76 pin_arm_c lp 0/2 [checker]
-   55.76 -   58.76 pin_arm_c swage 0/2 [checker]
-   55.76 -   60.76 pin_arm_a lp 0/3
-   60.38 -   65.39 pin_arm_c lp 0/1 [checker]
-   60.76 -   63.76 pin_arm_a swage 0/3
-   65.39 -   68.39 pin_arm_c swage 0/1 [checker]
-   77.01 -   82.01 pin_arm_a lp 2/0
-   82.01 -   85.01 pin_arm_c swage 2/0 [checker]
-   82.01 -   87.01 pin_arm_b lp 2/2
-   87.01 -   90.01 pin_arm_b swage 2/2
-   87.01 -   92.01 pin_arm_a lp 2/1
-   87.14 -   92.14 pin_arm_c lp 2/3
-   92.14 -   95.14 pin_arm_c swage 2/3
-   92.75 -   95.75 pin_arm_b swage 2/1
-   94.25 -   99.25 pin_arm_a lp 1/0
-   99.25 -  102.25 pin_arm_c swage 1/0 [checker]
-   99.25 -  104.25 pin_arm_b lp 1/2
-  104.25 -  107.25 pin_arm_b swage 1/2
-  104.25 -  109.25 pin_arm_a lp 1/1
-  104.25 -  109.25 pin_arm_c lp 1/3
-  109.25 -  112.25 pin_arm_a swage 1/1
-  109.25 -  112.25 pin_arm_c swage 1/3

## Stage 2, free: 43.46 s

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    2.24 -    7.24 pin_arm_b lp 5/0
-    6.94 -    9.94 pin_arm_c swage 3/0 [checker]
-    7.24 -   10.24 pin_arm_b swage 5/0
-    7.66 -   12.66 pin_arm_a lp 3/2
-   12.58 -   17.58 pin_arm_b lp 5/2
-   12.66 -   15.66 pin_arm_a swage 3/2
-   12.68 -   17.68 pin_arm_c lp 4/2 [checker]
-   16.86 -   19.86 pin_arm_a swage 4/0
-   17.58 -   20.58 pin_arm_b swage 5/2
-   17.68 -   20.68 pin_arm_c swage 4/2 [checker]
-   21.79 -   26.79 pin_arm_a lp 4/1
-   22.78 -   27.78 pin_arm_b lp 5/3
-   23.01 -   28.01 pin_arm_c lp 3/1 [checker]
-   26.79 -   29.79 pin_arm_a swage 4/1
-   27.78 -   30.78 pin_arm_b swage 5/3
-   28.01 -   31.01 pin_arm_c swage 3/1 [checker]
-   32.24 -   37.24 pin_arm_a lp 4/3
-   32.93 -   37.93 pin_arm_b lp 5/1
-   33.26 -   38.26 pin_arm_c lp 3/3 [checker]
-   37.24 -   40.24 pin_arm_a swage 4/3
-   37.93 -   40.93 pin_arm_b swage 5/1
-   38.26 -   41.26 pin_arm_c swage 3/3 [checker]

## Stage 2, as set: 87.41 s

-   15.22 -   20.22 pin_arm_a lp 3/0
-   20.22 -   23.22 pin_arm_a swage 3/0
-   20.22 -   25.22 pin_arm_c lp 3/2 [checker]
-   25.22 -   28.22 pin_arm_c swage 3/2 [checker]
-   25.35 -   30.35 pin_arm_a lp 3/1
-   30.35 -   33.35 pin_arm_a swage 3/1
-   34.89 -   39.89 pin_arm_a lp 3/3
-   39.89 -   42.89 pin_arm_a swage 3/3
-   46.50 -   51.50 pin_arm_a lp 5/0
-   51.50 -   54.50 pin_arm_a swage 5/0
-   51.50 -   56.50 pin_arm_b lp 5/2
-   56.50 -   59.50 pin_arm_b swage 5/2
-   56.50 -   61.50 pin_arm_a lp 5/1
-   56.50 -   61.50 pin_arm_c lp 5/3
-   61.50 -   64.50 pin_arm_a swage 5/1
-   61.50 -   64.50 pin_arm_c swage 5/3
-   66.98 -   71.98 pin_arm_c lp 4/0 [checker]
-   71.98 -   74.98 pin_arm_a swage 4/0
-   71.98 -   76.98 pin_arm_b lp 4/2
-   76.98 -   79.98 pin_arm_b swage 4/2
-   76.98 -   81.98 pin_arm_a lp 4/1
-   76.98 -   81.98 pin_arm_c lp 4/3
-   81.98 -   84.98 pin_arm_a swage 4/1
-   81.98 -   84.98 pin_arm_c swage 4/3

## Stage 3, free: 43.92 s

-    2.29 -    7.29 pin_arm_a lp 7/0
-    2.76 -    7.76 pin_arm_c lp 6/0 [checker]
-    2.80 -    7.80 pin_arm_b lp 8/0
-    7.29 -   10.29 pin_arm_a swage 7/0
-    7.76 -   10.76 pin_arm_c swage 6/0 [checker]
-    9.07 -   14.07 pin_arm_b lp 7/2
-   12.52 -   17.52 pin_arm_c lp 6/2 [checker]
-   14.07 -   17.07 pin_arm_b swage 7/2
-   14.07 -   19.07 pin_arm_a lp 7/1
-   17.52 -   20.52 pin_arm_c swage 6/2 [checker]
-   18.30 -   21.30 pin_arm_b swage 8/0
-   19.07 -   22.07 pin_arm_a swage 7/1
-   22.65 -   27.65 pin_arm_c lp 7/3
-   23.32 -   28.32 pin_arm_b lp 8/2
-   23.55 -   28.55 pin_arm_a lp 6/3
-   27.65 -   30.65 pin_arm_c swage 7/3
-   28.32 -   31.32 pin_arm_b swage 8/2
-   28.55 -   31.55 pin_arm_a swage 6/3
-   32.35 -   37.35 pin_arm_c lp 8/1
-   33.09 -   38.09 pin_arm_b lp 8/3
-   34.00 -   39.00 pin_arm_a lp 6/1
-   37.35 -   40.35 pin_arm_c swage 8/1
-   38.09 -   41.09 pin_arm_b swage 8/3
-   39.00 -   42.00 pin_arm_a swage 6/1

## Stage 3, as set: 77.41 s

-   15.81 -   20.81 pin_arm_a lp 6/0
-   23.26 -   28.26 pin_arm_a lp 6/2
-   28.26 -   31.26 pin_arm_c swage 6/2 [checker]
-   33.02 -   36.02 pin_arm_c swage 6/0 [checker]
-   33.90 -   38.90 pin_arm_a lp 7/0
-   38.90 -   41.90 pin_arm_c swage 7/0 [checker]
-   38.90 -   43.90 pin_arm_b lp 7/2
-   43.90 -   46.90 pin_arm_b swage 7/2
-   43.90 -   48.90 pin_arm_a lp 7/1
-   44.03 -   49.03 pin_arm_c lp 7/3
-   48.90 -   51.90 pin_arm_a swage 7/1
-   49.03 -   52.03 pin_arm_b swage 7/3
-   52.45 -   57.45 pin_arm_c lp 8/0 [checker]
-   54.28 -   59.28 pin_arm_a lp 6/1
-   57.45 -   60.45 pin_arm_c swage 8/0 [checker]
-   57.45 -   62.45 pin_arm_b lp 8/2
-   61.73 -   66.73 pin_arm_a lp 6/3
-   62.45 -   65.45 pin_arm_b swage 8/2
-   63.12 -   68.12 pin_arm_c lp 8/1
-   66.73 -   69.73 pin_arm_a swage 6/3
-   67.22 -   72.22 pin_arm_b lp 8/3
-   68.12 -   71.12 pin_arm_c swage 8/1
-   72.17 -   75.17 pin_arm_a swage 6/1
-   72.22 -   75.22 pin_arm_b swage 8/3
