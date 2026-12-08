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
the site half built, drawn from that record. About 45 s (the best move rule tries six zonings).
Options: `--tree TREE` (another checkout's inputs), `--fleet N`, `--speed V` (field speed, m/s),
`--uptime U`, `--rule best|never|max200|ROWS`. `--sweep` prints the same figures over fleets of
5-20, field speeds 1-3 m/s, the three move rules and both uptimes (about 15 min);
`--figure` prints the reference case as one JSON line (`kpi/site.py`, KPI `modules_per_day`).
`python3 site/site_sensitivity.py` halves and doubles each assumption of ours (about 25 min;
`--levers`: the other programs' inputs). `python3 site/site_check.py RECORD` checks a record.

| File | What |
|---|---|
| `reference_site.json` | The reference site and the operations: every value published, derived or ours, sources with URLs. |
| `site_inputs.py` | Reads the cell, the placing and the rover at a tree (below); holds no figure of theirs. |
| `site_geometry.py` | Rows, aisles, corridors, roads; the routes rovers drive; the ways they are kept apart on. |
| `site_traffic.py` | Timing a route (rest to rest, corners) and keeping rovers apart (prioritised planning). |
| `site_model.py` | The model: `run()` builds the site and returns the figures; writes the record. |
| `site_run.py` | The command: the figures, the sweep, the KPI's figure. |
| `site_check.py` | Checks a record by itself: rovers apart, never across a row, every bay set once and in order. |
| `site_picture.py` | The site from above when half its bays are set, from a record. |
| `site_sensitivity.py` | Each assumption halved and doubled; the other programs' inputs moved. |
| `site_test.py` | `//site:site_test`. |
| `half_built.svg` | The picture of the reference case at this commit (`--picture`). |

## Inputs (read at the tree, never copied)

| What | From | Today (v52, `main`) |
|---|---|---|
| The cell's cycle a bay (seconds between bays back to back) | `rover_cell/versions.json`: the newest `chosen` of direction `rover-cell`; its `scores` (bay of 9) and its `m8` twin's: measure `cycle_s` | 136.16 s (9), 128.71 s (8) |
| A rover's time in the cell (tube in to bay out) | the same scores files: figure `one_bay_s` | 146.95 s (9), 143.66 s (8) |
| The cell's faults a bay | the same: measure `failures_per_bay` | 0.166 (9), 0.150 (8) |
| Placing a bay, stopped in the aisle to release | `field_placement/records/mix_sweep.txt`: each type's sweep median "with the entry" | 13.456 s (9), 12.277 s (8) |
| The rover's entry (and, mirrored, its exit) | the same: "entry driven" median | 6.246 s (9), 6.160 s (8) |
| Field speed, acceleration | `interfaces/rover_envelope.json` fields `speed_travel`, `accel_travel` | 1.0 m/s, 1.0 m/s² |
| Turning radius, body, bay lengths | the same: `turning_radius`, `length`, `width`, `bays[].length` | 3.29 m; 5.20 x 1.40 m; 10.616 / 9.472 m |

The placing time is the 100-draw sweep's median, not `placed_s`'s zero-error draw (12.697 /
12.044 s): the site places bays with real errors. A tree without one of these is refused.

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
| Blocks | 44 (one an inverter station), 52 rows each, 4 columns x 11 bands, 1.29 x 1.34 km | derived count; ours shape |
| Tracks | east-west corridors 20 m (two one-way lanes 14 m apart, the cell's pad between); north-south roads 6 m (two lanes) | ours, from the published 4 m tracks |
| Laydown | outside the south-west corner | ours |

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
- **Order.** Rows are built west to east inside a zone, the band south of the cell's corridor
  first; bays from the corridor's end outward, so each bay joins the placed neck behind it heading
  away from it (the 9 enters only that way, library `field.md`). A bay waits for the one before it.
- **Where the cell stands and moves.** The site is cut into zones (a pair of bands either side of a
  corridor, and a width of rows); the cell stands at each zone's centre in that corridor; zones are
  built in a serpentine. A move takes 8 h (ours) once the last bay has left; the rovers drive to the
  new pad. Rules: **never** (the pad nearest the centre), **max200** (the widest zone keeping every
  laden drive within 200 m: 26 rows), **best** (of never and zones of 208, 104, 52, 26 and 13
  rows, the one that builds the site soonest, chosen again for each case).
- **Deliveries.** A shuttle brings kits of 48 bays' parts (12 pallets, 48 tubes, 456 rails) from
  the laydown to the cell's yard (two kits), loading 20 min, unloading 20 min, 4.2 m/s; it leaves as
  soon as the yard has room for a kit.
- **Hours and uptime.** 20 working hours a day, every day. Uptime *u*: after each bay the cell stops
  with its `failures_per_bay`, after each trip a rover with 0.10, each stop long enough that the
  machine is down 1 - *u* of its time (draws from a fixed seed, splitmix64).
- **Traffic.** A rover drives only on lanes, aisles and the short pieces across a corridor between a
  lane and an aisle's mouth or the cell's door; never across a row. Every piece of a planned route
  holds its way (lane, aisle, road, junction, corridor crossing) for the time the rover's body is on
  it; plans are made one at a time and a plan that would bring two rovers closer than their half
  lengths and 1 m, or through each other, waits at its start (at the cell's door, or under the bay
  it just set). `site_check.py` checks the result independently from the record alone.

## The record

JSON lines (gzipped if the path ends `.gz`), one object a line, keys sorted. Times are working
seconds from the first bay (day *d* is [*d H*, (*d*+1) *H*), *H* = hours a day x 3,600; between days
the site stands still). Positions in metres, x east, y north, origin the south-west corner of the tracks.

| `type` | Fields |
|---|---|
| `header` (first) | `format` "site-record 1", `rule`, `rows_per_zone`, `params` (every operation value), `version` (the cell), `inputs` (files read), `cell`, `placing`, `rover` (the values read), `time`, `geometry`: `width_m`, `height_m`, `pitch_m`, `row_length_m`, `module_m`, `row_bays`, `bay_offsets_m` (bay centres from a row's south end), `bay_length_m`, `blocks` (`columns`, `bands`, `rows_each`, `x0`, `y0`), `corridors_y`, `corridor_width_m`, `lane_offset_m`, `roads_x`, `road_width_m`, `cell_pad_m`, `laydown` |
| `row` | `row` [column, band, index], `x` (its line), `y0`, `y1`, `station` the pad it is built from [x, corridor] |
| `cell` | `t`, `x`, `y`, `state` "standing" or "moving" (then `path` and `until`) |
| `rover` | `rover`, `trip` "cell" (through the cell), "out" (laden, ends with the entry and the placing), "back", "relocate", `laden`, `modules`, `points` [[t, x, y], ...]: linear between points; between two trips the rover stands where the first ended |
| `bay` | `row`, `k` (bay in the row from its south end), `modules`, `x`, `y` (its centre), `built` (left the cell), `set` (released), `rover`, `station` |
| `wait` | `who` ("cell" or "rover:N"), `t0`, `t1`, `cause`: cell "fleet", "deliveries", "move", "fault"; rover "queue at the cell", "traffic", "row order", "fault" |
| `delivery` | `t0` (shuttle leaves the laydown), `t1` (kit in the yard), `bays`, `pallets`, `distance_m` |
| `summary` (last) | the figures |

## Checks

`//site:site_test`: the same inputs give the same record; the modules placed equal the site's;
`site_check.py` finds nothing on a small site and on crowded cases; changing the tree's cell or
rover changes the figure; the 200 m rule holds; head-on traffic in an aisle is caught.
`site_check.py` on the reference record (task 333): ok.

## The figures at this commit

FIGURES

## Assumptions of ours

Every value below is ours (`reference_site.json`). Modules a day at the reference case (3,570)
with the value halved and doubled, the best move rule chosen again each time
(`site_sensitivity.py`, task 333); the five the figure is most sensitive to first.

| Assumption | Value | Basis | Halved | Doubled |
|---|---|---|---|---|
| Hours worked a day | 20 h, every day | two 10 h shifts; 4 h for shift changes, charging the fleet, daily checks | 10 h: 1,785 (-50.0 %) | 24 h (bound): 4,284 (+20.0 %) |
| Uptime (cell and each rover) | 0.85 | a first machine below the 90 % availability of a world-class line (S7); faults drawn after each bay at the cell's own failures a bay, after each trip at 0.10 a rover | 0.425: 1,858 (-47.9 %) | 1.0 (bound): 4,097 (+14.8 %) |
| Kits the cell's yard holds | 2 | room for the next load while one is used | 1: 2,740 (-23.3 %): the cell waits for every load | 4: 3,570 (0.0 %) |
| A move of the cell | 8 h | stow, winch both skids onto tilt-bed trailers, drive, winch off to surveyed marks, align, reconnect, a test bay (run 325's method); no time is published | 4 h: 3,720 (+4.2 %) | 16 h: 3,303 (-7.5 %) |
| Bays a row | 10 (85 modules) | published NX rows hold 78-89 modules; 10 keeps the owner's mix in every row | 5: 3,405 (-4.6 %) | 20: 3,682 (+3.1 %) |
| Corridor width | 20 m | two lanes with headland for a laden turn, the cell's pad between | 10 m: 3,575 (+0.1 %) | 40 m: 3,468 (-2.8 %) |
| Columns of blocks | 4 (x 11 bands) | a square field like Bomen's | 2: 3,598 (+0.8 %) | 8: 3,597 (+0.7 %) |
| Gap kept between rovers | 1 m | beyond their half lengths | 0.5: 3,584 (+0.4 %) | 2: 3,551 (-0.5 %) |
| Road width | 6 m | a 4 m track (S5) and the inverter stations' pads | 3: 3,569 (0.0 %) | 12: 3,564 (-0.2 %) |
| Rover stops a trip | 0.10 | how often (not how long: the uptime) | 0.05: 3,571 (0.0 %) | 0.20: 3,571 (0.0 %) |
| Lateral acceleration at a corner | 1.0 m/s² | about a tenth of the rover's tip limit | no change | no change |
| A shuttle load | 48 bays | 12 pallets, 48 tubes, 456 rails, about 21 t on a 13.6 m flatbed | no change | no change |
| Shuttle speed; loading; unloading | 4.2 m/s; 20 min; 20 min | a laden flatbed on site tracks; a telehandler | no change | no change |
| Yard hand's seconds a bay | 45 s | a quarter pallet change, a tube, ten rails | no change (sets people only) | no change |
| Module rating | 620 W | a mid bin of the published 610-635 W | MW a day only, in proportion | |
| Unladen speed | the laden field speed | the step on the tyres binds it, not the load | not varied | |

The fleet (10, the owner's) and the field speed (the envelope's) are not ours: the sweep below
varies them. The working figure rests most on the hours and the uptime, both ours and neither
measured: a cell that has not yet run has no uptime to cite.

## Left to people (library `field.md`)

Each row's first bay joins no placed neck, and published row-end spans (6.90-8.06 m) are not
enterable: 9.9 % of the modules (one bay in ten). Dipped ground adds at most 0.4-1.0 % of bays
(run 312's fleet bound). The figure counts them as placed by the system; a crew setting them
from the rover's bay is not modelled.

## Not modelled

Piles, the tubes' joints at a row's end, wiring (left to others); the cell's own pallet changes
(the layout's dock); charging the fleet (inside the 4 h a day not worked); rain, wind and dust;
slopes (the site is flat); the shuttle's own traffic (on the perimeter track).
