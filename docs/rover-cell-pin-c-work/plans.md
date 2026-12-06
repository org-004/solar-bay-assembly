# Plans of task 244: cycle_s, stage spans per bay, early swages (analyze.py spans)

Screens: bay 0 alone (--bays 1), 9 modules, seed 1. Finalists: three bays (--bays 3), seeds 1 and 2. All on main f0e815b (planner unchanged since 3bb4d61); path_tries 16, --threads 4, one planner at a time.

```
rover_cell_v13_c31_b1_s1.json | incomplete (the plan's fault is in its log)
rover_cell_v13_c3_b1_s1.json | incomplete (the plan's fault is in its log)
rover_cell_v13_d1_b1_s1.json | cycle_s 417.09 | bays 1 | stage spans 154.2/114.8/121.1 | swages before the last pin: 0
rover_cell_v13_d2_b1_s1.json | cycle_s 432.36 | bays 1 | stage spans 152.1/116.4/136.7 | swages before the last pin: 0
rover_cell_v13_e2_b1_s1.json | cycle_s 425.23 | bays 1 | stage spans 149.6/114.1/134.5 | swages before the last pin: 0
rover_cell_v13_e2_m8_b1_s1.json | cycle_s 413.34 | bays 1 | stage spans 148.7/118.1/119.4 | swages before the last pin: 0
rover_cell_v13_g2_b1_s1.json | incomplete (the plan's fault is in its log)
rover_cell_v13_g3_b1_s1.json | incomplete (the plan's fault is in its log)
rover_cell_v13_g_b1_s1.json | incomplete (the plan's fault is in its log)
rover_cell_v13_nb_b1_s1.json | cycle_s 421.53 | bays 1 | stage spans 149.6/114.1/130.7 | swages before the last pin: 0
rover_cell_v13_b3_s1.json | cycle_s 414.51 | bays 3 | stage spans 149.8/114.0/127.6 ; 144.1/117.6/129.1 ; 144.1/116.9/126.0 | swages before the last pin: 0
rover_cell_v13_b3_s2.json | cycle_s 414.75 | bays 3 | stage spans 151.4/114.1/129.7 ; 145.3/115.1/127.3 ; 144.6/116.1/126.3 | swages before the last pin: 0
rover_cell_v13_f_b3_s1.json | cycle_s 408.87 | bays 3 | stage spans 149.6/115.0/122.6 ; 143.8/118.6/122.6 ; 143.8/117.8/118.4 | swages before the last pin: 0
rover_cell_v13_f_b3_s2.json | cycle_s 411.27 | bays 3 | stage spans 151.8/116.2/125.0 ; 145.7/117.3/120.8 ; 145.0/118.2/119.5 | swages before the last pin: 0
rover_cell_v13_f_m8_b3_s1.json | cycle_s 377.00 | bays 3 | stage spans 148.7/119.0/89.9 ; 143.1/117.9/88.6 ; 144.4/117.5/87.5 | swages before the last pin: 0
rover_cell_v13_f_m8_b3_s2.json | cycle_s 380.11 | bays 3 | stage spans 150.0/120.1/91.3 ; 144.4/119.2/89.2 ; 144.4/119.3/87.9 | swages before the last pin: 0
rover_cell_v13_m8_b3_s1.json | cycle_s 377.11 | bays 3 | stage spans 149.1/118.0/90.5 ; 143.3/117.0/90.0 ; 144.6/116.5/87.9 | swages before the last pin: 0
rover_cell_v13_m8_b3_s2.json | cycle_s 377.86 | bays 3 | stage spans 150.2/118.1/90.6 ; 144.3/117.2/88.8 ; 144.4/117.3/88.2 | swages before the last pin: 0
```

Faults of the plans that did not complete (the plan's log):

```
rover_cell_v13_c31_b1_s1.log:fault: the schedule is blocked: no arm's next step may start; pin_arm_a's step 158 (swage 7/1) waits for step 157 (pin 7/1), not yet placed; pin_arm_b's step 156 (locate 7/1) waits for step 155 (pin 7/3), not yet placed; pin_arm_c's step 155 (pin 7/3) waits after another block, not yet placed
rover_cell_v13_g2_b1_s1.log:fault: step 109 pin_arm_a: move from swage 3/0 retreat to locate 4/0 approach not found: not found within 640000 iterations
rover_cell_v13_g2_b1_s1.log:fault: the schedule was not built: not every move was found
rover_cell_v13_c3_b1_s1.log:fault: the schedule is blocked: no arm's next step may start; pin_arm_a's step 158 (swage 7/1) waits for step 157 (pin 7/1), not yet placed; pin_arm_b's step 156 (locate 7/1) waits for step 155 (pin 7/3), not yet placed; pin_arm_c's step 155 (pin 7/3) waits after another block, not yet placed
rover_cell_v13_g3_b1_s1.log:fault: the schedule is blocked: no arm's next step may start; module_arm's step 70 (take rail 5) waits for the tube's move to stage 2; pin_arm_a's step 21 (locate 0/0) waits for step 19 (set module 0), not yet placed; pin_arm_b's step 37 (locate 2/0) waits for step 35 (set module 2), not yet placed; bolt_arm's step 76 (bolt rail 5) waits for the tube's move to stage 2; 
rover_cell_v13_g_b1_s1.log:fault: step 51 pin_arm_a: move from swage 0/0 retreat to locate 1/0 approach not found: not found within 640000 iterations
rover_cell_v13_g_b1_s1.log:fault: step 109 pin_arm_a: move from swage 3/0 retreat to locate 4/0 approach not found: not found within 640000 iterations
rover_cell_v13_g_b1_s1.log:fault: the schedule was not built: not every move was found
```

Checks (check_layout, C16) and planner wall times, in the order run (one at a time):

```
rover_cell_v13_nb bays=1 seed=1 rc=0 wall=456s
rover_cell_v13_c3 bays=1 seed=1 rc=1 wall=388s
rover_cell_v13_c31 bays=1 seed=1 rc=1 wall=362s
rover_cell_v13_d1 bays=1 seed=1 rc=0 wall=401s
rover_cell_v13_d2 bays=1 seed=1 rc=0 wall=427s
rover_cell_v13_e2 bays=1 seed=1 rc=2 wall=0s
rover_cell_v13_e2_m8 bays=1 seed=1 rc=2 wall=0s
rover_cell_v13_e2 bays=1 seed=1 rc=0 wall=516s
rover_cell_v13_e2_m8 bays=1 seed=1 rc=0 wall=321s
check rover_cell_v13_e2 rc=0 pass=1058 fail=0
check rover_cell_v13_e2_m8 rc=0 pass=985 fail=0
check rover_cell_v13_f rc=0 pass=1058 fail=0
check rover_cell_v13_f_m8 rc=0 pass=985 fail=0
rover_cell_v13_f bays=3 seed=1 rc=0 wall=664s
rover_cell_v13_f_m8 bays=3 seed=1 rc=0 wall=647s
rover_cell_v13 bays=3 seed=1 rc=0 wall=857s
rover_cell_v13_m8 bays=3 seed=1 rc=0 wall=651s
rover_cell_v13_f bays=3 seed=2 rc=0 wall=714s
rover_cell_v13_f_m8 bays=3 seed=2 rc=0 wall=614s
rover_cell_v13 bays=3 seed=2 rc=0 wall=982s
rover_cell_v13_m8 bays=3 seed=2 rc=0 wall=599s
check rover_cell_v13_g rc=0 pass=1058 fail=0
check rover_cell_v13_g_m8 rc=0 pass=985 fail=0
rover_cell_v13_g bays=1 seed=1 rc=1 wall=470s
rover_cell_v13_g2 bays=1 seed=1 rc=1 wall=915s
rover_cell_v13_g3 bays=1 seed=1 rc=1 wall=898s
check rover_cell_v13_nb rc=0 pass=1056 fail=0
check rover_cell_v13_nb_m8 rc=0 pass=983 fail=0
check rover_cell_v13_c3 rc=0 pass=1058 fail=0
check rover_cell_v13_c3_m8 rc=0 pass=985 fail=0
check rover_cell_v13_c31_m8 rc=0 pass=985 fail=0
check rover_cell_v13_d1 rc=0 pass=1058 fail=0
check rover_cell_v13_d1_m8 rc=0 pass=985 fail=0
check rover_cell_v13_d2 rc=0 pass=1058 fail=0
check rover_cell_v13_d2_m8 rc=0 pass=985 fail=0
check rover_cell_v13_g2 rc=0 pass=1058 fail=0
check rover_cell_v13_g2_m8 rc=0 pass=985 fail=0
check rover_cell_v13_g3 rc=0 pass=1058 fail=0
check rover_cell_v13_g3_m8 rc=0 pass=985 fail=0
check rover_cell_v13_c31 rc=0 pass=1058 fail=0 (run by hand before the queue)
```
