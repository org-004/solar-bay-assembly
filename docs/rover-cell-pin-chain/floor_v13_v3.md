Chain (task 251): V3: no order inside a module; each swage after its own lp (a ceiling).

# rover_cell_v13, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 42.33, bound 19.47, gap 22.86 | 110.62 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_b swage 2/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 41.52, bound 19.25, gap 22.27 | 83.18 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_a swage 4/0 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 44.44, bound 20.25, gap 24.19 | 74.15 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_a swage 6/0 | 0.00 (pin_arm_a) | 32.00 |

Sum free: 128.29 (bound 58.97)

Sum as set: 267.96 (bound 267.96)

Sum process bound: 96.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 42.33 s

-    1.94 -    6.94 pin_arm_c lp 0/0 [checker]
-    2.09 -    7.09 pin_arm_a lp 1/0
-    2.64 -    7.64 pin_arm_b lp 2/1
-    6.94 -    9.94 pin_arm_c swage 0/0 [checker]
-    7.09 -   10.09 pin_arm_a swage 1/0
-    7.64 -   10.64 pin_arm_b swage 2/1
-   11.56 -   16.56 pin_arm_c lp 0/3 [checker]
-   12.02 -   17.02 pin_arm_a lp 1/2
-   12.64 -   17.64 pin_arm_b lp 2/0
-   16.56 -   19.56 pin_arm_c swage 0/3 [checker]
-   17.02 -   20.02 pin_arm_a swage 1/2
-   17.64 -   20.64 pin_arm_b swage 2/0
-   21.65 -   26.65 pin_arm_c lp 0/2 [checker]
-   21.83 -   26.83 pin_arm_a lp 1/3
-   22.37 -   27.37 pin_arm_b lp 2/3
-   26.65 -   29.65 pin_arm_c swage 0/2 [checker]
-   26.83 -   29.83 pin_arm_a swage 1/3
-   27.37 -   30.37 pin_arm_b swage 2/3
-   31.77 -   36.77 pin_arm_c lp 1/1
-   32.20 -   37.20 pin_arm_a lp 0/1
-   32.57 -   37.57 pin_arm_b lp 2/2
-   36.77 -   39.77 pin_arm_c swage 1/1
-   37.20 -   40.20 pin_arm_a swage 0/1
-   37.57 -   40.57 pin_arm_b swage 2/2

## Stage 1, as set: 110.62 s

-   45.76 -   50.76 pin_arm_a lp 0/3
-   45.76 -   50.76 pin_arm_c lp 0/0 [checker]
-   50.76 -   53.76 pin_arm_c swage 0/0 [checker]
-   52.44 -   57.44 pin_arm_a lp 0/2
-   55.38 -   58.38 pin_arm_c swage 0/3 [checker]
-   60.64 -   65.64 pin_arm_c lp 0/1 [checker]
-   65.64 -   68.64 pin_arm_c swage 0/1 [checker]
-   70.26 -   73.26 pin_arm_c swage 0/2 [checker]
-   77.01 -   82.01 pin_arm_a lp 2/1
-   77.01 -   82.01 pin_arm_b lp 2/0
-   77.01 -   82.01 pin_arm_c lp 2/3
-   82.01 -   85.01 pin_arm_a swage 2/1
-   83.78 -   86.78 pin_arm_b swage 2/3
-   84.26 -   89.26 pin_arm_c lp 2/2 [checker]
-   86.94 -   89.94 pin_arm_a swage 2/0
-   89.26 -   92.26 pin_arm_c swage 2/2 [checker]
-   94.25 -   99.25 pin_arm_a lp 1/2
-   94.25 -   99.25 pin_arm_b lp 1/3 [checker]
-   95.00 -  100.00 pin_arm_c lp 1/0 [checker]
-   99.25 -  102.25 pin_arm_b swage 1/3 [checker]
-  100.00 -  103.00 pin_arm_c swage 1/0 [checker]
-  100.91 -  105.91 pin_arm_a lp 1/1
-  104.55 -  107.55 pin_arm_b swage 1/2
-  105.91 -  108.91 pin_arm_c swage 1/1

## Stage 2, free: 41.52 s

-    1.81 -    6.81 pin_arm_c lp 3/3 [checker]
-    2.31 -    7.31 pin_arm_b lp 4/2
-    2.56 -    7.56 pin_arm_a lp 5/1
-    6.81 -    9.81 pin_arm_c swage 3/3 [checker]
-    7.31 -   10.31 pin_arm_b swage 4/2
-    7.56 -   10.56 pin_arm_a swage 5/1
-   11.43 -   16.43 pin_arm_c lp 3/0 [checker]
-   11.92 -   16.92 pin_arm_b lp 5/0
-   12.16 -   17.16 pin_arm_a lp 4/3
-   16.43 -   19.43 pin_arm_c swage 3/0 [checker]
-   16.92 -   19.92 pin_arm_b swage 5/0
-   17.16 -   20.16 pin_arm_a swage 4/3
-   21.51 -   26.51 pin_arm_b lp 5/3
-   21.52 -   26.52 pin_arm_c lp 3/1 [checker]
-   22.88 -   27.88 pin_arm_a lp 3/2
-   26.51 -   29.51 pin_arm_b swage 5/3
-   26.52 -   29.52 pin_arm_c swage 3/1 [checker]
-   27.88 -   30.88 pin_arm_a swage 3/2
-   31.71 -   36.71 pin_arm_b lp 5/2
-   31.77 -   36.77 pin_arm_c lp 4/1
-   32.08 -   37.08 pin_arm_a lp 4/0
-   36.71 -   39.71 pin_arm_b swage 5/2
-   36.77 -   39.77 pin_arm_c swage 4/1
-   37.08 -   40.08 pin_arm_a swage 4/0

## Stage 2, as set: 83.18 s

-   15.22 -   20.22 pin_arm_a lp 3/2
-   22.26 -   27.26 pin_arm_a lp 3/3
-   27.26 -   30.26 pin_arm_c swage 3/3 [checker]
-   28.80 -   33.80 pin_arm_a lp 3/1
-   33.80 -   36.80 pin_arm_c swage 3/1 [checker]
-   35.93 -   40.93 pin_arm_a lp 3/0
-   40.93 -   43.93 pin_arm_c swage 3/0 [checker]
-   46.50 -   51.50 pin_arm_a lp 5/1
-   46.50 -   51.50 pin_arm_b lp 5/3
-   47.21 -   52.21 pin_arm_c lp 5/0 [checker]
-   51.50 -   54.50 pin_arm_b swage 5/3
-   53.43 -   56.43 pin_arm_a swage 5/0
-   54.29 -   57.29 pin_arm_c swage 5/1 [checker]
-   56.70 -   61.70 pin_arm_b lp 5/2
-   58.88 -   61.88 pin_arm_a swage 3/2
-   61.70 -   64.70 pin_arm_b swage 5/2
-   66.98 -   71.98 pin_arm_a lp 4/1
-   66.98 -   71.98 pin_arm_c lp 4/2 [checker]
-   67.59 -   72.59 pin_arm_b lp 4/3 [checker]
-   71.98 -   74.98 pin_arm_a swage 4/1
-   72.59 -   75.59 pin_arm_b swage 4/3 [checker]
-   73.75 -   78.75 pin_arm_c lp 4/0 [checker]
-   77.79 -   80.79 pin_arm_b swage 4/2
-   78.75 -   81.75 pin_arm_a swage 4/0

## Stage 3, free: 44.44 s

-    2.29 -    7.29 pin_arm_a lp 6/2
-    2.44 -    7.44 pin_arm_b lp 8/2
-    3.22 -    8.22 pin_arm_c lp 7/3
-    7.44 -   10.44 pin_arm_b swage 8/2
-    8.22 -   11.22 pin_arm_c swage 7/3
-    8.54 -   13.54 pin_arm_a lp 7/0
-   12.21 -   17.21 pin_arm_b lp 8/3
-   12.93 -   17.93 pin_arm_c lp 8/1
-   14.78 -   17.78 pin_arm_a swage 6/2
-   17.21 -   20.21 pin_arm_b swage 8/3
-   17.93 -   20.93 pin_arm_c swage 8/1
-   19.02 -   22.02 pin_arm_a swage 7/0
-   22.21 -   27.21 pin_arm_b lp 7/1
-   23.06 -   28.06 pin_arm_c lp 7/2 [checker]
-   24.06 -   29.06 pin_arm_a lp 6/3
-   28.06 -   31.06 pin_arm_c swage 7/2 [checker]
-   29.05 -   34.05 pin_arm_b lp 8/0
-   29.06 -   32.06 pin_arm_a swage 6/3
-   34.05 -   37.05 pin_arm_b swage 8/0
-   34.73 -   39.73 pin_arm_c lp 6/1
-   34.84 -   39.84 pin_arm_a lp 6/0
-   38.86 -   41.86 pin_arm_b swage 7/1
-   39.73 -   42.73 pin_arm_c swage 6/1
-   39.84 -   42.84 pin_arm_a swage 6/0

## Stage 3, as set: 74.15 s

-   15.81 -   20.81 pin_arm_a lp 6/1
-   15.81 -   20.81 pin_arm_b lp 6/2
-   15.81 -   20.81 pin_arm_c lp 6/0 [checker]
-   20.81 -   23.81 pin_arm_b swage 6/2
-   20.81 -   23.81 pin_arm_c swage 6/0 [checker]
-   26.00 -   31.00 pin_arm_b lp 6/3 [checker]
-   26.48 -   29.48 pin_arm_c swage 6/1
-   31.00 -   34.00 pin_arm_b swage 6/3 [checker]
-   33.90 -   38.90 pin_arm_a lp 7/1
-   33.90 -   38.90 pin_arm_c lp 7/3
-   35.72 -   40.72 pin_arm_b lp 7/2
-   40.72 -   43.72 pin_arm_b swage 7/2
-   40.83 -   45.83 pin_arm_a lp 7/0
-   41.30 -   44.30 pin_arm_c swage 7/1 [checker]
-   45.73 -   48.73 pin_arm_b swage 7/3
-   45.83 -   48.83 pin_arm_a swage 7/0
-   52.45 -   57.45 pin_arm_b lp 8/2
-   52.45 -   57.45 pin_arm_c lp 8/3
-   57.45 -   60.45 pin_arm_b swage 8/2
-   57.45 -   60.45 pin_arm_c swage 8/3
-   62.47 -   67.47 pin_arm_b lp 8/0
-   62.85 -   67.85 pin_arm_c lp 8/1
-   67.47 -   70.47 pin_arm_b swage 8/0
-   67.85 -   70.85 pin_arm_c swage 8/1
