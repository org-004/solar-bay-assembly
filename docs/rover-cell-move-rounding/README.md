# Moves that do not halt at their corners

A candidate (registered as v57, not chosen, so that the landing page's films are of it):
`rover_cell_line_k_seat_rails_round` and its twin of 8, the
cell of `docs/rover-cell-rail-take/` with one field added, `move_rounding`. Nothing of the cell
changes, only how its moves are timed through their corners. Planned and verified over three bays
back to back; not run in physics.

## What was wrong

The owner, watching the modules close-up of the top README at real time (2026-12-09): the arm
halts several times on its way to the place where a smooth move would do.

It is in the committed plans. A move is the polyline of waypoints its search found, each edge
tested free. `Trajectory::Plan` (`arm/path_timing.h`) may round a corner only within the plan's
`max_deviation`, 0.002 rad, small enough that the rounded path needs no test of its own. A blend
that small is crossed so slowly that stopping at a sharp corner is quicker, so the corner is a
stop: the path speed is exactly 0 there. Over three bays of 9 (`rover_cell_line_k_seat_rails`):

| | module_arm_a | module_arm_b |
|---|---|---|
| carries of a module | 12 | 15 |
| waypoints of a carry | 6 to 7 | 4 to 8 |
| stops inside a carry, on average | 3.8 | 1.9 |
| seconds a carry, settle included | 4.77 | 3.65 |

The module arms stand still inside their moves 153 times, 73 of them holding a module (2.7 a
module); the nut arms 24 times. Line O's one module arm does the same (127 and 87).

## Why the plan's one figure cannot simply be raised

Tried first: `max_deviation` 0.02, 0.05 and 0.15 rad for every move. No plan results; each ends
"the schedule is blocked". The cause, found with a print in the scheduler: module_arm_b's first
move back to its wait pose, rounded, passes its gripper plate 0.0523 m from nut_arm_0's link 4
where nut_arm_0 waits, and moves are planned 0.053 m clear. The move was found against the arms
at their wait poses, so no time exists at which it may run, and the schedule gives way for ever.
A rounded path leaves the polyline that was tested; it has to be tested itself.

## What changes

`python3 -I docs/rover-cell-move-rounding/make_round.py` writes the layout from
`rover_cell_line_k_seat_rails`; `python3 -I rover_cell/bay_count/make_m8.py
rover_cell_line_k_seat_rails_round` its twin of 8.

**A layout's `move_rounding`** (`layout/layout.h`, new; `layout/layout_rounding.h`): the most, in
radians of joint space, that a move's corners may be rounded off its waypoints. Each move then
takes a rounding of its own, written in the plan (`rounding` of the segment):

1. Of the cap, half of it, a quarter ... down to 0.0047 rad, each with the path as it is and
   with every corner first moved out of its turn by the same amount. (A shortened path turns
   where it meets what it goes round, which is then inside the turn, where a blend cuts; moved
   out by the blend's reach, the rounded path passes where the corner was.)
2. The quickest candidate whose rounded path is free is kept, if it is quicker than the move
   was: every straight piece and every blend is tested in the move's own world, by the test and
   at the spacing its edges were (R16, 0.010 m of weighted motion between points, 0.053 m clear).
3. With `path_tries`, the quickest of the tries is chosen after each has its rounding, not before.
4. The motors' torque is held on the rounded path as on any other (`move_time_optimal`).

The verifier tests the rounded path again from the plan file, and refuses a rounding the layout
does not allow. Without the field nothing changes: every plan on main is read and timed as before.

The cap here is 0.3 rad. 0.5, the most a layout may ask, gains nothing on this cell (13 stops
against 12, 114.50 s against 114.14 s).

## Figures (three bays back to back, planned and verified; `bazel run //layout:score_layout -- rover_cell_line_k_seat_rails_round`)

| | moves rounded | `rover_cell_line_k_seat_rails` |
|---|---|---|
| stops inside moves, 9 modules: all / holding a module | **12 / 5** | 177 / 73 |
| the same at 8 | 12 / 5 | 157 / 72 |
| seconds a carry, module_arm_a / module_arm_b, at 9 | **3.28 / 2.61** | 4.77 / 3.65 |
| the same at 8 | 3.32 / 2.87 | 4.71 / 4.12 |
| mix, s a module | **12.91** | 13.71 |
| at 9 / at 8 (cycle_s) | 114.14 / 105.34 s | 121.40 / 111.59 s |
| one bay alone at 9 / 8 | 121.20 / 114.95 s | 129.19 / 123.39 s |

`python3 -I docs/rover-cell-move-rounding/stops.py rover_cell/plans/<name>.json` counts the stops.

Gates at 9: 0 check rows fail; least clearance 0.0530 m; work clearance 0.0189 m; arm to arm
0.0541 m; torque 0.87 of 0.88; the mass rows are line K's. At 8: least clearance 0.0530 m, arm to
arm 0.0549 m, torque 0.87.

How the three parts of the choice add up, at 9 (trial plans, not kept): the path as it is,
rounded, 60 stops and 116.57 s; with corners moved out, 30 and 114.71 s; with the tries judged
rounded, 12 and 114.14 s.

`//layout:layout_rounding_test` holds the choice and the test in a world of one ball, the
layout's field and the plan file's. `//layout:verify_move_rounding_test` holds the candidate: its
plan verifies from its file, its 27 carries stop at most 5 times against the base's 73, and the
same plan is refused against the layout without the field.

## What still halts

- **Five carries of module_arm_a keep one stop each**, at turns of 60° to 102°: there no rounding
  that is free is quicker than the stop. A path searched for its rounded time, not shortened and
  then rounded, is what would take them out; not tried.
- **The ends of a carry.** The arm is at rest where the lift off the pallet ends and the carry
  begins, and again where the carry ends, for the 0.3 s settle, before the approach to the place.
  Those are the plan's legs and its `settle_s`, unchanged here: two rests a module, one of them
  0.3 s long.
- Not done: the run in physics (a controller following the rounded path with a module held),
  the mixed runs. It is registered as a candidate only (v57): the landing page's cell and module
  films are recorded from it (`VERSION=v57 tools/video/landing_films.sh`), and the page's
  figures stay the chosen version's.

## Close-ups

Modules 5 and 6 of bay 0 carried to their places, 9.5 s of each plan at real time (not physics),
25 frames a second.

Before (`rover_cell_line_k_seat_rails`, 83.0 to 92.5 s):

![Before](carry_before.gif)

After (`rover_cell_line_k_seat_rails_round`, 79.0 to 88.5 s):

![After](carry.gif)

```
GIF_FPS=25 tools/video/play_gif.sh rover_cell_line_k_seat_rails_round docs/rover-cell-move-rounding/carry.gif \
    960x600 1 79.0 88.5 64 --lookat 0.0,-0.86,1.6 --distance 4.0 --azimuth 215 --elevation 2
```

2,064,617 and 2,396,074 bytes.
