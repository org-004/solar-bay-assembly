Chain (task 251): V2: lp h0 then h2 in series, then h3 and h1 in any order and at once; each swage after its own lp.

# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 43.60, bound 27.65, gap 15.94 | 114.02 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_c swage 1/1 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 42.38, bound 26.76, gap 15.62 | 87.52 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 3/1 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 31.94 (proven) | 55.45 (proven) | 0; 0 (-; -) | pin_arm_a 24 s process; last step pin_arm_c swage 6/1 | 0.00 (pin_arm_a) | 21.33 |

Sum free: 117.92 (bound 86.36)

Sum as set: 256.99 (bound 256.99)

Sum process bound: 85.33

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 43.60 s

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.09 -    7.09 pin_arm_a lp 1/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    7.09 -   10.09 pin_arm_a swage 1/0
-    7.31 -   10.31 pin_arm_b swage 2/0
-    8.82 -   13.82 pin_arm_c lp 0/2 [checker]
-   11.71 -   14.71 pin_arm_a swage 0/0
-   12.72 -   17.72 pin_arm_b lp 2/2
-   13.82 -   16.82 pin_arm_c swage 0/2 [checker]
-   16.52 -   21.52 pin_arm_a lp 1/2
-   17.72 -   20.72 pin_arm_b swage 2/2
-   18.45 -   23.45 pin_arm_c lp 0/1 [checker]
-   21.52 -   24.52 pin_arm_a swage 1/2
-   22.92 -   27.92 pin_arm_b lp 2/3
-   23.45 -   26.45 pin_arm_c swage 0/1 [checker]
-   26.19 -   31.19 pin_arm_a lp 1/1
-   27.92 -   30.92 pin_arm_b swage 2/3
-   28.12 -   33.12 pin_arm_c lp 1/3
-   32.66 -   37.66 pin_arm_a lp 0/3
-   33.07 -   38.07 pin_arm_b lp 2/1
-   33.12 -   36.12 pin_arm_c swage 1/3
-   37.66 -   40.66 pin_arm_a swage 0/3
-   38.07 -   41.07 pin_arm_b swage 2/1
-   38.52 -   41.52 pin_arm_c swage 1/1

## Stage 1, as set: 114.02 s

-   45.76 -   50.76 pin_arm_a lp 0/0
-   50.76 -   53.76 pin_arm_a swage 0/0
-   50.76 -   55.76 pin_arm_c lp 0/2 [checker]
-   55.76 -   58.76 pin_arm_c swage 0/2 [checker]
-   55.76 -   60.76 pin_arm_a lp 0/3
-   60.38 -   65.39 pin_arm_c lp 0/1 [checker]
-   60.76 -   63.76 pin_arm_a swage 0/3
-   65.58 -   68.58 pin_arm_a swage 0/1
-   76.35 -   81.35 pin_arm_a lp 2/0
-   81.35 -   84.35 pin_arm_a swage 2/0
-   81.35 -   86.35 pin_arm_b lp 2/2
-   86.35 -   89.35 pin_arm_b swage 2/2
-   86.35 -   91.35 pin_arm_a lp 2/1
-   86.35 -   91.35 pin_arm_c lp 2/3
-   91.35 -   94.35 pin_arm_a swage 2/1
-   91.55 -   94.55 pin_arm_b swage 2/3
-   93.59 -   98.59 pin_arm_c lp 1/0 [checker]
-   98.59 -  101.59 pin_arm_c swage 1/0 [checker]
-   98.59 -  103.59 pin_arm_b lp 1/2
-  103.59 -  106.59 pin_arm_b swage 1/2
-  103.59 -  108.59 pin_arm_a lp 1/1
-  103.59 -  108.59 pin_arm_c lp 1/3
-  108.59 -  111.59 pin_arm_a swage 1/1
-  108.59 -  111.59 pin_arm_c swage 1/3

## Stage 2, free: 42.38 s

-    1.45 -    6.45 pin_arm_a lp 4/0
-    1.94 -    6.94 pin_arm_c lp 3/0 [checker]
-    2.31 -    7.31 pin_arm_b lp 5/0
-    6.45 -    9.45 pin_arm_a swage 4/0
-    6.94 -    9.94 pin_arm_c swage 3/0 [checker]
-    7.31 -   10.31 pin_arm_b swage 5/0
-   11.82 -   16.82 pin_arm_c lp 3/2 [checker]
-   11.82 -   16.82 pin_arm_a lp 4/2
-   12.04 -   17.05 pin_arm_b lp 5/2
-   16.82 -   19.82 pin_arm_c swage 3/2 [checker]
-   16.82 -   19.82 pin_arm_a swage 4/2
-   17.05 -   20.05 pin_arm_b swage 5/2
-   21.86 -   26.86 pin_arm_a lp 4/3
-   21.95 -   26.95 pin_arm_c lp 4/1
-   21.99 -   26.99 pin_arm_b lp 5/3
-   26.86 -   29.86 pin_arm_a swage 4/3
-   26.95 -   29.95 pin_arm_c swage 4/1
-   26.99 -   29.99 pin_arm_b swage 5/3
-   31.79 -   36.79 pin_arm_b lp 5/1
-   32.08 -   37.08 pin_arm_c lp 3/3 [checker]
-   32.16 -   37.16 pin_arm_a lp 3/1
-   36.79 -   39.79 pin_arm_b swage 5/1
-   37.08 -   40.08 pin_arm_c swage 3/3 [checker]
-   37.16 -   40.16 pin_arm_a swage 3/1

## Stage 2, as set: 87.52 s

-   15.22 -   20.22 pin_arm_a lp 3/0
-   20.22 -   23.22 pin_arm_a swage 3/0
-   20.22 -   25.22 pin_arm_c lp 3/2 [checker]
-   25.22 -   28.22 pin_arm_c swage 3/2 [checker]
-   25.35 -   30.35 pin_arm_a lp 3/1
-   30.30 -   35.30 pin_arm_c lp 3/3 [checker]
-   30.35 -   33.35 pin_arm_a swage 3/1
-   35.30 -   38.30 pin_arm_c swage 3/3 [checker]
-   46.61 -   51.61 pin_arm_a lp 5/0
-   51.61 -   54.61 pin_arm_c swage 5/0 [checker]
-   51.61 -   56.61 pin_arm_b lp 5/2
-   56.61 -   59.61 pin_arm_b swage 5/2
-   56.61 -   61.61 pin_arm_a lp 5/1
-   56.74 -   61.74 pin_arm_c lp 5/3
-   61.74 -   64.74 pin_arm_b swage 5/3
-   66.54 -   69.54 pin_arm_b swage 5/1
-   67.09 -   72.09 pin_arm_a lp 4/0
-   72.09 -   75.09 pin_arm_a swage 4/0
-   72.09 -   77.09 pin_arm_b lp 4/2
-   77.09 -   80.09 pin_arm_b swage 4/2
-   77.09 -   82.09 pin_arm_a lp 4/1
-   77.09 -   82.09 pin_arm_c lp 4/3
-   82.09 -   85.09 pin_arm_a swage 4/1
-   82.09 -   85.09 pin_arm_c swage 4/3

## Stage 3, free: 31.94 s

-    1.45 -    6.45 pin_arm_a lp 6/0
-    3.49 -    8.49 pin_arm_c lp 7/0 [checker]
-    6.45 -    9.45 pin_arm_a swage 6/0
-    6.45 -   11.45 pin_arm_b lp 6/2
-   10.38 -   15.38 pin_arm_c lp 7/2 [checker]
-   11.45 -   14.45 pin_arm_b swage 6/2
-   12.17 -   17.17 pin_arm_a lp 6/3
-   15.38 -   18.38 pin_arm_c swage 7/2 [checker]
-   16.06 -   19.06 pin_arm_b swage 7/0
-   17.17 -   20.17 pin_arm_a swage 6/3
-   20.80 -   25.80 pin_arm_b lp 7/3
-   21.40 -   26.40 pin_arm_a lp 7/1
-   22.05 -   27.05 pin_arm_c lp 6/1
-   25.80 -   28.80 pin_arm_b swage 7/3
-   26.40 -   29.40 pin_arm_a swage 7/1
-   27.05 -   30.05 pin_arm_c swage 6/1

## Stage 3, as set: 55.45 s

-   16.51 -   21.51 pin_arm_a lp 6/0
-   21.51 -   24.51 pin_arm_a swage 6/0
-   21.51 -   26.51 pin_arm_b lp 6/2
-   26.51 -   29.51 pin_arm_b swage 6/2
-   26.51 -   31.51 pin_arm_a lp 6/1
-   26.51 -   31.51 pin_arm_c lp 6/3
-   31.51 -   34.51 pin_arm_a swage 6/1
-   31.51 -   34.51 pin_arm_c swage 6/3
-   34.90 -   39.90 pin_arm_b lp 7/0
-   39.90 -   42.90 pin_arm_a swage 7/0
-   39.90 -   44.90 pin_arm_c lp 7/2 [checker]
-   44.90 -   47.90 pin_arm_c swage 7/2 [checker]
-   44.90 -   49.90 pin_arm_a lp 7/1
-   44.90 -   49.90 pin_arm_b lp 7/3
-   49.90 -   52.90 pin_arm_a swage 7/1
-   49.90 -   52.90 pin_arm_b swage 7/3
