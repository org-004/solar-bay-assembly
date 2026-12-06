# rover_cell_v13, bay 0: the pin side's floor per stage (s); pin_arm_c locates, pins and swages (R1); every pin-arm move 0 s (R2)

Legs (the plan's, least; pin_arm_c lp = its swage legs): pin_arm_a lp approach 0.374, pin_arm_a lp retreat 0.361, pin_arm_a swage approach 0.374, pin_arm_a swage retreat 0.361, pin_arm_b lp approach 0.374, pin_arm_b lp retreat 0.361, pin_arm_b swage approach 0.374, pin_arm_b swage retreat 0.320, pin_arm_c lp approach 0.374, pin_arm_c lp retreat 0.315, pin_arm_c swage approach 0.374, pin_arm_c swage retreat 0.315

Solver: CP-SAT, 2 workers, interleaved, deterministic limit 60 per solve.

| stage | modules (slot) | module sets end (plan, from the stage's opening) | free | as set | process: most one arm must do | process: total / 3 | solves (free; as set) | pin_arm_c's poses from another stage | holes pin_arm_c has no pose at |
|---|---|---|---:|---:|---:|---:|---|---|---|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 46.62 (proven) | 121.25 (proven) | 40.00 (pin_arm_a) | 32.00 | 1; 1 | 1/1 from module 6; 2/3 from module 7 | 0/0, 0/1, 0/2, 0/3, 1/0, 1/2, 2/0, 2/1, 2/2 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 46.62 (proven) | 93.99 (proven) | 40.00 (pin_arm_a) | 32.00 | 1; 1 | 4/1 from module 6; 5/3 from module 7 | 3/0, 3/1, 3/2, 3/3, 4/0, 4/2, 5/0, 5/1, 5/2 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 41.24 (proven) | 80.89 (proven) | 24.00 (pin_arm_b) | 32.00 | 1; 1 | - | 6/0, 6/2, 7/0, 7/1, 7/2, 8/0, 8/2 |

Sum over the stages: free 134.47 (floor 134.47), as set 296.13 (floor 296.13); process bound 112.00 s (each stage's larger figure).

## Stage 1, free: 46.62 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    0.37 -    5.37 pin_arm_a lp 0/0
-    0.37 -    5.37 pin_arm_b lp 2/0
-    6.11 -   11.11 pin_arm_a lp 0/2
-    6.11 -   11.11 pin_arm_b lp 2/2
-   11.11 -   16.11 pin_arm_c lp 2/3
-   11.84 -   16.84 pin_arm_a lp 1/0
-   16.11 -   21.11 pin_arm_b lp 2/1
-   17.58 -   22.58 pin_arm_a lp 0/3
-   21.84 -   26.84 pin_arm_b lp 1/2
-   23.31 -   28.31 pin_arm_a lp 0/1
-   26.84 -   31.84 pin_arm_c lp 1/3
-   27.58 -   30.58 pin_arm_b swage 2/0
-   28.31 -   31.31 pin_arm_a swage 0/1
-   31.84 -   34.84 pin_arm_b swage 2/3
-   32.05 -   35.05 pin_arm_a swage 0/2
-   32.53 -   37.53 pin_arm_c lp 1/1
-   35.54 -   38.54 pin_arm_b swage 2/1
-   35.78 -   38.78 pin_arm_a swage 0/0
-   38.22 -   41.22 pin_arm_c swage 1/3
-   39.23 -   42.23 pin_arm_b swage 1/2
-   39.52 -   42.52 pin_arm_a swage 0/3
-   41.91 -   44.91 pin_arm_c swage 1/1
-   42.92 -   45.92 pin_arm_b swage 2/2
-   43.25 -   46.25 pin_arm_a swage 1/0

## Stage 1, as set: 121.25 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   45.76 -   50.76 pin_arm_a lp 0/0
-   51.50 -   56.50 pin_arm_a lp 0/2
-   57.23 -   62.23 pin_arm_a lp 0/3
-   62.97 -   67.97 pin_arm_a lp 0/1
-   67.97 -   70.97 pin_arm_a swage 0/1
-   71.70 -   74.70 pin_arm_a swage 0/3
-   75.44 -   78.44 pin_arm_a swage 0/2
-   79.17 -   84.17 pin_arm_a lp 2/0
-   84.17 -   89.17 pin_arm_b lp 2/2
-   84.91 -   87.91 pin_arm_a swage 0/0
-   89.91 -   94.91 pin_arm_b lp 2/3
-   94.25 -   99.25 pin_arm_a lp 1/0
-   99.25 -  104.25 pin_arm_b lp 1/2
-   99.98 -  104.98 pin_arm_a lp 2/1
-  104.25 -  109.25 pin_arm_c lp 1/3
-  104.98 -  107.98 pin_arm_a swage 2/1
-  104.98 -  107.98 pin_arm_b swage 2/0
-  108.67 -  111.67 pin_arm_b swage 2/2
-  109.25 -  114.25 pin_arm_a lp 1/1
-  112.37 -  115.37 pin_arm_b swage 2/3
-  114.25 -  117.25 pin_arm_c swage 1/3
-  114.98 -  117.98 pin_arm_a swage 1/0
-  116.06 -  119.06 pin_arm_b swage 1/2
-  117.94 -  120.94 pin_arm_c swage 1/1

## Stage 2, free: 46.62 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    0.37 -    5.37 pin_arm_a lp 3/0
-    0.37 -    5.37 pin_arm_b lp 5/0
-    6.11 -   11.11 pin_arm_a lp 3/2
-    6.11 -   11.11 pin_arm_b lp 5/2
-   11.11 -   16.11 pin_arm_c lp 5/3
-   11.84 -   16.84 pin_arm_a lp 4/0
-   16.11 -   21.11 pin_arm_b lp 5/1
-   17.58 -   22.58 pin_arm_a lp 3/3
-   21.84 -   26.84 pin_arm_b lp 4/2
-   23.31 -   28.31 pin_arm_a lp 3/1
-   26.84 -   31.84 pin_arm_c lp 4/3
-   27.58 -   30.58 pin_arm_b swage 5/0
-   28.31 -   31.31 pin_arm_a swage 3/1
-   31.84 -   34.84 pin_arm_b swage 5/3
-   32.05 -   35.05 pin_arm_a swage 3/2
-   32.53 -   37.53 pin_arm_c lp 4/1
-   35.54 -   38.54 pin_arm_b swage 5/1
-   35.78 -   38.78 pin_arm_a swage 3/0
-   38.22 -   41.22 pin_arm_c swage 4/3
-   39.23 -   42.23 pin_arm_b swage 4/2
-   39.52 -   42.52 pin_arm_a swage 3/3
-   41.91 -   44.91 pin_arm_c swage 4/1
-   42.92 -   45.92 pin_arm_b swage 5/2
-   43.25 -   46.25 pin_arm_a swage 4/0

## Stage 2, as set: 93.99 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   15.22 -   20.22 pin_arm_a lp 3/0
-   20.95 -   25.95 pin_arm_a lp 3/2
-   26.69 -   31.69 pin_arm_a lp 3/3
-   32.42 -   37.42 pin_arm_a lp 3/1
-   37.42 -   40.42 pin_arm_a swage 3/1
-   41.16 -   44.16 pin_arm_a swage 3/2
-   44.89 -   47.89 pin_arm_a swage 3/0
-   48.63 -   53.63 pin_arm_a lp 5/0
-   53.63 -   58.63 pin_arm_b lp 5/2
-   54.36 -   57.36 pin_arm_a swage 3/3
-   58.63 -   63.63 pin_arm_c lp 5/3
-   63.63 -   68.63 pin_arm_b lp 5/1
-   66.98 -   71.98 pin_arm_a lp 4/0
-   68.63 -   71.63 pin_arm_c swage 5/3
-   71.98 -   76.98 pin_arm_b lp 4/2
-   72.72 -   75.72 pin_arm_a swage 5/1
-   76.98 -   81.98 pin_arm_a lp 4/3
-   81.98 -   86.98 pin_arm_c lp 4/1
-   82.72 -   85.72 pin_arm_a swage 5/0
-   83.18 -   86.18 pin_arm_b swage 5/2
-   86.98 -   89.98 pin_arm_a swage 4/0
-   86.98 -   89.98 pin_arm_b swage 4/2
-   86.98 -   89.98 pin_arm_c swage 4/1
-   90.67 -   93.67 pin_arm_c swage 4/3

## Stage 3, free: 41.24 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    0.37 -    5.37 pin_arm_a lp 6/0
-    0.37 -    5.37 pin_arm_b lp 7/0
-    6.11 -   11.11 pin_arm_a lp 6/2
-    6.11 -   11.11 pin_arm_b lp 7/2
-   11.11 -   16.11 pin_arm_c lp 7/3
-   11.84 -   16.84 pin_arm_a lp 6/3
-   11.84 -   16.84 pin_arm_b lp 8/0
-   16.84 -   21.84 pin_arm_c lp 6/1
-   17.58 -   22.58 pin_arm_b lp 8/2
-   17.58 -   22.58 pin_arm_a lp 7/1
-   21.84 -   24.84 pin_arm_c swage 6/1
-   22.58 -   25.58 pin_arm_a swage 7/1
-   23.31 -   28.31 pin_arm_b lp 8/3
-   25.53 -   28.53 pin_arm_c swage 7/3
-   26.32 -   29.32 pin_arm_a swage 6/0
-   29.05 -   32.05 pin_arm_b swage 7/2
-   29.22 -   34.22 pin_arm_c lp 8/1
-   30.05 -   33.05 pin_arm_a swage 6/2
-   33.79 -   36.79 pin_arm_a swage 7/0
-   34.22 -   37.22 pin_arm_b swage 8/0
-   34.22 -   37.22 pin_arm_c swage 8/1
-   37.52 -   40.52 pin_arm_a swage 6/3
-   37.91 -   40.91 pin_arm_c swage 8/3
-   37.92 -   40.92 pin_arm_b swage 8/2

## Stage 3, as set: 80.89 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   15.81 -   20.81 pin_arm_a lp 6/0
-   20.81 -   25.81 pin_arm_b lp 6/2
-   25.81 -   30.81 pin_arm_c lp 6/3
-   30.81 -   35.81 pin_arm_a lp 6/1
-   33.90 -   38.90 pin_arm_b lp 7/0
-   35.81 -   38.81 pin_arm_c swage 6/1
-   36.54 -   39.54 pin_arm_a swage 6/2
-   39.50 -   42.50 pin_arm_c swage 6/3
-   39.64 -   44.64 pin_arm_b lp 7/2
-   40.28 -   43.28 pin_arm_a swage 6/0
-   44.64 -   49.64 pin_arm_c lp 7/3
-   49.64 -   54.64 pin_arm_a lp 7/1
-   52.45 -   57.45 pin_arm_b lp 8/0
-   54.64 -   57.64 pin_arm_a swage 7/1
-   54.64 -   57.64 pin_arm_c swage 7/3
-   58.19 -   63.19 pin_arm_b lp 8/2
-   63.19 -   68.19 pin_arm_c lp 8/3
-   63.92 -   66.92 pin_arm_b swage 7/2
-   67.61 -   70.61 pin_arm_b swage 7/0
-   68.88 -   73.88 pin_arm_c lp 8/1
-   73.88 -   76.88 pin_arm_b swage 8/0
-   73.88 -   76.88 pin_arm_c swage 8/1
-   77.56 -   80.56 pin_arm_c swage 8/3
-   77.57 -   80.57 pin_arm_b swage 8/2
