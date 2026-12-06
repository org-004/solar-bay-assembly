# rover_cell_v13, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 3 pin arms; index 0.0 s; every pin-arm move 0 s

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 2 workers, interleaved, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 37.15, bound 27.45, gap 9.69 | 121.25 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 32 s process; last step pin_arm_a swage 0/0 | 0.00 (pin_arm_a) | 32.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 37.15, bound 27.45, gap 9.69 | 93.99 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 32 s process; last step pin_arm_a swage 3/0 | 0.00 (pin_arm_a) | 32.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 37.15, bound 27.76, gap 9.39 | 79.45 (proven) | 4; 4 (-1,+1,+2; -1,+1,+2) | pin_arm_a 32 s process; last step pin_arm_a swage 6/0 | 0.00 (pin_arm_a) | 32.00 |

Sum free: 111.44 (bound 82.67)

Sum as set: 294.69 (bound 294.69)

Sum process bound: 96.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; index +1 (plan at slot 2): 3/0 3/1; index +2 (plan at slot 1): 3/2 3/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 37.15 s (4 indexes)

-    0.37 -    5.37 pin_arm_a lp 0/0
-    0.37 -    5.37 pin_arm_b lp 1/0 [index -1 (plan at slot 2)]
-    0.37 -    5.37 pin_arm_c lp 2/0 [checker]
-    6.06 -   11.06 pin_arm_c lp 1/2 [checker]
-    6.11 -   11.11 pin_arm_a lp 2/2 [index +1 (plan at slot 1)]
-    6.11 -   11.11 pin_arm_b lp 0/2 [index -1 (plan at slot 1)]
-   11.75 -   16.75 pin_arm_c lp 1/3
-   11.84 -   16.84 pin_arm_a lp 0/3
-   11.84 -   16.84 pin_arm_b lp 2/3
-   17.44 -   22.44 pin_arm_c lp 2/1 [checker]
-   17.58 -   22.58 pin_arm_a lp 0/1
-   17.58 -   22.58 pin_arm_b lp 1/1 [index -1 (plan at slot 2)]
-   22.44 -   25.44 pin_arm_c swage 2/1 [checker]
-   22.58 -   25.58 pin_arm_a swage 0/1
-   22.58 -   25.58 pin_arm_b swage 1/1 [index -1 (plan at slot 2)]
-   26.13 -   29.13 pin_arm_c swage 1/2 [checker]
-   26.27 -   29.27 pin_arm_b swage 2/0
-   26.31 -   29.31 pin_arm_a swage 0/2
-   29.97 -   32.97 pin_arm_b swage 1/0 [index -1 (plan at slot 2)]
-   30.05 -   33.05 pin_arm_a swage 0/3
-   30.05 -   33.05 pin_arm_c swage 1/3
-   33.66 -   36.66 pin_arm_b swage 2/2
-   33.74 -   36.74 pin_arm_c swage 2/3
-   33.78 -   36.78 pin_arm_a swage 0/0

## Stage 1, as set: 121.25 s (4 indexes)

-   45.76 -   50.76 pin_arm_b lp 0/0 [index -2 (plan at slot 2)]
-   50.76 -   55.76 pin_arm_a lp 0/2
-   56.50 -   61.50 pin_arm_a lp 0/3
-   61.50 -   66.50 pin_arm_b lp 0/1 [index -2 (plan at slot 2)]
-   67.23 -   70.23 pin_arm_b swage 0/3 [index -1 (checker at slot 1)]
-   70.93 -   73.93 pin_arm_b swage 0/2 [index -1 (plan at slot 1)]
-   74.62 -   77.62 pin_arm_b swage 0/1 [index -2 (plan at slot 2)]
-   77.01 -   82.01 pin_arm_a lp 2/0
-   82.74 -   87.74 pin_arm_a lp 2/2 [index +1 (plan at slot 1)]
-   88.48 -   93.48 pin_arm_a lp 2/3 [index +1 (plan at slot 1)]
-   93.48 -   98.48 pin_arm_c lp 2/1 [checker]
-   94.25 -   99.25 pin_arm_a lp 1/0
-   98.48 -  101.48 pin_arm_b swage 2/2
-   99.25 -  104.25 pin_arm_c lp 1/2 [checker]
-   99.98 -  102.98 pin_arm_a swage 0/0
-  103.72 -  106.72 pin_arm_a swage 2/1
-  104.25 -  109.25 pin_arm_b lp 1/3 [checker]
-  104.94 -  107.94 pin_arm_c swage 2/3
-  108.63 -  111.63 pin_arm_c swage 2/0 [checker]
-  109.25 -  114.25 pin_arm_a lp 1/1
-  114.25 -  117.25 pin_arm_b swage 1/2
-  114.25 -  117.25 pin_arm_c swage 1/1
-  114.98 -  117.98 pin_arm_a swage 1/3
-  117.94 -  120.94 pin_arm_c swage 1/0 [checker]

## Stage 2, free: 37.15 s (4 indexes)

-    0.37 -    5.37 pin_arm_a lp 3/0
-    0.37 -    5.37 pin_arm_b lp 4/0 [index -1 (plan at slot 2)]
-    0.37 -    5.37 pin_arm_c lp 5/0 [checker]
-    6.06 -   11.06 pin_arm_c lp 4/2 [checker]
-    6.11 -   11.11 pin_arm_a lp 5/2 [index +1 (plan at slot 1)]
-    6.11 -   11.11 pin_arm_b lp 3/2 [index -1 (plan at slot 1)]
-   11.75 -   16.75 pin_arm_c lp 4/3
-   11.84 -   16.84 pin_arm_a lp 3/3
-   11.84 -   16.84 pin_arm_b lp 5/3
-   17.44 -   22.44 pin_arm_c lp 5/1 [checker]
-   17.58 -   22.58 pin_arm_a lp 3/1
-   17.58 -   22.58 pin_arm_b lp 4/1 [index -1 (plan at slot 2)]
-   22.44 -   25.44 pin_arm_c swage 5/1 [checker]
-   22.58 -   25.58 pin_arm_a swage 3/1
-   22.58 -   25.58 pin_arm_b swage 4/1 [index -1 (plan at slot 2)]
-   26.13 -   29.13 pin_arm_c swage 4/2 [checker]
-   26.27 -   29.27 pin_arm_b swage 5/0
-   26.31 -   29.31 pin_arm_a swage 3/2
-   29.97 -   32.97 pin_arm_b swage 4/0 [index -1 (plan at slot 2)]
-   30.05 -   33.05 pin_arm_a swage 3/3
-   30.05 -   33.05 pin_arm_c swage 4/3
-   33.66 -   36.66 pin_arm_b swage 5/2
-   33.74 -   36.74 pin_arm_c swage 5/3
-   33.78 -   36.78 pin_arm_a swage 3/0

## Stage 2, as set: 93.99 s (4 indexes)

-   15.22 -   20.22 pin_arm_a lp 3/0
-   20.22 -   25.22 pin_arm_c lp 3/2 [checker]
-   25.22 -   30.22 pin_arm_b lp 3/3 [index -1 (checker at slot 1)]
-   30.22 -   35.22 pin_arm_a lp 3/1
-   35.22 -   38.22 pin_arm_a swage 3/1
-   35.22 -   38.22 pin_arm_b swage 3/2 [index -1 (plan at slot 1)]
-   35.22 -   38.22 pin_arm_c swage 3/3 [checker]
-   38.91 -   41.91 pin_arm_c swage 3/0 [checker]
-   46.50 -   51.50 pin_arm_a lp 5/0
-   51.50 -   56.50 pin_arm_b lp 5/2
-   56.50 -   61.50 pin_arm_a lp 5/3 [index +1 (plan at slot 1)]
-   61.50 -   66.50 pin_arm_c lp 5/1 [checker]
-   66.50 -   69.50 pin_arm_b swage 5/0
-   66.50 -   69.50 pin_arm_c swage 5/1 [checker]
-   66.98 -   71.98 pin_arm_a lp 4/0
-   70.19 -   73.19 pin_arm_c swage 5/3
-   71.98 -   76.98 pin_arm_b lp 4/2
-   72.72 -   75.72 pin_arm_a swage 5/2 [index +1 (plan at slot 1)]
-   76.98 -   81.98 pin_arm_c lp 4/3
-   81.98 -   86.98 pin_arm_a lp 4/1
-   86.98 -   89.98 pin_arm_b swage 4/0 [index -1 (plan at slot 2)]
-   86.98 -   89.98 pin_arm_c swage 4/1
-   87.72 -   90.72 pin_arm_a swage 4/3
-   90.67 -   93.67 pin_arm_c swage 4/2 [checker]

## Stage 3, free: 37.15 s (4 indexes)

-    0.37 -    5.37 pin_arm_a lp 6/0
-    0.37 -    5.37 pin_arm_b lp 7/0
-    0.37 -    5.37 pin_arm_c lp 8/0 [checker]
-    6.06 -   11.06 pin_arm_c lp 7/2 [checker]
-    6.11 -   11.11 pin_arm_a lp 8/2 [index +2 (plan at slot 1)]
-    6.11 -   11.11 pin_arm_b lp 6/2
-   11.75 -   16.75 pin_arm_c lp 7/3
-   11.84 -   16.84 pin_arm_a lp 6/3
-   11.84 -   16.84 pin_arm_b lp 8/3
-   17.44 -   22.44 pin_arm_c lp 8/1
-   17.58 -   22.58 pin_arm_a lp 6/1
-   17.58 -   22.58 pin_arm_b lp 7/1
-   22.44 -   25.44 pin_arm_c swage 8/1
-   22.58 -   25.58 pin_arm_a swage 6/1
-   22.58 -   25.58 pin_arm_b swage 7/1
-   26.13 -   29.13 pin_arm_c swage 7/2 [checker]
-   26.27 -   29.27 pin_arm_b swage 8/0
-   26.31 -   29.31 pin_arm_a swage 6/2
-   29.97 -   32.97 pin_arm_b swage 7/0
-   30.05 -   33.05 pin_arm_a swage 6/3
-   30.05 -   33.05 pin_arm_c swage 7/3
-   33.66 -   36.66 pin_arm_b swage 8/2
-   33.74 -   36.74 pin_arm_c swage 8/3
-   33.78 -   36.78 pin_arm_a swage 6/0

## Stage 3, as set: 79.45 s (4 indexes)

-   15.81 -   20.81 pin_arm_b lp 6/0 [index -1 (plan at slot 2)]
-   21.55 -   26.55 pin_arm_b lp 6/2
-   26.55 -   31.55 pin_arm_c lp 6/3
-   32.23 -   37.23 pin_arm_c lp 6/1
-   33.90 -   38.90 pin_arm_b lp 7/0
-   37.23 -   40.23 pin_arm_c swage 6/1
-   38.90 -   43.90 pin_arm_a lp 7/2 [index +1 (plan at slot 1)]
-   40.92 -   43.92 pin_arm_c swage 6/3
-   43.90 -   48.90 pin_arm_b lp 7/3
-   44.64 -   47.64 pin_arm_a swage 6/0
-   48.37 -   51.37 pin_arm_a swage 6/2
-   48.90 -   53.90 pin_arm_c lp 7/1 [checker]
-   52.45 -   57.45 pin_arm_a lp 8/0 [index +1 (plan at slot 2)]
-   57.45 -   62.45 pin_arm_c lp 8/2 [checker]
-   58.19 -   61.19 pin_arm_a swage 7/3 [index +1 (plan at slot 1)]
-   61.92 -   64.92 pin_arm_a swage 7/0
-   62.45 -   67.45 pin_arm_b lp 8/3
-   63.14 -   66.14 pin_arm_c swage 7/2 [checker]
-   67.45 -   72.45 pin_arm_a lp 8/1 [index +1 (plan at slot 2)]
-   68.58 -   71.58 pin_arm_b swage 7/1
-   72.45 -   75.45 pin_arm_c swage 8/3
-   73.19 -   76.19 pin_arm_b swage 8/0
-   73.92 -   76.92 pin_arm_a swage 8/2 [index +2 (plan at slot 1)]
-   76.14 -   79.14 pin_arm_c swage 8/1
