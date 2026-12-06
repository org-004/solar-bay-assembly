# rover_cell_v13, bay 0: the pin side's floor per stage (s); R2: any arm at any hole (the rover indexes the tube); 4 pin arms (pin_arm_d = pin_arm_c's twin, unplaced); index 0.0 s; every pin-arm move 0 s

Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, deterministic limit 60.

| stage | modules (slot) | module sets end | free | as set | indexes free; as set (offsets) | busiest arm, last step (free) | process: most one arm must do | process: total / arms |
|---|---|---|---:|---:|---|---|---:|---:|
| 1 | 0 (0), 1 (1), 2 (2) | 0: 45.76, 1: 94.25, 2: 77.01 | 32.45, bound 27.43, gap 5.02 | 117.61 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 24 s process; last step pin_arm_c swage 0/2 | 0.00 (pin_arm_a) | 24.00 |
| 2 | 3 (0), 4 (1), 5 (2) | 3: 15.22, 4: 66.98, 5: 46.50 | 32.45, bound 27.43, gap 5.02 | 90.34 (proven) | 4; 4 (-2,-1,+1; -2,-1,+1) | pin_arm_a 24 s process; last step pin_arm_c swage 3/2 | 0.00 (pin_arm_a) | 24.00 |
| 3 | 6 (1), 7 (2), 8 (3) | 6: 15.81, 7: 33.90, 8: 52.45 | 32.45, bound 27.43, gap 5.02 | 75.81 (proven) | 4; 4 (-1,+1,+2; -1,+1,+2) | pin_arm_a 24 s process; last step pin_arm_c swage 6/2 | 0.00 (pin_arm_a) | 24.00 |

Sum free: 97.35 (bound 82.28)

Sum as set: 283.76 (bound 283.76)

Sum process bound: 72.00

## Reach used (arm: holes by slot/hole and where its pose comes from)

- pin_arm_a: index +1 (plan at slot 1): 2/2 2/3; index +1 (plan at slot 2): 3/0 3/1; index +2 (plan at slot 1): 3/2 3/3; plan: 0/0 0/1 0/2 0/3 1/0 1/1 1/2 1/3 2/0 2/1
- pin_arm_b: checker: 1/3; index -1 (checker at slot 1): 0/3; index -1 (plan at slot 1): 0/2; index -1 (plan at slot 2): 1/0 1/1; index -2 (plan at slot 2): 0/0 0/1; plan: 1/2 2/0 2/1 2/2 2/3 3/0 3/1 3/2 3/3
- pin_arm_c: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3
- pin_arm_d: checker: 0/0 0/1 0/2 0/3 1/0 1/2 2/0 2/1 2/2 3/0 3/2; plan: 1/1 1/3 2/3 3/1 3/3

## Stage 1, free: 32.45 s (4 indexes)

-    0.37 -    5.37 pin_arm_a lp 2/0
-    0.37 -    5.37 pin_arm_b lp 0/0 [index -2 (plan at slot 2)]
-    0.37 -    5.37 pin_arm_c lp 1/0 [checker]
-    5.37 -   10.37 pin_arm_d lp 0/2 [checker]
-    6.06 -   11.06 pin_arm_c lp 2/2 [checker]
-    6.11 -   11.11 pin_arm_a lp 1/2
-   10.37 -   15.37 pin_arm_b lp 0/3 [index -1 (checker at slot 1)]
-   11.06 -   16.06 pin_arm_d lp 2/3
-   11.75 -   16.75 pin_arm_c lp 1/3
-   15.37 -   20.37 pin_arm_a lp 0/1
-   16.11 -   21.11 pin_arm_b lp 2/1
-   16.75 -   21.75 pin_arm_d lp 1/1
-   21.11 -   24.11 pin_arm_a swage 2/3 [index +1 (plan at slot 1)]
-   21.11 -   24.11 pin_arm_b swage 2/1
-   21.11 -   24.11 pin_arm_c swage 2/0 [checker]
-   21.75 -   24.75 pin_arm_d swage 1/1
-   24.80 -   27.80 pin_arm_b swage 2/2
-   24.84 -   27.84 pin_arm_a swage 1/3
-   25.44 -   28.44 pin_arm_c swage 0/1 [checker]
-   25.44 -   28.44 pin_arm_d swage 0/3 [checker]
-   28.50 -   31.50 pin_arm_b swage 0/0 [index -2 (plan at slot 2)]
-   28.58 -   31.58 pin_arm_a swage 1/2
-   29.13 -   32.13 pin_arm_c swage 0/2 [checker]
-   29.13 -   32.13 pin_arm_d swage 1/0 [checker]

## Stage 1, as set: 117.61 s (4 indexes)

-   45.76 -   50.76 pin_arm_d lp 0/0 [checker]
-   50.76 -   55.76 pin_arm_c lp 0/2 [checker]
-   55.76 -   60.76 pin_arm_b lp 0/3 [index -1 (checker at slot 1)]
-   60.76 -   65.76 pin_arm_c lp 0/1 [checker]
-   65.76 -   68.76 pin_arm_a swage 0/1
-   65.76 -   68.76 pin_arm_d swage 0/2 [checker]
-   69.45 -   72.45 pin_arm_d swage 0/0 [checker]
-   73.14 -   76.14 pin_arm_d swage 0/3 [checker]
-   77.01 -   82.01 pin_arm_c lp 2/0 [checker]
-   82.01 -   87.01 pin_arm_d lp 2/2 [checker]
-   87.01 -   92.01 pin_arm_a lp 2/3 [index +1 (plan at slot 1)]
-   92.01 -   97.01 pin_arm_c lp 2/1 [checker]
-   94.25 -   99.25 pin_arm_b lp 1/0 [index -1 (plan at slot 2)]
-   97.01 -  100.01 pin_arm_a swage 2/3 [index +1 (plan at slot 1)]
-   99.25 -  104.25 pin_arm_d lp 1/2 [checker]
-   99.98 -  102.98 pin_arm_b swage 2/2
-  103.67 -  106.67 pin_arm_b swage 2/0
-  104.25 -  109.25 pin_arm_a lp 1/3
-  109.25 -  114.25 pin_arm_d lp 1/1
-  109.98 -  112.98 pin_arm_a swage 2/1
-  114.25 -  117.25 pin_arm_a swage 1/0
-  114.25 -  117.25 pin_arm_b swage 1/2
-  114.25 -  117.25 pin_arm_c swage 1/3
-  114.25 -  117.25 pin_arm_d swage 1/1

## Stage 2, free: 32.45 s (4 indexes)

-    0.37 -    5.37 pin_arm_a lp 5/0
-    0.37 -    5.37 pin_arm_b lp 3/0 [index -2 (plan at slot 2)]
-    0.37 -    5.37 pin_arm_c lp 4/0 [checker]
-    5.37 -   10.37 pin_arm_d lp 3/2 [checker]
-    6.06 -   11.06 pin_arm_c lp 5/2 [checker]
-    6.11 -   11.11 pin_arm_a lp 4/2
-   10.37 -   15.37 pin_arm_b lp 3/3 [index -1 (checker at slot 1)]
-   11.06 -   16.06 pin_arm_d lp 5/3
-   11.75 -   16.75 pin_arm_c lp 4/3
-   15.37 -   20.37 pin_arm_a lp 3/1
-   16.11 -   21.11 pin_arm_b lp 5/1
-   16.75 -   21.75 pin_arm_d lp 4/1
-   21.11 -   24.11 pin_arm_a swage 5/3 [index +1 (plan at slot 1)]
-   21.11 -   24.11 pin_arm_b swage 5/1
-   21.11 -   24.11 pin_arm_c swage 5/0 [checker]
-   21.75 -   24.75 pin_arm_d swage 4/1
-   24.80 -   27.80 pin_arm_b swage 5/2
-   24.84 -   27.84 pin_arm_a swage 4/3
-   25.44 -   28.44 pin_arm_c swage 3/1 [checker]
-   25.44 -   28.44 pin_arm_d swage 3/3 [checker]
-   28.50 -   31.50 pin_arm_b swage 3/0 [index -2 (plan at slot 2)]
-   28.58 -   31.58 pin_arm_a swage 4/2
-   29.13 -   32.13 pin_arm_c swage 3/2 [checker]
-   29.13 -   32.13 pin_arm_d swage 4/0 [checker]

## Stage 2, as set: 90.34 s (4 indexes)

-   15.22 -   20.22 pin_arm_d lp 3/0 [checker]
-   20.22 -   25.22 pin_arm_a lp 3/2
-   25.22 -   30.22 pin_arm_d lp 3/3 [checker]
-   30.91 -   35.91 pin_arm_d lp 3/1 [checker]
-   36.60 -   39.60 pin_arm_d swage 3/2 [checker]
-   46.50 -   51.50 pin_arm_d lp 5/0 [checker]
-   52.19 -   55.19 pin_arm_d swage 3/1 [checker]
-   55.88 -   60.88 pin_arm_d lp 5/2 [checker]
-   60.88 -   65.88 pin_arm_b lp 5/3
-   66.62 -   69.62 pin_arm_c swage 3/0 [checker]
-   66.98 -   71.98 pin_arm_b lp 4/0 [index -1 (plan at slot 2)]
-   71.98 -   76.98 pin_arm_c lp 4/2 [checker]
-   72.67 -   77.67 pin_arm_a lp 5/1
-   76.98 -   81.98 pin_arm_d lp 4/3
-   77.67 -   80.67 pin_arm_c swage 5/2 [checker]
-   78.36 -   81.36 pin_arm_b swage 3/3 [index -1 (checker at slot 1)]
-   81.36 -   84.36 pin_arm_a swage 5/0
-   81.98 -   86.98 pin_arm_c lp 4/1
-   82.06 -   85.06 pin_arm_b swage 5/3
-   82.67 -   85.67 pin_arm_d swage 5/1 [checker]
-   86.98 -   89.98 pin_arm_a swage 4/2
-   86.98 -   89.98 pin_arm_b swage 4/0 [index -1 (plan at slot 2)]
-   86.98 -   89.98 pin_arm_c swage 4/1
-   86.98 -   89.98 pin_arm_d swage 4/3

## Stage 3, free: 32.45 s (4 indexes)

-    0.37 -    5.37 pin_arm_a lp 8/0 [index +1 (plan at slot 2)]
-    0.37 -    5.37 pin_arm_b lp 6/0 [index -1 (plan at slot 2)]
-    0.37 -    5.37 pin_arm_c lp 7/0 [checker]
-    5.37 -   10.37 pin_arm_d lp 6/2 [checker]
-    6.06 -   11.06 pin_arm_c lp 8/2 [checker]
-    6.11 -   11.11 pin_arm_a lp 7/2 [index +1 (plan at slot 1)]
-   10.37 -   15.37 pin_arm_b lp 6/3 [checker]
-   11.06 -   16.06 pin_arm_d lp 8/3
-   11.75 -   16.75 pin_arm_c lp 7/3
-   15.37 -   20.37 pin_arm_a lp 6/1
-   16.11 -   21.11 pin_arm_b lp 8/1
-   16.75 -   21.75 pin_arm_d lp 7/1 [checker]
-   21.11 -   24.11 pin_arm_a swage 8/3 [index +2 (plan at slot 1)]
-   21.11 -   24.11 pin_arm_b swage 8/1
-   21.11 -   24.11 pin_arm_c swage 8/0 [checker]
-   21.75 -   24.75 pin_arm_d swage 7/1 [checker]
-   24.80 -   27.80 pin_arm_b swage 8/2
-   24.84 -   27.84 pin_arm_a swage 7/3 [index +1 (plan at slot 1)]
-   25.44 -   28.44 pin_arm_c swage 6/1
-   25.44 -   28.44 pin_arm_d swage 6/3
-   28.50 -   31.50 pin_arm_b swage 6/0 [index -1 (plan at slot 2)]
-   28.58 -   31.58 pin_arm_a swage 7/2 [index +1 (plan at slot 1)]
-   29.13 -   32.13 pin_arm_c swage 6/2 [checker]
-   29.13 -   32.13 pin_arm_d swage 7/0 [checker]

## Stage 3, as set: 75.81 s (4 indexes)

-   15.81 -   20.81 pin_arm_b lp 6/0 [index -1 (plan at slot 2)]
-   20.81 -   25.81 pin_arm_c lp 6/2 [checker]
-   25.81 -   30.81 pin_arm_b lp 6/3 [checker]
-   30.81 -   35.81 pin_arm_a lp 6/1
-   33.90 -   38.90 pin_arm_b lp 7/0
-   35.81 -   38.81 pin_arm_a swage 6/1
-   35.81 -   38.81 pin_arm_c swage 6/0 [checker]
-   35.81 -   38.81 pin_arm_d swage 6/3
-   39.50 -   42.50 pin_arm_c swage 6/2 [checker]
-   39.54 -   44.54 pin_arm_a lp 7/2 [index +1 (plan at slot 1)]
-   44.54 -   49.54 pin_arm_b lp 7/3
-   49.54 -   54.54 pin_arm_c lp 7/1 [checker]
-   52.45 -   57.45 pin_arm_d lp 8/0 [checker]
-   54.54 -   57.54 pin_arm_a swage 7/2 [index +1 (plan at slot 1)]
-   54.54 -   57.54 pin_arm_c swage 7/1 [checker]
-   57.45 -   62.45 pin_arm_b lp 8/2
-   58.23 -   61.23 pin_arm_c swage 7/3
-   62.45 -   67.45 pin_arm_d lp 8/3
-   63.19 -   66.19 pin_arm_b swage 7/0
-   67.45 -   72.45 pin_arm_a lp 8/1 [index +1 (plan at slot 2)]
-   72.45 -   75.45 pin_arm_a swage 8/1 [index +1 (plan at slot 2)]
-   72.45 -   75.45 pin_arm_b swage 8/3
-   72.45 -   75.45 pin_arm_c swage 8/2 [checker]
-   72.45 -   75.45 pin_arm_d swage 8/0 [checker]
