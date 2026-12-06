# Where v41's seconds go at 8 and 9 modules, and what binds each stage (task 234)

Base: main at 6af917b (v41 chosen since 3bb4d61). v41 is `rover_cell_v13` (9 modules) and its
twin `rover_cell_v13_m8` (8), their committed seed-1 plans: **414.51 s at 9, 377.11 s at 8,
46.57 s a module** over the mix. Floor (`cycle_bound`): 171.66 s at 9, 162.28 s at 8.
The method and tools are run 218's (`docs/rover-cell-v39-time/`), extended to a third pin arm.
Nothing here changes a layout, `versions.json` or a score.

**In short.** Bay 0's three stages are 391.45 s at 9 and 357.67 s at 8. The pin side's own floor
with three arms is 205.07 / 186.83 s of it; **the module side's timing holds 118.25 / 109.40 s**
(the stages' last modules are set 52-94 s after the opening), and the pin side loses 68.13 /
61.44 s behind it. The module side is now the largest mechanism question, at both types: a module
setter as fast as the KR 210's datasheet (no torque timing), re-planned, takes **9.13 s at 9 and
5.64 s at 8, 0.87 s a module** (46.57 -> 45.70, seed 1). module_arm_a's moves are 100.81 s a bay
at 9 (90.53 at 8), 19 of 21 torque-limited, 15 of them by j1; on the pre-227 armature they would
be 13.3 s shorter. pin_arm_c's stage-3 share re-planned to the floor's best split gains 0.03 s
a module. The pin side's largest piece is passing waits (≤ 61 s at 9, ≤ 19 at 8: 230's field).

## Commands (from the repository root, on main)

```
bazel build --config=agent //rover_cell/bound:cycle_bound //layout:torque_moves //layout:plan_layout
D=docs/rover-cell-v41-time
for n in v13 v13_m8; do
  bazel-bin/rover_cell/bound/cycle_bound rover_cell/bound/rover_cell_$n.json > $D/bound_$n.txt
  python3 -I $D/account.py rover_cell/plans/rover_cell_$n.json $D/bound_$n.txt \
      rover_cell/bound/rover_cell_$n.json --chains > $D/account_$n.md
done
grep -h "difference" $D/account_v13.md $D/account_v13_m8.md   # R1: the sums against the plans

# R2's floor, three pin arms: OR-tools' CP-SAT (python3 -m pip install ortools); 7-9 min each
for n in v13 v13_m8; do
  python3 -I $D/pin_floor.py rover_cell/plans/rover_cell_$n.json \
      rover_cell/layouts/rover_cell_$n.json > $D/pin_floor_$n.md
done

# R3: module_arm_a's moves by torque_moves, now and at the pre-227 KR 210 (MODELS_DIR)
R=$PWD; T=/tmp/tm; mkdir -p $T
python3 -I $D/old_kr210.py bazel-bin/layout/torque_moves.runfiles/_main/models $T/kr210
cd bazel-bin/layout/torque_moves.runfiles/_main
for n in rover_cell_v13 rover_cell_v13_m8; do
  ../../torque_moves $n --limit 0.87 > $T/$n.now.txt   # PLAN_DIR, LAYOUT_DIR default to the tree
  for b in 1 2; do ../../torque_moves $n --bay $b --limit 0.87 > $T/$n.now.b$b.txt; done
  MODELS_DIR=$T/kr210/armature ../../torque_moves $n --limit 0.87 > $T/$n.arm.txt
  MODELS_DIR=$T/kr210/pre227 ../../torque_moves $n --limit 0.90 > $T/$n.pre.txt
done
cd $R
for n in v13 v13_m8; do
  python3 -I $D/module_arm_a.py rover_cell/plans/rover_cell_$n.json \
      $T/rover_cell_$n.{now,arm,pre}.txt > $D/module_arm_a_$n.md
  python3 -I $D/levers.py rover_cell/plans/rover_cell_$n.json $D/bound_$n.txt \
      rover_cell/bound/rover_cell_$n.json $T/rover_cell_$n.now{,.b1,.b2}.txt > $D/levers_$n.md
done

# R4's re-plans and R6 (seed 2): one planner at a time, 900-1,200 s each on 3 cores, 3-4 GB
python3 -I $D/make_replan.py /tmp/rp fs c3
cd bazel-bin/layout/plan_layout.runfiles/_main
for n in rover_cell_v13_fs rover_cell_v13_m8_fs rover_cell_v13_c3 rover_cell_v13_m8_c3; do
  LAYOUT_DIR=/tmp/rp taskset -c 1-3 ../../plan_layout $n --seed 1 --threads 3 --summary \
      --out /tmp/rp/$n.json
done
taskset -c 1-3 ../../plan_layout rover_cell_v13 --seed 2 --threads 3 --summary --out /tmp/rp/s2.json
cd $R; python3 -I $D/account.py /tmp/rp/s2.json $D/bound_v13.txt \
    rover_cell/bound/rover_cell_v13.json --chains > $D/account_v13_seed2.md   # and each re-plan
```

| File | What it is |
|---|---|
| `planpath.py` | 218's reader of a plan (stage windows, each stage's critical path walked back from its close), with `pin_arm_c` a pin arm and v41's wait "for pin_arm_c to take its pin magazine" followed to that arm. |
| `account.py` | R1, R2's chains and who holds each stage's path (218's `account_v39.py`; a stage floor may now be module_arm_a's group, and the pin work is over three arms). |
| `pin_floor.py` | R2: each stage's pin-side floor, three pin arms (`pin_arm_c` swages only, where the plan has it reach). |
| `module_arm_a.py`, `old_kr210.py` | R3: module_arm_a's seconds by kind, torque-limited moves, and the same moves at the pre-227 KR 210. |
| `levers.py` | R4: re-timed lever sizes on the critical path, per bay and the 3-bay mean. |
| `make_replan.py` | R4: the two re-planned levers as scratch layouts. |
| `bound_*.txt`, `account_*.md`, `pin_floor_*.md`, `module_arm_a_*.md`, `levers_*.md` | Outputs. |
| `replan/` | Summaries and accounts of R6's seed-2 plan and R4's four re-plans. |

## R1: from the floor to the plan

As 218: each stage's span is cut by its critical path into pieces of one arm and one kind; each
term is what the path spends on it less what the floor gives it, so a stage's terms add up to
its span. The floor's stage term w_s is `cycle_bound`'s binding group: stage 1 the pin arms
(head 10.29 by the rail arm + 37.12 of pin work over **three** arms + moves), stages 2 and 3
module_arm_a's group (its takes and sets 25.33 + moves 1.87 + a tail of 22.45: the last module's
four locate-pins and a swage). Where the floor gives an arm more than its path takes, the term is
negative (module_arm_a at 9; the rail arm, whose head is off the path).

| term (s) | source | 9, bay 0 | 9, cycle_s | 8, bay 0 | 8, cycle_s |
|---|---|---:|---:|---:|---:|
| exchange: tube in + clamp + bay out (cycle_s: share of 3 bays) | parameter file `exchange`; cycle_bound | 11.83 | 9.56 | 11.83 | 9.56 |
| transfers between stages (two, the least transfer) | cycle_bound `stages` | 15.24 | 15.24 | 15.24 | 15.24 |
| floor w_s (Σ of the three stages) | cycle_bound `stage N window` | 146.86 | 146.86 | 137.48 | 137.48 |
| module_arm (rails) on the path, less the floor's head (stage 1, by rail_arm) | plan path; cycle_bound head | -10.29 | -10.29 | -10.29 | -10.29 |
| bolt_arm on the path | plan path | 0.00 | 0.00 | 0.00 | 0.00 |
| module_arm_a (take, hold, set) on the path, less the floor's work + moves (stages 2, 3) | plan path; cycle_bound | -14.24 | -14.81 | 14.23 | 12.71 |
| pin process on the path, less the floor's split over 3 arms and its tails | plan path; layout process_s; cycle_bound | 75.10 | 75.10 | 66.10 | 66.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound | 34.03 | 34.03 | 30.87 | 30.87 |
| pin moves at the time model (settle out), less the floor's moves | plan `model_s`; cycle_bound moves | 47.11 | 47.11 | 41.84 | 41.84 |
| pin moves slower than the time model (planned - model) | plan `planned_s - model_s` | 27.89 | 27.89 | 31.94 | 31.94 |
| pin arms waiting on the path (for an arm to pass, or on its step) | plan path | 85.00 | 83.83 | 45.50 | 41.67 |
| transfers beyond the least | plan events | 0.00 | 0.00 | 0.00 | 0.00 |
| **plan: one_bay_s (bay 0), cycle_s (3 bays)** | sum of the rows | **418.53** | **414.51** | **384.75** | **377.11** |

Sums against the plans' events: one_bay_s 418.5253 / 418.5273 (9), 384.7450 / 384.7460 (8);
cycle_s 414.5097 / 414.5113 and 377.1098 / 377.1103 (at most 0.0020 s: the exchange's 8.417
s rounded in `cycle_bound`). Per stage and per bay: `account_v13.md`, `account_v13_m8.md`.
The bolt_arm is on no stage's path at either type (v39: 27-28 s): 221's module side took it off.
Of the 85.00 s of pin waits at 9, 44.25 are pin_arm_c waiting for pin_arm_b to pass in stage 3
and 26.75 pin_arm_c waiting for bolt_arm to pass before its magazine in stage 1.

## R2: each stage of bay 0, its chain and its pin-side floor

Chains from `account_v13*.md` (`--chains`); s from the stage's opening.

| type, stage | plan span | chain (arm: steps, s) | gating arm |
|---|---:|---|---|
| 9, 1 | 149.84 | pin_arm_c waits 26.75 for bolt_arm to pass, takes its magazine, parks (35.67; module_arm_a's set waits on it, and bolt rail 1 ends 0.84 s before) → module_arm_a sets module 0 (9.78) → pin_arm_a module 0 whole (50.30), module 1's 1/0, **10.50 waiting for pin_arm_b to pass**, 1/2, 1/3, 1/1 (40.18) → pin_arm_b swage 1/2, back (13.91) | pin_arm_a, its two modules serial; module 1 is set 1.5 s before pin_arm_a reaches it |
| 9, 2 | 114.04 | module_arm_a takes and sets module 3 (14.90) → pin_arm_a module 3 whole, module 4 (2.75 waiting for pin_arm_b) (99.14) | pin_arm_a; module 4 set 1.25 s before it is reached |
| 9, 3 | 127.58 | module_arm_a module 6 (15.49) → pin_arm_a module 6's locate-pins (0.75 waiting for module_arm_a) (33.95) → pin_arm_c swages 6/1, 6/3, 7/3, 8/1, 8/3, **44.25 waiting for pin_arm_b to pass**, back (78.14) | pin_arm_c behind pin_arm_b |
| 8, 1 | 149.11 | as at 9 (35.67, 9.78) → pin_arm_a modules 0, 1 (5.50 waiting for pin_arm_b) (88.45) → pin_arm_b swage 1/2, back (15.21) | pin_arm_a |
| 8, 2 | 118.03 | as at 9 (14.90) → pin_arm_a modules 3, 4 (6.75 waiting for pin_arm_b) (103.13) | pin_arm_a |
| 8, 3 | 90.53 | **module_arm_a takes and sets modules 6 and 7** (34.58) → pin_arm_b 3.00 waiting for pin_arm_a, module 7's locate-pins (36.44) → pin_arm_a 3.50 waiting for pin_arm_c, swages 7/1, 7/0, back (19.51) | module_arm_a, then pin_arm_b |

**Who holds the path** (`account_v13*.md`, "who holds"), bay 0: module_arm_a's own moves, legs
and work 9.78 / 14.90 / 15.49 s at 9 (40.17 of 391.45) and 9.78 / 14.90 / 34.58 s at 8 (59.26 of
357.67); the pin side (pin arms' work, moves and waits, pin_arm_c's magazine wait included) the
rest: 140.06 / 99.14 / 112.09 at 9, 139.33 / 103.13 / 55.95 at 8.

**The floor** (`pin_floor.py`, 218's model and solver): the least time from the stage's opening
until every pin arm is back at its wait pose with the stage's holes located, pinned and swaged;
reach from the plan's poses by slot (pin_arm_a slots 0, 1 and h0-h1 of slot 2; pin_arm_b h2 of
slot 1, slots 2, 3; **pin_arm_c swages only, at h1/h3 of slot 1, h3 of slot 2, h1/h3 of slot 3**);
locate 3 + pin 2 s, swage 3 s; legs as planned; moves at the KR 20's datasheet speed; the other
arms and the magazines left out. Every figure is proven optimal (512 or 2,048 assignments a stage;
all settled). "free": every module set at the opening; "as set": each module from its plan set.

| type, stage | plan span | module sets end | floor free | floor as set | plan's split as set | plan - as set |
|---|---:|---|---:|---:|---:|---:|
| 9, 1 | 149.84 | 0: 45.76, 2: 77.01, 1: 94.25 | 71.05 | 127.77 | 130.10 | 22.07 |
| 9, 2 | 114.04 | 3: 15.22, 5: 46.50, 4: 66.98 | 72.09 | 100.16 | 103.20 | 13.88 |
| 9, 3 | 127.58 | 6: 15.81, 7: 33.90, 8: 52.45 | 61.93 | 95.39 | 104.16 | 32.18 |
| 8, 1 | 149.11 | 0: 45.76, 2: 76.35, 1: 93.59 | 71.23 | 127.20 | 129.32 | 21.90 |
| 8, 2 | 118.03 | 3: 15.22, 5: 46.61, 4: 67.09 | 72.09 | 99.87 | 103.32 | 18.16 |
| 8, 3 | 90.53 | 6: 16.51, 7: 34.90 | 43.51 | 69.16 | 71.17 | 21.38 |
| **bay 0, 9 / 8** | 391.45 / 357.67 | | 205.07 / 186.83 | 323.32 / 296.23 | 337.47 / 303.81 | 68.13 / 61.44 |

Read, per stage: span = the pin side's own floor (free) + **the module side's timing** (as set -
free) + **the pin side's loss behind it** (plan - as set).

| type, stage | pin side's own floor | module side's timing | pin side's loss |
|---|---:|---:|---:|
| 9, 1 / 2 / 3 | 71.05 / 72.09 / 61.93 | **56.72** / 28.07 / 33.46 | 22.07 / 13.88 / **32.18** |
| 8, 1 / 2 / 3 | 71.23 / 72.09 / 43.51 | **55.97** / 27.78 / 25.65 | 21.90 / 18.16 / 21.38 |
| bay 0, 9 / 8 | 205.07 / 186.83 | **118.25 / 109.40** | 68.13 / 61.44 |

With three arms the pin side alone needs 62-72 s a 3-module stage (v39, two arms: 69-70), because
12 of a stage's 24 hole steps (slots 0 and 1) only pin_arm_a reaches, and it shares 8 more:
pin_arm_c's swages barely shorten it. Behind v41's module side it cannot finish before 95-128 s at 9: the stage's last
module is set 52-94 s after the opening (module order 0, 2, 1). The critical path names the pin
arms, but in stages 1 and 2 module_arm_a's last set ends 1.1-1.7 s before pin_arm_a
reaches that module: the two are co-bound. The plan's three-arm split costs 2.3 / 3.0 / **8.8** s at 9
(stage 3) and 2.1 / 3.5 / 2.0 at 8 against the best split as set.

## R3: module_arm_a (KR 210) at both types

`module_arm_a_v13*.md`, bay 0 (tube in to bay out's start). Torque-limited: run under speed
scale 1 by the planner (`move_torque_limit` 0.87); joint: the worst over its limit at the plan's
timing (`torque_moves`). Old timing: each move at the largest scale whose inverse dynamics ask
at most the limit, with (a) v41's arm.xml with main's pre-227 armature and damping back
(400/400/300/40/40/10 kg m², limits kept, 0.87), (b) the pre-227 arm.xml whole at v40's 0.90.

| s, bay 0 | 9: plan | 9: (a) old armature | 9: (b) pre-227 | 9: datasheet | 8: plan | 8: (a) | 8: (b) | 8: datasheet |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| take (legs, work at the pallet; 9 / 8 legs torque-limited) | 29.14 | 29.14 | 29.14 | 29.14 | 25.90 | 25.90 | 25.90 | 25.90 |
| carry (moves holding a module) | 54.24 | 47.62 | 46.66 | 42.78 | 49.80 | 42.92 | 41.93 | 37.33 |
| set (legs, work at the rails) | 33.35 | 33.35 | 33.35 | 33.35 | 29.64 | 29.64 | 29.64 | 29.64 |
| return (moves holding nothing) | 52.87 | 46.15 | 45.38 | 40.87 | 46.42 | 40.25 | 39.53 | 35.69 |
| waits | 245.52 | | | | 229.56 | | | |
| **moves (21 / 19)** | **100.81** | 87.47 (-13.34) | 85.74 (-15.07) | 77.34 (-23.47) | **90.53** | 77.47 (-13.06) | 75.76 (-14.76) | 67.32 (-23.21) |

Torque-limited: 19 of 21 moves at 9 (8 carries, 11 returns), 19 of 19 at 8; by joint **j1 15,
j2 3, j6 1** at both types; plus 9 / 8 take retreats holding a module (scale 0.71-0.72, j2). The
moves are the arm's 24 % of bay 0; 23.51 s of them (9) and 35.64 s (8) are on the critical path.

## R4: the levers, ranked

s off cycle_s at 9 / at 8, and on the mix ((Δ9 + Δ8) / 17 s a module). Re-time: `levers_v13*.md`,
the 3-bay mean of the path pieces a lever removes (an upper bound: the next chain may take
over). Bound: the floors above, bay 0. Re-plan: three bays, seed 1, against the committed plan.

| # | lever | 9 | 8 | mix | method | needs |
|---|---|---:|---:|---:|---|---|
| - | Umbrella: the module side's timing (every module set at the stage's opening) | ≤ 118.25 | ≤ 109.40 | ≤ 13.39 | bound (floor as set - free) | a faster or second module setter, sets earlier in the stage (order closed by 208) |
| - | Umbrella: the pin side to its floor behind v41's module side | ≤ 68.13 | ≤ 61.44 | ≤ 7.62 | bound (plan - floor as set) | 230, the split, path quality |
| 1 | **A faster module setter**: module_arm_a's moves at the KR 210's datasheet speed (no torque timing) | **9.13** | **5.64** | **0.87** | **re-planned** (seed 1; re-time 5.71 / 8.74) | a stronger or lighter arm, or a gantry; as planned it fails the torque gate (a size, not a candidate) |
| 1a | the same lever as a gantry (Güdel FP-5, 2.5 s a move + settle, library) | ≤ 9.62 | ≤ 14.99 | ≤ 1.45 | re-time | a gantry setter over platform a; at 8 the rails and bolts of stage 3 take over (the re-plan above: +21.8 s of them on stage 3's path) |
| 1b | the same lever, a setter taking no time | ≤ 39.60 | ≤ 57.74 | ≤ 5.73 | re-time | - |
| 2 | Pin arms not waiting for others to pass (230: planned against timed motion) | ≤ 61.25 | ≤ 19.09 | ≤ 4.73 | re-time (passing waits 83.83 / 41.67, less pin_arm_c's 23.42 for bolt_arm, which the bolts gate at 0.84) | 230's run prices it |
| 3 | Pin moves at the time model (better paths) | ≤ 27.89 | ≤ 31.94 | ≤ 3.52 | re-time (218: tenfold over its re-plan) | planner |
| 4 | A stage's first module taken during the transfer (held through it) | ≤ 11.48 | ≤ 20.33 | ≤ 1.87 | re-time (module_arm_a's takes on the path; at 8 stage 3's second take too) | planner and verifier rule R1, as 222's first rail |
| 5 | Transfer / bay out once the pin arms are clear (222: `ways_when_clear`) | ≤ 9.81 | ≤ 8.13 | ≤ 1.06 | re-time (pin arms back to wait on the path) | 222's run prices it |
| 6 | The three-arm hole split, stages 1 and 2 | ≤ 5.37 | ≤ 5.57 | ≤ 0.64 | bound (plan's split - best, as set) | a split search with pin_arm_c |
| 7 | **pin_arm_c's swage share in stage 3**: the floor's best split at 9 (6/2 located by pin_arm_b; 6/1, 6/3 swaged by pin_arm_a; pin_arm_c 7/3, 8/1, 8/3) | **2.43** (bound 8.77) | **-1.87** (bound 2.01) | **0.03** | **re-planned** (seed 1) | loses at 8; the planner orders 6/2 last on pin_arm_b (stage 3 at 9: 127.58 -> 125.59 s) |
| 8 | pin_arm_c's magazine not waiting for bolt_arm in stage 1 | ≤ 0.84 | ≤ 0.84 | ≤ 0.10 | re-time (module 0's set then waits for bolt rail 1) | - |
| 9 | A stage's first rail taken before it opens (222: `first_rail_early`) | 0.00 | 0.00 | 0.00 | re-time (no rail piece on any path) | - |

Lever 7 nets (2.43 - 1.87) / 17 = 0.03 s a module, a tenth of the 0.3 that counts. The rows' umbrellas overlap
the levers under them; the levers overlap each other (1 and 4 both shorten the module side).

**The re-plan check**, both types, seed 1, three bays, every plan complete (`replan/`): lever 1
(`fs`) cycle_s 414.51 -> **405.38** and 377.11 -> **371.47** (mix 46.57 -> **45.70**); lever 7
(`c3`) 414.51 -> 412.08 and 377.11 -> 378.98 (mix 46.57 -> 46.53). Lever 1 beats its re-time at 9 (9.13
against 5.71: module_arm_a -6.30 s on the path, pin waits -2.83, stage 3 -4.65 a bay) and falls
short at 8 (5.64 against 8.74: stage 3's rail 8 and its bolts come onto the path, +21.79 s). Seed
2 was not re-planned (the task's four plans went to both levers at both types), so lever 1's gain
holds on one seed.

**188's to 227's levers now exhausted or closed**: the strap bolts (off every path), the rails'
take before the opening (222's `first_rail_early`: no rail piece on any path, 0.00 s), the
module order (208), the two-arm hole split (212), take-ahead (192), the exchange and the
transfers (plan = floor, 0.00 s).

## R6: seed 2 at 9 modules

Planned here: cycle_s **414.75** (227's summary: 414.75), `replan/v13_s2.txt`,
`account_v13_seed2.md`. The terms that move with the seed (cycle_s, s):

| term | seed 1 | seed 2 | Δ |
|---|---:|---:|---:|
| exchange, transfers, floor, module_arm; pin process, legs, moves at the model | 317.61 | 317.61 | 0.00 |
| module_arm_a on the path, less the floor | -14.81 | -15.37 | -0.56 |
| pin moves slower than the model | 27.89 | 29.18 | +1.29 |
| pin waits | 83.83 | 83.33 | -0.50 |
| stage spans, mean (1 / 2 / 3) | 146.01 / 116.17 / 127.54 | 147.10 / 115.11 / 127.74 | +1.09 / -1.06 / +0.20 |

The pin side's process, legs and model moves hold to 0.01 s; only the paths' slowness and the
waits move. Stage 3 at 9 is no longer bimodal (v39's 141 / 152 s): pin_arm_c's wait for
pin_arm_b holds it at 126-130 s in every bay of both seeds.
