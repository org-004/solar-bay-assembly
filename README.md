# solar-bay-assembly

**Live dashboard:** [org-004.github.io/org](https://org-004.github.io/org/): the programs' KPIs, task
graphs, runs and spend, public and read only.

**Landing page** for solar builders and funders: written from this tree by
`python3 tools/landing/build.py --out DIR` and published on every push to `main`
([`tools/landing/`](tools/landing/README.md)).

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

### The site: one working system builds a 120.6 MWdc solar farm

One working system is the cell, which stands on its two skids beside the rows and builds each bay (a torque tube with its rails and 8 or 9 modules), and 10 rovers that carry each bay out and set it on its piles, day and night, 20 hours a day.

![Simulation: the site model's run at 51cf919 played back from above, 194,480 modules set in 54.5 days by one working system, 3,570 modules a day](docs/site/site.gif)

| Modules a day | MWdc a day | Days for this site | Days for 1 GW | Systems for 1 GW in 90 days | The cell alone, modules a day |
|---|---|---|---|---|---|
| **3,570** | 2.21 | 54.5 | 452 | 6 | 4,621 |

The reference case: Bomen Solar Farm, 120.6 MWdc, 194,480 modules; 10 rovers at 1.0 m/s, uptime 0.85, 20 h a day, 11 moves of the cell. A simulation: the site model's record at [`51cf919`](https://github.com/org-004/solar-bay-assembly/commit/51cf919) played back, every rover where the model put it and every counter the record's own (x218,601 in this GIF, 720 px). The figure still counts each row's first bay (9.9 % of the modules), which a rover cannot set yet.

The same at 1080p: [site.mp4](docs/site/site.mp4) (36 s). Closer: [a few rows over 2 hours](docs/site/site_close.gif) of day 41 from 15:30, x92. Remade from a fresh record by `tools/video/site_film.sh`.

![Simulation: the site model's run at 51cf919, fleet 15, 2.0 m/s, 3,925 modules a day](docs/site/site_best.gif)

The same for the case of the site model's table where the cell is the limit, fleet 15, 2.0 m/s: **3,925** modules a day, the site in 49.6 days.

[The site model](site/README.md)

### The rover cell: two 20 ft platforms and a rover in the lane

Seconds a module over the owner's mix: three bays back to back of 8 modules and three of 9, all the seconds over all 51 modules, (cycle time at 8 + cycle time at 9) / 17. One layout builds both: `rover_cell_line_k` and its 8-module twin `rover_cell_line_k_m8`.

| Version | Seconds a module, mix | Bay of 8 modules | Bay of 9 modules | Worse type | Lower bound, mix |
|---|---|---|---|---|---|
| v52 | **15.58 s** (planned) | 16.09 s | 15.13 s | 8 modules, 16.09 s | 9.64 s |

Mass in transit, the whole cell (`rover_cell/mass/rows.csv`): **16978.5 kg**; platform a 8919.0 kg, platform b 8059.5 kg, each at most 13608.0 kg; 11325.3 kg of it not on a published figure (derived 7915.1 kg, ours 3410.2 kg); the robotics alone 7824.0 kg.

![v52  2026-12-08  Line K: line J with four KR 20 rivet arms in place of eight, each module held for its two tack rivets; cycle 136.16 s per bay (planned), 10 arms](docs/evolution/v52.gif)

The recording shows a bay of 9 modules (`rover_cell_line_k`).

| Version | Cycle time | One bay | Failures per bay | Physics share | Arms | Part count | Placement error | Mass in transit | Gates |
|---|---|---|---|---|---|---|---|---|---|
| v52, 9 modules | 136.16 s per bay (planned) | 146.95 s | 0.166 | 0.902 | 10 | 39 | none | 16978.5 kg (whole cell) | all 7 pass |
| v52, 8 modules | 128.71 s per bay (planned) | 143.66 s | 0.15 | 0.873 | 10 | 39 | none | 16978.5 kg (whole cell) | all 6 pass |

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

![Rails](docs/rover-cell-line-i/rails.gif)

Rails at one stop of line I (v50, no hold-downs; line K, v52 and now chosen, keeps this rail station): the rail arms take rails 4 and 5 from their own lanes of the magazine during the index, set them on the tube and grip them while the nut arms below bolt the straps, then let go; the committed plan from 42.0 to 64.6 s played at real time, not physics. Not drawn: the strap closing (open while held, closed once the rail is set) and the bolt turning.

![Module](docs/rover-cell-line-k/module.gif)

One module at stop 3 of line K (v52, four KR 20 rivet arms, `docs/rover-cell-line-k/`), seen low from beside platform b: module_arm_b takes module 2 from its pallet, swings it in, sets it on its two rails and holds it while the two rivet arms below set the tack rivets on its outer rail, then lets go; each arm then sets its second rivet on the rail the two places share. The committed plan from 46.0 to 65.2 s played at real time, not physics. Not drawn: the rivets themselves.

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
