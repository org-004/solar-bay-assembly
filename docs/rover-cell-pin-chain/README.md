# A module's holes pinned in parallel: basis and floor (task 251)

v41 (`rover_cell_v13`, 9 modules) and its twin `rover_cell_v13_m8` (8), seed 1's committed plans,
bay 0, per stage, free (every module set at the stage's opening) and as set (each module from the
plan's module_set end). Base: 247's R1 (`docs/rover-cell-pin-reach/`, the checker's reach, three
pin arms that all locate, pin and swage). Only the order inside a module changes. **Every figure
is a bound (a floor change), not a plan.** Nothing under `layout/`, `rover_cell/` or `bay/` changed.

**Result.** As-set bounds against V0, s a module on the mix: **V1 −1.56** (proven floors; at most
−1.77 if V0's one open stage closes at its best span), V2 −3.02, V3 −4.39. Only V1 has a basis
(R1 below): V2 and V3 swage a hole before the module is fully located, which our own plays say can
lock it with a hole outside its pin. **Verdict: V1 is worth a planner task, by 0.06 s over the
1.5 s bar** (−0.27 s a module at 244's realized share); V2 and V3 are not (contradicted). Under
C16's 50 mm between two arms at one module (R5) V1 loses nothing and its gain over V0 so
re-solved is −1.64. A fourth KR 20 (R6) still adds −1.58 s a module once the chain is V1.

## Commands

From the repository's root; OR-tools' CP-SAT (`python3 -m pip install ortools`, 9.15 here).

```sh
D=docs/rover-cell-pin-chain
# 1. The floors: 10 files, two solvers side by side, 1 worker each (~35 min on 4 cores):
sh $D/run_all.sh
#    V0 at 9 alone (~7 min) reproduces 247's R1 below its first two lines:
python3 -I $D/pin_chain.py rover_cell/plans/rover_cell_v13.json rover_cell/layouts/rover_cell_v13.json \
  --chain V0 --reach checker 2>/dev/null | tail -n +3 | cmp - docs/rover-cell-pin-reach/floor_v13_r1.md
#    V1 at 9 alone (~4 min), byte-identical to the committed file:
python3 -I $D/pin_chain.py rover_cell/plans/rover_cell_v13.json rover_cell/layouts/rover_cell_v13.json \
  --chain V1 --reach checker 2>/dev/null | cmp - $D/floor_v13_v1.md
# 2. R5: the checker's work poses (247's probes, 2-5 min each, one at a time), the distances, the
#    pairs under 50 mm, and every variant re-solved without them (~40 min):
python3 -I docs/rover-cell-pin-reach/make_probes.py && cp rover_cell/layouts/*.json /tmp/lay/
bazel build --config=agent //layout:check_layout
bazel build --config=agent --check_visibility=false //$D:arm_gap   # layout_check is visible to //physics only
R=$PWD/bazel-bin/layout/check_layout.runfiles/_main
for x in a b c; do (cd $R && LAYOUT_DIR=/tmp/lay ../../check_layout rover_cell_v13_reach_$x \
  --report-out /tmp/rep_$x.json); done
G="$PWD/bazel-bin/$D/arm_gap $R $PWD/rover_cell/layouts/rover_cell_v13.json /tmp/rep_a.json /tmp/rep_b.json /tmp/rep_c.json"
python3 -I $D/gap_pairs.py --exclude $G > $D/exclude_50mm.json
sh $D/run_r5.sh
python3 -I $D/gap_pairs.py $G $D/floor_*_v[0-3].md > $D/pairs_unconstrained.md
python3 -I $D/gap_pairs.py $G $D/floor_*_c16.md > $D/pairs_c16.md
# 3. The tables below:
python3 -I $D/table.py
```

OR-tools 9.15 aborts now and then in these runs (`free(): invalid next size (fast)`, a heap fault
inside CP-SAT, at least 7 of 27 runs here, one job three times in a row); the file is then left empty. Run that job
again: every re-run that finished printed the same bytes (V1 at 8 and at 9 with `--exclude`
checked by `cmp`).

| file | what |
|---|---|
| `pin_chain.py` | The floor. Imports 247's `pin_reach.py` (so 242's and 234's) unchanged; copies its `solve` with the per-module precedences (pin_reach.py lines 147-154) replaced by `chain()`; `--exclude` adds R5's pairs. |
| `run_all.sh`, `floor_<type>_v<k>.md` | V0-V3 at 9 (`v13`) and 8 (`v13_m8`); `floor_<type>_v1_r3.md` is R6. Each: per stage free / as set (proven, or best, bound and gap), process bounds, reach used, every schedule. |
| `arm_gap.cc`, `BUILD.bazel` | The least distance between two pin arms (links, carriages, pin tools) at given poses, by the checker's own scene and `LeastDistance` (`layout/layout_scene.h`). |
| `gap_pairs.py`, `exclude_50mm.json` | R5: distances at the checker's work poses for the pairs a schedule works together (`pairs_*.md`), and every same-module pair of steps under 50 mm (188 of 816). |
| `run_r5.sh`, `floor_<type>_v<k>_c16.md`, `pairs_c16.md` | Every variant re-solved with those pairs kept apart in time; the check that none is left. |
| `table.py` | The tables below. |

## The variants (lp = locate and pin, one visit, 5 s; swage 3 s)

| | order inside a module |
|---|---|
| V0 | lp h0, h2, h3, h1 one after another; the four swages after lp h1 (247's R1, unchanged) |
| V1 | lp h0 then lp h2 (the locating pair: the order now uses h0 then h2); then lp h3 and lp h1 in any order, at the same time if two arms reach them; swages after all four |
| V2 | V1, and each hole's swage after its own lp only |
| V3 | no order: every lp from the module's set, each swage after its own lp (a ceiling) |

Holes (`bay/bay_hardware.h:415-418`): h0, h1 on rail m, h2, h3 on rail m+1 (1,096 mm along the
tube); h0, h2 at x −200 mm, h1, h3 at +200 mm. V1's parallel pair h3, h1 is on two rails.
Model, reach, legs, moves, process times and solver are 247's (1 worker, deterministic limit 60,
seed 1). The model has no arm-against-arm collision: R5 adds it for one module's holes.

## R1: the basis

**Where the order comes from in the code.**

| where | what |
|---|---|
| `bay/bay_hardware.h:52-66`, `:574-578` | the locating move; `kLocateOrder = {0, 2, 3, 1}`, `kSwageOrder = {1, 3, 2, 0}` "once all four pins are in" |
| `bay/sources.md:494-502` (all `ours`) | "Holes located: all 4, each just before its own pin"; "Order 0, 2, 3, 1. Hole 0 first. Hole 2 is next: it is on the other rail"; "Swaging: the four collars once all four pins are in ... A swaged collar clamps the module, which could then no longer be moved" |
| `bay/sources.md:504-513` | why: hole 0 places one point, hole 2 turns the module about pin 0 (removes yaw); "Holes 3 and 1 then differ from their neighbours only by the module's own tolerance and the turn left over, and the nose takes that up too". Two noses with pins in the other two "would not do" (all four must be located) |
| `bay/sources.md:565-574` | holes 3 and 1 "are argued here and not computed"; `locate_physics_test` drives four noses in the order 0, 2, 3, 1; "a nose that is in stays in and stands for the loose pin" |
| `layout/layout_check.cc:1406-1411` | the checker's step list: locate, pin of each hole in `kLocateOrder`, then the swages in `kSwageOrder` |
| `layout/layout_plan.cc:1209-1222` (`needs_of`) | the planner: a hole step waits for its module's set and for the module's hole step before it in that list, whichever arm; under `swage_after_pins` a swage waits for the module's last pin |
| `layout/layout_replay.cc:916-930` | the verifier holds the same |
| `rover_cell/bound/bound.cc:94-100` | the lower bound's chain |
| `docs/rover-cell-v41-time/pin_floor.py:58`, `:210-217`; `docs/rover-cell-pin-floor/pin_floor_c.py:116-122`; `docs/rover-cell-pin-reach/pin_reach.py:147-154` | the floors: `LOCATE_ORDER = (0, 2, 3, 1)`, each lp after the one before, the swages after the last |

**Published practice** (read 2026-12-06):

- Nextracker NX Horizon short-rail manual PDM-000176 Rev E [S7 in `bay/sources.md`]
  (<http://web.archive.org/web/20260128133132/https://www.scribd.com/document/933935626/PDM-000176-Horizon-2-Self-Powered-Short-Rail-IM-Rev-E>):
  "Insert 1/4-in. pins through the module frame and module rail", then "Swage collars onto the
  1/4-in. pins" (as quoted in `bay/sources.md`; not re-read). Pins, then swages; no order among the
  holes.
- Array Technologies, DuraTrack DA installation guide 90033-000 Rev A-01 (2014), §12.1
  (<https://www.solaris-shop.com/content/DuraTrack%20DA%20Installation%20Guide.pdf>): pre-install
  each module's bolts loose, slide them into the rail, "Properly position the module and snug the
  hardware. Do not tighten or torque at this time", repeat for all modules, square the frame, then
  torque; and "Do not torque any bracket hardware until entire row has been assembled. Bring
  hardware to 'snug' only, allowing for necessary adjustment". Final fastening after positioning
  is complete; no order among a module's fasteners.
- Module makers (Canadian Solar [S21], [S23]; JinkoSolar [S24]; Trina [S25], URLs in
  `bay/sources.md`): fastening points, bolt sizes and torques; `bay/sources.md` records no order of
  fastening from them, and none was found here.
- Carr Lane, locating pins
  (<https://www.carrlane.com/engineering-resources/technical-information/manual-workholding/locating-devices/locating-pins>):
  with a round and a diamond pin the round pin locates two axes and the diamond one; "Diamond pins
  are relieved to act only as radial locators, avoiding the redundant location that causes binding
  during loading."
- Carr Lane, locating and clamping principles
  (<https://www.carrlane.com/engineering-resources/fixture-design-principles/locating-clamping-principles>):
  3-2-1; "A general rule of thumb is always to avoid redundant location"; "Once located, the
  workpiece must also be held"; clamps "should absorb any secondary forces without affecting the
  workpiece's position". Locate fully, then clamp.

In those terms h0 is the round pin (two axes), h2 the diamond (the turn): after them the module's
place is set, and h3 and h1 are fastening holes, not locators. A swaged collar is a clamp.

**Our plays** (`library/parts.md`, `bay/sources.md` "Tolerances", "Locating"): a hole's own
tolerance ±0.50 mm across, ±1.00 along; a located hole is left within 1.950 across and 3.400 along
(nose 6.60 in the slots); the pin's play is 2.200 and 3.650. h1 is on h0's rail, 400 mm from it
across, so the yaw does not move it across: its error across is h0's plus the two holes'
tolerances, up to 1.950 + 0.50 + 0.50 = **2.95 mm, over the pin's 2.200 by 0.75**. With h0 loose,
h1's nose slides the module and h0's pin follows (sources.md, "A set of places where all four pins
fit always exists"); with h0 swaged, nothing can slide it.

| variant | verdict | reason |
|---|---|---|
| V1 | **supported** (physical argument; not simulated) | After h0 and h2 the module's offset and yaw are removed (sources.md:504-509; the two-pin practice above). h3 and h1 are on two rails 1,096 mm apart; each nose needs to bring only its own hole within 1.950 / 3.400, both pins h0, h2 are loose, and a place where all four holes fit exists (the nominal one, every hole within 0.50 / 1.00). The state of both noses in at once is the state `locate_physics_test` reaches (noses stay in), but it drives them in sequence: two at once is not simulated. Practice gives no order among the fasteners once located. At the checker's work poses the two arms at h3 and h1 are ≥ 0.232 m apart (R5). |
| V2 | **contradicted** | It swages a hole while another is still to be located (e.g. h0 swaged before h1's nose): by our plays h1 can then be 2.95 mm across against a 2.200 pin, and the module can no longer slide (sources.md:502). Practice: locate fully, then clamp (Carr Lane); final fastening after positioning (Array). |
| V3 | **contradicted** | It includes V2's early swage, and it locates all four holes at once: redundant location (Carr Lane) and the opposite of sources.md's h0-then-h2 argument. A ceiling only. |

## R3: the table (output of `table.py`)



Chain, free (bay 0, Σ of the three stages, s; a bound, a floor change, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span | expected at 244's share (s a module) |
|---|---:|---:|---:|---:|---:|---:|---:|
| V0: serial chain h0, h2, h3, h1; swages after h1 (247's R1) | 99.46 (best 146.95) | +0.00 | 104.73 (best 133.48) | +0.00 | **+0.00** | +0.00 | - |
| V1: h0 then h2; h3 and h1 at once; swages after all four | 89.38 (best 143.95) | -10.08 | 94.88 (best 131.20) | -9.85 | **-1.17** | -0.31 | - |
| V2: V1, each swage after its own pin | 82.92 (best 130.91) | -16.54 | 86.35 (best 117.92) | -18.38 | **-2.05** | -1.86 | - |
| V3: no order inside a module (ceiling) | 58.97 (best 128.29) | -40.49 | 59.04 (best 115.26) | -45.69 | **-5.07** | -2.17 | - |

Chain, as set (bay 0, Σ of the three stages, s; a bound, a floor change, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span | expected at 244's share (s a module) |
|---|---:|---:|---:|---:|---:|---:|---:|
| V0: serial chain h0, h2, h3, h1; swages after h1 (247's R1) | 303.16 (best 306.68) | +0.00 | 284.62 | +0.00 | **+0.00** | +0.00 | +0.00 |
| V1: h0 then h2; h3 and h1 at once; swages after all four | 291.66 | -11.50 | 269.62 | -15.00 | **-1.56** | -1.77 | -0.27 |
| V2: V1, each swage after its own pin | 279.50 | -23.66 | 256.99 | -27.63 | **-3.02** | -3.22 | -0.61 |
| V3: no order inside a module (ceiling) | 267.95 | -35.21 | 245.13 | -39.49 | **-4.39** | -4.60 | -0.89 |

Per stage (best span; `/b` the solver's bound where not proven):

| type, stage | v0 free | v0 as set | v1 free | v1 as set | v2 free | v2 as set | v3 free | v3 as set |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 9, 1 | 48.96/b32.75 | 123.99 | 47.85/b29.72 | 118.99 | 43.53/b27.31 | 114.68 | 42.33/b19.47 | 110.62 |
| 9, 2 | 48.27/b33.28 | 96.34 | 47.41/b29.41 | 91.34 | 43.46/b27.31 | 87.41 | 41.52/b19.25 | 83.18 |
| 9, 3 | 49.72/b33.43 | 86.35/b82.83 | 48.69/b30.25 | 81.33 | 43.92/b28.30 | 77.41 | 44.44/b20.25 | 74.15 |
| 8, 1 | 48.77/b33.85 | 123.33 | 48.52/b29.55 | 118.33 | 43.60/b27.65 | 114.02 | 42.54/b19.51 | 109.97 |
| 8, 2 | 47.47/b33.64 | 96.46 | 46.87/b29.52 | 91.46 | 42.38/b26.76 | 87.52 | 41.55/b19.54 | 83.29 |
| 8, 3 | 37.24 | 64.83 | 35.81 | 59.83 | 31.94 | 55.45 | 31.17/b19.99 | 51.87 |

What binds: the arm and step that end each stage (busiest arm, s of process); as set also the last module set and the span after it:

| variant | type, stage | free: last step (busiest) | as set: last step (busiest) | as set: last set (s) → span after it |
|---|---|---|---|---|
| V0 | 9, 1 | pin_arm_b swage 2/2 (pin_arm_a 32) | pin_arm_a swage 1/0 (pin_arm_c 38) | 94.25 → 29.74 |
| V0 | 9, 2 | pin_arm_b swage 5/2 (pin_arm_c 32) | pin_arm_a swage 4/0 (pin_arm_c 38) | 66.98 → 29.36 |
| V0 | 9, 3 | pin_arm_b swage 8/3 (pin_arm_a 32) | pin_arm_b swage 8/2 (pin_arm_a 38) | 52.45 → 33.90 |
| V0 | 8, 1 | pin_arm_b swage 2/2 (pin_arm_c 32) | pin_arm_a swage 1/0 (pin_arm_c 38) | 93.59 → 29.74 |
| V0 | 8, 2 | pin_arm_a swage 4/0 (pin_arm_a 32) | pin_arm_a swage 4/0 (pin_arm_c 41) | 67.09 → 29.37 |
| V0 | 8, 3 | pin_arm_a swage 6/0 (pin_arm_a 24) | pin_arm_b swage 7/0 (pin_arm_a 27) | 34.90 → 29.93 |
| V1 | 9, 1 | pin_arm_b swage 2/2 (pin_arm_a 34) | pin_arm_a swage 1/0 (pin_arm_a 46) | 94.25 → 24.74 |
| V1 | 9, 2 | pin_arm_c swage 3/0 (pin_arm_a 34) | pin_arm_a swage 4/0 (pin_arm_a 39) | 66.98 → 24.36 |
| V1 | 9, 3 | pin_arm_c swage 6/3 (pin_arm_b 32) | pin_arm_b swage 8/2 (pin_arm_a 35) | 52.45 → 28.88 |
| V1 | 8, 1 | pin_arm_b swage 2/2 (pin_arm_a 34) | pin_arm_a swage 1/0 (pin_arm_c 45) | 93.59 → 24.74 |
| V1 | 8, 2 | pin_arm_a swage 4/0 (pin_arm_c 32) | pin_arm_a swage 4/0 (pin_arm_a 46) | 67.09 → 24.37 |
| V1 | 8, 3 | pin_arm_a swage 7/0 (pin_arm_a 24) | pin_arm_b swage 7/0 (pin_arm_a 27) | 34.90 → 24.93 |
| V2 | 9, 1 | pin_arm_c swage 1/1 (pin_arm_b 32) | pin_arm_a swage 1/1 (pin_arm_a 39) | 94.25 → 20.43 |
| V2 | 9, 2 | pin_arm_c swage 3/3 (pin_arm_a 32) | pin_arm_a swage 4/1 (pin_arm_a 51) | 66.98 → 20.43 |
| V2 | 9, 3 | pin_arm_a swage 6/1 (pin_arm_a 32) | pin_arm_b swage 8/3 (pin_arm_a 39) | 52.45 → 24.96 |
| V2 | 8, 1 | pin_arm_c swage 1/1 (pin_arm_c 32) | pin_arm_a swage 1/1 (pin_arm_a 43) | 93.59 → 20.43 |
| V2 | 8, 2 | pin_arm_a swage 3/1 (pin_arm_b 32) | pin_arm_a swage 4/1 (pin_arm_a 42) | 67.09 → 20.43 |
| V2 | 8, 3 | pin_arm_c swage 6/1 (pin_arm_a 24) | pin_arm_a swage 7/1 (pin_arm_a 27) | 34.90 → 20.55 |
| V3 | 9, 1 | pin_arm_b swage 2/2 (pin_arm_b 32) | pin_arm_c swage 1/1 (pin_arm_c 46) | 94.25 → 16.37 |
| V3 | 9, 2 | pin_arm_a swage 4/0 (pin_arm_b 32) | pin_arm_a swage 4/0 (pin_arm_a 42) | 66.98 → 16.20 |
| V3 | 9, 3 | pin_arm_a swage 6/0 (pin_arm_c 32) | pin_arm_c swage 8/1 (pin_arm_b 43) | 52.45 → 21.70 |
| V3 | 8, 1 | pin_arm_b swage 2/2 (pin_arm_a 32) | pin_arm_c swage 1/1 (pin_arm_a 42) | 93.59 → 16.38 |
| V3 | 8, 2 | pin_arm_c swage 3/3 (pin_arm_b 32) | pin_arm_a swage 4/0 (pin_arm_a 44) | 67.09 → 16.20 |
| V3 | 8, 3 | pin_arm_a swage 7/0 (pin_arm_a 22) | pin_arm_b swage 7/0 (pin_arm_c 24) | 34.90 → 16.97 |


## R4: verdicts (worth a planner task: as-set bound ≥ 1.5 s a module and R1 not contradicted)

| variant | as-set bound (s a module) | R1 | verdict |
|---|---:|---|---|
| V1 | −1.56 (−1.64 under C16) | supported | **worth a planner task**, by 0.06 s (0.14 under C16); at 244's share −0.27 (−0.32) |
| V2 | −3.02 (−2.93 under C16) | contradicted | not: no basis; it is a bound of a fastening order our parts do not allow |
| V3 | −4.39 (−4.40 under C16) | contradicted | not: a ceiling |

V1's floors are proven in every as-set stage (291.66 at 9, 269.62 at 8); V0's stage 3 at 9 is open
(86.35, bound 82.83), so V1's true gain over V0 is between 1.56 and 1.77 s a module (11.50 to
15.02 s at 9, 15.00 at 8). What it takes off: exactly 5.00 s (one lp) in every as-set stage but
stage 3 at 9 (1.50 against V0's bound, 5.02 against its best). The tail after the last set falls
from 29.4-29.9 s to 24.4-24.9 (28.9 in stage 3 at 9). At 244's share (70 % of stage 3's as-set
bound, 0 % of stages 1-2) only 0.27 s a module is expected: most of the bound is in stages 1-2,
where 244 realized nothing.

## R5: two arms at two holes of one module (C16, 50 mm)

Distances: the least between the two arms' links, carriages and pin tools at the checker's work
poses (247's probes; locate and pin poses for an lp, the least kept), by `LayoutScene::LeastDistance`.
Negative is overlap.

| floors | concurrent same-module pairs (9; 8) | least (m, 9; 8) | under 50 mm (9; 8) | V1's h3 ∥ h1 lp pairs: least (m) |
|---|---|---|---|---|
| V0 | 14; 17 | −0.025; −0.105 | 1; 5 | - |
| V1 | 41; 41 | −0.018; −0.041 | 1; 4 | 0.232 (15; 13 pairs) |
| V2 | 54; 52 | −0.018; −0.061 | 4; 3 | 0.514; 0.232 |
| V3 | 71; 78 | −0.112; −0.161 | 9; 15 | −0.105; −0.161 |
| every variant re-solved (`_c16`) | 15-84 a file | 0.159 | 0 | 0.232 |

Every pair under 50 mm is two swages or a swage and an lp of **two holes on one rail** (h0/h1 or
h2/h3, 400 mm apart: 160 of the 188), or h2 with h0 or h1 (28); none is V1's h3 ∥ h1 pair (≥ 0.232 m). V0's own
schedules (247's R1) already work such pairs together: the floors never modelled arm against arm.
Of the 816 same-module step pairs, 188 are under 50 mm (`exclude_50mm.json`); re-solved with those
kept apart in time:


C16, free (bay 0, Σ of the three stages, s; a bound, a floor change, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span | expected at 244's share (s a module) |
|---|---:|---:|---:|---:|---:|---:|---:|
| V0: serial chain h0, h2, h3, h1; swages after h1 (247's R1) | 99.94 (best 146.95) | +0.00 | 104.28 (best 133.98) | +0.00 | **+0.00** | +0.00 | - |
| V1: h0 then h2; h3 and h1 at once; swages after all four | 89.36 (best 144.89) | -10.58 | 94.80 (best 131.48) | -9.48 | **-1.18** | -0.27 | - |
| V2: V1, each swage after its own pin | 83.06 (best 131.58) | -16.88 | 86.66 (best 118.06) | -17.62 | **-2.03** | -1.84 | - |
| V3: no order inside a module (ceiling) | 59.00 (best 127.47) | -40.94 | 58.99 (best 114.88) | -45.29 | **-5.07** | -2.27 | - |

C16, as set (bay 0, Σ of the three stages, s; a bound, a floor change, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span | expected at 244's share (s a module) |
|---|---:|---:|---:|---:|---:|---:|---:|
| V0: serial chain h0, h2, h3, h1; swages after h1 (247's R1) | 304.52 (best 306.68) | +0.00 | 284.62 | +0.00 | **+0.00** | +0.00 | +0.00 |
| V1: h0 then h2; h3 and h1 at once; swages after all four | 291.66 | -12.86 | 269.62 | -15.00 | **-1.64** | -1.77 | -0.32 |
| V2: V1, each swage after its own pin | 279.50 | -25.02 | 259.82 | -24.80 | **-2.93** | -3.06 | -0.55 |
| V3: no order inside a module (ceiling) | 268.48 | -36.04 | 245.93 | -38.69 | **-4.40** | -4.52 | -0.94 |


V1 loses nothing under C16 (its as-set floors are the same, every stage proven); V0's bound rises
1.36 s at 9, so V1's gain grows to −1.64 s a module.

## R6: a fourth KR 20 once the chain is V1

247's R3 arm (`pin_arm_d`, pin_arm_c's twin, unplaced, any reach with index 0 s, colliding with
nothing). Against V0 (247's R1, three arms) as set: the fourth arm alone −1.38 s a module (247's
1.82 was against 242's plan-reach base), V1 alone −1.56, **both −3.14**: the arm adds **−1.58** on
top of V1 (−0.43 at 244's share), the chain −1.76 on top of the arm. The two levers add up
because the arm splits the swages four ways and V1 overlaps two lps: the tail after the last set
falls to 20.4-22.0 s. The fourth arm's gain stands once the chain is relaxed (1.58 against 1.38
without), still only a ceiling for an unplaced arm.

Output of `table.py`, R6 part:

Fourth arm, free (bay 0, Σ of the three stages, s; a bound, a floor change, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span | expected at 244's share (s a module) |
|---|---:|---:|---:|---:|---:|---:|---:|
| V0: serial chain h0, h2, h3, h1; swages after h1 (247's R1) | 99.46 (best 146.95) | +0.00 | 104.73 (best 133.48) | +0.00 | **+0.00** | +0.00 | - |
| V1: h0 then h2; h3 and h1 at once; swages after all four | 89.38 (best 143.95) | -10.08 | 94.88 (best 131.20) | -9.85 | **-1.17** | -0.31 | - |
| 247's R3: V0 + a fourth KR 20 (unplaced), any reach, index 0 s | 95.30 (best 119.53) | -4.16 | 96.35 (best 111.81) | -8.38 | **-0.74** | -2.89 | - |
| V1 + the same fourth KR 20, any reach, index 0 s | 85.60 (best 115.37) | -13.86 | 87.01 (best 106.08) | -17.72 | **-1.86** | -3.47 | - |

Fourth arm, as set (bay 0, Σ of the three stages, s; a bound, a floor change, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span | expected at 244's share (s a module) |
|---|---:|---:|---:|---:|---:|---:|---:|
| V0: serial chain h0, h2, h3, h1; swages after h1 (247's R1) | 303.16 (best 306.68) | +0.00 | 284.62 | +0.00 | **+0.00** | +0.00 | +0.00 |
| V1: h0 then h2; h3 and h1 at once; swages after all four | 291.66 | -11.50 | 269.62 | -15.00 | **-1.56** | -1.77 | -0.27 |
| 247's R3: V0 + a fourth KR 20 (unplaced), any reach, index 0 s | 291.51 | -11.65 | 272.88 | -11.74 | **-1.38** | -1.58 | -0.28 |
| V1 + the same fourth KR 20, any reach, index 0 s | 276.51 | -26.65 | 257.88 | -26.74 | **-3.14** | -3.35 | -0.70 |

What binds: the arm and step that end each stage (busiest arm, s of process); as set also the last module set and the span after it:

| variant | type, stage | free: last step (busiest) | as set: last step (busiest) | as set: last set (s) → span after it |
|---|---|---|---|---|
| V1 + the same fourth KR 20, any reach, index 0 s | 9, 1 | pin_arm_d swage 0/2 (pin_arm_c 26) | pin_arm_a swage 1/2 (pin_arm_c 28) | 94.25 → 20.43 |
| V1 + the same fourth KR 20, any reach, index 0 s | 9, 2 | pin_arm_a swage 3/2 (pin_arm_c 26) | pin_arm_b swage 4/0 (pin_arm_b 35) | 66.98 → 20.43 |
| V1 + the same fourth KR 20, any reach, index 0 s | 9, 3 | pin_arm_c swage 6/1 (pin_arm_a 27) | pin_arm_a swage 8/0 (pin_arm_c 32) | 52.45 → 21.97 |
| V1 + the same fourth KR 20, any reach, index 0 s | 8, 1 | pin_arm_c swage 1/1 (pin_arm_c 26) | pin_arm_a swage 1/2 (pin_arm_a 34) | 93.59 → 20.43 |
| V1 + the same fourth KR 20, any reach, index 0 s | 8, 2 | pin_arm_c swage 3/2 (pin_arm_d 26) | pin_arm_a swage 4/2 (pin_arm_c 31) | 67.09 → 20.43 |
| V1 + the same fourth KR 20, any reach, index 0 s | 8, 3 | pin_arm_d swage 6/1 (pin_arm_b 16) | pin_arm_a swage 7/2 (pin_arm_b 24) | 34.90 → 21.44 |

## Readings and assumptions

- V1's locating pair is h0 then h2 (the order now). V2 is read literally: a swage may follow its
  own lp even before h2 is pinned. V3 lets every lp start at the module's set.
- R5 is done for every variant, not only the largest-gain one (V3), since V3 and V2 are
  contradicted and the decision rests on V1; V0 is re-solved the same way so Δ compares like with
  like. Only pairs of one module are kept apart (the task's question); two arms at two
  neighbouring modules are not measured. Work poses are the 9-module probes' (the twin's modules
  0-7 sit on the same slots); the 50 mm applies to everything that moves with each arm.
- The 0 s transition from an lp to the same arm's swage at the same hole (234's model, used by V0
  at its last hole) is kept; V2 and V3 use it at every hole.
- Process times are v25's, assumed (locate 3 + pin 2, swage 3, set 3).
- "Δ" uses the solver's lower bounds, as 247's tables; "Δ by best span" is beside it.
