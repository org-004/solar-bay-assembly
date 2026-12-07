Chain (task 251): V1: lp h0 then h2 in series, then h3 and h1 in any order and at once; swages after all four lp. R5: 188 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_50mm.json).

# rover_cell_v14, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 42.12, 1: 87.97, 2: 73.15 | 48.95, bound 29.54, gap 19.41 | 113.21 (proven) | 0; 0 (-; -) | pin_arm_b 32 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.80, 4: 61.90, 5: 45.02 | 47.34, bound 29.52, gap 17.83 | 86.26 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_b swage 5/2 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 13.87, 7: 31.79, 8: 48.36 | 48.60, bound 30.30, gap 18.30 | 77.24 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_c swage 6/1 | 0.00 (pin_arm_a) | 32.00 |

Sum free: 144.89 (bound 89.36)

Sum as set: 276.71 (bound 276.71)

Sum process bound: 96.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 48.95 s

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.09 -    7.09 pin_arm_a lp 1/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    8.57 -   13.57 pin_arm_a lp 0/2
-    9.62 -   14.62 pin_arm_b lp 1/2
-   10.48 -   15.48 pin_arm_c lp 2/2 [checker]
-   15.25 -   20.25 pin_arm_a lp 0/3
-   16.98 -   21.98 pin_arm_b lp 2/3
-   18.62 -   23.62 pin_arm_c lp 0/1 [checker]
-   23.62 -   26.62 pin_arm_a swage 0/3
-   23.62 -   26.62 pin_arm_c swage 0/1 [checker]
-   24.26 -   29.26 pin_arm_b lp 2/1
-   28.29 -   33.29 pin_arm_a lp 1/1
-   28.29 -   33.29 pin_arm_c lp 1/3
-   29.26 -   32.26 pin_arm_b swage 2/1
-   33.29 -   36.29 pin_arm_a swage 1/1
-   33.29 -   36.29 pin_arm_c swage 1/3
-   34.26 -   37.26 pin_arm_b swage 2/0
-   38.10 -   41.10 pin_arm_a swage 0/2
-   38.17 -   41.17 pin_arm_c swage 1/0 [checker]
-   38.99 -   41.99 pin_arm_b swage 2/3
-   43.13 -   46.13 pin_arm_a swage 1/2
-   43.71 -   46.71 pin_arm_c swage 0/0 [checker]
-   44.19 -   47.19 pin_arm_b swage 2/2

## Stage 1, as set: 113.21 s

-   42.12 -   47.12 pin_arm_a lp 0/0
-   47.12 -   52.12 pin_arm_c lp 0/2 [checker]
-   53.74 -   58.74 pin_arm_c lp 0/1 [checker]
-   53.79 -   58.79 pin_arm_a lp 0/3
-   58.79 -   61.79 pin_arm_c swage 0/1 [checker]
-   60.36 -   63.36 pin_arm_a swage 0/0
-   64.05 -   67.05 pin_arm_c swage 0/3 [checker]
-   67.15 -   70.15 pin_arm_a swage 0/2
-   73.15 -   78.15 pin_arm_a lp 2/0
-   78.15 -   83.15 pin_arm_c lp 2/2 [checker]
-   83.15 -   88.15 pin_arm_a lp 2/1
-   83.15 -   88.15 pin_arm_b lp 2/3
-   87.97 -   92.97 pin_arm_c lp 1/0 [checker]
-   88.15 -   91.15 pin_arm_a swage 2/1
-   88.15 -   91.15 pin_arm_b swage 2/3
-   93.08 -   96.08 pin_arm_a swage 2/0
-   93.47 -   98.47 pin_arm_b lp 1/2
-   98.47 -  103.47 pin_arm_a lp 1/1
-   98.47 -  103.47 pin_arm_c lp 1/3
-  101.19 -  104.19 pin_arm_b swage 2/2
-  103.47 -  106.47 pin_arm_a swage 1/1
-  105.14 -  108.14 pin_arm_c swage 1/3
-  106.86 -  109.86 pin_arm_b swage 1/2
-  108.14 -  111.14 pin_arm_a swage 1/0

## Stage 2, free: 47.34 s

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    2.24 -    7.24 pin_arm_b lp 5/0
-    8.82 -   13.82 pin_arm_c lp 3/2 [checker]
-    8.82 -   13.82 pin_arm_a lp 4/2
-    9.62 -   14.62 pin_arm_b lp 5/2
-   15.86 -   20.86 pin_arm_a lp 5/1
-   15.91 -   20.91 pin_arm_c lp 3/3 [checker]
-   16.86 -   21.86 pin_arm_b lp 5/3
-   21.86 -   24.86 pin_arm_a swage 5/1
-   21.86 -   24.86 pin_arm_b swage 5/3
-   23.16 -   28.16 pin_arm_c lp 3/1 [checker]
-   27.26 -   32.26 pin_arm_b lp 4/3 [checker]
-   27.31 -   32.31 pin_arm_a lp 4/1
-   28.16 -   31.16 pin_arm_c swage 3/1 [checker]
-   32.31 -   35.31 pin_arm_a swage 4/1
-   32.31 -   35.31 pin_arm_b swage 4/3 [checker]
-   32.78 -   35.78 pin_arm_c swage 3/2 [checker]
-   37.44 -   40.44 pin_arm_a swage 5/0
-   37.50 -   40.50 pin_arm_b swage 4/2
-   37.67 -   40.67 pin_arm_c swage 3/0 [checker]
-   42.29 -   45.29 pin_arm_c swage 3/3 [checker]
-   42.89 -   45.89 pin_arm_a swage 4/0
-   42.91 -   45.91 pin_arm_b swage 5/2

## Stage 2, as set: 86.26 s

-   13.80 -   18.80 pin_arm_a lp 3/0
-   18.80 -   23.80 pin_arm_c lp 3/2 [checker]
-   23.80 -   28.80 pin_arm_a lp 3/3
-   25.43 -   30.43 pin_arm_c lp 3/1 [checker]
-   30.43 -   33.43 pin_arm_c swage 3/1 [checker]
-   30.84 -   33.84 pin_arm_a swage 3/2
-   35.68 -   38.68 pin_arm_c swage 3/3 [checker]
-   40.30 -   43.30 pin_arm_c swage 3/0 [checker]
-   45.02 -   50.02 pin_arm_a lp 5/0
-   50.02 -   55.02 pin_arm_c lp 5/2 [checker]
-   55.02 -   60.02 pin_arm_a lp 5/1
-   55.02 -   60.02 pin_arm_b lp 5/3
-   60.02 -   63.02 pin_arm_a swage 5/1
-   60.02 -   63.02 pin_arm_b swage 5/3
-   61.90 -   66.90 pin_arm_c lp 4/0 [checker]
-   64.94 -   67.94 pin_arm_a swage 5/0
-   66.90 -   71.90 pin_arm_b lp 4/2
-   71.90 -   76.90 pin_arm_a lp 4/1
-   71.90 -   76.90 pin_arm_c lp 4/3
-   74.35 -   77.35 pin_arm_b swage 5/2
-   76.90 -   79.90 pin_arm_a swage 4/1
-   76.90 -   79.90 pin_arm_c swage 4/3
-   79.75 -   82.75 pin_arm_b swage 4/2
-   81.83 -   84.83 pin_arm_a swage 4/0

## Stage 3, free: 48.60 s

-    1.45 -    6.45 pin_arm_a lp 6/0
-    2.80 -    7.80 pin_arm_b lp 8/0
-    3.49 -    8.49 pin_arm_c lp 7/0 [checker]
-    8.90 -   13.90 pin_arm_a lp 6/2
-    9.86 -   14.86 pin_arm_b lp 8/2
-   10.38 -   15.38 pin_arm_c lp 7/2 [checker]
-   15.93 -   20.93 pin_arm_a lp 6/1
-   16.57 -   21.57 pin_arm_b lp 8/1
-   17.50 -   22.50 pin_arm_c lp 8/3
-   22.50 -   25.50 pin_arm_c swage 8/3
-   22.50 -   25.50 pin_arm_b swage 8/1
-   23.38 -   28.38 pin_arm_a lp 6/3
-   27.00 -   32.00 pin_arm_b lp 7/1
-   28.04 -   33.04 pin_arm_c lp 7/3
-   28.38 -   31.38 pin_arm_a swage 6/3
-   33.04 -   36.04 pin_arm_c swage 7/3
-   33.42 -   36.42 pin_arm_a swage 6/2
-   33.84 -   36.84 pin_arm_b swage 8/0
-   37.66 -   40.66 pin_arm_a swage 7/0
-   38.07 -   41.07 pin_arm_b swage 7/2
-   38.22 -   41.22 pin_arm_c swage 6/0 [checker]
-   42.59 -   45.59 pin_arm_a swage 7/1
-   43.07 -   46.07 pin_arm_b swage 8/2
-   43.89 -   46.89 pin_arm_c swage 6/1

## Stage 3, as set: 77.24 s

-   13.87 -   18.87 pin_arm_a lp 6/0
-   18.87 -   23.87 pin_arm_c lp 6/2 [checker]
-   23.87 -   28.87 pin_arm_a lp 6/1
-   23.87 -   28.87 pin_arm_b lp 6/3 [checker]
-   30.90 -   33.90 pin_arm_a swage 6/0
-   31.10 -   34.10 pin_arm_b swage 6/2
-   31.79 -   36.79 pin_arm_c lp 7/0 [checker]
-   35.94 -   38.94 pin_arm_a swage 6/1
-   36.79 -   41.79 pin_arm_b lp 7/2
-   41.79 -   46.79 pin_arm_a lp 7/1
-   41.79 -   46.79 pin_arm_c lp 7/3
-   46.79 -   49.79 pin_arm_a swage 7/1
-   46.79 -   49.79 pin_arm_c swage 7/3
-   48.37 -   53.37 pin_arm_b lp 8/0
-   51.27 -   54.27 pin_arm_a swage 6/3
-   53.37 -   58.37 pin_arm_c lp 8/2 [checker]
-   54.64 -   57.64 pin_arm_b swage 7/2
-   56.30 -   59.30 pin_arm_a swage 7/0
-   59.37 -   64.37 pin_arm_b lp 8/1
-   60.54 -   65.54 pin_arm_c lp 8/3
-   65.54 -   68.54 pin_arm_c swage 8/3
-   66.18 -   69.18 pin_arm_b swage 8/0
-   70.94 -   73.94 pin_arm_c swage 8/1
-   71.20 -   74.20 pin_arm_b swage 8/2
