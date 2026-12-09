# Fasteners at the seat: the tool is there before the part, and fastens it as it lands

The owner's direction (2026-12-08): tools may approach while a part is in transit and not yet
seated, and an arm does not wait for another to finish before it starts. The rivet nose and the
rail clamp are to be designed to guide the part down, so that it is fastened as soon as it seats.

What prompted it: in line K's close-up (`docs/rover-cell-line-k/module.gif`) the first module of a
stop lands at 53.19 s and its two rivet arms stay parked until 56.19 s. They were waiting for their
own module's set to end its 3.0 s of work, then took 1.10 s to reach the hole (move 0.79 s,
approach 0.31 s): the first tack rivet started 4.10 s after the module landed. The nut arms waited
the same way for a rail's set before going to its strap.

**Where it stands against the direction of 2026-12-09.** Line K is superseded, and the lines
after it with one arm and a two-module gripper (L to N) cannot be chosen: each module pallet has
its own arm again, and task 409 builds that line on K's module station with M's battery rivet
arms. So K is the right cell to measure this lever on, and the candidate below is a measure of
the lever, not a line to choose. `line.rivet_move_early` (task 368, line M) is the smaller form
of it: the rivet arm's move runs during the set, its approach and its rivet still after the
set's end. A line may carry both fields; with `fasten_at_seat` the other has nothing left to do.
Task 402 found that on a one-arm-a-pallet line the module arm binds every stop and its hold for
the tack rivets is on the critical path second for second; here that hold is 0.

Not looked at for 409's line: the twin battery head against the module coming down (the pairs
below were read on K's rivet tool), and the head's reload from its bowl presenter, which line M
does while the arm waits at its wait pose; an arm that leaves early for the hole has less of
that wait. And the measure is now faults: physics does not fasten or sense, so whether a nose
that the module comes down onto seats it more surely, or is one more thing to hit, is not shown.

## The rule (`line.fasten_at_seat`, `layout/layout_seat.h`)

An optional field of a line. With it, for a strap bolt (its rail's set) and a rivet (its module's
set):

- **Order.** The fastening's move and approach may start when its part's set step starts. The arm
  then waits at its work pose: the rivet nose in the rail's hat, the socket at the strap's bolt.
  Its work starts when the part is seated, the start of the set's work, so the set's work and the
  fastening run together. The verifier holds the fastening's work to the seat; when the arm sets
  out is the planner's choice.
- **Clearance.** While the part is on its set's approach leg or at its set's work, still held by
  the arm that sets it, the fastener's tool holds against that part exactly the pairs it holds
  against it once it is set: the tool's last box (the nose, the socket) is near it by design and
  may not go into it, and the rest of the tool is in the working zone with it, 15 mm
  (`margins.work_clearance_m`). Every other pair of the two arms stays at 50 mm: the fastener's
  links against the part, and anything of one arm against the other's links, carriage and tool.
  Outside that window (the part in its free-air move, the fastener on its way) nothing changes.
- Without the field every plan is as before: the committed plans of the registered versions replay
  and verify unchanged.

Not modelled, and what the rule now asks of the hardware: a rivet nose with a lead-in that the
module's hole comes down onto, and a strap that closes round the tube with the nutrunner already
at its bolt (the strap is not drawn closing on any line; a rail against the tube is not measured
at its set). The set's 3.0 s, the rivet's 3.0 s and the bolt's 6.0 s are still ours.

## The layout

`python3 -I docs/rover-cell-fasten-at-seat/make_seat.py` writes
`rover_cell/layouts/rover_cell_line_k_seat.json` from line K (v52): the same cell to the last
pose, with the field set. `python3 -I rover_cell/bay_count/make_m8.py rover_cell_line_k_seat`
writes its twin of 8. It is a candidate, not a registered version.

## Figures (three bays back to back, planned and verified; `bazel run //layout:score_layout -- rover_cell_line_k_seat`)

| | at the seat | line K (v52) |
|---|---|---|
| mix, s a module | **13.74** | 15.58 |
| at 9 / at 8 (cycle_s) | 121.57 / 112.01 s | 136.16 / 128.71 s |
| the bound over the mix, s a module | 9.52 | 9.64 |
| one bay alone at 9 / 8 | 130.19 / 124.39 s | 146.95 / 143.66 s |
| module arm's hold after its set | 0.00 s | 4.10 s |
| rail arm's hold after its set (mean) | 3.04 s | 7.71 s |
| a tack rivet starts after its module seats | 0.00 s | 4.09 s |
| a strap bolt starts after its rail seats (median / most, at 9) | 0.00 / 0.49 s | 4.72 / 4.87 s |
| the stops of bay 2 at 9, s (two of rails, four with modules) | 14.47, 13.14, 22.43, 19.98, 20.24, 20.42 | 16.57, 17.23, 25.04, 21.83, 22.34, 22.52 |

Gates at 9: 0 of 951 check rows fail; least clearance 0.0531 m; work clearance 0.0189 m (a rivet
nose to a module flange); arm to arm 0.0534 m; torque 0.8700 of 0.88; all as line K's, since no
pose changed. The 8-module plan: least clearance 0.0530 m, arm to arm 0.0534 m.

The mass is line K's, the cell being the same: its 106 rows of `rover_cell/mass/rows.csv` now name
this layout too (platform a 6842.1 kg, b 6359.6 kg). The bound files are
`rover_cell/bound/rover_cell_line_k_seat{,_m8}.json`: with the field a module's set no longer
carries a rivet's 3.0 s after it (`rover_cell/bound/line_terms.py`).

Checked on main 88e1150, one rebase before it landed (the rebase overlapped only in the mass rows; the tests were run again on the landed tree): line K replanned with the changed planner is its
committed plan byte for byte (sha256 c70833d41047), and the candidate's two plans and cards come
out the same as before the move to that commit; `tools/check.sh` passes its 88 tests, the weekly
replay of every committed plan, the lint, the links and the pages. `//layout:layout_seat_test` holds the rule's
definitions and `//layout:verify_seat_test` the plan: it verifies with the field, and read without
it the verifier finds the wait at the work pose, the work before the set's end and the tool near
the held part.

Not done: the run in physics (physics_share 0 on this card), the mixed runs, and registering it
as a version. The checker has no row for the waiting tool against the part coming down; the
verifier measures it along the plan.

## Close-up

[`module.gif`](module.gif): the stop of line K's close-up (bay 0, stop 3, module 2), the plan
played at real time, not physics. The two rivet arms are at their holes at 40.77 s, the module
lands on them at 43.84 s, and the set and both tack rivets end together at 46.84 s.

```
GIF_FPS=30 tools/video/play_gif.sh rover_cell_line_k_seat docs/rover-cell-fasten-at-seat/module.gif 1920x1200 1 36.8 56.0 64 \
    --lookat 0.0,-0.86,1.6 --distance 4.0 --azimuth 215 --elevation 2
```

5,268,494 bytes.

## What binds a module stop now: 50 mm between two arms

The steady stop (bay 2 at 9, stop 4: 293.40-313.38 s, 19.98 s; K 21.83 s). The waits for another
arm to pass, each the 50 mm that holds between any two arms and what they hold:

| Arm | Waits | For |
|---|---|---|
| module_arm_a (place 1), module in hand | 1.50 s | its module 50 mm from the module module_arm_b is setting beside it (the bay's gap is 10 mm) |
| rivet_arm_0a / 0b, before their finish rivets | 2.25 s | the rivet nose 50 mm from the module module_arm_a is setting at place 1, next to the shared rail |
| rivet_arm_1a / 1b, before their finish rivets | 3.25 s | place 0's rivet arm at its finish rivet 48 mm away on the shared rail (link 5 to link 5) |
| module_arm_b, before going back | 3.25 s | nut_arm_0 (gripper plate to its wrist) |

The first three are on the chain that ends the stop: place 1's finish rivets end at 313.14 s and
the index starts at 313.38 s. The second is new here (on K the finish rivets came after place 1's
set had ended) and the third grew from 1.00 s because of it.
