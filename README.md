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

How the design improves by itself, each chosen version with the inference dollars it took, dead ends and changes of the measure included: [the figure and its table](site/improvement/README.md), planned and simulated figures written by `python3 site/improvement/improvement.py` from the tree and org's ledger export.

<!-- BEGIN results: written by tools/evolution/pages.py; do not edit -->

### The site: one working system builds a 120.6 MWdc solar farm

One working system is the cell, which stands on its two skids beside the rows and builds each bay (a torque tube with its rails and 8 or 9 modules), and 10 rovers that carry each bay out and set it on its piles between 07:00 and 18:00 every day: 8.66 hours worked a day on average, the weather's stops, the mud days after heavy rain and the public holidays taken out.

![Simulation: the site model's run at 7113ba9 played back from above, 194,480 modules set in 143.7 days by one working system, 1,217 modules a day](docs/site/site.gif)

| Modules a day | MWdc a day | Days for this site | Days for 1 GW | Systems for 1 GW in 90 days | The cell alone, modules a day |
|---|---|---|---|---|---|
| **1,217** | 0.76 | 143.7 | 1192 | 14 | 1,613 |

The reference case: Bomen Solar Farm, 120.6 MWdc, 194,480 modules; 10 rovers at 2.0 m/s, uptime 0.78, 8.66 h a day, 0 moves of the cell. A simulation: the site model's record at [`7113ba9`](https://github.com/org-004/solar-bay-assembly/commit/7113ba9) played back, every rover where the model put it and every counter the record's own (x559,820 in this GIF, 720 px). The figure counts only the modules the rovers set: each row's first bay (10.1 % of the modules), which a rover cannot set, is set by a row-end crew, 136 modules a day beside it.

The same at 1080p: [site.mp4](docs/site/site.mp4) (36 s). Closer: [a few rows over 2 hours](docs/site/site_close.gif) of day 57 from 09:02, x92. Remade from a fresh record by `tools/video/site_film.sh`.

![Simulation: the site model's run at 7113ba9, fleet 15, 1,225 modules a day](docs/site/site_best.gif)

The same for the case of the site model's table where the cell is the limit, fleet 15: **1,225** modules a day, the site in 142.8 days.

The people the working system needs on the site, by trade, each number ours with its basis in [`site/reference_site.json`](site/reference_site.json) (`crew`):

| Trade | People | Scales with | Counted in |
|---|---|---|---|
| Cell feeding (yard hand) | 1 a shift | shift | the system's work |
| Pallet and feed delivery on site (delivery) | 2 a shift | shift | the system's work |
| Cell supervision and recovery from faults (cell attendant) | 1 a shift | shift | the system's work |
| Cell supervision and recovery from faults (technician) | 1 a shift | shift | the system's work |
| Cell supervision and recovery from faults (shift lead) | 1 a shift | shift | the system's work |
| Rover fleet supervision (fleet supervisor) | 1 a shift | fleet | the system's work |
| Row-end bays (set by people, not the rovers) (row end crew) | 3 a shift | shift | the site's (others') |
| Moving the cell (move crew) | 5 a move | move | the system's work |

| Modules a paid person-hour (the weather's stops paid, task 371) | Low crew | Reference | High crew |
|---|---|---|---|
| The system's own work (rover-set modules over the system's crew), simulated | 27.7 | **15.8** | 12.3 |
| Everything the site gets from the system (all its modules over everyone above), simulated | 20.5 | **12.3** | 9.5 |
| People a shift, the system's / everyone | 4 / 6 | 7 / 10 | 9 / 13 |

The published bar, claimed by the makers or reported by the press (run 335's study of what a builder buys on): by hand 11-15 modules a person-hour; robot-assisted crews 24 (Maximo) and 37.5 (Luminous); Gritt claims 375-500 panels a person a day for an 8-person crew. Piles, wiring, the joints' fastening and commissioning are left to others and counted in no figure here.

#### A second case at another site, not the system's figure: Benban plot 16-2 (Egypt), worked at night

**Simulated: a desert site laid out like Benban plot 16-2 (Egypt), where national rules limit night work by a noise level and the nearest village is 12 km away. No public record shows anyone installing modules at night.**

The figure above is the reference: Bomen, by daylight. This is the same working system (10 rovers, cell v56, reset 4.08 min) at a second site, rebuilt like Bomen at 67.1 MWdc, where night work is lawful: day against night at one site, never beside the reference as an equal.

![Simulated: a desert site laid out like Benban plot 16-2 (Egypt), where national rules limit night work by a noise level and the nearest village is 12 km away. No public record shows anyone installing modules at night.](docs/site-benban/benban_night.gif)

| At this site, the same system | Window | Hours worked a day (the weather's loss) | Modules a day |
|---|---|---|---|
| daylight | 07:00-18:00 every day | 6.79 (4.21 lost: heat 4.05, gust 0.16) | 966 |
| night | 18:00-14:00 every day | 16.77 (3.23 lost: heat 3.09, gust 0.14) | **2,259** |
| 06-02 | 06:00-02:00 every day | 14.80 (5.20 lost: heat 5.02, gust 0.18) | 2,015 |

The film plays the night case back from the site model's record at [`d4d1132`](https://github.com/org-004/solar-bay-assembly/commit/d4d1132) (x157,414 in this GIF; [1080p](docs/site-benban/benban_night.mp4), 36 s), its clock the window's, with the hottest hours' averaged stop at the end of each working day. Remade by `tools/video/site_film_second.sh site/sites/benban_16_2.json night docs/site-benban benban_night`; the cases by `python3 site/site_windows.py`. Its basis, and what is ours: [the site model's README](site/README.md#a-second-case-benban-plot-16-2-egypt-where-night-work-is-lawful).

#### A labelled case at the reference site, not the system's figure: if the Secretary agreed, the cell would build after hours

**Not the reference, and not lawful at Bomen as consented: condition 10 of its consent allows work outside its hours only if the Secretary agrees, and no record shows that agreement for module work.** The figure above stays the reference, everything worked 07:00-18:00. This case is the same working system at the same site with the cell alone building bays after hours onto stands, which the rovers set by day; no rover drives and no truck comes after hours.

| If the Secretary agreed: the cell's hours (the rovers 07:00-18:00) | Stock of bays on stands | Modules a day, rover-set |
|---|---|---|
| 07:00-22:00 | not limited (at most 222 bays) | 1,665 |
| 07:00-22:00 | limited to 70 bays | 1,654 |
| 06:00-24:00 | not limited (at most 842 bays) | 1,913 |
| 06:00-24:00 | limited to 120 bays | 1,871 |

The cell alone after hours is about 25.1 dBA at the nearest residence (1,077 m). Written by `python3 site/site_cell_window.py --write` (its output `docs/site-cell-window/site_cell_window.txt`); its basis and what is ours: [the site model's README](site/README.md#if-the-secretary-agreed-the-cell-builds-after-hours).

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

### The rover cell: two 20 ft platforms and a rover in the lane

Seconds a module over the owner's mix: three bays back to back of 8 modules and three of 9, all the seconds over all 51 modules, (cycle time at 8 + cycle time at 9) / 17. One layout builds both: `rover_cell_line_o` and its 8-module twin `rover_cell_line_o_m8`.

| Version | Seconds a module, mix | Bay of 8 modules | Bay of 9 modules | Worse type | Lower bound, mix |
|---|---|---|---|---|---|
| v56 | **17.05 s** (planned) | 17.73 s | 16.46 s | 8 modules, 17.73 s | 10.09 s |

Mass in transit, the whole cell (`rover_cell/mass/rows.csv`): **7655.2 kg**; platform a 5247.3 kg, platform b 2407.9 kg, each at most 13608.0 kg; 5416.9 kg of it not on a published figure (derived 4190.7 kg, ours 1226.2 kg); the robotics alone 3748.6 kg.

![v56  2026-12-09  Line O: line N with its module pallets placed where the KR 210 swings less, on lighter docks, and the take's retreat in each pallet's own frame; cycle 148.10 s per bay (planned), 9 arms](docs/evolution/v56.gif)

The recording shows a bay of 9 modules (`rover_cell_line_o`).

| Version | Cycle time | One bay | Failures per bay | Physics share | Arms | Part count | Placement error | Mass in transit | Gates |
|---|---|---|---|---|---|---|---|---|---|
| v56, 9 modules | 148.10 s per bay (planned) | 160.99 s | 0.166 | 0.912 | 9 | 37 | none | 7655.2 kg (whole cell) | all 7 pass |
| v56, 8 modules | 141.83 s per bay (planned) | 153.67 s | 0.149 | 0.905 | 9 | 37 | none | 7655.2 kg (whole cell) | all 6 pass |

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
