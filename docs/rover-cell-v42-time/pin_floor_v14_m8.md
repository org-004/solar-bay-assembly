# rover_cell_v14_m8, bay 0: the pin side's floor per stage (s)

Legs (the plan's, least): pin_arm_a lp approach 0.374, pin_arm_a lp retreat 0.361, pin_arm_a swage approach 0.374, pin_arm_a swage retreat 0.361, pin_arm_b lp approach 0.374, pin_arm_b lp retreat 0.361, pin_arm_b swage approach 0.374, pin_arm_b swage retreat 0.320, pin_arm_c swage approach 0.374, pin_arm_c swage retreat 0.315

Joint speeds (rad/s) 3.491, 3.054, 3.316, 7.505, 7.505, 10.996, acceleration speed / 0.3 s; track 1.50 m/s, 2.00 m/s^2; settle 0.3 s.

| stage | modules (slot) | plan span | module sets end (plan, from the stage's opening) | free: best / proven floor | as set: best / proven floor | plan's split, free | plan's split, as set | plan - best as set | assignments solved (free; as set) | poses from another stage |
|---|---|---:|---|---:|---:|---:|---:|---:|---|---|
| 1 | 0 (0), 1 (1), 2 (2) | 138.28 | 0: 42.12, 1: 88.13, 2: 72.56 | 71.23 / 71.23 | 123.23 / 123.23 | 80.75 | 124.82 | 15.06 | 6 of 512; 406 of 512 | c 1/1 from module 6; a 2/0 from module 7; a 2/1 from module 7; c 2/3 from module 7 |
| 2 | 3 (0), 4 (1), 5 (2) | 112.96 | 3: 13.80, 4: 61.97, 5: 45.09 | 72.09 / 72.09 | 96.26 / 96.26 | 81.60 | 98.19 | 16.70 | 12 of 512; 424 of 512 | c 4/1 from module 6; a 5/0 from module 7; a 5/1 from module 7; c 5/3 from module 7 |
| 3 | 6 (1), 7 (2) | 83.76 | 6: 14.30, 7: 32.30 | 43.51 / 43.51 | 66.55 / 66.55 | 49.91 | 68.56 | 17.21 | 71 of 512; 446 of 512 | b 6/2 from module 4 |

Sum over the stages: plan 335.01, floor free 186.83, floor as set 286.04, plan's split as set 291.58 s; proven floors free 186.83, as set 286.04 s.

## Stage 1, free: 71.23 s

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
-   34.87 -   39.87 pin_arm_b lp 2/1
-   38.17 -   41.17 pin_arm_a swage 0/2
-   42.58 -   45.58 pin_arm_b swage 2/2
-   42.84 -   45.84 pin_arm_a swage 0/0
-   47.78 -   50.78 pin_arm_b swage 2/3
-   48.05 -   53.05 pin_arm_a lp 1/3
-   52.52 -   55.52 pin_arm_b swage 2/0
-   55.18 -   60.18 pin_arm_a lp 1/1
-   57.40 -   60.40 pin_arm_b swage 2/1
-   60.18 -   63.18 pin_arm_c swage 1/1
-   61.65 -   64.65 pin_arm_a swage 0/3
-   62.64 -   65.64 pin_arm_b swage 1/2
-   65.59 -   68.59 pin_arm_c swage 1/3
-   66.16 -   69.16 pin_arm_a swage 1/0

## Stage 1, as set: 123.23 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   42.12 -   47.12 pin_arm_a lp 0/0
-   48.78 -   53.78 pin_arm_a lp 0/2
-   55.46 -   60.46 pin_arm_a lp 0/3
-   62.28 -   67.28 pin_arm_a lp 0/1
-   67.28 -   70.28 pin_arm_a swage 0/1
-   71.82 -   74.82 pin_arm_a swage 0/2
-   72.56 -   77.56 pin_arm_b lp 2/0
-   76.49 -   79.49 pin_arm_a swage 0/0
-   80.01 -   85.01 pin_arm_b lp 2/2
-   81.05 -   84.05 pin_arm_a swage 0/3
-   87.25 -   92.25 pin_arm_b lp 2/3
-   88.13 -   93.13 pin_arm_a lp 1/0
-   94.61 -   99.61 pin_arm_b lp 1/2
-   99.61 -  104.61 pin_arm_a lp 1/3
-  101.89 -  106.89 pin_arm_b lp 2/1
-  106.74 -  111.74 pin_arm_a lp 1/1
-  106.89 -  109.89 pin_arm_b swage 2/1
-  106.89 -  109.89 pin_arm_c swage 2/3
-  112.13 -  115.13 pin_arm_b swage 1/2
-  112.36 -  115.36 pin_arm_c swage 1/3
-  113.34 -  116.34 pin_arm_a swage 2/0
-  117.77 -  120.77 pin_arm_c swage 1/1
-  117.81 -  120.81 pin_arm_b swage 2/2
-  118.15 -  121.15 pin_arm_a swage 1/0

## Stage 2, free: 72.09 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    2.42 -    7.42 pin_arm_a lp 3/0
-   10.01 -   15.01 pin_arm_a lp 4/0
-   15.01 -   20.01 pin_arm_b lp 4/2
-   16.22 -   21.22 pin_arm_a lp 3/2
-   21.76 -   26.76 pin_arm_b lp 5/0
-   23.26 -   28.26 pin_arm_a lp 3/3
-   28.53 -   33.53 pin_arm_b lp 5/2
-   29.80 -   34.80 pin_arm_a lp 3/1
-   34.80 -   37.80 pin_arm_a swage 3/1
-   35.52 -   40.52 pin_arm_b lp 5/3
-   39.93 -   42.93 pin_arm_a swage 3/0
-   42.35 -   47.35 pin_arm_b lp 5/1
-   44.65 -   49.65 pin_arm_a lp 4/3
-   47.35 -   50.35 pin_arm_b swage 5/1
-   52.02 -   55.02 pin_arm_a swage 3/3
-   52.59 -   55.59 pin_arm_b swage 5/2
-   56.52 -   61.52 pin_arm_a lp 4/1
-   57.54 -   60.54 pin_arm_b swage 5/3
-   61.52 -   64.52 pin_arm_c swage 4/3
-   62.12 -   65.12 pin_arm_b swage 5/0
-   63.45 -   66.45 pin_arm_a swage 4/0
-   66.83 -   69.83 pin_arm_b swage 4/2
-   66.92 -   69.92 pin_arm_c swage 4/1
-   67.66 -   70.66 pin_arm_a swage 3/2

## Stage 2, as set: 96.26 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   13.80 -   18.80 pin_arm_a lp 3/0
-   21.39 -   26.39 pin_arm_a lp 3/2
-   28.43 -   33.43 pin_arm_a lp 3/3
-   34.98 -   39.98 pin_arm_a lp 3/1
-   39.98 -   42.98 pin_arm_a swage 3/1
-   44.52 -   47.52 pin_arm_a swage 3/3
-   45.09 -   50.09 pin_arm_b lp 5/0
-   49.73 -   52.73 pin_arm_a swage 3/0
-   51.86 -   56.86 pin_arm_b lp 5/2
-   55.32 -   58.32 pin_arm_a swage 3/2
-   58.84 -   63.84 pin_arm_b lp 5/3
-   61.97 -   66.97 pin_arm_a lp 4/0
-   66.97 -   71.97 pin_arm_b lp 4/2
-   71.97 -   76.97 pin_arm_a lp 4/3
-   74.00 -   79.00 pin_arm_b lp 5/1
-   79.00 -   82.00 pin_arm_b swage 5/1
-   79.00 -   82.00 pin_arm_c swage 5/3
-   79.42 -   84.42 pin_arm_a lp 4/1
-   84.00 -   87.00 pin_arm_b swage 5/0
-   85.14 -   88.14 pin_arm_c swage 4/1
-   86.45 -   89.45 pin_arm_a swage 4/2
-   88.73 -   91.73 pin_arm_b swage 5/2
-   90.55 -   93.55 pin_arm_c swage 4/3
-   91.83 -   94.83 pin_arm_a swage 4/0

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

## Stage 3, as set: 66.55 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   14.30 -   19.30 pin_arm_a lp 6/0
-   19.30 -   24.30 pin_arm_b lp 6/2
-   24.30 -   29.30 pin_arm_a lp 6/3
-   32.30 -   37.30 pin_arm_a lp 7/0
-   37.30 -   42.30 pin_arm_b lp 7/2
-   39.43 -   44.43 pin_arm_a lp 6/1
-   44.35 -   49.35 pin_arm_b lp 7/3
-   44.43 -   47.43 pin_arm_c swage 6/3
-   46.36 -   49.36 pin_arm_a swage 6/0
-   51.06 -   56.06 pin_arm_b lp 7/1
-   51.28 -   54.28 pin_arm_a swage 6/1
-   56.06 -   59.06 pin_arm_b swage 7/1
-   56.06 -   59.06 pin_arm_c swage 7/3
-   56.41 -   59.41 pin_arm_a swage 7/0
-   60.83 -   63.83 pin_arm_b swage 7/2
-   60.90 -   63.90 pin_arm_a swage 6/2
