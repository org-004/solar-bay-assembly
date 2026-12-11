# Mixed runs of a line (run 295)

The program counts a layout only if it builds bays of 9 and bays of 8 with nothing in the cell
changed by hand between them. Line G (v48) and line H (v49) planned each bay type alone; the
six-bay run 9,9,9,8,8,8 planned but did not verify (run 290): at the change of type the module
arms' grippers ran into pallet modules.

## The fault and the fix

Each module arm takes from its own pallet (`layout/layout_line.h`). A pallet's `points` name the
takes in the order a run of one bay type makes them, and a bay's take `i` is the point
`BayRun::taken[b] + i` in its own layout's numbering. After three bays of 9 (module_arm_b 15
takes, module_arm_a 12) the twin's numbering, which assumes 4 and 4 a bay from the first,
put the 8-bay's takes at modules already gone and planned beside modules not there.

- `NameLineRunPoints` (`layout/layout_line.cc`): for a line's mixed run, both layouts' pallet
  points (and their module_take work) are named again in the order the run takes them, each
  pallet counting its own takes. Only names change; the layout files and the cell do not.
  `PlanRun` plans on the named layouts with the checker's steps of the layouts as read and the
  work points solved on the named ones; `VerifyRunWithReports` names them again from the
  files. Off a line, without pallet points, or for a run of one type nothing is named.
- `LineBeside` reads the other pallet's not-yet-taken points where the bay takes them
  (`taken` on), not at bay 0's indices, which after a change of type are the other type's.
- Arms that take no module plan beside the bay before's takes (`BayClock::taken_before`), not
  "taken less this bay's count", which undercounts after a 9.
- Test: `//layout:layout_line_test` (`LineG.MixedRunTakesEachPalletInTurn`).

Plans of one bay type are unchanged: their points are periodic over the first four bays, so
the names and `LineOnPallets` give what they gave; `score_layout --all` is row-for-row the same.

## Results

`docs/rover-cell-line-mixed/run_mixed.sh [layout]` plans 9,9,9,8,8,8 and 8,8,8,9,9,9 and keeps
each `plan_layout --summary` here; `python3 -I docs/rover-cell-line-mixed/six.py *.txt` reads
them. Changeover by the lane cell's method (run 206, `ChangeoverOf`): the interval of the first
bay of the new type less that type's steady interval in the same run. Every run exits 0:
planned and verified, 0 verify faults (each logs four "bay 1 put off 0.50 s" retries of the
bay join, as G's own plans do).

| | G (v48) | H (v49) | I (v50, run 303) | J (v51, run 304) | K (v52, run 319) | L (v53, run 331) | M (task 368) | N (task 385) | O (task 387) | P (task 409) |
|---|---|---|---|---|---|---|---|---|---|---|
| changeover 9 → 8 (9,9,9,8,8,8) | **+5.26 s** (132.75 − 127.49) | +5.58 s (133.49 − 127.91) | +6.25 s (120.82 − 114.57) | +7.10 s | +6.51 s | +4.00 s | +4.49 s | +4.67 s | +4.55 s | +5.64 s |
| changeover 8 → 9 (8,8,8,9,9,9) | **+1.29 s** (139.37 − 138.08) | +1.11 s (139.67 − 138.56) | −7.88 s (118.64 − 126.52) | −8.55 s | −4.51 s | −8.33 s | −8.95 s | −8.80 s | −5.32 s | −4.72 s |
| six bays 9,9,9,8,8,8, s a module (span / 51) | **15.52** (791.55 s) | 15.58 (794.56 s) | **14.38** (733.49 s) | **15.11** (770.54 s) | 15.22 (776.07 s) | 17.50 (892.74 s) | **17.04** (869.04 s) | **17.04** (869.25 s) | **16.71** (851.98 s) | **15.65** (798.12 s) |
| six bays 8,8,8,9,9,9, s a module | 16.25 (828.66 s) | 16.30 (831.38 s) | **14.59** (743.87 s) | 15.34 (782.19 s) | 15.30 (780.31 s) | 17.68 (901.80 s) | **17.19** (876.78 s) | **17.19** (876.81 s) | **16.65** (848.92 s) | **15.79** (805.08 s) |
| two-plan figure (scored) | 16.05 | 16.11 | **14.85** | 15.64 | 15.58 | 17.87 | 17.39 | 17.39 | 17.05 | 16.03 |
| least clearance / arm to arm | 0.0530 / 0.0531 m | 0.0530 / 0.0531 m | 0.0530 / 0.0532 m | 0.0530 / 0.0530 m | 0.0528 / 0.0534 m | 0.0525 / 0.0534 m | 0.0524 / 0.0534 m | 0.0529 / 0.0534 m | 0.0530 / 0.0534 m | 0.0528 / 0.0534 m |
| least joint margin | 8.65 deg | 8.65 deg | 8.65 deg | 5.00 deg | 8.65 deg | 10.00 deg | 10.00 deg | 10.00 deg | 10.00 deg | 8.65 deg |

Bay intervals, G, 9,9,9,8,8,8: 126.36 129.30 130.00 132.75 131.13 123.84 s;
8,8,8,9,9,9: 127.48 135.75 126.74 139.37 134.66 141.50 s. The steady intervals within one run
differ from the other run's by up to 8 s (9: 129.65 against 138.08), more than either
changeover: seed and join variance (planner quirks), so a changeover is known to a few seconds.
The six-bay figure 9,9,9,8,8,8 is 0.53 s a module under the two-plan figure; 8,8,8,9,9,9 is
0.20 over.

Line I (run 303) needed one more rule in the join (`PlanRun`, `layout/layout_bays_plan.cc`): in
8,8,8,9,9,9, bay 4's module_arm_b swung its last module (module 8, 595.4-598.4 s) over the rail
station after bay 5's tube had come in there (591.5-594.9 s): 33.5 mm into the tube. A verify fault
of an arm of the bay before against the later bay's tube, after that tube has started in, now puts
the later bay off whole (its tube and its arms) by 0.5 s and joins again (`LineTubeBay`; six
retries there). Both of I's runs then exit 0 with 0 verify faults. I's changeovers (+6.25 s,
−7.88 s) are within the seed and join variance named above.

Line J (run 304, 14 arms) is planned with `THREADS=1 docs/rover-cell-line-mixed/run_mixed.sh
rover_cell_line_j`: one planner thread keeps a plan within the machine's 6.4 GB (5.35 GB peak).
The result does not depend on the thread count. Each run takes about 40 minutes. Both exit 0 with
0 verify faults.

Line K (run 319, 10 arms: four rivet arms, each module held for its two tack rivets) is planned
the same way, about 17 minutes a run. Both exit 0 with 0 verify faults.

Line P (task 409, 10 arms: line K's module station, one KR 210 a pallet taking one module at a
time, with M's four KR 10 battery rivet arms and run 292's 3.3 s rivet set) is planned with three
threads, about 9 minutes a run. Both exit 0 with 0 verify faults.

Line Q (task 430: line P under task 423's shade canopy C1, the arms kept 50 mm below its roof and
its 3.45 m ceiling) is planned the same way, about 8 minutes a run: `999888` 135.14 s a bay
(15.899 s a module), `888999` 135.37 s (15.926; P 15.649 / 15.786). Both exit 0 with 0 verify
faults.

Line Q with SAXM cups (task 484: line Q with each module gripper on 16 Schmalz SAXM 100 bell cups,
the cups' box 1.003 x 0.448 m; its twin by task 464's `make_m8.py`) is planned the same way:
`999888` 135.77 s a bay (15.973 s a module), `888999` 135.69 s (15.964; Q 15.899 / 15.926 with its
twin before task 464). Both exit 0 with 0 verify faults.

The shaded line (task 493: line Q with SAXM cups without its canopy or the arms' 3.45 m ceiling) is
planned the same way: `999888` 133.26 s a bay (15.678 s a module), `888999` 134.27 s (15.796; Q with
SAXM cups 15.973 / 15.964). Both exit 0 with 0 verify faults.

Line L (run 331, 9 arms: one KR 210 setting a stop's two modules at once with a two-module
gripper) is planned the same way, about 17 minutes a run. Its one take row over both pallets
needed `NameLineRunPoints` to name a row that spans pallets (each take of a bay then finds its
module on the pallet of its gripper frame), and the verifier to judge each bay's pair by that
bay's own layout (module 7 is alone at 8, the second of a pair at 9). Both exit 0 with 0 verify
faults.

Line M (task 368, 9 arms: line L with four KR 10 R1100-2 rivet arms and the tack move during the
set, `line.rivet_move_early`) is planned the same way, about 14 minutes a run. Both exit 0 with 0
verify faults.
