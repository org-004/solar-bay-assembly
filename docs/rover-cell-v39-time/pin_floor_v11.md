# rover_cell_v11, bay 0: the pin side's floor per stage (s)

Legs (the plan's, least): pin_arm_a lp approach 0.374, pin_arm_a lp retreat 0.290, pin_arm_a swage approach 0.374, pin_arm_a swage retreat 0.290, pin_arm_b lp approach 0.374, pin_arm_b lp retreat 0.290, pin_arm_b swage approach 0.374, pin_arm_b swage retreat 0.290

Joint speeds (rad/s) 3.491, 3.054, 3.316, 7.505, 7.505, 10.996, acceleration speed / 0.3 s; track 1.50 m/s, 2.00 m/s^2; settle 0.3 s.

| stage | modules (slot) | plan span | module sets end (plan, from the stage's opening) | free: best / proven floor | as set: best / proven floor | v39's split, free | v39's split, as set | plan - best as set | assignments solved (free; as set) | poses from another stage |
|---|---|---:|---|---:|---:|---:|---:|---:|---|---|
| 1 | 0 (0), 1 (1), 2 (2) | 146.20 | 0: 47.63, 1: 92.54, 2: 74.60 | 69.81 / 69.81 | 130.02 / 130.02 | 79.69 | 131.85 | 16.18 | 9 of 256; 241 of 256 | a 2/0 from module 7; a 2/1 from module 7 |
| 2 | 3 (0), 4 (1), 5 (2) | 137.35 | 3: 32.43, 4: 75.32, 5: 57.82 | 69.23 / 69.23 | 114.29 / 114.29 | 80.75 | 114.96 | 23.05 | 9 of 256; 241 of 256 | a 5/0 from module 7; a 5/1 from module 7 |
| 3 | 6 (1), 7 (2), 8 (3) | 152.00 | 6: 60.68, 7: 43.00, 8: 78.76 | 69.87 / 69.87 | 124.12 / 124.12 | 82.46 | 125.02 | 27.88 | 8 of 256; 225 of 256 | b 6/2 from module 4; b 6/3 from module 4 |

Sum over the stages: plan 435.54, floor free 208.92, floor as set 368.43, v39's split as set 371.83 s; proven floors free 208.92, as set 368.43 s.

## Stage 1, free: 69.81 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    2.16 -    7.16 pin_arm_a lp 0/0
-    2.38 -    7.38 pin_arm_b lp 2/0
-    8.71 -   13.71 pin_arm_a lp 1/0
-    9.82 -   14.82 pin_arm_b lp 2/2
-   15.12 -   20.12 pin_arm_a lp 0/2
-   16.99 -   21.99 pin_arm_b lp 2/3
-   21.73 -   26.73 pin_arm_a lp 0/3
-   23.93 -   28.93 pin_arm_b lp 1/2
-   28.48 -   33.48 pin_arm_a lp 0/1
-   30.67 -   35.67 pin_arm_b lp 1/3
-   33.48 -   36.48 pin_arm_a swage 0/1
-   36.80 -   41.80 pin_arm_b lp 2/1
-   38.33 -   43.33 pin_arm_a lp 1/1
-   41.80 -   44.80 pin_arm_b swage 2/1
-   45.07 -   48.07 pin_arm_a swage 0/2
-   45.94 -   48.94 pin_arm_b swage 1/3
-   49.68 -   52.68 pin_arm_a swage 0/3
-   50.67 -   53.67 pin_arm_b swage 1/2
-   54.17 -   57.17 pin_arm_a swage 0/0
-   55.09 -   58.09 pin_arm_b swage 2/0
-   58.66 -   61.66 pin_arm_a swage 1/1
-   59.91 -   62.91 pin_arm_b swage 2/3
-   63.26 -   66.26 pin_arm_a swage 1/0
-   65.08 -   68.08 pin_arm_b swage 2/2

## Stage 1, as set: 130.02 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   47.63 -   52.63 pin_arm_a lp 0/0
-   54.23 -   59.23 pin_arm_a lp 0/2
-   60.84 -   65.84 pin_arm_a lp 0/3
-   67.58 -   72.58 pin_arm_a lp 0/1
-   74.06 -   77.06 pin_arm_a swage 0/2
-   74.60 -   79.60 pin_arm_b lp 2/0
-   78.65 -   81.65 pin_arm_a swage 0/0
-   82.05 -   87.05 pin_arm_b lp 2/2
-   83.39 -   86.39 pin_arm_a swage 0/1
-   88.14 -   91.14 pin_arm_a swage 0/3
-   89.22 -   94.22 pin_arm_b lp 2/3
-   92.57 -   97.57 pin_arm_a lp 1/0
-   96.42 -  101.42 pin_arm_b lp 2/1
-   99.43 -  104.43 pin_arm_a lp 1/2
-  101.42 -  104.42 pin_arm_b swage 2/1
-  105.56 -  110.56 pin_arm_b lp 1/3
-  105.96 -  108.96 pin_arm_a swage 2/0
-  110.56 -  115.56 pin_arm_a lp 1/1
-  112.77 -  115.77 pin_arm_b swage 2/3
-  115.56 -  118.56 pin_arm_a swage 1/1
-  117.94 -  120.94 pin_arm_b swage 2/2
-  120.15 -  123.15 pin_arm_a swage 1/2
-  123.65 -  126.65 pin_arm_b swage 1/3
-  125.01 -  128.01 pin_arm_a swage 1/0

## Stage 2, free: 69.23 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    1.45 -    6.45 pin_arm_a lp 4/0
-    2.38 -    7.38 pin_arm_b lp 5/0
-    8.79 -   13.79 pin_arm_b lp 4/2
-    8.96 -   13.96 pin_arm_a lp 3/0
-   16.17 -   21.17 pin_arm_b lp 5/2
-   16.48 -   21.48 pin_arm_a lp 3/2
-   23.34 -   28.34 pin_arm_b lp 5/3
-   23.45 -   28.45 pin_arm_a lp 3/3
-   29.92 -   34.92 pin_arm_a lp 3/1
-   30.46 -   35.46 pin_arm_b lp 4/3
-   34.92 -   37.92 pin_arm_a swage 3/1
-   36.63 -   41.63 pin_arm_b lp 5/1
-   39.52 -   44.52 pin_arm_a lp 4/1
-   41.63 -   44.63 pin_arm_b swage 5/1
-   44.52 -   47.52 pin_arm_a swage 4/1
-   45.81 -   48.81 pin_arm_b swage 4/3
-   48.94 -   51.94 pin_arm_a swage 3/3
-   50.55 -   53.55 pin_arm_b swage 5/0
-   54.08 -   57.08 pin_arm_a swage 3/0
-   54.96 -   57.96 pin_arm_b swage 4/2
-   59.66 -   62.66 pin_arm_b swage 5/3
-   60.58 -   63.58 pin_arm_a swage 3/2
-   64.78 -   67.78 pin_arm_a swage 4/0
-   64.83 -   67.83 pin_arm_b swage 5/2

## Stage 2, as set: 114.29 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   32.43 -   37.43 pin_arm_a lp 3/0
-   39.94 -   44.94 pin_arm_a lp 3/2
-   46.91 -   51.91 pin_arm_a lp 3/3
-   53.39 -   58.39 pin_arm_a lp 3/1
-   57.81 -   62.81 pin_arm_b lp 5/0
-   58.39 -   61.39 pin_arm_a swage 3/1
-   63.45 -   66.45 pin_arm_a swage 3/0
-   65.26 -   70.26 pin_arm_b lp 5/2
-   68.96 -   71.96 pin_arm_a swage 3/2
-   72.43 -   77.43 pin_arm_b lp 5/3
-   75.32 -   80.32 pin_arm_a lp 4/0
-   79.56 -   84.56 pin_arm_b lp 5/1
-   82.63 -   87.63 pin_arm_a lp 4/2
-   84.56 -   87.56 pin_arm_b swage 5/1
-   88.73 -   93.73 pin_arm_b lp 4/3
-   89.48 -   92.48 pin_arm_a swage 3/3
-   93.91 -   98.91 pin_arm_a lp 4/1
-   95.47 -   98.47 pin_arm_b swage 5/0
-   98.91 -  101.91 pin_arm_a swage 4/1
-   99.88 -  102.88 pin_arm_b swage 4/2
-  104.28 -  107.28 pin_arm_a swage 4/3
-  104.58 -  107.58 pin_arm_b swage 5/3
-  109.75 -  112.75 pin_arm_b swage 5/2
-  109.93 -  112.93 pin_arm_a swage 4/0

## Stage 3, free: 69.87 s

Each step's process (s from the stage's opening; lp = locate and pin):

-    2.29 -    7.29 pin_arm_a lp 7/0
-    2.80 -    7.80 pin_arm_b lp 8/0
-    9.00 -   14.00 pin_arm_b lp 7/2
-    9.67 -   14.67 pin_arm_a lp 6/0
-   15.98 -   20.98 pin_arm_b lp 7/3
-   17.05 -   22.05 pin_arm_a lp 6/2
-   22.48 -   27.48 pin_arm_b lp 8/2
-   23.91 -   28.91 pin_arm_a lp 7/1
-   28.91 -   31.91 pin_arm_a swage 7/1
-   29.22 -   34.22 pin_arm_b lp 8/3
-   33.32 -   38.32 pin_arm_a lp 6/3
-   35.92 -   38.92 pin_arm_b swage 7/3
-   40.60 -   45.60 pin_arm_b lp 8/1
-   40.69 -   45.69 pin_arm_a lp 6/1
-   45.60 -   48.60 pin_arm_b swage 8/1
-   45.69 -   48.69 pin_arm_a swage 6/1
-   50.24 -   53.24 pin_arm_b swage 8/2
-   50.66 -   53.66 pin_arm_a swage 7/0
-   54.83 -   57.83 pin_arm_a swage 6/2
-   55.20 -   58.20 pin_arm_b swage 7/2
-   59.40 -   62.40 pin_arm_b swage 8/0
-   59.80 -   62.80 pin_arm_a swage 6/3
-   64.66 -   67.66 pin_arm_b swage 8/3
-   65.51 -   68.51 pin_arm_a swage 6/0

## Stage 3, as set: 124.12 s

Each step's process (s from the stage's opening; lp = locate and pin):

-   43.00 -   48.00 pin_arm_a lp 7/0
-   48.00 -   53.00 pin_arm_b lp 7/2
-   54.98 -   59.98 pin_arm_b lp 7/3
-   59.98 -   64.98 pin_arm_a lp 7/1
-   64.98 -   67.98 pin_arm_b swage 7/3
-   67.63 -   72.63 pin_arm_a lp 6/0
-   69.97 -   72.97 pin_arm_b swage 7/2
-   75.01 -   80.01 pin_arm_a lp 6/2
-   78.77 -   83.77 pin_arm_b lp 8/0
-   81.87 -   84.87 pin_arm_a swage 7/1
-   85.76 -   90.76 pin_arm_b lp 8/2
-   86.28 -   91.28 pin_arm_a lp 6/3
-   92.50 -   97.50 pin_arm_b lp 8/3
-   93.66 -   98.66 pin_arm_a lp 6/1
-   98.66 -  101.66 pin_arm_a swage 6/1
-   99.49 -  104.49 pin_arm_b lp 8/1
-  103.62 -  106.62 pin_arm_a swage 7/0
-  104.49 -  107.49 pin_arm_b swage 8/1
-  107.79 -  110.79 pin_arm_a swage 6/2
-  109.23 -  112.23 pin_arm_b swage 8/0
-  112.76 -  115.76 pin_arm_a swage 6/3
-  114.22 -  117.22 pin_arm_b swage 8/2
-  118.47 -  121.47 pin_arm_a swage 6/0
-  118.96 -  121.96 pin_arm_b swage 8/3
