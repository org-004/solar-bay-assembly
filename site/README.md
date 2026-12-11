# site/

Program 5 (task 333): what one **working system** (the cell on its two skids and a fleet of
rovers) does on a **whole site**. A deterministic discrete-event model builds the reference
site bay by bay and gives the program's figure, **modules placed a day**, with what holds it
there. Everything it prints or draws is a run played back; nothing is typed by hand.

## The command

```
python3 site/site_run.py --record /tmp/site_record.jsonl.gz --picture /tmp/half_built.svg
```

prints the figures of the reference case (below) and writes the run's record and the picture of
the site half built, drawn from that record. About 60 s on 6 cores (the best move rule tries eleven
candidates in parallel, five of them three passes each). Options: `--tree TREE` (another checkout's
inputs), `--fleet N`, `--speed V` (field speed, m/s), `--reset MIN` (minutes to clear a stop of the cell),
`--uptime U` (one uptime for the cell and each rover in place of the derived, the rule before task 361), `--hours H` (hours
worked a day after the weather, without copying the site file; task 408), `--breaks covered|uncovered` (task 408), `--rule best|never|max200|ROWS`,
`--in-stop best|yes|no` (moves timed to the daily stop; `best` tries both where the window allows work outside it, `move_in_stop` 1; at the reference it allows none and `yes` is refused, task 375). `--sweep` prints the same figures over fleets of
5-20, field speeds 1-3 m/s, the three move rules, the derived uptime and 1.0 (about 15 min);
`--figure` prints the reference case as one JSON line (`kpi/site.py`, KPI `modules_per_day`).
`python3 site/site_sensitivity.py` halves and doubles each assumption of ours (about 25 min;
`--levers`: the other programs' inputs; `--move`: the move's low and high cases; `--reset`: the
cell's reset cases, "Stops and uptime"; `--losses`: the mud days, the breaks and the first weeks, each at its low and high, "Mud days, the award's breaks and the first weeks"; `--weather`: the weather's limit sets, the working windows and the start months, "Working hours and weather"). `python3 site/site_check.py RECORD` checks a record.

| File | What |
|---|---|
| `reference_site.json` | The reference site and the operations: every value published, derived or ours, sources with URLs. |
| `cell_parts.csv` | The cell's parts in series (task 361): count, MTBF with its basis (source or ours), repair time and the spares on site; the hardware's derived downtime. |
| `site_inputs.py` | Reads the cell, the placing and the rover at a tree (below); holds no figure of theirs. |
| `site_geometry.py` | Rows, aisles, corridors, roads; the routes rovers drive; the ways they are kept apart on. |
| `site_traffic.py` | Timing a route (rest to rest, corners) and keeping rovers apart (prioritised planning). |
| `site_model.py` | The model: `run()` builds the site and returns the figures; writes the record. |
| `site_run.py` | The command: the figures, the sweep, the KPI's figure. |
| `site_check.py` | Checks a record by itself: rovers apart, never across a row, every bay set once and in order. |
| `site_picture.py` | The site from above when half its bays are set, from a record. |
| `site_film.py` | The films of a record: the whole build from above, and a few rows close by (below, "The films"). |
| `site_clock.py` | Working seconds to the clock, and the hours of daylight the record's day lines carry. |
| `site_sensitivity.py` | Each assumption halved and doubled; the other programs' inputs moved; the weather's limit sets and start months (`--weather`). |
| `site_crew.py` | The crew by trade (`reference_site.json` `crew`), its person-hours from a run or a record, modules a person-hour (task 347). |
| `site_weather.py` | Reads the committed weather tables (`weather/tables.md`, `weather/start_month.csv`) for the model's users. |
| `site_test.py` | `//site:site_test`. |
| `weather_test.py` | `//site:weather_test`: the hours a day are the weather table's (task 358), at the window `reference_site.json` gives (task 375). |
| `weather/` | Task 356's weather study, committed by task 358: `weather.sh` (the one command: fetch, `load.py`, `weather.py`), its tables `tables.md` and `start_month.csv`, each day's hours worked `day_hours.csv` (task 478), and `tip.py` (the wind limits' arithmetic). Below, "Working hours and weather". |
| `improvement/` | How the rover cell's design improved by itself, each step with its inference dollars, from `versions.json`, the scorecards' history and `ledger/` (`improvement/improvement.py`, task 354). |
| `improvement/new_part.md` | What a new module or tracker would cost to bring to a passing design: low / central / high in inference dollars and hours, an estimate from analogous changes classified in `improvement/analogues.csv` (`improvement/new_part.py`, task 384). |
| `sites/benban_16_2.json` | A second site file (task 380), never the reference: Benban plot 16-2 (Egypt), where night work is lawful, rebuilt like Bomen; every value with its basis; its working windows. `sites/benban_16_2.weather.md`: its weather tables. Below, "A second case". |
| `sites/fifth_standard.json` | The US case's site file (task 472), never the reference: a site laid out like Fifth Standard Solar (California), rebuilt like Bomen, worked by daylight within its permit; its soil (NRCS SSURGO) for the mud. `sites/fifth_standard.weather.md`: its weather (B3) and mud (B5) tables. Below, "A US case". |
| `site_case.py` | A second site's case with its mud and the mud's edges, each window (task 472: the US case's table). |
| `site_start_years.py` | The days to build the site from the 1st of each month in each weather year 2015-2023, their median, shortest and longest, and the figure of them (task 478; `--site` for the US case; `site_figures.py --run start us-start`, the publish job on `main`). |
| `site_land.py` | The reference's land (fence, row land, corridors, roads) against Bomen as built, from Bomen's committed figures (`docs/site-layout/bomen_as_built.json`, task 479's measure of its Work As Executed drawing); task 482, `site_figures.py --run land`, the publish job on `main`. |
| `site_windows.py` | One site's working windows side by side, the same system in each (task 380: Benban day against night). |
| `sites_test.py` | `//site:sites_test`: a second site file is whole (every value with its basis, its label) and its windows' hours are its weather table's (task 380). |
| `weather/era5_site.sh`, `weather/era5_site.py` | A second site's weather from ERA5 alone, at the reference's limits, for each window of its site file (task 380). |
| `site_cell_window.py`, `cell_noise.json` | The labelled case "If the Secretary agreed" (task 389, landed by 393): the cell alone after hours, its noise at the residences and the stock it builds for the rovers; `--write` rewrites that section's figures. |
| `cell_window_test.py` | `//site:cell_window_test`: that section's figures are the committed output's (task 393). |
| `site_regions.py` | Modules a day by region beside the reference: the farms sampled by tasks 492 and 504 (`../docs/site-typical/results.json`) run on this tree's model (task 507); `--write` rewrites the section "By region" and its output in `docs/site-regions/`, the publish job on `main`. |
| `half_built.svg` | The picture of the reference case at this commit (`--picture`). |

## Inputs (read at the tree, never copied)

<!-- site_figures.py --write: begin inputs (from docs/site-figures/; do not edit) -->

| What | From | At `074fc06+changes` (v67) |
|---|---|---|
| The cell's cycle a bay (seconds between bays back to back) | `rover_cell/versions.json`: the newest `chosen` of direction `rover-cell`; its `scores` (bay of 9) and its `m8` twin's: measure `cycle_s` | 126.74 s (9), 115.44 s (8) |
| A rover's time in the cell (tube in to bay out) | the same scores files: figure `one_bay_s` | 129.84 s (9), 125.23 s (8) |
| The cell's faults a bay | the same: measure `failures_per_bay` | 0.1661 (9), 0.1497 (8) |
| Placing a bay, stopped in the aisle to release | `field_placement/records/mix_sweep.txt`: each type's sweep median "with the entry" | 12.727 s (9), 11.597 s (8) |
| The rover's entry (and, mirrored, its exit) | the same: "entry driven" median | 6.026 s (9), 6.012 s (8) |
| Field speed, acceleration | `interfaces/rover_envelope.json` fields `speed_travel`, `accel_travel` | 2.0 m/s, 1.0 m/s² |
| Turning radius, body, bay lengths | the same: `turning_radius`, `length`, `width`, `bays[].length` | 3.29 m; 5.20 x 1.29 m; 10.616 / 9.472 m |

<!-- site_figures.py --write: end inputs -->

The placing time is the 100-draw sweep's median, not `placed_s`'s zero-error draw: the site places bays with real errors. A tree without one of these is refused.

## The reference site

**Bomen Solar Farm** (NSW, Australia; 100 MWac / 120 MWdc, about 250 ha, Nextracker NX Horizon
1P, GCR 39.2 %, 44 inverter stations; built by hand June 2019 to January 2020), rebuilt with
today's 2,382 x 1,134 mm module (620 W, a mid bin of the published 610-635 W). Why typical, and
each value with its basis and source: `reference_site.json`.

| | Value | Basis |
|---|---|---|
| Size | 120.6 MWdc: 194,480 modules, 22,880 bays, 2,288 rows | published size; derived count |
| A row | 85 modules, bays 9, 8, 9, 8 ... (the owner's mix), 99.54 m | ours (published NX rows 78-89 modules) |
| Row pitch | 6.077 m (2.382 / 0.392); aisle 3.695 m | derived from the published GCR |
| Blocks | 44 (one an inverter station), 52 rows each, 4 columns x 11 bands (their size and land: "Land", below) | derived count; ours shape |
| Tracks | east-west corridors each as wide as what it serves needs (task 479; per corridor since task 482; bands paired back to back since task 491): the cell's corridor (the sixth from the south, where it stands) 20 m for its pad and door, serving the bands either side of it; four more that turn laden rovers into the bands either side of them (bands 0-1, 2-3, 6-7, 8-9) 19.5 m (two one-way lanes, each 3 m in from the row ends, and a laden turn into either band); one that turns them into one band (band 10, from its south end) 15.5 m; between the pairs, where the unserved row ends face each other, four gaps of 3.8 m that no rover drives along (Bomen as built's median gap between tracker ends); the two outer ones, which no route uses, none (the fence's 10 m beyond the row ends). Which corridor serves each band: `band_corridors`; each width with its basis: `corridor_widths_m` in `reference_site.json`. North-south roads 6 m (two lanes) | derived (task 479's turn and door geometry, Bomen's gaps), from the published 4 m tracks |
| Laydown | outside the south-west corner | ours |

**Land** (task 482), below. The layout is the never-moved cell's: a rule that moves the cell (compared in "The
cell's move"; the reference never moves it) stands it in every second corridor, so under such a rule those are
widened to the cell's corridor's width (`site_model.site_for`), the land that rule would need.

<!-- site_figures.py --write: begin land (from docs/site-figures/; do not edit) -->

`python3 site/site_land.py` at `074fc06+changes` (fingerprint `3ddeb8faba6ac74b`): the land of the reference's layout as `site_geometry.py` lays it out, against Bomen Solar Farm as built, **derived from Bomen's Work As Executed drawing** (Beon BOM-CIVIL-DWG-001 rev G, Work As Executed (SSD-8835-PA-4, 2020-04-17); measured by task 479's `docs/site-layout/land_479.py` into `docs/site-layout/bomen_as_built.json`). Land counted the same way at both: a row's land its length x the pitch, corridor land the row-end gaps x the pitch, road land the spacing between tracker lines beyond a pitch.

| | The reference (corridors 0 / 19.5 / 3.8 / 19.5 / 3.8 / 20 / 3.8 / 19.5 / 3.8 / 19.5 / 15.5 / 0 m, south to north) | Every corridor 20 m (the reference before task 482) | Bomen as built |
|---|---|---|---|
| Fence | 163.4 ha | 178.0 ha | 211.1 ha |
| Row land | 138.4 ha | 138.4 ha | 158.6 ha |
| Row-end corridors | 16.7 ha | 31.1 ha | 6.8 ha |
| North-south roads | 3.3 ha | 3.3 ha | 2.5 ha |
| Corridors and roads | **19.9 ha, 14.4 % of the row land** | 34.3 ha, 24.8 % | 9.4 ha, 5.9 % |
| Extra land against Bomen as built | **11.8 ha** (7.2 % of the fence; 9.7 MWdc at a fixed fence) | 26.2 ha (14.7 %; 21.5 MWdc) | |

The extra land is the corridor and road land beyond Bomen's 5.9 % of the row land: what the layout adds at a fixed capacity (at a fixed fence, the MWdc rows on it would hold). With all 5.6 ha of Bomen's 4 m access track counted as corridor or road (9.4 %, an upper bound) the reference's extra is 6.9 ha.

<!-- site_figures.py --write: end land -->

## The model

- **The cell.** It stands on a pad in a corridor. Bay *i* starts (tube in) when the cell is ready
  (bay *i-1*'s start + its cycle), it is not down, it is not moving, a rover is waiting at its
  door and the yard has the bay's parts; the bay leaves with its rover `one_bay_s` later. Each wait
  is recorded with its cause, in that order: fault, move, fleet, deliveries.
- **The rovers.** The free rover that has waited longest takes the next bay. Laden, it drives from
  the cell's door along the corridor (and a road, if the row is beyond its corridor) to the mouth
  of the aisle east of the row and along it to the bay's place; it places it (the record's
  seconds with the entry); unladen, it leaves under the bay to the aisle west of the row (the
  entry's seconds) and drives back to the cell's other door. Rest-to-rest legs at the field speed
  and acceleration, corners at √(1.0 m/s² x 3.29 m) at most.
- **Order (task 525).** Rows are built west to east inside a zone, the band south of the cell's corridor
  first. Each row is built **out from its drive both ways**, as its makers build it (run 416: NX Horizon
  sheet M-101, Trina Agile 1P, Arctech SkyLine): the drive stands at the row's centre (`layout`
  `drive_after_bays`, 5 of the 10 bays south of it), the first bay on each side goes onto the drive's
  torque tube adaptor, and then a bay a side in turn outward, the side toward the row's corridor first
  (the corridor the site file names for its band, `band_corridors`, task 491; without one, the band's end
  nearer the cell). Each bay's neck leads into the bay beside it toward the drive (or the drive), heading
  toward it, field placement's default since task 464. A bay waits for the bay its neck joins; the two bays
  onto the drive go one after the other, because the model draws no gap across the drive (the rows keep
  their length; the real 1.813 m gap at an NX drive is left out).
- **Who places a bay (task 525).** A rover places every bay, the row's ends included. How often it
  finishes a placement is field placement's measured rate at that place in the row, read from
  `field_placement/records/row_drive/` (`site_inputs.placing_rates`): each record's `counted N of 100`
  line, for interior bays (`int`), bays onto the drive on its north and south side (`drn`, `drs`) and
  the row's last bays (`end`). The record of the default heading is picked by a rule:
  `<place><modules>t.txt` (neck first, heading toward), else `<place><modules>lt.txt` (418's toward
  record of the 8, its grips mirrored to lead), else the same of the place's stand-in: the drive's south
  side as its north (418: the same draw for draw), the row end as an interior bay (418: `end9t` is `int9t`
  draw for draw). At this commit: interior 100 / 100 % (9 / 8: `int9t`, `int8lt`), onto the drive
  82 / 91 % (`drn9t`/`drs9t`, `drn8lt`), row end 100 / 100 % (`end9t`, `int8lt`). Whether a placement
  fails is drawn bay by bay from its own seeded stream. **A placement the rover fails** is finished by a
  person: the rover holds the bay where its try ended (the record's seconds a bay placed) and
  `placement_finish_s` more, 8 min (3 to reach it, 5 to seat the tube home or back a jammed end off and
  re-seat it; ours, 3-16 min) until the person signals the release; no machine. The fleet supervisor,
  who already walks out to stopped rovers, does it (about 3 a day, under a tenth of a shift; crew
  `placement_finisher`, none at the reference, one in the high case). A bay at the row's end toward its
  corridor reaches over where rovers cross that corridor: crossings within a bay's width and the gap of
  its aisle or the row's line (at the aisle's mouth or a cell's door) wait while it is held. **The figure
  counts every module**: each bay is placed by a rover, finished by a person where it fails. (Before task
  525 a row was built from its corridor's end and each row's first bay, 9.95 % of the modules, was set by
  a row-end crew of three with a telehandler, 10 min a bay, and left out of the figure: task 339.)
- **Where the cell stands and moves.** The site is cut into zones (a pair of bands either side of a
  corridor, and a width of rows); the cell stands at each zone's centre in that corridor; zones are
  built in a serpentine. A move starts once the last bay has left and takes the steps of
  `move_steps` (below, "The cell's move"), 4.17 h; the rovers drive to the new pad. Rules: **never**
  (the pad nearest the centre), **max200** (the widest zone keeping every laden drive within 200 m:
  26 rows), **best** (of never and zones of 208, 104, 52, 26 and 13 rows, each plain and with its
  moves timed to the daily stop, the one that builds the site soonest, chosen again for each case).
- **No work outside the window (task 375).** Under a daytime consent no work happens outside
  07:00-18:00 (S19, S20), and the consent keeps heavy vehicles to the standard hours: at the
  reference (`move_in_stop` 0) every step of a move takes working time, the best rule tries only
  plain zonings, and `site_model.run` refuses moves in the stop (`//site:site_test` holds it). At
  v54 the cell never moves at the reference (0 moves), so the rule moves no figure today.
- **Moves timed to the daily stop (task 339, R3; the night-work case only, `move_in_stop` 1).** The steps that need no cell power (3.42 h of
  the 4.17) go on through the 4 h stop between working days, worked by the move crew while the
  cell's operators are off and the site's power charges the fleet (ours); the powered steps (stow
  the arms, power on, the test bay) take working time. The zones' cuts inside each strip are moved
  by whole rows (`timed_sizes`, three passes, the best kept) so that the cell finishes a zone just
  before the day's end less the stow, and its move runs in the stop. A strip's last zone cannot be
  moved this way (its end is the strip's), so about half the moves keep their full time.
- **Deliveries.** A shuttle brings kits of 48 bays' parts (12 pallets, 48 tubes, 456 rails) from
  the laydown to the cell's yard (two kits), loading 20 min, unloading 20 min, 4.2 m/s; it leaves as
  soon as the yard has room for a kit.
- **Hours (task 375).** 9.11 working hours a day on average: the window of 07:00-18:00 every day
  but the 11 NSW public holidays (Goulburn River's approvals, S20; below, "Working hours and weather") less the
  weather's year average; the hours lost to the weather and the public holidays are averaged over
  the days (**the model has no calendar**: each day works 9.11 h), and the rest of the day (14.89 h) is
  the stop. The recordings show work from 07:00 to 16:07, the averaged weather and holiday stop to
  18:00, and the site closed from 18:00 to 07:00.
- **Stops and uptime (task 361).** The cell's uptime is derived from its causes, not assumed:
  after each bay it stops with its `failures_per_bay` (each a stop that needs a person, the
  scorecard's rates) for `cell_reset_min`, the time a person takes to clear it, plus its hardware's
  share (below, "Stops and uptime"). Each rover has its own `rover_uptime` (0.90, ours): after each
  trip it stops with 0.10 (`rover_stops_a_trip`), long enough that it is down 1 - 0.90 of its time.
  Draws from a fixed seed (splitmix64). `--uptime U` gives the cell and each rover one uptime instead,
  each cell stop then as long as makes the cell's share come out at *U* (the rule before task 361).
- **Traffic.** A rover drives only on lanes, aisles and the short pieces across a corridor between a
  lane and an aisle's mouth or the cell's door; never across a row. Every piece of a planned route
  holds its way (lane, aisle, road, junction, corridor crossing) for the time the rover's body is on
  it (a road lane also holds the block's edge aisle beside it, 1.5 m off, over the bands it passes: task 491, where a
  band served from its far end has rovers driving alongside it); plans are made one at a time and a plan that would bring two rovers closer than their half
  lengths and 1 m, or through each other, waits at its start (at the cell's door, or under the bay
  it just set). `site_check.py` checks the result independently from the record alone.

## The cell's move (task 339, R2)

Run 325's method (library `cell-mass-and-transport.md`, "Setting the platforms without a crane"),
step by step: `reference_site.json` `move_steps` (each step's hours, low and high, whether it needs
the cell's power, its basis); `move_hours` is their sum. No maker publishes a time for the whole.
The move crew (ours): two truck drivers with two tilt-bed trailers, two riggers, a surveyor with a
total station; lighting towers only in the night-work case. Both skids move at once.

| # | Step | h | low | high | Cell power | Basis |
|---|---|---|---|---|---|---|
| 1 | **stow arms**: arms to their transport pose, tools parked, the cell de-energised and locked out | 0.25 | 0.15 | 0.50 | yes | ours: the arms' own moves take seconds; the time is the checks and the lockout |
| 2 | **secure and disconnect**: transport locks on the arms, the magazines and racks emptied to the yard, site power, the cables between the skids and data disconnected and coiled | 0.75 | 0.50 | 1.50 | no | ours: two people; no figure published |
| 3 | **winch on**: each skid onto its own tilt-bed trailer, the two at once: back the trailer to the skid 10 min, tilt the deck 2 min, rig the winch line to the padeyes 5 min, pull about 13 m (the 6.1 m skid onto the 13.2 m deck and forward) at 8.5 m/min 1.5 min, level the deck and bring the axle forward 3 min | 0.36 | 0.21 | 0.72 | no | derived: pull: 13 m at the first-layer line speed of a 20,000 lb recovery winch, 28 fpm (S8; Landoll's options are 12,000-20,000 lb winches with 85 ft of cable, S9); the rest ours. Low 5+1+3+1.5+2 min, high 20+5+10+3+5 min |
| 4 | **chain down**: four chains and binders a skid, 3 min each, and a check | 0.25 | 0.15 | 0.40 | no | derived: four tiedowns (S10's minimum for heavy machinery, taken for a skid); 3 min a chain ours |
| 5 | **drive**: the longest move of the reference case, 658 m on the site's tracks at about 2 m/s (5.5 min), and backing the trailer onto the new pad's marks (10 min) | 0.25 | 0.15 | 0.50 | no | derived: distance from the model (the reference zones of 104 rows: moves 290-658 m); speed and backing ours |
| 6 | **winch off to the marks**: unchain (4 x 1.5 min), tilt, let the skid down the deck on the winch (13 m at 8.5 m/min), set its tail on the staked marks within about 100-150 mm (run 325), pull the trailer out | 0.33 | 0.20 | 0.60 | no | derived: line speed S8; the rest ours |
| 7 | **tape the lane**: the lane between the skids taped at both ends and across | 0.15 | 0.10 | 0.30 | no | ours: two people with a tape |
| 8 | **push screws to the posts**: each skid pushed against its two driven posts into 325's window (0 to +100 mm outward, +-50 mm along), the two skids at once | 0.25 | 0.15 | 0.50 | no | ours: travel at most about 150 mm a skid |
| 9 | **jacks then shims**: six jacks a skid raise it to height and level it to +-0.25 deg and +-20 mm (325's window), shims set and the jacks eased onto them, checked by total station: 12 points (six a skid) in three rounds at 28 s a point (17 min) and the jack work between | 0.75 | 0.50 | 1.50 | no | derived: survey time S11 (28 s a point without the AutoPole); rounds and jack work ours |
| 10 | **reconnect**: site power, the cables between the skids, data and the rivet supply | 0.33 | 0.20 | 0.60 | no | ours: the reverse of 'secure and disconnect' less the emptying |
| 11 | **power on**: energise, arms homed, controllers' self-tests, tool centre points checked | 0.25 | 0.15 | 0.50 | yes | ours: needs the cell's power |
| 12 | **test bay**: one bay through the cell (a cycle of 150 s at v54) and its check: rivets, module positions | 0.25 | 0.15 | 0.50 | yes | ours: needs the cell's power |
| | **The move** | **4.17** | 2.61 | 8.12 | | the sum; without cell power 3.42 / 2.16 / 6.62 h |

Published figures used: S8 (a 20,000 lb recovery winch's first-layer line speed, 28 fpm = 8.5 m/min),
S9 (Landoll 440/455 winch options, 85 ft of cable; the 6.5° load angle and 13.2 m deck from the
library), S10 (four tiedowns), S11 (28 s a staked point by total station), S12 (73 s a driven pile).
Before the move and off its path, not counted: the new pad's marks staked out and two posts a skid
driven by the move crew while the cell works. Against the old guess of 8 h the derived move is
4.17 h (2.61-8.12); its pulls, lifts and survey are minutes, and the hours are hand work (securing,
levelling, reconnecting), which is ours. **At the reference window no step runs outside it
(task 375):** the whole move, 4.17 h (2.61-8.12), takes working time, about half of a 9.11 h day.
(Under the 20 h window of tasks 339-371 the 3.42 h without cell power fitted the daily stop of
6.29 h; that rule is kept for the night-work case, `move_in_stop` 1.)

## Working hours and weather (task 375; the weather is task 358's, the study task 356's)

**The window (task 375).** The model works **07:00-18:00 every day except the 11 NSW public
holidays** (`reference_site.json` `hours_a_day` `windows` `reference`; 11 h a day, 77 h a week),
decided by the manager (C15, 2026-12-09) from task 373's study. Its basis:

- **Goulburn River Solar Farm** (SSD-33964533, conditions C17 and C19; DPHI letters PA-36 and
  PA-156, 2025-27; S20) was agreed 07:00-18:00 every day except public holidays, to 2027-03 and
  revocable: the best NSW solar precedent for longer hours.
- **Bomen's own consent** (SSD 8835, Schedule 3, condition 10; S19) allows Mon-Fri 07:00-18:00 and
  Sat 08:00-13:00 only, "unless the Secretary agrees otherwise"; Bomen was built with Saturdays to
  15:30 and no night work.
- **The ICNG** (Interim Construction Noise Guideline, DECC 2009; S21) keeps work outside the
  standard hours to strong justification, mainly public infrastructure. **No NSW solar build has
  been allowed night work.**

Before task 375 the model worked a 20 h window, 06:00-02:00 every day, which was ours and had no
basis. It is kept only as a labelled case, **"if night work were approved"**. **Public holidays are
averaged into the hours:** the model has no calendar, so each day works the year's average.

The model works the year-average hours the window and the weather leave: **9.11 h a day**
(`reference_site.json` `hours_a_day`, basis "derived", sources S15, S19-S21): the window's 10.669 h a
calendar day (11 h on the 354 days a year that are not public holidays) less the weather's
**14.60 %** at the proposed limits (1.56 h). Task 373 had 9.12 h (14.55 %) by the formula h = (77 x
52.18 - 121) / 365.25 x (1 - loss); the 0.01 h is its loss share rounded. Task 356's study
(`docs/site-weather/report.md`) found the weather from ten years (2015-2024) of hourly records at
Wagga Wagga AMO (the airport): NOAA ISD `94910099999` (mean wind, temperature, METAR thunder and
dust to 2022-06) and ERA5 gusts and rain (Open-Meteo archive). Its scripts are in `weather/`, and
one command fetches the public records again (no key, about 65 MB, not committed) and writes the
tables, `weather/tables.md` (A1 weather by month, A2 hours lost a day at the reference window, A3
start month, A4 the working windows) and `weather/start_month.csv` (hours banked by day from each
month's 1st):

```
site/weather/weather.sh [DATA_DIR]
```

`weather.py` reads the windows from `reference_site.json` (each day's hours, whether the public
holidays are off; task 375: they were hard-coded at 06:00-02:00); the 11 NSW public holidays are
computed for each year (Easter by the Gregorian rule, the dates themselves, no substitute days).
Rerun on 2026-12-09 for task 375, it first wrote the old tables byte for byte at the old window,
then these. `//site:weather_test` holds `hours_a_day` to table A4's reference row and to A2's year
at the proposed limits, and the windows of `reference_site.json` to A4's rows, reading the
committed table (never the raw records). An hour is lost when any limit is passed in it; the limits
are derived (no automated builder publishes one; the study's "Limits"):

<!-- site_figures.py --write: begin weather limits (from docs/site-figures/; do not edit) -->

`python3 site/site_sensitivity.py --weather` at `074fc06+changes` (each limit set's hours, table A2's year at the reference window; the best move rule chosen again; the change against the proposed limits; cell v67, fleet 10 at 2.0 m/s, 5.62 h worked a day, the cell's reset 4.08 min, its uptime 0.744):

| Limit set | Gust at 10 m | Rain | Thunder | Heat | Hours lost a day of the 11 h window (worst month / best) | Hours a day after the weather (the model works them less the mud days) | Modules a day | Site, days |
|---|---|---|---|---|---|---|---|---|
| stricter | 10 m/s | over 0.2 mm/h | the hour and the next | 35 degC | 3.30 (4.67 Jan / 2.01 Jun) | 7.47 | 754 (-17.7 %) | 232.4 |
| **proposed (the reference)** | **12 m/s** | **over 1 mm/h** | **the hour and the next** | **35 degC** | **1.61 (2.66 Jan / 0.79 Jun)** | **9.11** | **915** | **191.3** |
| looser | 15 m/s | none | the hour only | 40 degC | 0.40 (0.72 Nov / 0.09 Jun) | 10.28 | 1,030 (+12.5 %) | 170.0 |

<!-- site_figures.py --write: end weather limits -->

Hours worked
are the window's 10.669 h a calendar day x (1 - lost / 11). Dust stops every set. At the proposed
limits gusts take most of it (1.23 h of the 11 at 12 m/s), rain over 1 mm/h 0.24, heat 0.20,
thunder and dust 0.10 (each counted alone). Daylight loses a larger share than the 20 h window did
(14.6 % against 11.5 %): the afternoon's gusts and heat fall in it, the calm night does not.

**The working windows (task 375, R4).** The same command at each window of `reference_site.json`,
each with its own hours from table A4, its clock and its move rule:

<!-- site_figures.py --write: begin weather windows (from docs/site-figures/; do not edit) -->

`python3 site/site_sensitivity.py --weather` at `074fc06+changes` (each working window of `reference_site.json` with its own hours from table A4, its clock and its move rule; cell v67, fleet 10 at 2.0 m/s, 5.62 h worked a day, the cell's reset 4.08 min, its uptime 0.744):

| Window | Basis | Hours a week | Hours a calendar day | Lost to the weather | Hours a day after the weather (the model works them less the reference's mud days) | Modules the rovers set a day | Site, days |
|---|---|---|---|---|---|---|---|
| **07:00-18:00 every day, public holidays off (the reference)** | **Goulburn River's approvals (S20)** | **77** | **10.669** | **14.60 %** | **9.11** | **915** | **191.3** |
| Mon-Fri 07:00-18:00, Sat 08:00-13:00, public holidays off: the consent as written | Bomen SSD 8835 Sch 3 C10 (S19) | 60 | 8.319 | 14.32 % | 7.13 | 720 (-21.4 %) | 243.3 |
| **If night work were approved:** 06:00-02:00 every day (the old 20 h window, ours; its move steps in the stop) | none in NSW (task 373) | 140 | 20.000 | 11.46 % | 17.71 | 1,759 (+92.2 %) | 99.6 |

<!-- site_figures.py --write: end weather windows -->

History, not rerun: the night-work case was 2,525 before task 400 (the roaming technician's 4.6-min reset),
and 2,651 at the 20 h window at v54 and the 3.6-min reset (`main` before task 375). Task 373 had 1,042 for the
consent as written and 1,336.5 for the reference, at v53 and the 3.6-min reset.

**The start month** (the reference case's year average unchanged; a view of the weather record, not of the
model's run: the model keeps the year's average hours). The weather is not even over the year: January loses the
most of the window, June the least (table A2, in the limits' table above), and mud holds the ground through a
wet winter. Task 478: what a builder plans by is the days a start takes in a typical year and in a wet and a dry
one, so the figure and table below bank the reference case's working hours from the 1st of each month as each
weather year 2015-2023 allows on its own (`site_start_years.py`, from `weather/day_hours.csv`, each calendar
day's hours worked at the proposed limits less the mud's), written on `main` by the publish job
(`site_figures.py --run start`) and held to the tree by `site_figures.py --check`.

<!-- site_figures.py --write: begin start years (from docs/site-figures/; do not edit) -->

![Simulated: days to build the reference site by the month it starts, each weather year 2015-2023 (the median a point, the years' range a bar, the year average a line)](../docs/site-figures/start_years.svg)

`python3 site/site_start_years.py` at `074fc06+changes` (fingerprint `fa7193bae7ae48e9`; a simulation, the figure above and this table): the days to build the site from the 1st of each month in each weather year 2015-2023, each start banking the reference case's 1,075 working hours (191.3 days at the year's 5.62 h, cell v67, 916 modules a day) as that year's own weather, mud and public holidays allow (`weather/day_hours.csv`); the median, shortest and longest of the 9 years, and the day a start on the 1st of the month in 2027 finishes in the median year:

| Start (1st of) | Median year, days | Shortest (start year) | Longest (start year) | Finish in the median year, a start in 2027 |
|---|---|---|---|---|
| Jan | **150** | 128 (2018) | 362 (2022) | 30 May 2027 |
| Feb | **235** | 121 (2018) | 344 (2022) | 23 Sep 2027 |
| Mar | **236** | 137 (2018) | 351 (2022) | 22 Oct 2027 |
| Apr | **245** | 139 (2018) | 350 (2022) | 1 Dec 2027 |
| May | **231** | 138 (2018) | 337 (2022) | 17 Dec 2027 |
| Jun | **229** | 143 (2018) | 306 (2022) | 15 Jan 2028 |
| Jul | **214** | 133 (2018) | 276 (2022) | 30 Jan 2028 |
| Aug | **190** | 139 (2018) | 245 (2022) | 6 Feb 2028 |
| Sep | **159** | 135 (2023) | 214 (2022) | 6 Feb 2028 |
| Oct | **154** | 147 (2015) | 190 (2020) | 2 Mar 2028 |
| Nov | **153** | 138 (2016) | 167 (2019) | 1 Apr 2028 |
| Dec | **145** | 124 (2022) | 368 (2021) | 23 Apr 2028 |

The banks count the award's breaks as the model does (worked hours of the window; covered, they lengthen the cell's stops, so their cost is in the modules a day): over 2015-2024 `weather/day_hours.csv` averages 5.632 h a calendar day against the model's 5.62 h, and banked at that average the 1,075 hours take 190.9 days, the model's 191.3 (-0.2 %).

<!-- site_figures.py --write: end start years -->

<!-- site_figures.py --write: begin start years prose (from docs/site-figures/; do not edit) -->

In a typical year (the median of the nine weather years) the reference site takes **145 days** from a December start and **245** from an April start, against the model's year average of 191.3. The weather year moves it more than the month does: the slowest start took **368 days** (Dec 2021, a wet year's mud holding the rovers off the ground) and the quickest **121** (Feb 2018). A builder with a date to keep should plan on the longest year, not the median: a November start, at most **167 days** in these years, is the surest, while a December start, the quickest in a typical year, took 368 in 2021.

<!-- site_figures.py --write: end start years prose -->

Beside it, labelled, the same figure for the US case (task 472's, "A US case" below), a drier site.

<!-- site_figures.py --write: begin us start years (from docs/site-figures/; do not edit) -->

![Simulated: days to build the US case, a second case, not the reference, by the month it starts, each weather year 2015-2023 (the median a point, the years' range a bar, the year average a line)](../docs/site-us/fifth_standard_start_years.svg)

**A second case, not the reference.** Simulated: a site laid out like Fifth Standard Solar (Fresno County, California, USA; built by others), worked by daylight within its permit's construction hours. No public record shows anyone installing modules at night. ("A US case" below.)

In a typical year it takes 193-247 days by start month (the reference's 145-245), and 168-317 across the years and months (the reference's 121-368): its mud takes 13 % of the hours worked.

`python3 site/site_start_years.py --site site/sites/fifth_standard.json` at `074fc06+changes` (fingerprint `26793593db7a2891`; a simulation, the figure above and this table): the days to build the site from the 1st of each month in each weather year 2015-2023, each start banking the US case's (its permit by daylight, the mud at its mid threshold) 1,791 working hours (218.1 days at the year's 8.21 h, cell v67, 1,341 modules a day) as that year's own weather, mud and public holidays allow (`sites/fifth_standard.day_hours.csv`); the median, shortest and longest of the 9 years, and the day a start on the 1st of the month in 2027 finishes in the median year:

| Start (1st of) | Median year, days | Shortest (start year) | Longest (start year) | Finish in the median year, a start in 2027 |
|---|---|---|---|---|
| Jan | **223** | 168 (2015) | 270 (2017) | 11 Aug 2027 |
| Feb | **205** | 171 (2015) | 239 (2017) | 24 Aug 2027 |
| Mar | **203** | 172 (2015) | 220 (2023) | 19 Sep 2027 |
| Apr | **193** | 181 (2015) | 212 (2022) | 10 Oct 2027 |
| May | **196** | 184 (2015) | 233 (2022) | 12 Nov 2027 |
| Jun | **211** | 194 (2015) | 317 (2022) | 28 Dec 2027 |
| Jul | **242** | 200 (2020) | 307 (2022) | 27 Feb 2028 |
| Aug | **247** | 196 (2017) | 293 (2022) | 3 Apr 2028 |
| Sep | **240** | 191 (2017) | 279 (2022) | 27 Apr 2028 |
| Oct | **235** | 192 (2020) | 267 (2022) | 22 May 2028 |
| Nov | **238** | 188 (2020) | 282 (2022) | 25 Jun 2028 |
| Dec | **246** | 180 (2020) | 285 (2022) | 2 Aug 2028 |

The banks count the award's breaks as the model does (worked hours of the window; covered, they lengthen the cell's stops, so their cost is in the modules a day): over 2015-2024 `sites/fifth_standard.day_hours.csv` averages 8.212 h a calendar day against the model's 8.21 h, and banked at that average the 1,791 hours take 218.1 days, the model's 218.1 (+0.0 %).

<!-- site_figures.py --write: end us start years -->

The table below is the earlier view (task 358): the day the years' mean bank (`weather/start_month.csv`) reaches
the same hours from each start, against the year average.

<!-- site_figures.py --write: begin start month (from docs/site-figures/; do not edit) -->

`python3 site/site_sensitivity.py --weather` at `074fc06+changes` (days to build the site from the 1st of each month at the proposed limits, banking the reference case's 1,075 working hours (191.3 days at 5.62 h) as each start's weather and public holidays allow, from `weather/start_month.csv`; cell v67, fleet 10 at 2.0 m/s, 5.62 h worked a day, the cell's reset 4.08 min, its uptime 0.744):

| Start (1st of) | Days to build the site | Against the year average (191.3) |
|---|---|---|
| Jan | 156.4 | -34.9 (-18 %) |
| Feb | 214.1 | +22.8 (+12 %) |
| Mar | 230.3 | +39.0 (+20 %) |
| Apr | 242.0 | +50.7 (+27 %) |
| May | 240.6 | +49.3 (+26 %) |
| Jun | 234.6 | +43.3 (+23 %) |
| Jul | 218.1 | +26.8 (+14 %) |
| Aug | 195.8 | +4.5 (+2 %) |
| Sep | 171.7 | -19.6 (-10 %) |
| Oct | 160.5 | -30.8 (-16 %) |
| Nov | 151.1 | -40.2 (-21 %) |
| Dec | 144.7 | -46.6 (-24 %) |

The quickest start is Dec, 144.7 days; the slowest Apr, 242.0: the start month moves the build by -24 % to +27 % of the year average.

<!-- site_figures.py --write: end start month -->

Since task 467 the bank holds no hour lost to mud either (an hour over A5's mid threshold), and a build spans
most of a year, so each start meets most of the year's weather and mud: a start in the dry months runs into the
next winter's wet ground, a start in late spring finishes before it. The mean bank's days are interpolated
between whole days of the years' mean banked hours (`weather/start_month.csv`); the years' own days above are
whole days, the finishing day counted, as table A3's. With mud the years part widely, so the mean bank hides the
spread a builder plans by: table A3 (at the study's 1,090 hours) shows the mean of the years' days up to 54 days
longer than the day the mean bank reaches the hours (January, December); `//site:weather_test` holds
start_month.csv to A3's first column within 1.5 days.

## Mud days, the award's breaks and the first weeks (task 408)

Study 406 (report only) checked the site-level constraints against outside sources and found three that every real
site loses and the model did not count; the manager decided to count them (C15, 2026-12-09). Each is an input of
`reference_site.json` (`operations`) with its basis, sources and low and high:

- **Mud hours** (`mud_days`, derived; task 467 on tasks 465, 466 and 469, replacing 408's rule of the day after a
  day of at least 10 mm of rain): an hour of the window is lost when ERA5-Land's hourly 0-7 cm soil moisture at the
  site's cell is above 0.293 m3/m3, unless the weather's limits already stop it. Derived by `weather/weather.sh`
  from the same Open-Meteo archive as the hours (table A5 of `weather/tables.md`, 2015-2024). The threshold is the
  laden rover's 50-pass vehicle cone index by the NRMM method (75.7 psi, WES TM 3-240), turned into a moisture limit
  of 23.7 % by weight by the remoulded cone index of a lean clay (CL, CRREL SR04-1) and into ERA5-Land's scale at
  Bomen's mapped soil (SLGA); low and high loss are that chain's error against OzNet's clay stations, 0.313 and
  0.271 (sources S27-S32 of `reference_site.json`). The hinges: the topsoil read as CL (a CH clay's relation
  gives a loss near 0), field capacity by weight (27.3 %) above the strength-limit moisture (23.7 %), and the
  rover's floor at 50 passes (one pass would give about 10 %). The one observed day, Bomen's boreholes of
  15/07/2024 logging the topsoil "soft", is called mud at this threshold. The model works
  `hours_a_day x (1 - mud_days)`, and the crew is paid in mud hours. Benban's own weather
  (`sites/benban_16_2.weather.md`, table B4) gives it none (desert; its table keeps 408's rain rule).
  The US case (`sites/fifth_standard.json`, task 472) takes its own by this method at its own topsoil (table B5).
- **The award's breaks** (`breaks`, `break_cover`; MA000020 cl. 18.1, 18.3(a), 16.11(b), S25): a 30 min meal break,
  a 10 min rest break and two 5 min washing times a person a day. At the reference they are staggered: the
  technician based at the cell covers the attendant's breaks and the attendant the technician's, with no added
  person (cl. 18.1 allows staggered meal breaks by agreement). The loss is what the model gives with one of them
  away: each stop of the cell lasts longer on average (with the attendant away the technician walks to it and makes
  the try; with the technician away an escalation waits for the break's end). Uncovered (`--breaks uncovered`, a
  labelled case, never the reference): nobody at the cell, which builds until its first stop and stands to the
  break's end.
- **The first weeks** (`ramp_start_rate`, `ramp_days`, ours): the system's rate rises linearly from 0.63 of its full
  rate to the full rate over 21 working days (Kiewit's piling crews at Yellowbud, 95 to 150 piles a crew-shift;
  learning curves, Thomas et al. 1986; S26); no robotic installer publishes its ramp. The days lost are added to
  the build's days, so the figure stays the average over the whole build; the films' clock does not show them.
- **Piling runs ahead** (`piling_crews`, stated, not modelled): two piling crews drive the piles ahead of the system
  and it never waits for a pile; with one crew at 150 piles a shift the piles would bind (study 406: about 22 % lower).

<!-- site_figures.py --write: begin losses (from docs/site-figures/; do not edit) -->

`python3 site/site_sensitivity.py --losses` at `074fc06+changes`, the reference case otherwise (cell v67, fleet 10 at 2.0 m/s), the best move rule chosen again; each loss moved alone:

| Loss | Case | Mud days, share of the hours worked | Hours worked a day | A stop's minutes added by the breaks | The breaks' share of the hours | Days lost to the first weeks | Modules the rovers set a day | Against the reference | Days for the site |
|---|---|---|---|---|---|---|---|---|---|
| **All three (the reference)** | **the reference: mud mid, breaks staggered and covered, ramp mid** | **38.30 %** | **5.62** | **0.25** | **0.00 %** | **3.9** | **915** |  | **191.3** |
| None of the three | none of the three (the figure before task 408) | 0.00 % | 9.11 | 0.00 | 0.00 % | 0.0 | 1,537 | +67.8 % | 114.0 |
| Mud days | low: soil moisture 0-7 cm over 0.313 m3/m3 (29.06 %) | 29.06 % | 6.46 | 0.25 | 0.00 % | 3.9 | 1,049 | +14.6 % | 166.9 |
| Mud days | high: soil moisture 0-7 cm over 0.271 m3/m3 (47.35 %) | 47.35 % | 4.80 | 0.25 | 0.00 % | 3.9 | 784 | -14.3 % | 223.3 |
| Mud days | left out | 0.00 % | 9.11 | 0.25 | 0.00 % | 3.9 | 1,466 | +60.1 % | 119.5 |
| The award's breaks | uncovered: both away together, nobody clears a stop (a case, not the reference) | 38.30 % | 5.42 | 0.00 | 3.53 % | 3.9 | 896 | -2.1 % | 195.5 |
| The award's breaks | left out | 38.30 % | 5.62 | 0.00 | 0.00 % | 3.9 | 928 | +1.4 % | 188.6 |
| The first weeks | low: from 0.8 over 7 days | 38.30 % | 5.62 | 0.25 | 0.00 % | 0.7 | 931 | +1.7 % | 188.1 |
| The first weeks | high: from 0.5 over 42 days | 38.30 % | 5.62 | 0.25 | 0.00 % | 10.5 | 885 | -3.3 % | 197.9 |
| The first weeks | left out | 38.30 % | 5.62 | 0.25 | 0.00 % | 0.0 | 934 | +2.1 % | 187.4 |

Together the three take 622 modules a day (40.5 %) from the figure without them (1,537).

<!-- site_figures.py --write: end losses -->

## Stops and uptime (task 361)

Until task 361 the cell and each rover had one assumed uptime, 0.85 (ours, no basis): each stop was
as long as made the share come out at 0.85, a 2.4-min stop at line K. Runs 357 and 364 found that
hardware costs the cell under 1 %; what sets its uptime is its many small stops (the scorecard's
`failures_per_bay`, each a stop that needs a person: `rover_cell/scores/rates.json`) times how long
a person takes to clear each. The model now counts the cell's downtime from those causes:

- **Process stops.** After a bay that fails (probability `failures_per_bay`, read from the chosen
  version's scorecard as before: 0.1657 a bay of 9, 0.1494 a bay of 8 at v55, 3.99 stops an hour at
  the bay of 9's 149.62 s) the cell stands for `cell_reset_min`, **4.08 min** (task 400, the
  technician based at the cell): an attendant within ~30 m of the cell tries first and clears a stop
  in 2 min (S16 Vorne: minor stops "a minute or two"; S17 Chalmers 2025: micro-stops up to 2 min);
  **26 %** of stops need the site's technician (task 372's share by failure mode, S22: 12.9-38.7 %
  across the modes' weights, which are ours; the hinge is the rivet's "mandrel stuck in jaws").
  An escalated stop is billed the attendant's 2-min try plus the technician's time (the manager's
  decision, C15, 2026-12-09).
- **The technician is based at the cell** (study 395, landed by task 400; no added person: the
  crew's technician, whose daily checks, spares and rover repairs are already at the cell, where
  every rover returns each trip). A roaming technician takes 10 min (7-12: S17 Chalmers 2025, Nyholm
  & Persson, 7-12 min; Alaka et al. 2025 7.9 min; both published times include the response), which
  splits as call and response **3.0** (1.5-5.0, ours: a walk across the site at 1.27-1.46 m/s,
  Bohannon 1997), diagnosis 1.5, repair 4.0 and restart 1.5 (GAV 8000 manual pp. 54, 86-87). Based at
  the cell the response is **0.75 min** (a 30 m walk and making the current job safe). The technician
  is away repairing a rover in the field **3.5 %** of the working time (1.8-19.1 %, ours), and an
  escalation that finds them away waits 3.2 min more: 0.75 + 1.5 + 4.0 + 1.5 + 0.035 x 3.2 = 7.86 min,
  2 + 0.26 x 7.86 = 4.04 (mid); landed **2 + 0.26 x 8.0 = 4.08 min**, rounded to the conservative side
  because the response and the time away are ours (395's low / high 3.46 / 4.50, in the table below).
  One operating rule: **the cell's escalations come before a rover repair.** Before task 400: the
  technician roaming the site, 2 + 0.26 x 10 = 4.6 min (task 375); before task 375: 3.6 min, 0.8 x 2 +
  0.2 x 10 with a share of 20 % that was ours and no try billed (run 364). Automatic retries are not
  counted: the scorecard's rates count only stops that need a person, and no source publishes the
  share retries clear. Not landed: 395's early call (the attendant calls at once on fault codes that
  always escalate), whose share is ours.
- **Hardware.** `cell_parts.csv`: the cell's parts in series at line L (9 arms, their controllers
  and cameras, the rivet guns and supply units, nutrunners, vacuum pumps, the compressor, the PLC
  and safety, site power), each with its count, MTBF (the arms' from makers' published 40,000-100,000 h,
  S18; the rest ours), repair time and the spares kept on site. q = sum(count x MTTR / MTBF) =
  **0.00603 h down a working hour** (A 0.994; the arms 0.00144). The share is carried on the process
  stops (each stop longer by q x cycle / failures a bay, about 5.6 s), so its expected downtime is
  counted without drawing rare long repairs. Without a spare reducer or motor an arm waits about two
  weeks (~6.7 % of hours, run 357): the spares are part of the reference.
- **The cell's uptime, derived:** A = 1 / (1 + q + failures a bay x reset / cycle), for each bay type and
  over the site's bays: `site_run.py` prints it on its `uptime:` line ("The figures at this commit", below;
  the reset table above gives it at each reset). History, not rerun: 0.769 at 4.6 min before task 400, 0.809
  at 3.6 before task 375.
- **Rovers:** `rover_uptime` 0.90 (ours, run 357: hardware q 0.00805, masts dominate; process stops
  0.10 a trip, `rover_stops_a_trip`, with 15 min to reach and reset a rover), separate from the cell's.
  Moving it moves the figure little (the assumptions' table, below).

**The reset time is the lever.**

<!-- site_figures.py --write: begin reset (from docs/site-figures/; do not edit) -->

`python3 site/site_sensitivity.py --reset` (4.08, 4.6, 3.46, 4.5, 3.6, 1, 10) and `python3 site/site_run.py --reset 2.0` / `5.0` at `074fc06+changes`, the reference case otherwise (cell v67, fleet 10 at 2.0 m/s, 5.62 h), the best move rule chosen again:

| Who clears a stop | Reset | The cell's uptime | Modules the rovers set a day | Days for the site |
|---|---|---|---|---|
| An attendant at the cell, few escalations | 1.0 min | 0.906 | 1,102 (+20.4 %) | 158.9 |
| An attendant at the cell, 2 min | 2.0 min | 0.846 | 1,033 (+12.9 %) | 169.5 |
| Study 395's low: the technician at the cell, response and time away at their low | 3.46 min | 0.771 | 948 (+3.6 %) | 184.7 |
| Before task 375: an attendant, 20 % escalated, no try billed | 3.6 min | 0.765 | 941 (+2.7 %) | 186.2 |
| **Reference: an attendant tries first, 26 % escalated to the technician based at the cell (2 + 0.26 x 8.0 min)** | **4.08 min** | **0.744** | **915** | **191.3** |
| Study 395's high: the technician at the cell, response and time away at their high | 4.5 min | 0.726 | 895 (-2.2 %) | 195.7 |
| Before task 400 (the former reference): the technician roaming the site (2 + 0.26 x 10 min) | 4.6 min | 0.722 | 890 (-2.8 %) | 196.8 |
| A person resets it (357's middle case, ours) | 5.0 min | 0.706 | 871 (-4.8 %) | 201.0 |
| No attendant: a roaming technician | 10.0 min | 0.553 | 691 (-24.5 %) | 253.0 |

Each minute a stop takes costs about 51 modules a day (6 %) near the reference (3.6 to 4.5 min).

<!-- site_figures.py --write: end reset -->

What staffs it:
**one attendant at the cell every shift** (the crew's `cell_attendant`, "The crew"), standing within
~30 m so that a stop is cleared in about 2 min, with the shift's technician, based at the cell since task 400, for
the escalations.
Without the attendant the figure falls by about a fifth (the table's 10-min row). Every cut the rover cell
makes to its failures a bay reaches the site figure by itself (the levers' table below, "rover-cell: failures a
bay -20 %"). The cheapest lever task 372 found is a spare rivet head swapped tool-free (-0.70 min, about +3.4 %,
the rover cell's study, not rerun). The cell's hardware is small beside the stops: its row "The cell's hardware
downtime" in "Assumptions of ours" below, halved and doubled.

## The crew (task 347)

`reference_site.json` `crew`: the people one working system needs on the site, by trade, each with
its number, its low and high case, its basis and what it scales with (every number ours; the
published figures behind them are its sources S13, run 335's study, and S14, the published resets
of runs 357 and 364). `site_crew.py` does the arithmetic; `site_run.py` prints it beside the figure.

| Trade | Who | Reference | Low | High | Scales with | Counted in |
|---|---|---|---|---|---|---|
| cell feeding | yard hand | 1 a shift | 1 | 2 | shift | the system's |
| pallet and feed delivery on site | delivery | 2 a shift | 1 | 2 | shift | the system's |
| cell supervision and recovery from faults | cell attendant | 1 a shift | 1 | 1 | shift | the system's |
| cell supervision and recovery from faults | technician, based at the cell (task 400) | 1 a shift | 0 | 1 | shift | the system's |
| cell supervision and recovery from faults | shift lead | 1 a shift | 0 | 1 | shift | the system's |
| rover fleet supervision | fleet supervisor | 1 a shift | 1 | 2 | fleet (one for each 10 rovers) | the system's |
| placements the rovers fail, finished by hand (task 525; was the row-end crew of 3, task 339) | placement finisher | 0 a shift (the fleet supervisor finishes them) | 0 | 1 | shift | others' |
| moving the cell | move crew | 5 a move | 4 | 6 | move | the system's |

- **One shift a day, 07:00-18:00, every day, the crew rotated (task 375).** People a shift are
  the people of the one 11 h shift a day of the reference window. Covering 7 days lawfully means
  rotating the crew: 77 h a week a position over 38 ordinary hours a person is about 2 people on the
  payroll a position (docs/site-cost). Rotation changes the head count, not the person-hours.
- **People a shift are paid the whole 11 h window, the weather's stops and the public holidays
  included** (tasks 371, 375; `reference_site.json` `crew` `paid`): person-hours = people a shift x the
  record's working hours (its `working_s`: days x `hours_a_day`, 9.11 h) x paid / worked hours a day
  (11.00 / 9.11). Basis (published): the Building and Construction General On-site Award 2020
  (MA000020), clause 24.7, the award for on-site construction workers in Australia (Bomen, NSW): a
  worker stood down by inclement weather (24.2: rain, high wind, extreme heat, dust) is paid the
  ordinary rate for ordinary hours, up to **32 hours in any 4 weeks**. A rostered worker has 152
  ordinary hours in 4 weeks; the weather takes 1.56 of each 11 h on the year's mean, 152 x 1.56 / 11 =
  **21.5 h** a period, under the 32 h. **January's stop (2.66 of 11 h, table A2) takes 36.8 h, over
  the limit:** about 5 h of January's stop in 4 weeks would go unpaid, which the year's mean (the
  model's only weather) does not show; the paid hours are overstated by under 1 % over the year.
  The limit would bind above 32 / 152 x 11 = 2.32 h a day on the mean; `site_crew.py` pays the stop
  up to it. The 11 public holidays are off and paid (the National Employment Standards), averaged in
  at 0.33 h a day. Ours: every shift hour is an ordinary hour of a rostered worker (24.11 pays no stop
  in overtime) and nobody is sent home (24.13). The award's rates for overtime and weekends weigh
  dollars, not hours: they are in docs/site-cost (1.403 paid hours an hour worked). Tasks 371-374
  paid the 20 h window (17.71 h worked); tasks 347 and 358 counted the hours worked only, which
  flattered modules a person-hour
  by 12.9 %. The **move crew** works each move's hours
  (`move_hours`, 4.17 h) and 1 person-hour of prep a move (the new pad staked out, the skids' posts
  driven): person-hours = the record's `moves` x (people x `move_h` + prep). The cell's attendant runs
  the move's powered steps on shift. Outside the window nobody works (task 375).
- **Modules a person-hour, the system's own work:** the modules the rovers place (every module since
  task 525) over the system's crew (all but the others'). **Everything the site gets from the system:**
  all the site's modules over everyone in the table. Both are simulated.
- **The cases:** low takes each trade's fewest (the feeders' driver also loads, no technician or lead
  of the system's own, four to move); high each trade's most (two yard hands, two watching the fleet, a
  placement finisher, six to move). Each trade's `how` says why.
- **Left out** (the project's objectives; library `field.md`): piles and their setting, electrical
  work, the fastening of the tubes' joints after placing, commissioning. No wage or cost is modelled.
- **The bar** (claimed, by the makers or the press, S13): by hand 11-15 modules a person-hour; Maximo
  24, Luminous 37.5; Gritt claims 3,000-4,000 panels a day for 8 people (375-500 a person a day; its
  hours are not published).

The lines `site_run.py` prints for the crew are in "The figures at this commit" below.

<!-- site_figures.py --write: begin crew (from docs/site-figures/; do not edit) -->

**At this commit** (`python3 site/site_run.py` at `074fc06+changes`: paid over the 11 h window, cell v67, the cell's reset 4.08 min, 915 a day): the system's own work gives **11.8** modules a paid person-hour, **below** the robot-assisted crews' claimed 24 (Maximo) and 37.5 (Luminous), inside the 11-15 by hand; the low crew (4 a shift) gives 20.6, the high (9) 9.2. Over everyone, **9.2** (7.1-15.3), below the 11-15 by hand.

<!-- site_figures.py --write: end crew -->

History, not rerun: before task 400 (the technician roaming, 1,299 a day) the two rates were 16.9 and 13.1;
at the 20 h window they were 18.9 and 14.7 at v54, 18.5 and 14.4 at v53 (task 371): the daylight window pays
11 h for 9.11 worked, 83 %, where the 20 h window paid 20 for 17.71, 89 %; task 347's 24.4 was at 3,469 a day.
Run 335's 59.5 a feeder-hour counted the 3 feeders only.

What this crew and the system cost, by trade, and their cost a watt beside the cost by hand (internal
only): [`docs/site-cost/README.md`](../docs/site-cost/README.md) (task 366; task 375 repriced it at the daylight window with the award's weights), computed from this model's run.

## The record

JSON lines (gzipped if the path ends `.gz`), one object a line, keys sorted. Times are working
seconds from the first bay (day *d* is [*d H*, (*d*+1) *H*), *H* = hours a day x 3,600; between days
the site stands still). Positions in metres, x east, y north, origin the south-west corner of the tracks.

| `type` | Fields |
|---|---|
| `header` (first) | `format` "site-record 1", `rule`, `rows_per_zone`, `move_in_stop`, `move_h` (hours a move), `zone_sizes` (each strip's zone widths in building order when the cuts are timed; null otherwise), `params` (every operation value, `work_starts_h` among them), `version` (the cell), `inputs` (files read), `commit` (the tree's, 7 characters; "+changes" when the model or an input differs from it; "unknown" outside git), `case` (the params that differ from the reference case; `{}` for it), `site` (`name`, `module_w`, `latitude_deg`, `start_date`), `clock`, `cell`, `placing`, `rover` (the values read), `time`, `geometry`: `width_m`, `height_m`, `pitch_m`, `row_length_m`, `module_m`, `row_bays`, `bay_offsets_m` (bay centres from a row's south end), `bay_length_m`, `blocks` (`columns`, `bands`, `rows_each`, `x0`, `y0`), `corridors_y`, `corridor_width_m` and `lane_offset_m` (one width for every corridor, the second sites') or `corridor_widths_m` and `lane_offsets_m` (each corridor's, south to north, the reference's since task 482; null: no lanes), `roads_x`, `road_width_m`, `cell_pad_m`, `laydown` |
| `row` | `row` [column, band, index], `x` (its line), `y0`, `y1`, `station` the pad it is built from [x, corridor] |
| `cell` | `t`, `x`, `y`, `state` "standing" or "moving" (then `path` and `until`) |
| `rover` | `rover`, `trip` "cell" (through the cell), "out" (laden, ends with the entry and the placing), "back", "relocate", `laden`, `modules`, `points` [[t, x, y], ...]: linear between points; between two trips the rover stands where the first ended |
| `bay` | `row`, `k` (bay in the row from its south end), `modules`, `x`, `y` (its centre), `built` (left the cell), `set` (released), `rover` (that carried it), `station`, `place` (`interior`, `drive_north`, `drive_south`, `row_end`; task 525), `by` ("rover", or "rover, finished by a person" when its placement failed) |
| `wait` | `who` ("cell" or "rover:N"), `t0`, `t1`, `cause`: cell "fleet", "deliveries", "move", "fault"; rover "queue at the cell", "traffic", "row order", "fault" |
| `delivery` | `t0` (shuttle leaves the laydown), `t1` (kit in the yard), `bays`, `pallets`, `distance_m` |
| `day` (before the summary) | `day` (working day from 0), `date`, `sunrise_h`, `sunset_h` (local solar time at `latitude_deg`; `site_clock.py`), one a day from `start_date` |
| `summary` (last) | the figures |

Working day *d* starts at `work_starts_h` (07:00, the reference window's start, task 375) of its
day line's date; the site stands still for the 24 - *H* hours after it: the window's last
`window_h` - *H* hours (16:07 to 18:00, the weather's and the public holidays' stop, averaged; the
films say so) and then outside the window (18:00 to 07:00, "site closed"). No work of the model
falls outside the window (`move_in_stop` 0, "The model"). The latitude (-35.06, Bomen) and the start
date (2019-06-01, the published month) set only the daylight the films show.

## The films (task 334)

```
tools/video/site_film.sh
```

makes a fresh record of the reference case at the commit checked out (refused while `site/` or an
input has uncommitted changes) and one of the table's case where the cell is the limit (fleet 15 at
2 m/s), checks the first with `site_check.py`, and writes, from the records alone
(`site_film.py`): `docs/site/site.gif` (the whole build from above, 720 px, the README's),
`docs/site/site_close.gif` (a few rows next to the cell over 2 h of working time, the window the
record itself picks: the cell standing still, the bays set closest to it; the README shows it
below the first), the four frames
`site_frames.png` beside them (for review; not committed, since `.gitignore` keeps
`*.png` out of `docs/site/`) and `docs/site/site.json` (what they show and the last frame's
counters); the README's site section follows from `site.json` on `main` (the publish job's
`tools/evolution/pages.py write`, task 450). About 2 min; ffmpeg and DejaVu Sans Mono; raw frames under `$V`
(default `~/video`).

The films in `docs/site/` were remade by `tools/video/site_film.sh` at task 400 (commit e93f8ba on its
branch, the site model as landed; the reference case, and fleet 15 for its figure, of which no film is kept). What each shows is in
`docs/site/site.json`, written from its record, and in the root README's site section (`pages.py write`); their
counters count every module set (the films before task 525 a row-end crew's too); they name their commit. Their clock shows work from 07:00, the
cell "stopped" at the end of each day's hours worked for "weather, mud days, holidays (averaged)", then "site closed 18:00-07:00 (working
window)". `docs/site/site.json` carries the crew (`site_crew.py`) and the window for the README's
site section.

Every frame is the record played back: each bay drawn when the record sets it (bright for that
frame), each rover where its trip puts it (orange carrying a bay), the cell on its pad and along
its moves, night where the day lines put it, and the counters (modules, MWdc, bays, day and hour,
the cell's state) read from the record at that time. The run's figures (modules a day, days) are
its summary's; the speed-up is the film's. From above the rovers and the cell are drawn larger than
they are (a rover is under a pixel); rows closer than 3 pixels apart (the GIF) are drawn as solid
strips their pitch wide. Close by everything is to scale. `//site:site_test` checks that the last
frame's counters are the record's totals.

## Checks

`//site:site_test`: the same inputs give the same record; the modules placed equal the site's;
`site_check.py` finds nothing on a small site and on crowded cases; changing the tree's cell or
rover changes the figure; the 200 m rule holds; head-on traffic in an aisle is caught; the
rover-placed modules are the site's, a bay is built and set after the bay its neck joins, only the
bays onto the drive fail at today's rates and a person finishes each, and with every drive bay placed
none is finished and the build is no longer (task 525); the reference window refuses a move step outside it (task 375); with `move_in_stop` 1 a move's unpowered steps run through the stop, timed zones build the site no later
than plain ones and their record passes `site_check.py` (R3); the crew's trades sum to the crew a shift, its person-hours are the record's working hours
(with the weather's stop and the public holidays paid, tasks 371, 375) and moves times the crews, its feeders cover the model's busy shares, the low crew gives the most
modules a person-hour (task 347); the cell's uptime is 1 / (1 + q + stops a second x reset), q is
the parts table's, the rovers keep their own uptime, a shorter reset raises the figure and
`--uptime` still sets one uptime for the cell and each rover (task 361). `site_check.py` on the reference
record (task 339): ok. A back trip may pass under the row line of a bay its rover set. Each bay is
set after the bay its neck joins (task 525).

## The figures at this commit

Every figure in this section and in the marked tables above ("Inputs", "Working hours and weather", "Stops and
uptime") and below (Benban) is written by `python3 site/site_figures.py --write` from the committed outputs in
[`docs/site-figures/`](../docs/site-figures/): each is the output of one command, and `manifest.json` records the
commit it ran at and a fingerprint of everything the model read. After a change to the model or its inputs (the
cell's version, the reset, the window), `python3 site/site_figures.py --run` reruns every command at the tree and
rewrites the tables (machine time, about forty minutes; `--run NAME` reruns one). `--check` (`tools/check.sh`) fails
when an output was run at other inputs than the tree's or a table is not its output's; the Benban cases
(`docs/site-benban/benban_cases.json`, `--run benban`) carry their own commit and fingerprint, of the model's code,
the Benban site file and its weather, and fail `--check` the same way, as do the US case's
(`docs/site-us/fifth_standard_cases.json`, `--run us`); `//site:figures_test` fails
when a table here is not what the committed outputs give. The text outside the marked blocks carries no figure of
the model's. The history of the figure, not rerun, is in "History of the figure" below.

<!-- site_figures.py --write: begin run (from docs/site-figures/; do not edit) -->

`python3 site/site_run.py` at `074fc06+changes` (the reference case: the window, the weather's year average, the derived uptime, no work outside the window; cell v67, fleet 10 at 2.0 m/s, 5.62 h worked a day, the cell's reset 4.08 min, its uptime 0.744):

```
site: Bomen Solar Farm, Wagga Wagga NSW (reference), rebuilt with 620 W modules; 194480 modules of 620 W in 22880 bays, 120.6 MWdc
inputs at solar-bay-assembly: cell v67 (cycle 126.74 / 115.44 s a bay of 9 / 8, in the cell 129.84 / 125.23 s); placing 12.727 / 11.597 s with the entry; rover 2.00 m/s, 1.00 m/s^2
case: fleet 10, field speed 2.0 m/s, uptime 0.74, 5.62 h a day, cell a station each 208 rows (rule best), 5 moves of 4.17 h
uptime: the cell's 0.744, derived -- stops 0.1661 / 0.1497 a bay of 9 / 8 (4.72 an hour at the bay of 9's cycle) each cleared in 4.08 min (cell_reset_min), and its hardware down 0.00603 h a working hour (site/cell_parts.csv, spares on site); each rover's 0.90 (rover_uptime, ours)
losses (task 408): mud (soil moisture over the rover's threshold, task 467) 38.30 % of the hours worked (9.11 -> 5.62 h a day with the breaks); the award's breaks staggered, the attendant and the technician covering each other: each stop 0.25 min longer; the first weeks' slower start 3.9 days of the build's 191.3

modules placed a day by the working system's rovers (over the whole build): 915
beside it, set by others: 101 modules a day, each row's first bay (2288 bays, 9.9 % of the modules), set by the row-end crew (a telehandler and two people, ours: 10 min a bay, busy 36 % of the working time); the site's whole: 1017 modules a day
MW a day: 0.568 MWdc
days to build: the site 191.3, 100 MW 158.7, 1 GW 1586.6; working systems for 1 GW in 90 days: 18
the cell alone (never waiting, same hours): 1279 a day
limit: the cell's moves -- the cell builds 73.1 % of the working time; it waits for the cell's stops (resets and hardware) 24.9 % (295 modules a day), the cell's moves 2.0 % (18 modules a day), the fleet 0.1 % (1 modules a day), deliveries 0.0 % (0 modules a day)
idle: the cell 26.9 %, the rovers 57.2 % (waiting at the cell for a bay)
rovers' time: in the cell 7.7 %, driving 23.7 %, placing and leaving 4.7 %, waiting for traffic 3.20 %, for the bay ahead 0.00 %, faults 3.5 %
longest laden drive 763 m
to the cell a day: 25.4 pallets of 36 modules, 120 tubes, 1136 rails (2.5 shuttle loads of 48 bays)
people a shift feeding the cell (ours): 3 -- shuttle driver busy 38 %, laydown telehandler busy 15 %, yard hand at the cell busy 42 %
left to people (library field.md): row-end bays 9.9 % of the modules (each row's first bay joins no placed neck; published end spans 6.90-8.06 m are not enterable), set by the row-end crew and not counted in the figure; dipped ground up to 0.4-1.0 % more (run 312's fleet bound), still counted
people a shift (reference_site.json 'crew', every number ours): 10 -- the system's 7 (yard hand 1, delivery 2, cell attendant 1, technician 1, shift lead 1, fleet supervisor 1), others' 3 (row end crew 3); a move: move crew 5 (5 moves of 4.17 h)
paid hours a day (crew 'paid'): 11.00 -- 5.62 h worked, 3.49 h of mud (paid, not worked), 1.56 of the weather's 1.56 h stop (MA000020 cl. 24.7: up to 32 h in 152 ordinary hours, 2.32 h a day of the 11 h window; the stop takes 21.5 h of them) and 0.33 h of public holidays averaged in (paid, not worked)
person-hours a day (paid): the system's 77.6, the site's 110.6 (7 and 10 people a shift over 11.00 paid h a day; the move crew 109 person-hours over the build's 191.3 days)
modules a person-hour (simulated): the system's own work 11.8 (915 rover-set modules a day over 77.6 paid person-hours); everything the site gets from the system 9.2 (1017 modules a day, rover-set and the row-end crew's, over 110.6)
crew cases low / reference / high (each trade's in reference_site.json): people a shift, the system's 4 / 7 / 9, the site's 6 / 10 / 13; modules a person-hour (simulated), the system's 20.6 / 11.8 / 9.2, the site's 15.3 / 9.2 / 7.1
the published bar (claimed, run 335's study, S13): by hand 11-15 modules a person-hour; robot-assisted crews 24 (Maximo) and 37.5 (Luminous); Gritt claims 375-500 panels a person a day (3,000-4,000 for an 8-person crew; hours not published)
move rules tried (working days): a station each 208 rows 187.4, never moved 188.8, a station each 104 rows 192.1, a station each 52 rows 201.1, a station each 26 rows 218.9, a station each 13 rows 254.7
```

<!-- site_figures.py --write: end run -->

`half_built.svg` is the reference case's record at the moment half the bays are set.

**The move's cases.**

<!-- site_figures.py --write: begin move (from docs/site-figures/; do not edit) -->

`python3 site/site_sensitivity.py --move` at `074fc06+changes` (the derived move and its low and high cases, each step at its low or high time, the move rule chosen again; cell v67, fleet 10 at 2.0 m/s, 5.62 h worked a day, the cell's reset 4.08 min, its uptime 0.744):

```
move ref   4.17 h (3.42 h without cell power, all in working time: no work outside the window, move_in_stop 0):  915 modules a day (+0.0 %), a station each 208 rows
move low   2.61 h (2.16 h without cell power, all in working time: no work outside the window, move_in_stop 0):  922 modules a day (+0.7 %), a station each 208 rows
move high  8.12 h (6.62 h without cell power, all in working time: no work outside the window, move_in_stop 0):  908 modules a day (-0.8 %), never moved
```

<!-- site_figures.py --write: end move -->

**Over fleets, field speeds, move rules and uptimes.**

<!-- site_figures.py --write: begin sweep (from docs/site-figures/; do not edit) -->

`python3 site/site_run.py --sweep` at `074fc06+changes` (every case the reference's but the rule, the uptime, the fleet and the field speed; "never" and "max200" at uptime 1.0 only for the reference fleet and speed, "max200" with plain moves; cell v67, fleet 10 at 2.0 m/s, 5.62 h worked a day, the cell's reset 4.08 min, its uptime 0.744):

The uptime column is the cell's: 0.744 is the derived (a 4.08-min reset, the rovers at their own 0.90), 1.000 sets the cell and each rover to 1.0. Columns: modules the rovers set a day, MW a day, days for the site and for 1 GW, working systems for 1 GW in 90 days, the cell's and the rovers' idle shares, the cell's waits for the fleet, its moves, its faults and deliveries (% of the working time), the longest laden drive, and what limits the day:

```
rule    uptime fleet speed  mod/day  MW/day  days  1GW-days sys90 cell-idle rover-idle fleet% moves% faults% deliv% longest-m limit
best    0.744     5   1.0      811   0.503  216.0   1791.2    20     35.4      33.5    5.2    8.1    22.2    0.0       280 the cell's moves
best    0.744     5   2.0      881   0.546  198.8   1649.0    19     29.8      42.3    1.5    4.2    24.1    0.0       441 the cell's moves
best    0.744     5   3.0      893   0.553  196.2   1627.1    19     28.8      39.0    2.6    1.9    24.2    0.0       763 the fleet
best    0.744    10   1.0      883   0.547  198.4   1645.3    19     29.6      47.9    1.2    4.2    24.1    0.0       441 the cell's moves
best    0.744    10   2.0      915   0.568  191.3   1586.6    18     26.9      57.2    0.1    2.0    24.9    0.0       763 the cell's moves
best    0.744    10   3.0      932   0.578  187.7   1556.6    18     25.5      52.0    0.1    0.0    25.3    0.0      1310 the cell
best    0.744    15   1.0      893   0.554  196.1   1626.1    19     28.7      63.7    0.0    4.2    24.4    0.0       441 the cell's moves
best    0.744    15   2.0      933   0.578  187.6   1555.7    18     25.5      53.9    0.1    0.0    25.4    0.0      1310 the cell
best    0.744    15   3.0      933   0.579  187.4   1554.4    18     25.4      67.9    0.0    0.0    25.4    0.0      1310 the cell
best    0.744    20   1.0      911   0.565  192.2   1593.9    18     27.3      54.6    0.5    2.0    24.8    0.0       763 the cell's moves
best    0.744    20   2.0      933   0.579  187.4   1554.5    18     25.4      65.3    0.0    0.0    25.4    0.0      1310 the cell
best    0.744    20   3.0      933   0.579  187.4   1554.4    18     25.4      75.9    0.0    0.0    25.4    0.0      1310 the cell
best    1.000     5   1.0     1008   0.625  173.8   1441.1    17     19.4      17.1    9.3   10.1     0.0    0.0       280 the cell's moves
best    1.000     5   2.0     1149   0.713  152.4   1263.8    15      7.8      24.7    2.3    5.5     0.0    0.0       441 the cell's moves
best    1.000     5   3.0     1184   0.734  148.0   1227.1    14      5.0      24.2    2.4    2.6     0.0    0.0       763 the cell's moves
best    1.000    10   1.0     1115   0.691  157.1   1303.0    15     10.6      28.8    5.3    5.3     0.0    0.0       441 the cell's moves
best    1.000    10   2.0     1208   0.749  144.9   1201.9    14      2.9      42.7    0.2    2.6     0.0    0.0       763 the cell's moves
best    1.000    10   3.0     1232   0.764  142.0   1177.6    14      0.8      35.7    0.8    0.0     0.0    0.0      1310 the cell
best    1.000    15   1.0     1173   0.727  149.3   1237.9    14      5.8      48.7    0.1    5.6     0.0    0.0       441 the cell's moves
best    1.000    15   2.0     1232   0.764  142.0   1177.6    14      0.9      35.3    0.8    0.0     0.0    0.0      1310 the cell
best    1.000    15   3.0     1242   0.770  140.8   1168.1    13      0.0      56.4    0.0    0.0     0.0    0.0      1310 the cell
best    1.000    20   1.0     1180   0.732  148.4   1230.9    14      5.3      38.5    2.6    2.6     0.0    0.0       763 the fleet
best    1.000    20   2.0     1242   0.770  140.9   1168.3    13      0.0      49.6    0.0    0.0     0.0    0.0      1310 the cell
best    1.000    20   3.0     1242   0.770  140.8   1168.1    13      0.0      67.3    0.0    0.0     0.0    0.0      1310 the cell
never   0.744     5   1.0      413   0.256  423.3   3510.5    40     67.3       2.4   56.2    0.0    11.1    0.0      1310 the fleet
never   0.744     5   2.0      673   0.418  259.8   2154.4    24     46.5      10.2   28.3    0.0    18.2    0.0      1310 the fleet
never   0.744     5   3.0      808   0.501  216.5   1795.6    20     35.6      19.5   13.7    0.0    21.9    0.0      1310 the fleet
never   0.744    10   1.0      666   0.413  262.5   2177.1    25     47.1       8.5   29.0    0.0    18.0    0.0      1310 the fleet
never   0.744    10   2.0      908   0.563  192.7   1598.0    18     27.5      34.1    2.8    0.0    24.7    0.0      1310 the fleet
never   0.744    10   3.0      932   0.578  187.7   1556.6    18     25.5      52.0    0.1    0.0    25.3    0.0      1310 the cell
never   0.744    15   1.0      795   0.493  220.1   1825.8    21     36.7      15.4   15.1    0.0    21.5    0.0      1310 the fleet
never   0.744    15   2.0      933   0.578  187.6   1555.7    18     25.5      53.9    0.1    0.0    25.4    0.0      1310 the cell
never   0.744    15   3.0      933   0.579  187.4   1554.4    18     25.4      67.9    0.0    0.0    25.4    0.0      1310 the cell
never   0.744    20   1.0      873   0.541  200.4   1661.9    19     30.3      24.0    6.6    0.0    23.7    0.0      1310 the fleet
never   0.744    20   2.0      933   0.579  187.4   1554.5    18     25.4      65.3    0.0    0.0    25.4    0.0      1310 the cell
never   0.744    20   3.0      933   0.579  187.4   1554.4    18     25.4      75.9    0.0    0.0    25.4    0.0      1310 the cell
never   1.000    10   2.0     1147   0.711  152.5   1264.8    15      7.9      15.3    7.8    0.0     0.0    0.0      1310 the fleet
max200  0.744     5   1.0      659   0.408  265.9   2205.0    25     47.7      53.0    2.8   26.9    18.0    0.0       162 the cell's moves
max200  0.744     5   2.0      671   0.416  260.9   2164.0    25     46.7      66.1    0.9   27.4    18.4    0.0       162 the cell's moves
max200  0.744     5   3.0      672   0.417  260.5   2160.2    25     46.6      69.7    0.7   27.5    18.4    0.0       162 the cell's moves
max200  0.744    10   1.0      677   0.420  258.7   2145.3    24     46.3      72.9    0.0   27.7    18.5    0.0       162 the cell's moves
max200  0.744    10   2.0      677   0.420  258.6   2144.5    24     46.2      81.1    0.0   27.7    18.5    0.0       162 the cell's moves
max200  0.744    10   3.0      677   0.420  258.6   2144.5    24     46.2      82.8    0.0   27.7    18.5    0.0       162 the cell's moves
max200  0.744    15   1.0      677   0.420  258.6   2144.6    24     46.2      80.3    0.0   27.7    18.5    0.0       162 the cell's moves
max200  0.744    15   2.0      677   0.420  258.6   2144.5    24     46.2      85.8    0.0   27.7    18.5    0.0       162 the cell's moves
max200  0.744    15   3.0      677   0.420  258.6   2144.5    24     46.2      86.9    0.0   27.7    18.5    0.0       162 the cell's moves
max200  0.744    20   1.0      677   0.420  258.6   2144.6    24     46.2      83.4    0.0   27.7    18.5    0.0       162 the cell's moves
max200  0.744    20   2.0      677   0.420  258.6   2144.5    24     46.2      87.6    0.0   27.7    18.5    0.0       162 the cell's moves
max200  0.744    20   3.0      677   0.420  258.6   2144.5    24     46.2      88.5    0.0   27.7    18.5    0.0       162 the cell's moves
max200  1.000    10   2.0      829   0.514  211.4   1752.9    20     34.0      74.8    0.0   34.0     0.0    0.0       162 the cell's moves

the cell becomes the limit (the fleet, moves and deliveries cost it under 2 % of the time) from:
  rule best, uptime 0.744, 2.0 m/s: fleet 15
  rule best, uptime 0.744, 3.0 m/s: fleet 10
  rule best, uptime 1.000, 2.0 m/s: fleet 15
  rule best, uptime 1.000, 3.0 m/s: fleet 10
  rule never, uptime 0.744, 2.0 m/s: fleet 15
  rule never, uptime 0.744, 3.0 m/s: fleet 10
```

<!-- site_figures.py --write: end sweep -->

**The inputs of other programs.** The field speed is the envelope's, so its first line repeats the reference.

<!-- site_figures.py --write: begin levers (from docs/site-figures/; do not edit) -->

`python3 site/site_sensitivity.py --levers` at `074fc06+changes` (the inputs of the other programs, moved one at a time, the best move rule chosen again; cell v67, fleet 10 at 2.0 m/s, 5.62 h worked a day, the cell's reset 4.08 min, its uptime 0.744):

```
reference: 915 modules a day
rover-cell: cycle a bay -10 %                     985 (+7.6 %)
rover-cell: cycle a bay -20 %                    1059 (+15.7 %)
rover-cell: failures a bay -20 %                  958 (+4.6 %)
rover-cell: a rover's time in the cell -20 %      916 (+0.0 %)
field-placement: placing halved                   916 (+0.0 %)
rover: field speed 2.0 m/s                        915 (+0.0 %)
rover: field speed 2.0 m/s, 2.0 m/s^2             916 (+0.0 %)
```

Against the reference's 915: the cell's cycle -10 % gives 985 (+7.6 %), its failures a bay -20 % 958 (+4.6 %); the largest move of all is "rover-cell: cycle a bay -20 %", 1,059 (+15.7 %).

<!-- site_figures.py --write: end levers -->

## History of the figure (not rerun)

Figures of earlier commits, each at the tree its task names; they are the record of how the figure moved and are
not rewritten by `site_figures.py`.

**Before and after task 467** (mud from ERA5-Land's 0-7 cm soil moisture over task 469's threshold, 0.293 m3/m3,
in place of 408's rule of the day after a day of at least 10 mm of rain; before is `main` 1047ec5, after is the landed
tree; both cell v58, fleet 10 at 2 m/s, 07:00-18:00 every day; `kpi/site.py` and `site_sensitivity.py --losses` at each tree):

| | Before: 408's rain rule | After: soil moisture over the threshold | Change |
|---|---|---|---|
| Modules the rovers set a day (`kpi/site.py`) | 1,285 | **842.7** | -442 (-34.4 %) |
| Mud, share of the hours worked (low-high) | 4.95 % (1.36-9.46) | 38.30 % (29.06-47.35) | +33.4 points |
| Hours worked a day | 8.66 | 5.62 | -35.1 % |
| Modules a day at mud low / high | 1,333 / 1,226 | 966 / 722 | |
| Site, days | 136.1 | 207.6 | +71.5 |

**Before and after task 408** (the model counts post-rain mud days, the award's breaks staggered and covered,
and the first weeks' slower start, study 406; before is `main` 324373f, after is the landed tree; both cell v55,
fleet 10 at 2 m/s, 07:00-18:00 every day; `kpi/site.py`, `site_run.py`, `site_sensitivity.py`, `site_windows.py`,
`site_cell_window.py` and `docs/site-cost/site_cost.py` at each tree; the before column's rows other than the
first are task 400's, at 491456a, whose site inputs differ only in field placement's record):

| | Before: none of the three | After: all three (mud 4.95 %, breaks covered, ramp 3.9 days) | Change |
|---|---|---|---|
| Modules the rovers set a day (`kpi/site.py`) | 1,332.3 | **1,217.0** | -115.3 (-8.7 %) |
| Hours worked a day | 9.11 | 8.66 | -4.9 % |
| The cell's uptime | 0.7893 | 0.7795 | -0.010 |
| Set by the row-end crew beside it; the site's whole | 149; 1,481 | 136; 1,353 | -8.7 % |
| MW a day | 0.826 | 0.755 | -8.6 % |
| Days to build the site; 1 GW | 131.3; 1,089.0 | 143.7; 1,192.1 | +12.4 days |
| Modules a paid person-hour, the system's own / the site's (simulated) | 17.3 / 13.5 | **15.8 / 12.3** | -1.5 / -1.2 |
| The case "breaks uncovered" | none | 1,193 | -2.0 % against the reference |
| The case "the consent as written" | 1,043 | 958 | -8.1 % |
| The case "if night work were approved" | 2,590 | 2,319 | -10.5 % |
| The case "If the Secretary agreed", 07-22 / 06-24 | 1,815 / 2,099 | 1,634 / 1,861 | -10.0 % / -11.3 % |
| Benban 16-2, daylight / night (its own weather: no mud day; the ramp counted, no breaks) | 991 / 2,448 | 953 / 2,230 | -3.8 % / -8.9 % |
| The system's cost a watt at 5 y, 80 % of days, mid (`docs/site-cost/`) | 1.18 ¢ | 1.29 ¢ | +0.11 |

**Before and after task 400** (the technician based at the cell, study 395; before is `main` 7b88d5b, task
399, the technician roaming the site; both cell v55, fleet 10 at 2 m/s, 07:00-18:00 every day, 9.11 h worked
a day; `site_run.py` and `site_sensitivity.py` at each tree):

| | Before: the technician roaming (reset 4.6) | After: the technician at the cell (reset 4.08) | Change |
|---|---|---|---|
| Modules the rovers set a day (`kpi/site.py`) | 1,298.9 | **1,332.2** | +33.3 (+2.6 %) |
| The cell's uptime | 0.7691 | 0.7893 | +0.020 |
| Set by the row-end crew beside it; the site's whole | 145; 1,444 | 149; 1,481 | +2.6 % |
| MW a day | 0.805 | 0.826 | +2.6 % |
| Days to build the site; 1 GW | 134.7; 1,116.9 | 131.3; 1,089.0 | -3.4 days |
| Paid person-hours a day, the system / the site | 77.0 / 110.0 | 77.0 / 110.0 | no added person |
| Modules a paid person-hour, the system's own / the site's (simulated) | 16.9 / 13.1 | **17.3 / 13.5** | +0.4 / +0.4 |
| The case "the consent as written" | 1,017 | 1,043 | +2.6 % |
| The case "if night work were approved" | 2,525 | 2,590 | +2.6 % |
| The case "If the Secretary agreed", 07-22 / 06-24 | 1,773 / 2,057 | 1,815 / 2,099 | +2.4 % / +2.0 % |
| The system's cost a watt at 5 y, 80 % of days, mid (`docs/site-cost/`) | 1.21 ¢ | 1.18 ¢ | -0.03 |

**Before and after task 375** (the window 07:00-18:00 every day, Goulburn River's approvals, and the
4.6-min reset; before is `main` 76d8afd: cell v54 (task 368), the 20 h window and the 3.6-min reset of
tasks 361-371; its tables here were not rerun at v54, so its figures are from `site_run.py` there):

| | Before (20 h window, reset 3.6) | After (07:00-18:00, reset 4.6) | Change |
|---|---|---|---|
| Hours worked a day | 17.71 (20 h less 11.46 % weather) | 9.11 (10.669 h a calendar day less 14.60 %) | -8.60 (-48.6 %) |
| Modules the rovers set a day | 2,651 | **1,299** | -1,352 (-51.0 %) |
| of it: the window alone (reset 3.6) | | 1,363 | -48.6 % |
| of it: the reset 4.6 (window kept) | | 1,299 | -4.7 % |
| Set by the row-end crew beside it; the site's whole | 296; 2,947 | 145; 1,444 | -51 % |
| MW a day | 1.643 | 0.805 | -51.0 % |
| Days to build the site; 1 GW | 66.0; 547 | 134.7; 1,117 | +68.7 days |
| Working systems for 1 GW in 90 days | 7 | 13 | +6 |
| The cell's uptime | 0.809 | 0.769 | -0.040 |
| The cell alone (never waiting, same hours) | 3,298 | 1,696 | -48.6 % |
| Paid hours a shift position, a day | 20.00 | 11.00 (9.11 worked, 1.56 weather, 0.33 holidays) | -45 % |
| Modules a person-hour, the system's own / the site's (simulated) | 18.9 / 14.7 | **16.9 / 13.1** | -10.6 % / -10.9 % |
| The case "if night work were approved" (06:00-02:00) | (the reference) | 2,525 | |
| The case "the consent as written" (Mon-Fri 07-18, Sat 08-13) | not shown | 1,017 | |

The figure falls with the hours: every wait keeps its share of the working time, so the window's
-48.6 % in hours is -48.6 % in modules (1,363), and the slower reset takes 4.7 % more. Each of the three
windows is printed by `site_sensitivity.py --weather` ("Working hours and weather"). The cost a watt
moved with it (docs/site-cost: the system's mid 0.75 to 1.21 US cents).

**History, at the old 20 h window (now the case "if night work were approved"), not rerun:**

**Before and after task 371** (the crew paid through the weather's stops; before is `main` d4ffb1f,
task 366; the modules are unchanged):

| | Before (17.71 h worked counted) | After (20 h paid counted) | Change |
|---|---|---|---|
| Modules the rovers set a day; the site's whole | 2,595; 2,885 | 2,595; 2,885 | 0 |
| Paid hours a shift position, a day | 17.71 | 20.00 (17.71 worked, 2.29 stopped) | +2.29 (+12.9 %) |
| Person-hours a day, the system's / the site's | 124.0 / 177.1 | 140.0 / 200.0 | +12.9 % |
| Modules a person-hour, the system's own work (simulated) | 20.9 | **18.5** | -2.4 (-11.4 %) |
| The same, low / high crew | 36.6 / 16.3 | 32.4 / 14.4 | -11.4 % |
| Modules a person-hour, everything the site gets (simulated) | 16.3 | **14.4** | -1.9 (-11.4 %) |
| The same, low / high crew | 27.2 / 12.5 | 24.0 / 11.1 | -11.4 % |
| Against the published robot crews (claimed: Maximo 24, Luminous 37.5) | below both | below both, by 23 % and 51 % | |
| Against people by hand (claimed 11-15) | above (system), above (site) | above (system), inside (site) | |

**Before and after task 361** (the cell's stops counted from their causes; before is `main` a78ca7b,
task 358, one uptime 0.85 for the cell and each rover; `site_run.py --uptime 0.85` at this commit
still gives 2,693):

| | Before (uptime 0.85, given) | After (reset 3.6 min) | Change |
|---|---|---|---|
| Modules the rovers set a day | 2,693 | **2,595** | -98 (-3.6 %) |
| Set by the row-end crew beside it; the site's whole | 301; 2,995 | 290; 2,885 | -11; -110 |
| Days to build the site | 64.9 | 67.4 | +2.5 |
| The cell's uptime | 0.85 (ours) | 0.813 (derived) | -0.037 |
| Each rover's uptime | 0.85 (ours) | 0.90 (ours, run 357) | 0.45: 1,259 (-3.1 %) | 1 (bound): 1,300 (+0.1 %) |
| The cell alone (never waiting, same hours) | 3,210 | 3,210 | 0 |
| The cell builds (share of the working time) | 83.9 % | 80.9 % | -3.0 pt |
| It waits for its stops (faults) | 14.7 % (463 a day) | 18.4 % (586 a day) | +3.7 pt |
| It waits for the fleet | 1.4 % (39 a day) | 0.7 % (18 a day) | -0.7 pt |
| It waits for its moves | 0.0 % (never moved) | 0.0 % (never moved) | 0 |
| It waits for deliveries | 0.0 % (0) | 0.0 % (0) | 0 |
| The rovers' time in faults | 8.1 % | 4.9 % | -3.2 pt |
| Modules a person-hour, the system's own work (simulated; over the hours worked, until task 371) | 21.7 | 20.9 | -0.8 |

The cell's stops alone (rovers kept at 0.85) give 2,586 (-4.0 %); the rovers' own 0.90 gives back
0.4 %. The fall is smaller than the -7.5 % expected at line K (uptime 0.787) because v53's slower
cycle makes 3.89 stops an hour, not 4.39 ("Stops and uptime").

**The path of the figure since task 339** (modules the rovers set a day, each change on the one
before): task 339's 3,469 (its steps below); task 331's cell v53, a slower cycle, 3,042 (-12.3 %);
task 358's weather, 17.71 working hours of the 20 h window, 2,693 (-11.5 %: every wait keeps its
share of the working time, so the figure falls with the hours); task 361's stops, 2,595 (-3.6 %,
above). Task 371 moved no modules: it paid the crew through the weather. Task 368's cell v54, 2,651
(+2.2 %). Task 375's daylight window, 1,363 (-48.6 %), and its 4.6-min reset, **1,299** (-4.7 %).

**History: task 339's steps, at the old 20 h window (now the case "if night work were approved") and cell v52, not rerun** (before the weather and v53; modules the rovers set a day; each step on top of the one before;
the best rule chosen again each time; `main` before is task 355's tree):

| | Modules a day | Change |
|---|---|---|
| `main` before (every bay counted, moves of 8 h; the cell never moved) | 3,819 | |
| R1: each row's first bay set by the row-end crew and not counted (moves still 8 h) | 3,405 | -414 (-10.8 %) |
| R2: the move derived step by step, 4.17 h (whole strips of 208 rows now beat never moving) | 3,469 | +63 (+1.9 %) |
| R3: moves timed to the daily stop (the best rule tries it) | **3,469** | 0 |
| Beside it: set by the row-end crew | 383 | the site's whole 3,852 |

R1 alone at no crew time gives 3,440 (-9.9 %, the row-end share): the crew's 10 min a bay costs 34
more when the row's first bay is built a row ahead, 155 (3,285) when it is not. R3 moves nothing
here: at 4.17 h the best zoning is a whole strip of 208 rows, and a strip's end cannot be moved
to meet the stop (its 5 moves fall in working time). It shortens the build where zones are cut
inside a strip: 104 rows 51.8 -> 51.2 days, 52 rows 54.3 -> 53.7 (task 339's "move rules tried" at the old 20 h window),
and at the old 8 h moves +9 a day (3,414). On task 333's tree (1.0 m/s) the same steps gave
3,570 -> 3,206 -> 3,335 -> 3,359 (R3 +24, +0.7 %, at 104 rows).
`site_sensitivity.py --move` at the old 20 h window and v52: the move's low case (2.61 h) 3,496 (+0.8 %), its high case (8.12 h,
6.62 h without power: 2.62 h more than the stop) 3,413 (-1.6 %), there with its moves timed to the stop.

## A second case: Benban plot 16-2 (Egypt), where night work is lawful

**Simulated: a desert site laid out like Benban plot 16-2 (Egypt), where national rules limit night
work by a noise level and the nearest village is 12 km away. No public record shows anyone
installing modules at night.**

Task 380. A second case at another site, **not the system's figure**: the reference stays Bomen by
daylight (`reference_site.json`, the KPI, the figures above). Bomen may not be worked at night (task
376). This case measures the night lever at one site: the same working system (cell v55, 10 rovers at
2 m/s, the reference's reset with the technician based at the cell, as the table's caption below names it) by daylight and through the night, so that the
hours are not mixed with a change of site.

**No public record shows modules installed at night, here or anywhere.** No consent, permit,
audit or construction report found by tasks 376 and 378 records it; what exists are claims (makers'
and builders' statements, applicants' plans). The night cases below are a simulation of what the
rules would allow, not of anything done.

```
python3 site/site_windows.py                                     # the three cases below (about 70 s)
python3 site/site_run.py --site site/sites/benban_16_2.json --window night   # one case, all its figures
python3 kpi/site.py --kpi modules_per_day --site site/sites/benban_16_2.json --window night .
site/weather/era5_site.sh site/sites/benban_16_2.json            # its weather tables (about 10 s)
tools/video/site_film_second.sh                                  # the labelled film of the night case (about 3 min)
```

**Why night work is lawful there (published; tasks 376, 378).** Egypt limits construction noise by its
level at the receiver, not by the hour: Law 4/1994 Art. 42 and Annex 7 of its executive regulations
as modified by Decree 710/2012 set day (07:00-22:00) and night (22:00-07:00) levels, the strictest
night level found 40 dBA. The plot's ESIA ([B1](https://www.miga.org/sites/default/files/2022-01/EIA%20report%20Aswan.pdf),
Environics for Scatec, April 2016) cites them and sets no working hours. The nearest village is 12-15 km
away (the park's SESA and the ESIA; the ESIA names Benban village 17 km east). The noise margin: task
376's arithmetic, Lp = Lw - 20 log r - 8, gives the quiet robotic crew (101 dBA Lw, 96-105) **11.4 dBA
at 12 km** (7.4-15.4), and task 378's worst case about 20 dBA: **19.8 dB under 40 dBA**, the smaller
margin. The 40 dBA comes from an EGAS copy of Annex 7 that the ESIA cites, not the Arabic primary text.

**Labour rules (R7; checked, they do not bind the site's window).** Egypt's Labour Law No. 14 of 2025
(in force 1 September 2025; [Andersen's English translation](https://eg.andersen.com/wp-content/uploads/2025/05/Translation-of-Labor-law-No.-14-of-2025.pdf))
binds each worker: Art. 117 8 h a day or 48 h a week; Art. 118 a rest after at most 5 h; Art. 120 a paid
weekly rest of 24 h after at most 6 days; Art. 121 night (sunset to sunrise) overtime at 70 % and at most
12 h at the workplace a day. It neither forbids night work of adult men nor sets the hours a site may
be worked: a 20 h window is three shifts of people, not longer days, and costs more people (a cost,
out of this task). Public holidays are paid days off that a worker may be asked to work at extra pay, so
the site is not closed on them: no day is taken out. **Heat:** no decree stopping outdoor work in summer heat binds a solar site. Ministerial Decision No.
211 of 2003 sets heat-exposure limits as rest shares of each worker's time (25-75 % between 25 and
32 degC of heat index, by the work's load), and Labour Law 14/2025 adds nothing on heat; the governors of
Aswan (10:00-18:00) and Luxor (11:00-17:00) keep only field sanitation workers off the streets in summer
([Zawia3, 30 July 2026](https://zawia3.com/en/solar-panel-workers/), which reports a solar worker's death
in the heat and no binding hours for solar workers). Decision 211 binds each person's rest, not the site's
window: people attending robots do light work, and relief staff (a cost, out of this task) would cover
their rests. Not applied in the cases; the model's own heat limit (no work over 35 degC air) stops the
system 3.1-5.0 h a day on the year's average. Not checked: Decision 211's own text and its index, and the
Arabic primary texts. The Gulf states' midday bans (UAE 12:30-15:00, 15 June-15 September) are not Egypt's.

**What is ours.** Published: 67.0 MWdc, 209,408 modules of 320 Wp in 6,544 strings of 32, 16 inverters,
97 ha, the plot's corners (0.59 km east-west by 1.65 km north-south), single-axis horizontal trackers
(+-45 deg, 3.5 m), the build's 11 months from late July 2016. Ours, as Bomen's were: the rebuild with
today's 2,382 x 1,134 mm, 620 W module (108,290 modules, 67.1 MWdc) in rows of 85 (the owner's mix of
9 and 8), the reference's ground cover ratio 0.392 (no pitch or drawing is published), 2 columns by 13
bands of 49 rows with Bomen's corridors and roads (0.63 x 1.62 km, 103 ha: 7.6 % wider than the plot;
fitting its width needs an aisle of 3.25 m, under the 3.33 m the rover enters), the start date (the
recordings' daylight only), the windows, and every operation (copied unchanged from the reference). The
weather is ERA5 alone (Open-Meteo archive, 24.43 N 32.73 E, 2015-2024, Africa/Cairo) at the reference's
proposed limits: a gust over 12 m/s, rain over 1 mm/h, over 35 degC, thunder (ERA5's weather code
95-99, none in ten years) in the hour or the one before. **Dust is not counted**: no station at the
site (the reference counts it from its airport's reports); khamsin dust in spring may cost more than
the gusts already counted. Every value and its basis: [`sites/benban_16_2.json`](sites/benban_16_2.json);
the weather tables: [`sites/benban_16_2.weather.md`](sites/benban_16_2.weather.md).

**The three cases.**

<!-- site_figures.py --write: begin benban (from docs/site-figures/; do not edit) -->

`python3 site/site_windows.py` at `074fc06+changes` (cell v67, fleet 10, reset 4.08 min), from `docs/site-benban/benban_cases.json`:

| Case at Benban 16-2 | Window | Window h a day | Lost to the weather a day (heat / gust) | Hours worked a day | Modules a day | Days for the site |
|---|---|---|---|---|---|---|
| Daylight (the reference's hours) | 07:00-18:00 every day | 11 | 4.21 (4.05 / 0.16), 38.3 % | 6.79 | **1,086** | 89.7 |
| **Night** | 18:00-14:00 every day | 20 | 3.23 (3.09 / 0.14), 16.2 % | 16.77 | **2,522** | 38.6 |
| 06:00-02:00 | 06:00-02:00 every day | 20 | 5.20 (5.02 / 0.18), 26.0 % | 14.80 | **2,252** | 43.3 |

Night against daylight at the same site: **+1,436 modules a day (+132 %)**, from +9.98 h worked a day.

<!-- site_figures.py --write: end benban -->

<!-- site_figures.py --write: begin benban prose (from docs/site-figures/; do not edit) -->

From `docs/site-benban/benban_cases.json` (above) and the reference's `python3 site/site_run.py` at `074fc06+changes`: the night window gains more than its hours (+132 % modules for 20 h open a day against 11): it leaves out 14:00-18:00, the hottest hours, and loses less to heat (3.09 h) than 06:00-02:00 does (5.02 h), and less than daylight's 11 h do (4.05 h). Daylight at Benban is better than at Bomen (1,086 against 915 a day, 6.79 h worked against 5.62). Modules an hour worked are not the same at both sites (160 at Benban, 163 at Bomen).

<!-- site_figures.py --write: end benban prose -->

From April to October the afternoon is over 35 degC (the site's weather tables, `sites/benban_16_2.weather.md`, B2:
9.3 h of 11 lost a day in August). The worst month for the night window is August, 8.52 of 20 h lost.
History, not rerun: task 378, with Bomen's layout and the 3.6-min reset, found 2,450 (18-14) and 2,154 (06-02),
losing 3.28 and 5.30 h a day to the weather (it counted the gusts on their own; the table above puts each hour
to its first cause, heat first). The table above, at this site's layout and the current reset, replaces it.

**The film.** `tools/video/site_film_second.sh` makes a fresh record of the night case at the commit
checked out and writes, from it alone, `docs/site-benban/benban_night.gif` (720 px),
`benban_night_frames.png` (four frames) and `benban_night.json`, then
`benban_cases.json` (`site_windows.py --json`) and the README's site section, where it appears
below the reference under its own heading. Every frame carries the label above in a box beside the site
(from the site file's `label`) and the case, "second case: night 18:00-14:00"; its clock runs from
18:00, the cell "stopped 10:46-14:00: heat/wind" (the weather's loss averaged, put where the
heat falls), then "site closed 14:00-18:00 (working window)".

![Simulated: a desert site laid out like Benban plot 16-2 (Egypt), where national rules limit night work by a noise level and the nearest village is 12 km away. No public record shows anyone installing modules at night.](../docs/site-benban/benban_night.gif)

## A US case: Fifth Standard Solar (California), by daylight within its permit

**Simulated: a site laid out like Fifth Standard Solar (Fresno County, California, USA; built by others),
worked by daylight within its permit's construction hours. No public record shows anyone installing
modules at night.**

Task 472. A labelled case at a built US tracker farm, **not the system's figure**: the reference stays Bomen
(`reference_site.json`, the KPI, the figures above). It is a simulation of our working system (the same cell,
10 rovers at 2 m/s, the reference's reset and uptimes) on a site laid out like the named farm. Fifth Standard
was designed, built and is run by others (RWE); nothing of ours was there. It is here so that a US builder can
read the figure for a site like theirs: its permitted hours by daylight, its own weather and its own ground,
by the reference's methods.

```
python3 site/site_case.py                                          # the cases below, with the mud's edges (about 4 min)
python3 site/site_run.py --site site/sites/fifth_standard.json     # the permit window, all its figures (about 35 s)
python3 kpi/site.py --kpi modules_per_day --site site/sites/fifth_standard.json .
site/weather/era5_site.sh site/sites/fifth_standard.json           # its weather and mud tables (about 10 s)
python3 -I site/weather/era5_site.py --ssurgo site/sites/fifth_standard.json   # its soil, read again from NRCS
```

**Why this farm.** A built (in operation since 2023), single-axis tracker farm of 150 MWac in California's
Central Valley whose public record gives its size and module count (RWE, 369,334 modules), its place and
tracking (USGS/LBNL USPVDB), its permitted construction hours (Fresno County EIR No. 7257, mitigation measure
MM NOI-4: 06:00-21:00 Monday to Friday, 07:00-17:00 Saturday and Sunday) and its mapped soils (the EIR; NRCS
SSURGO). Sources U1-U8 of the site file, each with its URL.

**What is ours.** Published: the 150 MWac, the 369,334 modules, single-axis trackers in north-south rows,
the plant's point and its arrays' extent, the permit's hours, the US federal holidays (5 U.S.C. 6103), and the
topsoil (SSURGO map unit 467055, Westhaven loam: its top horizon a lean clay, CL, with its bulk density and
water at 1/3 and 15 bar). Ours: the module rating of the as-built plant (no DC capacity is published: 540 W, so
the DC is derived), the rebuild with today's 620 W module in the owner's mix of 9 and 8 in rows of 85 at the
reference's ground cover ratio (one rectangle of blocks inside the arrays' extent; the farm's six parcels and
fences are not drawn), working only while the sun is up (no US consent found allows night work, task 376),
taking the federal holidays off (the permit allows them; the reference takes its public holidays off), and
every operation (the reference's, unchanged). The weather is ERA5 at the plant at the reference's proposed
limits; dust is not counted (no station). **The mud** is the reference's method at this site's own ground:
an hour is lost when ERA5-Land's 0-7 cm soil moisture is over the threshold at which the topsoil's remoulded
cone index (CRREL's CL relation, as at Bomen) meets the laden rover's VCI50 of 75.7 psi, the moisture mapped onto
ERA5-Land's scale through the horizon's own SSURGO water contents; the low and high edges are the chain's
error. No dated soil log of the site is published (the EIR defers the geotechnical report), so no observed
day checks the threshold here as Bomen's boreholes did; ERA5-Land models no irrigation. Every value and its
basis: [`sites/fifth_standard.json`](sites/fifth_standard.json); the weather and mud tables:
[`sites/fifth_standard.weather.md`](sites/fifth_standard.weather.md) (B3 the windows, B5 the mud).

**The cases.**

<!-- site_figures.py --write: begin us (from docs/site-figures/; do not edit) -->

`python3 site/site_case.py` at `074fc06+changes` (cell v67, fleet 10, reset 4.08 min; 324,870 modules, 201.4 MWdc), from `docs/site-us/fifth_standard_cases.json`:

| Case at Fifth Standard | Window h a day | Lost to the weather a day (heat / gust / rain) | Hours after the weather | Mud, share of the hours worked (low-high) | Hours worked a day | Modules a day (at the mud's edges) | Days for the site |
|---|---|---|---|---|---|---|---|
| **The permit by daylight** | 11.15 | 1.68 (1.41 / 0.20 / 0.07), 15.1 % | 9.46 | 13.22 % (9.25-17.22) | 8.21 | **1,341** (1,280-1,400) | 218.1 (208.9-228.5) |
| The reference's hours (a comparison) | 10.69 | 1.61 (1.34 / 0.20 / 0.07), 15.1 % | 9.07 | 14.56 % (10.21-18.92) | 7.75 | **1,267** (1,203-1,330) | 230.8 (220.0-243.2) |

Mud: an hour is lost when ERA5-Land's 0-7 cm soil moisture is over **0.281 m3/m3** (low loss 0.307, high loss 0.255), the threshold of the site's own topsoil by the reference's chain (`sites/fifth_standard.weather.md`, table B5).

<!-- site_figures.py --write: end us -->

<!-- site_figures.py --write: begin us prose (from docs/site-figures/; do not edit) -->

From `docs/site-us/fifth_standard_cases.json` (above) and the reference's `python3 site/site_run.py` at `074fc06+changes`: the US case by its permit's daylight places **1,341 modules a day** (1,280-1,400 at the mud's edges) against the reference's 915 at Bomen, **+47 %**, from 8.21 h worked a day against 5.62. Mud takes **13.22 %** of the hours worked here against 38.30 % at Bomen (less), and the weather leaves 9.46 h a day against 9.11. Modules an hour worked: 163 here, 163 at Bomen; the site has 324,870 modules against Bomen's 194,480 and takes 218.1 days against 191.3.

<!-- site_figures.py --write: end us prose -->

Both tables are written by `python3 site/site_figures.py --write` from
[`docs/site-us/fifth_standard_cases.json`](../docs/site-us/fifth_standard_cases.json) (`site_case.py --json`, or
`site_figures.py --run us`), which carries its commit and a fingerprint of the model's code, `site_case.py`, the
site file and its weather; `site_figures.py --check` fails when it was run at other inputs than the tree's, as for
Benban's. The second window is the reference's hours at this site, a comparison only: on weekends 17:00-18:00 is
outside the permit. `site_run.py --site` applies the default window's mud share to any window; `site_case.py`
applies each window's own.

**The film.** `tools/video/site_film_second.sh site/sites/fifth_standard.json permit docs/site-us fifth_standard_permit`
makes a fresh record of the permit window at the commit checked out and writes, from it alone,
`docs/site-us/fifth_standard_permit.gif` (720 px), `fifth_standard_permit_frames.png` (four frames) and
`fifth_standard_permit.json`; the publish job re-records it on `main` when its inputs move (`tools/publish/films.py`,
film `us`). Every frame carries the label above in a box beside the site (the site file's `label`). The record
averages the weather, the mud and the season's daylight into the hours worked a day (the model has no calendar), so
its clock shows the cell stopped for them at the end of each day, then the site closed.

![Simulated: a site laid out like Fifth Standard Solar (Fresno County, California, USA; built by others), worked by daylight within its permit's construction hours. No public record shows anyone installing modules at night.](../docs/site-us/fifth_standard_permit.gif)

## If the Secretary agreed: the cell builds after hours

**A labelled case, not the reference.** The system's figure stays the reference above (Bomen, everything
worked 07:00-18:00, the KPI). This case is what Bomen would give if the Secretary agreed to
the cell working alone after hours, which has not happened and is not assumed anywhere else.

Task 389 (study and sources: [`docs/site-cell-window/README.md`](../docs/site-cell-window/README.md); landed
by task 393). The cell keeps building bays alone after 18:00 (and before 07:00 at 06-24) onto stands, a
stock that the rovers set by day, in the placing window only; no rover drives, no truck comes after hours,
and an attendant, a technician and a yard hand stay with the cell. The model's fields in
`reference_site.json` (`operations`: `cell_window_h`, `cell_stand_share`, `stock_bays`, `stock_pick_s`)
are off by default (window 11 h, no stock), so the reference and the KPI do not move; the cell's noise
inputs are `cell_noise.json`.

**Lawful at Bomen? Not as consented:** condition 10 of SSD 8835 allows work outside 07:00-18:00 on weekdays
and 08:00-13:00 on Saturdays only if the Secretary agrees, case by case, with no exemption for quiet work, and
no record shows the Secretary agreeing to evening or night module work on an NSW solar farm.

```
python3 site/site_cell_window.py            # noise, the cases, people, deliveries (about 90 s on 4 cores)
python3 site/site_cell_window.py --write    # also rewrites the figures below and docs/site-cell-window/site_cell_window.txt
```

<!-- site_cell_window.py --write: begin (figures from docs/site-cell-window/site_cell_window.txt) -->

| If the Secretary agreed: the cell's hours (rovers 07:00-18:00) | Stock of bays on stands | Modules a day, rover-set | Against the reference | What binds it |
|---|---|---|---|---|
| 07:00-22:00 | not limited: at most 367 bays, 23,169 m2 | **1,241** | +35.5 % | the cell's own hours (the fleet keeps up) |
| 07:00-22:00 | limited to 60 bays (3,841 m2) | **1,214** | +32.6 % | the stock: the stands hold 60 bays, under what the cell would build |
| 06:00-24:00 | not limited: at most 1409 bays, 88,773 m2 | **1,401** | +53.0 % | the fleet: the rovers' daylight hours set every bay the cell builds |
| 06:00-24:00 | limited to 100 bays (6,359 m2) | **1,331** | +45.4 % | the stock: the stands hold 100 bays, under what the cell would build |

The fleet alone, with a cell that never makes a rover wait, could set 1,422 a day (+55.3 %): the ceiling of this lever. The cell alone after hours is about 25.6 dBA at the nearest residence (R08, 1,023 m), under the 35 dBA the Secretary would apply.

<!-- site_cell_window.py --write: end -->

What binds: at 07-22 the cell's extra hours, whatever the stock; at 06-24 the cell too, unless the stock is
limited to one night's bays, when the stands do. The rovers never bind: they set every bay by day.
Not counted: the stands (not designed; the rover cell's machine, C13), their ground, and evening and
night pay rates (dollars, not hours).

## By region: what a builder could expect on their own ground (tasks 492, 504, 507, 511)

**Not the reference and not a case of its own.** The system's figure stays Bomen's (above). Builders ask what
they would get on their own ground, and the largest site loss, the hours lost to mud, differs by region far more
than anything else. Tasks 492 and 504 ([`docs/site-typical/README.md`](../docs/site-typical/README.md),
[`check_504.md`](../docs/site-typical/check_504.md)) drew 32 farms built 2019-2025 by MW (24 US, 8 Australian),
gave each its hours worked after its own weather and its own mud share, and checked the humid Midwest against
moisture stations; task 511 ([`check_511.md`](../docs/site-typical/check_511.md)) checked the dry group and
Darlington Point the same way. Here each farm's hours and mud run on this tree's site model, so the regional figures follow
the chosen cell version; each region says how far its ground has been checked. A region whose chain is unchecked
says so, and the weakest figures are shown as they are.

```
python3 site/site_regions.py            # the table below, offline (about 5 min on 4 cores; --quick: Bomen's two cases only)
python3 site/site_regions.py --write    # also docs/site-regions/regions.md, its stamp and the block below (the publish job's)
```

<!-- site_regions.py --write: begin (from docs/site-regions/regions.md; do not edit) -->

Simulation: the site model at `074fc06+changes` (cell v67, one working system: 10 rovers, the reference's layout and uptime) run at each sampled farm's hours worked after its weather and its mud share. Not a build record; the farms' weather and ground are ERA5 and ERA5-Land with soil maps, checked on the ground only where the last column says.

| Region | Draws counted (of drawn) | MW they stand for | Mud, % of hours worked: P25 / median / P75 | Modules a day: P25 / median / P75 | Share of its MW below Bomen run alike (958 a day) | How it was checked on the ground |
|---|---|---|---|---|---|---|
| US dry: West, Texas and Southeast (492's chain) | 13 of 18 | 46,274 | 1.2 / **7.5** / 35.6 | 1,004 / **1,262** / 1,337 | 15 % | In-situ moisture at 3 of 13 farms (511, python3 -I docs/site-typical/insitu_511.py): at Robins AFB and SR Toombs (GA), AEMN stations 11 and 17 km away on the same sandy soils put 0.3 and 0.8 % of days of a year over the limit where the chain puts 0.6 and 6.1 % (a 30 cm sensor, daily: the only open record there); the thresholds matching the stations lie within the chain's +-0.026 band, so the shares stand. Waco's (TX) is unchecked: SCAN Riesel (26 km) is on a silty clay, where the chain overstates (84 % of hours against 55 %) because that clay's limit lies at its wilting point, as ANSON's does. |
| US Midwest/Northeast (504's corrected chain) | 6 of 6 | 21,357 | 38.3 / **50.5** / 56.4 | 652 / **730** / 949 | 100 % | Corrected chain (504): in-situ moisture stations at 2 of the 6 farms (Darien WI, Arche OH) and dated boring logs near Arche (8 of 13 agree); the other 4 corrected by the same rule, unchecked. |
| US, both above | 19 of 24 | 67,630 | 2.5 / **35.2** / 47.7 | 780 / **1,011** / 1,309 | 42 % | Its two parts' checks: the Midwest/Northeast at 2 farms of 6, the dry regions at 3 of 13 (one of them, Waco, on another soil). |
| Australia (492's chain, AU soil rule; Darlington Point by in-situ moisture) | 8 of 8 | 8,879 | 1.1 / **4.8** / 18.3 | 1,215 / **1,391** / 1,487 | 0 % | Soil classes from a texture rule (SLGA), checked by dated logs at 1 farm of 8 (Wellington, where the logged clay leaves its share at 0 %) and by in-situ moisture at 2 (514, python3 -I docs/site-typical/insitu_514.py). Darlington Point corrected: OzNet Y2 (4 km, 0-5 cm, same sandy clay loam), over the 2.5 years its probe reads the wet range (2015-20), puts 34 % of hours over the farm's limit where ERA5-Land through the chain puts 51 %; the ERA5-Land threshold matching it (0.259, against the chain's 0.209) gives a share of 29 % (was 51 %). Y4 (9 km) and Y2 after Feb 2020 never read above 0.22, under the soil's field capacity (0.29), and are not used. Sunraysia untested: OzNet M5 (17 km, same soil) never reads above 0.21 in 2001-14, so its 6 % stands as the chain gives it. The other 4 farms with a share: no open in-situ record within 50 km. |
| All shown, US and Australia by MW | 27 of 32 | 76,510 | 1.9 / **21.9** / 47.7 | 830 / **1,110** / 1,333 | 37 % | As its regions: compared with the ground at 7 farms of 27. |
| Bomen (NSW), run as the farms are: 07-18 every day, ERA5 weather at its point, no holiday off | - | 120.6 MWdc | **37.6** | **958** | - | Checked by 9 dated strength logs within 44 km (477). |
| **The reference figure**: Bomen as the site figure runs it, NSW public holidays off, the reference's weather tables | - | 120.6 MWdc | 38.3 | **916** | - | Checked by 9 dated strength logs within 44 km (477). |

The two Bomen rows differ by +43.0 modules a day (958 against 916) only in how the days are counted, not in the ground: the farms are all run at 07-18 every day with no holiday off and their weather from ERA5 at their own point (Bomen so: 9.44 h a day after the weather, mud 37.62 %), while the reference keeps NSW public holidays off and the weather tables of the reference site (9.11 h a day after the weather, mud 38.30 %). Compare a region with the first Bomen row; the second is the site figure as published.

Each draw stands for its country's step of MW in the sample (sample.csv `step_mw`: each US draw 3,560 MW, each Australian 1,110 MW), so the quantiles are MW-weighted, and Australia's 8 draws weigh 12 % of all shown.

Left out of every quantile above:

| Draw | State | Its own MW | MW it stands for | Why |
|---|---|---|---|---|
| Oberon Solar Project | CA | 250 | 3,560 | no relation: topsoil SP, a sand whose strength never falls to the rover's limit, so the chain gives no mud share |
| Duette Solar Power Plant | FL | 74 | 3,560 | no relation: topsoil SP, a sand whose strength never falls to the rover's limit, so the chain gives no mud share |
| Sparkleberry | FL | 74 | 3,560 | no relation: topsoil SP-SM, a sand whose strength never falls to the rover's limit, so the chain gives no mud share |
| ANSON Solar Center, LLC | TX | 200 | 3,560 | out of the chain's range: its limit moisture (0.325) lies below its topsoil's wilting point (0.347), so every hour but the driest is mud (100.0 %) |
| Powells Creek Solar - Hybrid | VA | 70 | 3,560 | humid and not corrected: 492's chain gives 73.4 % mud; 504's station check does not reach its sandy clay (SC), so no checked figure exists |

So the US rows stand for 67,630 of the 85,428 MW the US draws stand for (79 %).

How far one draw moves each figure (the margin): the largest change of modules a day at P25 / median / P75 when any one draw of the region is left out, and the draw.

| Region | P25 | Median | P75 |
|---|---|---|---|
| US dry: West, Texas and Southeast (492's chain) | 1,004: +88 (Thunder Wolf Energy Center Hybrid) | 1,262: -30 (San Pablo Raceway) | 1,337: -9 (Robins Air Force Base Solar) |
| US Midwest/Northeast (504's corrected chain) | 652: +36 (Wolf Run Solar) | 730: +30 (Wolf Run Solar) | 949: -142 (Fairbanks Solar Project) |
| US, both above | 780: +60 (Wolf Run Solar) | 1,011: +81 (Thunder Wolf Energy Center Hybrid) | 1,309: -39 (San Pablo Raceway) |
| Australia (492's chain, AU soil rule; Darlington Point by in-situ moisture) | 1,215: +153 (Darlington Point Solar Farm) | 1,391: +20 (Darlington Point Solar Farm) | 1,487: -44 (Wellington Solar Farm) |
| All shown, US and Australia by MW | 830: +78 (Wolf Run Solar) | 1,110: +66 (Rexford Solar Farm) | 1,333: -8 (Robins Air Force Base Solar) |

For continuity with 504's table (US with ANSON counted at its 100 % and Powells Creek by 492's chain, 21 draws): 688 / 982 / 1,283 modules a day.

<!-- site_regions.py --write: end -->

## Assumptions of ours

Every value below is ours (`reference_site.json`) but the move, derived from its steps (above), and
the hours, derived from the window and the weather (above, "Working hours and weather"; the window is Goulburn River's approvals, task 375), and
the cell's uptime, derived from its stops (above, "Stops and uptime").
The figure is most sensitive to the first rows. Halving the hours halves the figure and doubling them
doubles it: every wait keeps its share of the working time.

<!-- site_figures.py --write: begin assumptions (from docs/site-figures/; do not edit) -->

`python3 site/site_sensitivity.py` at `074fc06+changes` (each assumption of ours halved and doubled, the rest the reference's, the best move rule chosen again; a value held at its bound says so; rows by the larger move; cell v67, fleet 10 at 2.0 m/s, 5.62 h worked a day, the cell's reset 4.08 min, its uptime 0.744):

Modules the rovers set a day against the reference's **915**:

| Assumption | Value | Basis | Halved | Doubled |
|---|---|---|---|---|
| Hours a day after the weather | 9.11 h, every day (derived; public holidays averaged in; the model works them less the mud days) | the window 07:00-18:00 every day but the NSW public holidays (Goulburn River's approvals, S20) less the weather's loss at the proposed limits ("Working hours and weather": its limit sets and the other windows there) | 4.555 h: 462 (-49.5 %) | 18.22 h: 1,795 (+96.0 %) |
| Kits the cell's yard holds | 2 | room for the next load while one is used | 1: 697 (-23.8 %) | 4: 915 (0.0 %) |
| Minutes to clear a stop of the cell | 4.08 min | an attendant tries first (S16, S17), the escalated share (task 372's by failure mode, S22) to the technician based at the cell since task 400 ("Stops and uptime": its composition and its cases) | 2.04 min: 1,031 (+12.6 %) | 8.16 min: 748 (-18.3 %) |
| Bays a row | 10 | published NX rows hold 78-89 modules; the owner's mix of 9 and 8 alternating in every row | 5: 796 (-13.0 %) | 20: 980 (+7.0 %) |
| Each rover's uptime | 0.9 | run 357: hardware, stops a trip and the time to reach and reset a rover (ours) | 0.45: 888 (-3.0 %) | 1 (held at 1): 916 (+0.1 %) |
| Columns of blocks | 4 (the site's blocks kept) | a square field like Bomen's | 2: 897 (-2.1 %) | 8: 920 (+0.5 %) |
| A move of the cell | 4.17 h (derived) | the sum of `move_steps` ("The cell's move"); every step scaled | 2.085 h: 924 (+1.0 %) | 8.34 h: 908 (-0.8 %) |
| The cell's hardware downtime | 0.00603 h an hour (derived) | `cell_parts.csv`: each part's count x MTTR / MTBF, the arms' MTBF published (S18), the rest ours, spares on site | 0.003015: 917 (+0.2 %) | 0.01206: 912 (-0.4 %) |
| Corridor widths, south to north | 0/19.5/3.8/19.5/3.8/20/3.8/19.5/3.8/19.5/15.5/0 m | each as wide as what it serves needs (task 479), bands paired back to back (task 491): the cell's corridor its pad and door, four a laden turn into the bands either side beside a second one-way lane, one a turn into one band, Bomen's median gap between the pairs, the outer two no route ("The reference site"); halved and doubled all together | no change | no change |
| Gap kept between rovers | 1 m | beyond their half lengths | no change | no change |
| The row-end crew's time a bay | 600 s | a telehandler and two people lift the bay off the rover and seat it ("Who sets a bay") | 300 s: 916 (+0.1 %) | 1200 s: 915 (-0.1 %) |
| Lateral acceleration at a corner | 1 m/s² | about a tenth of the rover's tip limit | no change | no change |
| Road width | 6 m | a 4 m track (S5) and the inverter stations' pads | no change | no change |
| Rover stops a trip | 0.1 | how often (not how long: the rovers' uptime) | 0.05: 916 (0.0 %) | 0.2: 915 (0.0 %) |
| A shuttle load | 48 bays | pallets, tubes and rails for as many bays on a 13.6 m flatbed | no change | no change |
| Shuttle loading | 1200 s | a telehandler | no change | no change |
| Shuttle speed | 4.2 m/s | a laden flatbed on site tracks | no change | no change |
| Shuttle unloading | 1200 s | a telehandler | no change | no change |
| Yard hand's seconds a bay | 45 s | a quarter pallet change, a tube, ten rails (sets people only) | no change | no change |
| Module rating | 620 W | a mid bin of the published 610-635 W | MW a day only, in proportion | |
| Unladen speed | the laden field speed | the step on the tyres binds it, not the load | not varied | |

<!-- site_figures.py --write: end assumptions -->

The fleet (10, the owner's) and the field speed (the envelope's) are not ours: the sweep above
varies them. The working figure rests most on the hours and the cell's reset time: the hours are a
window with a published precedent (Goulburn River's approvals; Bomen's consent as written and night work
are in the windows' table of "Working hours and weather") less a measured weather loss at derived limits; the
reset is published for an attended cell (S16, S17) and its escalated share is task 372's from the
makers' manuals (12.9-38.7 %), but a cell that has not yet run has no stops of its own to time. Before task 361 one uptime of 0.85 (cell and each rover, ours: S7, a first
machine below a world-class line's 90 %) stood here.

## Left to people (library `field.md`)

Since task 525 **no bay is left out**: each row is built out from its drive and the rover places every
bay, its last bays included, heading toward the bay its neck joins (field placement's row-end sweep,
`end9t`, places 100 of 100, as an interior bay). The placements it fails (today only onto the drive:
18 % of the 9s, 9 % of the 8s) are finished by a person and counted (above, "Who places a bay");
`site_run.py` prints how many and the person-hours a day. Dipped ground adds at most 0.4-1.0 % of bays
(run 312's fleet bound); those are still counted.

Before task 525 a row was built from its corridor's end and its first bay, which joined no placed neck
over a published row-end span (6.90-8.06 m), was set by a row-end crew and left out of the figure
(9.9 % of the modules, task 339). Run 416 found that real rows are built out from the drive, so a row's
last bay always has a placed neck to join; task 339's study of a rover entering along the row is no
longer needed.

## Not modelled

Piles (driven ahead by two crews, `piling_crews`, task 408), the tubes' joints at a row's end, wiring (left to others); the cell's own pallet changes
(the layout's dock); charging the fleet (outside the window, 13 h a day); a calendar (the public holidays are averaged into the hours, task 375); the weather day by day
and month by month (since task 358 its year average is counted, as hours not worked: "Working hours and weather"),
and the ground day by day (since task 408 the post-rain mud days are counted as a share of the hours, `mud_days`; the weather study's older sensitivity, the rovers stopped while 10 mm fell in the past 24 h, is not used);
slopes (the site is flat); the shuttle's own traffic (on the perimeter track).
