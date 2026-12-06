# rover_cell_v13, bay 0: the pin side's floor per stage (s); pin_arm_c swages only (234); every pin-arm move 0 s (R2)

Legs (the plan's, least): pin_arm_a lp approach 0.374, pin_arm_a lp retreat 0.361, pin_arm_a swage approach 0.374, pin_arm_a swage retreat 0.361, pin_arm_b lp approach 0.374, pin_arm_b lp retreat 0.361, pin_arm_b swage approach 0.374, pin_arm_b swage retreat 0.320, pin_arm_c lp approach 0.374, pin_arm_c lp retreat 0.315, pin_arm_c swage approach 0.374, pin_arm_c swage retreat 0.315

Solver: CP-SAT, 2 workers, interleaved, deterministic limit 60 per solve.

| stage | modules (slot) | module sets end (plan, from the stage's opening) | free | as set | process: most one arm must do | process: total / 3 | solves (free; as set) | pin_arm_c's poses from another stage | holes pin_arm_c has no pose at |
|---|---|---|---:|---:|---:|---:|---|---|---|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 58.09 (proven) | 121.99 (proven) | 50.00 (pin_arm_a) | 32.00 | 1; 1 | 1/1 from module 6; 2/3 from module 7 | 0/0, 0/1, 0/2, 0/3, 1/0, 1/2, 2/0, 2/1, 2/2 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 58.09 (proven) | 94.72 (proven) | 50.00 (pin_arm_a) | 32.00 | 1; 1 | 4/1 from module 6; 5/3 from module 7 | 3/0, 3/1, 3/2, 3/3, 4/0, 4/2, 5/0, 5/1, 5/2 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 48.62 (proven) | 86.10 (proven) | 39.00 (pin_arm_b) | 32.00 | 1; 1 | - | 6/0, 6/2, 7/0, 7/1, 7/2, 8/0, 8/2 |

Sum over the stages: free 164.78 (floor 164.78), as set 302.81 (floor 302.81); process bound 139.00 s (each stage's larger figure).

## Stage 1, free: 58.09 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    0.37 -    5.37 pin_arm_a lp 0/0
-    0.38 -    5.38 pin_arm_b lp 2/0
-    6.11 -   11.11 pin_arm_a lp 0/2
-    6.11 -   11.11 pin_arm_b lp 2/2
-   11.84 -   16.84 pin_arm_a lp 0/3
-   11.85 -   16.84 pin_arm_b lp 2/3
-   17.58 -   22.58 pin_arm_a lp 1/0
-   18.31 -   23.31 pin_arm_b lp 2/1
-   23.31 -   28.31 pin_arm_a lp 0/1
-   24.05 -   29.05 pin_arm_b lp 1/2
-   28.31 -   31.31 pin_arm_a swage 0/1
-   29.78 -   32.78 pin_arm_b swage 2/1
-   32.05 -   35.05 pin_arm_a swage 0/3
-   33.48 -   36.48 pin_arm_b swage 2/2
-   35.78 -   40.78 pin_arm_a lp 1/3
-   37.17 -   40.17 pin_arm_b swage 2/0
-   41.52 -   46.52 pin_arm_a lp 1/1
-   46.52 -   49.52 pin_arm_b swage 1/2
-   46.52 -   49.52 pin_arm_c swage 1/1
-   47.25 -   50.25 pin_arm_a swage 0/2
-   50.21 -   53.21 pin_arm_c swage 2/3
-   50.99 -   53.99 pin_arm_a swage 1/0
-   53.90 -   56.90 pin_arm_c swage 1/3
-   54.72 -   57.72 pin_arm_a swage 0/0

## Stage 1, as set: 121.99 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   45.76 -   50.76 pin_arm_a lp 0/0
-   51.50 -   56.50 pin_arm_a lp 0/2
-   57.23 -   62.23 pin_arm_a lp 0/3
-   62.97 -   67.97 pin_arm_a lp 0/1
-   67.97 -   70.97 pin_arm_a swage 0/1
-   71.70 -   74.70 pin_arm_a swage 0/2
-   77.01 -   82.01 pin_arm_a lp 2/0
-   82.01 -   87.01 pin_arm_b lp 2/2
-   82.74 -   85.74 pin_arm_a swage 0/0
-   86.48 -   89.48 pin_arm_a swage 0/3
-   87.75 -   92.75 pin_arm_b lp 2/3
-   93.48 -   98.48 pin_arm_b lp 2/1
-   94.25 -   99.25 pin_arm_a lp 1/0
-   99.25 -  104.25 pin_arm_b lp 1/2
-  104.25 -  109.25 pin_arm_a lp 1/3
-  104.98 -  107.98 pin_arm_b swage 2/0
-  108.68 -  111.68 pin_arm_b swage 2/1
-  109.38 -  112.38 pin_arm_c swage 2/3
-  109.98 -  114.98 pin_arm_a lp 1/1
-  113.07 -  116.07 pin_arm_b swage 2/2
-  114.98 -  117.98 pin_arm_c swage 1/1
-  115.72 -  118.72 pin_arm_a swage 1/0
-  118.64 -  121.64 pin_arm_b swage 1/2
-  118.67 -  121.67 pin_arm_c swage 1/3

## Stage 2, free: 58.09 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    0.37 -    5.37 pin_arm_a lp 3/0
-    0.38 -    5.38 pin_arm_b lp 5/0
-    6.11 -   11.11 pin_arm_a lp 3/2
-    6.11 -   11.11 pin_arm_b lp 5/2
-   11.84 -   16.84 pin_arm_a lp 3/3
-   11.85 -   16.84 pin_arm_b lp 5/3
-   17.58 -   22.58 pin_arm_a lp 4/0
-   18.31 -   23.31 pin_arm_b lp 5/1
-   23.31 -   28.31 pin_arm_a lp 3/1
-   24.05 -   29.05 pin_arm_b lp 4/2
-   28.31 -   31.31 pin_arm_a swage 3/1
-   29.78 -   32.78 pin_arm_b swage 5/1
-   32.05 -   35.05 pin_arm_a swage 3/3
-   33.48 -   36.48 pin_arm_b swage 5/2
-   35.78 -   40.78 pin_arm_a lp 4/3
-   37.17 -   40.17 pin_arm_b swage 5/0
-   41.52 -   46.52 pin_arm_a lp 4/1
-   46.52 -   49.52 pin_arm_b swage 4/2
-   46.52 -   49.52 pin_arm_c swage 4/1
-   47.25 -   50.25 pin_arm_a swage 3/2
-   50.21 -   53.21 pin_arm_c swage 5/3
-   50.99 -   53.99 pin_arm_a swage 4/0
-   53.90 -   56.90 pin_arm_c swage 4/3
-   54.72 -   57.72 pin_arm_a swage 3/0

## Stage 2, as set: 94.72 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   15.22 -   20.22 pin_arm_a lp 3/0
-   20.95 -   25.95 pin_arm_a lp 3/2
-   26.69 -   31.69 pin_arm_a lp 3/3
-   32.42 -   37.42 pin_arm_a lp 3/1
-   38.16 -   41.16 pin_arm_a swage 3/3
-   41.89 -   44.89 pin_arm_a swage 3/0
-   45.63 -   48.63 pin_arm_a swage 3/1
-   49.36 -   54.36 pin_arm_a lp 5/0
-   54.36 -   59.36 pin_arm_b lp 5/2
-   55.10 -   58.10 pin_arm_a swage 3/2
-   60.10 -   65.10 pin_arm_b lp 5/3
-   65.83 -   70.83 pin_arm_b lp 5/1
-   66.98 -   71.98 pin_arm_a lp 4/0
-   71.98 -   76.98 pin_arm_b lp 4/2
-   76.98 -   81.98 pin_arm_a lp 4/3
-   77.72 -   80.72 pin_arm_b swage 5/2
-   81.41 -   84.41 pin_arm_b swage 5/1
-   81.41 -   84.41 pin_arm_c swage 5/3
-   82.72 -   87.72 pin_arm_a lp 4/1
-   85.11 -   88.11 pin_arm_b swage 5/0
-   87.72 -   90.72 pin_arm_c swage 4/1
-   88.45 -   91.45 pin_arm_a swage 4/0
-   88.80 -   91.80 pin_arm_b swage 4/2
-   91.41 -   94.41 pin_arm_c swage 4/3

## Stage 3, free: 48.62 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    0.37 -    5.37 pin_arm_a lp 7/0
-    0.37 -    5.37 pin_arm_b lp 8/0
-    6.11 -   11.11 pin_arm_a lp 6/0
-    6.11 -   11.11 pin_arm_b lp 8/2
-   11.84 -   16.84 pin_arm_a lp 6/2
-   11.84 -   16.84 pin_arm_b lp 7/2
-   17.58 -   22.58 pin_arm_a lp 6/3
-   17.58 -   22.58 pin_arm_b lp 8/3
-   23.31 -   28.31 pin_arm_a lp 6/1
-   23.31 -   28.31 pin_arm_b lp 8/1
-   28.31 -   31.31 pin_arm_c swage 6/3
-   29.05 -   32.05 pin_arm_a swage 6/0
-   29.05 -   34.05 pin_arm_b lp 7/3
-   32.00 -   35.00 pin_arm_c swage 6/1
-   32.78 -   35.78 pin_arm_a swage 6/2
-   34.78 -   37.78 pin_arm_b swage 8/0
-   35.69 -   38.69 pin_arm_c swage 8/1
-   36.52 -   41.52 pin_arm_a lp 7/1
-   38.48 -   41.48 pin_arm_b swage 8/2
-   41.52 -   44.52 pin_arm_a swage 7/1
-   41.52 -   44.52 pin_arm_c swage 7/3
-   42.17 -   45.17 pin_arm_b swage 7/2
-   45.21 -   48.21 pin_arm_c swage 8/3
-   45.25 -   48.25 pin_arm_a swage 7/0

## Stage 3, as set: 86.10 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   15.81 -   20.81 pin_arm_a lp 6/0
-   20.81 -   25.81 pin_arm_b lp 6/2
-   33.90 -   38.90 pin_arm_a lp 7/0
-   38.90 -   43.90 pin_arm_b lp 7/2
-   44.64 -   49.64 pin_arm_b lp 7/3
-   49.64 -   54.64 pin_arm_a lp 7/1
-   52.45 -   57.45 pin_arm_b lp 8/0
-   54.64 -   57.64 pin_arm_c swage 7/3
-   55.37 -   60.37 pin_arm_a lp 6/3
-   58.19 -   63.19 pin_arm_b lp 8/2
-   61.11 -   66.11 pin_arm_a lp 6/1
-   63.92 -   66.92 pin_arm_b swage 7/2
-   66.11 -   69.11 pin_arm_c swage 6/3
-   66.84 -   69.84 pin_arm_a swage 7/1
-   67.61 -   72.61 pin_arm_b lp 8/3
-   70.58 -   73.58 pin_arm_a swage 6/1
-   73.35 -   78.35 pin_arm_b lp 8/1
-   74.31 -   77.31 pin_arm_a swage 7/0
-   78.05 -   81.05 pin_arm_a swage 6/0
-   78.35 -   81.35 pin_arm_c swage 8/1
-   79.08 -   82.08 pin_arm_b swage 8/2
-   81.78 -   84.78 pin_arm_a swage 6/2
-   82.04 -   85.04 pin_arm_c swage 8/3
-   82.78 -   85.78 pin_arm_b swage 8/0
