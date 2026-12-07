# A fourth pin arm with h3 and h1 at once, bounded and placed on v44 (task 272)

Base: v44 on main (2ce4b29), `rover_cell_v15_legs` (9 modules) and `rover_cell_v15_legs_m8` (8), seed 1's
committed plans, bay 0, per stage, free (every module set at the stage's opening) and as set (each module
from the plan's set). Lever: 251's V1 chain (lp h0, then lp h2, then lp h3 and lp h1 at once, the four
swages after both) with a fourth KR 20 R1810-2 pin arm, `pin_arm_d`. **Every figure is a bound, a floor
change, not a plan** (251's model: 247's reach, the plan's least legs, datasheet joint trapezoids, lp 5 s,
swage 3 s, CP-SAT one worker, deterministic limit 60, seed 1). s a module on the mix = (Δ9 + Δ8) / 17.
Nothing was registered: no version, no plan, no change to the chosen layout or the planner.

**Result.**

- **R1** (unplaced arm, v44's sets, as set): V1 alone **−1.57**, the arm alone **−1.40**, both **−3.16** s a
  module (v41: −1.56 / −1.38 / −3.14).
- **R2**: one placement passes the checker at both types. `pin_arm_d` goes on a second carriage of
  pin_arm_c's beam on platform b (x 1.507, track −1.60..2.60). It waits mid-track at y 1.0 in pin_arm_c's
  wait pose, and pin_arm_c's track is cut to −2.75..1.60. It works every h1 and h3 except 0/1 and 3/1.
  Its magazine sits on a second nest of pin_lane_b at y +2.3. The checker passes 1,077 of 1,077 rows at 9
  and 1,004 of 1,004 at 8. Rack b's transit mass is 3,647 kg (limit 13,608), and both racks keep 0.006 m
  inside the stow envelope.
  The other two places fail. On bolt_arm's beam, link 1 overhangs the lane by 0.16 m. Behind
  platform a's pin arms, the arm reaches no h1 or h3 (0.021 m short).
- **R3** (the arm as placed, its own reach, as set): V1 + the arm **−3.02** s a module. Under C16 at one
  module, every pair of steps closer than 50 mm is kept apart in time; the bound is then **−2.74**. With
  pin_arm_c also kept off the waiting arm's place, it is −2.42 (see R3). The placed arm alone gives −1.26.
  V1's own share, once the arm stands, is −1.66 under C16. V1 alone, split between pin_arm_a and the placed
  arm on the plan's work rows, gives −1.32.
- **R4 verdict: worth a planner task** (R3 ≥ 1.0 s a module). The planner cannot do it today: it never
  plans two arms' locates at one module at once (see R4).

## Commands

From the repository's root. OR-tools' CP-SAT 9.15 (`pip install --break-system-packages ortools`).

```sh
D=docs/rover-cell-fourth-pin-arm
# R1: 8 floor files, two solvers side by side (~25 min on 4 cores):
sh $D/run_r1.sh
# R2: the candidates (make_fourth.py writes 9- and 8-module files to a scratch directory), checked
#     from check_layout's runfiles (2-3 min a full check; one at a time):
bazel build --config=agent //layout:check_layout
mkdir -p /tmp/lay && python3 -I $D/make_fourth.py /tmp/lay cb:all cb:h13r bb:all ab@-1.60:all
R=$PWD/bazel-bin/layout/check_layout.runfiles/_main
(cd $R && LAYOUT_DIR=/tmp/lay ../../check_layout rover_cell_v15_dcb_all --report-out /tmp/dcb_all.json)
(cd $R && LAYOUT_DIR=/tmp/lay ../../check_layout rover_cell_v15_dcb_h13r)       # 1,077/1,077, exit 0
(cd $R && LAYOUT_DIR=/tmp/lay ../../check_layout rover_cell_v15_dcb_h13r_m8)    # 1,004/1,004, exit 0
(cd $R && LAYOUT_DIR=/tmp/lay ../../check_layout rover_cell_v15_dbb_all --checks transport,ways)
(cd $R && LAYOUT_DIR=/tmp/lay ../../check_layout rover_cell_v15_dabm160_all --report-out /tmp/dab_all.json)
python3 -I $D/placed.py reach /tmp/dcb_all.json > $D/reach_dcb.json            # pin_arm_d's reach map
# R5: the same placement under rover_cell/layouts/ (renamed; its twin by make_m8.py):
bazel run --config=agent //layout:check_layout -- rover_cell_v15_legs_pin_d      # 1,077/1,077
bazel run --config=agent //layout:check_layout -- rover_cell_v15_legs_pin_d_m8   # 1,004/1,004
# Two arms at one module (C16): the placed arm against the others at h3 and h1 at once, and every
# same-module pair under 50 mm for the floors (251's arm_gap):
bazel build --config=agent --check_visibility=false //docs/rover-cell-pin-chain:arm_gap
G="$PWD/bazel-bin/docs/rover-cell-pin-chain/arm_gap $R $PWD/$D/candidates/rover_cell_v15_dcb_h13r.json docs/rover-cell-pin-reach/reach_poses.json $D/reach_dcb.json"
python3 -I $D/pair_gap.py $G > $D/pairs_h3_h1.md
python3 -I $D/pair_gap.py --exclude $G docs/rover-cell-pin-chain/exclude_50mm.json > $D/exclude_d_50mm.json
# R3: the floors with the placed arm (22 files, ~40 min on 4 cores):
sh $D/run_r3.sh
# The tables below:
python3 -I $D/table.py
```

OR-tools 9.15 aborts now and then (251); the scripts run a job again when its file comes out empty.

| file | what |
|---|---|
| `make_fourth.py` | The candidates: geometry `cb` (pin_arm_c's beam), `bb` (bolt_arm's beam), `ab@X` (platform a, own beam at x X), split `all` (probe: every hole), `h13r` (every h1, h3 but 0/1, 3/1). Twins by `make_m8.make_m8` with v44_m8's order. |
| `candidates/` | The passing pair as checked (`rover_cell_v15_dcb_h13r`, `_m8`); `rover_cell/layouts/rover_cell_v15_legs_pin_d*.json` are the same files under the candidate's name (R5). |
| `placed.py` | `reach`: pin_arm_d's reach map from its probe's report (247's rule). `floor`: 251's `pin_chain.py`, unchanged, with pin_arm_d's own poses, wait pose and track; every arm's poses within its candidate track; `--split-a`, `--plan-split`, `--c-cap`. |
| `reach_dcb.json` | pin_arm_d's reach on the cb probe: per hole "counts" or the failing rows; poses per slot. |
| `pair_gap.py`, `pairs_h3_h1.md`, `exclude_d_50mm.json` | Two arms at one module: the placed arm against a, b, c at h3 ∥ h1; 251's 188 pairs plus 700 of pin_arm_d's under 50 mm. |
| `run_r1.sh`, `run_r3.sh`, `floor_*.md` | The floors (251's output form). |
| `table.py` | The tables below. |

## R1: 251's R6 on v44's sets

The as-set floors are much lower than on v41: V0 is 268.94 s at 9 against 303.16. v43 sets modules after
their rails' sets, and stage 1's last set ends at 78.28 s, not 94.25. v44 also times legs by TOPP, so the
plan's least legs are shorter. **The levers' gains hardly move**: V1 −12.35 / −14.41 s a bay at 9 / 8
(v41 −11.50 / −15.00), the arm −12.49 / −11.25, both −27.49 / −26.25. Each lever acts on the tail after
the stage's last set, and that tail is the same pin work at both versions. V1 takes one lp (5 s) off the
tail of every stage. The arm splits the swages four ways. The tail after the last set is 29.1-33.5 s
for V0, 24.1-28.6 for V1, and 20.4-21.9 for both (v41: 29.4-33.9, 24.4-28.9, 20.4-22.0).
The two levers still add up, as on v41: the arm adds −1.59 on top of V1.

Output of `table.py`, R1 part:

#### R1: 251's R6 on v44's sets, against V0 with three arms (checker's reach)

R1, free (bay 0, Σ of the three stages, s; a bound, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span |
|---|---:|---:|---:|---:|---:|---:|
| V0: serial chain, three pin arms (247's R1) | 100.03 (best 144.17) | +0.00 | 103.87 (best 131.15) | +0.00 | **+0.00** | +0.00 |
| V1: h3 and h1 at once, three pin arms | 88.47 (best 141.69) | -11.56 | 93.76 (best 128.27) | -10.11 | **-1.27** | -0.32 |
| V0 + a fourth KR 20 (unplaced, any reach, index 0 s; 247's R3) | 94.60 (best 117.02) | -5.43 | 95.32 (best 110.29) | -8.55 | **-0.82** | -2.82 |
| V1 + the same fourth KR 20 | 84.62 (best 113.73) | -15.41 | 85.94 (best 105.93) | -17.93 | **-1.96** | -3.27 |

R1, as set (bay 0, Σ of the three stages, s; a bound, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span |
|---|---:|---:|---:|---:|---:|---:|
| V0: serial chain, three pin arms (247's R1) | 268.94 (best 270.86) | +0.00 | 251.14 | +0.00 | **+0.00** | +0.00 |
| V1: h3 and h1 at once, three pin arms | 256.59 | -12.35 | 236.73 | -14.41 | **-1.57** | -1.69 |
| V0 + a fourth KR 20 (unplaced, any reach, index 0 s; 247's R3) | 256.45 | -12.49 | 239.89 | -11.25 | **-1.40** | -1.51 |
| V1 + the same fourth KR 20 | 241.45 | -27.49 | 224.89 | -26.25 | **-3.16** | -3.27 |

What binds: the arm and step that end each stage (busiest arm, s of process); as set also the last module set and the span after it:

| variant | type, stage | free: last step (busiest) | as set: last step (busiest) | as set: last set (s) → span after it |
|---|---|---|---|---|
| V1 | 9, 1 | pin_arm_c swage 0/3 (pin_arm_a 32) | pin_arm_a swage 1/0 (pin_arm_a 41) | 78.28 → 25.11 |
| V1 | 9, 2 | pin_arm_b swage 5/2 (pin_arm_a 32) | pin_arm_a swage 4/0 (pin_arm_a 38) | 52.84 → 24.12 |
| V1 | 9, 3 | pin_arm_b swage 8/3 (pin_arm_a 34) | pin_arm_c swage 8/1 (pin_arm_c 35) | 47.65 → 28.59 |
| V1 | 8, 1 | pin_arm_b swage 2/2 (pin_arm_a 32) | pin_arm_a swage 1/0 (pin_arm_a 41) | 78.28 → 25.10 |
| V1 | 8, 2 | pin_arm_a swage 3/2 (pin_arm_b 32) | pin_arm_a swage 4/0 (pin_arm_a 41) | 52.84 → 24.12 |
| V1 | 8, 3 | pin_arm_a swage 6/2 (pin_arm_a 24) | pin_arm_b swage 7/0 (pin_arm_a 27) | 31.63 → 24.76 |
| V0 + a fourth KR 20 (unplaced, any reach, index 0 s; 247's R3) | 9, 1 | pin_arm_a swage 2/2 (pin_arm_b 24) | pin_arm_a swage 1/2 (pin_arm_b 31) | 78.28 → 25.38 |
| V0 + a fourth KR 20 (unplaced, any reach, index 0 s; 247's R3) | 9, 2 | pin_arm_a swage 3/2 (pin_arm_b 24) | pin_arm_a swage 4/2 (pin_arm_d 26) | 52.84 → 25.38 |
| V0 + a fourth KR 20 (unplaced, any reach, index 0 s; 247's R3) | 9, 3 | pin_arm_b swage 8/3 (pin_arm_a 27) | pin_arm_b swage 8/0 (pin_arm_b 34) | 47.65 → 26.92 |
| V0 + a fourth KR 20 (unplaced, any reach, index 0 s; 247's R3) | 8, 1 | pin_arm_c swage 0/3 (pin_arm_b 27) | pin_arm_c swage 1/3 (pin_arm_a 31) | 78.28 → 25.38 |
| V0 + a fourth KR 20 (unplaced, any reach, index 0 s; 247's R3) | 8, 2 | pin_arm_a swage 3/2 (pin_arm_b 24) | pin_arm_a swage 4/0 (pin_arm_a 27) | 52.84 → 25.38 |
| V0 + a fourth KR 20 (unplaced, any reach, index 0 s; 247's R3) | 8, 3 | pin_arm_a swage 7/2 (pin_arm_a 21) | pin_arm_a swage 7/2 (pin_arm_a 21) | 31.63 → 26.38 |
| V1 + the same fourth KR 20 | 9, 1 | pin_arm_d swage 1/1 (pin_arm_d 26) | pin_arm_a swage 1/2 (pin_arm_d 31) | 78.28 → 20.38 |
| V1 + the same fourth KR 20 | 9, 2 | pin_arm_b swage 5/2 (pin_arm_c 26) | pin_arm_d swage 4/1 (pin_arm_c 29) | 52.84 → 20.38 |
| V1 + the same fourth KR 20 | 9, 3 | pin_arm_c swage 6/1 (pin_arm_a 27) | pin_arm_b swage 8/2 (pin_arm_a 26) | 47.65 → 21.92 |
| V1 + the same fourth KR 20 | 8, 1 | pin_arm_d swage 0/3 (pin_arm_a 27) | pin_arm_a swage 1/2 (pin_arm_a 28) | 78.28 → 20.38 |
| V1 + the same fourth KR 20 | 8, 2 | pin_arm_d swage 3/2 (pin_arm_c 26) | pin_arm_a swage 4/2 (pin_arm_d 26) | 52.84 → 20.38 |
| V1 + the same fourth KR 20 | 8, 3 | pin_arm_c swage 6/1 (pin_arm_d 16) | pin_arm_a swage 7/1 (pin_arm_d 24) | 31.63 → 21.38 |


## R2: where a fourth KR 20 can stand

A candidate is v44 with `pin_arm_d` appended last in `arms`, a copy of pin_arm_c: model, 8 kg pin
tool, one posture a module, TOPP flags. Its wait pose is in its work family, as pin_arm_c's. It has a
magazine nest, a `pins_3` stock and a `pins_take` row. Each candidate was first checked with a **probe**,
in which pin_arm_d does every hole (locate, pin and swage): this gives its reach. Then a candidate with
only the holes it passed was checked at both types. The checker's verdict uses C16: 0.050 m between
objects and 0.015 m in a working zone, plus the rover-tolerance and lane-gap rows, the stow envelope and
the transit mass.

| # | candidate | holes pin_arm_d reaches (nominal rows) | checker at 9 / at 8 | why rejected, or the tightest rows |
|---|---|---|---|---|
| 1 | **cb**: second carriage on pin_arm_c's beam (platform b, x 1.507, base z 0.65), track −1.60..2.60, guide box on the beam's inner side (216's form), waits at y 1.0; pin_arm_c's track −2.75..1.60 | probe: all but 0/0, 3/0 (0.046 m short, track clamped at −1.6), 0/1, 3/1 (link 1 −0.171 m into pin_arm_c's link 3, waiting at −2.75), 8/2 (0.0152 m to bolt_arm's link 1). At h0/h2 it fails the rover across −100 mm rows (189 rows newly fail), as pin_arm_c did in 216 | **`cb:h13r`** (every h1, h3 but 0/1, 3/1; lp and swage): **1,077 / 1,077 and 1,004 / 1,004, exit 0** | passes. Rack b's transit mass is 3,647 kg (limit 13,608; v44 3,274). Both racks keep 0.006 m inside the stow envelope (pin_lane_b, as v44). Rack b's stowed-apart margin is 0.000 m, from the guide touching pin_arm_c's beam (by design: one beam, `shares_beam_with`). pin_arm_d's nose is 0.050 m from its nest at `pins_take` (limit 0.050), and 0.0186 m from module 7's flange at locate 6/3 (working zone, limit 0.015) |
| 1a | cb waiting at the +Y end (track 2.4-2.6), joint 1 at −20..+20 deg or ±90 | - | fails | its links come within −0.198..+0.044 m of bolt_arm (waiting at 2.5) or −0.073..+0.035 m of pin_feeder_b (limit 0.050) |
| 1b | cb waiting at 2.0 / 1.0 / 0.0 | - | fails | at 2.0, bolt_arm's wait is 0.0277 m away. At 1.0, pin_arm_c's swages 8/1 and 8/3 put its base 0.051 m into pin_arm_d's; those holes go to pin_arm_d (cb:h13r). At 0.0, pin_arm_c's 8/3 is 0.0192 m from bolt_arm's beam |
| 2 | **bb**: second carriage on bolt_arm's beam (platform b, x 1.0755, base z 0.85), bolt_arm's track cut to −2.6..1.0 | not probed | transport fails | "rack b envelope" and "nothing spans the gap": link 1 overhangs the lane edge (x 0.9205) by 0.160 m stowed. Stowed with joint 1 at 90 / 180 / −90, the overhang is 0.720 / 0.204 / 0.182 m. Waiting in pin_arm_c's pose, it hits modules 2, 5 and 8 on both transfers and bay out (ways −0.026 / −0.027 m) |
| 3 | **ab@−1.60**: platform a behind pin_arm_a/b, own 0.20 m beam the deck's length | **no h1 or h3**: every one is 0.021 m short. Its h0/h2 fail clearance (carriage 0.000 m to pin_arm_a's beam; link 2 −0.004 m to module_arm_a's beam) | probe 575 of 1,071 rows fail | out: V1's pair is h3 ∥ h1, and this arm reaches neither. At x −1.68, link 1 is −0.063 m into module_arm_a's carriage when stowed. module_arm_a's carriage reaches x −1.70 and the pin beams start at −1.4455 |
| 4 | a third carriage on platform a's pin line (between pin_arm_a and pin_arm_b) | not built | - | Their beams tile the deck (y −2.85..0.20, 0.22..2.85; tracks −2.60..−0.05, 0.47..2.60). A third carriage takes track from an arm that needs it for its own holes. 216's one beam for both lost 4.2 s a module |
| 5 | fixed (no track), either platform | not built | - | No free deck: the beams of module_arm (6.04 m), pin_arm_c (5.85) and bolt_arm (5.50) run platform b's 6.058 m deck; module_arm_a's (6.04) and the pin arms' (5.70) run platform a's |

**Two arms at one module** (`pairs_h3_h1.md`): at V1's parallel pair, the placed arm is 0.489-0.910 m
from pin_arm_a and pin_arm_b (9 slot pairings). Against **pin_arm_c on the same beam** it overlaps in
5 of 7 pairings, down to −0.284 m (bases at slot 0). Only slot 1, with pin_arm_d at h3 and pin_arm_c at
h1, clears (0.262 m). So at one module the placed arm pairs with an arm on platform a, not with pin_arm_c.
`exclude_d_50mm.json` adds pin_arm_d's 700 same-module step pairs under 50 mm (480 slot pairs measured)
to 251's 188. R3's C16 rows keep all of them apart in time.

## R3: the bound with the placed arm

pin_arm_d works only the holes `cb:h13r` gives it, from its own probe poses (h1, h3; 7 slot keys).
It moves from its own wait pose (y 1.0) at its own track figures. Every arm keeps to the candidate's
track: pin_arm_c's 247 poses at module 8's h1 and h2 (track 2.15, 1.85) drop out. The other arms keep
251's reach. "C16" keeps apart every same-module pair under 50 mm. "pin_arm_c's track at most 0.4"
is a sensitivity run: the floors have no arm-against-arm collision beyond those pairs, and pin_arm_d
waits at 1.0 where pin_arm_c works module 8. "V1 alone split" puts every step on the arm v44's work rows
give it, except that lp h1 and lp h3 of pin_arm_a's modules may also go to pin_arm_d. It is measured
against the same rows with nothing on pin_arm_d ("the plan's split", a weaker base than 251's free
reach).

| as set, s a module on the mix | bound |
|---|---:|
| V1 + placed arm, against V0 with three arms (251's form) | **−3.02** |
| the same under C16 (against V0 under C16) | **−2.74** |
| the same, pin_arm_c's track at most 0.4 | −2.42 |
| placed arm alone (V0 + placed arm) | −1.26 (C16, capped: −0.94) |
| V1's own share once the arm stands (C16) | −1.66 |
| V1 alone split between pin_arm_a and the placed arm (against the plan's split; the same under C16) | −1.32 |
| R1's unplaced arm, V1 + arm, for comparison | −3.16 |

Placing the arm costs 0.14 of R1's 3.16 s a module. C16 at one module costs 0.28 more, and keeping
pin_arm_c off the waiting arm's place costs 0.32 more. What binds after the last set is a swage of
pin_arm_a or pin_arm_b on platform a. The placed arm takes h1/h3 swages and lps and pairs with them
at one module.

Output of `table.py`, R3 part:

#### R3: pin_arm_d placed (its own reach), against V0 with three arms

R3, free (bay 0, Σ of the three stages, s; a bound, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span |
|---|---:|---:|---:|---:|---:|---:|
| V0, three pin arms (R1's base) | 100.03 (best 144.17) | +0.00 | 103.87 (best 131.15) | +0.00 | **+0.00** | +0.00 |
| V0 + pin_arm_d placed (cb:h13r) | 97.65 (best 122.25) | -2.38 | 96.80 (best 114.04) | -7.07 | **-0.56** | -2.30 |
| V1 + pin_arm_d placed (cb:h13r) | 86.70 (best 118.62) | -13.33 | 87.62 (best 109.03) | -16.25 | **-1.74** | -2.80 |

R3, as set (bay 0, Σ of the three stages, s; a bound, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span |
|---|---:|---:|---:|---:|---:|---:|
| V0, three pin arms (R1's base) | 268.94 (best 270.86) | +0.00 | 251.14 | +0.00 | **+0.00** | +0.00 |
| V0 + pin_arm_d placed (cb:h13r) | 259.06 | -9.88 | 239.55 | -11.59 | **-1.26** | -1.38 |
| V1 + pin_arm_d placed (cb:h13r) | 244.20 | -24.74 | 224.55 | -26.59 | **-3.02** | -3.13 |

What binds: the arm and step that end each stage (busiest arm, s of process); as set also the last module set and the span after it:

| variant | type, stage | free: last step (busiest) | as set: last step (busiest) | as set: last set (s) → span after it |
|---|---|---|---|---|
| V0 + pin_arm_d placed (cb | 9, 1 | pin_arm_d swage 1/3 (pin_arm_a 29) | pin_arm_a swage 1/0 (pin_arm_a 33) | 78.28 → 25.48 |
| V0 + pin_arm_d placed (cb | 9, 2 | pin_arm_b swage 5/2 (pin_arm_a 29) | pin_arm_a swage 4/0 (pin_arm_a 30) | 52.84 → 25.21 |
| V0 + pin_arm_d placed (cb | 9, 3 | pin_arm_a swage 6/0 (pin_arm_a 29) | pin_arm_d swage 8/1 (pin_arm_b 28) | 47.65 → 29.60 |
| V0 + pin_arm_d placed (cb | 8, 1 | pin_arm_d swage 1/3 (pin_arm_a 29) | pin_arm_a swage 1/0 (pin_arm_c 34) | 78.28 → 25.48 |
| V0 + pin_arm_d placed (cb | 8, 2 | pin_arm_a swage 4/0 (pin_arm_a 27) | pin_arm_a swage 4/0 (pin_arm_c 37) | 52.84 → 25.21 |
| V0 + pin_arm_d placed (cb | 8, 3 | pin_arm_a swage 6/0 (pin_arm_a 21) | pin_arm_a swage 7/0 (pin_arm_b 18) | 31.63 → 26.11 |
| V1 + pin_arm_d placed (cb | 9, 1 | pin_arm_b swage 2/2 (pin_arm_a 27) | pin_arm_b swage 1/2 (pin_arm_c 32) | 78.28 → 20.48 |
| V1 + pin_arm_d placed (cb | 9, 2 | pin_arm_b swage 5/2 (pin_arm_a 29) | pin_arm_a swage 4/0 (pin_arm_c 34) | 52.84 → 20.21 |
| V1 + pin_arm_d placed (cb | 9, 3 | pin_arm_d swage 8/1 (pin_arm_a 27) | pin_arm_d swage 8/1 (pin_arm_c 27) | 47.65 → 24.74 |
| V1 + pin_arm_d placed (cb | 8, 1 | pin_arm_b swage 2/2 (pin_arm_a 27) | pin_arm_a swage 1/0 (pin_arm_a 33) | 78.28 → 20.48 |
| V1 + pin_arm_d placed (cb | 8, 2 | pin_arm_a swage 3/2 (pin_arm_a 29) | pin_arm_a swage 4/0 (pin_arm_c 30) | 52.84 → 20.21 |
| V1 + pin_arm_d placed (cb | 8, 3 | pin_arm_a swage 6/0 (pin_arm_a 21) | pin_arm_a swage 7/0 (pin_arm_c 21) | 31.63 → 21.11 |

#### R3 under C16 at one module (251's and pin_arm_d's pairs under 50 mm apart in time), against V0 with three arms so re-solved

R3, C16, free (bay 0, Σ of the three stages, s; a bound, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span |
|---|---:|---:|---:|---:|---:|---:|
| V0, three pin arms, 251's C16 pairs apart (257's base) | 99.55 (best 144.17) | +0.00 | 104.23 (best 131.66) | +0.00 | **+0.00** | +0.00 |
| V1 + pin_arm_d placed, C16 pairs apart | 87.00 (best 118.24) | -12.55 | 87.57 (best 108.40) | -16.66 | **-1.72** | -2.89 |

R3, C16, as set (bay 0, Σ of the three stages, s; a bound, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span |
|---|---:|---:|---:|---:|---:|---:|
| V0, three pin arms, 251's C16 pairs apart (257's base) | 267.68 (best 270.86) | +0.00 | 251.14 | +0.00 | **+0.00** | +0.00 |
| V1 + pin_arm_d placed, C16 pairs apart | 246.12 | -21.56 | 226.14 | -25.00 | **-2.74** | -2.93 |

What binds: the arm and step that end each stage (busiest arm, s of process); as set also the last module set and the span after it:

| variant | type, stage | free: last step (busiest) | as set: last step (busiest) | as set: last set (s) → span after it |
|---|---|---|---|---|
| V1 + pin_arm_d placed, C16 pairs apart | 9, 1 | pin_arm_b swage 2/2 (pin_arm_a 27) | pin_arm_a swage 1/0 (pin_arm_a 31) | 78.28 → 20.48 |
| V1 + pin_arm_d placed, C16 pairs apart | 9, 2 | pin_arm_b swage 5/2 (pin_arm_a 27) | pin_arm_a swage 4/0 (pin_arm_a 27) | 52.84 → 20.21 |
| V1 + pin_arm_d placed, C16 pairs apart | 9, 3 | pin_arm_a swage 6/0 (pin_arm_a 27) | pin_arm_b swage 8/2 (pin_arm_b 35) | 47.65 → 26.66 |
| V1 + pin_arm_d placed, C16 pairs apart | 8, 1 | pin_arm_b swage 2/2 (pin_arm_a 27) | pin_arm_b swage 1/2 (pin_arm_a 28) | 78.28 → 20.48 |
| V1 + pin_arm_d placed, C16 pairs apart | 8, 2 | pin_arm_a swage 4/0 (pin_arm_a 27) | pin_arm_a swage 4/0 (pin_arm_a 36) | 52.84 → 20.21 |
| V1 + pin_arm_d placed, C16 pairs apart | 8, 3 | pin_arm_a swage 6/0 (pin_arm_a 21) | pin_arm_d swage 7/1 (pin_arm_b 18) | 31.63 → 22.70 |

#### R3 under C16: V1's own gain once the arm is placed

R3, C16, against V0 with the placed arm, free (bay 0, Σ of the three stages, s; a bound, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span |
|---|---:|---:|---:|---:|---:|---:|
| V0, three arms + placed pin_arm_d, C16 pairs apart (base) | 98.06 (best 122.44) | +0.00 | 96.88 (best 113.88) | +0.00 | **+0.00** | +0.00 |
| V1 + pin_arm_d placed, C16 pairs apart | 87.00 (best 118.24) | -11.06 | 87.57 (best 108.40) | -9.31 | **-1.20** | -0.57 |

R3, C16, against V0 with the placed arm, as set (bay 0, Σ of the three stages, s; a bound, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span |
|---|---:|---:|---:|---:|---:|---:|
| V0, three arms + placed pin_arm_d, C16 pairs apart (base) | 259.26 | +0.00 | 241.14 | +0.00 | **+0.00** | +0.00 |
| V1 + pin_arm_d placed, C16 pairs apart | 246.12 | -13.14 | 226.14 | -15.00 | **-1.66** | -1.66 |

What binds: the arm and step that end each stage (busiest arm, s of process); as set also the last module set and the span after it:

| variant | type, stage | free: last step (busiest) | as set: last step (busiest) | as set: last set (s) → span after it |
|---|---|---|---|---|
| V1 + pin_arm_d placed, C16 pairs apart | 9, 1 | pin_arm_b swage 2/2 (pin_arm_a 27) | pin_arm_a swage 1/0 (pin_arm_a 31) | 78.28 → 20.48 |
| V1 + pin_arm_d placed, C16 pairs apart | 9, 2 | pin_arm_b swage 5/2 (pin_arm_a 27) | pin_arm_a swage 4/0 (pin_arm_a 27) | 52.84 → 20.21 |
| V1 + pin_arm_d placed, C16 pairs apart | 9, 3 | pin_arm_a swage 6/0 (pin_arm_a 27) | pin_arm_b swage 8/2 (pin_arm_b 35) | 47.65 → 26.66 |
| V1 + pin_arm_d placed, C16 pairs apart | 8, 1 | pin_arm_b swage 2/2 (pin_arm_a 27) | pin_arm_b swage 1/2 (pin_arm_a 28) | 78.28 → 20.48 |
| V1 + pin_arm_d placed, C16 pairs apart | 8, 2 | pin_arm_a swage 4/0 (pin_arm_a 27) | pin_arm_a swage 4/0 (pin_arm_a 36) | 52.84 → 20.21 |
| V1 + pin_arm_d placed, C16 pairs apart | 8, 3 | pin_arm_a swage 6/0 (pin_arm_a 21) | pin_arm_d swage 7/1 (pin_arm_b 18) | 31.63 → 22.70 |

#### R3 under C16 with pin_arm_c kept off pin_arm_d's waiting place (track at most 0.4)

R3, C16, pin_arm_c capped, free (bay 0, Σ of the three stages, s; a bound, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span |
|---|---:|---:|---:|---:|---:|---:|
| V0, three pin arms, 251's C16 pairs apart (257's base) | 99.55 (best 144.17) | +0.00 | 104.23 (best 131.66) | +0.00 | **+0.00** | +0.00 |
| V0 + pin_arm_d placed, C16, pin_arm_c's track at most 0.4 | 109.83 (best 124.60) | +10.28 | 99.50 (best 114.22) | -4.73 | **+0.33** | -2.18 |
| V1 + pin_arm_d placed, C16, pin_arm_c's track at most 0.4 | 91.71 (best 119.79) | -7.84 | 88.48 (best 108.78) | -15.75 | **-1.39** | -2.78 |

R3, C16, pin_arm_c capped, as set (bay 0, Σ of the three stages, s; a bound, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span |
|---|---:|---:|---:|---:|---:|---:|
| V0, three pin arms, 251's C16 pairs apart (257's base) | 267.68 (best 270.86) | +0.00 | 251.14 | +0.00 | **+0.00** | +0.00 |
| V0 + pin_arm_d placed, C16, pin_arm_c's track at most 0.4 | 261.62 | -6.06 | 241.14 | -10.00 | **-0.94** | -1.13 |
| V1 + pin_arm_d placed, C16, pin_arm_c's track at most 0.4 | 251.62 | -16.06 | 226.14 | -25.00 | **-2.42** | -2.60 |

What binds: the arm and step that end each stage (busiest arm, s of process); as set also the last module set and the span after it:

| variant | type, stage | free: last step (busiest) | as set: last step (busiest) | as set: last set (s) → span after it |
|---|---|---|---|---|
| V0 + pin_arm_d placed, C16, pin_arm_c's track at most 0.4 | 9, 1 | pin_arm_d swage 1/3 (pin_arm_a 29) | pin_arm_d swage 1/3 (pin_arm_a 33) | 78.28 → 25.48 |
| V0 + pin_arm_d placed, C16, pin_arm_c's track at most 0.4 | 9, 2 | pin_arm_b swage 5/2 (pin_arm_a 29) | pin_arm_a swage 4/0 (pin_arm_a 35) | 52.84 → 25.21 |
| V0 + pin_arm_d placed, C16, pin_arm_c's track at most 0.4 | 9, 3 | pin_arm_a swage 6/0 (pin_arm_b 27) | pin_arm_d swage 8/1 (pin_arm_b 32) | 47.65 → 32.16 |
| V0 + pin_arm_d placed, C16, pin_arm_c's track at most 0.4 | 8, 1 | pin_arm_d swage 2/3 (pin_arm_a 29) | pin_arm_a swage 1/0 (pin_arm_c 30) | 78.28 → 25.48 |
| V0 + pin_arm_d placed, C16, pin_arm_c's track at most 0.4 | 8, 2 | pin_arm_a swage 3/2 (pin_arm_a 29) | pin_arm_c swage 4/1 (pin_arm_a 30) | 52.84 → 25.21 |
| V0 + pin_arm_d placed, C16, pin_arm_c's track at most 0.4 | 8, 3 | pin_arm_a swage 6/0 (pin_arm_a 21) | pin_arm_d swage 7/1 (pin_arm_c 22) | 31.63 → 27.70 |
| V1 + pin_arm_d placed, C16, pin_arm_c's track at most 0.4 | 9, 1 | pin_arm_b swage 2/2 (pin_arm_a 27) | pin_arm_c swage 1/1 (pin_arm_a 32) | 78.28 → 20.48 |
| V1 + pin_arm_d placed, C16, pin_arm_c's track at most 0.4 | 9, 2 | pin_arm_b swage 5/2 (pin_arm_a 27) | pin_arm_a swage 4/0 (pin_arm_c 32) | 52.84 → 20.21 |
| V1 + pin_arm_d placed, C16, pin_arm_c's track at most 0.4 | 9, 3 | pin_arm_b swage 8/2 (pin_arm_a 29) | pin_arm_b swage 8/2 (pin_arm_b 37) | 47.65 → 32.16 |
| V1 + pin_arm_d placed, C16, pin_arm_c's track at most 0.4 | 8, 1 | pin_arm_b swage 2/2 (pin_arm_a 27) | pin_arm_b swage 1/2 (pin_arm_a 32) | 78.28 → 20.48 |
| V1 + pin_arm_d placed, C16, pin_arm_c's track at most 0.4 | 8, 2 | pin_arm_c swage 3/3 (pin_arm_a 27) | pin_arm_a swage 4/0 (pin_arm_a 29) | 52.84 → 20.21 |
| V1 + pin_arm_d placed, C16, pin_arm_c's track at most 0.4 | 8, 3 | pin_arm_d swage 7/3 (pin_arm_a 21) | pin_arm_d swage 7/1 (pin_arm_a 23) | 31.63 → 22.70 |

#### R3: V1 alone split between pin_arm_a and the placed arm

R3 split, free (bay 0, Σ of the three stages, s; a bound, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span |
|---|---:|---:|---:|---:|---:|---:|
| V0 at the plan's split (every step on v44's arm) | 228.06 | +0.00 | 207.41 | +0.00 | **+0.00** | +0.00 |
| V1 alone split between pin_arm_a and pin_arm_d | 192.04 | -36.02 | 164.44 | -42.97 | **-4.65** | -4.65 |

R3 split, as set (bay 0, Σ of the three stages, s; a bound, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span |
|---|---:|---:|---:|---:|---:|---:|
| V0 at the plan's split (every step on v44's arm) | 311.40 | +0.00 | 278.76 | +0.00 | **+0.00** | +0.00 |
| V1 alone split between pin_arm_a and pin_arm_d | 300.83 | -10.57 | 266.90 | -11.86 | **-1.32** | -1.32 |

What binds: the arm and step that end each stage (busiest arm, s of process); as set also the last module set and the span after it:

| variant | type, stage | free: last step (busiest) | as set: last step (busiest) | as set: last set (s) → span after it |
|---|---|---|---|---|
| V1 alone split between pin_arm_a and pin_arm_d | 9, 1 | pin_arm_a swage 0/0 (pin_arm_a 43) | pin_arm_b swage 2/2 (pin_arm_a 48) | 78.28 → 36.89 |
| V1 alone split between pin_arm_a and pin_arm_d | 9, 2 | pin_arm_a swage 3/2 (pin_arm_a 43) | pin_arm_b swage 5/2 (pin_arm_a 48) | 52.84 → 33.26 |
| V1 alone split between pin_arm_a and pin_arm_d | 9, 3 | pin_arm_b swage 8/2 (pin_arm_b 49) | pin_arm_b swage 8/2 (pin_arm_b 49) | 47.65 → 51.91 |
| V1 alone split between pin_arm_a and pin_arm_d | 8, 1 | pin_arm_a swage 0/0 (pin_arm_a 43) | pin_arm_b swage 2/2 (pin_arm_a 48) | 78.28 → 36.69 |
| V1 alone split between pin_arm_a and pin_arm_d | 8, 2 | pin_arm_a swage 4/0 (pin_arm_a 43) | pin_arm_b swage 5/2 (pin_arm_a 48) | 52.84 → 32.14 |
| V1 alone split between pin_arm_a and pin_arm_d | 8, 3 | pin_arm_a swage 6/0 (pin_arm_a 27) | pin_arm_a swage 7/0 (pin_arm_a 27) | 31.63 → 35.32 |

#### R3: the same split under C16

R3 split, C16, free (bay 0, Σ of the three stages, s; a bound, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span |
|---|---:|---:|---:|---:|---:|---:|
| V0 at the plan's split, C16 pairs apart | 228.06 | +0.00 | 207.41 | +0.00 | **+0.00** | +0.00 |
| V1 alone split between pin_arm_a and pin_arm_d, C16 pairs apart | 192.04 | -36.02 | 164.44 | -42.97 | **-4.65** | -4.65 |

R3 split, C16, as set (bay 0, Σ of the three stages, s; a bound, not a plan):

| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | Δ by best span |
|---|---:|---:|---:|---:|---:|---:|
| V0 at the plan's split, C16 pairs apart | 311.40 | +0.00 | 278.76 | +0.00 | **+0.00** | +0.00 |
| V1 alone split between pin_arm_a and pin_arm_d, C16 pairs apart | 300.83 | -10.57 | 266.90 | -11.86 | **-1.32** | -1.32 |

What binds: the arm and step that end each stage (busiest arm, s of process); as set also the last module set and the span after it:

| variant | type, stage | free: last step (busiest) | as set: last step (busiest) | as set: last set (s) → span after it |
|---|---|---|---|---|
| V1 alone split between pin_arm_a and pin_arm_d, C16 pairs apart | 9, 1 | pin_arm_a swage 0/0 (pin_arm_a 43) | pin_arm_b swage 2/2 (pin_arm_a 48) | 78.28 → 36.89 |
| V1 alone split between pin_arm_a and pin_arm_d, C16 pairs apart | 9, 2 | pin_arm_a swage 3/2 (pin_arm_a 43) | pin_arm_b swage 5/2 (pin_arm_a 48) | 52.84 → 33.26 |
| V1 alone split between pin_arm_a and pin_arm_d, C16 pairs apart | 9, 3 | pin_arm_b swage 8/2 (pin_arm_b 49) | pin_arm_b swage 8/2 (pin_arm_b 49) | 47.65 → 51.91 |
| V1 alone split between pin_arm_a and pin_arm_d, C16 pairs apart | 8, 1 | pin_arm_a swage 0/0 (pin_arm_a 43) | pin_arm_b swage 2/2 (pin_arm_a 48) | 78.28 → 36.69 |
| V1 alone split between pin_arm_a and pin_arm_d, C16 pairs apart | 8, 2 | pin_arm_a swage 4/0 (pin_arm_a 43) | pin_arm_b swage 5/2 (pin_arm_a 48) | 52.84 → 32.14 |
| V1 alone split between pin_arm_a and pin_arm_d, C16 pairs apart | 8, 3 | pin_arm_a swage 6/0 (pin_arm_a 27) | pin_arm_a swage 7/0 (pin_arm_a 27) | 31.63 → 35.32 |


## R4: what the planner needs, and the verdict

**Today it does not plan two arms' locates at one module at once.** `needs_of`
(`layout/layout_plan.cc:1196-1235`) makes each hole step wait for the module's hole step before it in the
checker's step list (`layout/layout_check.cc:1385`, `bay::kLocateOrder` 0, 2, 3, 1), whichever arm does
it. Under `swage_after_pins`, a swage waits for the module's last pin. So two arms already work one
module at once for swages: v44's bay 0 at 9 has 15 overlapping swage pairs by two arms, and 8 more of a
swage with a locate or pin, the windows counting their moves. h3's and h1's lps are never at once. The
verifier (`layout/layout_replay.cc:910-935`, `last_hole` / `last_pin`), the critical path
(`layout/layout_critical.cc:205-225`) and the lower bound (`rover_cell/bound/bound.cc:94-100`) hold the
same chain. 257 found that V1 with the plan's three arms re-times to 0 for this reason.

**What a planner task changes** (roughly 200-300 lines with tests, plus plans):

| where | change | size |
|---|---|---|
| `layout/layout.h`, `layout/layout.cc` | an opt-in field, e.g. `order.pin_chain: "h0_h2_then_h3_h1"` (absent = today), in the optional list | ~15 lines |
| new `layout/layout_pin_chain.{h,cc}` | one rule, used by every reader: a hole step's predecessors under V1. lp h3 and lp h1 need lp h2's pin, not each other; a swage needs both h3's and h1's pins. `layout_plan.cc` is at its size cap | ~60 lines + a unit test |
| `layout/layout_plan.cc` `needs_of` | call the rule | ~10 lines |
| `layout/layout_replay.cc`, `layout/layout_critical.cc`, `rover_cell/bound/bound.cc` | the same rule in the verifier, critical path and bound (the verifier with a tamper test) | ~20 lines each |
| `rover_cell/layouts/` | the candidate `rover_cell_v15_legs_pin_d` (+ `_m8`) with the split the plans choose: R3's figures prefer pin_arm_d on h1/h3 paired with pin_arm_a/b, not with pin_arm_c | rows only |
| `layout/plan_replay_staged_test` | the new names in `StagedNames()` and `Short()` | 2 lines |
| plans | 3-bay plans at 9 and 8, seeds 1 and 2: about 4 plans of 10-20 min (one at a time; four pin arms will likely peak above v41's 3-4 GB) | - |

Planner risks this bound does not price:

- pin_arm_c and pin_arm_d share one beam and cannot pass each other.
- pin_arm_d's mid-track wait at y 1.0 sits where pin_arm_c works module 8. The capped figure is −2.42.
- 216's rule: one burst a stage per arm; an arm idle between two steps stays at its last hole.
- `borrowed_last` and the swage order still apply across arms.

**Verdict: worth a planner task.** The bound with the placed arm is **−3.02 s a module** as set, and
**−2.74** under C16 at one module (−2.42 with pin_arm_c capped). Each is ≥ 1.0. V1 alone, split
between pin_arm_a and the placed arm, gives −1.32.

Past shares warn against counting on the bound. 244 realized 70 % of a stage-3 as-set bound and 0 % in
stages 1-2. At that share, R3 would give −0.44 s a module (C16; −0.64 without). Most of the gain is in
stages 1-2: under C16, stage 1 gives −9.03, stage 2 −8.91 and stage 3 −3.62 s a bay at 9 (−7.06 at 8).
In stages 1-2, 257 found the sets and the pin arms' passing waits hold the plan.

## Readings and assumptions

- "As set, both types" is the decision figure, as 251's. Free floors are shown, but V0's free floor is
  open (gap ~44 s at 9), so a free Δ against it means little; "Δ by best span" stands beside it.
- R1 is run without C16 pairs, as 251's R6 was, so that it compares with −1.56 / −1.38 / −3.14. R3 is
  given both without and with C16.
- R2's "wait pose in its work family": pin_arm_c's wait pose (joint 3 −130, the family of its work
  poses), at track 1.0. The candidate passes every row with it.
- "V1 alone split between pin_arm_a and the placed arm" is read as V1 realized with the plan's work rows.
  pin_arm_a's modules get their h3/h1 pair split between pin_arm_a and pin_arm_d, and pin_arm_b and
  pin_arm_c keep their rows. The base is V0 at the same rows, which is why it is weaker than 251's
  free-reach base.
- The other arms' checker poses are 247's (v41 probes). Their bases, tracks and tools are v44's
  unchanged (every pin arm field is equal but the TOPP flags).
- Process times are v25's and assumed (locate 3 + pin 2, swage 3), as in 251.
