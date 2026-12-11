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
| The rover cell | Seconds a module over the owner's mix, planned (lower is better) | **14.19 s** | v65, `rover_cell_line_q_shaded_dock_seat_rails_hover` |
| Field placement | Seconds to place a bay, with the entry; simulated (lower is better) | **11.801 s** | baseline at `7ca7c2d` |
| The site | Modules a day by one working system at Bomen Solar Farm; simulated (higher is better) | **918** | site model at `3ab3fd2+changes` |
| On the road | Trucks that carry one working system, no crane | **7** | v65 at `e9aefc2+` |

How the design improves by itself, each chosen version with the inference dollars it took, dead ends and changes of the measure included: [the figure and its table](site/improvement/README.md), planned and simulated figures written by `python3 site/improvement/improvement.py` from the tree and org's ledger export.

**Live dashboard:** [org-004.github.io/org](https://org-004.github.io/org/): the programs' KPIs, task graphs, runs and spend, public and read only. **Landing page** for solar builders and funders: written from this tree by `python3 tools/landing/build.py --out DIR` and published on every push to `main` ([`tools/landing/`](tools/landing/README.md)).

### The rover cell: two 20 ft platforms and a rover in the lane

The cell is assumed to work in shade set up on site, which is not part of the product and is not drawn (the owner, 2026-12-10; task 493).

**14.19 s** a module over the owner's mix (planned), v65: three bays of 8 modules and three of 9 back to back, all the seconds over all 51 modules, (cycle time at 8 + cycle time at 9) / 17. The worse type is 8 modules, 14.36 s a module; the lower bound for the mix is 9.33 s. One layout builds both: `rover_cell_line_q_shaded_dock_seat_rails_hover` and its 8-module twin `rover_cell_line_q_shaded_dock_seat_rails_hover_m8`.

![v65  2026-12-11  Shaded docked line with fastening at the seat, rails taken as they lie and waits above the place; cycle 126.32 s per bay (planned), 10 arms](docs/evolution/v65.gif)

The recording shows a bay of 9 modules (`rover_cell_line_q_shaded_dock_seat_rails_hover`).

Close up, v65: its committed plan played back at real time, 25 frames a second (`viewer_layout --play`, not physics), in the middle bay of three at the line's end stations; no shade structure is drawn. Recorded by `tools/video/closeups.sh v65`.

![v65: a rail held at its place while its strap is tightened from below](docs/closeups/rail.gif)

**Rail 5 of bay 1**, 154.2 to 164.2 s of the plan: rail_arm_1 sets it with its tab in its hole and holds it while nut_arm_1 tightens its strap from below; the strap's closing is not drawn.

![v65: a module set on its rails and riveted from below](docs/closeups/module.gif)

**Module 3 of bay 1**, 179.8 to 200.1 s of the plan: module_arm_a sets it on its rails and holds it while rivet_arm_1a and rivet_arm_1b set its first 2 rivets from below, then lets go and the other 2 are set; a rivet's setting is not drawn.

| Bay, v65 | Seconds a module | Cycle time | One bay | Failures per bay | Physics share | Gates |
|---|---|---|---|---|---|---|
| 9 modules | 14.04 s | 126.32 s per bay (planned) | 129.32 s | 0.166 | 0.857 | all 7 pass |
| 8 modules | 14.36 s | 114.88 s per bay (planned) | 124.71 s | 0.15 | 0.868 | all 6 pass |

The cell: 10 arms, 39 pieces of equipment, placement error none.

Mass in transit, the whole cell (`rover_cell/mass/rows.csv`): **10541.0 kg**; platform a 5679.2 kg, platform b 4861.8 kg, each at most 10,700 kg (a gate, not a measure to lower); 6768.9 kg of it not on a published figure (derived 5248.1 kg, ours 1520.8 kg); the robotics alone 5955.6 kg.

[The rover cell: two 20 ft platforms and a rover in the lane: progress and versions](rover_cell/progress.md)

### Field placement: the rover places a finished bay

![The rover places a finished bay: the baseline at 7ca7c2d, 5.775 s from the hand-over to the release, 11.801 s with the entry](docs/img/bay_placement_3d.gif)

| Seconds a bay, with the entry | Hand-over to release | Entry (parallel park) | Bay | Tyres |
|---|---|---|---|---|
| **11.801 s** | 5.775 s (simulated) | 6.026 s (replayed, derived) | 9 modules at hold_3/hold_7 | 300 kN/m |

The baseline placement (`placement_sweep --baseline`) at [`7ca7c2d`](https://github.com/org-004/solar-bay-assembly/commit/7ca7c2d), simulated in MuJoCo from the hand-over to the release and drawn from its bodies' poses; the entry before it is replayed, not simulated. Played at real time; the inset frames the joint. Recorded by task 464 with `tools/video/placement_record.sh 464`, which re-records the GIF and this record after a new baseline.

[Field placement](field_placement/README.md)

### The site: one working system builds a 120.6 MWdc solar farm

One working system is the cell, which stands on its two skids beside the rows and builds each bay (a torque tube with its rails and 8 or 9 modules), and 10 rovers that carry each bay out and set it on its piles between 07:00 and 18:00 every day: 5.62 hours worked a day on average, the weather's stops, the hours the ground is too wet to drive (by the soil moisture on record) and the public holidays taken out.

![Simulation: the site model's run at 3ab3fd2+changes played back from above, 194,480 modules set in 190.8 days by one working system, 918 modules a day](docs/site/site.gif)

| Modules a day | MWdc a day | Days for this site | Days for 1 GW | Systems for 1 GW in 90 days | The cell alone, modules a day |
|---|---|---|---|---|---|
| **918** | 0.57 | 190.8 | 1582 | 18 | 1,284 |

The reference case: Bomen Solar Farm, 120.6 MWdc, 194,480 modules; 10 rovers at 2.0 m/s, uptime 0.74, 5.62 h a day, 5 moves of the cell. A simulation: the site model's record at 3ab3fd2+changes played back, every rover where the model put it and every counter the record's own (x748,285 in this GIF). The figure counts only the modules the rovers set: each row's first bay (9.9 % of the modules), which a rover cannot set, is set by a row-end crew, 101 modules a day beside it.

![Simulation: the same run closer, a few rows next to the cell over 2 hours of day 76 from 09:00](docs/site/site_close.gif)

The same record closer and to scale, 134 m across: a few rows next to the cell over 2 hours of day 76 from 09:00, x92. Both remade from a fresh record by `tools/video/site_film.sh`.

The case of the site model's table where the cell is the limit, fleet 15 (the site model's run at 3ab3fd2+changes): **936** modules a day, the site in 187.0 days.

The people the working system needs on the site: 8 trades, each number ours with its basis in [`site/reference_site.json`](site/reference_site.json) (`crew`), listed in [the site model's README](site/README.md#the-crew-task-347).

| Modules a paid person-hour (the weather's stops paid, task 371) | Low crew | Reference | High crew |
|---|---|---|---|
| The system's own work (rover-set modules over the system's crew), simulated | 20.6 | **11.8** | 9.2 |
| Everything the site gets from the system (all its modules over everyone above), simulated | 15.3 | **9.2** | 7.1 |
| People a shift, the system's / everyone | 4 / 6 | 7 / 10 | 9 / 13 |

The published bar, claimed by the makers or reported by the press (run 335's study of what a builder buys on): by hand 11-15 modules a person-hour; robot-assisted crews 24 (Maximo) and 37.5 (Luminous); Gritt claims 375-500 panels a person a day for an 8-person crew. Piles, wiring, the joints' fastening and commissioning are left to others and counted in no figure here.

#### Labelled cases, not the system's figure

- [A second site: Benban plot 16-2 (Egypt), worked at night](site/README.md#a-second-case-benban-plot-16-2-egypt-where-night-work-is-lawful). Simulated: a desert site laid out like Benban plot 16-2 (Egypt), where national rules limit night work by a noise level and the nearest village is 12 km away. No public record shows anyone installing modules at night. The same system (10 rovers, cell v65) at a site rebuilt like Bomen at 67.1 MWdc: 2,524 modules a day at night (18:00-14:00 every day), 1,087 by daylight.
- [A US case: Fifth Standard Solar (California), by daylight](site/README.md#a-us-case-fifth-standard-solar-california-by-daylight-within-its-permit). Simulated: a site laid out like Fifth Standard Solar (Fresno County, California, USA; built by others), worked by daylight within its permit's construction hours. No public record shows anyone installing modules at night. The same system (10 rovers, cell v65) at a site rebuilt like Bomen at 201.4 MWdc: 1,345 modules a day (1,284-1,404 at the mud's edges) within its permit's hours by daylight, mud 13.2 % of the hours worked.
- [If the Secretary agreed, the cell would build after hours](site/README.md#if-the-secretary-agreed-the-cell-builds-after-hours). Not lawful at Bomen as consented: condition 10 of its consent allows work outside its hours only if the Secretary agrees, and no record shows that agreement for module work. The cell alone building bays onto stands after hours, the rovers setting them by day: 1,216 to 1,402 modules a day, rover-set, over 4 cases of hours and stock.

[The site model](site/README.md)

### The working system on the road: 7 vehicles, 2 rollbacks for the cell and 5 rigs for the rovers

**A working system travels on 7 vehicles, with no crane and no ramp:** each of the cell's two platforms is winched on and off its own tilt-bed rollback, and the 10 rovers ride 5 pickup-drawn tilt trailers, 2 in single file on each, driving themselves up the tilted deck. Counted from the model at e9aefc2+, version v65 (`rover_cell_line_q_shaded_dock_seat_rails_hover`), from the scored mass, the rover envelope and the road and makers' limits.

![The whole working system on the road: 2 rollbacks for the cell and 5 rigs carrying the 10 rovers, 7 vehicles in all, a person for scale](docs/transport/system.png)

**The rovers: 5 trucks for 10 rovers** (run 429's way W2, adopted): each a Ford F-450 DRW 4x4 Crew Cab, 6.7 L H.O., 4.30 axle (2027) towing a Horizon FFH 25.9K full-tilt gooseneck, 40 ft deck, the rovers 512 mm apart in file (312 mm after both rovers' worst stops, C16 asks 50) and 649 mm from each deck side. A rover is 5.20 x 1.29 x 0.85 m (masts down, 5.328 m over its wheels) and **2,457.5 kg** with everything the envelope counts (`interfaces/rover_envelope.json`, `mass_counted`; four lashing eyes of 17,985 lb WLL included, 12.5 kg). A person standing on the ground hooks a chain to each eye, 1.32 m up and 0.65 m in from the deck's side. Loading takes about 33 minutes a rig for 2 people (ours, not timed): 5.5 person-hours to load the fleet, 2.75 h for one crew, and the same to unload.

Its three tightest margins, each as a share of its limit: (1) **tie-down reach in 50 mm (0.650 of 0.70 m)**, basis: ours: run 429's reach rule, 0.70 m in from where a person stands; the eye on the body's side (the envelope's tie_down_x), the deck 102 in (pub); (2) **climb 2.85 deg (a deck tilted 15 deg against the 17.9 deg the rover climbs)**, basis: ours: the tilted deck at most 15 deg (no maker publishes it); the climb derived from the envelope's drive_force_start and rolling resistance at the rover's mass (by grip, deck 0.5 ours, 22.8 deg); (3) **tie-down reach up 285 mm (1.315 of 1.60 m)**, basis: ours: run 429's reach rule, 1.60 m up; the deck 38 in (pub, Horizon), the eye 0.35 m up (envelope tie_down_z, ours). The pickup's payload keeps 1,130 lb (3,343 of 4,473 lb).

The cell as it travels, every arm at its stow pose: **10,541.0 kg** in transit (the scorecard) on **2 rollbacks, one platform a tandem low-deck (LCG) rollback** (run 413; the owner, 2026-12-09). Platform a on its own Miller 30 Series LCG rollback, 26 ft: 5,679.2 kg on the deck of the 10,700 kg gate, centre of mass -0.60 m along the skid (taken 0.60 m behind its middle, the worse way round), drive tandem 25,958 lb of 34,000, stowed top 4.0738 m of 4.1148 on the 1200 mm deck, width 2.438 of 2.591 m; **tightest margin height 41.0 mm (4.0738 of 4.1148 m)**; Platform b on its own Miller 30 Series LCG rollback, 26 ft: 4,861.8 kg on the deck of the 10,700 kg gate, centre of mass -0.43 m along the skid (taken 0.43 m behind its middle, the worse way round), drive tandem 24,055 lb of 34,000, stowed top 4.0738 m of 4.1148 on the 1200 mm deck, width 2.438 of 2.591 m; **tightest margin height 41.0 mm (4.0738 of 4.1148 m)**. Winching each up the 11 deg deck on its steel runners (static friction 0.8) pulls 12,221 lb (a) and 10,462 lb (b) against a 20,000 lb winch (4,847 / 4,150 lb with polyethylene shoes; 30,000 lb planetary option).

Every vehicle is inside its limits. The pictures of the cell stowed and working and of the rovers' rigs alone are in `docs/transport/`, drawn from dimensions with their sources (`docs/transport/vehicles.json`) and remade with this section's record by `tools/video/transport.sh`; `python3 -I tools/video/transport.py --check` fails when any is over a limit.

## Run it

On the chosen layout, `rover_cell_line_q_shaded_dock_seat_rails_hover`:

```
bazel run //layout:check_layout -- rover_cell_line_q_shaded_dock_seat_rails_hover           # every check on a layout
bazel run //layout:plan_layout -- rover_cell_line_q_shaded_dock_seat_rails_hover --summary  # plan three bays back to back
bazel run //layout:score_layout -- rover_cell_line_q_shaded_dock_seat_rails_hover           # the scorecard
bazel run //layout:viewer_layout -- rover_cell_line_q_shaded_dock_seat_rails_hover --play   # watch the plan (needs a display)
bazel test //...                                                                            # build and test everything
tools/check.sh                                                                              # everything a change must pass before it lands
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
