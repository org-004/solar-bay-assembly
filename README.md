# solar-bay-assembly

**Live dashboard:** [org-004.github.io/org](https://org-004.github.io/org/): the programs' KPIs, task
graphs, runs and spend, public and read only.

A planned, simulated robot cell that assembles solar-tracker bays: a torque tube with its rails
and 8 to 10 solar modules. The cell stands on two 20 ft platforms. A rover in the lane between
them carries the tube, and arms on the platforms place and fasten the rails and the modules. A
cell is a layout, which is data. The programs here check a layout, plan its motion over three
bays and score it, and run a module's take and set from a plan in physics (MuJoCo).

Two programs work here:

- **The rover cell** (`rover_cell/`) brings its cycle time per bay down.
- **Field placement** (`field_placement/`) places the finished tubes in the field.

## Results

<!-- BEGIN results: written by tools/evolution/pages.py; do not edit -->

### The rover cell: two 20 ft platforms and a rover in the lane

Seconds a module over the owner's mix: three bays back to back of 8 modules and three of 9, all the seconds over all 51 modules, (cycle time at 8 + cycle time at 9) / 17. One layout builds both: `rover_cell_line_h` and its 8-module twin `rover_cell_line_h_m8`.

| Version | Seconds a module, mix | Bay of 8 modules | Bay of 9 modules | Worse type | Lower bound, mix |
|---|---|---|---|---|---|
| v49 | **16.11 s** (planned) | 17.11 s | 15.23 s | 8 modules, 17.11 s | 10.00 s |

![v49  2026-12-08  Line H: line G with its small arms timed as physics runs them; cycle 137.03 s per bay (planned), 6 arms](docs/evolution/v49.gif)

The recording shows a bay of 9 modules (`rover_cell_line_h`).

| Version | Cycle time | One bay | Failures per bay | Physics share | Arms | Part count | Placement error | Mass in transit | Gates |
|---|---|---|---|---|---|---|---|---|---|
| v49, 9 modules | 137.03 s per bay (planned) | 149.41 s | 0.0887 | 0.95 | 6 | 33 | none | 5812.0 kg | all 5 pass |
| v49, 8 modules | 136.85 s per bay (planned) | 148.81 s | 0.0809 | 0.949 | 6 | 33 | none | 5812.0 kg | all 5 pass |

[The rover cell: two 20 ft platforms and a rover in the lane: progress and versions](rover_cell/progress.md)

### Field placement: the rover places a finished bay

![The rover places a finished bay: the baseline at ace200f, 6.967 s from the hand-over to the release, 12.567 s with the entry](docs/img/bay_placement_3d.gif)

| Seconds a bay, with the entry | Hand-over to release | Entry (parallel park) | Bay | Tyres |
|---|---|---|---|---|
| **12.567 s** | 6.967 s (simulated) | 5.600 s (replayed, derived) | 9 modules at hold_3/hold_7 | 300 kN/m |

The baseline placement (`placement_sweep --baseline`) at [`ace200f`](https://github.com/org-004/solar-bay-assembly/commit/ace200f), simulated in MuJoCo from the hand-over to the release and drawn from its bodies' poses; the entry before it is replayed, not simulated. Played at real time; the inset frames the joint. Recorded by task 189 with `tools/video/placement_record.sh 189`, which re-records the GIF and this record after a new baseline.

[Field placement](field_placement/README.md)

<!-- END results -->

## Close-ups of the chosen line

![Rails](docs/rover-cell-line-h/rails.gif)

Rails at one stop of line H (v49, the chosen version): the rail arms set rails 4 and 5 on the tube, the hold-down beams (yellow) lower onto them, the nut arms below bolt the straps and the beams lift; the committed plan from 52.0 to 76.2 s played at real time, not physics. Not drawn: the strap closing (open while held, closed once the rail is set), the bolt turning and the beams' pads.

![Module](docs/rover-cell-line-h/module.gif)

One module at the same stop of line H (v49), seen low from under its edge: the module arm swings module 2 in from its pallet (the take is out of frame), sets it on its two rails and holds it while the rivet carriages (yellow) move to the rails' ends, rise, set and drop, then lets go; the committed plan from 52.0 to 67.0 s played at real time, not physics. Not drawn: the rivets themselves.

## Run it

```
bazel run //layout:check_layout -- rover_cell_v4              # every check on a layout
bazel run //layout:plan_layout -- rover_cell_v4 --summary     # plan three bays back to back
bazel run //layout:score_layout -- rover_cell_v4              # the scorecard
bazel run //layout:viewer_layout -- rover_cell_v4 --play      # watch the plan (needs a display)
bazel test //...
```

## The tree

```
core/  arm/  bay/        shared code: MuJoCo handles and motion; arms; the bay's parts
layout/                  the layout format, checker, planner, scorecard, viewer, and their programs
physics/  viewer/        a plan run in physics; the viewer library
models/                  MuJoCo models
rover_cell/              program 1, with its layouts, plans, scores and versions
field_placement/         program 3
interfaces/              what the programs share: the rover's envelope
kpi/  tools/             measures org takes at each commit; checks and page generation
docs/                    the report on the first approach, and recordings of the versions
```

The cells that came before the rover cell are described in
[`docs/report/initial-approach.md`](docs/report/initial-approach.md). Git history holds their
code.
