# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); pin_arm_c swages only (234); moves as 234

Legs (the plan's, least): pin_arm_a lp approach 0.374, pin_arm_a lp retreat 0.361, pin_arm_a swage approach 0.374, pin_arm_a swage retreat 0.361, pin_arm_b lp approach 0.374, pin_arm_b lp retreat 0.361, pin_arm_b swage approach 0.374, pin_arm_b swage retreat 0.320, pin_arm_c lp approach 0.374, pin_arm_c lp retreat 0.315, pin_arm_c swage approach 0.374, pin_arm_c swage retreat 0.315

Solver: CP-SAT, 2 workers, interleaved, deterministic limit 60 per solve.

| stage | modules (slot) | module sets end (plan, from the stage's opening) | free | as set | process: most one arm must do | process: total / 3 | solves (free; as set) | pin_arm_c's poses from another stage | holes pin_arm_c has no pose at |
|---|---|---|---:|---:|---:|---:|---|---|---|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 71.23 (proven) | 127.20 (proven) | 50.00 (pin_arm_a) | 32.00 | 7; 1 | 1/1 from module 6; 2/3 from module 7 | 0/0, 0/1, 0/2, 0/3, 1/0, 1/2, 2/0, 2/1, 2/2 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 72.09 (proven) | 99.87 (proven) | 50.00 (pin_arm_a) | 32.00 | 13; 1 | 4/1 from module 6; 5/3 from module 7 | 3/0, 3/1, 3/2, 3/3, 4/0, 4/2, 5/0, 5/1, 5/2 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 43.51 (proven) | 69.16 (proven) | 18.00 (pin_arm_a) | 21.33 | 1; 1 | - | 6/0, 6/2, 7/0, 7/1, 7/2 |

Sum over the stages: free 186.83 (floor 186.83), as set 296.23 (floor 296.23); process bound 121.33 s (each stage's larger figure).

## Stage 1, free: 71.23 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    2.16 -    7.16 pin_arm_a lp 0/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    8.82 -   13.82 pin_arm_a lp 0/2
-   12.59 -   17.59 pin_arm_b lp 2/2
-   15.31 -   20.31 pin_arm_a lp 1/0
-   20.31 -   25.31 pin_arm_b lp 1/2
-   21.81 -   26.81 pin_arm_a lp 0/3
-   27.67 -   32.67 pin_arm_b lp 2/3
-   28.63 -   33.63 pin_arm_a lp 0/1
-   33.63 -   36.63 pin_arm_a swage 0/1
-   34.87 -   39.87 pin_arm_b lp 2/1
-   38.17 -   41.17 pin_arm_a swage 0/2
-   39.87 -   42.87 pin_arm_b swage 2/1
-   42.84 -   45.84 pin_arm_a swage 0/0
-   44.75 -   47.75 pin_arm_b swage 2/0
-   48.05 -   53.05 pin_arm_a lp 1/3
-   49.49 -   52.49 pin_arm_b swage 2/3
-   55.18 -   60.18 pin_arm_a lp 1/1
-   60.18 -   63.18 pin_arm_b swage 1/2
-   60.18 -   63.18 pin_arm_c swage 1/3
-   61.65 -   64.65 pin_arm_a swage 0/3
-   65.59 -   68.59 pin_arm_c swage 1/1
-   65.86 -   68.86 pin_arm_b swage 2/2
-   66.16 -   69.16 pin_arm_a swage 1/0

## Stage 1, as set: 127.20 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   45.76 -   50.76 pin_arm_a lp 0/0
-   52.43 -   57.43 pin_arm_a lp 0/2
-   59.11 -   64.11 pin_arm_a lp 0/3
-   65.92 -   70.92 pin_arm_a lp 0/1
-   72.47 -   75.47 pin_arm_a swage 0/2
-   76.35 -   81.35 pin_arm_b lp 2/0
-   77.01 -   80.01 pin_arm_a swage 0/1
-   81.83 -   84.83 pin_arm_a swage 0/3
-   83.80 -   88.80 pin_arm_b lp 2/2
-   86.39 -   89.39 pin_arm_a swage 0/0
-   91.04 -   96.04 pin_arm_b lp 2/3
-   93.59 -   98.59 pin_arm_a lp 1/0
-   98.59 -  103.59 pin_arm_b lp 1/2
-  103.59 -  108.59 pin_arm_a lp 1/3
-  105.87 -  110.87 pin_arm_b lp 2/1
-  110.72 -  115.72 pin_arm_a lp 1/1
-  110.87 -  113.87 pin_arm_b swage 2/1
-  110.87 -  113.87 pin_arm_c swage 2/3
-  116.11 -  119.11 pin_arm_b swage 1/2
-  116.34 -  119.34 pin_arm_c swage 1/3
-  117.32 -  120.32 pin_arm_a swage 2/0
-  121.75 -  124.75 pin_arm_c swage 1/1
-  121.78 -  124.78 pin_arm_b swage 2/2
-  122.13 -  125.13 pin_arm_a swage 1/0

## Stage 2, free: 72.09 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    2.31 -    7.31 pin_arm_b lp 5/0
-    2.42 -    7.42 pin_arm_a lp 3/0
-   10.01 -   15.01 pin_arm_a lp 3/2
-   16.22 -   21.22 pin_arm_a lp 4/0
-   21.22 -   26.22 pin_arm_b lp 4/2
-   23.26 -   28.26 pin_arm_a lp 3/3
-   28.27 -   33.27 pin_arm_b lp 5/2
-   29.80 -   34.80 pin_arm_a lp 3/1
-   34.80 -   37.80 pin_arm_a swage 3/1
-   35.25 -   40.25 pin_arm_b lp 5/3
-   39.93 -   42.93 pin_arm_a swage 3/0
-   42.09 -   47.09 pin_arm_b lp 5/1
-   44.65 -   49.65 pin_arm_a lp 4/3
-   47.09 -   50.09 pin_arm_c swage 5/3
-   49.37 -   52.37 pin_arm_b swage 5/2
-   52.02 -   55.02 pin_arm_a swage 3/3
-   55.06 -   58.06 pin_arm_b swage 5/1
-   56.52 -   61.52 pin_arm_a lp 4/1
-   61.52 -   64.52 pin_arm_c swage 4/3
-   61.73 -   64.73 pin_arm_b swage 4/2
-   63.45 -   66.45 pin_arm_a swage 4/0
-   66.44 -   69.44 pin_arm_b swage 5/0
-   67.14 -   70.14 pin_arm_c swage 4/1
-   67.66 -   70.66 pin_arm_a swage 3/2

## Stage 2, as set: 99.87 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   15.22 -   20.22 pin_arm_a lp 3/0
-   22.80 -   27.80 pin_arm_a lp 3/2
-   29.84 -   34.84 pin_arm_a lp 3/3
-   36.39 -   41.39 pin_arm_a lp 3/1
-   41.39 -   44.39 pin_arm_a swage 3/1
-   46.61 -   51.61 pin_arm_a lp 5/0
-   51.61 -   56.61 pin_arm_b lp 5/2
-   53.43 -   56.43 pin_arm_a swage 3/0
-   58.60 -   63.60 pin_arm_b lp 5/3
-   58.65 -   61.65 pin_arm_a swage 3/3
-   63.69 -   66.69 pin_arm_a swage 3/2
-   65.44 -   70.44 pin_arm_b lp 5/1
-   67.90 -   72.90 pin_arm_a lp 4/0
-   70.44 -   73.44 pin_arm_c swage 5/3
-   72.90 -   77.90 pin_arm_b lp 4/2
-   77.90 -   82.90 pin_arm_a lp 4/3
-   79.64 -   82.64 pin_arm_b swage 5/0
-   84.38 -   87.38 pin_arm_b swage 5/2
-   85.34 -   90.34 pin_arm_a lp 4/1
-   89.62 -   92.62 pin_arm_b swage 5/1
-   90.34 -   93.34 pin_arm_a swage 4/1
-   91.73 -   94.73 pin_arm_c swage 4/3
-   94.61 -   97.61 pin_arm_b swage 4/2
-   95.27 -   98.27 pin_arm_a swage 4/0

## Stage 3, free: 43.51 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    1.45 -    6.45 pin_arm_a lp 6/0
-    2.24 -    7.24 pin_arm_b lp 7/0
-    8.82 -   13.82 pin_arm_a lp 6/2
-    9.54 -   14.54 pin_arm_b lp 7/2
-   15.86 -   20.86 pin_arm_a lp 6/3
-   16.60 -   21.60 pin_arm_b lp 7/3
-   23.31 -   28.31 pin_arm_b lp 7/1
-   23.31 -   28.31 pin_arm_a lp 6/1
-   28.31 -   31.31 pin_arm_b swage 7/1
-   28.31 -   31.31 pin_arm_a swage 6/1
-   28.31 -   31.31 pin_arm_c swage 6/3
-   33.08 -   36.08 pin_arm_b swage 7/2
-   33.62 -   36.62 pin_arm_a swage 7/0
-   33.78 -   36.78 pin_arm_c swage 7/3
-   38.25 -   41.25 pin_arm_b swage 6/2
-   39.07 -   42.07 pin_arm_a swage 6/0

## Stage 3, as set: 69.16 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   16.51 -   21.51 pin_arm_a lp 6/0
-   21.51 -   26.51 pin_arm_b lp 6/2
-   26.51 -   31.51 pin_arm_a lp 6/3
-   34.90 -   39.90 pin_arm_a lp 7/0
-   39.90 -   44.90 pin_arm_b lp 7/2
-   42.03 -   47.03 pin_arm_a lp 6/1
-   46.96 -   51.96 pin_arm_b lp 7/3
-   47.03 -   50.03 pin_arm_c swage 6/1
-   49.07 -   52.07 pin_arm_a swage 6/2
-   52.44 -   55.44 pin_arm_c swage 6/3
-   53.66 -   58.66 pin_arm_b lp 7/1
-   54.44 -   57.44 pin_arm_a swage 6/0
-   58.66 -   61.66 pin_arm_b swage 7/1
-   58.66 -   61.66 pin_arm_c swage 7/3
-   59.89 -   62.89 pin_arm_a swage 7/0
-   63.43 -   66.43 pin_arm_b swage 7/2
