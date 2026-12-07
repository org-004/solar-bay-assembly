Chain (task 251): V3: no order inside a module; each swage after its own lp (a ceiling).

# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 42.54, bound 19.51, gap 23.03 | 109.97 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 41.55, bound 19.54, gap 22.01 | 83.29 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_c swage 3/3 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 31.17, bound 19.99, gap 11.18 | 51.87 (proven) | 0; 0 (-; -) | pin_arm_a 22 s process; last step pin_arm_a swage 7/0 | 0.00 (pin_arm_a) | 21.33 |

Sum free: 115.26 (bound 59.03)

Sum as set: 245.13 (bound 245.13)

Sum process bound: 85.33

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 42.54 s

-    2.22 -    7.22 pin_arm_a lp 1/1
-    2.36 -    7.36 pin_arm_c lp 0/1 [checker]
-    2.58 -    7.58 pin_arm_b lp 1/2
-    7.22 -   10.22 pin_arm_a swage 1/1
-    7.36 -   10.36 pin_arm_c swage 0/1 [checker]
-    7.58 -   10.58 pin_arm_b swage 1/2
-   12.35 -   17.35 pin_arm_a lp 1/3
-   12.44 -   17.44 pin_arm_c lp 1/0 [checker]
-   12.85 -   17.85 pin_arm_b lp 2/0
-   17.35 -   20.35 pin_arm_a swage 1/3
-   17.44 -   20.44 pin_arm_c swage 1/0 [checker]
-   17.85 -   20.85 pin_arm_b swage 2/0
-   21.95 -   26.95 pin_arm_a lp 2/1
-   22.58 -   27.58 pin_arm_b lp 2/3
-   22.98 -   27.98 pin_arm_c lp 0/0 [checker]
-   26.95 -   29.95 pin_arm_a swage 2/1
-   27.58 -   30.58 pin_arm_b swage 2/3
-   27.98 -   30.98 pin_arm_c swage 0/0 [checker]
-   32.26 -   37.26 pin_arm_a lp 0/2
-   32.60 -   37.60 pin_arm_c lp 0/3 [checker]
-   32.78 -   37.78 pin_arm_b lp 2/2
-   37.26 -   40.26 pin_arm_a swage 0/2
-   37.60 -   40.60 pin_arm_c swage 0/3 [checker]
-   37.78 -   40.78 pin_arm_b swage 2/2

## Stage 1, as set: 109.97 s

-   45.76 -   50.76 pin_arm_a lp 0/2
-   50.76 -   53.76 pin_arm_c swage 0/2 [checker]
-   52.44 -   57.44 pin_arm_a lp 0/3
-   55.39 -   60.39 pin_arm_c lp 0/1 [checker]
-   60.39 -   63.39 pin_arm_a swage 0/1
-   65.19 -   70.19 pin_arm_a lp 0/0
-   69.31 -   72.31 pin_arm_c swage 0/3 [checker]
-   70.19 -   73.19 pin_arm_a swage 0/0
-   76.35 -   81.35 pin_arm_a lp 2/1
-   76.35 -   81.35 pin_arm_c lp 2/0 [checker]
-   76.35 -   81.35 pin_arm_b lp 2/2
-   83.28 -   86.28 pin_arm_a swage 2/0
-   83.48 -   88.48 pin_arm_c lp 2/3
-   86.76 -   89.76 pin_arm_b swage 2/2
-   88.21 -   91.21 pin_arm_a swage 2/1
-   88.48 -   91.48 pin_arm_c swage 2/3
-   93.59 -   98.59 pin_arm_a lp 1/2
-   93.59 -   98.59 pin_arm_b lp 1/3 [checker]
-   93.78 -   98.78 pin_arm_c lp 1/0 [checker]
-   98.59 -  101.59 pin_arm_b swage 1/3 [checker]
-   98.78 -  101.78 pin_arm_c swage 1/0 [checker]
-  100.26 -  105.26 pin_arm_a lp 1/1
-  103.89 -  106.89 pin_arm_b swage 1/2
-  105.26 -  108.26 pin_arm_c swage 1/1

## Stage 2, free: 41.55 s

-    1.45 -    6.45 pin_arm_a lp 3/2
-    1.77 -    6.77 pin_arm_c lp 4/1
-    2.13 -    7.13 pin_arm_b lp 5/2
-    6.45 -    9.45 pin_arm_a swage 3/2
-    6.77 -    9.77 pin_arm_c swage 4/1
-    7.13 -   10.13 pin_arm_b swage 5/2
-   10.66 -   15.66 pin_arm_a lp 4/0
-   11.86 -   16.86 pin_arm_b lp 5/0
-   12.02 -   17.02 pin_arm_c lp 3/1 [checker]
-   15.66 -   18.66 pin_arm_a swage 4/0
-   16.86 -   19.86 pin_arm_b swage 5/0
-   17.02 -   20.02 pin_arm_c swage 3/1 [checker]
-   21.38 -   26.38 pin_arm_a lp 4/3
-   21.45 -   26.45 pin_arm_b lp 5/3
-   22.11 -   27.11 pin_arm_c lp 3/0 [checker]
-   26.38 -   29.38 pin_arm_a swage 4/3
-   26.45 -   29.45 pin_arm_b swage 5/3
-   27.11 -   30.11 pin_arm_c swage 3/0 [checker]
-   30.98 -   35.98 pin_arm_a lp 5/1
-   31.30 -   36.30 pin_arm_b lp 4/2
-   31.73 -   36.73 pin_arm_c lp 3/3 [checker]
-   35.98 -   38.98 pin_arm_a swage 5/1
-   36.30 -   39.30 pin_arm_b swage 4/2
-   36.73 -   39.73 pin_arm_c swage 3/3 [checker]

## Stage 2, as set: 83.29 s

-   15.22 -   20.22 pin_arm_a lp 3/0
-   15.22 -   20.22 pin_arm_c lp 3/3 [checker]
-   22.30 -   27.30 pin_arm_c lp 3/2 [checker]
-   22.35 -   27.35 pin_arm_a lp 3/1
-   28.89 -   31.89 pin_arm_a swage 3/3
-   33.44 -   36.44 pin_arm_a swage 3/1
-   38.57 -   41.57 pin_arm_a swage 3/2
-   46.61 -   51.61 pin_arm_a lp 5/1
-   46.61 -   51.61 pin_arm_b lp 5/2
-   46.61 -   51.61 pin_arm_c lp 5/0 [checker]
-   51.61 -   54.61 pin_arm_a swage 5/1
-   51.61 -   54.61 pin_arm_b swage 5/2
-   53.74 -   58.74 pin_arm_c lp 5/3
-   56.34 -   59.34 pin_arm_a swage 3/0
-   58.74 -   61.74 pin_arm_b swage 5/3
-   61.16 -   64.16 pin_arm_a swage 5/0
-   67.09 -   72.09 pin_arm_a lp 4/1
-   67.09 -   72.09 pin_arm_b lp 4/3 [checker]
-   67.09 -   72.09 pin_arm_c lp 4/2 [checker]
-   72.09 -   75.09 pin_arm_a swage 4/1
-   72.09 -   75.09 pin_arm_b swage 4/3 [checker]
-   73.86 -   78.86 pin_arm_c lp 4/0 [checker]
-   77.29 -   80.29 pin_arm_b swage 4/2
-   78.86 -   81.86 pin_arm_a swage 4/0

## Stage 3, free: 31.17 s

-    1.45 -    6.45 pin_arm_a lp 6/0
-    1.77 -    6.77 pin_arm_c lp 6/1
-    2.31 -    7.31 pin_arm_b lp 6/2
-    6.45 -    9.45 pin_arm_a swage 6/0
-    9.53 -   14.53 pin_arm_b lp 7/2
-    9.91 -   14.91 pin_arm_c lp 7/3
-   11.38 -   14.38 pin_arm_a swage 6/1
-   14.53 -   17.53 pin_arm_b swage 7/2
-   14.91 -   17.91 pin_arm_c swage 7/3
-   16.41 -   19.41 pin_arm_a swage 6/2
-   19.30 -   24.30 pin_arm_b lp 7/1
-   20.38 -   25.38 pin_arm_c lp 6/3
-   20.89 -   25.89 pin_arm_a lp 7/0
-   24.30 -   27.30 pin_arm_b swage 7/1
-   25.38 -   28.38 pin_arm_c swage 6/3
-   25.89 -   28.89 pin_arm_a swage 7/0

## Stage 3, as set: 51.87 s

-   16.51 -   21.51 pin_arm_c lp 6/1
-   16.51 -   21.51 pin_arm_b lp 6/3 [checker]
-   23.54 -   26.54 pin_arm_a swage 6/1
-   24.18 -   29.18 pin_arm_c lp 6/0 [checker]
-   28.58 -   33.58 pin_arm_a lp 6/2
-   29.18 -   32.18 pin_arm_c swage 6/0 [checker]
-   29.23 -   32.23 pin_arm_b swage 6/3 [checker]
-   33.58 -   36.58 pin_arm_a swage 6/2
-   34.90 -   39.90 pin_arm_b lp 7/3
-   34.92 -   39.92 pin_arm_c lp 7/2 [checker]
-   38.61 -   43.61 pin_arm_a lp 7/1
-   39.92 -   42.92 pin_arm_c swage 7/2 [checker]
-   41.68 -   46.68 pin_arm_b lp 7/0
-   43.61 -   46.61 pin_arm_a swage 7/1
-   45.18 -   48.18 pin_arm_c swage 7/3
-   46.68 -   49.68 pin_arm_b swage 7/0
