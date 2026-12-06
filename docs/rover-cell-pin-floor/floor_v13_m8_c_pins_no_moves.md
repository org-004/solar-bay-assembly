# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s); pin_arm_c locates, pins and swages (R1); every pin-arm move 0 s (R2)

Legs (the plan's, least; pin_arm_c lp = its swage legs): pin_arm_a lp approach 0.374, pin_arm_a lp retreat 0.361, pin_arm_a swage approach 0.374, pin_arm_a swage retreat 0.361, pin_arm_b lp approach 0.374, pin_arm_b lp retreat 0.361, pin_arm_b swage approach 0.374, pin_arm_b swage retreat 0.320, pin_arm_c lp approach 0.374, pin_arm_c lp retreat 0.315, pin_arm_c swage approach 0.374, pin_arm_c swage retreat 0.315

Solver: CP-SAT, 2 workers, interleaved, deterministic limit 60 per solve.

| stage | modules (slot) | module sets end (plan, from the stage's opening) | free | as set | process: most one arm must do | process: total / 3 | solves (free; as set) | pin_arm_c's poses from another stage | holes pin_arm_c has no pose at |
|---|---|---|---:|---:|---:|---:|---|---|---|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 93.59, 2: 76.35 | 46.62 (proven) | 120.59 (proven) | 40.00 (pin_arm_a) | 32.00 | 1; 1 | 1/1 from module 6; 2/3 from module 7 | 0/0, 0/1, 0/2, 0/3, 1/0, 1/2, 2/0, 2/1, 2/2 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 67.09, 5: 46.61 | 46.62 (proven) | 94.10 (proven) | 40.00 (pin_arm_a) | 32.00 | 1; 1 | 4/1 from module 6; 5/3 from module 7 | 3/0, 3/1, 3/2, 3/3, 4/0, 4/2, 5/0, 5/1, 5/2 |
| 3 | 6 (1), 7 (2) | 6: 16.51, 7: 34.90 | 31.82 (proven) | 61.92 (proven) | 8.00 (pin_arm_a) | 21.33 | 1; 1 | - | 6/0, 6/2, 7/0, 7/1, 7/2 |

Sum over the stages: free 125.05 (floor 125.05), as set 276.61 (floor 276.61); process bound 101.33 s (each stage's larger figure).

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

## Stage 1, as set: 120.59 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   45.76 -   50.76 pin_arm_a lp 0/0
-   51.50 -   56.50 pin_arm_a lp 0/2
-   57.23 -   62.23 pin_arm_a lp 0/3
-   62.97 -   67.97 pin_arm_a lp 0/1
-   67.97 -   70.97 pin_arm_a swage 0/1
-   71.70 -   74.70 pin_arm_a swage 0/2
-   75.44 -   78.44 pin_arm_a swage 0/3
-   76.35 -   81.35 pin_arm_b lp 2/0
-   79.17 -   82.17 pin_arm_a swage 0/0
-   82.09 -   87.09 pin_arm_b lp 2/2
-   87.09 -   92.09 pin_arm_c lp 2/3
-   92.09 -   97.09 pin_arm_b lp 2/1
-   93.59 -   98.59 pin_arm_a lp 1/0
-   97.09 -  100.09 pin_arm_c swage 2/3
-   98.59 -  103.59 pin_arm_b lp 1/2
-   99.33 -  102.33 pin_arm_a swage 2/0
-  103.59 -  108.59 pin_arm_c lp 1/3
-  104.33 -  107.33 pin_arm_b swage 2/2
-  108.02 -  111.02 pin_arm_b swage 2/1
-  108.59 -  113.59 pin_arm_a lp 1/1
-  113.59 -  116.59 pin_arm_b swage 1/2
-  113.59 -  116.59 pin_arm_c swage 1/1
-  114.33 -  117.33 pin_arm_a swage 1/0
-  117.28 -  120.28 pin_arm_c swage 1/3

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

## Stage 2, as set: 94.10 s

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
-   67.09 -   72.09 pin_arm_a lp 4/0
-   68.63 -   71.63 pin_arm_c swage 5/3
-   72.09 -   77.09 pin_arm_b lp 4/2
-   72.83 -   75.83 pin_arm_a swage 5/1
-   77.09 -   82.09 pin_arm_a lp 4/3
-   82.09 -   87.09 pin_arm_c lp 4/1
-   82.83 -   85.83 pin_arm_a swage 5/0
-   83.29 -   86.29 pin_arm_b swage 5/2
-   87.09 -   90.09 pin_arm_a swage 4/0
-   87.09 -   90.09 pin_arm_b swage 4/2
-   87.09 -   90.09 pin_arm_c swage 4/1
-   90.78 -   93.78 pin_arm_c swage 4/3

## Stage 3, free: 31.82 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    0.37 -    5.37 pin_arm_a lp 6/0
-    0.37 -    5.37 pin_arm_b lp 7/0
-    6.11 -   11.11 pin_arm_a lp 6/2
-    6.11 -   11.11 pin_arm_b lp 7/2
-   11.11 -   16.11 pin_arm_c lp 7/3
-   11.84 -   16.84 pin_arm_a lp 6/3
-   16.11 -   21.11 pin_arm_b lp 7/1
-   17.58 -   22.58 pin_arm_a lp 6/1
-   21.11 -   24.11 pin_arm_b swage 7/1
-   21.11 -   24.11 pin_arm_c swage 7/3
-   23.31 -   26.31 pin_arm_a swage 6/0
-   24.80 -   27.80 pin_arm_c swage 6/3
-   24.80 -   27.80 pin_arm_b swage 6/2
-   27.05 -   30.05 pin_arm_a swage 7/0
-   28.49 -   31.49 pin_arm_c swage 6/1
-   28.50 -   31.50 pin_arm_b swage 7/2

## Stage 3, as set: 61.92 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   16.51 -   21.51 pin_arm_a lp 6/0
-   21.51 -   26.51 pin_arm_b lp 6/2
-   26.51 -   31.51 pin_arm_a lp 6/3
-   31.51 -   36.51 pin_arm_c lp 6/1
-   34.90 -   39.90 pin_arm_a lp 7/0
-   36.51 -   39.51 pin_arm_c swage 6/1
-   39.90 -   44.90 pin_arm_b lp 7/2
-   40.20 -   43.20 pin_arm_c swage 6/3
-   42.43 -   45.43 pin_arm_a swage 6/0
-   44.90 -   49.90 pin_arm_c lp 7/3
-   46.17 -   49.17 pin_arm_a swage 6/2
-   49.90 -   54.90 pin_arm_a lp 7/1
-   54.90 -   57.90 pin_arm_b swage 7/2
-   54.90 -   57.90 pin_arm_c swage 7/3
-   55.64 -   58.64 pin_arm_a swage 7/0
-   58.60 -   61.60 pin_arm_b swage 7/1
