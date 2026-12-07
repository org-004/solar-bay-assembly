Chain (task 251): V1: lp h0 then h2 in series, then h3 and h1 in any order and at once; swages after all four lp. R5: 188 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_50mm.json).

# rover_cell_v14_m8, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 42.12, 1: 88.13, 2: 72.56 | 48.76, bound 29.59, gap 19.16 | 112.87 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.80, 4: 61.97, 5: 45.09 | 46.91, bound 29.40, gap 17.50 | 86.33 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 4/0 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2) | 6: 14.30, 7: 32.30 | 35.81 (proven) | 57.22 (proven) | 0; 0 (-; -) | pin_arm_a 24 s process; last step pin_arm_a swage 6/2 | 0.00 (pin_arm_a) | 21.33 |

Sum free: 131.48 (bound 94.81)

Sum as set: 256.43 (bound 256.43)

Sum process bound: 85.33

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 48.76 s

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.09 -    7.09 pin_arm_a lp 1/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    8.57 -   13.57 pin_arm_a lp 0/2
-    9.62 -   14.62 pin_arm_b lp 1/2
-   10.48 -   15.48 pin_arm_c lp 2/2 [checker]
-   15.45 -   20.45 pin_arm_a lp 0/3
-   16.98 -   21.98 pin_arm_b lp 2/3
-   18.62 -   23.62 pin_arm_c lp 0/1 [checker]
-   21.92 -   26.92 pin_arm_a lp 1/1
-   23.62 -   26.62 pin_arm_c swage 0/1 [checker]
-   24.18 -   29.18 pin_arm_b lp 2/1
-   28.29 -   33.29 pin_arm_c lp 1/3
-   28.48 -   31.48 pin_arm_a swage 0/0
-   29.18 -   32.18 pin_arm_b swage 2/1
-   33.29 -   36.29 pin_arm_a swage 1/2
-   33.29 -   36.29 pin_arm_c swage 1/3
-   34.07 -   37.07 pin_arm_b swage 2/0
-   38.22 -   41.22 pin_arm_a swage 1/0
-   38.69 -   41.69 pin_arm_c swage 1/1
-   38.80 -   41.80 pin_arm_b swage 2/3
-   42.70 -   45.70 pin_arm_a swage 0/2
-   43.82 -   46.82 pin_arm_c swage 0/3 [checker]
-   44.00 -   47.00 pin_arm_b swage 2/2

## Stage 1, as set: 112.87 s

-   42.12 -   47.12 pin_arm_a lp 0/0
-   47.12 -   52.12 pin_arm_c lp 0/2 [checker]
-   52.12 -   57.12 pin_arm_a lp 0/3
-   53.74 -   58.74 pin_arm_c lp 0/1 [checker]
-   58.74 -   61.74 pin_arm_a swage 0/3
-   58.74 -   61.74 pin_arm_c swage 0/1 [checker]
-   63.41 -   66.42 pin_arm_a swage 0/2
-   68.08 -   71.08 pin_arm_a swage 0/0
-   72.56 -   77.56 pin_arm_b lp 2/0
-   77.56 -   82.56 pin_arm_c lp 2/2 [checker]
-   82.56 -   87.56 pin_arm_a lp 2/1
-   82.56 -   87.56 pin_arm_b lp 2/3
-   87.56 -   90.56 pin_arm_a swage 2/1
-   87.56 -   90.56 pin_arm_b swage 2/3
-   88.13 -   93.13 pin_arm_c lp 1/0 [checker]
-   92.49 -   95.49 pin_arm_a swage 2/0
-   93.13 -   98.13 pin_arm_b lp 1/2
-   98.13 -  103.13 pin_arm_a lp 1/1
-   98.13 -  103.13 pin_arm_c lp 1/3
-  101.35 -  104.35 pin_arm_b swage 2/2
-  103.13 -  106.13 pin_arm_a swage 1/1
-  103.13 -  106.13 pin_arm_c swage 1/3
-  107.03 -  110.03 pin_arm_b swage 1/2
-  107.80 -  110.80 pin_arm_a swage 1/0

## Stage 2, free: 46.91 s

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    2.31 -    7.31 pin_arm_b lp 5/0
-    7.66 -   12.66 pin_arm_a lp 3/2
-    9.09 -   14.09 pin_arm_b lp 5/2
-    9.68 -   14.68 pin_arm_c lp 4/2 [checker]
-   14.68 -   19.68 pin_arm_a lp 4/1
-   16.36 -   21.36 pin_arm_b lp 5/1
-   16.81 -   21.81 pin_arm_c lp 5/3
-   21.17 -   26.17 pin_arm_a lp 3/3
-   21.81 -   24.81 pin_arm_b swage 5/1
-   21.81 -   24.81 pin_arm_c swage 5/3
-   26.52 -   31.52 pin_arm_b lp 4/3 [checker]
-   27.41 -   32.41 pin_arm_c lp 3/1 [checker]
-   28.20 -   31.20 pin_arm_a swage 5/0
-   31.52 -   34.52 pin_arm_b swage 4/3 [checker]
-   32.41 -   35.41 pin_arm_c swage 3/1 [checker]
-   33.33 -   36.33 pin_arm_a swage 4/1
-   36.71 -   39.71 pin_arm_b swage 4/2
-   37.50 -   40.50 pin_arm_c swage 3/0 [checker]
-   38.26 -   41.26 pin_arm_a swage 3/2
-   41.73 -   44.73 pin_arm_b swage 5/2
-   42.12 -   45.12 pin_arm_c swage 3/3 [checker]
-   42.47 -   45.47 pin_arm_a swage 4/0

## Stage 2, as set: 86.33 s

-   13.80 -   18.80 pin_arm_a lp 3/0
-   21.39 -   26.39 pin_arm_a lp 3/2
-   26.39 -   31.39 pin_arm_c lp 3/3 [checker]
-   28.52 -   33.52 pin_arm_a lp 3/1
-   33.52 -   36.52 pin_arm_a swage 3/1
-   33.52 -   36.52 pin_arm_c swage 3/2 [checker]
-   38.40 -   41.40 pin_arm_c swage 3/0 [checker]
-   43.02 -   46.02 pin_arm_c swage 3/3 [checker]
-   45.09 -   50.09 pin_arm_a lp 5/0
-   50.09 -   55.09 pin_arm_c lp 5/2 [checker]
-   55.09 -   60.09 pin_arm_b lp 5/3
-   55.09 -   60.09 pin_arm_a lp 5/1
-   60.09 -   63.09 pin_arm_a swage 5/1
-   61.71 -   64.71 pin_arm_b swage 5/3
-   61.97 -   66.97 pin_arm_c lp 4/0 [checker]
-   65.02 -   68.02 pin_arm_a swage 5/0
-   66.97 -   71.97 pin_arm_b lp 4/2
-   71.97 -   76.97 pin_arm_a lp 4/1
-   71.97 -   76.97 pin_arm_c lp 4/3
-   74.02 -   77.02 pin_arm_b swage 5/2
-   76.97 -   79.97 pin_arm_a swage 4/1
-   77.05 -   80.05 pin_arm_c swage 4/3
-   79.97 -   82.97 pin_arm_b swage 4/2
-   81.90 -   84.90 pin_arm_a swage 4/0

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
-   25.94 -   28.94 pin_arm_a swage 7/0
-   29.87 -   32.87 pin_arm_c swage 6/0 [checker]
-   30.29 -   33.29 pin_arm_b swage 7/1
-   30.42 -   33.42 pin_arm_a swage 6/2

## Stage 3, as set: 57.22 s

-   14.30 -   19.30 pin_arm_c lp 6/0 [checker]
-   19.30 -   24.30 pin_arm_a lp 6/2
-   24.30 -   29.30 pin_arm_b lp 6/3 [checker]
-   24.30 -   29.30 pin_arm_c lp 6/1
-   29.30 -   32.30 pin_arm_a swage 6/2
-   29.30 -   32.30 pin_arm_c swage 6/1
-   32.30 -   37.30 pin_arm_b lp 7/0
-   34.67 -   37.67 pin_arm_a swage 6/0
-   37.30 -   42.30 pin_arm_c lp 7/2 [checker]
-   42.30 -   47.30 pin_arm_a lp 7/1
-   42.30 -   47.30 pin_arm_b lp 7/3
-   47.30 -   50.30 pin_arm_a swage 7/1
-   47.30 -   50.30 pin_arm_b swage 7/3
-   50.52 -   53.52 pin_arm_c swage 7/2 [checker]
-   51.68 -   54.68 pin_arm_a swage 6/3
-   52.03 -   55.03 pin_arm_b swage 7/0
