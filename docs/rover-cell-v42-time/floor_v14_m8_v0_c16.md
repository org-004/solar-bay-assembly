Chain (task 251): V0: the serial chain, lp h0, h2, h3, h1 in turn, swages after lp h1 (247). R5: 188 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_50mm.json).

# rover_cell_v14_m8, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 42.12, 1: 88.13, 2: 72.56 | 48.77, bound 32.76, gap 16.01 | 117.87 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.80, 4: 61.97, 5: 45.09 | 47.47, bound 33.78, gap 13.68 | 91.33 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 4/0 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2) | 6: 14.30, 7: 32.30 | 37.74 (proven) | 62.22 (proven) | 0; 0 (-; -) | pin_arm_a 24 s process; last step pin_arm_b swage 6/2 | 0.00 (pin_arm_a) | 21.33 |

Sum free: 133.98 (bound 104.28)

Sum as set: 271.43 (bound 271.43)

Sum process bound: 85.33

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 48.77 s

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.09 -    7.09 pin_arm_a lp 1/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    8.57 -   13.57 pin_arm_a lp 0/2
-    9.68 -   14.68 pin_arm_c lp 1/2 [checker]
-    9.76 -   14.76 pin_arm_b lp 2/2
-   15.25 -   20.25 pin_arm_a lp 0/3
-   16.85 -   21.85 pin_arm_c lp 1/3
-   17.00 -   22.00 pin_arm_b lp 2/3
-   22.06 -   27.06 pin_arm_a lp 0/1
-   24.20 -   29.20 pin_arm_b lp 2/1
-   24.26 -   29.26 pin_arm_c lp 1/1
-   27.06 -   30.06 pin_arm_a swage 0/1
-   29.20 -   32.20 pin_arm_b swage 2/1
-   29.26 -   32.26 pin_arm_c swage 1/1
-   32.51 -   35.51 pin_arm_a swage 1/3
-   34.08 -   37.08 pin_arm_b swage 2/0
-   34.38 -   37.38 pin_arm_c swage 0/2 [checker]
-   37.44 -   40.44 pin_arm_a swage 1/2
-   38.82 -   41.82 pin_arm_b swage 2/3
-   39.27 -   42.27 pin_arm_c swage 0/0 [checker]
-   42.37 -   45.37 pin_arm_a swage 1/0
-   43.89 -   46.89 pin_arm_c swage 0/3 [checker]
-   44.02 -   47.02 pin_arm_b swage 2/2

## Stage 1, as set: 117.87 s

-   42.12 -   47.12 pin_arm_a lp 0/0
-   47.12 -   52.12 pin_arm_c lp 0/2 [checker]
-   52.12 -   57.12 pin_arm_a lp 0/3
-   57.12 -   62.12 pin_arm_c lp 0/1 [checker]
-   62.12 -   65.12 pin_arm_c swage 0/1 [checker]
-   67.20 -   70.20 pin_arm_c swage 0/0 [checker]
-   71.82 -   74.82 pin_arm_c swage 0/3 [checker]
-   72.56 -   77.56 pin_arm_a lp 2/0
-   78.50 -   83.50 pin_arm_c lp 2/2 [checker]
-   79.49 -   82.49 pin_arm_a swage 0/2
-   83.50 -   88.50 pin_arm_b lp 2/3
-   88.13 -   93.13 pin_arm_c lp 1/0 [checker]
-   88.50 -   93.50 pin_arm_a lp 2/1
-   93.13 -   98.13 pin_arm_b lp 1/2
-   93.50 -   96.50 pin_arm_a swage 2/1
-   95.87 -   98.87 pin_arm_c swage 2/2 [checker]
-   98.13 -  103.13 pin_arm_a lp 1/3
-  100.49 -  103.49 pin_arm_b swage 2/3
-  103.13 -  108.13 pin_arm_c lp 1/1
-  105.23 -  108.23 pin_arm_b swage 2/0
-  108.13 -  111.13 pin_arm_a swage 1/1
-  110.50 -  113.50 pin_arm_b swage 1/2
-  110.53 -  113.53 pin_arm_c swage 1/3
-  112.80 -  115.80 pin_arm_a swage 1/0

## Stage 2, free: 47.47 s

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    2.31 -    7.31 pin_arm_b lp 5/0
-    8.82 -   13.82 pin_arm_c lp 3/2 [checker]
-    8.82 -   13.82 pin_arm_a lp 4/2
-    9.09 -   14.09 pin_arm_b lp 5/2
-   15.75 -   20.75 pin_arm_a lp 3/3
-   15.95 -   20.95 pin_arm_c lp 4/3
-   16.07 -   21.07 pin_arm_b lp 5/3
-   22.24 -   27.24 pin_arm_a lp 4/1
-   22.91 -   27.91 pin_arm_b lp 5/1
-   23.08 -   28.08 pin_arm_c lp 3/1 [checker]
-   27.24 -   30.24 pin_arm_a swage 4/1
-   27.91 -   30.91 pin_arm_b swage 5/1
-   28.08 -   31.08 pin_arm_c swage 3/1 [checker]
-   32.28 -   35.28 pin_arm_a swage 4/2
-   32.70 -   35.70 pin_arm_c swage 3/2 [checker]
-   32.71 -   35.71 pin_arm_b swage 5/3
-   37.30 -   40.30 pin_arm_b swage 5/0
-   37.31 -   40.31 pin_arm_a swage 4/3
-   37.58 -   40.58 pin_arm_c swage 3/0 [checker]
-   42.03 -   45.03 pin_arm_b swage 5/2
-   42.20 -   45.20 pin_arm_c swage 3/3 [checker]
-   43.03 -   46.03 pin_arm_a swage 4/0

## Stage 2, as set: 91.33 s

-   13.80 -   18.80 pin_arm_a lp 3/0
-   18.80 -   23.80 pin_arm_c lp 3/2 [checker]
-   23.80 -   28.80 pin_arm_a lp 3/3
-   28.80 -   33.80 pin_arm_c lp 3/1 [checker]
-   33.80 -   36.80 pin_arm_a swage 3/3
-   36.80 -   39.80 pin_arm_c swage 3/2 [checker]
-   38.35 -   41.35 pin_arm_a swage 3/1
-   45.09 -   50.09 pin_arm_a lp 5/0
-   50.09 -   55.09 pin_arm_c lp 5/2 [checker]
-   51.91 -   54.91 pin_arm_a swage 3/0
-   55.09 -   60.09 pin_arm_b lp 5/3
-   60.09 -   65.09 pin_arm_a lp 5/1
-   61.97 -   66.97 pin_arm_c lp 4/0 [checker]
-   65.09 -   68.09 pin_arm_a swage 5/1
-   66.97 -   71.97 pin_arm_b lp 4/2
-   70.02 -   73.02 pin_arm_a swage 5/0
-   71.97 -   76.97 pin_arm_c lp 4/3
-   74.02 -   77.02 pin_arm_b swage 5/2
-   76.97 -   81.97 pin_arm_a lp 4/1
-   78.97 -   81.97 pin_arm_b swage 5/3
-   81.97 -   84.97 pin_arm_a swage 4/1
-   81.97 -   84.97 pin_arm_c swage 4/2 [checker]
-   84.97 -   87.97 pin_arm_b swage 4/3 [checker]
-   86.90 -   89.90 pin_arm_a swage 4/0

## Stage 3, free: 37.74 s

-    2.29 -    7.29 pin_arm_a lp 7/0
-    2.76 -    7.76 pin_arm_c lp 6/0 [checker]
-    7.29 -   12.29 pin_arm_b lp 7/2
-    8.77 -   13.77 pin_arm_a lp 6/2
-   12.29 -   17.29 pin_arm_c lp 7/3
-   14.04 -   19.04 pin_arm_b lp 6/3 [checker]
-   17.29 -   22.29 pin_arm_a lp 7/1
-   20.43 -   25.43 pin_arm_c lp 6/1
-   22.29 -   25.29 pin_arm_a swage 7/1
-   22.29 -   25.29 pin_arm_b swage 7/3
-   25.43 -   28.43 pin_arm_c swage 6/1
-   26.52 -   29.52 pin_arm_a swage 6/3
-   27.31 -   30.31 pin_arm_b swage 7/2
-   31.10 -   34.10 pin_arm_c swage 6/0 [checker]
-   31.45 -   34.45 pin_arm_a swage 7/0
-   32.49 -   35.49 pin_arm_b swage 6/2

## Stage 3, as set: 62.22 s

-   14.30 -   19.30 pin_arm_c lp 6/0 [checker]
-   19.30 -   24.30 pin_arm_a lp 6/2
-   24.30 -   29.30 pin_arm_b lp 6/3 [checker]
-   29.30 -   34.30 pin_arm_a lp 6/1
-   32.30 -   37.30 pin_arm_b lp 7/0
-   34.30 -   37.30 pin_arm_a swage 6/1
-   37.30 -   42.30 pin_arm_c lp 7/2 [checker]
-   39.75 -   42.75 pin_arm_a swage 6/0
-   42.30 -   47.30 pin_arm_b lp 7/3
-   45.12 -   48.12 pin_arm_a swage 6/2
-   47.30 -   52.30 pin_arm_c lp 7/1 [checker]
-   52.30 -   55.30 pin_arm_a swage 7/1
-   52.30 -   55.30 pin_arm_b swage 7/3
-   55.30 -   58.30 pin_arm_c swage 7/2 [checker]
-   56.53 -   59.53 pin_arm_a swage 6/3
-   57.03 -   60.03 pin_arm_b swage 7/0
