# rover_cell_v14, bay 0: the pin side's floor per stage (s)

Legs (the plan's, least): pin_arm_a lp approach 0.374, pin_arm_a lp retreat 0.361, pin_arm_a swage approach 0.374, pin_arm_a swage retreat 0.361, pin_arm_b lp approach 0.374, pin_arm_b lp retreat 0.361, pin_arm_b swage approach 0.374, pin_arm_b swage retreat 0.320, pin_arm_c swage approach 0.374, pin_arm_c swage retreat 0.315

Joint speeds (rad/s) 3.491, 3.054, 3.316, 7.505, 7.505, 10.996, acceleration speed / 0.3 s; track 1.50 m/s, 2.00 m/s^2; settle 0.3 s.

| stage | modules (slot) | plan span | module sets end (plan, from the stage's opening) | free: best / proven floor | as set: best / proven floor | plan's split, free | plan's split, as set | plan - best as set | assignments solved (free; as set) | poses from another stage |
|---|---|---:|---|---:|---:|---:|---:|---:|---|---|
| 1 | 0 (0), 1 (1), 2 (2) | 139.39 | 0: 42.12, 1: 87.97, 2: 73.15 | 71.05 / 71.05 | 123.48 / 123.48 | 80.54 | 125.60 | 15.91 | 6 of 512; 414 of 512 | c 1/1 from module 6; a 2/0 from module 7; a 2/1 from module 7; c 2/3 from module 7 |
| 2 | 3 (0), 4 (1), 5 (2) | 113.07 | 3: 13.80, 4: 61.90, 5: 45.02 | 72.09 / 72.09 | 96.19 / 96.19 | 81.60 | 98.12 | 16.88 | 12 of 512; 418 of 512 | c 4/1 from module 6; a 5/0 from module 7; a 5/1 from module 7; c 5/3 from module 7 |
| 3 | 6 (1), 7 (2), 8 (3) | 119.12 | 6: 13.87, 7: 31.79, 8: 48.36 | 61.93 / 61.93 | 93.28 / 93.28 | 71.11 | 102.04 | 25.84 | 81 of 2048; 1136 of 2048 | b 6/2 from module 4 |

Sum over the stages: plan 371.58, floor free 205.07, floor as set 312.96, plan's split as set 325.76 s; proven floors free 205.07, as set 312.96 s.

## Stage 1, free: 71.05 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    2.16 -    7.16 pin_arm_a lp 0/0
-    2.31 -    7.31 pin_arm_b lp 2/0
-    8.82 -   13.82 pin_arm_a lp 0/2
-    9.76 -   14.76 pin_arm_b lp 2/2
-   15.31 -   20.31 pin_arm_a lp 1/0
-   17.00 -   22.00 pin_arm_b lp 2/3
-   21.81 -   26.81 pin_arm_a lp 0/3
-   24.36 -   29.36 pin_arm_b lp 1/2
-   28.63 -   33.63 pin_arm_a lp 0/1
-   31.67 -   36.67 pin_arm_b lp 2/1
-   33.63 -   36.63 pin_arm_a swage 0/1
-   38.17 -   41.17 pin_arm_a swage 0/2
-   38.71 -   41.71 pin_arm_b swage 2/0
-   42.84 -   45.84 pin_arm_a swage 0/0
-   43.44 -   46.44 pin_arm_b swage 2/3
-   47.97 -   52.97 pin_arm_a lp 1/3
-   48.64 -   51.64 pin_arm_b swage 2/2
-   55.00 -   60.00 pin_arm_a lp 1/1
-   60.01 -   63.01 pin_arm_b swage 1/2
-   60.01 -   63.01 pin_arm_c swage 1/1
-   61.47 -   64.47 pin_arm_a swage 0/3
-   65.28 -   68.28 pin_arm_b swage 2/1
-   65.41 -   68.41 pin_arm_c swage 1/3
-   65.97 -   68.97 pin_arm_a swage 1/0

## Stage 1, as set: 123.48 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   42.12 -   47.12 pin_arm_a lp 0/0
-   48.78 -   53.78 pin_arm_a lp 0/2
-   55.46 -   60.46 pin_arm_a lp 0/3
-   62.28 -   67.28 pin_arm_a lp 0/1
-   68.82 -   71.82 pin_arm_a swage 0/2
-   73.15 -   78.15 pin_arm_b lp 2/0
-   73.36 -   76.36 pin_arm_a swage 0/1
-   78.18 -   81.18 pin_arm_a swage 0/3
-   80.59 -   85.59 pin_arm_b lp 2/2
-   82.75 -   85.75 pin_arm_a swage 0/0
-   87.83 -   92.83 pin_arm_b lp 2/3
-   87.97 -   92.97 pin_arm_a lp 1/0
-   94.90 -   99.90 pin_arm_a lp 1/2
-   95.11 -  100.11 pin_arm_b lp 2/1
-  100.11 -  103.11 pin_arm_b swage 2/1
-  100.11 -  103.11 pin_arm_c swage 2/3
-  101.71 -  106.71 pin_arm_a lp 1/3
-  105.11 -  108.11 pin_arm_b swage 2/0
-  108.74 -  113.74 pin_arm_a lp 1/1
-  110.52 -  113.52 pin_arm_b swage 2/2
-  113.74 -  116.74 pin_arm_a swage 1/1
-  113.74 -  116.74 pin_arm_c swage 1/3
-  116.19 -  119.19 pin_arm_b swage 1/2
-  118.41 -  121.41 pin_arm_a swage 1/0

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

## Stage 2, as set: 96.19 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   13.80 -   18.80 pin_arm_a lp 3/0
-   21.39 -   26.39 pin_arm_a lp 3/2
-   28.43 -   33.43 pin_arm_a lp 3/3
-   34.98 -   39.98 pin_arm_a lp 3/1
-   39.98 -   42.98 pin_arm_a swage 3/1
-   45.02 -   50.02 pin_arm_b lp 5/0
-   45.10 -   48.10 pin_arm_a swage 3/2
-   50.15 -   53.15 pin_arm_a swage 3/3
-   52.39 -   57.39 pin_arm_b lp 5/2
-   55.36 -   58.36 pin_arm_a swage 3/0
-   59.63 -   64.63 pin_arm_b lp 5/3
-   61.90 -   66.90 pin_arm_a lp 4/0
-   66.90 -   71.90 pin_arm_b lp 4/2
-   71.90 -   76.90 pin_arm_a lp 4/3
-   73.83 -   78.83 pin_arm_b lp 5/1
-   78.83 -   81.83 pin_arm_c swage 5/3
-   79.35 -   84.35 pin_arm_a lp 4/1
-   80.86 -   83.86 pin_arm_b swage 5/0
-   84.97 -   87.97 pin_arm_c swage 4/1
-   85.86 -   88.86 pin_arm_b swage 5/1
-   86.38 -   89.38 pin_arm_a swage 4/2
-   90.37 -   93.37 pin_arm_c swage 4/3
-   91.53 -   94.53 pin_arm_b swage 5/2
-   91.76 -   94.76 pin_arm_a swage 4/0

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

## Stage 3, as set: 93.28 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   13.87 -   18.87 pin_arm_a lp 6/0
-   18.87 -   23.87 pin_arm_b lp 6/2
-   31.79 -   36.79 pin_arm_a lp 7/0
-   36.79 -   41.79 pin_arm_b lp 7/2
-   38.82 -   43.82 pin_arm_a lp 6/3
-   43.84 -   48.84 pin_arm_b lp 7/3
-   48.84 -   53.84 pin_arm_a lp 7/1
-   50.93 -   55.93 pin_arm_b lp 8/0
-   53.84 -   56.84 pin_arm_a swage 7/1
-   53.84 -   56.84 pin_arm_c swage 7/3
-   57.99 -   62.99 pin_arm_b lp 8/2
-   59.22 -   64.22 pin_arm_a lp 6/1
-   64.80 -   69.80 pin_arm_b lp 8/3
-   66.26 -   69.26 pin_arm_a swage 6/0
-   71.86 -   76.86 pin_arm_b lp 8/1
-   72.04 -   75.04 pin_arm_a swage 6/3
-   76.86 -   79.86 pin_arm_c swage 8/3
-   77.08 -   80.08 pin_arm_a swage 7/0
-   78.64 -   81.64 pin_arm_b swage 7/2
-   82.11 -   85.11 pin_arm_a swage 6/1
-   82.27 -   85.27 pin_arm_c swage 8/1
-   82.87 -   85.87 pin_arm_b swage 8/0
-   87.15 -   90.15 pin_arm_a swage 6/2
-   87.89 -   90.89 pin_arm_b swage 8/2
