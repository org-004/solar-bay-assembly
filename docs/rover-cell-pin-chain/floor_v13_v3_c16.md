Chain (task 251): V3: no order inside a module; each swage after its own lp (a ceiling). R5: 188 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_50mm.json).

# rover_cell_v13, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 42.33, bound 19.51, gap 22.82 | 110.99 (proven) | 0; 0 (-; -) | pin_arm_b 32 s process; last step pin_arm_c swage 0/2 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 41.52, bound 19.20, gap 22.32 | 83.34 (proven) | 0; 0 (-; -) | pin_arm_c 32 s process; last step pin_arm_a swage 3/2 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 43.62, bound 20.29, gap 23.33 | 74.15 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_c swage 6/1 | 0.00 (pin_arm_a) | 32.00 |

Sum free: 127.47 (bound 59.00)

Sum as set: 268.49 (bound 268.49)

Sum process bound: 96.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 42.33 s

-    1.81 -    6.81 pin_arm_b lp 2/2
-    2.16 -    7.16 pin_arm_a lp 0/0
-    2.76 -    7.76 pin_arm_c lp 1/0 [checker]
-    6.81 -    9.81 pin_arm_b swage 2/2
-    7.16 -   10.16 pin_arm_a swage 0/0
-    7.76 -   10.76 pin_arm_c swage 1/0 [checker]
-   11.71 -   16.71 pin_arm_a lp 1/1
-   12.01 -   17.01 pin_arm_b lp 2/3
-   12.64 -   17.64 pin_arm_c lp 1/3
-   16.71 -   19.71 pin_arm_a swage 1/1
-   17.01 -   20.01 pin_arm_b swage 2/3
-   17.64 -   20.64 pin_arm_c swage 1/3
-   21.18 -   26.18 pin_arm_a lp 0/3
-   21.74 -   26.74 pin_arm_b lp 2/0
-   22.31 -   27.31 pin_arm_c lp 0/1 [checker]
-   26.18 -   29.18 pin_arm_a swage 0/3
-   26.74 -   29.74 pin_arm_b swage 2/0
-   27.31 -   30.31 pin_arm_c swage 0/1 [checker]
-   30.98 -   35.98 pin_arm_a lp 1/2
-   31.74 -   36.74 pin_arm_b lp 2/1
-   31.93 -   36.93 pin_arm_c lp 0/2 [checker]
-   35.98 -   38.98 pin_arm_a swage 1/2
-   36.74 -   39.74 pin_arm_b swage 2/1
-   36.93 -   39.93 pin_arm_c swage 0/2 [checker]

## Stage 1, as set: 110.99 s

-   45.76 -   50.76 pin_arm_a lp 0/2
-   45.76 -   50.76 pin_arm_c lp 0/3 [checker]
-   52.38 -   57.38 pin_arm_c lp 0/0 [checker]
-   52.44 -   55.44 pin_arm_a swage 0/3
-   57.38 -   62.38 pin_arm_a lp 0/1
-   62.38 -   65.39 pin_arm_a swage 0/1
-   67.19 -   70.19 pin_arm_a swage 0/0
-   71.86 -   74.86 pin_arm_a swage 0/2
-   77.01 -   82.01 pin_arm_b lp 2/2
-   77.01 -   82.01 pin_arm_c lp 2/3
-   77.16 -   82.16 pin_arm_a lp 2/1
-   82.01 -   85.01 pin_arm_b swage 2/2
-   82.16 -   85.16 pin_arm_a swage 2/1
-   85.16 -   90.16 pin_arm_c lp 2/0 [checker]
-   87.21 -   90.21 pin_arm_b swage 2/3
-   90.16 -   93.16 pin_arm_c swage 2/0 [checker]
-   94.25 -   99.25 pin_arm_a lp 1/1
-   94.25 -   99.25 pin_arm_b lp 1/2
-   95.90 -  100.90 pin_arm_c lp 1/3
-   99.25 -  102.25 pin_arm_b swage 1/2
-  100.91 -  105.91 pin_arm_a lp 1/0
-  104.55 -  107.55 pin_arm_b swage 1/3 [checker]
-  105.91 -  108.91 pin_arm_a swage 1/0
-  105.92 -  108.92 pin_arm_c swage 1/1

## Stage 2, free: 41.52 s

-    1.81 -    6.81 pin_arm_c lp 3/3 [checker]
-    2.13 -    7.13 pin_arm_b lp 5/3
-    2.56 -    7.56 pin_arm_a lp 5/1
-    6.81 -    9.81 pin_arm_c swage 3/3 [checker]
-    7.13 -   10.13 pin_arm_b swage 5/3
-    7.56 -   10.56 pin_arm_a swage 5/1
-   11.43 -   16.43 pin_arm_c lp 3/0 [checker]
-   11.71 -   16.71 pin_arm_b lp 5/0
-   12.16 -   17.16 pin_arm_a lp 4/3
-   16.43 -   19.43 pin_arm_c swage 3/0 [checker]
-   16.71 -   19.71 pin_arm_b swage 5/0
-   17.16 -   20.16 pin_arm_a swage 4/3
-   21.32 -   26.32 pin_arm_b lp 4/2
-   21.52 -   26.52 pin_arm_c lp 3/1 [checker]
-   22.88 -   27.88 pin_arm_a lp 4/0
-   26.32 -   29.32 pin_arm_b swage 4/2
-   26.52 -   29.52 pin_arm_c swage 3/1 [checker]
-   27.88 -   30.88 pin_arm_a swage 4/0
-   31.73 -   36.73 pin_arm_b lp 5/2
-   31.77 -   36.77 pin_arm_c lp 4/1
-   32.08 -   37.08 pin_arm_a lp 3/2
-   36.73 -   39.73 pin_arm_b swage 5/2
-   36.77 -   39.77 pin_arm_c swage 4/1
-   37.08 -   40.08 pin_arm_a swage 3/2

## Stage 2, as set: 83.34 s

-   15.22 -   20.22 pin_arm_c lp 3/1 [checker]
-   15.22 -   20.22 pin_arm_a lp 3/3
-   20.22 -   23.22 pin_arm_a swage 3/3
-   22.43 -   27.43 pin_arm_c lp 3/0 [checker]
-   25.26 -   30.26 pin_arm_a lp 3/2
-   30.26 -   33.26 pin_arm_c swage 3/2 [checker]
-   32.39 -   35.39 pin_arm_a swage 3/1
-   35.39 -   38.39 pin_arm_c swage 3/0 [checker]
-   46.50 -   51.50 pin_arm_b lp 5/3
-   46.50 -   51.50 pin_arm_c lp 5/0 [checker]
-   51.50 -   54.50 pin_arm_b swage 5/3
-   51.50 -   54.50 pin_arm_a swage 5/0
-   54.50 -   59.50 pin_arm_c lp 5/2 [checker]
-   56.66 -   61.66 pin_arm_b lp 5/1
-   59.50 -   62.50 pin_arm_c swage 5/2 [checker]
-   61.66 -   64.66 pin_arm_b swage 5/1
-   66.98 -   71.98 pin_arm_a lp 4/1
-   66.98 -   71.98 pin_arm_b lp 4/2
-   66.98 -   71.98 pin_arm_c lp 4/3
-   71.98 -   74.98 pin_arm_b swage 4/2
-   71.98 -   74.98 pin_arm_c swage 4/3
-   73.91 -   78.91 pin_arm_a lp 4/0
-   77.39 -   80.39 pin_arm_c swage 4/1
-   78.91 -   81.91 pin_arm_a swage 4/0

## Stage 3, free: 43.62 s

-    2.29 -    7.29 pin_arm_a lp 6/2
-    2.76 -    7.76 pin_arm_c lp 6/0 [checker]
-    2.80 -    7.80 pin_arm_b lp 8/0
-    7.29 -   10.29 pin_arm_a swage 6/2
-    7.76 -   10.76 pin_arm_c swage 6/0 [checker]
-    7.80 -   10.80 pin_arm_b swage 8/0
-   11.54 -   16.54 pin_arm_a lp 7/0
-   12.03 -   17.03 pin_arm_b lp 7/2
-   12.93 -   17.93 pin_arm_c lp 7/3
-   16.54 -   19.54 pin_arm_a swage 7/0
-   17.03 -   20.03 pin_arm_b swage 7/2
-   17.93 -   20.93 pin_arm_c swage 7/3
-   22.02 -   27.02 pin_arm_b lp 8/2
-   22.04 -   27.04 pin_arm_a lp 6/3
-   22.64 -   27.64 pin_arm_c lp 8/1
-   27.02 -   30.02 pin_arm_b swage 8/2
-   27.64 -   30.64 pin_arm_c swage 8/1
-   28.52 -   33.52 pin_arm_a lp 7/1
-   31.79 -   36.79 pin_arm_b lp 8/3
-   33.52 -   36.52 pin_arm_a swage 7/1
-   33.91 -   38.91 pin_arm_c lp 6/1
-   36.79 -   39.79 pin_arm_b swage 8/3
-   38.01 -   41.01 pin_arm_a swage 6/3
-   38.91 -   41.91 pin_arm_c swage 6/1

## Stage 3, as set: 74.15 s

-   15.81 -   20.81 pin_arm_a lp 6/0
-   15.81 -   20.81 pin_arm_b lp 6/3 [checker]
-   15.81 -   20.81 pin_arm_c lp 6/1
-   20.81 -   23.81 pin_arm_c swage 6/1
-   23.59 -   26.59 pin_arm_a swage 6/3
-   26.48 -   29.48 pin_arm_c swage 6/0 [checker]
-   26.59 -   31.59 pin_arm_b lp 6/2
-   31.59 -   34.59 pin_arm_a swage 6/2
-   33.90 -   38.90 pin_arm_b lp 7/2
-   33.90 -   38.90 pin_arm_c lp 7/1 [checker]
-   35.84 -   40.84 pin_arm_a lp 7/0
-   38.90 -   41.90 pin_arm_b swage 7/2
-   40.84 -   43.84 pin_arm_a swage 7/0
-   41.30 -   46.30 pin_arm_c lp 7/3
-   45.77 -   48.77 pin_arm_a swage 7/1
-   46.30 -   49.30 pin_arm_b swage 7/3
-   52.45 -   57.45 pin_arm_c lp 8/3
-   52.45 -   57.45 pin_arm_b lp 8/2
-   57.45 -   60.45 pin_arm_c swage 8/3
-   57.45 -   60.45 pin_arm_b swage 8/2
-   62.47 -   67.47 pin_arm_b lp 8/0
-   62.85 -   67.85 pin_arm_c lp 8/1
-   67.47 -   70.47 pin_arm_b swage 8/0
-   67.85 -   70.85 pin_arm_c swage 8/1
