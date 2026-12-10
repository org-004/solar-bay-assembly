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
