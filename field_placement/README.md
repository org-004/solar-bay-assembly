# field_placement/

Tube placement in the field, its own directory: a Bazel package of its own
(`field_placement/BUILD.bazel`, ADR 0026). The program's new code goes here, with its
tests beside it as `*_test.cc`, so that its engineers land without touching the files
of the other programs.

## What belongs here

- The libraries, programs and tests that place tubes in the field with the rover: its
  stations along a row, its times, its margins, and their `BUILD.bazel` targets.
- Not: the parts and the arm's stack, which stay in `src/` and are used from here.
  Not: a figure the other programs also use, the rover's envelope first of all; that is
  in `interfaces/` and changes by a task that states its effect on each program (C15,
  `interfaces/README.md`).

## What it may use

`//interfaces` and the groups of `src/` that `tools/architecture/deps.json` allows the
group `field_placement`: `base`, `planning`, `hardware`, `layout`, `arm`. Never
`rover_cell/` or `layout_gen/`, and nothing of `src/` uses this directory.
`tools/architecture/ci.sh` fails on a wrong include or Bazel dep; Bazel's visibility
refuses a dep on this package from any other.

## What is here

| File | What |
|---|---|
| `field_placement/row_travel.h` | The time to drive a row's stations, each leg a rest-to-rest trapezoid of `core/profile.h`. |
| `field_placement/row_travel_test.cc` | Its test. |
| `field_placement/joint_model.h` | The tube joint (neck, lead-in, shoulder, plain end's bore) as rings of MuJoCo boxes (run 104); run 127: the lead-in's wide end stands 0.05 mm proud, so that the bore's mouth no longer catches on the straight boxes' end faces. |
| `field_placement/joint_capture.h` | R1 of run 104: the joint alone, the lateral offset at which an insertion succeeds, and its penetration. |
| `field_placement/placement_model.h` | The placement scene: run 105's straddle portal (`interfaces/rover_envelope_105_portal.json`, superseded by run 145; rebuilt on the rover beneath the modules by task 146) (2,500 kg, wheels 11.2 m apart, run 108) on tyre springs with its carriage axes, a flexible finished bay whose tubes are axial chains at 0.05 ms (run 117; run 108's lumped springs with `--lumped`), the placed bay on its saddle, two piles' saddles at sampled errors, the sensors. |
| `field_placement/latch_model.h` | Run 119: run 112's spring latch as a force element between the plain end and the neck: the lead-in's cam, the ride along the neck, the snap into the neck's bottom hole, the hold within its play (and the cam-out where only its chamfer bears). |
| `field_placement/placement_math.h` | Rotation helpers the model and the controller share. |
| `field_placement/placement_control.h` | The controller, phases P1 to P9 (run 119: P8 waits for the latch's pin to be seen at its stop), from sensor data only (P3); run 108's force-controlled insertion (P6) and its gentler lowering (P7); run 117's per-axis shapers (P3), the portal's pitch cancelled on Y to the shoulder's touch (P6) and the turn shaped for the overhangs only (P7); run 127: P2 ends 3 mm short of the neck's tip, the lead-in crossed at 60 mm/s, a 0.2 s settle window. |
| `field_placement/placement_run.h` | The harness and scorer: the sensor model (noise, latency), the gates, seconds per phase, residual vibration, forces and strokes per cradle axis and the net axial joint force with the phase of each peak, the draws, the modes; run 127: the lead-in's peak, an axial-normal contact ("catch") and the rim's clearance to the tip before P6. |
| `field_placement/placement_sweep.cc` | The figures: `--r1`, `--modes`, `--baseline`, `--draw K`, `--sweep N`, `--seat-scan` (see its opening comment). |
| `field_placement/placement_test.cc` | R1's capture, R2's modes and R4's baseline placement within its limits as tests. |

`bazel test --config=opt --config=agent //field_placement/...`

`bazel run --config=opt //field_placement:placement_sweep -- --sweep 200` (about 12 s of one core per draw on the axial chain, about 1 s with `--lumped`; four threads by default)

`docs/img/bay_placement.gif`: the baseline in a side view (`tools/plots/README.md` has the commands).
