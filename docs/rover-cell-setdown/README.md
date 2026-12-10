# The set-down along the tube as planned (task 438)

Run 410's fault count found that physics set every module 0.4-0.74 mm off its place along the
tube with every part exactly where the plan has it (lines N and O; line P, v58: 0.56-0.75 mm).
The tube's joint has ±3.65 mm of room along the tube (`bay/rivet.h`), so the arm's error took a
fifth of it. This note gives the cause, the fix and what is left.

## Cause: the pallet's weld, not the arm

The module waiting on its pallet is a free body held by the weld `pallet_hold`
(`layout/layout_model.cc`). That weld had no anchor, so MuJoCo put it at its default: the
world's origin, about 4 m from the module. The weld is stiff in sliding and soft in turning
(`torquescale` 1, solref 5 ms). The 32.4 kg module standing on its edge pivoted about that
far-off point and sank in the first 50 ms of the run's 1 s hold. That was before the plan's
clock started, with the arm at rest. The suction grip binds a module where it lies
(`arm/suction.h`), so the sinking went into the gripper and the carry turned it along the tube.

The arm was not the cause. Before the fix, at the end of each take's approach its tool tip stood
within 0.07 mm of the planner's take point (`layout/layout_check.cc`, `WorkPoints`). At each
release it stood within 0.04 mm of the plan along the tube. The module did not move after the
release: its set-down at release and after 2 s of settling agree to 0.0001 mm.

Each module sank by 0.03666 mm per m² of L², where L is its horizontal distance from the
world's origin. The ratio is the same to four figures on every take, which fits a pivot about
the origin. Pallet 0 (module_arm_a, at -2.004 m) is farther from the origin than pallet 1
(module_arm_b, at -0.86 m), so module_arm_a's modules were off by more (0.67-0.75 mm against
0.56-0.63 mm). The sign follows the arm because each arm's tool faces the other way at its set.

The figures come from `trace.patch`, a temporary instrument: run `run_physics` with
`SBA_SETDOWN_TRACE=<file>`, and add `SBA_OLD_ANCHOR=1` to put the old anchor back. One row a take
comes from `trace_table.py`, with L² and the sinking read from the trace's `HOLD` lines. The
columns are:

- the module's sinking on its pallet, 0.5 s into the hold;
- the module's place in the tool's frame just before the grip, less the plan's (the tool's y,
  which the carry turns to along the tube);
- the tool tip's error along the tube at the last sample before the release (achieved less
  commanded);
- the set-down along the tube after the release and settling, before the fix and after it.

`rover_cell_line_p`, bay 0:

| module | arm | take, set | sank on pallet (mm) | L² (m²) | sank / L² | module off the tool before the grip | tip at release, along | set-down along, before | after |
|---|---|---|---|---|---|---|---|---|---|
| 0 | b | 20, 21 | 0.592 | 16.15 | 0.03666 | +0.5920 | +0.0384 | -0.5569 | -0.0052 |
| 2 | b | 40, 41 | 0.601 | 16.38 | 0.03668 | +0.6658 | +0.0386 | -0.6305 | -0.0696 |
| 1 | a | 46, 47 | 0.712 | 19.42 | 0.03666 | +0.7119 | -0.0366 | +0.6729 | +0.0027 |
| 4 | b | 69, 70 | 0.609 | 16.62 | 0.03664 | +0.6493 | +0.0389 | -0.6138 | -0.0448 |
| 3 | a | 75, 76 | 0.721 | 19.66 | 0.03667 | +0.7857 | -0.0374 | +0.7459 | +0.0673 |
| 6 | b | 98, 99 | 0.618 | 16.86 | 0.03665 | +0.6306 | +0.0394 | -0.5946 | -0.0176 |
| 5 | a | 104, 105 | 0.729 | 19.90 | 0.03664 | +0.7407 | -0.0357 | +0.7026 | +0.0146 |
| 8 | b | 121, 122 | 0.627 | 17.10 | 0.03666 | +0.6269 | +0.0395 | -0.5907 | -0.0051 |
| 7 | a | 127, 128 | 0.738 | 20.14 | 0.03665 | +0.7505 | -0.0372 | +0.7111 | +0.0152 |

`rover_cell_line_p_m8`, bay 0:

| module | arm | take, set | sank on pallet (mm) | L² (m²) | sank / L² | module off the tool before the grip | tip at release, along | set-down along, before | after |
|---|---|---|---|---|---|---|---|---|---|
| 0 | b | 20, 21 | 0.592 | 16.15 | 0.03666 | +0.5920 | +0.0384 | -0.5569 | -0.0052 |
| 2 | b | 40, 41 | 0.601 | 16.38 | 0.03668 | +0.6658 | +0.0386 | -0.6305 | -0.0696 |
| 1 | a | 46, 47 | 0.712 | 19.42 | 0.03666 | +0.7119 | -0.0366 | +0.6729 | +0.0027 |
| 4 | b | 69, 70 | 0.609 | 16.62 | 0.03664 | +0.6493 | +0.0389 | -0.6138 | -0.0448 |
| 3 | a | 75, 76 | 0.721 | 19.66 | 0.03667 | +0.7857 | -0.0374 | +0.7459 | +0.0673 |
| 6 | b | 95, 96 | 0.618 | 16.86 | 0.03665 | +0.6306 | +0.0393 | -0.5947 | -0.0177 |
| 5 | a | 101, 102 | 0.729 | 19.90 | 0.03664 | +0.7407 | -0.0366 | +0.7017 | +0.0146 |
| 7 | a | 116, 117 | 0.738 | 20.14 | 0.03665 | +0.7505 | -0.0376 | +0.7106 | +0.0153 |

What it scales with:

- **Speed and settle time:** neither. The module sank before the plan started, with the arm at
  rest, and the sinking did not change over the carry or the release.
- **Arm pose:** none. The tool reached the take point and the release pose within 0.07 and
  0.04 mm.
- **Payload:** with the module's weight. The weld's turning softness is linear, so the sinking
  goes as m g L². The mass was not varied here.
- **Where the module waits:** with L², as above.

The cause was a fault of the harness, not of a real arm. A real module stands on its edge on
the pallet's deck and does not sink. The KR 210 R2700-2's published pose repeatability is
±0.06 mm (`kr210_repeatability`, `rover_cell/faults/disturbances.csv`), a tenth of the old
error, so the dead end in the spec (an error inherent to an arm of this size) does not apply.

## Fix

`PhysicsRun` anchors every pallet hold (and a pair gripper's second module's) at the module's
own origin (`physics/physics_run.cc`, `Disturb`), with `HoldWhereItIs`, the call the fault
count already made for a turned module. The module now sinks 0.002 mm.

- Line P's records (`rover_cell/physics/rover_cell_line_p.json`, `_m8.json`) were run again.
  The worst set-down along the tube is now 0.0696 mm on both types, against 0.7459 before.
  There are no clips; the worst motor stays 0.9591 (module_arm_b j2 at take 0). The counted
  seconds are unchanged (133.778521 and 126.427525 s), and so is the plan, with its 16.034 s a
  module.
- What is left is the planner's own take and set poses. Its IK closes to 0.1 mm
  (`arm/ik.h`), and at module 2's take the tool stands 0.065 mm high, which the carry turns
  into -0.0696 mm along the tube.
- The reference layout's records (`rover_cell/physics/rover_cell_v17_legs.json`, `_m8.json`)
  were run again too. `physics:physics_run_test` reruns one of its takes, and its set-down fell
  from 0.564 mm to 0.071 mm.
- Every other committed record (lines F to O and the older cells) still has the sinking in its
  set-downs. None of them is chosen, and no test runs them again.

Tests: `physics:set_down_test` runs one take of each module arm of the chosen version in physics
and holds each within 0.15 mm along the tube. `rover_cell:chosen_physics_test` holds every take
of both types' records to the same bound.

## The count on line P after the fix

All the runs below are on line P (v58), the chosen line, with seed 1 and the slots set by
`--slots 7.1x13.5`. Task 419 (wind, wet suction, a bowed tube) landed while this ran. The
first three rows are on the tables before it; the last two are on the merged tables, with this
fix.

| run | modules | faults per 1,000 | joint along: largest / ±3.65 | joint across: largest / ±1.95 |
|---|---|---|---|---|
| `--zero`, as planned (`count_zero.txt`, merged tree) | 17 | 0 | 0.0814 mm, 0.022 | 0.0516 mm, 0.026 |
| before 419, 1x, `--sensitivity` over every row (`count_sensitivity_before_419.txt`) | 153 | 0 | 1.8525 mm, 0.508 | 0.5451 mm, 0.280 |
| before 419, 2x, every row `--scale ROW=2` (`count_twice_before_419.json`) | 153 | 176.5 | 3.6815 mm, 1.009 | 1.0546 mm, 0.541 |
| merged, 1x, `--sensitivity-rows` over the 42 outcome rows, `--write` (`count_one.txt`, `rover_cell/faults/rover_cell_line_p.json`) | 153 | 320.3 | 2.0143 mm, 0.552 | 0.5451 mm, 0.280 |
| merged, 2x every row but `wind_gust`, `wind_direction`, `glass_wet` and `cup_friction_wet`, which stay at 1x (`count_twice.json`) | 153 | 496.7 | 4.0019 mm, 1.096 | 1.0537 mm, 0.540 |

On the merged tables:

- The 49 faults at 1x are all `grip_slip` from `glass_wet`, the same 49 that task 419 counted
  without this fix.
- The sensitivity over the outcome rows gives `glass_wet` 7, 49 and 71 faults at 0, 1x and 2x
  of its spread, and `tube_hole_across` 0, 0 and 21 `rail_tab_unseated`.
- The rows that enter physics were not run again at half and twice their spread: six reruns of
  about 35 minutes each did not fit the run.
- Doubling the wind as well blows modules off the tool, 14 m away, which says nothing about
  the joint; that count is not kept.

The terms of the largest closure along the tube, in mm. In every count it is the same joint:
the 8-module bay's module 6 on rail 6, in bay 15.

| term | before 419, 1x | before 419, 2x | merged, 1x | merged, 2x |
|---|---|---|---|---|
| hole rows (`module_hole_rows`, `module_hole_edge`) | +0.7694 | +1.5390 | +0.7694 | +1.5390 |
| set-down in physics under the drawn look tilts (and the wind, merged), less the as-planned part | +0.8124 | +1.5942 | +0.8166 | +1.6022 |
| set-down as planned (this task's figure) | −0.0177 | −0.0177 | −0.0177 | −0.0177 |
| module's look residual (the `kr210_*` rows) | +0.0959 | +0.1916 | +0.0959 | +0.1916 |
| rail's place, less (physics, the `rail_*` look rows, `rail_slot`) | +0.1417 | +0.2714 | +0.1417 | +0.2714 |
| yaw at the hole (the module's and the rail's) | +0.0508 | +0.1030 | −0.0515 | −0.1044 |
| `tube_bow` (419) | — | — | +0.2599 | +0.5198 |
| tube holes along (`tube_hole_along`): it bounds only the rail's tab in its hole and does not enter the joint | 0 | 0 | 0 | 0 |
| sum | 1.8525 | 3.6815 | 2.0143 | 4.0019 |

What the counts show:

- The as-planned error is gone, but the set-down term is still the joint's largest after the
  hole rows. In the disturbed runs, physics sets the module about 0.8 mm off along the tube at
  1x and 1.6 mm at 2x, linear in the looks' tilt spread (`look_tilt_take`, `look_tilt_set`). The
  as-planned part of that is 0.02 mm.
- Across the tube the capture is derived from the slots: (7.1 − 6.6) / 2 for the rail's slot
  plus (10 − 6.6) / 2 for the module's 10 x 7 slot, 1.95 mm in all (`bay/rivet.h`).
- The across figure rests on three assumptions. The rail's slot is taken to lie on the rail's
  centre line. The module's yaw is applied at its hole row, ±548 mm along the tube. The rail's
  turn round the tube is left out: parts.md has a hole off by c moving the rail's pins 2c
  across.
