# The pin side's floor when reach does not bind (task 247)

v41 (`rover_cell_v13`, 9 modules) and its twin `rover_cell_v13_m8` (8), seed 1's committed plans,
bay 0, per stage, free (every module set at the stage's opening) and as set (each module from the
plan's module_set end). Base: 242's floor with its full tool set (all three pin arms locate, pin
and swage; `docs/rover-cell-pin-floor/floor_<type>_c_pins.md`), whose reach is the plan's poses.
This directory changes only reach and the number of arms. **Every figure is a bound (a floor
change), not a plan.** No layout, plan or version changed.

## Commands

From the repository's root; OR-tools' CP-SAT (`python3 -m pip install ortools`, 9.15 here).

```sh
D=docs/rover-cell-pin-reach
# 1. The checker's reach (only to rebuild reach_poses.json; ~2-5 min a probe, one at a time):
python3 -I $D/make_probes.py           # /tmp/lay/rover_cell_v13_reach_{a,b,c}.json
cp rover_cell/layouts/*.json /tmp/lay/
bazel build --config=agent //layout:check_layout
for x in a b c; do (cd bazel-bin/layout/check_layout.runfiles/_main && LAYOUT_DIR=/tmp/lay \
  ../../check_layout rover_cell_v13_reach_$x --report-out /tmp/rep_$x.json); done
python3 -I $D/extract_poses.py /tmp/rep_a.json /tmp/rep_b.json /tmp/rep_c.json > $D/reach_poses.json
# 2. The floors: 16 files, two solvers side by side, 2 workers each (~45 min on 4 cores):
sh $D/run_all.sh
#    R1's floor at 9 alone (~5 min), byte-identical on a re-run (deterministic time limit):
python3 -I $D/pin_reach.py rover_cell/plans/rover_cell_v13.json rover_cell/layouts/rover_cell_v13.json \
  --reach checker > $D/floor_v13_r1.md
# 3. The tables below:
python3 -I $D/table.py
```

| file | what |
|---|---|
| `make_probes.py` | Three probe layouts from v41: pin arm x given every hole (locate, pin, swage), the others none. Never planned. Only the 9-module layout: the twin puts modules 0-7 on the same slots at the same offsets. |
| `extract_poses.py`, `reach_poses.json` | Per arm and hole: whether it counts, and the checker's approach and retreat poses of its locate and swage, kept by slot; the probes' rover and gap tolerance rows. |
| `pin_reach.py` | The floor. Imports 242's `pin_floor_c.py` (and through it 234's `pin_floor.py`) unchanged; adds the checker's poses, the index extension and a fourth arm. |
| `run_all.sh`, `floor_<type>_<variant>.md` | Every run and its output: per stage free / as set (proven, or best, bound and gap), indexes used, process bounds, the reach used with each pose's source, every schedule. |
| `table.py` | The tables below. |

## Model and readings

242's model unchanged: locate+pin 5 s at one visit, swage 3 s; the plan's least legs (pin_arm_c's
locate-pin legs are its swage legs); KR 20 joint trapezoids at datasheet speed after a 0.3 s ramp,
track 1.5 m/s and 2 m/s², 0.3 s settle; a module's locate-pins h0, h2, h3, h1 in turn, its swages
after its last pin; the other arms, collisions and magazines left out. CP-SAT on the whole stage
with each step's arm free, 1 worker, deterministic limit 60, seed 1 (242's 2 interleaved workers
left an open stage's bound 0.1 s apart between runs; one worker prints the same file every run).

- **R1, the checker's reach** (`--reach checker`). An arm works a hole where the plan has it at
  that slot and hole (234's map), else where `check_layout` posed it in its probe. A hole counts
  when its work, approach and retreat poses are reached and every nominal row naming it (reach,
  clearance, approach of its locate, pin and swage) passes. Result: **pin_arm_c counts at all 36
  holes** from its base at x 1.507 (its 5.35 m track spans every slot); pin_arm_a at 26 and
  pin_arm_b at 22, none beyond their plan reach (pin_arm_a fails reach at slot 2 h3 and slot 3
  h1-h3 and clearance, 0.020 m, at slot 2 h2 and slot 3 h0; pin_arm_b fails reach at slot 0 and
  slot 1 h0-h1). pin_arm_c's probe passes every nominal row; it fails only tolerance rows: the
  rover's place (across −100 mm 0.0247 m short at 8/3, along +100 mm at 8/2, heading ±1°, corners
  at 0/0) and the lane gap at 1,866 mm (−0.003 m at 8/2, misaligned −25 mm). Those summary rows
  name only their least item, so which other holes they touch is not known; **the reading counts
  holes that fail only rover-place or lane-gap tolerance rows** (the spec names the rover's; the
  gap rows are the lane's tolerance of the same kind). Poses for holes with no plan pose (pin_arm_c
  at 0/0-0/3, 1/0, 1/2, 2/0-2/2, 3/0, 3/2 by slot/hole) are the checker's approach and retreat
  poses (`reach_poses.json`), with the arm's own least legs and the same move model.
- **R2, any arm at any hole** (`--reach any`). A hole outside an arm's R1 reach is worked with the
  rover indexing the tube by k module pitches (1.144 m) so that it comes to the nearest slot where
  the arm works the same hole number; the arm's pose is its R1 pose there and every move is from
  the same model. Only pin_arm_a (slot 2 h2-h3, slot 3; k = +1, +2) and pin_arm_b (slot 0, slot 1
  h0-h1; k = −1, −2) need it. **Indexes a stage needs** for every arm to work every hole: offsets
  −2, −1, +1 (stages 1, 2) or −1, +1, +2 (stage 3 at 9), and −1, +1 (stage 3 at 8), one index per
  offset plus one back: **4, 4, 4 at 9 and 4, 4, 3 at 8**. Index time is added to the stage's span
  (`--index-s`, no process while the tube moves). With 0 s the figure is a relaxation (the tube's
  place shared by the arms is left out), so a true floor of any-reach work; with 6.5 s it is that
  additive estimate. **At 6.5 s no stage's best schedule uses an index** (R1's reach is cheaper).
- **R3, a fourth arm** (`--arms 4`): `pin_arm_d`, a KR 20 identical to pin_arm_c (speeds, track,
  legs, wait pose, poses, R2's reach), not placed, colliding with nothing: a ceiling.
- **R6** (`--no-moves`): every pin-arm move 0 s, its settle included; legs and process kept.

**Proof.** Every as-set figure is proven but stage 3 at 9 under R1 (86.35, bound 82.83, gap
3.52) and under R2 at 6.5 s (86.35, bound 82.77, gap 3.58). Every free figure of R1-R3 is open
but stage 3 at 8 (gaps 7.7-21.4 s a stage):
with every step's arm free the solver's bound stays near the process bound (32 s a stage over 3
arms). The tables' Δ use the solver's bound (the most the lever could give) and give the best
span's Δ beside it. 242's figures are proven.

Check of the code: with an empty `reach_poses.json`, `--reach checker` (then on 2 workers)
reproduces 242's R1 at 9 to the hundredth where both prove (56.87 / 124.75, 58.79 / 96.34 free / as set).

## Results (output of `table.py`)
### With moves (242's move model)

free (bay 0, Σ of the three stages, s; a bound, a floor change, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span | expected at 244's share (s a module) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 242's floor: all three arms locate, pin, swage; reach = plan poses | 168.38 | +0.00 | 155.36 | +0.00 | **+0.00** | +0.00 | +0.00 |
| R1: reach = the checker's, from each arm's present base | 99.46 (best 146.95) | -68.92 | 104.73 (best 133.48) | -50.63 | **-7.03** | -2.55 | -0.90 |
| R2: any arm at any hole, index 0 s | 95.96 (best 142.91) | -72.42 | 100.32 (best 130.56) | -55.04 | **-7.50** | -2.96 | -0.98 |
| R2: any arm at any hole, index 6.5 s | 85.71 (best 147.48) | -82.67 | 94.25 (best 133.48) | -61.11 | **-8.46** | -2.52 | -1.08 |
| R3: R2 + a fourth KR 20 (unplaced), index 0 s | 95.30 (best 119.53) | -73.08 | 96.35 (best 111.81) | -59.01 | **-7.77** | -5.44 | -1.14 |
| R3: R2 + a fourth KR 20 (unplaced), index 6.5 s | 97.02 (best 121.54) | -71.36 | 93.04 (best 113.14) | -62.32 | **-7.86** | -5.24 | -1.10 |

as set (bay 0, Σ of the three stages, s; a bound, a floor change, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span | expected at 244's share (s a module) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 242's floor: all three arms locate, pin, swage; reach = plan poses | 309.59 | +0.00 | 285.66 | +0.00 | **+0.00** | +0.00 | +0.00 |
| R1: reach = the checker's, from each arm's present base | 303.16 (best 306.68) | -6.43 | 284.62 | -1.04 | **-0.44** | -0.23 | -0.25 |
| R2: any arm at any hole, index 0 s | 302.66 | -6.93 | 284.57 | -1.09 | **-0.47** | -0.47 | -0.27 |
| R2: any arm at any hole, index 6.5 s | 303.10 (best 306.68) | -6.49 | 284.62 | -1.04 | **-0.44** | -0.23 | -0.25 |
| R3: R2 + a fourth KR 20 (unplaced), index 0 s | 291.51 | -18.08 | 272.88 | -12.78 | **-1.82** | -1.82 | -0.53 |
| R3: R2 + a fourth KR 20 (unplaced), index 6.5 s | 294.59 | -15.00 | 272.97 | -12.69 | **-1.63** | -1.63 | -0.41 |

Per stage (best span; `/b` the bound where not proven):

| type, stage | 242 | 242 | r1 | r1 | r2_idx0 | r2_idx0 | r2_idx6.5 | r2_idx6.5 | r3_idx0 | r3_idx0 | r3_idx6.5 | r3_idx6.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| | free | as set | free | as set | free | as set | free | as set | free | as set | free | as set |
| 9, 1 | 56.87 | 124.75 | 48.96/b32.75 | 123.99 | 46.53/b31.80 | 123.99 | 48.96/b28.46 | 123.99 | 40.18/b31.57 | 119.68 | 40.54/b32.25 | 119.77 |
| 9, 2 | 58.79 | 96.34 | 48.27/b33.28 | 96.34 | 47.23/b31.96 | 96.34 | 48.27/b28.41 | 96.34 | 39.52/b31.72 | 92.41 | 39.63/b31.88 | 92.41 |
| 9, 3 | 52.72 | 88.50 | 49.72/b33.43 | 86.35/b82.83 | 49.15/b32.20 | 82.33 | 50.25/b28.84 | 86.35/b82.77 | 39.83/b32.01 | 79.42 | 41.37/b32.89 | 82.41 |
| 8, 1 | 56.87 | 124.09 | 48.77/b33.85 | 123.33 | 46.77/b31.78 | 123.33 | 48.77/b28.43 | 123.33 | 39.45/b31.68 | 119.02 | 40.62/b28.22 | 119.11 |
| 8, 2 | 58.79 | 96.46 | 47.47/b33.64 | 96.46 | 47.38/b32.13 | 96.46 | 47.47/b28.58 | 96.46 | 39.52/b31.83 | 92.52 | 39.63/b31.93 | 92.52 |
| 8, 3 | 39.70 | 65.11 | 37.24 | 64.83 | 36.41 | 64.78 | 37.24 | 64.83 | 32.84 | 61.34 | 32.89 | 61.34 |

### R6: 0 s moves (process time, legs and order alone); Δ against 242's 0 s-move floor

free (bay 0, Σ of the three stages, s; a bound, a floor change, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span | expected at 244's share (s a module) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 242's floor, 0 s moves | 134.48 | +0.00 | 125.06 | +0.00 | **+0.00** | +0.00 | +0.00 |
| R1, 0 s moves | 83.36 (best 111.45) | -51.12 | 86.80 (best 105.38) | -38.26 | **-5.26** | -2.51 | -0.59 |
| R2, 0 s moves (index 0 s) | 82.29 (best 111.45) | -52.19 | 85.94 (best 105.38) | -39.12 | **-5.37** | -2.51 | -0.60 |
| R3, 0 s moves (index 0 s) | 82.29 (best 97.35) | -52.19 | 82.33 (best 92.37) | -42.73 | **-5.58** | -4.11 | -0.75 |

as set (bay 0, Σ of the three stages, s; a bound, a floor change, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span | expected at 244's share (s a module) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 242's floor, 0 s moves | 296.13 | +0.00 | 276.61 | +0.00 | **+0.00** | +0.00 | +0.00 |
| R1, 0 s moves | 294.70 | -1.43 | 276.60 | -0.01 | **-0.08** | -0.08 | -0.06 |
| R2, 0 s moves (index 0 s) | 294.69 | -1.44 | 276.60 | -0.01 | **-0.09** | -0.09 | -0.06 |
| R3, 0 s moves (index 0 s) | 283.76 | -12.37 | 265.66 | -10.95 | **-1.37** | -1.37 | -0.36 |

Per stage (best span; `/b` the bound where not proven):

| type, stage | 242 | 242 | r1_no_moves | r1_no_moves | r2_no_moves | r2_no_moves | r3_no_moves | r3_no_moves |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| | free | as set | free | as set | free | as set | free | as set |
| 9, 1 | 46.62 | 121.25 | 37.15/b27.86 | 121.25 | 37.15/b27.43 | 121.25 | 32.45/b27.43 | 117.61 |
| 9, 2 | 46.62 | 93.99 | 37.15/b27.86 | 93.99 | 37.15/b27.43 | 93.99 | 32.45/b27.43 | 90.34 |
| 9, 3 | 41.24 | 80.89 | 37.15/b27.64 | 79.46 | 37.15/b27.43 | 79.45 | 32.45/b27.43 | 75.81 |
| 8, 1 | 46.62 | 120.59 | 37.15/b27.86 | 120.59 | 37.15/b27.43 | 120.59 | 32.45/b27.43 | 116.95 |
| 8, 2 | 46.62 | 94.10 | 37.15/b27.86 | 94.10 | 37.15/b27.43 | 94.10 | 32.45/b27.43 | 90.45 |
| 8, 3 | 31.82 | 61.92 | 31.08 | 61.91 | 31.08 | 61.91 | 27.47 | 58.26 |

### What binds (R5): busiest arm (s of process), last step; as set: last module set and the span after it

| variant | type, stage | free: busiest; last step | as set: busiest; last step | as set: last set (s) → span after it |
|---|---|---|---|---|
| r1 | 9, 1 | pin_arm_a 32; pin_arm_b swage 2/2 | pin_arm_c 38; pin_arm_a swage 1/0 | 94.25 → 29.74 |
| r1 | 9, 2 | pin_arm_c 32; pin_arm_b swage 5/2 | pin_arm_c 38; pin_arm_a swage 4/0 | 66.98 → 29.36 |
| r1 | 9, 3 | pin_arm_a 32; pin_arm_b swage 8/3 | pin_arm_a 38; pin_arm_b swage 8/2 | 52.45 → 33.90 |
| r1 | 8, 1 | pin_arm_c 32; pin_arm_b swage 2/2 | pin_arm_c 38; pin_arm_a swage 1/0 | 93.59 → 29.74 |
| r1 | 8, 2 | pin_arm_a 32; pin_arm_a swage 4/0 | pin_arm_c 41; pin_arm_a swage 4/0 | 67.09 → 29.37 |
| r1 | 8, 3 | pin_arm_a 24; pin_arm_a swage 6/0 | pin_arm_a 27; pin_arm_b swage 7/0 | 34.90 → 29.93 |
| r2_idx0 | 9, 1 | pin_arm_c 32; pin_arm_c swage 0/3 | pin_arm_c 38; pin_arm_a swage 1/0 | 94.25 → 29.74 |
| r2_idx0 | 9, 2 | pin_arm_a 32; pin_arm_b swage 5/2 | pin_arm_a 42; pin_arm_a swage 4/0 | 66.98 → 29.36 |
| r2_idx0 | 9, 3 | pin_arm_a 35; pin_arm_a swage 7/3 | pin_arm_a 39; pin_arm_a swage 8/0 | 52.45 → 29.88 |
| r2_idx0 | 8, 1 | pin_arm_a 32; pin_arm_c swage 0/3 | pin_arm_b 38; pin_arm_a swage 1/0 | 93.59 → 29.74 |
| r2_idx0 | 8, 2 | pin_arm_b 32; pin_arm_a swage 4/0 | pin_arm_b 35; pin_arm_a swage 4/0 | 67.09 → 29.37 |
| r2_idx0 | 8, 3 | pin_arm_a 24; pin_arm_a swage 6/0 | pin_arm_a 24; pin_arm_a swage 7/0 | 34.90 → 29.88 |
| r2_idx6.5 | 9, 1 | pin_arm_a 32; pin_arm_b swage 2/2 | pin_arm_a 36; pin_arm_a swage 1/0 | 94.25 → 29.74 |
| r2_idx6.5 | 9, 2 | pin_arm_c 32; pin_arm_b swage 5/2 | pin_arm_a 46; pin_arm_a swage 4/0 | 66.98 → 29.36 |
| r2_idx6.5 | 9, 3 | pin_arm_a 32; pin_arm_b swage 8/2 | pin_arm_c 39; pin_arm_b swage 8/0 | 52.45 → 33.90 |
| r2_idx6.5 | 8, 1 | pin_arm_a 32; pin_arm_b swage 2/2 | pin_arm_c 37; pin_arm_a swage 1/0 | 93.59 → 29.74 |
| r2_idx6.5 | 8, 2 | pin_arm_a 32; pin_arm_a swage 4/0 | pin_arm_c 44; pin_arm_a swage 4/0 | 67.09 → 29.37 |
| r2_idx6.5 | 8, 3 | pin_arm_a 24; pin_arm_a swage 6/0 | pin_arm_a 25; pin_arm_b swage 7/0 | 34.90 → 29.93 |
| r3_idx0 | 9, 1 | pin_arm_b 27; pin_arm_c swage 0/3 | pin_arm_b 26; pin_arm_d swage 1/3 | 94.25 → 25.43 |
| r3_idx0 | 9, 2 | pin_arm_a 24; pin_arm_a swage 3/2 | pin_arm_a 36; pin_arm_d swage 4/1 | 66.98 → 25.43 |
| r3_idx0 | 9, 3 | pin_arm_a 27; pin_arm_a swage 6/2 | pin_arm_d 32; pin_arm_a swage 8/0 | 52.45 → 26.97 |
| r3_idx0 | 8, 1 | pin_arm_a 24; pin_arm_b swage 1/0 | pin_arm_b 34; pin_arm_d swage 1/1 | 93.59 → 25.43 |
| r3_idx0 | 8, 2 | pin_arm_a 24; pin_arm_a swage 3/2 | pin_arm_a 27; pin_arm_d swage 4/3 | 67.09 → 25.43 |
| r3_idx0 | 8, 3 | pin_arm_a 21; pin_arm_a swage 7/2 | pin_arm_c 21; pin_arm_d swage 7/0 | 34.90 → 26.44 |
| r3_idx6.5 | 9, 1 | pin_arm_a 27; pin_arm_a swage 0/2 | pin_arm_a 35; pin_arm_d swage 1/3 | 94.25 → 25.52 |
| r3_idx6.5 | 9, 2 | pin_arm_a 27; pin_arm_a swage 4/0 | pin_arm_a 37; pin_arm_d swage 4/1 | 66.98 → 25.43 |
| r3_idx6.5 | 9, 3 | pin_arm_b 27; pin_arm_a swage 6/0 | pin_arm_a 35; pin_arm_b swage 8/3 | 52.45 → 29.96 |
| r3_idx6.5 | 8, 1 | pin_arm_a 27; pin_arm_a swage 0/3 | pin_arm_a 35; pin_arm_d swage 1/1 | 93.59 → 25.52 |
| r3_idx6.5 | 8, 2 | pin_arm_a 27; pin_arm_a swage 4/0 | pin_arm_a 37; pin_arm_d swage 4/1 | 67.09 → 25.43 |
| r3_idx6.5 | 8, 3 | pin_arm_a 21; pin_arm_a swage 7/0 | pin_arm_d 23; pin_arm_d swage 7/0 | 34.90 → 26.44 |

## Reading

- **As set, every stage at 9 and 8 ends 29.4-29.9 s after its last module is set with three arms
  (33.9 in stage 3 at 9 under R1 and R2 at 6.5 s, both open; 25.4-27.0 s with four, 30.0 in one)**: that module's serial locate-pins h0, h2, h3, h1 (20 s), legs and moves,
  and its four swages over the arms. Behind v41's module sets that chain binds, not reach; the
  arm that does the last step is pin_arm_a or pin_arm_b with three arms (table above).
- **Free, the pin side's own floor**: reach lets pin_arm_c take slot 0 and the h0/h2 holes, and the
  best schedules spread 32 s of process an arm; the best spans fall 21.4 / 21.9 s (R1, 9 / 8), but
  the proof is open, so the bound only says "at most 69 / 51 s".
- **Verdict, reach (R1, R2)**: as-set bound **−0.44 (R1; best span −0.23) / −0.47 (R2, 0 s index) /
  −0.44 (R2, 6.5 s; best −0.23) s a module**, all under 1.5 by at least 1.03. **Reach is not a lever** behind v41's module sets, whether
  by new poses, base moves or indexing: not worth a planner or geometry task for the mix figure.
- **Verdict, a fourth arm (R3)**: as-set ceiling **−1.82 s a module (0 s index) / −1.63 (6.5 s)**,
  over the 1.5 bar by 0.32 / 0.13 s, for an unplaced arm that collides with nothing; at 244's share
  −0.53 / −0.41. By the rule it is worth a task, but only a placement (geometry) task can tell
  whether a real fourth arm keeps the 4-way swage split that makes the gain (25.4 against 29.4 s
  after the last set); the margin is thin.
