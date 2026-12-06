# The pin side's floor with pin_arm_c as a full pin station, and with no move time (task 242)

v41 (`rover_cell_v13`, at 9) and its twin `rover_cell_v13_m8` (at 8), seed 1's committed plans,
bay 0. Run 234 (`docs/rover-cell-v41-time/`, 0a34854) gave the pin side's own floor per stage:
205.07 s at 9, 186.83 at 8, free of the module sets, every figure proven. This directory sizes
(a) that floor if pin_arm_c also locates and pins, and (b) how much of it is moves and how much
process time. **Every figure here is a bound (a floor change), not a plan.** No layout, plan or
version changed.

## Commands

From the repository's root, OR-tools' CP-SAT (`python3 -m pip install ortools`; 9.15 here).
Each run uses 2 workers; two side by side fit 4 cores and ~1 GB.

```sh
D=docs/rover-cell-pin-floor
for n in v13 v13_m8; do
  P="rover_cell/plans/rover_cell_$n.json rover_cell/layouts/rover_cell_$n.json"
  python3 -I $D/pin_floor_c.py $P                        > $D/floor_${n}_tools234.md           # 234's tools (5-8 min)
  python3 -I $D/pin_floor_c.py $P --c-pins               > $D/floor_${n}_c_pins.md             # R1 (2-5 min)
  python3 -I $D/pin_floor_c.py $P --no-moves             > $D/floor_${n}_tools234_no_moves.md  # R2 (<2 min)
  python3 -I $D/pin_floor_c.py $P --c-pins --no-moves    > $D/floor_${n}_c_pins_no_moves.md    # R2 (<1 min)
done
python3 -I $D/table.py   # R3's table from the eight files
```

R1's floor at 9 (`--c-pins` on `rover_cell_v13`) is byte-identical on a re-run (`cmp`): the solver
runs interleaved with a deterministic time limit. The `tools234` files use 234's own enumeration
for the stages the whole-stage model does not prove; their figures are proven and equal 234's, but
the schedules printed under them may differ between runs (234's multi-threaded solves).

| file | what |
|---|---|
| `pin_floor_c.py` | The floor. Imports 234's `pin_floor.py` unchanged (poses, legs, reach by slot, move model, bay order) and changes only what its flags name. |
| `table.py` | R3: the variants as s off 234's floor and s a module on the mix. |
| `floor_<type>_<variant>.md` | Outputs: per stage free / as set, proven or with its gap, the process bound, pin_arm_c's borrowed poses and the holes it has no pose at, each floor's schedule. |

## Model and readings

234's model, as its `pin_floor.py` docstring states it: reach from the plan's poses by slot; locate
3 + pin 2 s at one visit, swage 3 s; the plan's least legs; moves at the KR 20's datasheet joint
speed after a 0.3 s ramp, track 1.5 m/s and 2 m/s², 0.3 s settle; a module's locate-pins h0, h2,
h3, h1 in turn, its swages after its last pin; the other arms and the magazines left out.

- **R1 (`--c-pins`)**: pin_arm_c may locate-and-pin at every hole where the plan gives it a pose.
  **Its swage pose at a hole is used as its locate pose there** (own, else the same slot's from
  another stage, exactly as 234 borrows its swage poses), and its locate-pin approach/retreat legs
  are its own swage legs (0.374 / 0.315 s; it has no locate legs in the plan). Process times
  unchanged (5 s locate+pin, 3 s swage).
- **R2 (`--no-moves`)**: every pin-arm move takes 0 s, its 0.3 s settle included; the plan's legs
  and the process times are kept, and so are reach and the bay's order.
- **Process bound**: per stage, the most process time any one arm must do (steps only it can
  reach) and the stage's total process over 3 arms (32 s a module); moves and legs left out.
- **Solver**: CP-SAT on the whole stage with every step's arm free. Where that does not prove its
  optimum in the limit: with R1's tools, the stage is split by which of pin_arm_c's locate-pins it
  does (2^n branches), each solved under a cap just below the best span; with 234's tools, 234's
  own enumeration (Held-Karp bounds, one solve an assignment). **Every one of the 48 stage
  figures (4 variants x 2 types x 3 stages x free/as set) is proven optimal; no gap remains.**
  234's tools reproduce 234's figures to the hundredth at every stage.

## R1 and R2 per stage (bay 0, s from the stage's opening; all proven)

| type, stage | 234 free | R1 free | R2 234 tools free | R2 R1 tools free | 234 as set | R1 as set | R2 234 as set | R2 R1 as set | process bound 234 / R1 (max one arm; total/3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 9, 1 | 71.05 | 56.87 | 58.09 | 46.62 | 127.77 | 124.75 | 121.99 | 121.25 | 50.00 a / 40.00 a; 32.00 |
| 9, 2 | 72.09 | 58.79 | 58.09 | 46.62 | 100.16 | 96.34 | 94.72 | 93.99 | 50.00 a / 40.00 a; 32.00 |
| 9, 3 | 61.93 | 52.72 | 48.62 | 41.24 | 95.39 | 88.50 | 86.10 | 80.89 | 39.00 b / 24.00 b; 32.00 |
| 9, Σ | 205.07 | 168.37 | 164.78 | 134.47 | 323.32 | 309.60 | 302.81 | 296.13 | 139.00 / 112.00 |
| 8, 1 | 71.23 | 56.87 | 58.09 | 46.62 | 127.20 | 124.09 | 121.33 | 120.59 | 50.00 a / 40.00 a; 32.00 |
| 8, 2 | 72.09 | 58.79 | 58.09 | 46.62 | 99.87 | 96.46 | 94.83 | 94.10 | 50.00 a / 40.00 a; 32.00 |
| 8, 3 | 43.51 | 39.70 | 33.29 | 31.82 | 69.16 | 65.11 | 62.65 | 61.92 | 18.00 a / 8.00 a; 21.33 |
| 8, Σ | 186.83 | 155.36 | 149.46 | 125.05 | 296.23 | 285.66 | 278.81 | 276.61 | 121.33 / 101.33 |

## R3: s off bay 0 and s a module on the mix (bounds: floor changes, not plans)

Output of `table.py`:

free (bay 0, Σ of the three stages; every figure a bound, a floor change, not a plan):

| variant | floor at 9 | Δ9 | floor at 8 | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | proven |
|---|---:|---:|---:|---:|---:|---|
| 234's floor (pin_arm_c swages only, moves as 234) | 205.07 | +0.00 | 186.83 | +0.00 | +0.00 | yes, both |
| R1: pin_arm_c locates, pins and swages | 168.37 | -36.70 | 155.36 | -31.47 | -4.01 | yes, both |
| R2: 0 s moves, 234's tools | 164.78 | -40.29 | 149.46 | -37.37 | -4.57 | yes, both |
| R2: 0 s moves, R1's tools | 134.47 | -70.60 | 125.05 | -61.78 | -7.79 | yes, both |

as set (bay 0, Σ of the three stages; every figure a bound, a floor change, not a plan):

| variant | floor at 9 | Δ9 | floor at 8 | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | proven |
|---|---:|---:|---:|---:|---:|---|
| 234's floor (pin_arm_c swages only, moves as 234) | 323.32 | +0.00 | 296.23 | +0.00 | +0.00 | yes, both |
| R1: pin_arm_c locates, pins and swages | 309.60 | -13.72 | 285.66 | -10.57 | -1.43 | yes, both |
| R2: 0 s moves, 234's tools | 302.81 | -20.51 | 278.81 | -17.42 | -2.23 | yes, both |
| R2: 0 s moves, R1's tools | 296.13 | -27.19 | 276.61 | -19.62 | -2.75 | yes, both |

Pure process bound (Σ over the stages of the larger of the most process one arm must do and the total over 3 arms; no moves, no legs):

| tools | at 9 | at 8 |
|---|---:|---:|
| 234's tools | 139.00 | 121.33 |
| R1's tools | 112.00 | 101.33 |

**Reading.** A pin tool on pin_arm_c lowers the pin side's own floor by **36.70 s at 9 and 31.47
s at 8 (−4.01 s a module on the mix)**, far above the 5 s a bay that would make it not worth a
task. Behind the plan's module sets ("as set") it is 13.72 / 10.57 s (−1.43 s a module): the
module side gates the pin side there, and that is the figure a re-plan could at best take unless
the module side gets faster too. Zero-time moves alone take 40.29 / 37.37 s off 234's floor
(−4.57 s a module), about as much as the pin tool; both together 70.60 / 61.78 (−7.79).

**Moves against process (R2 b)**, free, Σ of bay 0's stages:

| tools, type | floor | of it moves (floor − 0 s-move floor) | 0 s-move floor | process bound | legs, the bay's order and reach (rest) |
|---|---:|---:|---:|---:|---:|
| 234, 9 | 205.07 | 40.29 (20 %) | 164.78 | 139.00 (68 %) | 25.78 |
| 234, 8 | 186.83 | 37.37 (20 %) | 149.46 | 121.33 (65 %) | 28.13 |
| R1, 9 | 168.37 | 33.90 (20 %) | 134.47 | 112.00 (67 %) | 22.47 |
| R1, 8 | 155.36 | 30.31 (20 %) | 125.05 | 101.33 (65 %) | 23.72 |

The floor is about one fifth moves and two thirds process time. With R1's tools stages 1 and 2
are still bound by reach: pin_arm_a alone reaches slot 0 and hole 0 of slot 1 (40 s of process a
stage against 32 s on average), and pin_arm_c has no pose at slot 0 at all.

## R4: pin_arm_c's payload with pin_arm_a's tooling

From `rover_cell/layouts/rover_cell_v13.json` and `arm/arm_catalog.h`:

| figure | pin_arm_c with pin_arm_a's tooling | limit (KR 20 R1810-2) | margin |
|---|---:|---:|---:|
| tool mass | 8.0 kg (`pin_tool`) | 20 kg rated (23.9 kg max) | 12.0 kg (40 % of rated) |
| tool's centre of mass from the flange, axial | 0.080 m (by volume over its two boxes, as `layout_model` shares a tool's mass) | 0.155 m at the rated 20 kg | 0.075 m |
| lateral | 0.000 m | 0.120 m | 0.120 m |

The layout already gives pin_arm_c the same tool as pin_arm_a and pin_arm_b: `pin_tool`, 8.0 kg,
0.25 m, the same two boxes ("carries the locating nose, the finger that puts the pin in from above
and the swaging nose"). pin_arm_c's "swage only" lives in the layout's work rows (`locate` and
`pin` list only pin_arm_a and pin_arm_b; `swage` lists pin_arm_c's points), not in its tool. The
torque-timed moves (`torque_moves`, physics' inverse dynamics) build each arm with its tool's
`mass_kg` from the layout, so pin_arm_c's moves are already timed and gated with pin_arm_a's
tool mass: **fitting pin_arm_a's tooling changes nothing in its torque-timed moves**. Only if a real
locate-and-pin tool came out heavier than the 8 kg envelope would they change, and 12 kg remain
under the rated payload. It already takes a pin magazine in v41 (pins_take at −2.0).

## R5: holes pin_arm_c has no pose at

R1's reach is the plan's: pin_arm_c works only where the plan has it at a hole (any stage, by slot).

| type, stage | holes with no pin_arm_c pose (module/hole) | poses it borrows from another stage |
|---|---|---|
| 9 and 8, 1 | 0/0-0/3, 1/0, 1/2, 2/0, 2/1, 2/2 (9 of 12) | 1/1 from module 6; 2/3 from module 7 |
| 9 and 8, 2 | 3/0-3/3, 4/0, 4/2, 5/0, 5/1, 5/2 (9 of 12) | 4/1 from module 6; 5/3 from module 7 |
| 9, 3 | 6/0, 6/2, 7/0, 7/1, 7/2, 8/0, 8/2 (7 of 12) | - |
| 8, 3 | 6/0, 6/2, 7/0, 7/1, 7/2 (5 of 8) | - |

pin_arm_c reaches h1 and h3 of slots 1 and 3 and h3 of slot 2 only: 3 holes of 12 in stages 1 and
2, 5 of 12 (9) or 3 of 8 (8) in stage 3. A pin tool there pays only at those holes; more reach (new
IK, out of scope) would be the next lever on stages 1 and 2.

## R6: tightest margins

- Floors: every figure is proven optimal; no gap.
- Payload (R4): 8.0 of 20 kg rated (40 %, margin 12.0 kg); centre 0.080 of 0.155 m axial.
- The dead-end test: R1 lowers the free floor by 31.47 s a bay at 8 (the smaller of the two),
  against the 5 s threshold.
