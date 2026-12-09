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

`//interfaces` and the shared packages (`core/`, `arm/`, `bay/`, `layout/`, `physics/`). Never `rover_cell/`, and
nothing in the shared packages uses this directory: Bazel's visibility refuses a dep on this package
from any other.

## What is here

| File | What |
|---|---|
| `field_placement/row_travel.h` | The time to drive a row's stations, each leg a rest-to-rest trapezoid of `core/profile.h`. |
| `field_placement/row_travel_test.cc` | Its test. |
| `field_placement/joint_model.h` | The tube joint (neck, lead-in, shoulder, plain end's bore) as rings of MuJoCo boxes (run 104); run 127: the lead-in's wide end stands 0.05 mm proud, so that the bore's mouth no longer catches on the straight boxes' end faces. |
| `field_placement/joint_capture.h` | R1 of run 104: the joint alone, the lateral offset at which an insertion succeeds, and its penetration. |
| `field_placement/rover_machine.h` | Task 146: the rover beneath the modules, every figure `interfaces/rover_envelope.json` sets read through `interfaces/rover_envelope.h`, and the ones the envelope leaves open (masts, tyres, clamp) with their sources; task 184: run 179's faster masts (0.40 m/s, 2 m/s^2) and P7's braking with them; task 217: they are the default (the envelope's `mast_speed`/`mast_accel`), P7's turn brakes at 1.0 m/s^2 and aims 3 mm below the sensed seat (`kLowerAccel`, `kLowerOvershoot`); run 158's 0.20 m/s, 1 m/s^2 behind `placement_sweep --slow-masts`. |
| `field_placement/placement_model.h` | The placement scene (task 146): the envelope's rover on four tyres (150 / 300 / 500 kN/m, run 128) at the hand-over pose of run 161's entry, its drive, its masts' compliance and its cradles' axes; a flexible finished bay whose tubes are axial chains at 0.05 ms (run 117; run 108's lumped springs with `--lumped`), the placed bay on its saddle, two piles' saddles at sampled errors, the sensors. Run 105's straddle portal (runs 104-127) is gone from the scene. |
| `field_placement/bay_figures.h` | Task 181: the bay placed, the 9-module bay at hold_3/hold_7 (the default) or the 8-module bay at hold_2/hold_6 (its CoG 0.572 m off the masts' midpoint), its length, mass, holds and overhangs; `placement_sweep --bay 8`. |
| `field_placement/latch_model.h` | Run 119: run 112's spring latch as a force element between the plain end and the neck: the lead-in's cam, the ride along the neck, the snap into the neck's bottom hole, the hold within its play (and the cam-out where only its chamfer bears). |
| `field_placement/placement_math.h` | Rotation helpers the model and the controller share. |
| `field_placement/placement_control.h` | The controller, phases P1 to P9 (run 119: P8 waits for the latch's pin to be seen at its stop), from sensor data only (P3); run 108's force-controlled insertion (P6) and its gentler lowering (P7); run 117's per-axis shapers (P3), the portal's pitch cancelled on Y to the shoulder's touch (P6) and the turn shaped for the overhangs only (P7); run 127: P2 ends 3 mm short of the neck's tip, the lead-in crossed at 60 mm/s, a 0.2 s settle window; task 178: the surge damper on the drive, the seat by the camera's rim gap, P4/P5 on the settle window's mean; task 185: two P3 levers on the sensed modes, off (`fit_window`, `quiet_share`: see `placement_run.h`); task 253: P6 from P5's first fine move, `verify_fine` false, tried and off; task 279: P6 slides on the period of its bay's slide surge (`ShaperModes::slide_hz`: the 8-module bay's ring-down surge is 3-7 % slower than the surge its slide rings at; a 0.10 mm seat band broke the axial limit on the 9-module bay and is off), with task 276's breakdown of P6 (`p6_parts`, env `P6_TRACE`). |
| `field_placement/engage_offset.h` | Task 305 (paper run 300): the bay pitched up inside the joint's clearance at engage when P1's sensed seat says its far end would not clear pile B's saddle over a dip; the most it pitches is atan((c - s) / 100 mm), s the sensor's 3-sigma budget (0.41 mm: 0.34 deg at c = 1 mm). `--no-offset` turns it off. |
| `field_placement/turn_limits.h` | Two limits on the turns on a crest at the joint pile: task 285's P7 pivot toward the face's rim past a 2.4 deg turn (`EdgePivot`), and task 296's P2 acceleration scale on turns past 2.4 deg, from the heavier cradle's sensed static load and the move's pitch acceleration, holding that cradle under 2,850 N (`PitchAccelScale`; the 8-module bay at a +2 deg crest went 3,003 N on the 300 kN/m shapers). |
| `field_placement/mode_sense.h` | Task 185: the rover's roll and pitch unladen from its inclinometer in the 2 s after a release (a damped sine fitted to each), and the site's place among the model's tyres from the pitch; the next bay on the site is shaped for the modes that gives (`placement_run.h`'s `SiteShaperModes`; task 224: a place within 0.05 of a table's gets that table, one between two tables both robustly, a fit outside the band the design table). The controller is never told the tyres' stiffness: a site's first bay is shaped robustly over 150-500 kN/m (`DesignShaperModes`, `placement_sweep --first-bay`). |
| `field_placement/entry_path.h` | Task 215: the parallel-park entry as runs 161/162 derived it (`entry162.py` at 90 deg/s, R2), ported: the clothoid S from the aisle (start offset 1.075 m, steer to the lock), its speed along the path at the field's 1.0 m/s and 1.0 m/s^2 with 162's ZV on the along mode, the lowering of 0.139 m overlapped; 4.246 m, 5.41 s of motion. Task 296: on a site sensed softer than the 300 kN/m table the ZV's 3.05 Hz is scaled down by the site's slowest surge over that table's (`RunPlacement`): 3.05 Hz at 150 kN/m took the tube to 42.9 mm of the placed neck (C16). |
| `field_placement/entry_drive.h` | Task 215: the entry driven in the scene before the placement: the drive (2.5 kN) along the path in time, the wheels held to the path's geometry across and in yaw, the masts lowering; then held until the bay's ends move within 1 mm (162's hand-over); its time, forces, the sway it leaves, the pose at the hand-over and C16's least clearances to the piles and the placed bay. |
| `field_placement/p1_imu.h` | Task 388 (`--p1-imu`, on; `--no-p1-imu` before it): P1's snapshot taken in the entry's settle (task 253's captures back to back from the motion's end, the latest over by the hand-over) and moved to the hand-over by the bay's turn the grip's IMU sensed since the capture's middle, and to the bay at rest along by the IMU's specific force along at the surge the controller's shapers take; the surge damper's bias from the settle's last 0.30 s (P1 had given it); `AimError`, the snapshot's error at P4 in truth (`--each`: `P1 at P4`). The evidence is in `docs/p1-imu/`. |
| `field_placement/placement_run.h` | The harness and scorer: the sensor model (noise, latency; task 219: `SensorSettings`, run 210's bought profilers at 200 Hz and 10 ms estimated, and P1's coarse snapshot of 0.30 s, flags on `placement_sweep`; task 253: the snapshot captured in the driven entry's settle, `p1_in_settle`, tried and off; `--camera` is the scene's camera before it), the gates, seconds per phase, residual vibration, forces and strokes per cradle axis and the net axial joint force with the phase of each peak, the draws, the modes; run 127: the lead-in's peak, an axial-normal contact ("catch") and the rim's clearance to the tip before P6. |
| `field_placement/placement_sweep.cc` | The figures: `--r1`, `--modes`, `--baseline`, `--draw K`, `--sweep N`, `--seat-scan` (see its opening comment); task 200: `--mix`, both bays (8 and 9 modules) by one controller, the measure over the mix, the values that differ between the types and each type's margins (`--mix --sweep N`: each type's share within every limit; `--shapers-of 8\|9`: every bay on that bay's shapers' table); task 185: every mode but `--modes` first places the site's first bay (seed + 1000, draw 0) on the robust table and shapes the rest for what the rover sensed at its release (the `site:` line; `--first-bay`: the robust table throughout), and a sweep prints what each draw sensed. |
| `field_placement/sweep_args.h` | Task 254: `placement_sweep`'s numbers from options, the site's flags (`--bay`, `--tyre-k`, `--tyre-zeta`, `--pile-top`, `--grade`, `--cross`, `--crest`) and `--help`. The ground's slope is `ModelSettings::grade`, `cross` and `crest_deg` (`placement_model.h`): the scene stands on the ground with gravity tilted, plumb piles (their seats `pile_top` x cos of the tilt over the ground, C16's piles leaning), the drive holding the grade beyond its 2.5 kN. |
| `field_placement/records/slope_corners.txt` | Task 254: the design range's corners (pile top 1.21 / 1.47 m, grade -15 / 0 / +15 %, cross 0 / 5 %, both bays, 50 draws at 300 kN/m; the worst corners at 150 and 500), one line a sweep. |
| `field_placement/records/mix_sweep.txt` | Task 200: `placement_sweep --mix --sweep 100` at 300 kN/m, seed 1, the record the KPI `placed_ok` reads (`kpi/field_placement.py`). |
| `field_placement/mix_sweep_weekly_test.py` | Task 200: the record equal to a fresh run (`//field_placement:mix_sweep_weekly_test`, weekly: about 22 min on 4 cores). |
| `field_placement/placement_visual.h` | Task 189: the geometry only the picture needs (the bays' tubes, rails and modules, the rover's body, wheels, masts and cradles, the piles, the ground), without contact or mass, in the scene's own bodies when `ModelSettings::visual` is set; never in a run. |
| `field_placement/placement_render.cc` | Task 189: the 3D recording's frames, drawn from the state that `placement_sweep --baseline --poses FILE` writes every 20 ms (nothing is stepped there), the entry replayed before the hand-over, the phase and the time burned in, an inset on the joint. |
| `field_placement/recording.json` | Task 189: the record of `docs/img/bay_placement_3d.gif` (the commit it was recorded at, the seconds with and without the entry, the bay, the tyres, the task); `tools/evolution/pages.py` writes the README's field-placement section from it. |
| `field_placement/placement_test.cc` | R1's capture, R2's modes and R4's baseline placement within its limits as tests. |

`bazel test --config=opt --config=agent //field_placement/...`

`bazel run --config=opt //field_placement:placement_sweep -- --mix` (task 200: the program's measure, seconds per bay placed over the mix of 8 and 9 module bays, about 30 s; the KPI `placed_s`)

`bazel run --config=opt //field_placement:placement_sweep -- --help` (task 254: the site's flags; e.g. `--bay 9 --pile-top 1.21 --grade -15 --cross 5 --sweep 50`)

`bazel run --config=opt //field_placement:placement_sweep -- --sweep 200 [--tyre-k 150|300|500]` (task 146: about 26 s of one core per draw on the axial chain, about 2 s with `--lumped`; four threads by default)

`docs/img/bay_placement_3d.gif` (task 189, in the top README): the baseline placement in 3D, the rover, its masts and cradles, the bay with its rails and modules, the placed bay's end, the piles and the ground, drawn from the simulation's state, with the entry replayed before it and an inset on the joint. After a new baseline, one command re-records it and its record and rewrites the README's section: `tools/video/placement_record.sh TASK` (needs a display: it starts Xvfb `:7` when none answers).

`docs/img/bay_placement_rover.gif`, the side-view diagnostic (the bays' bodies, the joint at true scale): task 146's baseline on the rover at 300 kN/m (`placement_sweep --baseline --frames F`, then `python3 tools/plots/placement_gif.py F docs/img/bay_placement_rover.gif`; needs python3-matplotlib). `docs/img/bay_placement.gif`: run 127's on the straddle portal (superseded).
