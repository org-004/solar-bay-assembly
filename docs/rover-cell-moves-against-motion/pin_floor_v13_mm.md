# rover_cell_v13_mm, bay 0: the pin side's floor per stage (s)

Legs (the plan's, least): pin_arm_a lp approach 0.374, pin_arm_a lp retreat 0.361, pin_arm_a swage approach 0.374, pin_arm_a swage retreat 0.361, pin_arm_b lp approach 0.374, pin_arm_b lp retreat 0.361, pin_arm_b swage approach 0.374, pin_arm_b swage retreat 0.320, pin_arm_c swage approach 0.374, pin_arm_c swage retreat 0.315

Joint speeds (rad/s) 3.491, 3.054, 3.316, 7.505, 7.505, 10.996, acceleration speed / 0.3 s; track 1.50 m/s, 2.00 m/s^2; settle 0.3 s.

| stage | modules (slot) | plan span | module sets end (plan, from the stage's opening) | free: best / proven floor | as set: best / proven floor | plan's split, free | plan's split, as set | plan - best as set | assignments solved (free; as set) | poses from another stage |
|---|---|---:|---|---:|---:|---:|---:|---:|---|---|
| 1 | 0 (0), 1 (1), 2 (2) | 149.84 | 0: 45.76, 1: 94.25, 2: 77.01 | 71.05 / 71.05 | 127.77 / 127.77 | 80.54 | 130.10 | 22.07 | 6 of 512; 354 of 512 | c 1/1 from module 6; a 2/0 from module 7; a 2/1 from module 7; c 2/3 from module 7 |
| 2 | 3 (0), 4 (1), 5 (2) | 113.29 | 3: 15.22, 4: 66.29, 5: 45.81 | 72.09 / 72.09 | 99.97 / 99.97 | 81.60 | 102.52 | 13.32 | 12 of 512; 384 of 512 | c 4/1 from module 6; a 5/0 from module 7; a 5/1 from module 7; c 5/3 from module 7 |
| 3 | 6 (1), 7 (2), 8 (3) | 127.58 | 6: 15.81, 7: 33.90, 8: 52.45 | 61.93 / 61.93 | 95.39 / 95.39 | 71.11 | 104.16 | 32.18 | 81 of 2048; 1136 of 2048 | b 6/2 from module 4 |

Sum over the stages: plan 390.70, floor free 205.07, floor as set 323.13, plan's split as set 336.78 s; proven floors free 205.07, as set 323.13 s.

## Stage 1, free: 71.05 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    2.16 -    7.16 pin_arm_a lp 0/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    8.82 -   13.82 pin_arm_a lp 0/2
-    9.76 -   14.76 pin_arm_b lp 2/2
-   15.31 -   20.31 pin_arm_a lp 1/0
-   20.31 -   25.31 pin_arm_b lp 1/2
-   21.81 -   26.81 pin_arm_a lp 0/3
-   27.67 -   32.67 pin_arm_b lp 2/3
-   28.63 -   33.63 pin_arm_a lp 0/1
-   33.63 -   36.63 pin_arm_a swage 0/1
-   34.95 -   39.95 pin_arm_b lp 2/1
-   38.17 -   41.17 pin_arm_a swage 0/2
-   41.98 -   44.98 pin_arm_b swage 2/0
-   42.84 -   45.84 pin_arm_a swage 0/0
-   46.72 -   49.72 pin_arm_b swage 2/3
-   47.97 -   52.97 pin_arm_a lp 1/3
-   51.92 -   54.92 pin_arm_b swage 2/2
-   55.00 -   60.00 pin_arm_a lp 1/1
-   60.01 -   63.01 pin_arm_b swage 1/2
-   60.01 -   63.01 pin_arm_c swage 1/1
-   61.47 -   64.47 pin_arm_a swage 0/3
-   65.28 -   68.28 pin_arm_b swage 2/1
-   65.41 -   68.41 pin_arm_c swage 1/3
-   65.97 -   68.97 pin_arm_a swage 1/0

## Stage 1, as set: 127.77 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   45.76 -   50.76 pin_arm_a lp 0/0
-   52.43 -   57.43 pin_arm_a lp 0/2
-   59.11 -   64.11 pin_arm_a lp 0/3
-   65.92 -   70.92 pin_arm_a lp 0/1
-   72.47 -   75.47 pin_arm_a swage 0/2
-   77.01 -   80.01 pin_arm_a swage 0/1
-   77.01 -   82.01 pin_arm_b lp 2/0
-   81.82 -   84.82 pin_arm_a swage 0/0
-   84.46 -   89.46 pin_arm_b lp 2/2
-   86.38 -   89.38 pin_arm_a swage 0/3
-   91.70 -   96.70 pin_arm_b lp 2/3
-   94.25 -   99.25 pin_arm_a lp 1/0
-   99.25 -  104.25 pin_arm_b lp 1/2
-  104.25 -  109.25 pin_arm_a lp 1/3
-  106.56 -  111.56 pin_arm_b lp 2/1
-  111.28 -  116.28 pin_arm_a lp 1/1
-  111.56 -  114.56 pin_arm_b swage 2/1
-  111.56 -  114.56 pin_arm_c swage 2/3
-  116.82 -  119.82 pin_arm_b swage 1/2
-  117.03 -  120.03 pin_arm_c swage 1/3
-  117.88 -  120.88 pin_arm_a swage 2/0
-  122.43 -  125.43 pin_arm_c swage 1/1
-  122.50 -  125.50 pin_arm_b swage 2/2
-  122.69 -  125.69 pin_arm_a swage 1/0

## Stage 2, free: 72.09 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    2.24 -    7.24 pin_arm_b lp 5/0
-    2.42 -    7.42 pin_arm_a lp 3/0
-   10.01 -   15.01 pin_arm_a lp 4/0
-   15.01 -   20.01 pin_arm_b lp 4/2
-   16.22 -   21.22 pin_arm_a lp 3/2
-   22.46 -   27.46 pin_arm_b lp 5/2
-   23.26 -   28.26 pin_arm_a lp 3/3
-   29.70 -   34.70 pin_arm_b lp 5/3
-   29.80 -   34.80 pin_arm_a lp 3/1
-   34.80 -   37.80 pin_arm_a swage 3/1
-   36.89 -   41.89 pin_arm_b lp 5/1
-   39.93 -   42.93 pin_arm_a swage 3/0
-   44.61 -   47.61 pin_arm_b swage 5/2
-   44.65 -   49.65 pin_arm_a lp 4/3
-   49.81 -   52.81 pin_arm_b swage 5/3
-   52.02 -   55.02 pin_arm_a swage 3/3
-   54.97 -   57.97 pin_arm_b swage 5/1
-   56.52 -   61.52 pin_arm_a lp 4/1
-   59.96 -   62.96 pin_arm_b swage 5/0
-   61.52 -   64.52 pin_arm_c swage 4/3
-   63.45 -   66.45 pin_arm_a swage 3/2
-   64.57 -   67.57 pin_arm_b swage 4/2
-   66.92 -   69.92 pin_arm_c swage 4/1
-   67.66 -   70.66 pin_arm_a swage 4/0

## Stage 2, as set: 99.97 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   15.22 -   20.22 pin_arm_a lp 3/0
-   22.80 -   27.80 pin_arm_a lp 3/2
-   29.84 -   34.84 pin_arm_a lp 3/3
-   36.39 -   41.39 pin_arm_a lp 3/1
-   41.39 -   44.39 pin_arm_a swage 3/1
-   46.32 -   51.32 pin_arm_a lp 5/0
-   51.32 -   56.32 pin_arm_b lp 5/2
-   53.14 -   56.14 pin_arm_a swage 3/0
-   58.35 -   61.35 pin_arm_a swage 3/3
-   58.56 -   63.56 pin_arm_b lp 5/3
-   63.39 -   66.39 pin_arm_a swage 3/2
-   65.75 -   70.75 pin_arm_b lp 5/1
-   67.60 -   72.60 pin_arm_a lp 4/0
-   70.75 -   73.75 pin_arm_c swage 5/3
-   72.68 -   77.68 pin_arm_b lp 4/2
-   77.68 -   82.68 pin_arm_a lp 4/3
-   79.33 -   82.33 pin_arm_b swage 5/0
-   84.33 -   87.33 pin_arm_b swage 5/1
-   85.13 -   90.13 pin_arm_a lp 4/1
-   90.13 -   93.13 pin_arm_a swage 4/1
-   90.13 -   93.13 pin_arm_b swage 4/2
-   90.13 -   93.13 pin_arm_c swage 4/3
-   95.06 -   98.06 pin_arm_a swage 4/0
-   95.54 -   98.54 pin_arm_b swage 5/2

## Stage 3, free: 61.93 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    1.45 -    6.45 pin_arm_a lp 6/0
-    2.80 -    7.80 pin_arm_b lp 8/0
-    8.90 -   13.90 pin_arm_a lp 6/2
-    9.86 -   14.86 pin_arm_b lp 8/2
-   15.14 -   20.14 pin_arm_a lp 7/0
-   16.67 -   21.67 pin_arm_b lp 8/3
-   22.18 -   27.18 pin_arm_a lp 6/3
-   23.97 -   28.97 pin_arm_b lp 7/2
-   29.63 -   34.63 pin_arm_a lp 6/1
-   30.74 -   35.74 pin_arm_b lp 8/1
-   34.63 -   37.63 pin_arm_c swage 6/3
-   36.66 -   39.66 pin_arm_a swage 6/0
-   37.48 -   42.48 pin_arm_b lp 7/3
-   40.90 -   43.90 pin_arm_c swage 8/3
-   42.48 -   47.48 pin_arm_a lp 7/1
-   44.57 -   47.57 pin_arm_b swage 8/0
-   46.30 -   49.30 pin_arm_c swage 8/1
-   47.48 -   50.48 pin_arm_a swage 7/1
-   49.59 -   52.59 pin_arm_b swage 8/2
-   51.01 -   54.01 pin_arm_c swage 7/3
-   52.41 -   55.41 pin_arm_a swage 6/2
-   54.59 -   57.59 pin_arm_b swage 7/2
-   56.66 -   59.66 pin_arm_a swage 7/0
-   57.15 -   60.15 pin_arm_c swage 6/1

## Stage 3, as set: 95.39 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   15.81 -   20.81 pin_arm_a lp 6/0
-   20.81 -   25.81 pin_arm_b lp 6/2
-   33.90 -   38.90 pin_arm_a lp 7/0
-   38.90 -   43.90 pin_arm_b lp 7/2
-   40.94 -   45.94 pin_arm_a lp 6/3
-   45.96 -   50.96 pin_arm_b lp 7/3
-   50.96 -   55.96 pin_arm_a lp 7/1
-   53.05 -   58.05 pin_arm_b lp 8/0
-   58.34 -   63.34 pin_arm_a lp 6/1
-   60.11 -   65.11 pin_arm_b lp 8/2
-   65.37 -   68.37 pin_arm_a swage 6/2
-   66.92 -   71.92 pin_arm_b lp 8/3
-   69.61 -   72.61 pin_arm_a swage 7/0
-   73.98 -   78.98 pin_arm_b lp 8/1
-   74.65 -   77.65 pin_arm_a swage 6/1
-   78.98 -   81.98 pin_arm_c swage 8/3
-   80.10 -   83.10 pin_arm_a swage 6/3
-   80.75 -   83.75 pin_arm_b swage 7/2
-   84.38 -   87.38 pin_arm_c swage 8/1
-   84.58 -   87.58 pin_arm_a swage 7/1
-   84.98 -   87.98 pin_arm_b swage 8/0
-   89.09 -   92.09 pin_arm_c swage 7/3
-   90.00 -   93.00 pin_arm_b swage 8/2
-   90.30 -   93.30 pin_arm_a swage 6/0
