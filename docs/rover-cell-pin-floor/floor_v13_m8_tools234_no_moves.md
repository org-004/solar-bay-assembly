# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); pin_arm_c swages only (234); every pin-arm move 0 s (R2)

Legs (the plan's, least): pin_arm_a lp approach 0.374, pin_arm_a lp retreat 0.361, pin_arm_a swage approach 0.374, pin_arm_a swage retreat 0.361, pin_arm_b lp approach 0.374, pin_arm_b lp retreat 0.361, pin_arm_b swage approach 0.374, pin_arm_b swage retreat 0.320, pin_arm_c lp approach 0.374, pin_arm_c lp retreat 0.315, pin_arm_c swage approach 0.374, pin_arm_c swage retreat 0.315

Solver: CP-SAT, 2 workers, interleaved, deterministic limit 60 per solve.

| stage | modules (slot) | module sets end (plan, from the stage's opening) | free | as set | process: most one arm must do | process: total / 3 | solves (free; as set) | pin_arm_c's poses from another stage | holes pin_arm_c has no pose at |
|---|---|---|---:|---:|---:|---:|---|---|---|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 58.09 (proven) | 121.33 (proven) | 50.00 (pin_arm_a) | 32.00 | 1; 1 | 1/1 from module 6; 2/3 from module 7 | 0/0, 0/1, 0/2, 0/3, 1/0, 1/2, 2/0, 2/1, 2/2 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 58.09 (proven) | 94.83 (proven) | 50.00 (pin_arm_a) | 32.00 | 1; 1 | 4/1 from module 6; 5/3 from module 7 | 3/0, 3/1, 3/2, 3/3, 4/0, 4/2, 5/0, 5/1, 5/2 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 33.29 (proven) | 62.65 (proven) | 18.00 (pin_arm_a) | 21.33 | 1; 1 | - | 6/0, 6/2, 7/0, 7/1, 7/2 |

Sum over the stages: free 149.46 (floor 149.46), as set 278.81 (floor 278.81); process bound 121.33 s (each stage's larger figure).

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

## Stage 1, as set: 121.33 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   45.76 -   50.76 pin_arm_a lp 0/0
-   51.50 -   56.50 pin_arm_a lp 0/2
-   57.23 -   62.23 pin_arm_a lp 0/3
-   62.97 -   67.97 pin_arm_a lp 0/1
-   67.97 -   70.97 pin_arm_a swage 0/1
-   71.70 -   74.70 pin_arm_a swage 0/0
-   76.35 -   81.35 pin_arm_a lp 2/0
-   81.35 -   86.35 pin_arm_b lp 2/2
-   82.09 -   85.09 pin_arm_a swage 0/3
-   85.82 -   88.82 pin_arm_a swage 0/2
-   87.09 -   92.09 pin_arm_b lp 2/3
-   92.82 -   97.82 pin_arm_b lp 2/1
-   93.59 -   98.59 pin_arm_a lp 1/0
-   97.82 -  100.82 pin_arm_c swage 2/3
-   98.59 -  103.59 pin_arm_b lp 1/2
-   99.33 -  102.33 pin_arm_a swage 2/1
-  103.59 -  108.59 pin_arm_a lp 1/3
-  104.33 -  107.33 pin_arm_b swage 2/0
-  108.02 -  111.02 pin_arm_b swage 2/2
-  109.33 -  114.33 pin_arm_a lp 1/1
-  114.33 -  117.33 pin_arm_b swage 1/2
-  114.33 -  117.33 pin_arm_c swage 1/3
-  115.06 -  118.06 pin_arm_a swage 1/0
-  118.02 -  121.02 pin_arm_c swage 1/1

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

## Stage 2, as set: 94.83 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   15.22 -   20.22 pin_arm_a lp 3/0
-   20.95 -   25.95 pin_arm_a lp 3/2
-   26.69 -   31.69 pin_arm_a lp 3/3
-   32.42 -   37.42 pin_arm_a lp 3/1
-   37.42 -   40.42 pin_arm_a swage 3/1
-   41.16 -   44.16 pin_arm_a swage 3/3
-   44.89 -   47.89 pin_arm_a swage 3/2
-   46.61 -   51.61 pin_arm_b lp 5/0
-   48.63 -   51.63 pin_arm_a swage 3/0
-   52.35 -   57.35 pin_arm_b lp 5/2
-   58.08 -   63.08 pin_arm_b lp 5/3
-   63.82 -   68.82 pin_arm_b lp 5/1
-   67.09 -   72.09 pin_arm_a lp 4/0
-   72.09 -   77.09 pin_arm_b lp 4/2
-   72.83 -   75.83 pin_arm_a swage 5/0
-   77.09 -   82.09 pin_arm_a lp 4/3
-   77.83 -   80.83 pin_arm_b swage 5/3
-   81.52 -   84.52 pin_arm_b swage 5/1
-   82.83 -   87.83 pin_arm_a lp 4/1
-   85.41 -   88.41 pin_arm_b swage 5/2
-   87.83 -   90.83 pin_arm_c swage 4/3
-   88.56 -   91.56 pin_arm_a swage 4/0
-   89.11 -   92.11 pin_arm_b swage 4/2
-   91.52 -   94.52 pin_arm_c swage 4/1

## Stage 3, free: 33.29 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    0.37 -    5.37 pin_arm_a lp 6/0
-    0.37 -    5.37 pin_arm_b lp 7/0
-    6.11 -   11.11 pin_arm_a lp 6/2
-    6.11 -   11.11 pin_arm_b lp 7/2
-   11.84 -   16.84 pin_arm_a lp 6/3
-   11.84 -   16.84 pin_arm_b lp 7/3
-   17.58 -   22.58 pin_arm_a lp 6/1
-   17.58 -   22.58 pin_arm_b lp 7/1
-   22.58 -   25.58 pin_arm_b swage 7/1
-   22.58 -   25.58 pin_arm_c swage 7/3
-   23.31 -   26.31 pin_arm_a swage 6/2
-   26.27 -   29.27 pin_arm_c swage 6/1
-   26.27 -   29.27 pin_arm_b swage 7/2
-   27.05 -   30.05 pin_arm_a swage 6/0
-   29.96 -   32.96 pin_arm_c swage 6/3
-   29.97 -   32.97 pin_arm_b swage 7/0

## Stage 3, as set: 62.65 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   16.51 -   21.51 pin_arm_a lp 6/0
-   21.51 -   26.51 pin_arm_b lp 6/2
-   26.51 -   31.51 pin_arm_a lp 6/3
-   34.90 -   39.90 pin_arm_a lp 7/0
-   39.90 -   44.90 pin_arm_b lp 7/2
-   40.64 -   45.64 pin_arm_a lp 6/1
-   45.64 -   48.64 pin_arm_c swage 6/3
-   45.64 -   50.64 pin_arm_b lp 7/3
-   46.37 -   49.37 pin_arm_a swage 6/0
-   49.33 -   52.33 pin_arm_c swage 6/1
-   50.64 -   55.64 pin_arm_a lp 7/1
-   51.37 -   54.37 pin_arm_b swage 6/2
-   55.64 -   58.64 pin_arm_b swage 7/2
-   55.64 -   58.64 pin_arm_c swage 7/3
-   56.37 -   59.37 pin_arm_a swage 7/0
-   59.33 -   62.33 pin_arm_b swage 7/1
