# rover_cell_v13_m8, bay 0: the pin side's floor per stage (s)

Legs (the plan's, least): pin_arm_a lp approach 0.374, pin_arm_a lp retreat 0.361, pin_arm_a swage approach 0.374, pin_arm_a swage retreat 0.361, pin_arm_b lp approach 0.374, pin_arm_b lp retreat 0.361, pin_arm_b swage approach 0.374, pin_arm_b swage retreat 0.320, pin_arm_c swage approach 0.374, pin_arm_c swage retreat 0.315

Joint speeds (rad/s) 3.491, 3.054, 3.316, 7.505, 7.505, 10.996, acceleration speed / 0.3 s; track 1.50 m/s, 2.00 m/s^2; settle 0.3 s.

| stage | modules (slot) | plan span | module sets end (plan, from the stage's opening) | free: best / proven floor | as set: best / proven floor | plan's split, free | plan's split, as set | plan - best as set | assignments solved (free; as set) | poses from another stage |
|---|---|---:|---|---:|---:|---:|---:|---:|---|---|
| 1 | 0 (0), 1 (1), 2 (2) | 149.11 | 0: 45.76, 1: 93.59, 2: 76.35 | 71.23 / 71.23 | 127.20 / 127.20 | 80.75 | 129.32 | 21.90 | 6 of 512; 354 of 512 | c 1/1 from module 6; a 2/0 from module 7; a 2/1 from module 7; c 2/3 from module 7 |
| 2 | 3 (0), 4 (1), 5 (2) | 118.03 | 3: 15.22, 4: 67.09, 5: 46.61 | 72.09 / 72.09 | 99.87 / 99.87 | 81.60 | 103.32 | 18.16 | 12 of 512; 382 of 512 | c 4/1 from module 6; a 5/0 from module 7; a 5/1 from module 7; c 5/3 from module 7 |
| 3 | 6 (1), 7 (2) | 90.53 | 6: 16.51, 7: 34.90 | 43.51 / 43.51 | 69.16 / 69.16 | 49.91 | 71.17 | 21.38 | 71 of 512; 446 of 512 | b 6/2 from module 4 |

Sum over the stages: plan 357.67, floor free 186.83, floor as set 296.23, plan's split as set 303.81 s; proven floors free 186.83, as set 296.23 s.

## Stage 1, free: 71.23 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    2.16 -    7.16 pin_arm_a lp 0/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    8.82 -   13.82 pin_arm_a lp 0/2
-    9.76 -   14.76 pin_arm_b lp 2/2
-   15.31 -   20.31 pin_arm_a lp 1/0
-   17.00 -   22.00 pin_arm_b lp 2/3
-   21.81 -   26.81 pin_arm_a lp 0/3
-   24.20 -   29.20 pin_arm_b lp 2/1
-   28.63 -   33.63 pin_arm_a lp 0/1
-   31.48 -   36.48 pin_arm_b lp 1/2
-   33.63 -   36.63 pin_arm_a swage 0/1
-   38.17 -   41.17 pin_arm_a swage 0/2
-   42.84 -   45.84 pin_arm_a swage 0/0
-   45.71 -   48.71 pin_arm_b swage 2/3
-   48.05 -   53.05 pin_arm_a lp 1/3
-   50.44 -   53.44 pin_arm_b swage 2/0
-   55.18 -   60.18 pin_arm_a lp 1/1
-   55.33 -   58.33 pin_arm_b swage 2/1
-   60.18 -   63.18 pin_arm_c swage 1/1
-   60.57 -   63.57 pin_arm_b swage 1/2
-   61.65 -   64.65 pin_arm_a swage 0/3
-   65.59 -   68.59 pin_arm_c swage 1/3
-   66.16 -   69.16 pin_arm_a swage 1/0
-   66.24 -   69.24 pin_arm_b swage 2/2

## Stage 1, as set: 127.20 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   45.76 -   50.76 pin_arm_a lp 0/0
-   52.43 -   57.43 pin_arm_a lp 0/2
-   59.11 -   64.11 pin_arm_a lp 0/3
-   65.92 -   70.92 pin_arm_a lp 0/1
-   72.47 -   75.47 pin_arm_a swage 0/2
-   76.35 -   81.35 pin_arm_b lp 2/0
-   77.01 -   80.01 pin_arm_a swage 0/1
-   81.82 -   84.82 pin_arm_a swage 0/0
-   83.80 -   88.80 pin_arm_b lp 2/2
-   86.38 -   89.38 pin_arm_a swage 0/3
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
-   10.01 -   15.01 pin_arm_a lp 4/0
-   15.01 -   20.01 pin_arm_b lp 4/2
-   16.22 -   21.22 pin_arm_a lp 3/2
-   22.06 -   27.06 pin_arm_b lp 5/2
-   23.26 -   28.26 pin_arm_a lp 3/3
-   29.05 -   34.05 pin_arm_b lp 5/3
-   29.80 -   34.80 pin_arm_a lp 3/1
-   34.80 -   37.80 pin_arm_a swage 3/1
-   35.88 -   40.88 pin_arm_b lp 5/1
-   39.93 -   42.93 pin_arm_a swage 3/0
-   40.88 -   43.88 pin_arm_b swage 5/1
-   44.65 -   49.65 pin_arm_a lp 4/3
-   46.12 -   49.12 pin_arm_b swage 5/2
-   50.86 -   53.86 pin_arm_b swage 5/0
-   52.02 -   55.02 pin_arm_a swage 3/3
-   56.52 -   61.52 pin_arm_a lp 4/1
-   61.52 -   64.52 pin_arm_b swage 4/2
-   61.52 -   64.52 pin_arm_c swage 4/3
-   63.45 -   66.45 pin_arm_a swage 4/0
-   66.37 -   69.37 pin_arm_b swage 5/3
-   66.92 -   69.92 pin_arm_c swage 4/1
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
-   90.34 -   93.34 pin_arm_c swage 4/3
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
-   28.31 -   31.31 pin_arm_c swage 7/3
-   28.31 -   31.31 pin_arm_a swage 6/1
-   33.08 -   36.08 pin_arm_b swage 7/2
-   33.62 -   36.62 pin_arm_a swage 7/0
-   33.78 -   36.78 pin_arm_c swage 6/3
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
-   47.03 -   50.03 pin_arm_c swage 6/3
-   48.96 -   51.96 pin_arm_a swage 6/0
-   53.66 -   58.66 pin_arm_b lp 7/1
-   53.89 -   56.89 pin_arm_a swage 6/1
-   58.66 -   61.66 pin_arm_b swage 7/1
-   58.66 -   61.66 pin_arm_c swage 7/3
-   59.02 -   62.02 pin_arm_a swage 7/0
-   63.43 -   66.43 pin_arm_b swage 7/2
-   63.50 -   66.50 pin_arm_a swage 6/2
