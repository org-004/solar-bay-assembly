# Where v39's seconds go at 8 and 9 modules, and the pin side's floor per stage (task 218)

Base: main at 45ae5e3 (v39 chosen since 585ddb1). v39 is `rover_cell_v11` (9 modules) and its
twin `rover_cell_v11_m8` (8), their committed seed-1 plans: **451.72 s at 9, 406.10 s at 8,
50.46 s a module** over the mix. Floor (`cycle_bound`): 215.36 s at 9, 196.70 s at 8.
Nothing here changes a layout, `versions.json` or a score.

## Commands (from the repository root, on main)

```
bazel build --config=agent //rover_cell/bound:cycle_bound
D=docs/rover-cell-v39-time
for n in v11 v11_m8; do
  bazel-bin/rover_cell/bound/cycle_bound rover_cell/bound/rover_cell_$n.json > $D/bound_$n.txt
  python3 -I $D/account_v39.py rover_cell/plans/rover_cell_$n.json $D/bound_$n.txt \
      rover_cell/bound/rover_cell_$n.json --chains > $D/account_$n.md
done
grep -h "difference" $D/account_v11.md $D/account_v11_m8.md   # R1: the sums against the plans

# R2's floor: OR-tools' CP-SAT (python3 -m pip install ortools); about 30 min (9) and 6 min (8)
for n in v11 v11_m8; do
  python3 -I $D/pin_floor.py rover_cell/plans/rover_cell_$n.json \
      rover_cell/layouts/rover_cell_$n.json > $D/pin_floor_$n.md
done

# R3's re-plan (path_tries 16) and R5 (seed 2): one plan each, about 10-20 min on 2 cores
python3 -I $D/make_pt16.py /tmp/v39pt16 && cp rover_cell/layouts/*.json /tmp/v39pt16/
cd bazel-bin/layout/plan_layout.runfiles/_main
LAYOUT_DIR=/tmp/v39pt16 taskset -c 0,1 ../../plan_layout rover_cell_v11_pt16 --seed 1 \
    --threads 2 --summary --out /tmp/v39pt16/rover_cell_v11_pt16.json   # also _m8_pt16; --seed 2
taskset -c 2,3 ../../plan_layout rover_cell_v11 --seed 2 --threads 2 --summary \
    --out /tmp/v39pt16/rover_cell_v11_s2.json                           # R5
cd -; python3 -I $D/account_v39.py /tmp/v39pt16/rover_cell_v11_s2.json $D/bound_v11.txt \
    rover_cell/bound/rover_cell_v11.json > $D/account_v11_seed2.md
```

| File | What it is |
|---|---|
| `planpath.py` | Reads a plan: stage windows, and each stage's critical path walked back from its close (run 188's walk of `tools/time/account.py`, clipped to the stage so its pieces tile it). |
| `account_v39.py` | R1: floor to plan, per stage, bay 0 and the 3-bay mean; R2's chains (`--chains`); the path pieces a lever would remove. |
| `pin_floor.py` | R2: each stage's pin-side floor on v39's geometry (below). |
| `make_pt16.py` | R3: v39's two layouts with `path_tries` 16, into a scratch directory. |
| `bound_v11.txt`, `bound_v11_m8.txt` | `cycle_bound`'s output on v39's bound files. |
| `account_v11.md`, `account_v11_m8.md`, `account_v11_seed2.md` | R1 and R2 tables (seed 2 at 9: R5). |
| `pin_floor_v11.md`, `pin_floor_v11_m8.md` | R2 floors with their schedules. |
| `replan/` | R3's four plans' summaries and accounts (`path_tries` 16, seeds 1 and 2, both types). |

## R1: from the floor to the plan

Each stage's span is cut by its critical path into pieces of one arm and one kind; each term is
what the path spends on it less what the floor gives it, so the terms of a stage add up to its
span exactly. The floor's stage term w_s is `cycle_bound`'s pin-arm group term (head + the
stage's pin work over two arms + moves + tail); its pin work is split here into process (12
holes x 8 s / 2 = 48 s) and visits (legs and settle, 7.68 s). One-bay floor = exchange +
transfers + Σ w_s = 217.63 s (9), 198.98 s (8).

| term (s) | source | 9, bay 0 | 9, cycle_s | 8, bay 0 | 8, cycle_s |
|---|---|---:|---:|---:|---:|
| exchange: tube in + clamp + bay out (cycle_s: share of 3 bays) | parameter file `exchange`; cycle_bound | 11.83 | 9.56 | 11.83 | 9.56 |
| transfers between stages (two, the least transfer) | cycle_bound `stages` | 15.24 | 15.24 | 15.24 | 15.24 |
| floor w_s (Σ of the three stages) | cycle_bound `stage N window` | 190.56 | 190.56 | 171.91 | 171.90 |
| module_arm (rail takes and sets) on the path, less the floor's head where it is this arm's | plan path; cycle_bound head | 58.33 | 55.00 | 45.48 | 42.15 |
| bolt_arm (strap bolts) on the path | plan path | 27.39 | 27.39 | 28.31 | 28.31 |
| module_arm_a (module take, hold, set) on the path, less the floor's head where it is this arm's | plan path; cycle_bound head | 13.58 | 20.48 | 32.35 | 32.62 |
| pin process on the path, less the even split of the stage's holes | plan path; layout process_s | 30.00 | 23.33 | 14.00 | 14.00 |
| pin legs and settles on the path, less the floor's visits | plan path; cycle_bound | 15.32 | 13.99 | 11.08 | 11.08 |
| pin moves at the time model (settle out), less the floor's moves | plan `model_s`; cycle_bound moves | 47.52 | 46.54 | 40.87 | 40.87 |
| pin moves slower than the time model (planned - model) | plan `planned_s - model_s` | 25.84 | 27.21 | 28.62 | 28.62 |
| pin arms waiting on the path (every one a wait for another arm to pass) | plan path | 27.00 | 22.42 | 13.75 | 11.75 |
| transfers beyond the least | plan events | 0.00 | 0.00 | 0.00 | 0.00 |
| **plan: one_bay_s (bay 0), cycle_s (3 bays)** | sum of the rows | **462.62** | **451.72** | **413.45** | **406.10** |

Sums against the plans' events: one_bay_s 462.6161 / 462.6161 (9), 413.4470 / 413.4470 (8);
cycle_s 451.7211 / 451.7216 and 406.0982 / 406.0987 (0.0004 s, rounding of the 3-bay mean).
Per stage and per bay: `account_v11.md`, `account_v11_m8.md`.

## R2: each stage of bay 0, its chain and its pin-side floor

The chain is the stage's critical path (from `account_v*.md`, `--chains`); s from the stage's opening.

| type, stage | plan span | chain (arm: steps, s) | gating arm |
|---|---:|---|---|
| 9, 1 | 146.20 | module_arm takes/sets rails 0, 1 (30.45, 1.75 of it waiting for bolt_arm to pass) → bolt_arm bolts rail 1 (8.57) → module_arm_a sets module 0 (8.29) → pin_arm_a locates/pins module 0, swages it, waits 4.50 for module_arm_a to pass (setting module 1), locates/pins module 1 (0.50 waiting for pin_arm_b) (84.68) → pin_arm_b swages 1/3, 1/2, back to wait (14.20) | pin_arm_a, its two modules serial |
| 9, 2 | 137.35 | module_arm rail 4 (13.04) → bolt rail 4 (10.25) → set module 3 (8.82) → pin_arm_a module 3 then 4, 6.00 waiting for module_arm_a to pass (setting module 4) (90.41) → pin_arm_b swages 4/3, 4/2, back (14.82) | pin_arm_a |
| 9, 3 | 152.00 | module_arm rails 7, 8 (25.12) → bolt rail 8 (8.57) → set module 7 (8.98) → pin_arm_b module 7's first three locate-pins, **16.00 waiting for pin_arm_a to pass** (working module 6 beside it), 7/1, swages 7/3, 7/2, module 8 whole, back (109.32) | pin_arm_b |
| 8, 1 | 148.48 | as at 9: rails 0, 1 (30.45) → bolt rail 1 (8.57) → set module 0 (8.29) → pin_arm_a modules 0, 1 (87.51) → pin_arm_b swages, back (13.65) | pin_arm_a |
| 8, 2 | 137.58 | as at 9 (13.04, 10.25, 8.82) → pin_arm_a modules 3, 4 (91.04) → pin_arm_b swages, back (14.43) | pin_arm_a |
| 8, 3 | 100.31 | module_arm rail 7 (12.28) → bolt rail 7 (9.49) → module_arm_a sets module 6, **takes module 7** (7.90), 0.75 waiting for pin_arm_a, sets 7 (27.76) → pin_arm_b 3.25 waiting for pin_arm_a, module 7's four locate-pins (35.10) → pin_arm_a swages 7/1, 7/0, back (15.68) | module_arm_a, then pin_arm_b |

At 9 stage 3 is bimodal: 152.0/152.9 s when pin_arm_b waits for pin_arm_a at module 7 (bays 0, 1),
141.3 s when pin_arm_a's module 6 is the chain instead (bay 2).

**The floor** (`pin_floor.py`): the least time from the stage's opening until both pin arms are
back at their wait poses with every hole of the stage located, pinned and swaged, given
- reach: an arm reaches a hole when the plan has it at that hole in some stage (slots are fixed:
  offsets 0 / -3.432 / -5.720 m are 0 / 3 / 5 pitches). This is 212's map: pin_arm_a slots 0, 1
  and h0-h1 of slot 2; pin_arm_b h2-h3 of slot 1, slots 2, 3. Four holes a stage are shared.
- process: locate 3 + pin 2 s at one visit, swage 3 s at its own; legs as planned (0.374 s in,
  0.290 s out); settle 0.3 s after every move. A swage may follow its own hole's pin with no move.
- order (`bay/bay_hardware.h`, `needs_of`): a module's locate-pins h0, h2, h3, h1 in series
  whichever arm does each; every swage after the module's last pin.
- moves at full joint speed: per joint a trapezoid at the KR 20's datasheet speed and speed / 0.3 s
  acceleration, the track at 1.5 m/s and 2 m/s², straight in joint space between the plan's own
  poses (a pose an arm has at no hole of this stage is its pose at the same slot and hole in
  another stage); no collision with the other arm.
- solved exactly: every assignment of the 8 shared steps to the arms (256) gets a Held-Karp and
  a release bound; in that order CP-SAT schedules each (fixed arms, optimal) until the bound
  reaches the best span. Every figure below is proven optimal for this model; the schedules
  printed in `pin_floor_v*.md` are one optimum each (a rerun may print another of equal span).

"free": every module set at the stage's opening (the pin side's own floor); "as set": each module
available when the plan's set ends (the pin side behind v39's module side).

| type, stage | plan span | module sets end | floor free | floor as set | v39's split as set | plan - as set |
|---|---:|---|---:|---:|---:|---:|
| 9, 1 | 146.20 | 0: 47.63, 2: 74.60, 1: 92.54 | 69.81 | 130.02 | 131.85 | 16.18 |
| 9, 2 | 137.35 | 3: 32.43, 5: 57.82, 4: 75.32 | 69.23 | 114.29 | 114.96 | 23.05 |
| 9, 3 | 152.00 | 7: 43.00, 6: 60.68, 8: 78.76 | 69.87 | 124.12 | 125.02 | 27.88 |
| 8, 1 | 148.48 | 0: 47.63, 2: 74.17, 1: 92.11 | 70.37 | 129.78 | 131.26 | 18.71 |
| 8, 2 | 137.58 | 3: 32.43, 5: 58.14, 4: 75.64 | 68.15 | 113.93 | 114.39 | 23.65 |
| 8, 3 | 100.31 | 6: 31.91, 7: 49.85 | 47.34 | 85.77 | 87.91 | 14.54 |
| **bay 0, 9 / 8** | 435.54 / 386.37 | | 208.92 / 185.85 | 368.43 / 329.48 | 371.83 / 333.56 | 67.11 / 56.90 |

Read: the pin side alone needs about 70 s a 3-module stage (each arm ~48 s of process + ~22 s of
moves, legs and settles), above `cycle_bound`'s 62-66 s window because its moves are timed from
real poses. Behind v39's module side it cannot finish before 86-130 s: the stage's last module
is set 50-93 s after the opening, and what must follow it (its four serial locate-pins, swages,
the other work left, the return) takes 36-45 s. So 159.5 s (9) and 143.6 s (8) of bay 0 are the module side's timing,
and 67.1 / 56.9 s are the pin side's own loss behind it. v39's hole split costs 0.5-2.1 s a
stage against the best split (212's closure holds).

## R3: the levers, ranked

s off cycle_s at 9 / at 8, and on the mix ((Δ9 + Δ8) / 17 s a module). "Re-time" removes a
piece of the critical path at the plan's own step durations, the mean over 3 bays
(`account_v*.md`, "Pieces of the path"): an upper bound, as the next chain may take over.
"Bound" is from the floors above (bay 0).

| # | lever | 9 | 8 | mix | method | needs |
|---|---|---:|---:|---:|---|---|
| 1 | Modules set without waiting for their rails' strap bolts | ≤ 27.39 | ≤ 28.31 | ≤ 3.28 | re-time | the owner: a process rule (`RailsBoltedBefore`; the strap clamps the rail) |
| 2 | Pin arms not waiting for each other (or module_arm_a) to pass | ≤ 22.42 | ≤ 11.75 | ≤ 2.01 | re-time | planner: moves are planned against the other arms at wait (`AllAtWait`) |
| 3 | A stage's first rail taken before the stage opens (held through the transfer) | ≤ 14.17 | ≤ 14.17 | ≤ 1.67 | re-time | planner and verifier rule R1 (nothing held through a transfer) |
| 4 | Transfer / bay out once the pin arms are clear, not home | ≤ 9.60 | ≤ 8.78 | ≤ 1.08 | re-time | code (`bay_out_when_clear` was retired in the rewrite) |
| 5 | Better pin-arm paths: `path_tries` 16 (was 8) | 5.61 / 0.26 | 1.68 / 4.98 | 0.43 / 0.31 | **re-planned**, seeds 1 / 2 | layout data only; re-time bound was 27.21 / 28.62 |
| 6 | module_arm_a's take on the path (at 8: stage 3's second module; at 9: bay 2 only) | ≤ 2.67 | ≤ 8.71 | ≤ 0.67 | re-time | module_arm_a holds one module; order closed (208) |
| 7 | Best hole split per stage | ≤ 3.40 | ≤ 4.08 | ≤ 0.44 | bound (floor as set) | closed: 212 re-planned every reachable split, none gains |
| - | Umbrella: the pin side to its floor behind v39's module side | ≤ 67.11 | ≤ 56.90 | ≤ 7.29 | bound | 2, 5, 7 and the pin arm's serial order |
| - | Umbrella: the module side's timing (sets earlier) | ≤ 159.52 | ≤ 143.62 | ≤ 17.83 | bound | 1, 3, a faster or second module arm (torque limit out of scope) |

**The re-plan check (lever 5)**, both types, seeds 1 and 2, three bays, every plan complete and
verified (`replan/`): cycle_s 451.72 → 446.11 and 406.10 → 404.42 at seed 1 (mix 50.46 → 50.03);
447.05 → 446.79 and 404.92 → 399.94 at seed 2 (50.12 → 49.81). The gain holds on both seeds
(0.43, 0.31 s a module) but **not through the term the re-time named**: "pin moves slower than
the time model" fell only 0.63 s (9) and 3.06 s (8) at seed 1; the rest is where the path goes,
mostly stage 3 at 9 (bay 1: 152.94 → 140.52 s, the passing wait gone). The re-time bound
(27-29 s) overstates this lever about tenfold. The pt16 plans were not scored (torque gate and
physics not run), so they are a candidate, not a version.

**188's levers now exhausted by v39**: take-ahead (192: module takes are off bay 0's path in
stages 1-2), the legs at their caps (193), torque-timed moves (209; the limit is out of scope),
the swage split (192/208: loses on this order), the module order (208), the hole split (212;
≤ 0.44 s a module by the floor above), and the exchange and transfers (plan = floor, 0.00 s).

## R5: seed 2 at 9 modules

Planned here; its summary equals run 209's `docs/rover-cell-r1/run209/v11_s2.txt` line for line
(planning time aside). cycle_s 447.05 (seed 1: 451.72). The terms that move with the seed:

| term (cycle_s, s) | seed 1 | seed 2 | Δ |
|---|---:|---:|---:|
| floor, exchange, transfers, module_arm, bolt_arm | 297.75 | 297.75 | 0.00 |
| module_arm_a on the path | 20.48 | 26.26 | +5.78 |
| pin process on the path | 23.33 | 16.67 | -6.66 |
| pin legs and settles | 13.99 | 12.66 | -1.33 |
| pin moves at the model | 46.54 | 45.55 | -0.99 |
| pin moves slower than the model | 27.21 | 28.41 | +1.20 |
| pin waits (passing) | 22.42 | 19.75 | -2.67 |
| stage spans, mean (1 / 2 / 3) | 142.71 / 135.46 / 148.75 | 142.83 / 135.27 / 144.15 | stage 3 -4.60 |

Stages 1 and 2, the module side and the bolts hold to 0.2 s; stage 3 at 9 is where the seed
acts (bay 1's stage 3: 152.94 → 140.33 s, the same flip between pin_arm_b's passing wait and
pin_arm_a's module 6 as in R3's re-plan).
