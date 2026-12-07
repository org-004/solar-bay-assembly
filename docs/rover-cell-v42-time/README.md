# Where v42's seconds go, and why stages 1-2 realize none of the pin floor (task 257)

Base: main at b0d6d00 (v42 `rover_cell_v14` / `rover_cell_v14_m8` chosen since 97ee71c). The
committed seed-1 plans: **390.81 s at 9, 354.86 s at 8, 43.86 s a module**. Floor (`cycle_bound`)
171.66 / 162.28 s. Method and tools: run 234's (`docs/rover-cell-v41-time/`), extended for v42's
TOPP-timed moves and `ways_when_clear`; the floors are 234's, 242's and 251's tools, unchanged.
Nothing here changes a layout, `versions.json`, the planner or a score; the re-plans used an
analysis branch that does not land (`org/257-where-v42-s-seconds-go-and-replan`).

**In short.**

1. **Stages 1 and 2 are not held by the pin chain.** At 9, stage 1 (139.39 s) is module 0's set at
   42.12 s (rails 0-1 set and rail 1 bolted at 32.82 s, then pin_arm_c's magazine 0.89 s later),
   then pin_arm_a's two whole modules back to back (48.36 + 39.38 s), then pin_arm_b's swage 1/2
   (9.53). pin_arm_a alone reaches module 0 (slot 0) and h0 of module 1. Module 1 is set 2.5 s
   before pin_arm_a gets free, and module 1's set waits on module 2's set, which waits 14 s for rail 3's
   bolt. Stage 2 is the same shape (module 3's take and set 13.49 s, then pin_arm_a's modules 3
   and 4, 98.84 s). V1 with the plan's arms re-times to **0.00 s in every stage at both types**,
   because each module's h3 and h1 are on one arm. 242's pin_arm_c locating plus V1 re-times to
   −0.67 / −2.72 s at 9 and −3.28 / −2.47 s at 8 (stages 1 / 2). The floors' gains need holes
   moved off pin_arm_a onto poses the plan does not have. The plan also loses 13.8-15.0 s a stage
   against the floor at its own split, and a split does not touch that loss. **A V1 planner task
   would realize little in stages 1-2.**
2. **The largest lever found is the rails' bolts ahead of the sets**: a module's set that waits
   for its two rails' sets, not their strap bolts (`modules_start` rule). Re-planned: **−10.84 s
   at 9, −7.47 s at 8, −1.08 s a module** (seed 1). Its basis is a process question with no source
   (below).
3. Track-limited seconds are **17.93 s a bay at 9 and 17.98 at 8** on the path (2.11 s a module):
   255's term, kept apart.
4. A stage's first module taken during the transfer re-plans to −3.86 / −2.15 s (−0.35 s a
   module): under the 0.5 bar. Once the take is gone, the rails and bolts hold the stage.

## Commands (from the repository's root, on main)

```
D=docs/rover-cell-v42-time
bazel build --config=agent //rover_cell/bound:cycle_bound //layout:torque_moves
bazel build --config=agent --check_visibility=false //$D:track_time
# R1: the track-limited seconds of every TOPP move (2-3 min a plan), the floor, the account
R=$PWD; for n in v14 v14_m8; do
  (cd bazel-bin/layout/torque_moves.runfiles/_main && \
   $R/bazel-bin/$D/track_time rover_cell_$n --plan $R/rover_cell/plans/rover_cell_$n.json) > $D/track_$n.txt
  bazel-bin/rover_cell/bound/cycle_bound rover_cell/bound/rover_cell_$n.json > $D/bound_$n.txt
  python3 -I $D/account.py rover_cell/plans/rover_cell_$n.json $D/bound_$n.txt \
      rover_cell/bound/rover_cell_$n.json --track $D/track_$n.txt --chains > $D/account_$n.md
done
grep -h "difference" $D/account_v14.md $D/account_v14_m8.md   # R1's sums against the plans
grep -h "^| \*\*cycle_s" $D/account_v14.md $D/account_v14_m8.md  # R1's totals: 390.81, 354.86
# R2: the floors (OR-tools: python3 -m pip install ortools; ~38 min, two solvers side by side)
sh $D/run_floors.sh
for n in v14 v14_m8; do
  python3 -I $D/retime.py rover_cell/plans/rover_cell_$n.json > $D/retime_$n.md
  python3 -I $D/sets.py rover_cell/plans/rover_cell_$n.json > $D/sets_$n.md
done
python3 -I $D/table.py > $D/tables.md                         # R1, R2 and R3's tables
# R3's re-plans and R5 (one planner at a time, 22-45 min each): see run_replans.sh
```

`track_time` re-times each move with `ToppTime` as the planner does (the replay matches `planned_s`
within 3e-5 s on all 791 moves). One move (module_arm_a step 400, bay 2 at 9, off the path) cannot be
timed with the track lifted ("rest is not controllable"), so its track term is counted as 0. It times them again with the track's acceleration lifted, and
again with the track's acceleration, speed and servo force all lifted. The account's track term
is the plan's time less that last figure, on the path.

| file | what |
|---|---|
| `track_time.cc`, `BUILD.bazel`, `track_*.txt` | Each TOPP move: planned, replayed, track acceleration lifted, every track limit lifted (s). |
| `planpath.py` | 234's plan reader. A stage that closes while an arm is still on its way back to wait (`ways_when_clear`) is walked from that move, as `layout/layout_critical.cc` does. |
| `account.py`, `account_*.md` | R1 and R2's chains: 234's account plus a track-limited term, where each wait stands, and the lever pieces (legs, first takes). |
| `retime.py`, `retime_*.md` | R2: each stage re-timed with the plan's own step durations under relaxed rules (no passing waits, V1, 242's pin_arm_c locating, sets at the opening). |
| `sets.py`, `sets_*.md` | What each module set waits for (its take, its rails' bolts, pin_arm_c's magazine). |
| `run_floors.sh`, `floor_*`, `pin_floor_*` | R2's floors on v42: 234's `pin_floor.py`, 242's `--c-pins`, 251's V0 and V1 with `--exclude exclude_50mm.json`. |
| `run_replans.sh`, `replan/` | R3's re-plans and R5: summaries and accounts (plans not kept: 6 MB each). |
| `table.py`, `tables.md` | R1-R3's tables below. |

## R1: from the floor to the plan

234's account (each stage's critical path, cut into pieces of one arm and one kind, less what the
floor gives it), with one new term: **the track-limited seconds** of every arm's moves on the path.
That term is the planned time less the time with the track's acceleration, speed and force all
lifted. It is taken out of the arm's own term. "Pin moves against the time model" is then TOPP with
the track lifted, less `model_s`: v42's moves are now faster than the time model (v41: +27.89 s).

| term (s) | source | 9, bay 0 | 9, cycle_s | 8, bay 0 | 8, cycle_s |
|---|---|---:|---:|---:|---:|
| exchange: first in + last out (bay 0); share of three bays (cycle_s) | parameter file `exchange`; cycle_bound | 11.83 | 9.56 | 11.83 | 9.56 |
| transfers between stages (two, the least) | cycle_bound `stages` | 15.24 | 15.24 | 15.24 | 15.24 |
| floor w_s (Σ of the three stages) | cycle_bound `stage N window` | 146.86 | 146.86 | 137.48 | 137.48 |
| module_arm (rails) on the path, less the floor's head (rail_arm) | plan path; cycle_bound head | −10.29 | −10.29 | −10.29 | −6.82 |
| bolt_arm on the path | plan path | 0.00 | 0.00 | 0.00 | 2.63 |
| module_arm_a (take, hold, set) on the path, less the floor's work + moves | plan path; cycle_bound | −20.22 | −20.61 | 7.52 | −0.76 |
| pin process on the path, less the floor's split and tail | plan path; layout process_s; cycle_bound | 75.10 | 75.10 | 66.10 | 66.10 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound | 33.34 | 33.34 | 30.10 | 30.10 |
| pin moves at the time model (settle out), less the floor's moves | plan `model_s`; cycle_bound moves | 42.17 | 42.17 | 37.77 | 37.77 |
| pin moves against the time model (TOPP, track lifted − model) | plan `model_s`; `track_time` | 0.43 | 0.43 | 4.18 | 4.18 |
| **track-limited seconds, every arm's moves on the path** | `track_time` (ToppTime, track limits lifted) | **17.94** | **17.93** | **17.15** | **17.98** |
| pin arms waiting on the path (for an arm to pass, or on its step) | plan path | 86.25 | 81.08 | 45.00 | 41.42 |
| transfers beyond the least | plan events | 0.00 | 0.00 | 0.00 | 0.00 |
| **plan: one_bay_s (bay 0), cycle_s (3 bays)** | sum of the rows | **398.65** | **390.81** | **362.08** | **354.86** |

The rows sum to the plan's events within **0.0020 s**: one_bay_s 398.6520 / 398.6540 (9),
362.0776 / 362.0786 (8); cycle_s 390.8058 / 390.8073 and 354.8576 / 354.8581. The difference is
`cycle_bound`'s rounding of the exchange. The track term, over all moves of the
three bays (on the path or not), is 52.75 s for module_arm, 61.59 for pin_arm_b, 46.68 for pin_arm_a,
36.13 for bolt_arm, 27.13 for pin_arm_c and 11.39 for module_arm_a at 9 (`track_v14.txt`). The acceleration alone
is 67-94 % of it at the pin arms and module_arm_a, and about half at module_arm and bolt_arm. The
rest is the track's speed and servo force.
Per stage and per bay: `account_v14.md`, `account_v14_m8.md`.

## R2: each stage of bay 0, its chain, and what holds stages 1 and 2

Chains (`account_v14*.md`, s from the stage's opening). Waits name the arm waited on, the pose
the waiting arm stands at, and the pair of bodies the planner found too close.

| type, stage | span | chain | gating arm |
|---|---:|---|---|
| 9, 1 | 139.39 | pin_arm_c **25.00 waiting for bolt_arm to pass** at its wait pose (its link 3, bolt_arm's link 1), its magazine and park (8.71) → module_arm_a sets module 0 (8.09; ends 42.12) → pin_arm_a module 0 whole (48.36) → pin_arm_a module 1: lp 1/0, **10.75 waiting for pin_arm_b to pass** at pin 1/0's retreat (its link 5, pin_arm_b's link 3), lp 1/2, 1/3, 1/1 (39.38) → pin_arm_b swage 1/2 (9.53) | pin_arm_a |
| 9, 2 | 113.07 | module_arm_a takes and sets module 3 (13.49) → pin_arm_a module 3 whole, **6.50 waiting for module_arm_a to pass** at swage 3/3's retreat (its nose, the held module's flange) (58.57) → pin_arm_a module 4 (40.27) → back (0.74) | pin_arm_a |
| 9, 3 | 119.12 | module_arm_a module 6 (13.55) → pin_arm_a lp of module 6 (1.25 waiting for module_arm_a) (32.95) → pin_arm_c swages 6/1, 6/3 with **14.75 and 28.00 waiting for pin_arm_b to pass** at their retreats (its link 5, pin_arm_b's link 5), then 7/3, 8/1, 8/3, back (72.62) | pin_arm_c behind pin_arm_b |
| 8, 1 | 138.28 | as at 9 to 42.12 → pin_arm_a modules 0 and 1 (**6.75 waiting for pin_arm_b**) → pin_arm_b swage 1/2 (8.99) | pin_arm_a |
| 8, 2 | 112.96 | as at 9 (13.49 → pin_arm_a modules 3 and 4, 6.50 waiting for module_arm_a) | pin_arm_a |
| 8, 3 | 83.76 | **module_arm_a takes and sets modules 6 and 7** (31.98; 2.00 waiting for pin_arm_a) → pin_arm_b 3.25 waiting for pin_arm_a at its wait pose, module 7's lp (35.88) → pin_arm_a 3.50 waiting for pin_arm_c at swage 6/0's retreat, swages 7/1, 7/0 | module_arm_a, then pin_arm_b |

**What the module sets wait for** (`sets_v14*.md`): module 0's set waits 27.77 s beyond its own take,
for rails 0-1 and rail 1's bolt (32.82 s) and pin_arm_c's magazine (0.89 s after that). The middle module of
stages 1 and 2 waits for its second rail's bolt: module 2 for rail 3, 14.04 s beyond its take (12.60 at
8); module 5 for rail 6, 12.63 (12.70). The third module's take follows that set. Bays 1 and 2 are
alike (module 0: 0.89 s on the magazine; module 2: 14.04 / 12.60 s on rail 3's bolt).

**Floors and re-times** (`tables.md`; floors as set, from the plan's module sets, all proven). The floor
uses 234's model: three pin arms, moves at the KR 20's datasheet speed, the other arms and the magazines
left out. "234" uses the plan's reach with pin_arm_c swaging only. "242" also lets pin_arm_c locate and
pin. "251" uses the checker's reach, where every arm may take every hole it reaches, with
`--exclude exclude_50mm.json`.

| type, stage | plan span | last set ends | floor at the plan's split | floor, best split (234) | 242 | 251 V0 | 251 V1 | re-time: no passing waits | re-time: V1, plan's arms | re-time: 242 + V1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 9, 1 | 139.39 | 87.97 | 125.60 | 123.48 | 119.64 | 117.71 | 113.21 | 138.72 | 139.39 | 138.72 |
| 9, 2 | 113.07 | 61.90 | 98.12 | 96.19 | 92.66 | 91.26 | 86.26 | 106.57 | 113.07 | 110.35 |
| 9, 3 | 119.12 | 48.36 | 102.04 | 93.28 | 84.41 | 82.26 | 77.24 | 111.50 | 119.12 | blocked |
| 8, 1 | 138.28 | 88.13 | 124.82 | 123.23 | 119.58 | 117.87 | 112.87 | 132.25 | 138.28 | 135.00 |
| 8, 2 | 112.96 | 61.97 | 98.19 | 96.26 | 92.73 | 91.33 | 86.33 | 110.49 | 112.96 | 110.49 |
| 8, 3 | 83.76 | 32.30 | 68.56 | 66.55 | 62.50 | 62.22 | 57.22 | 77.01 | 83.76 | blocked |
| bay 0, 9 / 8 | 371.58 / 335.01 | | 325.76 / 291.58 | 312.96 / 286.04 | 296.72 / 274.82 | 291.24 / 271.43 | 276.71 / 256.43 | | | |

"blocked": with pin_arm_c locating in stage 3 the plan's order deadlocks, as 244's c3 did. The re-time
keeps every hole on its plan's arm, in its plan's order, at its plan's step durations. It derives the
waits again from the module sets (as planned), the hole order and the arm's own sequence. With the
plan's rules it reproduces every span to 0.01 s.

**Stages 1 and 2, in seconds (bay 0, 9; 8 alike).**

- *Held by:* the first set, **42.12 s** into stage 1. That is rails 0-1 with rail 1's bolt
  (32.82 s), then pin_arm_c's magazine 0.89 s later; module 3's take and set take 13.49 s in stage 2. Then
  **pin_arm_a's two modules in series**: 87.74 s in stage 1, 10.75 of it waiting for pin_arm_b, and
  98.84 s in stage 2, 6.50 of it waiting for module_arm_a. Then pin_arm_b's swage 1/2 in stage 1 (9.53 s).
  The last set does not bind (87.97 s against pin_arm_a free at 90.48; 61.90 against 72.06). It is
  only 2.5 s behind in stage 1, because module 1's take follows module 2's set, which waits for rail 3's bolt.
- *The pin chain is not what holds them.* V1 with the plan's arms re-times to 0.00 s, because every
  module's h3 and h1 are on one arm. Taking out pin_arm_a's 10.75 s wait in stage 1 re-times to
  −0.67 s: pin_arm_b's own module 2 and its swage 1/2 are 0.67 s behind. 242's pin_arm_c locating where it
  swages, with V1, re-times to −0.67 (stage 1) and −2.72 (stage 2) at 9, and −3.28 / −2.47 at 8.
  The floors would take 3.84 / 3.53 s (242 against 234) and 4.50 / 5.00 s (251's V1 against V0) at 9.
  They get that by giving module 1's and module 4's holes to arms that have no plan pose there.
  244 found that those splits do not plan (g, g2, g3) or lose to the waits.
- *The plan's own loss is larger than any split.* Against the floor at the plan's own split the plan
  loses 13.79 / 14.95 s (stages 1 / 2, at 9). That is the passing waits on the path and moves and legs
  slower than the floor's model. The best split takes only 2.12 / 1.93 s more.
- *Why 244 realized nothing there.* Its splits (c3, d1, d2) moved h3 or h1 of modules 1 and 4
  to pin_arm_c inside the serial h0-h2-h3-h1 chain. That added pin_arm_c's move to the chain and
  left pin_arm_a's wait for pin_arm_b in place. Stage 3 at 9 gained because pin_arm_c's 42.75 s of
  passing waits on pin_arm_b sit there, and module 8's holes can leave pin_arm_b.

## R3: the levers, ranked

s off cycle_s at 9 / at 8, and on the mix ((Δ9 + Δ8) / 17 s a module); a lever counts at ≥ 0.5 s
a module on both seeds. Re-time: the path pieces a lever removes (`account_v14*.md`, 3-bay mean
unless "bay 0"); an upper bound. Re-plan: three bays, seed 1, against the committed plan, every
plan complete with no `fault:` line (`replan/`).

| # | lever | 9 | 8 | mix | method | note |
|---|---|---:|---:|---:|---|---|
| 1 | **Rails and bolts ahead of the sets** (new): a module's set after its two rails' sets, not their strap bolts | **−10.84** | **−7.47** | **−1.08** | **re-plan** (re-time, stage 1 of bay 0: −14.70 / −15.88) | seed 1 only. Its basis is open: no source says a module may or may not be set on a rail before its strap is bolted (`bay/sources.md` has none; `modules_start` is run 192's planner rule) |
| 2 | Path chosen by TOPP time (of the path tries, the quickest by the arm's TOPP timer) | −1.43 | −1.54 | −0.17 | re-plan (no re-time: the other tries' TOPP times are not in the plan) | the tries within 1.3 × the quickest by the datasheet profile, each TOPP-timed. A plan takes about twice as long |
| 3 | A stage's first module taken during the transfer | −3.86 | −2.15 | −0.35 | re-plan (re-time 10.75 / 9.18) | 222's `first_rail_early` rule applied to `module_take`. Stage 2 is then held by rails 5-6 and rail 6's bolt. At 8, stage 3's rails and bolts come onto the path (cycle_s terms: module_arm −6.82 → 11.58 s, bolt_arm 2.63 → 11.54) |
| 4 | Legs timed by TOPP | ≤ 7.84 | ≤ 7.21 | ≤ 0.89 | re-time (ceiling: each leg on the path at the leg law's full speed, d × (1 − scale)) | not re-planned (the six-plan cap: below). The branch has `SBA_LEGS_UNSCALED` for it |
| 5 | V1 realized (from R2) | 0.00 | 0.00 | 0.00 | re-time, bay 0, the plan's arms | with 242's pin_arm_c locating as well: −3.39 / −5.75 (bay 0, stages 1-2), ≤ 0.54. Bound V1 − V0 (`--exclude`): 14.53 / 15.00, ≤ 1.74 |
| 6 | Rail 8 and its bolts at 8 | 0.00 | ≤ 4.83 | ≤ 0.28 | re-time (bay 2 only: rail 8's take and set and its bolt open stage 3's path; the pieces a lever removes, rail 8's take 5.81 + its bolt 8.68 = 14.49, mean 4.83; bays 0-1: 0) | under 5 s a bay on cycle_s: not re-planned. Lever 1 removes the bolt part, lever 3 brings stage 3's rails onto the path |
| 7 | Stage 1's magazine take (pin_arm_c's, before module 0's set) | ≤ 0.89 | ≤ 0.89 | ≤ 0.10 | re-time (every bay: rail 1's bolt ends 0.89 s before it) | - |
| - | Umbrella: pin arms not waiting for others to pass | ≤ 14.79 | ≤ 15.25 | ≤ 1.77 | re-time, bay 0 (`retime.py`: the waits out, the rest as planned) | not re-planned: 230 showed these holds come from where the arms stand and work (`moves_against_motion` re-planned −0.75 / −0.50 at bay 0) |
| - | Umbrella: the module sets at the stage's opening | ≤ 63.46 | ≤ 65.84 | ≤ 7.61 | re-time, bay 0 (sets at 0) | lever 1 and 3 are parts of it |
| - | Track-limited seconds (255's lever, not priced here) | 17.93 | 17.98 | 2.11 | the account's term | the share a track at its maker's figures would remove is 255's |

Lever 1 nets 18.31 s over the two types and counts at seed 1; it was not planned at seed 2. Levers
2, 3, 5 (re-timed with the plan's arms), 6 and 7 are under the 0.5 bar; lever 4 is bounded at 0.89. **Re-plans:** the task allows six. They went
to levers 1, 2 and 3 at both types. Lever 4's re-time ceiling (7.84 / 7.21 s a bay) is over 5 s and it
was not re-planned: this is the "re-plans beyond the largest lever" that the task allows to be
dropped. The two umbrellas are not levers with a mechanism of their own. A re-time bound of the
lessons' tenfold kind is expected there: 230 re-planned the passing waits, and levers 1 and 3 are
parts of the sets umbrella.

## R5: seed 2 at 9

Planned here: cycle_s **390.09** (248's seed-2 figure: 390.09), `replan/account_seed2_v14.md`. The
terms that move with the seed (cycle_s, s):

| term | seed 1 | seed 2 | Δ |
|---|---:|---:|---:|
| exchange, transfers, floor, module_arm, pin process | 236.47 | 236.47 | 0.00 |
| module_arm_a on the path, less the floor | −20.61 | −20.02 | +0.59 |
| pin legs and settles; pin moves at the model | 33.34; 42.17 | 33.21; 41.77 | −0.13; −0.40 |
| pin moves against the model (track lifted) | 0.43 | 1.93 | +1.50 |
| track-limited seconds on the path | 17.93 | 18.49 | +0.56 |
| pin waits on the path | 81.08 | 78.25 | −2.83 |
| stage spans, mean (1 / 2 / 3) | 135.92 / 111.44 / 118.66 | 136.93 / 109.55 / 118.82 | +1.01 / −1.89 / +0.16 |

Only the paths, the track's share of them and the waits move with the seed. The track term holds to
0.6 s, so 255's term is not a seed artefact. The sums hold to 0.0020 s (`difference` lines).

## Reading the task

- "Track-limited seconds a term of their own": all three track limits of the planner's TOPP rows
  (acceleration, speed, servo force), lifted together; the acceleration alone is in `track_*.txt`.
- "The pin-side floor with three pin arms under 251's `--exclude`": 251's V0 (and V1) with
  `--reach checker --exclude`. 234's and 242's floors (the plan's reach) are given beside it,
  because they are what 244's re-plans could reach.
- "≥ 5 s a bay": the 3-bay mean (cycle_s) where the account gives one; bay 0 where only bay 0 is
  re-timed.
- The re-plans run on the analysis branch's planner with one env variable each. With none set, its
  code paths are main's (`git diff b0d6d00 org/257-where-v42-s-seconds-go-and-replan`).
