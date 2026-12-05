# solar-bay-assembly

**Live dashboard:** [org-004.github.io/org](https://org-004.github.io/org/): the programs' KPIs, task
graphs, runs and spend, public and read only.

A planned, simulated robot cell that assembles solar-tracker bays: a torque tube with its rails
and 8 to 10 solar modules. The cell stands on two 20 ft platforms. A rover in the lane between
them carries the tube, and arms on the platforms place and fasten the rails and the modules. A
cell is a layout, which is data. The programs here check a layout, plan its motion over three
bays and score it, and run a module's take and set from a plan in physics (MuJoCo).

Three programs work here:

- **The rover cell** (`rover_cell/`) brings its cycle time per bay down.
- **The layout generator** (`layout_gen/`) makes valid rover-cell layouts from a set of constraints.
- **Field placement** (`field_placement/`) places the finished tubes in the field.

## Results

<!-- BEGIN results: written by tools/evolution/pages.py; do not edit -->

### The rover cell: two 20 ft platforms and a rover in the lane

Seconds a module over the owner's mix: three bays back to back of 8 modules and three of 9, all the seconds over all 51 modules, (cycle time at 8 + cycle time at 9) / 17. One layout builds both: `rover_cell_v8` and its 8-module twin `rover_cell_v8_m8`.

| Version | Seconds a module, mix | Bay of 8 modules | Bay of 9 modules | Worse type | Lower bound, mix |
|---|---|---|---|---|---|
| v34 | **54.53 s** (planned) | 55.79 s | 53.40 s | 8 modules, 55.79 s | 24.24 s |

![v34  2026-12-05  The rover cell, version 8: two rovers and approach and retreat legs at the speeds the arms and sensing allow; cycle 480.63 s per bay (planned), 5 arms](docs/evolution/v34.gif)

The recording shows a bay of 9 modules (`rover_cell_v8`).

| Version | Cycle time | One bay | Failures per bay | Arms | Part count | Placement error | Mass in transit | Gates |
|---|---|---|---|---|---|---|---|---|
| v34, 9 modules | 480.63 s per bay (planned) | 484.19 s | 0.382 | 5 | 26 | none | 6260.0 kg | all 4 pass |
| v34, 8 modules | 446.32 s per bay (planned) | 449.87 s | 0.342 | 5 | 26 | none | 6260.0 kg | all 4 pass |

[The rover cell: two 20 ft platforms and a rover in the lane: progress and versions](rover_cell/progress.md)

<!-- END results -->

### Field placement: the rover places a finished bay

![Task 146: one bay placed by the rover beneath the modules at 300 kN/m tyres, side view, from the hand-over to the release](docs/img/bay_placement_rover.gif)

Task 146's baseline, side view and the joint at true scale: 13.057 s a bay with the entry. The
current baseline is task 178's, 12.567 s (6.967 s from the hand-over to the release); this
recording predates it. [Field placement](field_placement/README.md)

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
layout_gen/              program 2
field_placement/         program 3
interfaces/              what the programs share: the rover's envelope
kpi/  tools/             measures org takes at each commit; checks and page generation
docs/                    the report on the first approach, and recordings of the versions
```

The cells that came before the rover cell are described in
[`docs/report/initial-approach.md`](docs/report/initial-approach.md). Git history holds their
code.
