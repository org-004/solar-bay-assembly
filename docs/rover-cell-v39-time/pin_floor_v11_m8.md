# rover_cell_v11_m8, bay 0: the pin side's floor per stage (s)

Legs (the plan's, least): pin_arm_a lp approach 0.374, pin_arm_a lp retreat 0.290, pin_arm_a swage approach 0.374, pin_arm_a swage retreat 0.290, pin_arm_b lp approach 0.374, pin_arm_b lp retreat 0.290, pin_arm_b swage approach 0.374, pin_arm_b swage retreat 0.290

Joint speeds (rad/s) 3.491, 3.054, 3.316, 7.505, 7.505, 10.996, acceleration speed / 0.3 s; track 1.50 m/s, 2.00 m/s^2; settle 0.3 s.

| stage | modules (slot) | plan span | module sets end (plan, from the stage's opening) | free: best / proven floor | as set: best / proven floor | v39's split, free | v39's split, as set | plan - best as set | assignments solved (free; as set) | poses from another stage |
|---|---|---:|---|---:|---:|---:|---:|---:|---|---|
| 1 | 0 (0), 1 (1), 2 (2) | 148.48 | 0: 47.63, 1: 92.11, 2: 74.17 | 70.37 / 70.37 | 129.78 / 129.78 | 79.90 | 131.26 | 18.71 | 9 of 256; 229 of 256 | a 2/0 from module 7; a 2/1 from module 7 |
| 2 | 3 (0), 4 (1), 5 (2) | 137.58 | 3: 32.43, 4: 75.64, 5: 58.14 | 68.15 / 68.15 | 113.93 / 113.93 | 80.75 | 114.39 | 23.65 | 5 of 256; 225 of 256 | a 5/0 from module 7; a 5/1 from module 7 |
| 3 | 6 (1), 7 (2) | 100.31 | 6: 31.91, 7: 49.85 | 47.34 / 47.34 | 85.77 / 85.77 | 56.50 | 87.91 | 14.54 | 84 of 256; 240 of 256 | b 6/2 from module 4; b 6/3 from module 4 |

Sum over the stages: plan 386.37, floor free 185.85, floor as set 329.48, v39's split as set 333.56 s; proven floors free 185.85, as set 329.48 s.

## Stage 1, free: 70.37 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    2.09 -    7.09 pin_arm_a lp 1/0
-    2.38 -    7.38 pin_arm_b lp 2/0
-    8.64 -   13.64 pin_arm_a lp 0/0
-    9.82 -   14.82 pin_arm_b lp 2/2
-   15.24 -   20.24 pin_arm_a lp 0/2
-   16.99 -   21.99 pin_arm_b lp 2/3
-   21.84 -   26.84 pin_arm_a lp 0/3
-   23.93 -   28.93 pin_arm_b lp 1/2
-   28.59 -   33.59 pin_arm_a lp 0/1
-   30.67 -   35.67 pin_arm_b lp 1/3
-   35.67 -   40.67 pin_arm_a lp 1/1
-   37.08 -   42.08 pin_arm_b lp 2/1
-   42.07 -   45.07 pin_arm_a swage 0/3
-   42.08 -   45.08 pin_arm_b swage 2/1
-   46.49 -   49.49 pin_arm_b swage 1/3
-   46.50 -   49.50 pin_arm_a swage 1/0
-   51.10 -   54.10 pin_arm_a swage 1/1
-   51.23 -   54.23 pin_arm_b swage 1/2
-   55.64 -   58.64 pin_arm_b swage 2/0
-   55.96 -   58.96 pin_arm_a swage 0/1
-   60.43 -   63.43 pin_arm_a swage 0/2
-   60.47 -   63.47 pin_arm_b swage 2/3
-   65.02 -   68.02 pin_arm_a swage 0/0
-   65.64 -   68.64 pin_arm_b swage 2/2

## Stage 1, as set: 129.78 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   47.63 -   52.63 pin_arm_a lp 0/0
-   54.23 -   59.23 pin_arm_a lp 0/2
-   60.84 -   65.84 pin_arm_a lp 0/3
-   67.58 -   72.58 pin_arm_a lp 0/1
-   72.58 -   75.58 pin_arm_a swage 0/1
-   74.17 -   79.17 pin_arm_b lp 2/0
-   77.32 -   80.32 pin_arm_a swage 0/0
-   81.62 -   86.62 pin_arm_b lp 2/2
-   81.82 -   84.82 pin_arm_a swage 0/3
-   86.42 -   89.42 pin_arm_a swage 0/2
-   88.78 -   93.78 pin_arm_b lp 2/3
-   92.11 -   97.11 pin_arm_a lp 1/0
-   95.91 -  100.91 pin_arm_b lp 2/1
-   98.97 -  103.97 pin_arm_a lp 1/2
-  100.91 -  103.91 pin_arm_b swage 2/1
-  105.32 -  110.32 pin_arm_b lp 1/3
-  105.50 -  108.50 pin_arm_a swage 2/0
-  110.32 -  115.32 pin_arm_a lp 1/1
-  113.03 -  116.03 pin_arm_b swage 2/2
-  115.32 -  118.32 pin_arm_a swage 1/1
-  118.75 -  121.75 pin_arm_b swage 1/3
-  119.92 -  122.92 pin_arm_a swage 1/2
-  123.96 -  126.96 pin_arm_b swage 2/3
-  124.78 -  127.78 pin_arm_a swage 1/0

## Stage 2, free: 68.15 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    1.45 -    6.45 pin_arm_a lp 4/0
-    2.38 -    7.38 pin_arm_b lp 5/0
-    8.79 -   13.79 pin_arm_b lp 4/2
-    8.96 -   13.96 pin_arm_a lp 3/0
-   15.49 -   20.49 pin_arm_b lp 5/2
-   16.48 -   21.48 pin_arm_a lp 3/2
-   22.41 -   27.41 pin_arm_b lp 5/3
-   23.45 -   28.45 pin_arm_a lp 3/3
-   29.04 -   34.04 pin_arm_b lp 4/3
-   29.92 -   34.92 pin_arm_a lp 3/1
-   34.92 -   37.92 pin_arm_a swage 3/1
-   35.45 -   40.45 pin_arm_b lp 5/1
-   39.52 -   44.52 pin_arm_a lp 4/1
-   40.45 -   43.45 pin_arm_b swage 5/1
-   44.52 -   47.52 pin_arm_a swage 4/1
-   44.86 -   47.86 pin_arm_b swage 4/3
-   48.94 -   51.94 pin_arm_a swage 3/3
-   49.49 -   52.49 pin_arm_b swage 5/3
-   53.99 -   56.99 pin_arm_b swage 5/0
-   54.09 -   57.09 pin_arm_a swage 3/0
-   58.40 -   61.40 pin_arm_b swage 4/2
-   59.60 -   62.60 pin_arm_a swage 3/2
-   63.10 -   66.10 pin_arm_b swage 5/2
-   63.74 -   66.74 pin_arm_a swage 4/0

## Stage 2, as set: 113.93 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   32.43 -   37.43 pin_arm_a lp 3/0
-   39.94 -   44.94 pin_arm_a lp 3/2
-   46.91 -   51.91 pin_arm_a lp 3/3
-   53.39 -   58.39 pin_arm_a lp 3/1
-   58.13 -   63.13 pin_arm_b lp 5/0
-   58.39 -   61.39 pin_arm_a swage 3/1
-   63.45 -   66.45 pin_arm_a swage 3/0
-   64.96 -   69.96 pin_arm_b lp 5/2
-   68.96 -   71.96 pin_arm_a swage 3/2
-   71.88 -   76.88 pin_arm_b lp 5/3
-   75.64 -   80.64 pin_arm_a lp 4/0
-   78.65 -   83.65 pin_arm_b lp 5/1
-   82.95 -   87.95 pin_arm_a lp 4/2
-   83.65 -   86.65 pin_arm_b swage 5/1
-   88.06 -   93.06 pin_arm_b lp 4/3
-   89.80 -   92.80 pin_arm_a swage 3/3
-   94.22 -   99.22 pin_arm_a lp 4/1
-   94.69 -   97.69 pin_arm_b swage 5/3
-   99.22 -  102.22 pin_arm_a swage 4/1
-   99.32 -  102.32 pin_arm_b swage 4/3
-  104.06 -  107.06 pin_arm_b swage 5/0
-  104.19 -  107.19 pin_arm_a swage 4/2
-  108.89 -  111.89 pin_arm_b swage 5/2
-  109.49 -  112.49 pin_arm_a swage 4/0

## Stage 3, free: 47.34 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    1.45 -    6.45 pin_arm_a lp 6/0
-    2.24 -    7.24 pin_arm_b lp 7/0
-    8.76 -   13.76 pin_arm_a lp 6/2
-    9.47 -   14.47 pin_arm_b lp 7/2
-   15.72 -   20.72 pin_arm_a lp 6/3
-   16.46 -   21.46 pin_arm_b lp 7/3
-   23.09 -   28.09 pin_arm_b lp 7/1
-   23.10 -   28.10 pin_arm_a lp 6/1
-   28.09 -   31.09 pin_arm_b swage 7/1
-   28.10 -   31.10 pin_arm_a swage 6/1
-   32.27 -   35.27 pin_arm_b swage 6/3
-   33.06 -   36.06 pin_arm_a swage 6/2
-   37.01 -   40.01 pin_arm_b swage 7/2
-   37.47 -   40.47 pin_arm_a swage 7/0
-   41.99 -   44.99 pin_arm_b swage 7/3
-   42.85 -   45.85 pin_arm_a swage 6/0

## Stage 3, as set: 85.77 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   31.91 -   36.91 pin_arm_a lp 6/0
-   36.91 -   41.91 pin_arm_b lp 6/2
-   41.91 -   46.91 pin_arm_a lp 6/3
-   49.29 -   54.29 pin_arm_a lp 6/1
-   49.85 -   54.85 pin_arm_b lp 7/0
-   54.29 -   57.29 pin_arm_a swage 6/1
-   57.08 -   62.08 pin_arm_b lp 7/2
-   59.25 -   62.25 pin_arm_a swage 6/2
-   64.06 -   69.06 pin_arm_b lp 7/3
-   64.56 -   67.56 pin_arm_a swage 6/0
-   70.20 -   75.20 pin_arm_a lp 7/1
-   70.70 -   73.70 pin_arm_b swage 6/3
-   75.20 -   78.20 pin_arm_a swage 7/1
-   75.44 -   78.44 pin_arm_b swage 7/2
-   80.06 -   83.06 pin_arm_a swage 7/0
-   80.42 -   83.42 pin_arm_b swage 7/3
