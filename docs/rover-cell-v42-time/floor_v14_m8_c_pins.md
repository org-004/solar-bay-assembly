# rover_cell_v14_m8, bay 0: the pin side's floor per stage (s); pin_arm_c locates, pins and swages (R1); moves as 234

Legs (the plan's, least; pin_arm_c lp = its swage legs): pin_arm_a lp approach 0.374, pin_arm_a lp retreat 0.361, pin_arm_a swage approach 0.374, pin_arm_a swage retreat 0.361, pin_arm_b lp approach 0.374, pin_arm_b lp retreat 0.361, pin_arm_b swage approach 0.374, pin_arm_b swage retreat 0.320, pin_arm_c lp approach 0.374, pin_arm_c lp retreat 0.315, pin_arm_c swage approach 0.374, pin_arm_c swage retreat 0.315

Solver: CP-SAT, 2 workers, interleaved, deterministic limit 60 per solve.

| stage | modules (slot) | module sets end (plan, from the stage's opening) | free | as set | process: most one arm must do | process: total / 3 | solves (free; as set) | pin_arm_c's poses from another stage | holes pin_arm_c has no pose at |
|---|---|---|---:|---:|---:|---:|---|---|---|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 42.12, 1: 88.13, 2: 72.56 | 56.87 (proven) | 119.58 (proven) | 40.00 (pin_arm_a) | 32.00 | 1; 1 | 1/1 from module 6; 2/3 from module 7 | 0/0, 0/1, 0/2, 0/3, 1/0, 1/2, 2/0, 2/1, 2/2 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 13.80, 4: 61.97, 5: 45.09 | 58.79 (proven) | 92.73 (proven) | 40.00 (pin_arm_a) | 32.00 | 1; 1 | 4/1 from module 6; 5/3 from module 7 | 3/0, 3/1, 3/2, 3/3, 4/0, 4/2, 5/0, 5/1, 5/2 |
| 3 | 6 (1), 7 (2) | 6: 14.30, 7: 32.30 | 39.70 (proven) | 62.50 (proven) | 8.00 (pin_arm_a) | 21.33 | 1; 1 | - | 6/0, 6/2, 7/0, 7/1, 7/2 |

Sum over the stages: free 155.36 (floor 155.36), as set 274.82 (floor 274.82); process bound 101.33 s (each stage's larger figure).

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

## Stage 1, as set: 119.58 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   42.12 -   47.12 pin_arm_a lp 0/0
-   48.78 -   53.78 pin_arm_a lp 0/2
-   55.46 -   60.46 pin_arm_a lp 0/3
-   62.28 -   67.28 pin_arm_a lp 0/1
-   67.28 -   70.28 pin_arm_a swage 0/1
-   72.56 -   77.56 pin_arm_a lp 2/0
-   77.56 -   82.56 pin_arm_b lp 2/2
-   79.32 -   82.32 pin_arm_a swage 0/0
-   82.56 -   87.56 pin_arm_c lp 2/3
-   83.99 -   86.99 pin_arm_a swage 0/2
-   87.56 -   92.56 pin_arm_b lp 2/1
-   88.47 -   93.47 pin_arm_a lp 1/0
-   94.84 -   99.84 pin_arm_b lp 1/2
-   94.97 -   97.97 pin_arm_a swage 0/3
-   99.63 -  102.63 pin_arm_a swage 2/0
-   99.84 -  104.84 pin_arm_c lp 1/3
-  102.56 -  105.56 pin_arm_b swage 2/2
-  104.84 -  109.84 pin_arm_a lp 1/1
-  107.31 -  110.31 pin_arm_c swage 2/3
-  108.23 -  111.23 pin_arm_b swage 2/1
-  109.84 -  112.84 pin_arm_a swage 1/1
-  112.78 -  115.78 pin_arm_c swage 1/3
-  113.47 -  116.47 pin_arm_b swage 1/2
-  114.50 -  117.50 pin_arm_a swage 1/0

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

## Stage 2, as set: 92.73 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   13.80 -   18.80 pin_arm_a lp 3/0
-   21.39 -   26.39 pin_arm_a lp 3/2
-   28.43 -   33.43 pin_arm_a lp 3/3
-   34.98 -   39.98 pin_arm_a lp 3/1
-   39.98 -   42.98 pin_arm_a swage 3/1
-   45.09 -   50.09 pin_arm_a lp 5/0
-   50.09 -   55.09 pin_arm_b lp 5/2
-   51.91 -   54.91 pin_arm_a swage 3/0
-   55.09 -   60.09 pin_arm_c lp 5/3
-   57.12 -   60.12 pin_arm_a swage 3/3
-   60.09 -   65.09 pin_arm_b lp 5/1
-   62.16 -   67.16 pin_arm_a lp 4/0
-   65.09 -   68.09 pin_arm_c swage 5/3
-   67.16 -   72.16 pin_arm_b lp 4/2
-   70.69 -   73.69 pin_arm_a swage 5/1
-   72.16 -   77.16 pin_arm_c lp 4/3
-   74.69 -   77.69 pin_arm_b swage 5/2
-   77.16 -   82.16 pin_arm_a lp 4/1
-   82.16 -   85.16 pin_arm_b swage 4/2
-   82.16 -   85.16 pin_arm_c swage 4/3
-   84.09 -   87.09 pin_arm_a swage 3/2
-   86.87 -   89.87 pin_arm_b swage 5/0
-   87.57 -   90.57 pin_arm_c swage 4/1
-   88.30 -   91.30 pin_arm_a swage 4/0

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

## Stage 3, as set: 62.50 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   14.30 -   19.30 pin_arm_a lp 6/0
-   19.30 -   24.30 pin_arm_b lp 6/2
-   24.30 -   29.30 pin_arm_a lp 6/3
-   29.30 -   34.30 pin_arm_c lp 6/1
-   32.30 -   37.30 pin_arm_a lp 7/0
-   34.30 -   37.30 pin_arm_c swage 6/1
-   37.30 -   42.30 pin_arm_b lp 7/2
-   39.75 -   42.75 pin_arm_a swage 6/0
-   42.30 -   47.30 pin_arm_c lp 7/3
-   44.52 -   47.52 pin_arm_b swage 6/2
-   47.30 -   52.30 pin_arm_a lp 7/1
-   49.77 -   52.77 pin_arm_c swage 6/3
-   52.30 -   55.30 pin_arm_a swage 7/1
-   52.30 -   55.30 pin_arm_b swage 7/2
-   55.24 -   58.24 pin_arm_c swage 7/3
-   57.23 -   60.23 pin_arm_a swage 7/0
