Chain (task 251): V2: lp h0 then h2 in series, then h3 and h1 in any order and at once; each swage after its own lp. R5: 188 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_50mm.json).

# rover_cell_v13, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 43.75, bound 27.64, gap 16.11 | 114.68 (proven) | 0; 0 (-; -) | pin_arm_b 32 s process; last step pin_arm_c swage 0/0 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 43.46, bound 27.05, gap 16.41 | 87.41 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_c swage 4/1 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 44.37, bound 28.37, gap 16.00 | 77.41 (proven) | 0; 0 (-; -) | pin_arm_b 32 s process; last step pin_arm_a swage 6/0 | 0.00 (pin_arm_a) | 32.00 |

Sum free: 131.58 (bound 83.06)

Sum as set: 279.50 (bound 279.50)

Sum process bound: 96.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 43.75 s

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.09 -    7.09 pin_arm_a lp 1/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    7.09 -   10.09 pin_arm_a swage 1/0
-    7.31 -   10.31 pin_arm_b swage 2/0
-    8.82 -   13.82 pin_arm_c lp 0/2 [checker]
-   12.02 -   17.02 pin_arm_a lp 1/2
-   12.72 -   17.72 pin_arm_b lp 2/2
-   13.82 -   16.82 pin_arm_c swage 0/2 [checker]
-   17.02 -   20.02 pin_arm_a swage 1/2
-   17.72 -   20.72 pin_arm_b swage 2/2
-   18.45 -   23.45 pin_arm_c lp 0/1 [checker]
-   21.83 -   26.83 pin_arm_a lp 1/3
-   22.92 -   27.92 pin_arm_b lp 2/3
-   23.45 -   26.45 pin_arm_c swage 0/1 [checker]
-   26.83 -   29.83 pin_arm_a swage 1/3
-   27.92 -   30.92 pin_arm_b swage 2/3
-   28.70 -   33.70 pin_arm_c lp 0/3 [checker]
-   31.86 -   36.86 pin_arm_a lp 1/1
-   33.16 -   38.16 pin_arm_b lp 2/1
-   33.70 -   36.70 pin_arm_c swage 0/3 [checker]
-   36.86 -   39.86 pin_arm_a swage 1/1
-   38.16 -   41.16 pin_arm_b swage 2/1
-   38.32 -   41.32 pin_arm_c swage 0/0 [checker]

## Stage 1, as set: 114.68 s

-   45.76 -   50.76 pin_arm_a lp 0/0
-   50.76 -   53.76 pin_arm_a swage 0/0
-   50.76 -   55.76 pin_arm_c lp 0/2 [checker]
-   55.76 -   58.76 pin_arm_c swage 0/2 [checker]
-   55.76 -   60.76 pin_arm_a lp 0/1
-   60.76 -   63.76 pin_arm_a swage 0/1
-   60.85 -   65.85 pin_arm_c lp 0/3 [checker]
-   65.85 -   68.85 pin_arm_c swage 0/3 [checker]
-   77.01 -   82.01 pin_arm_a lp 2/0
-   82.01 -   85.01 pin_arm_a swage 2/0
-   82.01 -   87.01 pin_arm_b lp 2/2
-   87.01 -   90.01 pin_arm_b swage 2/2
-   87.01 -   92.01 pin_arm_a lp 2/1
-   87.01 -   92.01 pin_arm_c lp 2/3
-   92.01 -   95.01 pin_arm_c swage 2/3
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
-   17.58 -   20.58 pin_arm_b swage 5/2
-   17.68 -   20.68 pin_arm_c swage 4/2 [checker]
-   17.70 -   22.70 pin_arm_a lp 3/3
-   22.70 -   25.70 pin_arm_a swage 3/3
-   22.78 -   27.78 pin_arm_b lp 5/3
-   22.85 -   27.85 pin_arm_c lp 4/3
-   27.74 -   30.74 pin_arm_a swage 4/0
-   27.78 -   30.78 pin_arm_b swage 5/3
-   27.85 -   30.85 pin_arm_c swage 4/3
-   32.93 -   37.93 pin_arm_b lp 5/1
-   32.98 -   37.98 pin_arm_a lp 3/1
-   33.74 -   38.74 pin_arm_c lp 4/1
-   37.93 -   40.93 pin_arm_b swage 5/1
-   37.98 -   40.98 pin_arm_a swage 3/1
-   38.74 -   41.74 pin_arm_c swage 4/1

## Stage 2, as set: 87.41 s

-   15.22 -   20.22 pin_arm_a lp 3/0
-   20.22 -   23.22 pin_arm_a swage 3/0
-   20.22 -   25.22 pin_arm_c lp 3/2 [checker]
-   25.22 -   28.22 pin_arm_c swage 3/2 [checker]
-   25.35 -   30.35 pin_arm_a lp 3/1
-   30.35 -   33.35 pin_arm_c swage 3/1 [checker]
-   31.89 -   36.89 pin_arm_a lp 3/3
-   36.89 -   39.89 pin_arm_c swage 3/3 [checker]
-   46.50 -   51.50 pin_arm_a lp 5/0
-   51.50 -   54.50 pin_arm_c swage 5/0 [checker]
-   51.50 -   56.50 pin_arm_b lp 5/2
-   56.50 -   59.50 pin_arm_b swage 5/2
-   56.50 -   61.50 pin_arm_a lp 5/1
-   56.63 -   61.63 pin_arm_c lp 5/3
-   61.50 -   64.50 pin_arm_a swage 5/1
-   61.63 -   64.63 pin_arm_c swage 5/3
-   66.98 -   71.98 pin_arm_c lp 4/0 [checker]
-   71.98 -   74.98 pin_arm_a swage 4/0
-   71.98 -   76.98 pin_arm_b lp 4/2
-   76.98 -   79.98 pin_arm_b swage 4/2
-   76.98 -   81.98 pin_arm_a lp 4/1
-   76.98 -   81.98 pin_arm_c lp 4/3
-   81.98 -   84.98 pin_arm_a swage 4/1
-   81.98 -   84.98 pin_arm_c swage 4/3

## Stage 3, free: 44.37 s

-    1.45 -    6.45 pin_arm_a lp 6/0
-    2.80 -    7.80 pin_arm_b lp 8/0
-    3.49 -    8.49 pin_arm_c lp 7/0 [checker]
-    7.80 -   10.80 pin_arm_b swage 8/0
-    8.49 -   11.49 pin_arm_c swage 7/0 [checker]
-    8.90 -   13.90 pin_arm_a lp 6/2
-   12.82 -   17.82 pin_arm_b lp 8/2
-   13.38 -   18.38 pin_arm_c lp 7/2 [checker]
-   13.90 -   16.90 pin_arm_a swage 6/2
-   18.38 -   21.38 pin_arm_c swage 7/2 [checker]
-   18.93 -   23.93 pin_arm_a lp 6/3
-   19.54 -   24.54 pin_arm_b lp 7/1
-   23.50 -   28.50 pin_arm_c lp 8/1
-   23.93 -   26.93 pin_arm_a swage 6/3
-   24.54 -   27.54 pin_arm_b swage 7/1
-   28.50 -   31.50 pin_arm_c swage 8/1
-   29.22 -   32.22 pin_arm_b swage 8/2
-   29.38 -   34.38 pin_arm_a lp 6/1
-   33.21 -   38.21 pin_arm_c lp 7/3
-   33.99 -   38.99 pin_arm_b lp 8/3
-   34.38 -   37.38 pin_arm_a swage 6/1
-   38.21 -   41.21 pin_arm_c swage 7/3
-   38.99 -   41.99 pin_arm_b swage 8/3
-   39.42 -   42.42 pin_arm_a swage 6/0

## Stage 3, as set: 77.41 s

-   15.81 -   20.81 pin_arm_c lp 6/0 [checker]
-   20.81 -   23.81 pin_arm_c swage 6/0 [checker]
-   20.81 -   25.81 pin_arm_a lp 6/2
-   25.81 -   28.81 pin_arm_c swage 6/2 [checker]
-   28.81 -   33.81 pin_arm_b lp 6/3 [checker]
-   31.68 -   36.68 pin_arm_c lp 6/1
-   33.90 -   38.90 pin_arm_a lp 7/0
-   36.68 -   39.68 pin_arm_c swage 6/1
-   38.90 -   41.90 pin_arm_a swage 7/0
-   38.90 -   43.90 pin_arm_b lp 7/2
-   43.90 -   46.90 pin_arm_c swage 7/2 [checker]
-   43.90 -   48.90 pin_arm_a lp 7/1
-   46.90 -   51.90 pin_arm_b lp 7/3
-   48.90 -   51.90 pin_arm_a swage 7/1
-   51.90 -   54.90 pin_arm_b swage 7/3
-   52.45 -   57.45 pin_arm_c lp 8/0 [checker]
-   53.38 -   56.38 pin_arm_a swage 6/3
-   57.45 -   62.45 pin_arm_b lp 8/2
-   57.45 -   60.45 pin_arm_c swage 8/0 [checker]
-   62.45 -   65.45 pin_arm_b swage 8/2
-   64.22 -   69.22 pin_arm_c lp 8/1
-   67.22 -   72.22 pin_arm_b lp 8/3
-   69.22 -   72.22 pin_arm_c swage 8/1
-   72.22 -   75.22 pin_arm_b swage 8/3
