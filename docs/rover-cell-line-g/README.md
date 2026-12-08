# Line G: line F's stations with the 850 mm rail and a shorter stop (task 290)

Line F (`docs/rover-cell-line/`, task 284, v47) with the two changes the owner asked for on the
same stations: run 287's rail (`docs/rover-cell-rail-790/`) and a shorter stop. It is v48, the
chosen rover-cell version.

![Line G from above, to scale](line_g.svg)

`python3 -I docs/rover-cell-line-g/make_line_g.py` writes `rover_cell/layouts/rover_cell_line_g.json`
(from line F's `make_line.py`); `python3 -I rover_cell/bay_count/make_m8.py rover_cell_line_g` its
twin of 8 modules; `python3 -I docs/rover-cell-line-g/picture.py` the picture.

## What changed from F

- **The rail** (layout field `line.rail`, `layout/layout_line.h`): 850 mm across the tube, 2.5 mm
  sheet, 5.12 kg with its strap (0.45 kg of it strap, pins and bolt), rivet holes at the 790 mm
  span. The model draws every rail so, held and on the tube; its yaw inertia about its centre of
  mass is 0.301 kg m² against the design's 0.281 (`bay_model_test`, `RailShapeOf790`: the boxes
  draw no saddle plate, so the model is the heavier to turn). The checker's load rows weigh it:
  15.12 of 20 kg on each KR 20 with run 289's compact 10 kg gripper (120 mm deep, 150 x 120 mm).
  The rail magazine is 0.95 m long. The rivet heads stand at x = +/-0.395 m and need no move
  across. The clip under each rivet is fitted to the rail at the rail feeder, off the line, so a
  set of the four heads stays 3.0 s (287: 5.0 s with the clip placed by the heads).
- **Takes during the index** (`line.takes_early`): each arm's first take of a stop (a module
  from its pallet, a rail from the magazine) may start with the index to that stop and hold its
  part through it, as `first_rail_early` does for one rail (`layout/layout_ways.h`).
- **The module arms swapped**: on F, module_arm_a turned its module through -Y, over module
  place 1, so it could neither come in nor go back while module_arm_b worked there. On G,
  module_arm_b (platform b, base turned to +90 deg) sets place 0, turning through +Y over the
  low KR 10s; module_arm_a (platform a) sets place 1, turning through -Y, away from place 0.
  Each waits near its own pallet. Two adjacent modules can't be held at once (10 mm apart,
  C16's 50 mm between two arms' parts), so place 0's set goes first and place 1's follows
  (`LineSetBefore`): the second arm's take and swing overlap the first arm's set.
- **Hold-downs** on the far side of each rail place from the magazine, and **KR 10 wait poses**
  with A3 at 140 deg (16 deg from the limit, F's 6).
- Planner: back-to-back bays are joined again, the later bay delayed 0.5 s at a time, when the
  verifier finds a later bay's arm closer than the clearance to an arm still at the bay before
  (`PlanRun`, `layout/layout_bays_plan.cc`; bay 1 of G at 9: 2.0 s). Under `takes_early` the
  rail and nut arms plan beside full pallets (`LineTaken`).

## Figures (committed plans, `bazel run //layout:score_layout -- rover_cell_line_g`)

| | at 9 | at 8 | mix (s a module) |
|---|---|---|---|
| Line G (v48) | 136.52 s | 136.37 s | **16.05** |
| Line F (v47) | 157.44 s | 149.85 s | 18.08 |

One bay alone 148.93 s (F 176.03). Steps on the way, one bay of 9 planned:

| Variant | One bay of 9 |
|---|---|
| F's stations with the rail (as G before its overlaps, first plan) | 178.35 s |
| + takes during the index | 161.68 s |
| + place 1's set after place 0's | 160.52 s |
| + module arms waiting by their pallets | 157.21 s |
| + module arms swapped (G) | 148.93 s |
| Swap tried the other way (module_arm_a turning through +Y, over the rail arms) | 182.19 s |

Busy share over the steady interval at 9 (130.97 s, end of bay 1's bay_out to bay 2's):
module_arm_b 75 %, module_arm_a 59 %, rail arms 37 %, nut arms 31-35 % (F: 69 %, 50 %, 32-34 %,
26-28 %). What binds (`plan_layout rover_cell_line_g --margins`, critical section, bay 2):
module_arm_a's loop at place 1, back to wait 3.5 s, take 3.9 s, waiting 3-5 s for module_arm_b
at the adjacent place, swing 5-6 s and the set and rivets 6.27 s, 75 % of the bay's chain. The
rail side (rail take, set, strap bolt) ends a stop 1-3 s earlier.

## Margins

Gates: 0 of 737 (at 8: 720) check rows fail; least clearance 0.0530 m (nut_arm_1's nutrunner
to rail 9's web); work clearance 0.030 m; mass in transit 5,812 kg; torque 0.8700 of 0.88
(module_arm_a A2, at 8 the same). F's thin margins on G:

| F's margin | F | G |
|---|---|---|
| A module arm's held module to a rivet frame's rail | 0.0556 m | 0.0536 m (module_arm_b to rivet_frame_0b) |
| rail_arm_0's held strap to a hold-down beam | 0.0543 m | over 0.0542 m (not among the 20 least); the beam's least is 0.0538 m, module_arm_b's gripper |
| rail_arm_0 to rail_arm_1 | 0.053 m | 0.0531 m (held rail's foot to link 3) |
| KR 10 A3 at its wait pose | 6.0 deg | 16.0 deg |
| Module arm A2 torque | 0.8692 / 0.88 | 0.8700 / 0.88 |
