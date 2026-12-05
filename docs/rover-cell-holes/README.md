# The pin arms' holes split anew under take_ahead, per stage (run 212): none gains

Base: `rover_cell_v8_ta` (v35, chosen; 456.17 s at 9 modules, its twin `rover_cell_v8_ta_m8`
419.77 s at 8; mix (cycle_s 8 + cycle_s 9) / 17 = **51.53 s a module**). Lever: which pin arm
works which holes (locate, pin, swage), per stage, as layout data only (the `points` of the six
hole rows). Result: **a negative one.** The two pin arms share only the four holes on the one
rail between slots 1 and 2 of each stage, v35 already uses that rail, and every
other split of it plans slower or swages a module before its last pin is in. No stage's best
split shortens its bay-0 span by 3 s, so by the task's dead-end rule nothing else was planned
except v35 itself. Nothing was registered; no layout was added.

## What the arms reach (the checker decides the space)

Module m has holes 4m..4m+3, located h0,h2,h3,h1 and swaged h1,h3,h2,h0 (`bay/bay_hardware.h`).
Each stage puts three modules in slots 0-2 (stage 3: modules 6-8 in slots 1-3, offset −5.72 m).
`check_layout` on the candidates below (C16, 1,024 rows on v35):

- `pin_arm_b` (track `lo` 0.470 m) reaches no hole of slot 0 (h0 0.918, h1 1.072, h2 0.140,
  h3 0.310 m short) and only h2,h3 of slot 1 (h0 0.115, h1 0.284 m short).
- `pin_arm_a` (track `hi` −0.050 m) reaches only h0,h1 of slot 2: h2 is posed 0.020 m from
  `pin_arm_b`'s beam (limit 0.050), h3 is 0.072 m short; of slot 3, h0 0.020 m from the beam,
  h1 0.091, h2 0.542, h3 0.709 m short.

So in each stage only four holes can change arms: 6-9 (stage 1), 18-21 (stage 2), 26-29
(stage 3). Each stage's gating arm (208: `pin_arm_a` on modules 0,1 and 3,4; `pin_arm_b` on 7,8)
has no other hole either arm could take. **142's R5 (the light pin arm swages the heavy arm's
first module: 0, 3, 7) is out of reach in all three stages.**

## Why a move on the shared rail cannot gain

- A hole step waits for the module's previous hole step in the step list (`needs_of`), so a
  module's four locate-pins are serial whichever arm does them; the swages may run on both arms
  at once (`swage_after_pins`). Stage 1's path is module 1's set, then its four locate-pins
  (37.4 s), then two swages on each arm (14.2 s): v35's split already has that shape.
- A lent locate or pin (`borrowed_last`) goes after the owner's in-loop swages in the list, and
  the rule lets a swage wait only for the last pin *before it in the list*, so the owner swages
  before the lent pin is in. The planner and verifier accept that; the process does not
  (`bay/bay_hardware.h`: collars swaged once all four pins are in). `screen.py` flags it from the
  plan. To keep pins first, the arm that is lent a pin must swage the whole module, which for
  every shared-rail module means an arm that does not reach its other holes, or four serial
  swages.

## Candidates (bay 0, 9 modules, seed 1, `sample_s` 0.01, one-bay plans)

Stage spans: clamp or transfer end to the next transfer's start (`tools/time/stages.py`). A
candidate changes the stages its name lists; a stage it does not change keeps v35's span to
0.1 s (rows 6-9), as 208 found for orders. "Early swages" counts swages that start before the
module's last pin ends (`screen.py`).

| # | candidate (`make_splits.py` names) | holes moved | check (C16) | bay-0 stages 1/2/3 (s) | vs v35 (s) | bay 0 s | early swages | verdict |
|---|---|---|---|---|---|---:|---:|---|
| 0 | v35 (base) | - | 1,024 pass | 153.8/134.2/143.0 | 0/0/0 | 458.01 | 0 | base |
| 1 | s1r5+s2r5+s3r5 (142 R5) | swage 0-3, 12-15 to b; 30-31 to a | 81 fail: b 0.140-1.072 m short at modules 0, 3; a 7/3 0.072 m short, 7/2 0.020 m to b's beam | - | - | - | - | out of reach |
| 2 | s1h+s2h+s3h8 | swage 2-3, 14-15 to b; 32-33 to a | 65 fail: b 0/2, 0/3, 3/2, 3/3; a 8/1 0.091 m short, 8/0 0.020 m to beam | - | - | - | - | out of reach |
| 3 | s1s1b+s2s4b+s3s8a | swage 4-5, 16-17 to b; 32-35 to a | 73 fail: b 1/0, 1/1, 4/0, 4/1 (0.115, 0.284 m short); a 8/0-8/3 | - | - | - | - | out of reach |
| 4 | s1m1b+s2m4b+s3m8a | locate+pin 4-7, 16-19 to b; 32-35 to a | 104 fail: b 1/0, 1/1, 4/0, 4/1; a 8/0-8/3 | - | - | - | - | out of reach |
| 5 | s2r5s4b+s3r5h8 | swage 12-17 to b; 30-33 to a | 74 fail before the run was stopped: b 3/0-3/3, 4/0, 4/1; a 7/3 | - | - | - | - | out of reach |
| 6 | s1lp67b+s2lp1819b+s3lp2829a | locate+pin 6-7, 18-19 to b; 28-29 to a (off each gating arm) | 1,024 pass | 163.1/144.1/163.8 | +9.3/+9.9/+20.8 | 498.12 | 6 (modules 1, 4, 7) | loses; not a valid process |
| 7 | s1s67a+s2s1819a+s3lp29a | swage 6-7, 18-19 to a; locate+pin 29 to a (off b) | 1,024 pass | 162.1/141.1/141.8 | +8.3/+6.9/−1.2 | 472.05 | 2 (module 7: b's 7/3, 7/2 at 397.5 s, last pin 457.0 s) | stages 1-2 lose; stage 3 −1.2 s, under 3 s and not a valid process |
| 8 | s1lp89a+s2lp2021a+s3lp2829as | locate+pin 8-9, 20-21 to a, b swages all of 2, 5; locate+pin 28-29 to a, b swages all of 7 | 1,024 pass | 178.3/169.3/177.5 | +24.5/+35.1/+34.5 | 552.10 | 0 | loses |
| 9 | s3s2829b | swage 28-29 to b (nothing lent in stage 3) | 1,024 pass | 153.8/134.2/160.0 | 0/0/+17.0 | 475.04 | 0 | loses |

Best split per stage: v35's own in all three (best other: stage 1 +8.3 s, stage 2 +6.9 s,
stage 3 +17.0 s valid, −1.2 s invalid). So "the best split per stage combined" is v35.

## v35 in full (three bays, `sample_s` 0.01, every plan complete and verified)

| layout | seed | cycle_s 9 | cycle_s 8 | mix s/module | bay-0 stages 1/2/3 at 9 (s) |
|---|---:|---:|---:|---:|---|
| v35 `rover_cell_v8_ta` / `_m8` | 1 | 456.17 | 419.77 | 51.53 | 153.8/134.2/143.0 |
| v35 `rover_cell_v8_ta` / `_m8` | 2 | 453.93 | 419.13 | 51.36 | 154.7/134.4/141.8 |

Re-planned here at `6bfb481`: seed 1 is byte-identical to the committed `rover_cell/plans/rover_cell_v8_ta.json` and `rover_cell/plans/rover_cell_v8_ta_m8.json`; seed 2 repeats 206/208 (mix 51.36). Seed 2 moves bay 0's stage 3 by −1.2 s on v35 itself (141.8 s), the same as candidate 7's stage-3 figure: inside seed noise.

## The winning split

None. v35's rows stay as they are (the rows a later task keeps on whatever version is chosen):

| arm | kind | points |
|---|---|---|
| pin_arm_a | locate | 0-7,12-19,24-27 |
| pin_arm_b | locate | 8-11,20-23,28-35 |
| pin_arm_a | pin | 0-7,12-19,24-27 |
| pin_arm_b | pin | 8-11,20-23,28-35 |
| pin_arm_a | swage | 0-5,12-17,24-29 |
| pin_arm_b | swage | 6-11,18-23,30-35 |

What would move the pin side instead (not tried; out of this task's scope): the pin arms'
tracks or bases (b's `lo` 0.470 m and a's `hi` −0.050 m stop each arm 0.07-1.07 m short of the
other's holes, and a's carriage meets b's beam), or a third pin arm (142).

## Reproduce

```
python3 -I docs/rover-cell-holes/make_splits.py --list
python3 -I docs/rover-cell-holes/make_splits.py OUT s1lp67b+s2lp1819b+s3lp2829a s3s2829b ...
cd bazel-bin/layout/check_layout.runfiles/_main && LAYOUT_DIR=OUT ../../check_layout <name>
cd bazel-bin/layout/plan_layout.runfiles/_main
LAYOUT_DIR=OUT ../../plan_layout <name> --bays 1 --seed 1 --summary --out P.json
python3 -B docs/rover-cell-holes/screen.py P.json
```

Two checkers or planners at a time, `taskset` 2 cores each: a full check 3-4 min, a one-bay
plan 250-480 s, a three-bay plan 542-655 s.
