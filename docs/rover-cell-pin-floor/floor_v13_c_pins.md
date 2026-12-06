# rover_cell_v13, bay 0: the pin side's floor per stage (s); pin_arm_c locates, pins and swages (R1); moves as 234

Legs (the plan's, least; pin_arm_c lp = its swage legs): pin_arm_a lp approach 0.374, pin_arm_a lp retreat 0.361, pin_arm_a swage approach 0.374, pin_arm_a swage retreat 0.361, pin_arm_b lp approach 0.374, pin_arm_b lp retreat 0.361, pin_arm_b swage approach 0.374, pin_arm_b swage retreat 0.320, pin_arm_c lp approach 0.374, pin_arm_c lp retreat 0.315, pin_arm_c swage approach 0.374, pin_arm_c swage retreat 0.315

Solver: CP-SAT, 2 workers, interleaved, deterministic limit 60 per solve.

| stage | modules (slot) | module sets end (plan, from the stage's opening) | free | as set | process: most one arm must do | process: total / 3 | solves (free; as set) | pin_arm_c's poses from another stage | holes pin_arm_c has no pose at |
|---|---|---|---:|---:|---:|---:|---|---|---|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 56.87 (proven) | 124.75 (proven) | 40.00 (pin_arm_a) | 32.00 | 1; 1 | 1/1 from module 6; 2/3 from module 7 | 0/0, 0/1, 0/2, 0/3, 1/0, 1/2, 2/0, 2/1, 2/2 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 58.79 (proven) | 96.34 (proven) | 40.00 (pin_arm_a) | 32.00 | 1; 1 | 4/1 from module 6; 5/3 from module 7 | 3/0, 3/1, 3/2, 3/3, 4/0, 4/2, 5/0, 5/1, 5/2 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 52.72 (proven) | 88.50 (proven) | 24.00 (pin_arm_b) | 32.00 | 33; 1 | - | 6/0, 6/2, 7/0, 7/1, 7/2, 8/0, 8/2 |

Sum over the stages: free 168.37 (floor 168.37), as set 309.60 (floor 309.60); process bound 112.00 s (each stage's larger figure).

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
-   27.61 -   32.62 pin_arm_b lp 2/1
-   28.63 -   33.63 pin_arm_a lp 0/1
-   32.71 -   37.71 pin_arm_c lp 1/1
-   33.63 -   36.63 pin_arm_a swage 0/1
-   34.35 -   37.35 pin_arm_b swage 2/1
-   37.71 -   40.71 pin_arm_c swage 1/1
-   38.17 -   41.17 pin_arm_a swage 0/2
-   39.34 -   42.34 pin_arm_b swage 2/0
-   42.65 -   45.65 pin_arm_a swage 1/0
-   43.85 -   46.85 pin_arm_c swage 2/3
-   44.61 -   47.61 pin_arm_b swage 1/2
-   47.16 -   50.16 pin_arm_a swage 0/3
-   49.32 -   52.32 pin_arm_c swage 1/3
-   51.72 -   54.72 pin_arm_a swage 0/0
-   52.01 -   55.01 pin_arm_b swage 2/2

## Stage 1, as set: 124.75 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   45.76 -   50.76 pin_arm_a lp 0/0
-   52.43 -   57.43 pin_arm_a lp 0/2
-   59.11 -   64.11 pin_arm_a lp 0/3
-   65.92 -   70.92 pin_arm_a lp 0/1
-   70.92 -   73.92 pin_arm_a swage 0/1
-   77.01 -   82.01 pin_arm_a lp 2/0
-   82.01 -   87.01 pin_arm_b lp 2/2
-   83.77 -   86.77 pin_arm_a swage 0/0
-   87.01 -   92.01 pin_arm_c lp 2/3
-   88.44 -   91.44 pin_arm_a swage 0/2
-   92.01 -   97.01 pin_arm_b lp 2/1
-   94.25 -   99.25 pin_arm_a lp 1/0
-   97.01 -  100.01 pin_arm_c swage 2/3
-   99.32 -  104.32 pin_arm_b lp 1/2
-  100.75 -  103.75 pin_arm_a swage 0/3
-  104.32 -  109.32 pin_arm_c lp 1/3
-  105.41 -  108.41 pin_arm_a swage 2/0
-  106.63 -  109.63 pin_arm_b swage 2/1
-  110.01 -  115.01 pin_arm_a lp 1/1
-  112.37 -  115.37 pin_arm_b swage 2/2
-  115.01 -  118.01 pin_arm_a swage 1/1
-  115.01 -  118.01 pin_arm_c swage 1/3
-  118.05 -  121.05 pin_arm_b swage 1/2
-  119.68 -  122.68 pin_arm_a swage 1/0

## Stage 2, free: 58.79 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    2.24 -    7.24 pin_arm_b lp 5/0
-    2.42 -    7.42 pin_arm_a lp 3/0
-    9.62 -   14.62 pin_arm_b lp 5/2
-   10.01 -   15.01 pin_arm_a lp 4/0
-   16.22 -   21.22 pin_arm_a lp 3/2
-   17.07 -   22.07 pin_arm_b lp 4/2
-   22.07 -   27.07 pin_arm_c lp 4/3
-   23.26 -   28.26 pin_arm_a lp 3/3
-   23.91 -   28.91 pin_arm_b lp 5/3
-   29.47 -   34.47 pin_arm_c lp 4/1
-   29.80 -   34.80 pin_arm_a lp 3/1
-   32.04 -   37.04 pin_arm_b lp 5/1
-   34.47 -   37.47 pin_arm_c swage 4/1
-   34.80 -   37.80 pin_arm_a swage 3/1
-   39.18 -   42.18 pin_arm_b swage 5/1
-   39.35 -   42.35 pin_arm_a swage 3/3
-   44.17 -   47.17 pin_arm_b swage 5/0
-   44.56 -   47.56 pin_arm_a swage 3/0
-   45.00 -   48.00 pin_arm_c swage 4/3
-   48.78 -   51.78 pin_arm_b swage 4/2
-   50.15 -   53.15 pin_arm_a swage 4/0
-   50.47 -   53.47 pin_arm_c swage 5/3
-   54.19 -   57.19 pin_arm_b swage 5/2
-   54.35 -   57.35 pin_arm_a swage 3/2

## Stage 2, as set: 96.34 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   15.22 -   20.22 pin_arm_a lp 3/0
-   22.80 -   27.80 pin_arm_a lp 3/2
-   29.84 -   34.84 pin_arm_a lp 3/3
-   36.39 -   41.39 pin_arm_a lp 3/1
-   41.39 -   44.39 pin_arm_a swage 3/1
-   46.50 -   51.50 pin_arm_a lp 5/0
-   51.50 -   56.50 pin_arm_b lp 5/2
-   53.32 -   56.32 pin_arm_a swage 3/0
-   56.50 -   61.50 pin_arm_c lp 5/3
-   58.54 -   61.54 pin_arm_a swage 3/3
-   61.50 -   66.50 pin_arm_b lp 5/1
-   66.50 -   69.50 pin_arm_b swage 5/1
-   66.50 -   69.50 pin_arm_c swage 5/3
-   66.98 -   71.98 pin_arm_a lp 4/0
-   71.98 -   76.98 pin_arm_b lp 4/2
-   73.19 -   76.19 pin_arm_a swage 3/2
-   76.98 -   81.98 pin_arm_c lp 4/3
-   78.63 -   81.63 pin_arm_b swage 5/0
-   81.98 -   86.98 pin_arm_a lp 4/1
-   83.97 -   86.97 pin_arm_b swage 5/2
-   86.98 -   89.98 pin_arm_a swage 4/1
-   86.98 -   89.98 pin_arm_c swage 4/3
-   89.38 -   92.38 pin_arm_b swage 4/2
-   91.91 -   94.91 pin_arm_a swage 4/0

## Stage 3, free: 52.72 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    1.45 -    6.45 pin_arm_a lp 6/0
-    2.80 -    7.80 pin_arm_b lp 8/0
-    8.90 -   13.90 pin_arm_a lp 7/0
-    9.86 -   14.86 pin_arm_b lp 8/2
-   14.86 -   19.86 pin_arm_c lp 8/3
-   15.14 -   20.14 pin_arm_a lp 6/2
-   16.89 -   21.89 pin_arm_b lp 7/2
-   22.18 -   27.18 pin_arm_a lp 6/3
-   22.40 -   27.40 pin_arm_c lp 7/3
-   23.66 -   28.66 pin_arm_b lp 8/1
-   28.66 -   33.66 pin_arm_a lp 7/1
-   28.66 -   31.66 pin_arm_b swage 8/1
-   30.54 -   35.54 pin_arm_c lp 6/1
-   33.43 -   36.43 pin_arm_b swage 8/0
-   33.66 -   36.66 pin_arm_a swage 7/1
-   35.54 -   38.54 pin_arm_c swage 6/1
-   37.66 -   40.66 pin_arm_b swage 7/2
-   38.59 -   41.59 pin_arm_a swage 6/2
-   41.68 -   44.68 pin_arm_c swage 7/3
-   42.66 -   45.66 pin_arm_b swage 8/2
-   42.83 -   45.83 pin_arm_a swage 7/0
-   47.15 -   50.15 pin_arm_c swage 6/3
-   47.43 -   50.43 pin_arm_b swage 8/3
-   48.28 -   51.28 pin_arm_a swage 6/0

## Stage 3, as set: 88.50 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   15.81 -   20.81 pin_arm_a lp 6/0
-   20.81 -   25.81 pin_arm_b lp 6/2
-   25.81 -   30.81 pin_arm_a lp 6/3
-   33.90 -   38.90 pin_arm_a lp 7/0
-   35.30 -   40.30 pin_arm_c lp 6/1
-   41.20 -   46.20 pin_arm_b lp 7/2
-   42.70 -   45.70 pin_arm_a swage 6/1
-   42.70 -   45.70 pin_arm_c swage 6/3
-   47.73 -   50.73 pin_arm_a swage 6/0
-   48.17 -   53.17 pin_arm_c lp 7/3
-   52.45 -   57.45 pin_arm_b lp 8/0
-   53.45 -   58.45 pin_arm_a lp 7/1
-   58.45 -   61.45 pin_arm_a swage 7/1
-   58.45 -   61.45 pin_arm_c swage 7/3
-   59.51 -   64.51 pin_arm_b lp 8/2
-   63.42 -   66.42 pin_arm_a swage 6/2
-   66.12 -   71.12 pin_arm_c lp 8/3
-   66.55 -   69.55 pin_arm_b swage 7/2
-   67.66 -   70.66 pin_arm_a swage 7/0
-   71.28 -   76.28 pin_arm_b lp 8/1
-   76.28 -   79.28 pin_arm_c swage 8/3
-   78.09 -   81.09 pin_arm_b swage 8/0
-   81.68 -   84.68 pin_arm_c swage 8/1
-   83.11 -   86.11 pin_arm_b swage 8/2
