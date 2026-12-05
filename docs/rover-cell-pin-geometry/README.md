# The pin side's geometry priced on v35: tracks, bases and a third pin arm (run 216)

Base: `rover_cell_v8_ta` (v35, chosen) and its twin `rover_cell_v8_ta_m8`: 456.17 s at 9
modules, 419.77 s at 8 (seed 1), mix (cycle_s 8 + cycle_s 9) / 17 = **51.53 s a module**
(seed 2: 453.93 / 419.13, 51.36). Lever: where the pin arms stand and run, and a third one.
**Result: a third KR 20 R1810-2 pin arm on platform b's deck gains 1.38 s a module at seed 1
and 1.56 at seed 2** (mix 50.15 / 49.80). The two existing arms on one beam lose 4.2 s a module
(seed 1), and pin_arm_b moved to platform b could not be planned. Nothing was registered: no file
under `rover_cell/layouts/`, no change to `rover_cell/versions.json` or a scorecard. The winner's
exact changes are in [winner.json](winner.json).

## Why two arms cannot gain, and why a third can

On v35 each stage's last module is set by module_arm_a and then pinned by one arm in series
(four locate-pins, about 28-37 s, `needs_of`). Its four swages follow on two arms, and the arms
go back to wait before the transfer. In every stage both pin arms finish within 3.5 s of each other
(stage 1: a 159.3 s, b 162.2 s; stage 2: 300.1 / 300.5; stage 3: 450.2 / 450.8; v35 bay 0,
seed 1), so the two arms are loaded to the end of each stage. Moving holes from one to the other
cannot shorten a stage by more than the 2.8-3.2 s that the gating arm lags behind the last set.
Longer reach (shared beam, an arm moved across) only allows other splits of the same work. A
third arm adds capacity. It reaches only the swages of the holes on its own side of the tube
(h1, h3, x +0.2 m), because the others fail the rover-offset and lane-gap rows (below).

## The geometries (`make_geometry.py`)

| shape | what moves or is added |
|---|---|
| `sb` both pin arms on one beam | pin_arm_a's beam runs the deck's length (5.70 m, y -2.85..2.85); a's track -2.60..+2.00, b's -2.00..+2.60 with `shares_beam_with: pin_arm_a`; b's own `beam` is a 55 mm guide on the beam's outer side (a copy of the beam fails the stowed-apart row, a strip on top fails "on the deck"). |
| `pb` pin_arm_b on platform b | pin_arm_b on platform b's deck at x +1.50 (rack b) on its own 5.7 m beam, its pin nest, lane, feeder and port there; pin_arm_a's track -2.60..+2.60 on a 5.7 m beam. |
| `c3` a third pin arm | `pin_arm_c` (`kr20_r1810_2`, pin_arm_a's tool and joint limits) on platform b's deck at x +1.507, z 0.65, yaw 90, appended last in `arms`. Its track runs -2.75..+2.60 on a 0.25 x 5.85 x 0.23 m beam at y -0.075. It waits at -2.75 at joints (0, -15, -130, -180, 100, 81.6) and stows at -2.0. Stock `pins_2` (rack b, pick at x 1.767, y -2.3), items `pin_lane_b` and `pin_feeder_b`, port `pin_magazines_b`, and a `pins_take` row (point 2). |

The c3 position was found by the checker and the planner. At x 1.53 the wait pose's link 2 is 0.031 m from
module_arm's beam (limit 0.050). At x 1.50 with pin_arm_a's own wait pose (0, 20, -110), the elbow
stands at z 0.90 and bolt_arm's carriage passes 0.0529 m from link 3 on its way to strap bolt 0,
so that move is not found (limit 0.053). Shoulder back 35 deg and elbow folded 20 deg more keep joint 3's family
and raise the elbow to z 1.37. Rack b's transit mass becomes 3,274 kg (v35 2,841; limit 13,608).

## Candidates

Check: `check_layout`, C16, rows passed / rows. Stage spans: bay 0, 9 modules, seed 1, one-bay
plan, `tools/time/stages.py`. Early swages: "steps" is run 212's
`docs/rover-cell-holes/screen.py` (a swage step that starts before the module's last pin). It flags
pin_arm_c's first swage of each bay, because that step's start includes its wait at the wait pose. "work" is
[screen.py](screen.py): a swage whose work at the hole starts before the last pin ends. It is 0 on every plan.

| # | candidate | split (holes h = 4 x module + hole) | check | bay-0 stages 1/2/3 (s) | vs v35 (s) | bay 0 s | early swages steps/work | verdict |
|---|---|---|---|---|---|---:|---|---|
| 0 | v35 | a: locate/pin 0-7,12-19,24-27, swage 0-5,12-17,24-29; b: the rest | 1,024/1,024 | 153.8/134.2/143.0 | - | 458.01 | 0/0 | base |
| 1 | sb:alla (probe) | a does every hole (tracks then -2.6..+1.0, -1.0..+2.6) | reach rows: a 0.109 m short at 8/3 | - | - | - | - | reach map |
| 2 | sb:allb (probe) | b does every hole | b 0.131 m short at 0/1, 3/1 | - | - | - | - | reach map |
| 3 | sb:r5 | 142 R5: b swages 0-3, 12-15; a 30-31 | 994/1,024: b's base 0.042 m into a's (waiting at -2.6) at 0/0, 0/1, 3/0, 3/1 | - | - | - | - | out |
| 4 | sb:lag | b swages 12 (3/0), a 30-31 | 1,023/1,024: b at 3/0 -0.051 m, rover across +100 / along -100 mm | - | - | - | - | out |
| 5 | sb:s3 | a swages 30 (7/2) too | 1,024/1,024 | 193.6/141.7/153.2 | +39.8/+7.5/+10.2 | 515.66 | 0/0 | loses: b waits 35.0 s for a to pass on the beam; b's moves +40.7 s over the model |
| 6 | pb:alla, pb:allb (probes, x 1.50) | one arm does every hole | 851/851 reach, clearance, approach | - | - | - | - | every hole nominal |
| 7 | pb:v35, pb:lag (x 1.50) | v35's split; sb:lag's | 1,027/1,036: b at h0/h2 (e.g. locate 2/0 0.0198 to 0 m, rover across -100 mm; lane 1,866 mm) | - | - | - | - | out |
| 8 | pb:side (x 1.50) | a every h0, h2; b every h1, h3 | 1,036/1,036 | not planned: a's link 3 0.0520 m from the rover's body at 7/0, 7/2 (0.053); bolt_arm to strap bolt 0 not found | - | - | - | out |
| 9 | c3:allc (probe, x 1.50) | c does every hole | 860/860 reach, clearance, approach | - | - | - | - | every hole nominal |
| 10 | c3:t1, t3, t4, t5 (x 1.50) | c swages incl. h0/h2 (1/2, 7/0, 7/2, 8/2) | 1,041-1,047/1,056: rover across ±100 mm, heading ±1 deg, lane 1,866 mm at c's h0/h2 (to 0 m) | - | - | - | - | out: c keeps to h1, h3 |
| 11 | c3:t6, t7 (x 1.50, a's wait) | c: 7,13,15,19,29,31,33,35 (t7: a also 30) | 1,056/1,056 | not planned: bolt_arm's way to strap bolt 0 (0.0529 m) | - | - | - | geometry moved |
| 12 | c3:t6 | as 11, final geometry | pass | blocked in stage 2: c parks at 3/3 until 4's pins, a may not reach 4/2 | - | - | - | out |
| 13 | c3:t8 | c: 7, 19, 29, 31 | pass | 151.0/135.7/140.5 | -2.8/+1.5/-2.5 | 454.32 | 1/0 | |
| 14 | c3:t10 | c: 7, 19, 25, 27, 33, 35 | pass | 151.0/135.7/139.3 | -2.8/+1.5/-3.7 | 453.12 | 1/0 | |
| 15 | c3:t11 | c: 7, 19, 33, 35 | pass | 151.0/135.7/139.8 | -2.8/+1.5/-3.2 | 453.61 | 1/0 | |
| 16 | **c3:t12** | c: 7, 19, 25, 27, 31, 33, 35 | 1,056/1,056; m8 983/983 | 151.0/135.7/133.0 | -2.8/+1.5/-10.0 | 446.79 | 1/0 | best at 9 |
| 17 | c3:t15 | c: 7, 13, 15, 25, 27, 31, 33, 35 | pass | 151.0/133.5/134.6 | -2.8/-0.7/-8.4 | 446.17 | 1/0 | = t12 within noise |
| 18 | c3:t16 | t12; at 8 also b swages 29 (7/1) | pass | as t12 | | | 1/0 | 8-module variant |
| 19 | **c3:t17** | t12; at 8 stage 3 as v35_m8 (c: 7, 19 only) | 1,056/1,056 at 9 | as t12 | | | 1/0 | **winner** |

"pass": `plan_layout` refuses a layout that fails a row, so a planned candidate passed every row.
Rows 1-11 used the geometry of their time (x 1.50, wait at -2.6 with pin_arm_a's wait pose; sb's
tracks to ±1.0 for the probes); the script now writes the final geometry.

## Full plans (three bays, `sample_s` 0.01, every plan complete and verified)

| layout | seed | cycle_s 9 | cycle_s 8 | mix s/module | vs v35 | bay-0 stages at 9 / at 8 (s) |
|---|---:|---:|---:|---:|---:|---|
| v35 | 1 | 456.17 | 419.77 | 51.53 | - | 153.8/134.2/143.0 / 152.8/139.4/104.4 |
| v35 | 2 | 453.93 | 419.13 | 51.36 | - | 154.7/134.4/141.8 / 153.9/139.4/104.8 |
| sb:s3 | 1 | 508.43 | 438.56 | 55.71 | +4.18 | 193.6/141.7/153.2 / 158.2/146.2/110.4 |
| sb:s3 | 2 | 501.32 | not planned (loses at 9) | - | - | 193.8/137.3/146.1 / - |
| c3:t12 | 1 | 439.44 | 417.18 | 50.39 | -1.14 | 151.0/135.7/133.0 / 150.0/136.0/107.9 |
| c3:t12 | 2 | 435.65 | 414.42 | 50.00 | -1.35 | 151.5/130.0/130.3 / 150.8/134.3/107.1 |
| c3:t16 (8 only) | 1 / 2 | as t12 | 415.31 / 413.59 | 50.28 / 49.96 | -1.25 / -1.39 | 8: 150.0/136.0/106.0 |
| **c3:t17** | 1 | 439.44 | 413.11 | **50.15** | **-1.38** | 151.0/135.7/133.0 / 150.0/136.0/103.9 |
| **c3:t17** | 2 | 435.65 | 410.97 | **49.80** | **-1.56** | 151.5/130.0/130.3 / 150.8/134.3/103.6 |

v35 re-planned at 4c31dc5: seed 1 byte-identical to the committed plans, seed 2 as runs 206/208/212.
t17's 9-module file is t12's under another name. Planned again under its own name at seeds 1 and 2, its
steps and arm segments are identical to t12's (439.44 / 435.65 s).
At 8 modules t12's own twin (make_m8) lengthens stage 3 (107.9 against 104.4 s): there pin_arm_c's
6/3 waits for pin_arm_b at module 7's rail, and pin_arm_a's 7/1, 7/0 and its return end the bay.
t17 gives stage 3 at 8 back to v35_m8's rows.

## The winner, at both types (seed 1 plans)

- Changes: [winner.json](winner.json), written by the script (the port's `unit`, `presents` and
  `per_bay` text were corrected after the plans; neither the checker nor the planner reads them). Append `pin_arm_c`, `pins_2`, `pin_lane_b`, `pin_feeder_b` and
  `pin_magazines_b`, then use these hole rows (locate and pin as v35 at both types):

| arm | swage at 9 | swage at 8 |
|---|---|---|
| pin_arm_a | 0-5,12-17,24,26,28-29 | 0-5,12-17,24-29 |
| pin_arm_b | 6,8-11,18,20-23,30,32,34 | 6,8-11,18,20-23,30-31 |
| pin_arm_c | 7,19,25,27,31,33,35 (1/3, 4/3, 6/1, 6/3, 7/3, 8/1, 8/3) | 7,19 |

- Margins (`plan_layout --margins`), at 9 / at 8: least clearance 0.0500 / 0.0500 m (each pin tool's
  nose at its own magazine nest, limit 0.050); work clearance 0.0187 / 0.0187 m (pin_arm_b's nose
  at a module's flange, limit 0.015); arms 0.0541 m (pin_arm_a link 5 to pin_arm_b link 3) /
  0.0532 m (pin_arm_a link 5 to module_arm_a's held module); pin_arm_c to bolt_arm 0.0546 m (link 3 to link 1); joint margin 6.00 deg (bolt_arm joint 3,
  limit 5.0), pin_arm_c 6.91 deg (joint 3, at its magazine). Transit mass rack a 3,419 kg, rack b
  3,274 kg (limit 13,608); rack b's stow envelope 0.0060 m along (pin_lane_b, as pin_lane on rack a).
- Who gates each stage (bay 1, `tools/time/account.py`). At 9: stage 1, pin_arm_a's four
  locate-pins of module 1, then pin_arm_b's swage 1/2. Stage 2, pin_arm_a (modules 3 and 4, 96.4 s).
  Stage 3, module_arm_a's sets of 7, 6 and 8, then pin_arm_b's locate-pins of module 8 (28.2 s), then
  pin_arm_c's swages 8/1, 8/3 and its return (16.6 s). At 8: stages 1 and 2 as at 9; stage 3,
  pin_arm_b's locate-pins of module 7 (35.1 s), then pin_arm_a's swages 7/1, 7/0 and its return
  (15.4 s).
- What is left: pin_arm_c's return to y -2.75 ends the bay at 9 (3.4 s). bay_out_when_clear, or a
  wait pose nearer the bay's end, was not tried.

## Reproduce

Every plan's stage spans, early swages and cycle_s: [plans.txt](plans.txt).

```
python3 -I docs/rover-cell-pin-geometry/make_geometry.py --list
python3 -I docs/rover-cell-pin-geometry/make_geometry.py OUT c3:t17 sb:s3 v35:v35
cd bazel-bin/layout/check_layout.runfiles/_main && LAYOUT_DIR=OUT ../../check_layout rover_cell_v8_ta_gc3_t17
cd bazel-bin/layout/plan_layout.runfiles/_main
LAYOUT_DIR=OUT ../../plan_layout rover_cell_v8_ta_gc3_t17 --seed 1 --summary --out P.json
python3 -B docs/rover-cell-pin-geometry/screen.py P.json
```

Two checkers or planners side by side, `taskset` 2 cores each, peak memory within 6.4 GB (no
OOM kill): a full check 2.5-7 min, a one-bay plan 270-480 s, a three-bay plan 430-1,090 s.
