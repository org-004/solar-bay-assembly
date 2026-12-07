Chain (task 251): V3: no order inside a module; each swage after its own lp (a ceiling). R5: 188 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_50mm.json).

# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 42.16, bound 19.51, gap 22.65 | 110.33 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 41.55, bound 19.54, gap 22.01 | 83.46 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_a swage 3/2 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 31.17, bound 19.94, gap 11.23 | 52.14 (proven) | 0; 0 (-; -) | pin_arm_a 22 s process; last step pin_arm_a swage 7/0 | 0.00 (pin_arm_a) | 21.33 |

Sum free: 114.88 (bound 58.99)

Sum as set: 245.93 (bound 245.93)

Sum process bound: 85.33

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 42.16 s

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.36 -    7.36 pin_arm_a lp 1/2
-    2.58 -    7.58 pin_arm_b lp 2/1
-    6.94 -    9.94 pin_arm_c swage 0/0 [checker]
-    7.36 -   10.36 pin_arm_a swage 1/2
-    7.58 -   10.58 pin_arm_b swage 2/1
-   11.56 -   16.56 pin_arm_c lp 0/3 [checker]
-   12.39 -   17.39 pin_arm_a lp 0/2
-   12.46 -   17.46 pin_arm_b lp 2/0
-   16.56 -   19.56 pin_arm_c swage 0/3 [checker]
-   17.39 -   20.39 pin_arm_a swage 0/2
-   17.46 -   20.46 pin_arm_b swage 2/0
-   21.87 -   26.87 pin_arm_a lp 1/0
-   21.96 -   26.96 pin_arm_c lp 1/3
-   22.20 -   27.20 pin_arm_b lp 2/3
-   26.87 -   29.87 pin_arm_a swage 1/0
-   26.96 -   29.96 pin_arm_c swage 1/3
-   27.20 -   30.20 pin_arm_b swage 2/3
-   31.54 -   36.54 pin_arm_a lp 0/1
-   32.37 -   37.37 pin_arm_c lp 1/1
-   32.40 -   37.40 pin_arm_b lp 2/2
-   36.54 -   39.54 pin_arm_a swage 0/1
-   37.37 -   40.37 pin_arm_c swage 1/1
-   37.40 -   40.40 pin_arm_b swage 2/2

## Stage 1, as set: 110.33 s

-   45.76 -   50.76 pin_arm_a lp 0/3
-   45.76 -   50.76 pin_arm_c lp 0/0 [checker]
-   50.76 -   53.76 pin_arm_c swage 0/0 [checker]
-   53.76 -   58.76 pin_arm_a lp 0/1
-   58.76 -   61.76 pin_arm_c swage 0/1 [checker]
-   60.30 -   65.31 pin_arm_a lp 0/2
-   65.31 -   68.31 pin_arm_c swage 0/2 [checker]
-   70.39 -   73.39 pin_arm_c swage 0/3 [checker]
-   76.35 -   81.35 pin_arm_a lp 2/1
-   76.53 -   81.53 pin_arm_c lp 2/3
-   77.06 -   82.06 pin_arm_b lp 2/2
-   83.28 -   88.28 pin_arm_a lp 2/0
-   83.78 -   86.78 pin_arm_c swage 2/2 [checker]
-   86.78 -   89.78 pin_arm_b swage 2/3
-   88.28 -   91.28 pin_arm_a swage 2/0
-   88.41 -   91.41 pin_arm_c swage 2/1 [checker]
-   93.59 -   98.59 pin_arm_a lp 1/1
-   93.59 -   98.59 pin_arm_b lp 1/2
-   94.55 -   99.55 pin_arm_c lp 1/3
-   98.59 -  101.59 pin_arm_b swage 1/2
-  100.26 -  105.26 pin_arm_a lp 1/0
-  101.95 -  104.95 pin_arm_c swage 1/1
-  103.89 -  106.89 pin_arm_b swage 1/3 [checker]
-  105.26 -  108.26 pin_arm_a swage 1/0

## Stage 2, free: 41.55 s

-    1.81 -    6.81 pin_arm_c lp 3/3 [checker]
-    2.13 -    7.13 pin_arm_b lp 5/2
-    2.56 -    7.56 pin_arm_a lp 5/1
-    6.81 -    9.81 pin_arm_c swage 3/3 [checker]
-    7.13 -   10.13 pin_arm_b swage 5/2
-    7.56 -   10.56 pin_arm_a swage 5/1
-   11.43 -   16.43 pin_arm_c lp 3/0 [checker]
-   11.86 -   16.86 pin_arm_b lp 5/0
-   12.16 -   17.16 pin_arm_a lp 4/3
-   16.43 -   19.43 pin_arm_c swage 3/0 [checker]
-   16.86 -   19.86 pin_arm_b swage 5/0
-   17.16 -   20.16 pin_arm_a swage 4/3
-   21.45 -   26.45 pin_arm_b lp 5/3
-   21.52 -   26.52 pin_arm_c lp 3/1 [checker]
-   22.88 -   27.88 pin_arm_a lp 4/0
-   26.45 -   29.45 pin_arm_b swage 5/3
-   26.52 -   29.52 pin_arm_c swage 3/1 [checker]
-   27.88 -   30.88 pin_arm_a swage 4/0
-   31.30 -   36.30 pin_arm_b lp 4/2
-   31.77 -   36.77 pin_arm_c lp 4/1
-   32.09 -   37.09 pin_arm_a lp 3/2
-   36.30 -   39.30 pin_arm_b swage 4/2
-   36.77 -   39.77 pin_arm_c swage 4/1
-   37.09 -   40.09 pin_arm_a swage 3/2

## Stage 2, as set: 83.46 s

-   15.22 -   20.22 pin_arm_a lp 3/1
-   20.22 -   25.22 pin_arm_c lp 3/0 [checker]
-   25.22 -   28.22 pin_arm_a swage 3/1
-   28.22 -   31.22 pin_arm_c swage 3/0 [checker]
-   29.76 -   34.76 pin_arm_a lp 3/3
-   34.76 -   37.76 pin_arm_c swage 3/3 [checker]
-   36.80 -   41.80 pin_arm_a lp 3/2
-   41.80 -   44.80 pin_arm_a swage 3/2
-   46.61 -   51.61 pin_arm_b lp 5/3
-   47.25 -   52.25 pin_arm_a lp 5/0
-   51.61 -   56.61 pin_arm_c lp 5/2 [checker]
-   52.25 -   55.25 pin_arm_a swage 5/0
-   56.61 -   59.61 pin_arm_b swage 5/3
-   57.18 -   62.18 pin_arm_a lp 5/1
-   59.61 -   62.61 pin_arm_c swage 5/2 [checker]
-   62.18 -   65.18 pin_arm_b swage 5/1
-   67.09 -   72.09 pin_arm_a lp 4/1
-   67.09 -   72.09 pin_arm_c lp 4/3
-   67.17 -   72.17 pin_arm_b lp 4/2
-   72.09 -   75.09 pin_arm_c swage 4/3
-   72.17 -   75.17 pin_arm_b swage 4/2
-   74.02 -   79.02 pin_arm_a lp 4/0
-   77.50 -   80.50 pin_arm_c swage 4/1
-   79.02 -   82.02 pin_arm_a swage 4/0

## Stage 3, free: 31.17 s

-    1.45 -    6.45 pin_arm_a lp 6/0
-    2.49 -    7.49 pin_arm_c lp 6/3
-    2.58 -    7.58 pin_arm_b lp 7/1
-    6.45 -    9.45 pin_arm_a swage 6/0
-    7.49 -   10.49 pin_arm_c swage 6/3
-    7.58 -   10.58 pin_arm_b swage 7/1
-   11.38 -   16.38 pin_arm_a lp 6/1
-   12.57 -   17.57 pin_arm_b lp 7/0
-   12.66 -   17.66 pin_arm_c lp 6/2 [checker]
-   16.38 -   19.38 pin_arm_a swage 6/1
-   19.79 -   24.79 pin_arm_c lp 7/3
-   19.87 -   24.87 pin_arm_b lp 7/2
-   21.41 -   24.41 pin_arm_a swage 6/2
-   24.79 -   27.79 pin_arm_c swage 7/3
-   24.87 -   27.87 pin_arm_b swage 7/2
-   25.89 -   28.89 pin_arm_a swage 7/0

## Stage 3, as set: 52.14 s

-   16.51 -   21.51 pin_arm_a lp 6/0
-   16.51 -   21.51 pin_arm_b lp 6/2
-   16.51 -   21.51 pin_arm_c lp 6/1
-   21.51 -   24.51 pin_arm_b swage 6/2
-   23.44 -   26.44 pin_arm_a swage 6/1
-   26.70 -   31.70 pin_arm_b lp 6/3 [checker]
-   28.37 -   31.37 pin_arm_a swage 6/0
-   31.70 -   34.70 pin_arm_b swage 6/3 [checker]
-   34.90 -   39.90 pin_arm_a lp 7/1
-   34.90 -   39.90 pin_arm_c lp 7/3
-   39.90 -   42.90 pin_arm_c swage 7/3
-   39.90 -   44.90 pin_arm_b lp 7/2
-   41.83 -   46.83 pin_arm_a lp 7/0
-   44.90 -   47.90 pin_arm_b swage 7/2
-   45.31 -   48.31 pin_arm_c swage 7/1 [checker]
-   46.83 -   49.83 pin_arm_a swage 7/0
