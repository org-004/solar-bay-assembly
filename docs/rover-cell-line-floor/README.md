# A stop-and-go line of fixed stations: how fast, on paper (task 281)

**Verdict.** The recommended line, **F** (an index of two pitches, 2.288 m; two rails and two
modules a stop; one fixed KR 210 a module place, one on each platform; four 2-head rivet
units), is expected to build the mix at **10.96 s a module** (floor 9.89 s; 98.2 s a bay at
9, 88.1 s at 8), against **41.38 s** for v45 today: **3.8 times faster**, 30.4 s a module
less. With the index at 3 s and the strap bolt at 6 s it stops beating 41.38 s only when the
four-head **rivet set reaches 55.1 s**; with the rivet set at 3 s, only when an **index of one
pitch reaches 57.9 s** (the ranges asked for are 1.5-6 s and 2-4.5 s). At those ranges F is
10.17-12.55 s a module. What binds F is the module arms' own cycle (18.72 s a module at a
3 s rivet set: 8.95 s of it is the trip to the pallet and back), not the index. The line is
worth planning as a layout; nothing is registered.

Paper only: a stdlib event schedule, not a planned or simulated layout. v45's 41.38 s is a
planned figure; F's is a schedule using v45's planned move times, so planning F (collisions,
the arms' real paths at fixed bases) is what would confirm it. Every process time is still
our estimate (the rivet set has no source yet).

```
python3 -I docs/rover-cell-line-floor/line_floor.py            # the tables below, verbatim
python3 -I docs/rover-cell-line-floor/line_floor.py --params   # every parameter with its source
python3 -I docs/rover-cell-line-floor/line_floor.py --svg docs/rover-cell-line-floor/line.svg
python3 -I docs/rover-cell-line-floor/line_floor.py --trace F  # every task of three bays of 9
```

| File | What it is |
|---|---|
| `line_floor.py` | The model (R1): parameters with sources, arrangements, the event schedule, the tables. |
| `sketch.py` | The sketch to scale (R4), written by `line_floor.py --svg`. |
| `line.svg` | The sketch: plan of the two platforms with two rovers at an index, and a section at a module place. |

## The line modelled

- **Stations and places.** Along the lane (+Y downstream), rail places at Y_r and Y_r − 1.144 m
  (k = 2) or Y_r alone (k = 1); module places at Y_r + 1.5 and + 2.5 pitches: the first places
  whose two rails were placed and strapped at an earlier stop, 1.144 m clear of the rail
  being placed now. At a stop the rail station sets rails k s .. k s + k − 1 and the module
  station modules k s − 2 − j (j = place). A bay of 9 takes 6 stops at k = 2 (11 at k = 1),
  a bay of 8 also 6 (10).
- **A rail** (cell's figures): arm approach, `rail_set` 3 s (tab into the hole), a hold-down
  from above engages (0.3 s) and the arm leaves, the nutrunner below approaches, `strap_bolt`
  6 s, retreats, the hold-down lifts: 10.62 s at the place. The arm's round trip to its
  magazine (take 2 s and v45's planned moves) is off the tube: 13.68 s an arm a rail.
- **A module**: the KR 210 waits with the module above its place during the index, approaches,
  `module_set` 3 s, holds it while both rivet units set all four rivets (`rivet_s`, the heads
  having risen into the rails' hats during the set), retreats while the heads drop out of the
  hats (0.265 s): 6.58 s at the place, 18.72 s an arm a module with its round trip to the pallet.
- **The index**: drive k × 1.144 m at 2 m/s² (1.513 s one pitch, 2.139 s two) plus settling and
  re-sensing 1.487 s (run 139's expected 3.0 s for one pitch). Nothing touching the tube
  overlaps it; the arms' trips do.
- **Back to back**: the next rover moves up as soon as its tube stays 0.462 m behind the
  leader's. At k = 2 its first stop (two rails) runs during the leader's last stop (the gap is
  then 0.824 m), so the change between bays costs nothing at the rail station; the module
  station's first module of the next bay waits for its arm, as every module does.
- **Fill and drain** as the scorecard counts them: the first rover's tube_in 3.42 s and align
  5 s, the last bay_out 3.42 s, three bays of one size, (cycle_s at 8 + cycle_s at 9) / 17.

## R2: arrangements (s a module over the mix; 3 bays of 8 and 3 of 9)

| id | arrangement | floor | expected | at 9 / at 8 (cycle_s) | x faster than v45 | binds (share of the steady bay at 9 busy; a place counts its index) |
|---|---|---|---|---|---|---|
| A | one fixed module arm; one rail a stop; index one pitch | 18.09 | **20.13** | 180.4 / 161.7 | 2.06 | module arm 97%, module place 90% |
| B | two module arms alternating at one place; one rail a stop; one pitch | 14.59 | **16.01** | 142.9 / 129.2 | 2.58 | rail arm 93%, rail place 90% |
| C | as B with two rail arms alternating at one rail place | 14.28 | **15.94** | 142.3 / 128.7 | 2.60 | rail place 90%, module place 63% |
| D | as C, rail set at one stop, held and strapped at the next (two rail places) | 10.72 | **12.44** | 110.9 / 100.6 | 3.33 | rail strap place 87%, module place 84% |
| E | two rails a stop, one module arm for two module places; index two pitches | 17.35 | **19.26** | 173.1 / 154.4 | 2.15 | module arm 100%, module place 1 89% |
| F (rec.) | two rails and two modules a stop, one arm a module place; two pitches | 9.89 | **10.96** | 98.2 / 88.1 | 3.78 | module arm 100%, module place 0 96% |
| H | as F, each of the two module arms reaching both module places | 9.65 | **10.71** | 93.9 / 88.1 | 3.87 | module arm 100%, module place 1 83% |
| G | as F with two module arms alternating at each place (four KR 210) | 8.23 | **9.10** | 77.4 / 77.4 | 4.55 | rail arm 82%, rail place 1 81% |

F's six bays back to back (9, 9, 9, 8, 8, 8; as s_per_module_six): 10.69 s a module.

Index a stop (expected): one pitch 3.000 s, two pitches 3.626 s; floors 1.513 / 2.139 s.

## R3: sensitivities of F (expected 10.96 s a module; one value changed at a time)

| parameter | value | s a module | change | cycle_s at 9 / at 8 |
|---|---|---|---|---|
| rivet_s | 1.5 | 10.17 | -0.79 | 90.7 / 82.1 |
| rivet_s | 3.0 | 10.96 | +0.00 | 98.2 / 88.1 |
| rivet_s | 6.0 | 12.55 | +1.59 | 113.2 / 100.1 |
| index (s a one-pitch stop) | 2.0 | 10.84 | -0.12 | 97.9 / 86.4 |
| index (s a one-pitch stop) | 3.0 | 10.96 | +0.00 | 98.2 / 88.1 |
| index (s a one-pitch stop) | 4.5 | 11.17 | +0.21 | 98.7 / 91.1 |
| strap_bolt_s | 1.3 | 10.66 | -0.30 | 96.7 / 84.6 |
| strap_bolt_s | 6.0 | 10.96 | +0.00 | 98.2 / 88.1 |

The same for every arrangement (expected, s a module):

| id | rivet 1.5 | rivet 3 | rivet 6 | index 2 | index 3 | index 4.5 | strap 1.3 | strap 6 |
|---|---|---|---|---|---|---|---|---|
| A | 18.63 | 20.13 | 23.13 | 19.93 | 20.13 | 20.48 | 19.59 | 20.13 |
| B | 15.95 | 16.01 | 16.13 | 15.97 | 16.01 | 17.62 | 15.82 | 16.01 |
| C | 15.89 | 15.94 | 16.06 | 14.83 | 15.94 | 17.62 | 11.33 | 15.94 |
| D | 12.38 | 12.44 | 14.80 | 11.32 | 12.44 | 14.18 | 11.23 | 12.44 |
| E | 17.76 | 19.26 | 22.26 | 19.23 | 19.26 | 19.32 | 19.08 | 19.26 |
| F | 10.17 | 10.96 | 12.55 | 10.84 | 10.96 | 11.17 | 10.66 | 10.96 |
| H | 9.94 | 10.71 | 12.24 | 10.56 | 10.71 | 10.97 | 10.40 | 10.71 |
| G | 9.04 | 9.10 | 9.22 | 8.75 | 9.10 | 9.98 | 8.61 | 9.10 |

## R7: where F stops beating v45's 41.38 s a module

- rivet set (four heads at once): **55.1 s** (index 3 s, strap 6 s)
- index (a one-pitch stop, drive + settle + sense): **57.9 s** (rivet 3 s)

## R5: rovers back to back (F at 9; reported, not scored)

| field distance | bay interval | in the line | away (field, back, feeder, in) | rovers |
|---|---|---|---|---|
| 0 m | 93.6 s | 115.7 s | 48.1 s | 2 |
| 50 m | 93.6 s | 115.7 s | 150.1 s | 3 |
| 200 m | 93.6 s | 115.7 s | 450.1 s | 7 |

**Recommendation: F.** It is the owner's two rails a stop with the matching two-pitch index,
and the fastest arrangement that keeps v45's two KR 210s: 10.96 s a module, 3.8 x v45. Two
rails a stop halve the rail station's load (one pitch with one rail place binds B and C at
10.62 s + the index a stop); two module places let both KR 210s work at once instead of
alternating at one place, so their round trips, which bind, are not lengthened by the index.
H (each KR 210 reaching both places) gains 0.25 s a module by balancing the odd ninth module,
at the cost of two arms working 1.144 m apart at one place in turn; plan F first, H as its
variant. G (four KR 210s, 9.10 s) is not recommended: two KR 210s with their pallets a
platform side, plus the rail station, do not fit on 6.058 m platforms (each KR 210 with its
pallet needs about 2.4 m along Y), and the rail station binds it. D (one pitch, the rail set
at one stop and strapped at the next) is the best one-pitch line, 12.44 s, if a two-pitch
index proves unworkable; it leaves the rail unheld on its tab during one index.

**What binds, and the levers.** In F the module arms bind (100 % busy); the module places are
96 % busy counting their index. A second off the arm's round trip is worth 0.45 s a
module; the rivet set 0.53 s a module a second; the index 0.13 (it hides in the arms' trips);
the strap bolt 0.06. The cheapest lever for the next task is a module presenter beside each
place: with the pallet trips cut to 0.5 s each way F gives 9.10 s a module and the rail
station binds (rail arm 82 % busy).

## The owner's estimates, checked

- Index ~2.5-4.5 s unmitigated: one pitch 3.0 s expected, 1.513 s drive floor; two pitches
  3.63 s. ~2 s with mitigations: below the two-pitch drive alone (2.139 s at 2 m/s²); for one
  pitch it needs settling and sensing within 0.49 s. In F the index is not what binds.
- One fixed KR 210, ~18-20 s a module: the arm's cycle is 18.72 s at a 3 s rivet set (A:
  20.13 s a module over the mix with the bay changes, fill and drain).
- Two alternating, ~10-12 s: their module side is 9.4-9.6 s a module (B), but B is 16.01 s
  because one rail a stop at one place binds (10.62 s + 3 s index a stop); the estimate holds
  only with a rail station that keeps up (F 10.96, D 12.44).

## R5: rovers

Two rovers are in the line at once at each bay change (the leader's last stop and the
follower's first), and one waits aligned behind: F needs 2 rovers back to back with no field
trip, **3 at 50 m and 7 at 200 m** (field 1.0 m/s each way, Program 3's 12.50 s placement,
7.16 s exit, 20 s at the feeder, tube_in and align). Reported, not scored. The lane must hold
a waiting rover upstream: a tube of 10.616 m behind the one at its first stop.

## R4: the sketch (`line.svg`) and what it does not show

![Line F to scale](line.svg)

Not shown to hold, to be checked by the layout task:

1. **Rivet heads against the masts (C16 50 mm).** Heads at X = ±0.200 m (the 400 mm span)
   leave 0.34 m between the heads' beams for a mast and cradle passing in an index; the mast's
   width across X is our guide's, unknown (0.24 m drawn: exactly 50 mm a side). At the 790 and
   1,400 mm spans there is room.
2. **Heads in the rail's hat (C16 15 mm in a working zone).** The head enters the hat (96 mm
   inside, 80 mm deep) from below at the strap's side; the strap and its bolt (80 mm below the
   axis, near X = 0) are about 0.1 m away. Not checked against the strap's ears or the tab.
3. **Two modules set side by side.** The two module places are 1.144 m apart: the two KR 210s'
   grippers work 10 mm-gap modules within seconds of each other (the trace staggers them by
   about 4.5 s). The 15 mm working clearance between two moving grippers is not shown.
4. **Reach.** KR 210 at X = ±2.0 m: 2.22 m A2-to-wrist at the set against 2.375 m (0.16 m
   margin, our wrist height); pallet beside each platform within reach. The KR 20 rail arms at
   X = −1.55 m reach the rail (1.55 m) over the tube but their reach to a rail at Y_r − 1.144
   from a magazine on the deck is not checked; nor the KR 10 nutrunners' reach under the tube.
5. **Rivet units against the KR 210 bases.** Units on the platforms' inner edges (to X = ±1.45 m)
   and the KR 210 base (from X = ±1.55 m): 0.10 m between them, footprints ours.
6. **The hold-down arch** over the rail places stands on both platforms; the bare tube and
   rails pass under it, modules do not reach it. Its height and posts are not drawn.

## R6: the bound program, not extended

The bound's span identity (`rover_cell/bound/bound.md`, equation (1)) holds one bay in the lane
at a time, with a window per bay and an exchange between windows. A line holds two bays at once
at a bay change and each station sees a bay only for its few stops, so the identity, the stage
term and the exchange term do not apply; a line model would be a second model beside the
first, not an extension of it. What fits is used here: the cell's process times, v45's planned
legs and moves (the bound's `layout_terms.py` figures come from the same plan), the rover's
exchange (tube_in, align, bay_out) and the scorecard's counting. No bound file changed.

## Readings of the task

- "Two at a time, to match the index" read as an index of two pitches with two rails and two
  modules a stop (F); at one pitch a second rail place only helps if it splits the work (D).
- "Held from above while arms below tighten": a hold-down on an arch (ours, 0.3 s each way),
  so the placing arm leaves before the strap; with the arm holding, F's rail arms would cycle
  in about 20.1 s a stop, longer than the module arms' 18.72 s, and bind instead.
- `module_set` 3 s brings the module within the rivet noses' capture; there is no separate
  locate (the rivet set's engage is in `rivet_s`).
- The expected figure adds what I judge real: settling and re-sensing at each stop, and v45's
  mean planned moves (the floor takes their fastest). No further margin; F is a schedule, so
  planning it should add less than the cell's 2.2 x over its bound.
- Process times are the cell's (all ours), so the comparison with v45 is like for like.

## Parameters (AC3)

Tagged `ours`: `index_settle_sense_s`, `align_s`, `rail_take_s`, `rail_set_s`,
`strap_bolt_s`, `holder_s`, `module_take_s`, `module_set_s`, `rivet_s`, `return_speed`,
`feeder_s` (and the sketch's sizes, listed in `sketch.py`). Every parameter, from `--params`:

| parameter | value | floor | source |
|---|---|---|---|
| `pitch_m` | 1.144 |  | derived: module 1.134 m wide (published) + 0.010 m gap (ours), parts.md |
| `rail_end_m` | 0.16 |  | derived: rails at Y = 0.160 + 1.144 k on 10.616 / 9.472 m tubes: 0.160 m from each end at 9 and at 8 (parts.md) |
| `tube_gap_m` | 0.462 |  | derived: run 139 (quoted by the task): the follower's tube 0.462 m behind the leader's |
| `cell_reference_s` | 41.38 |  | derived: v45 rover_cell_v16_legs, scorecard s_per_module (planned) |
| `rover_accel` | 2 |  | derived: run 099, a stop inside a 4 m safety-scanner field (rover-speed.md) |
| `rover_speed` | 3 |  | derived: run 099, laden on the cell floor (rover-speed.md) |
| `index_settle_sense_s` | 1.487 | 0 | ours: run 139's expected index 3.0 s less its drive 1.513 s (settling of the ~3 Hz along mode 0.5-3.2 s by tyre stiffness, ~1.19 s taken, plus re-sensing 0.3 s); the floor has none |
| `tube_in_s` | 3.41667 |  | derived: v45 plan, 5.75 m from the feeder at 3.0 m/s, 2.0 m/s^2: 5.75/3 + 3/2 |
| `align_s` | 5 |  | ours: the cell's align_s (layout/layout_rover.cc), the first rover's clamp |
| `bay_out_s` | 3.41667 |  | derived: v45 plan's bay_out, as tube_in |
| `rail_take_s` | 2 |  | ours: the cell's process_s rail_take |
| `rail_set_s` | 3 |  | ours: the cell's process_s rail_set (tab into the hole) |
| `strap_bolt_s` | 6 |  | ours: the cell's process_s strap_bolt; rundown alone 1.0-1.3 s derived from Atlas Copco QST34 (mechanisms-and-fastening.md) |
| `holder_s` | 0.3 |  | ours: a pneumatic hold-down from above, to engage (and again to release) |
| `rail_approach_s` | 0.367 |  | derived: v45 plan, mean of 30 rail_set approaches (0.20 m leg) |
| `rail_retreat_s` | 0.257 |  | derived: v45 plan, mean of 30 rail_set retreats (0.15 m) |
| `rail_take_approach_s` | 0.398 |  | derived: v45 plan, mean of 30 rail_take approaches |
| `rail_take_retreat_s` | 0.503 |  | derived: v45 plan, mean of 30 rail_take retreats |
| `rail_move_to_set_s` | 3.591 | 2.792 | derived: v45 plan, 30 KR 210 moves rack -> rail_set: mean 3.591, min 2.792 (floor); a small fixed arm with a magazine beside it is not credited |
| `rail_move_to_take_s` | 3.263 | 2.8 | derived: v45 plan, 21 moves rail_set -> rack: mean 3.263, min 2.800 (floor) |
| `bolt_approach_s` | 0.334 |  | derived: v45 plan, bolt_arm's 30 strap_bolt approaches (0.10 m) |
| `bolt_retreat_s` | 0.319 |  | derived: v45 plan, bolt_arm's 30 strap_bolt retreats (0.10 m) |
| `module_take_s` | 2 |  | ours: the cell's process_s module_take |
| `module_set_s` | 3 |  | ours: the cell's process_s module_set; here it also brings the module within the rivet noses' capture (no separate locate) |
| `rivet_s` | 3 |  | ours: the task's range 1.5-6 s for feed, engage, set, retract at four heads at once; nearest published, a fed blind fastener 2.1 s (US 5,400,942) |
| `heads_clear_s` | 0.265 |  | derived: heads drop 0.14 m out of the rail's hat (web 0.08 + foot 0.01 + C16 0.05, ours) on a Gudel FP-5 Z axis 1.67 m/s, 8 m/s^2 (published): 2 sqrt(0.14/8) |
| `module_approach_s` | 0.316 |  | derived: v45 plan, mean of 27 module_set approaches (0.15 m) |
| `module_retreat_s` | 0.251 |  | derived: v45 plan, mean of 27 module_set retreats (0.15 m) |
| `module_take_approach_s` | 0.316 |  | derived: v45 plan, mean of 27 module_take approaches |
| `module_take_retreat_s` | 0.89 |  | derived: v45 plan, mean of 27 module_take retreats (0.40 m) |
| `module_move_to_set_s` | 4.596 | 3.431 | derived: v45 plan, 27 KR 210 moves pallet -> module_set with the module (stock to bay 3.70 m): mean 4.596, min 3.431 (floor) |
| `module_move_to_take_s` | 4.349 | 3.585 | derived: v45 plan, 18 moves module_set -> pallet: mean 4.349, min 3.585 (floor) |
| `field_speed` | 1 |  | derived: run 099, laden in the field, a 50 mm step (rover-speed.md) |
| `field_accel` | 1 |  | derived: run 099 (rover-speed.md) |
| `return_speed` | 1 |  | ours: empty back at the laden field speed (the step binds the wheels) |
| `field_place_s` | 12.501 |  | derived: Program 3's placed_s since 253-r2, entry included (placement.md) |
| `field_exit_s` | 7.16 |  | derived: runs 161/162, exit at 30 deg/s steering (rover.md) |
| `feeder_s` | 20 |  | ours: a bare tube onto the cradles, clamp and check at the feeder |
