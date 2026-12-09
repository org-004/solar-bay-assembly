# solar-bay-assembly

A planned, simulated robot cell that assembles solar-tracker bays: a torque tube with its rails
and 8 to 10 solar modules. The cell stands on two 20 ft platforms. A rover in the lane between
them carries the tube, and arms on the platforms place and fasten the rails and the modules. The
rover then carries the finished bay into the field and sets it on its piles. A cell is a layout,
which is data. The programs here check a layout, plan its motion over three bays and score it,
run a module's take and set and the bay's placement in physics (MuJoCo), and model what one
working system builds on a whole site.

<!-- BEGIN results: written by tools/evolution/pages.py; do not edit -->

## Results

| Part | Measure | Now | Of |
|---|---|---|---|
| The rover cell | Seconds a module over the owner's mix, planned (lower is better) | **17.05 s** | v56, `rover_cell_line_o` |
| Field placement | Seconds to place a bay, with the entry; simulated (lower is better) | **12.567 s** | baseline at `ace200f` |
| The site | Modules a day by one working system at Bomen Solar Farm; simulated (higher is better) | **1,217** | site model at `7113ba9` |
| On the road | Trucks that carry one working system, no crane | **3** | v56 at `ac37702+` |

How the design improves by itself, each chosen version with the inference dollars it took, dead ends and changes of the measure included: [the figure and its table](site/improvement/README.md), planned and simulated figures written by `python3 site/improvement/improvement.py` from the tree and org's ledger export.

**Live dashboard:** [org-004.github.io/org](https://org-004.github.io/org/): the programs' KPIs, task graphs, runs and spend, public and read only. **Landing page** for solar builders and funders: written from this tree by `python3 tools/landing/build.py --out DIR` and published on every push to `main` ([`tools/landing/`](tools/landing/README.md)).

### The rover cell: two 20 ft platforms and a rover in the lane

**17.05 s** a module over the owner's mix (planned), v56: three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules, (cycle time at 8 + cycle time at 9) / 17. The worse type is 8 modules, 17.73 s a module; the lower bound for the mix is 10.09 s. One layout builds both: `rover_cell_line_o` and its 8-module twin `rover_cell_line_o_m8`.

![v56  2026-12-09  Line O: line N with its module pallets placed where the KR 210 swings less, on lighter docks, and the take's retreat in each pallet's own frame; cycle 148.10 s per bay (planned), 9 arms](docs/evolution/v56.gif)

The recording shows a bay of 9 modules (`rover_cell_line_o`).

| Bay, v56 | Seconds a module | Cycle time | One bay | Failures per bay | Physics share | Gates |
|---|---|---|---|---|---|---|
| 9 modules | 16.46 s | 148.10 s per bay (planned) | 160.99 s | 0.166 | 0.912 | all 7 pass |
| 8 modules | 17.73 s | 141.83 s per bay (planned) | 153.67 s | 0.149 | 0.905 | all 6 pass |

The cell: 9 arms, 37 pieces of equipment, placement error none.

Mass in transit, the whole cell (`rover_cell/mass/rows.csv`): **7655.2 kg**; platform a 5247.3 kg, platform b 2407.9 kg, each at most 13608.0 kg; 5416.9 kg of it not on a published figure (derived 4190.7 kg, ours 1226.2 kg); the robotics alone 3748.6 kg.

[The rover cell: two 20 ft platforms and a rover in the lane: progress and versions](rover_cell/progress.md)

### Field placement: the rover places a finished bay

![The rover places a finished bay: the baseline at ace200f, 6.967 s from the hand-over to the release, 12.567 s with the entry](docs/img/bay_placement_3d.gif)

| Seconds a bay, with the entry | Hand-over to release | Entry (parallel park) | Bay | Tyres |
|---|---|---|---|---|
| **12.567 s** | 6.967 s (simulated) | 5.600 s (replayed, derived) | 9 modules at hold_3/hold_7 | 300 kN/m |

The baseline placement (`placement_sweep --baseline`) at [`ace200f`](https://github.com/org-004/solar-bay-assembly/commit/ace200f), simulated in MuJoCo from the hand-over to the release and drawn from its bodies' poses; the entry before it is replayed, not simulated. Played at real time; the inset frames the joint. Recorded by task 189 with `tools/video/placement_record.sh 189`, which re-records the GIF and this record after a new baseline.

[Field placement](field_placement/README.md)

### The site: one working system builds a 120.6 MWdc solar farm

One working system is the cell, which stands on its two skids beside the rows and builds each bay (a torque tube with its rails and 8 or 9 modules), and 10 rovers that carry each bay out and set it on its piles between 07:00 and 18:00 every day: 8.66 hours worked a day on average, the weather's stops, the mud days after heavy rain and the public holidays taken out.

![Simulation: the site model's run at 7113ba9 played back from above, 194,480 modules set in 143.7 days by one working system, 1,217 modules a day](docs/site/site.gif)

| Modules a day | MWdc a day | Days for this site | Days for 1 GW | Systems for 1 GW in 90 days | The cell alone, modules a day |
|---|---|---|---|---|---|
| **1,217** | 0.76 | 143.7 | 1192 | 14 | 1,613 |

The reference case: Bomen Solar Farm, 120.6 MWdc, 194,480 modules; 10 rovers at 2.0 m/s, uptime 0.78, 8.66 h a day, 0 moves of the cell. A simulation: the site model's record at [`7113ba9`](https://github.com/org-004/solar-bay-assembly/commit/7113ba9) played back, every rover where the model put it and every counter the record's own (x559,820 in this GIF). The figure counts only the modules the rovers set: each row's first bay (10.1 % of the modules), which a rover cannot set, is set by a row-end crew, 136 modules a day beside it.

![Simulation: the same run closer, a few rows next to the cell over 2 hours of day 57 from 09:02](docs/site/site_close.gif)

The same record closer and to scale, 134 m across: a few rows next to the cell over 2 hours of day 57 from 09:02, x92. Both remade from a fresh record by `tools/video/site_film.sh`.

The case of the site model's table where the cell is the limit, fleet 15 (the site model's run at 7113ba9): **1,225** modules a day, the site in 142.8 days.

The people the working system needs on the site: 8 trades, each number ours with its basis in [`site/reference_site.json`](site/reference_site.json) (`crew`), listed in [the site model's README](site/README.md#the-crew-task-347).

| Modules a paid person-hour (the weather's stops paid, task 371) | Low crew | Reference | High crew |
|---|---|---|---|
| The system's own work (rover-set modules over the system's crew), simulated | 27.7 | **15.8** | 12.3 |
| Everything the site gets from the system (all its modules over everyone above), simulated | 20.5 | **12.3** | 9.5 |
| People a shift, the system's / everyone | 4 / 6 | 7 / 10 | 9 / 13 |

The published bar, claimed by the makers or reported by the press (run 335's study of what a builder buys on): by hand 11-15 modules a person-hour; robot-assisted crews 24 (Maximo) and 37.5 (Luminous); Gritt claims 375-500 panels a person a day for an 8-person crew. Piles, wiring, the joints' fastening and commissioning are left to others and counted in no figure here.

#### Labelled cases, not the system's figure

- [A second site: Benban plot 16-2 (Egypt), worked at night](site/README.md#a-second-case-benban-plot-16-2-egypt-where-night-work-is-lawful). Simulated: a desert site laid out like Benban plot 16-2 (Egypt), where national rules limit night work by a noise level and the nearest village is 12 km away. No public record shows anyone installing modules at night. The same system (10 rovers, cell v56) at a site rebuilt like Bomen at 67.1 MWdc: 2,259 modules a day at night (18:00-14:00 every day), 966 by daylight.
- [If the Secretary agreed, the cell would build after hours](site/README.md#if-the-secretary-agreed-the-cell-builds-after-hours). Not lawful at Bomen as consented: condition 10 of its consent allows work outside its hours only if the Secretary agrees, and no record shows that agreement for module work. The cell alone building bays onto stands after hours, the rovers setting them by day: 1,654 to 1,913 modules a day, rover-set, over 4 cases of hours and stock.

[The site model](site/README.md)

### The working system on the road: 1 truck for the cell, 2 trucks for the rovers

**A working system arrives on 3 trucks, with no crane:** the cell's skids are winched on and off a tilt-bed, and the rovers drive themselves up a yard ramp. Drawn from the model at ac37702+, version v56 (`rover_cell_line_o`); the trucks are counted from the scored mass and the road limits, not chosen for the picture.

![The whole working system on the road: the cell on 1 truck and 10 rovers on 2 trucks, 3 trucks in all](docs/transport/system.png)

The cell's 1 truck and the rovers' 2 trucks side by side: 7,655.2 kg of cell and 21,350.0 kg of rovers, every truck inside the legal gross, height and width; the tightest margin of all is the 53 ft flatbed's width 0.8 mm (2.5900 of 2.5908 m).

![The chosen cell v56 stowed on 1 truck, a person beside it for scale](docs/transport/cell.png)

The chosen cell as it travels, every arm at its stow pose: **7,655.2 kg** in transit (the scorecard) on 1 truck. Landoll 440B-53 with skids a and b: 7,655.2 kg on the deck, 54,124 lb gross of 80,000, 3.813 m high of 4.115, tightest margin width 0.153 m (2.438 of 2.591 m).

![The same cell set down and working, from the same camera](docs/transport/working.png)

The same cell set down and working, from the same camera: its committed plan at 130.0 s, a bay being built on the rover in the lane.

![The reference fleet of 10 rovers, masts down, on 2 trucks](docs/transport/fleet.png)

The reference fleet of 10 rovers (the site model's), masts down: today's rover, 5.20 x 1.29 x 0.85 m and 2,135.0 kg with everything the envelope lists, each rover drives itself up a 36 ft mobile yard ramp onto a 53 ft flatbed, as many abreast as the deck's width takes (the envelope's body: two at 1.29 m since task 355, single file at 1.40), on **2 trucks**: 6 a truck (6, 4), tightest margin width 0.8 mm (2.5900 of 2.5908 m).

![Run 328's lever, in the envelope since task 355: the fleet with a rover 1.29 m wide, on 2 trucks](docs/transport/fleet_proposed.png)

*Run 328's lever, the envelope's width since task 355*: two abreast, driving up the same ramp, with a body 1.29 m wide (today 1.40), on **2 trucks**: 6 a truck (6, 4), tightest margin width 0.8 mm (2.5900 of 2.5908 m).

What is the model's own geometry: the cell (stowed, the checker's transport model; working, the layout and its plan). Drawn from dimensions with their sources (`docs/transport/vehicles.json`): the tractors, trailers, run 325's skids under the cell, the rovers (from `interfaces/rover_envelope.json`) and the person. Remade with this section's record by `tools/video/transport.sh`.

## Run it

On the chosen layout, `rover_cell_line_o`:

```
bazel run //layout:check_layout -- rover_cell_line_o           # every check on a layout
bazel run //layout:plan_layout -- rover_cell_line_o --summary  # plan three bays back to back
bazel run //layout:score_layout -- rover_cell_line_o           # the scorecard
bazel run //layout:viewer_layout -- rover_cell_line_o --play   # watch the plan (needs a display)
bazel test //...                                               # build and test everything
tools/check.sh                                                 # everything a change must pass before it lands
```

<!-- END results -->

## The tree

```
core/  arm/  bay/        shared code: MuJoCo handles and motion; arms; the bay's parts
layout/                  the layout format, checker, planner, scorecard, viewer, and their programs
physics/  viewer/        a plan run in physics; the viewer library
models/                  MuJoCo models
rover_cell/              the rover cell: its layouts, plans, scores and versions
field_placement/         the rover placing a finished bay in the field
site/                    the site model: one working system on a whole site
interfaces/              what the programs share: the rover's envelope
kpi/  tools/             measures org takes at each commit; checks and page generation
docs/                    recordings, studies and the report on the first approach
```

The cells that came before the rover cell are described in
[`docs/report/initial-approach.md`](docs/report/initial-approach.md). Git history holds their
code.
