# v39's module side made earlier: rails a stage early, the rail rack and the pallet moved (run 221)

Base: v39, `rover_cell_v11` (9 modules) and `rover_cell_v11_m8` (8), main at 5e1bc6c. Mix =
(cycle_s at 8 + cycle_s at 9) / 17: **50.46 s a module** at seed 1 (committed plans, 451.72 /
406.10 s), **50.12** at seed 2 (re-planned here: 447.05 / 404.92 s, as run 209/218).
Planned at 5e1bc6c; main's later 8aeca4f, 97ebf34 and bf808e8 leave plans and cycle_s unchanged
(their commit messages), so the figures hold on the tree this lands on. Nothing is registered: no file under `rover_cell/layouts/`, no change to `rover_cell/versions.json`
or a scorecard. Every candidate is written by [make_module_side.py](make_module_side.py).

**Result: `r47+o6+rkm+pside` gains 4.95 s a module at seed 1 and 4.49 at seed 2** (mix 45.51 /
45.63; 409.61 s at 9 and 364.13 s at 8, seed 1). Its main lever, with no new arm and no code:
**set rail 4 in stage 1 and rail 7 in stage 2** (a module's rails may be set at its stage or an
earlier one, `layout/layout.h`, "Stages"), so stages 2 and 3 open with a module's two rails
already bolted. That alone (`r47+o6`) gains 3.93 / 3.73 s a module. The module side's timing in
bay 0 falls from 159.5 to 120.4 s at 9 and from 143.6 to 106.1 s at 8 (floors below).

## Candidates

`make_module_side.py --list` names the changes; a candidate joins them with `+`. Pin arms, holes,
process times, legs, margins and `move_torque_limit` are v39's in every one.

| change | what moves |
|---|---|
| `r4` | rail 4 set and bolted in stage 1, module_arm's stop for it 3.432 m further +Y (2.262) |
| `r47` | `r4`, and rail 7 set and bolted in stage 2 (stop 2.288 m further +Y, 2.262); stages' rails 0-4 / 5-7 / 8-9 |
| `o6` | stage 3 sets modules 6, 7, 8 (v39: 7, 6, 8); with `r47` module 6 has both rails at the opening |
| `each` | `rail_order` each_rail_then_its_bolt |
| `rkm` | the rail rack and its port beyond platform b's -Y end (y -3.33; v39 +3.33), take stop -2.37 |
| `pside` | module_arm_a's pallet beside platform a's -X side (centre x -4.45, y -0.6, yaw 90: the stack along X, glass toward the cell); take stop -0.6, the take's retreat toward +X and up; the modules port moved there |
| `m2`, `m2s3` | module_arm (KR 210, combined gripper) also takes and sets each stage's last module (`m2s3`: stage 3's only) from a second pallet beyond platform b's -Y end, the mirror of module_arm_a's |

Check: `check_layout`, C16, rows passed / rows (every row, transport with stow and transit mass).
Transit mass is rack a 3,419 kg, rack b 2,841 kg in every candidate (v39's; limit 13,608): only
stocks and pallets outside the platforms, stops and step lists change. Bay 0 at 9, seed 1: a
one-bay screen plan (`--bays 1`; v39's bay 0 of its committed plan). Module sets end at s from the
stage's opening. Full plans below.

| candidate | check 9 / 8 | bay-0 stages 1/2/3 at 9 (s) | sets end, stages 1 / 2 / 3 | bay 0 s | vs v39 | verdict |
|---|---|---|---|---:|---:|---|
| v39 | 1,024/1,024; 951/951 | 146.2/137.3/152.0 | 47.6, 74.6, 92.5 / 32.4, 57.8, 75.3 / 43.0, 60.7, 78.8 | 462.62 | - | base |
| `each` | 1,024/1,024 | 146.2/137.3/152.0 | as v39 | 462.62 | 0.00 | no change: the bolts already follow each rail |
| `rkm` | 1,024/1,024 | 141.3/136.1/153.9 | 41.9, 69.8, 87.7 / 31.5, 56.5, 74.0 / 44.9, 62.5, 80.6 | 458.32 | -4.30 | stage 1 -4.9, stage 3 +1.9 |
| `r4` | 1,024/1,024 | 145.6/117.1/152.0 | 48.5, 74.5, 91.9 / 15.9, 43.4, 60.9 / as v39 | 441.74 | -20.88 | stage 2 -20.2 |
| `r47` | 1,024/1,024 | 145.6/116.3/138.5 | .. / 16.4, 44.0, 60.8 / 29.5, 47.2, 65.3 | 427.56 | -35.06 | |
| **`r47+o6`** | 1,024/1,024; 951/951 | 145.6/116.3/134.0 | 48.5, 74.5, 91.9 / 16.4, 44.0, 60.8 / 15.5, 34.6, 53.0 | 423.04 | -39.58 | finalist (rail chain) |
| **`pside`** | 1,024/1,024; 951/951 | 144.7/132.9/150.3 | 47.4, 73.1, 89.9 / 32.2, 57.8, 76.8 / 42.3, 58.9, 76.6 | 454.95 | -7.67 | finalist (pallet place) |
| `r47+o6+rkm` | 1,024/1,024 | 140.7/118.1/134.0 | 42.8, 69.7, 87.1 / .. | 419.85 | -42.77 | |
| `r47+o6+pside` | 1,024/1,024 | 144.5/116.2/132.2 | 47.9, 73.4, 89.6 / .. | 419.91 | -42.71 | |
| **`r47+o6+rkm+pside`** | 1,024/1,024; 951/951 | 139.5/118.2/132.2 | 42.2, 68.6, 84.8 / 14.8, 46.1, 62.6 / 14.6, 32.7, 50.5 | 416.96 | -45.66 | **finalist, winner** |
| `m2` | 1,033/1,033 (patched) | not verified | - | (460.16) | (-2.46) | out: see below |
| `m2s3` | 1,009/1,009 (patched) | not verified | - | (462.62) | (0.00) | out |
| `r47+o6+m2` | 1,033/1,033 (patched) | not verified | - | (421.30) | (-1.74 vs `r47+o6`) | out |

Before the final geometry, `pside` at x -4.03 / -3.96 left the nearest module 0.03-0.05 m out of
reach (reach rows) and at -4.30 failed 7 approach rows (joints 3, 5 at their margins); `m2`
without the gap between pallet records failed 90 clearance rows (the held module against the next
record's deck), and with four bays of points its fourth bay's takes were out of reach.

**A second module setter (`m2`) cannot be planned without code.** Its plans schedule completely
and fail `VerifyPlan`: (1) the scene draws every pallet but the first as full
(`layout/layout_model.cc`), so module_arm's held module meets the module it took (-0.010 m);
(2) an arm that sets rails and modules is a "leader" and plans its rail moves without the modules
module_arm_a sets meanwhile, and module_arm_a plans without module_arm's (`Assemble`, `beside`).
Even the unverified schedules gain little: -2.46 s on bay 0 alone, -1.74 s on top of `r47+o6`,
because module_arm is busy with its rails until each stage's last set. The checker also needs
two rules relaxed for it (36 modules a pallet record; the stowed model's 36 on the first record):
[patch221.diff](patch221.diff), never landed. Shape screened, not a finalist.

## Full plans (three bays, `path_tries` 8, `sample_s` 0.01, every plan complete and verified)

| layout | seed | cycle_s 9 | cycle_s 8 | mix s/module | vs v39 | bay-0 stages at 9 / at 8 (s) |
|---|---:|---:|---:|---:|---:|---|
| v39 | 1 | 451.72 | 406.10 | 50.46 | - | 146.2/137.3/152.0 / 148.5/137.6/100.3 |
| v39 | 2 | 447.05 | 404.92 | 50.12 | - | 146.0/137.0/151.0 / 148.2/136.8/99.8 |
| `r47+o6` | 1 | 418.14 | 372.82 | 46.53 | **-3.93** | 145.6/116.3/134.0 / 146.7/120.0/84.6 |
| `r47+o6` | 2 | 417.16 | 371.45 | 46.39 | **-3.73** | 145.7/117.4/132.0 / 148.1/117.7/84.2 |
| `pside` | 1 | 450.90 | 400.73 | 50.10 | -0.36 | 144.7/132.9/150.3 / 146.0/133.3/99.1 |
| `pside` | 2 | 447.98 | 400.23 | 49.89 | -0.22 (< 0.3: no gain) | 144.4/137.9/137.6 / 143.8/133.2/101.0 |
| **`r47+o6+rkm+pside`** | 1 | 409.61 | 364.13 | **45.51** | **-4.95** | 139.5/118.2/132.2 / 139.3/122.2/83.0 |
| **`r47+o6+rkm+pside`** | 2 | 409.09 | 366.68 | **45.63** | **-4.49** | 141.0/116.8/131.9 / 141.8/122.1/84.8 |

Each plan's summary is in `plans/`; stage spans and set ends of every plan in [plans.txt](plans.txt).

## What is left behind the pin side (`pin_floor.py` of run 218 on each seed-1 plan, bay 0)

"free": every module set at the stage's opening; "as set": each module available when this
plan's set ends. Proven optimal per stage ([floors/](floors/)).

| plan | type, stage | plan span | module sets end | floor free | floor as set | plan - as set |
|---|---|---:|---|---:|---:|---:|
| `r47+o6+rkm+pside` | 9, 1 | 139.54 | 0: 42.18, 2: 68.65, 1: 84.80 | 69.81 | 123.04 | 16.50 |
| | 9, 2 | 118.19 | 3: 14.75, 5: 46.15, 4: 62.59 | 69.23 | 100.62 | 17.58 |
| | 9, 3 | 132.16 | 6: 14.64, 7: 32.73, 8: 50.53 | 69.87 | 105.64 | 26.52 |
| | 8, 1 / 2 / 3 | 139.33 / 122.16 / 83.04 | 1: 84.22 / 4: 63.02 / 7: 32.33 (last sets) | 70.37 / 68.15 / 47.34 | 122.97 / 100.75 / 68.25 | 16.36 / 21.40 / 14.79 |
| `r47+o6` | 9, 1 / 2 / 3 | 145.62 / 116.32 / 134.03 | 1: 91.93 / 4: 60.77 / 8: 53.01 | 69.81 / 69.23 / 69.87 | 129.77 / 99.63 / 107.52 | 15.85 / 16.69 / 26.52 |
| | 8, 1 / 2 / 3 | 146.66 / 120.03 / 84.65 | 1: 91.38 / 4: 61.20 / 7: 34.18 | 70.37 / 68.15 / 47.34 | 129.30 / 99.14 / 70.11 | 17.36 / 20.89 / 14.54 |
| `pside` | 9, 1 / 2 / 3 | 144.71 / 132.86 / 150.31 | 1: 89.90 / 4: 76.76 / 8: 76.59 | 69.81 / 69.23 / 69.87 | 128.18 / 114.99 / 121.94 | 16.53 / 17.87 / 28.37 |
| | 8, 1 / 2 / 3 | 145.99 / 133.34 / 99.11 | 1: 89.47 / 4: 77.08 / 7: 48.39 | 70.37 / 68.15 / 47.34 | 128.18 / 114.15 / 84.32 | 17.81 / 19.19 / 14.79 |

Bay 0 sums (as set - free = the module side's timing; plan - as set = the pin side's own loss):

| plan | 9: module side / pin side's loss (s) | 8: module side / pin side's loss (s) |
|---|---:|---:|
| v39 (run 218) | 159.51 / 67.11 | 143.63 / 56.90 |
| `pside` | 156.20 / 62.76 | 140.80 / 51.79 |
| `r47+o6` | 128.00 / 59.05 | 112.69 / 52.80 |
| `r47+o6+rkm+pside` | 120.38 / 60.59 | 106.13 / 52.55 |

Read: stages 2 and 3 now open with their first module set at about 15 s (v39 32-43 s) and set a
module every 16-19 s, module_arm_a's take-and-set cycle. Stage 1 is the longest stage at both
types: its first set still waits for rails 0 and 1 and rail 1's bolt (42 s; 222's lever, the first
rail taken before the stage opens, is the one that reaches it). In stage 3 at 9, v39's hole split
costs 8.6 s against the best split as set (114.26 against 105.64 s; the order changed under it):
a stage-3 split screen under `o6` is the next cheap step on the pin side.

## The winner, `rover_cell_v11_ms_r47_o6_rkm_pside` (seed-1 plans)

- Changes against v39 (both types; the script writes them): stages' rails `0-4`, `5-7`, `8-9`
  (`8` at 8 modules); module_arm `rail_set` stops for rails 4 and 7 at 2.262 m, `rail_take` stop
  -2.37; the `rails` stock at (2.9, -3.33) and its port at platform b's -Y end; order
  0, 2, 1, 3, 5, 4, 6, 7, 8 at 9 (8 modules: v39_m8's 0, 2, 1, 3, 5, 4, 6, 7); pallet 0 at
  (-4.45, -0.6, 0), yaw 90; module_arm_a `module_take` stop -0.6; `module_take` retreat
  (0.707, 0, 0.707); the `modules` port on platform a's -X edge.
- Margins (`plan_layout --margins`), 9 / 8: least clearance 0.0500 / 0.0500 m (pin tool nose at
  its magazine nest, as v39; limit 0.050); work clearance 0.0187 / 0.0187 m (pin_arm_a's nose at
  a module's frame; limit 0.015); arm pair 0.0552 m (pin_arm_b's nose to module_arm_a's held
  module) / 0.0564 m (pin_arm_a's); joint margin 6.00 deg (bolt_arm joint 3 at wait; limit 5.0).
- Motor torque, inverse dynamics on the plan (`score_layout` on the scratch plan, nothing
  written; `plans/f3_*_score.txt`). On main at 675b803 (run 220's gate: every arm, KR 210 0.92,
  KR 20 0.87, KR 10 0.86) it fails as v39 fails: pin_arm_b 1.4499 (v39 1.4499), pin_arm_a
  1.4416 / 1.4414, bolt_arm 1.1948; its KR 210s pass at 0.9000 / 0.8994 (module_arm 0.8946).
  Under 5e1bc6c's gate (KR 210s only, <= 1.0) it passed at 0.9000 / 0.8994. Every other gate of
  the card passes, 0 of 1,024 check rows failed.

## R3: modules set without waiting for their rails' strap bolts

Priced by re-plan with [patch221.diff](patch221.diff) and `SBA221_NO_BOLT_WAIT=1` (never landed):
a module's set waits for its two rails' sets, not their bolts; its first locate waits for the
bolts instead (the pins go through the rails); the arms that work rails plan their moves with every
module that may be set meanwhile (`BesideModuleLatest` keyed to the rail sets). Without the last
two the schedule blocks (bolt_arm and pin_arm_a in each other's way) or fails the verifier
(module_arm's rail moves planned without modules already set). v39, seed 1, complete and verified:
**425.09 s at 9, 380.14 s at 8, mix 47.37 s a module (-3.09; run 218's re-time bound was 3.28)**.

What holds a rail before its strap bolt: its tab (12 x 2 x 6 mm) in the tube's top locating hole
and its saddle (two R62.5 arcs in the webs) under its own 2.35 kg (`library/parts.md`: the tab is
published by the NX Horizon short-rail manual [S7], the saddle and strap are ours). The tab holds it
along and across the tube and in yaw and roll within the hole's play (±0.93 / ±2.61 mm, roll ±0.86
deg); nothing holds it against lift or a roll moment larger than gravity on the saddle. A module
set on two unstrapped rails presses them down, but the set's own push and the pin noses' pull
(locate draws the module into its holes from below) act on rails held only by the tab. No published
statement was found that the strap must be closed before modules are set (one search, no source);
the rule is ours, physical: the strap fixes the rail's roll that the module's pins are located
against. This price is reported, not a candidate.

## Commands (from the repository root)

```
bazel build --config=agent //layout:check_layout //layout:plan_layout
D=docs/rover-cell-module-side; OUT=/tmp/ms
python3 -I $D/make_module_side.py --list
python3 -I $D/make_module_side.py $OUT r4 r47 r47+o6 each rkm pside r47+o6+rkm r47+o6+pside \
    r47+o6+rkm+pside                                  # the layouts of the table (and their _m8)
cd bazel-bin/layout/check_layout.runfiles/_main       # check rows: 2-5 min a layout, one at a time
for n in r4 r47 r47_o6 each rkm pside r47_o6_rkm r47_o6_pside r47_o6_rkm_pside \
         r47_o6_m8 pside_m8 r47_o6_rkm_pside_m8; do
  LAYOUT_DIR=$OUT ../../check_layout rover_cell_v11_ms_$n > $OUT/$n.csv
  echo "$n $(grep -c ',pass,' $OUT/$n.csv)/$(grep -cE ',(pass|fail),' $OUT/$n.csv)"
done
cd ../../plan_layout.runfiles/_main                   # a plan: 10-14 min on 2 cores
LAYOUT_DIR=$OUT taskset -c 0,1 ../../plan_layout rover_cell_v11_ms_r47_o6_rkm_pside --seed 1 \
    --threads 2 --summary --out $OUT/f3_9_s1.json     # --bays 1 for the screen; _m8; --seed 2
cd -; python3 -I $D/screen.py $OUT/f3_9_s1.json       # stage spans and set ends
python3 -I docs/rover-cell-v39-time/pin_floor.py $OUT/f3_9_s1.json \
    $OUT/rover_cell_v11_ms_r47_o6_rkm_pside.json      # OR-tools; 13-30 min

# m2 and R3 need the patch (check, plan; never landed), then git checkout layout/
git apply $D/patch221.diff && bazel build --config=agent //layout:check_layout //layout:plan_layout
python3 -I $D/make_module_side.py $OUT m2 m2s3 r47+o6+m2      # then check_layout as above
cd bazel-bin/layout/plan_layout.runfiles/_main
SBA221_NO_BOLT_WAIT=1 taskset -c 0,1 ../../plan_layout rover_cell_v11 --seed 1 --threads 2 \
    --summary --out /tmp/nbw_9_s1.json                # and rover_cell_v11_m8
```

| File | What it is |
|---|---|
| `make_module_side.py` | Writes every candidate and its 8-module twin (`rover_cell/bay_count/make_m8.py`) into a scratch directory. |
| `screen.py` | A plan's bay-0 stage spans and when each module set ends, from the stage's opening. |
| `patch221.diff` | The local checker/planner patch for `m2` and R3 (env-gated `SBA221_NO_BOLT_WAIT`); not on main. |
| `checks.txt` | Rows passed of every candidate's full check (`fail 0` everywhere; the count includes the CSV header). |
| `plans.txt`, `plans/` | Every plan's figures and stage spans; summaries; the winner's margins and score. |
| `floors/` | `pin_floor.py` on each finalist's seed-1 plan, both types. |

Plans: 18 full three-bay plans (v39 seed 2 at both types, three finalists at both types and
seeds, R3 at both types) plus R3's two first attempts that blocked or failed the verifier (20 in
all), and 16 one-bay screen runs (failed attempts included). Two planners side by side, `taskset` 2 cores each, no OOM kill.
