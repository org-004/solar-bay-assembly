# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); pin_arm_c locates, pins and swages (R1); moves as 234

Legs (the plan's, least; pin_arm_c lp = its swage legs): pin_arm_a lp approach 0.374, pin_arm_a lp retreat 0.361, pin_arm_a swage approach 0.374, pin_arm_a swage retreat 0.361, pin_arm_b lp approach 0.374, pin_arm_b lp retreat 0.361, pin_arm_b swage approach 0.374, pin_arm_b swage retreat 0.320, pin_arm_c lp approach 0.374, pin_arm_c lp retreat 0.315, pin_arm_c swage approach 0.374, pin_arm_c swage retreat 0.315

Solver: CP-SAT, 2 workers, interleaved, deterministic limit 60 per solve.

| stage | modules (slot) | module sets end (plan, from the stage's opening) | free | as set | process: most one arm must do | process: total / 3 | solves (free; as set) | pin_arm_c's poses from another stage | holes pin_arm_c has no pose at |
|---|---|---|---:|---:|---:|---:|---|---|---|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 56.87 (proven) | 124.09 (proven) | 40.00 (pin_arm_a) | 32.00 | 1; 1 | 1/1 from module 6; 2/3 from module 7 | 0/0, 0/1, 0/2, 0/3, 1/0, 1/2, 2/0, 2/1, 2/2 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 58.79 (proven) | 96.46 (proven) | 40.00 (pin_arm_a) | 32.00 | 1; 1 | 4/1 from module 6; 5/3 from module 7 | 3/0, 3/1, 3/2, 3/3, 4/0, 4/2, 5/0, 5/1, 5/2 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 39.70 (proven) | 65.11 (proven) | 8.00 (pin_arm_a) | 21.33 | 1; 1 | - | 6/0, 6/2, 7/0, 7/1, 7/2 |

Sum over the stages: free 155.36 (floor 155.36), as set 285.66 (floor 285.66); process bound 101.33 s (each stage's larger figure).

## Stage 1, free: 56.87 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    2.16 -    7.16 pin_arm_a lp 0/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    8.82 -   13.82 pin_arm_a lp 0/2
-    9.76 -   14.76 pin_arm_b lp 2/2
-   14.76 -   19.76 pin_arm_c lp 2/3
-   15.31 -   20.31 pin_arm_a lp 1/0
-   20.31 -   25.31 pin_arm_b lp 1/2
-   21.81 -   26.81 pin_arm_a lp 0/3
-   25.31 -   30.31 pin_arm_c lp 1/3
-   27.59 -   32.59 pin_arm_b lp 2/1
-   28.63 -   33.63 pin_arm_a lp 0/1
-   32.71 -   37.71 pin_arm_c lp 1/1
-   33.63 -   36.63 pin_arm_a swage 0/1
-   35.30 -   38.30 pin_arm_b swage 2/2
-   37.71 -   40.71 pin_arm_c swage 1/1
-   38.17 -   41.17 pin_arm_a swage 0/2
-   40.98 -   43.98 pin_arm_b swage 2/1
-   42.65 -   45.65 pin_arm_a swage 1/0
-   45.44 -   48.44 pin_arm_c swage 2/3
-   46.22 -   49.22 pin_arm_b swage 1/2
-   47.16 -   50.16 pin_arm_a swage 0/3
-   51.38 -   54.38 pin_arm_c swage 1/3
-   51.49 -   54.49 pin_arm_b swage 2/0
-   51.72 -   54.72 pin_arm_a swage 0/0

## Stage 1, as set: 124.09 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   45.76 -   50.76 pin_arm_a lp 0/0
-   52.43 -   57.43 pin_arm_a lp 0/2
-   59.11 -   64.11 pin_arm_a lp 0/3
-   65.92 -   70.92 pin_arm_a lp 0/1
-   70.92 -   73.92 pin_arm_a swage 0/1
-   76.35 -   81.35 pin_arm_a lp 2/0
-   81.35 -   86.35 pin_arm_b lp 2/2
-   83.11 -   86.11 pin_arm_a swage 0/0
-   86.35 -   91.35 pin_arm_c lp 2/3
-   87.78 -   90.78 pin_arm_a swage 0/2
-   91.35 -   96.35 pin_arm_b lp 2/1
-   93.59 -   98.59 pin_arm_a lp 1/0
-   98.63 -  103.63 pin_arm_b lp 1/2
-  100.09 -  103.09 pin_arm_a swage 0/3
-  103.63 -  108.63 pin_arm_c lp 1/3
-  104.75 -  107.75 pin_arm_a swage 2/0
-  105.91 -  108.91 pin_arm_b swage 2/1
-  109.35 -  114.35 pin_arm_a lp 1/1
-  111.11 -  114.11 pin_arm_c swage 2/3
-  111.59 -  114.59 pin_arm_b swage 2/2
-  114.35 -  117.35 pin_arm_a swage 1/1
-  116.58 -  119.58 pin_arm_c swage 1/3
-  117.34 -  120.34 pin_arm_b swage 1/2
-  119.02 -  122.02 pin_arm_a swage 1/0

## Stage 2, free: 58.79 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    2.31 -    7.31 pin_arm_b lp 5/0
-    2.42 -    7.42 pin_arm_a lp 3/0
-    9.09 -   14.09 pin_arm_b lp 5/2
-   10.01 -   15.01 pin_arm_a lp 3/2
-   14.09 -   19.09 pin_arm_c lp 5/3
-   16.22 -   21.22 pin_arm_a lp 4/0
-   19.09 -   24.09 pin_arm_b lp 5/1
-   23.26 -   28.26 pin_arm_a lp 3/3
-   24.09 -   27.09 pin_arm_b swage 5/1
-   24.27 -   27.27 pin_arm_c swage 5/3
-   29.08 -   34.08 pin_arm_b lp 4/2
-   29.80 -   34.80 pin_arm_a lp 3/1
-   34.08 -   39.08 pin_arm_c lp 4/3
-   34.80 -   37.80 pin_arm_a swage 3/1
-   39.35 -   42.35 pin_arm_a swage 3/3
-   40.56 -   43.56 pin_arm_b swage 5/2
-   41.48 -   46.48 pin_arm_c lp 4/1
-   44.56 -   47.56 pin_arm_a swage 3/0
-   45.29 -   48.29 pin_arm_b swage 5/0
-   46.48 -   49.48 pin_arm_c swage 4/1
-   50.00 -   53.00 pin_arm_b swage 4/2
-   50.15 -   53.15 pin_arm_a swage 4/0
-   51.89 -   54.89 pin_arm_c swage 4/3
-   54.35 -   57.35 pin_arm_a swage 3/2

## Stage 2, as set: 96.46 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   15.22 -   20.22 pin_arm_a lp 3/0
-   22.80 -   27.80 pin_arm_a lp 3/2
-   29.84 -   34.84 pin_arm_a lp 3/3
-   36.39 -   41.39 pin_arm_a lp 3/1
-   41.39 -   44.39 pin_arm_a swage 3/1
-   46.61 -   51.61 pin_arm_a lp 5/0
-   51.61 -   56.61 pin_arm_b lp 5/2
-   53.64 -   56.64 pin_arm_a swage 3/3
-   56.61 -   61.61 pin_arm_c lp 5/3
-   59.02 -   62.02 pin_arm_a swage 3/2
-   61.61 -   66.61 pin_arm_b lp 5/1
-   66.61 -   69.61 pin_arm_b swage 5/1
-   67.09 -   72.09 pin_arm_a lp 4/0
-   71.41 -   74.41 pin_arm_c swage 5/3
-   72.09 -   77.09 pin_arm_b lp 4/2
-   74.68 -   77.68 pin_arm_a swage 3/0
-   77.09 -   82.09 pin_arm_c lp 4/3
-   78.84 -   81.84 pin_arm_b swage 5/0
-   82.09 -   87.09 pin_arm_a lp 4/1
-   83.58 -   86.58 pin_arm_b swage 5/2
-   87.09 -   90.09 pin_arm_a swage 4/1
-   88.59 -   91.59 pin_arm_b swage 4/2
-   90.13 -   93.13 pin_arm_c swage 4/3
-   92.02 -   95.02 pin_arm_a swage 4/0

## Stage 3, free: 39.70 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    1.45 -    6.45 pin_arm_a lp 6/0
-    2.24 -    7.24 pin_arm_b lp 7/0
-    8.82 -   13.82 pin_arm_a lp 6/2
-    9.54 -   14.54 pin_arm_b lp 7/2
-   14.54 -   19.54 pin_arm_c lp 7/3
-   15.86 -   20.86 pin_arm_a lp 6/3
-   19.54 -   24.54 pin_arm_b lp 7/1
-   22.68 -   27.68 pin_arm_c lp 6/1
-   24.54 -   27.54 pin_arm_a swage 7/0
-   24.54 -   27.54 pin_arm_b swage 7/1
-   27.68 -   30.68 pin_arm_c swage 6/1
-   29.03 -   32.03 pin_arm_a swage 6/2
-   29.31 -   32.31 pin_arm_b swage 7/2
-   33.09 -   36.09 pin_arm_c swage 6/3
-   34.33 -   37.33 pin_arm_b swage 7/3
-   34.40 -   37.40 pin_arm_a swage 6/0

## Stage 3, as set: 65.11 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   16.51 -   21.51 pin_arm_a lp 6/0
-   21.51 -   26.51 pin_arm_b lp 6/2
-   26.51 -   31.51 pin_arm_a lp 6/3
-   31.51 -   36.51 pin_arm_c lp 6/1
-   34.90 -   39.90 pin_arm_a lp 7/0
-   36.51 -   39.51 pin_arm_c swage 6/1
-   39.90 -   44.90 pin_arm_b lp 7/2
-   42.35 -   45.35 pin_arm_a swage 6/0
-   44.90 -   49.90 pin_arm_c lp 7/3
-   47.12 -   50.12 pin_arm_b swage 6/2
-   49.90 -   54.90 pin_arm_a lp 7/1
-   52.38 -   55.38 pin_arm_c swage 6/3
-   54.90 -   57.90 pin_arm_a swage 7/1
-   54.90 -   57.90 pin_arm_b swage 7/2
-   57.85 -   60.85 pin_arm_c swage 7/3
-   59.83 -   62.83 pin_arm_a swage 7/0
