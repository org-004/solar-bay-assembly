# Rails taken as they lie, by two arms that move alike

A candidate, not a registered version: `rover_cell_line_k_seat_rails` and its twin of 8, line K's
cell with its fasteners at the seat (`docs/rover-cell-fasten-at-seat/`) and two changes at the
rail station. Planned and verified over three bays back to back; not run in physics.

## What was wrong

The owner, watching the rails close-up of the top README (2026-12-09): the two rail arms pick up
rails that face different ways, take very different paths to set them, and the inner arm goes
part of the way back and then chooses another route.

All three are in the committed plans, not in the drawing (the figures are
`rover_cell_line_k_seat`'s; line I's and line O's plans have the same rail station and the same
poses):

| | rail_arm_0 | rail_arm_1 |
|---|---|---|
| jaws against the rail's long side at the take | **65.7°** | **8.3°** |
| pose at the take (A1 .. A6, degrees) | −8, −124, −68, 180, 79, −74: reaching back over its base | −172, −78, 117, 0, 51, 0: a dip from its wait pose |
| wait to take / take to set / back to wait, s | 1.69 / 1.79 / 2.24 to 2.47 | 0.83 / 1.57 / 1.54 |
| moves back to wait found only by a search (of 15, three bays) | 15, each 86,000 to 107,000 queries and 4 waypoints | 0 |
| motion over three bays of 9, s | 87.3 | 59.1 |

- **The rails face different ways** because the checker held a take to the pick point and the
  tool's axis only, "any spin" (`layout/layout_check.h`). The planner closed the jaws at whatever
  angle its pose had, the rail is drawn along the jaws, and at the set the jaws are along the rail
  on the tube: between the two the rail has turned in the gripper, which nothing does.
- **The paths differ** because both arms were given one wait pose (A1 −175°). The lanes mirror
  each other, each 0.156 m outside its arm. rail_arm_1's lane is 3° of A1 from that pose.
  rail_arm_0's is 13° the other way, past the end of A1's travel (±185°), so the pose found for it
  is the one reaching backwards over its own base.
- **The route back** is rail_arm_0 returning from the tube to a wait pose on the far side of that
  reach: no straight line is free, and each time a search found a dog-leg.

## What changes

`python3 -I docs/rover-cell-rail-take/make_rail_take.py` writes the layout from
`rover_cell_line_k_seat`; `python3 -I rover_cell/bay_count/make_m8.py rover_cell_line_k_seat_rails`
its twin of 8.

1. **A stock's `pick_x`** (`layout/layout_parts.h`, new): the part's long side as it lies in the
   stock. With it the take holds the tool's x along it, either sign, as the set does. Without it
   nothing changes: every layout on main is read as before. The rails' stock gets `[1, 0, 0]`.
2. **Each rail arm waits over its own lane**, elbow over its base, the tool 0.32 m above the
   take's approach (−8.3, −118, −55, 180, 97, −8.3 for rail_arm_0; rail_arm_1's is its mirror).
   Both take below their wait pose and carry the rail over their own base to the tube.

## Figures (three bays back to back, planned and verified; `bazel run //layout:score_layout -- rover_cell_line_k_seat_rails`)

| | rails as they lie | `rover_cell_line_k_seat` |
|---|---|---|
| jaws against the rail at the take, both arms | **0.0°** | 65.7° and 8.3° |
| wait to take / take to set / back to wait, s, each arm | 0.65 / 1.79 / 1.61 | see above |
| rail arm moves found by a search (of 90) | **0** | 15 |
| the two arms' moves mirror each other | every one, within 0.0001° and 0.001 s | no |
| each rail arm's motion over three bays of 9, s | 60.7 and 60.7 | 87.3 and 59.1 |
| mix, s a module | **13.71** | 13.74 |
| at 9 / at 8 (cycle_s) | 121.40 / 111.59 s | 121.57 / 112.01 s |
| one bay alone at 9 / 8 | 129.19 / 123.39 s | 130.19 / 124.39 s |

Gates at 9: 0 of 951 check rows fail; least clearance 0.0531 m; work clearance 0.0189 m; arm to
arm 0.0553 m (0.0534); torque 0.87 of 0.88; the mass rows are line K's. At 8: least clearance
0.0530 m, arm to arm 0.0533 m.

`//layout:verify_rail_take_test` holds it: the plan verifies, each rail arm's 45 moves are straight
lines found without a search and mirror the other's, and `rover_cell_line_k_seat`'s own plan is
found at both arms' takes when its layout is read with `pick_x`.
`//layout:layout_line_i_test` holds the field's definition.

## Tried first: rail_arm_0 swinging round its other side

`make_rail_take.py --side` gives rail_arm_0 rail_arm_1's wait pose mirrored (A1 +175°), so that it
turns away from rail_arm_1 as rail_arm_1 turns away from it. Every check row passes and both takes
are 0.83 s, but the plan of three bays does not verify: setting the next bay's first rail,
rail_arm_0 carries it through the last module of the bay before, which is still at the module
station (44 samples from 122.09 s, the worst 0.217 m inside). The planner did not keep the move clear of that
module; the verifier found it. rail_arm_0's −Y side is the module station's, so the
side swing is not open to it; rail_arm_1's +Y side is free.

## Open

- **Height.** At the top of the carry the tool's point is 3.28 m above the ground (forward
  kinematics of the plan's joint values at mid-move); the arm passes through full stretch
  upward, so this is what a carry over the base takes. `rover_cell_line_k_seat`'s rail_arm_0
  already went there. The canopy of task 423 asks for the arms under 3.40 m: neither the old
  rail_arm_0 nor these two arms have been planned under it.
- Not done: the run in physics, the mixed runs, registering it as a version, the grip itself
  (the jaws are a box; how far off the rail's axis a real gripper may close is not modelled).
- Why the planner passed a move through the bay before's module (above) was not looked into;
  the verifier covers it.

## Close-ups

The stop of rails 4 and 5 in bay 0, from 33.0 to 53.0 s of each plan, played at real time (not
physics), the top README's camera.

Before (`rover_cell_line_k_seat`):

![Before](rails_before.gif)

After (`rover_cell_line_k_seat_rails`):

![After](rails.gif)

```
tools/video/play_gif.sh rover_cell_line_k_seat_rails docs/rover-cell-rail-take/rails.gif 960x600 1 33.0 53.0 64 \
    --lookat 0.2,1.43,1.95 --distance 2.8 --azimuth 160 --elevation -12
```

1,578,340 and 1,865,592 bytes.
