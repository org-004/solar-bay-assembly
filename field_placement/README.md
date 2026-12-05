# field_placement/

Tube placement in the field, its own directory: a Bazel package of its own
(`field_placement/BUILD.bazel`). The program's new code goes here, with its
tests beside it as `*_test.cc`, so that its engineers land without touching the files
of the other programs.

## What belongs here

- The libraries, programs and tests that place tubes in the field with the rover: its
  stations along a row, its times, its margins, and their `BUILD.bazel` targets.
- Not: the parts and the arm's stack, which stay in the shared packages (`bay/`, `arm/`) and are used from here.
  Not: a figure the other programs also use, the rover's envelope first of all; that is
  in `interfaces/` and changes by a task that states its effect on each program (C15,
  `interfaces/README.md`).

## What it may use

`//interfaces` and the shared packages (`core/`, `arm/`, `bay/`, `layout/`, `physics/`). Never `rover_cell/` or `layout_gen/`, and
nothing in the shared packages uses this directory: Bazel's visibility refuses a dep on this package
from any other.

## What is here

| File | What |
|---|---|
| `field_placement/row_travel.h` | The time to drive a row's stations, each leg a rest-to-rest trapezoid of `core/profile.h`. |
| `field_placement/row_travel_test.cc` | Its test. |
| `field_placement/joint_model.h` | The tube joint (neck, lead-in, shoulder, plain end's bore) as rings of MuJoCo boxes (run 104); run 127: the lead-in's wide end stands 0.05 mm proud, so that the bore's mouth no longer catches on the straight boxes' end faces. |
| `field_placement/joint_capture.h` | R1 of run 104: the joint alone, the lateral offset at which an insertion succeeds, and its penetration. |
| `field_placement/rover_machine.h` | Task 146: the rover beneath the modules, every figure `interfaces/rover_envelope.json` sets read through `interfaces/rover_envelope.h`, and the ones the envelope leaves open (masts, tyres, clamp) with their sources. |
| `field_placement/placement_model.h` | The placement scene (task 146): the envelope's rover on four tyres (150 / 300 / 500 kN/m, run 128) at the hand-over pose of run 161's entry, its drive, its masts' compliance and its cradles' axes; a flexible finished bay whose tubes are axial chains at 0.05 ms (run 117; run 108's lumped springs with `--lumped`), the placed bay on its saddle, two piles' saddles at sampled errors, the sensors. Run 105's straddle portal (runs 104-127) is gone from the scene. |
| `field_placement/bay_figures.h` | Task 181: the bay placed, the 9-module bay at hold_3/hold_7 (the default) or the 8-module bay at hold_2/hold_6 (its CoG 0.572 m off the masts' midpoint), its length, mass, holds and overhangs; `placement_sweep --bay 8`. |
| `field_placement/latch_model.h` | Run 119: run 112's spring latch as a force element between the plain end and the neck: the lead-in's cam, the ride along the neck, the snap into the neck's bottom hole, the hold within its play (and the cam-out where only its chamfer bears). |
| `field_placement/placement_math.h` | Rotation helpers the model and the controller share. |
| `field_placement/placement_control.h` | The controller, phases P1 to P9 (run 119: P8 waits for the latch's pin to be seen at its stop), from sensor data only (P3); run 108's force-controlled insertion (P6) and its gentler lowering (P7); run 117's per-axis shapers (P3), the portal's pitch cancelled on Y to the shoulder's touch (P6) and the turn shaped for the overhangs only (P7); run 127: P2 ends 3 mm short of the neck's tip, the lead-in crossed at 60 mm/s, a 0.2 s settle window; task 178: the surge damper on the drive, the seat by the camera's rim gap, P4/P5 on the settle window's mean. |
| `field_placement/placement_run.h` | The harness and scorer: the sensor model (noise, latency), the gates, seconds per phase, residual vibration, forces and strokes per cradle axis and the net axial joint force with the phase of each peak, the draws, the modes; run 127: the lead-in's peak, an axial-normal contact ("catch") and the rim's clearance to the tip before P6. |
| `field_placement/placement_sweep.cc` | The figures: `--r1`, `--modes`, `--baseline`, `--draw K`, `--sweep N`, `--seat-scan` (see its opening comment). |
| `field_placement/placement_test.cc` | R1's capture, R2's modes and R4's baseline placement within its limits as tests. |

`bazel test --config=opt --config=agent //field_placement/...`

`bazel run --config=opt //field_placement:placement_sweep -- --sweep 200 [--tyre-k 150|300|500]` (task 146: about 26 s of one core per draw on the axial chain, about 2 s with `--lumped`; four threads by default)

`docs/img/bay_placement_rover.gif`: task 146's baseline on the rover at 300 kN/m in a side view (`placement_sweep --baseline --frames F`, then `python3 tools/plots/placement_gif.py F docs/img/bay_placement_rover.gif`; needs python3-matplotlib). `docs/img/bay_placement.gif`: run 127's on the straddle portal (superseded).
