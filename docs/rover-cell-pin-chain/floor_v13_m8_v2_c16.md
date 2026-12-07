Chain (task 251): V2: lp h0 then h2 in series, then h3 and h1 in any order and at once; each swage after its own lp. R5: 188 pairs of steps of one module by two arms whose least distance at the checker's work poses is under 0.050 m may not overlap in time (exclude_50mm.json).

# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); R1: reach as the checker allows from each arm's present base; 3 pin arms; no index; moves as 242

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 43.60, bound 27.82, gap 15.78 | 114.02 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_c swage 1/1 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 42.38, bound 26.76, gap 15.62 | 87.52 (proven) | 0; 0 (-; -) | pin_arm_a 32 s process; last step pin_arm_c swage 4/1 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 32.08 (proven) | 58.28 (proven) | 0; 0 (-; -) | pin_arm_a 24 s process; last step pin_arm_b swage 7/3 | 0.00 (pin_arm_a) | 21.33 |

Sum free: 118.05 (bound 86.66)

Sum as set: 259.82 (bound 259.82)

Sum process bound: 85.33

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; plan: 1/2 2/0 2/1 2/2 2/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2; plan: 1/1 1/3 2/3

## Stage 1, free: 43.60 s

-    2.16 -    7.16 pin_arm_a lp 0/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    2.76 -    7.76 pin_arm_c lp 1/0 [checker]
-    7.16 -   10.16 pin_arm_a swage 0/0
-    7.31 -   10.31 pin_arm_b swage 2/0
-    7.76 -   10.76 pin_arm_c swage 1/0 [checker]
-   11.82 -   16.82 pin_arm_a lp 0/2
-   12.52 -   17.52 pin_arm_c lp 1/2 [checker]
-   12.72 -   17.72 pin_arm_b lp 2/2
-   16.82 -   19.82 pin_arm_a swage 0/2
-   17.52 -   20.52 pin_arm_c swage 1/2 [checker]
-   17.72 -   20.72 pin_arm_b swage 2/2
-   22.20 -   27.20 pin_arm_a lp 1/3
-   22.85 -   27.85 pin_arm_c lp 0/1 [checker]
-   22.92 -   27.92 pin_arm_b lp 2/3
-   27.20 -   30.20 pin_arm_a swage 1/3
-   27.85 -   30.85 pin_arm_c swage 0/1 [checker]
-   27.92 -   30.92 pin_arm_b swage 2/3
-   32.41 -   37.41 pin_arm_a lp 0/3
-   33.07 -   38.07 pin_arm_b lp 2/1
-   33.11 -   38.11 pin_arm_c lp 1/1
-   37.41 -   40.41 pin_arm_a swage 0/3
-   38.07 -   41.07 pin_arm_b swage 2/1
-   38.11 -   41.11 pin_arm_c swage 1/1

## Stage 1, as set: 114.02 s

-   45.76 -   50.76 pin_arm_a lp 0/0
-   50.76 -   53.76 pin_arm_a swage 0/0
-   50.76 -   55.76 pin_arm_c lp 0/2 [checker]
-   55.76 -   58.76 pin_arm_c swage 0/2 [checker]
-   55.76 -   60.76 pin_arm_a lp 0/1
-   60.76 -   63.76 pin_arm_a swage 0/1
-   60.85 -   65.85 pin_arm_c lp 0/3 [checker]
-   65.85 -   68.85 pin_arm_c swage 0/3 [checker]
-   76.35 -   81.35 pin_arm_a lp 2/0
-   81.35 -   84.35 pin_arm_c swage 2/0 [checker]
-   81.35 -   86.35 pin_arm_b lp 2/2
-   86.35 -   89.35 pin_arm_b swage 2/2
-   86.35 -   91.35 pin_arm_a lp 2/1
-   86.48 -   91.48 pin_arm_c lp 2/3
-   91.48 -   94.48 pin_arm_c swage 2/3
-   92.03 -   95.03 pin_arm_b swage 2/1
-   93.59 -   98.59 pin_arm_a lp 1/0
-   98.59 -  101.59 pin_arm_a swage 1/0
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
-   11.83 -   16.83 pin_arm_a lp 4/2
-   12.04 -   17.05 pin_arm_b lp 5/2
-   16.82 -   19.82 pin_arm_c swage 3/2 [checker]
-   16.83 -   19.83 pin_arm_a swage 4/2
-   17.05 -   20.05 pin_arm_b swage 5/2
-   21.75 -   26.75 pin_arm_a lp 3/3
-   21.95 -   26.95 pin_arm_c lp 4/3
-   21.99 -   26.99 pin_arm_b lp 5/3
-   26.75 -   29.75 pin_arm_a swage 3/3
-   26.95 -   29.95 pin_arm_c swage 4/3
-   26.99 -   29.99 pin_arm_b swage 5/3
-   31.29 -   36.29 pin_arm_a lp 3/1
-   31.79 -   36.79 pin_arm_b lp 5/1
-   32.35 -   37.35 pin_arm_c lp 4/1
-   36.29 -   39.29 pin_arm_a swage 3/1
-   36.79 -   39.79 pin_arm_b swage 5/1
-   37.35 -   40.35 pin_arm_c swage 4/1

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
-   51.61 -   54.61 pin_arm_a swage 5/0
-   51.61 -   56.61 pin_arm_b lp 5/2
-   56.61 -   59.61 pin_arm_b swage 5/2
-   56.61 -   61.61 pin_arm_a lp 5/1
-   56.61 -   61.61 pin_arm_c lp 5/3
-   61.61 -   64.61 pin_arm_c swage 5/3
-   67.02 -   70.02 pin_arm_c swage 5/1 [checker]
-   67.09 -   72.09 pin_arm_a lp 4/0
-   72.09 -   75.09 pin_arm_a swage 4/0
-   72.09 -   77.09 pin_arm_b lp 4/2
-   77.09 -   80.09 pin_arm_b swage 4/2
-   77.09 -   82.09 pin_arm_a lp 4/1
-   77.09 -   82.09 pin_arm_c lp 4/3
-   82.09 -   85.09 pin_arm_a swage 4/1
-   82.09 -   85.09 pin_arm_c swage 4/3

## Stage 3, free: 32.08 s

-    1.45 -    6.45 pin_arm_a lp 6/0
-    2.24 -    7.24 pin_arm_b lp 7/0
-    6.45 -    9.45 pin_arm_a swage 6/0
-    7.24 -   10.24 pin_arm_b swage 7/0
-    7.24 -   12.24 pin_arm_c lp 7/2 [checker]
-   11.86 -   16.86 pin_arm_b lp 6/2
-   12.24 -   15.24 pin_arm_c swage 7/2 [checker]
-   12.24 -   17.24 pin_arm_a lp 7/1
-   16.86 -   19.86 pin_arm_b swage 6/2
-   17.24 -   20.24 pin_arm_a swage 7/1
-   18.92 -   23.92 pin_arm_c lp 6/1
-   21.48 -   26.48 pin_arm_a lp 6/3
-   21.70 -   26.70 pin_arm_b lp 7/3
-   23.92 -   26.92 pin_arm_c swage 6/1
-   26.48 -   29.48 pin_arm_a swage 6/3
-   26.70 -   29.70 pin_arm_b swage 7/3

## Stage 3, as set: 58.28 s

-   16.51 -   21.51 pin_arm_a lp 6/0
-   21.51 -   24.51 pin_arm_a swage 6/0
-   21.51 -   26.51 pin_arm_b lp 6/2
-   26.51 -   29.51 pin_arm_b swage 6/2
-   26.51 -   31.51 pin_arm_a lp 6/1
-   26.51 -   31.51 pin_arm_c lp 6/3
-   31.51 -   34.51 pin_arm_c swage 6/3
-   34.90 -   39.90 pin_arm_a lp 7/0
-   39.90 -   42.90 pin_arm_a swage 7/0
-   39.90 -   44.90 pin_arm_b lp 7/2
-   44.90 -   47.90 pin_arm_c swage 7/2 [checker]
-   44.90 -   49.90 pin_arm_a lp 7/1
-   47.90 -   52.90 pin_arm_b lp 7/3
-   49.90 -   52.90 pin_arm_c swage 7/1 [checker]
-   52.35 -   55.35 pin_arm_a swage 6/1
-   52.90 -   55.90 pin_arm_b swage 7/3
