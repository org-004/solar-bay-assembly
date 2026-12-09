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
inputs), `--fleet N`, `--speed V` (field speed, m/s), `--uptime U`, `--rule best|never|max200|ROWS`,
`--in-stop best|yes|no` (moves timed to the daily stop; `best` tries both). `--sweep` prints the same figures over fleets of
5-20, field speeds 1-3 m/s, the three move rules and both uptimes (about 15 min);
`--figure` prints the reference case as one JSON line (`kpi/site.py`, KPI `modules_per_day`).
`python3 site/site_sensitivity.py` halves and doubles each assumption of ours (about 25 min;
`--levers`: the other programs' inputs; `--move`: the move's low and high cases). `python3 site/site_check.py RECORD` checks a record.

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
| `site_film.py` | The films of a record: the whole build from above, and a few rows close by (below, "The films"). |
| `site_clock.py` | Working seconds to the clock, and the hours of daylight the record's day lines carry. |
| `site_sensitivity.py` | Each assumption halved and doubled; the other programs' inputs moved. |
| `site_test.py` | `//site:site_test`. |
| `improvement/` | How the rover cell's design improved by itself, each step with its inference dollars, from `versions.json`, the scorecards' history and `ledger/` (`improvement/improvement.py`, task 354). |
| `half_built.svg` | The picture of the reference case at this commit (`--picture`). |

## Inputs (read at the tree, never copied)

| What | From | Today (v52, `main`) |
|---|---|---|
| The cell's cycle a bay (seconds between bays back to back) | `rover_cell/versions.json`: the newest `chosen` of direction `rover-cell`; its `scores` (bay of 9) and its `m8` twin's: measure `cycle_s` | 136.16 s (9), 128.71 s (8) |
| A rover's time in the cell (tube in to bay out) | the same scores files: figure `one_bay_s` | 146.95 s (9), 143.66 s (8) |
| The cell's faults a bay | the same: measure `failures_per_bay` | 0.166 (9), 0.150 (8) |
| Placing a bay, stopped in the aisle to release | `field_placement/records/mix_sweep.txt`: each type's sweep median "with the entry" | 13.391 s (9), 12.173 s (8) (task 305) |
| The rover's entry (and, mirrored, its exit) | the same: "entry driven" median | 6.246 s (9), 6.160 s (8) |
| Field speed, acceleration | `interfaces/rover_envelope.json` fields `speed_travel`, `accel_travel` | 2.0 m/s (1.0 until task 355), 1.0 m/s² |
| Turning radius, body, bay lengths | the same: `turning_radius`, `length`, `width`, `bays[].length` | 3.29 m; 5.20 x 1.29 m (1.40 until task 355); 10.616 / 9.472 m |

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
  A row's first bay is built one row ahead (after the row before's first bay, before its other
  bays), so that the row-end crew sets it while the rovers set the row before (task 339, ours).
- **Who sets a bay (task 339).** The rovers set every bay but each row's first: it joins no placed
  neck, and published row-end spans (6.90-8.06 m, library `field.md`) leave no pile-free 7.20 m for
  the rover's entry (library `rover.md`). Its rover drives it to its stop in the aisle beside its
  place and stands there while the **row-end crew** (a telehandler with a spreader beam at the row's
  corridor end and two people; ours) lifts it off the cradles and sets it, `row_end_set_s` 600 s
  (ours, no published time); the rover then crosses under the end span unladen (its swept 6.80 m,
  without the laden entry's 0.40 m drive home, fits the shortest 6.90 m; ours) and leaves as from any
  bay. While it stands there, rovers crossing the corridor within a bay's width and the gap of that
  aisle (at its mouth or a cell's door) wait. **The figure counts only the modules the rovers set**
  (the manager, C15, 2026-12-08); the cell builds every bay and its time is counted; the crew's
  modules a day are printed beside it.
- **Where the cell stands and moves.** The site is cut into zones (a pair of bands either side of a
  corridor, and a width of rows); the cell stands at each zone's centre in that corridor; zones are
  built in a serpentine. A move starts once the last bay has left and takes the steps of
  `move_steps` (below, "The cell's move"), 4.17 h; the rovers drive to the new pad. Rules: **never**
  (the pad nearest the centre), **max200** (the widest zone keeping every laden drive within 200 m:
  26 rows), **best** (of never and zones of 208, 104, 52, 26 and 13 rows, each plain and with its
  moves timed to the daily stop, the one that builds the site soonest, chosen again for each case).
- **Moves timed to the daily stop (task 339, R3).** The steps that need no cell power (3.42 h of
  the 4.17) go on through the 4 h stop between working days, worked by the move crew while the
  cell's operators are off and the site's power charges the fleet (ours); the powered steps (stow
  the arms, power on, the test bay) take working time. The zones' cuts inside each strip are moved
  by whole rows (`timed_sizes`, three passes, the best kept) so that the cell finishes a zone just
  before the day's end less the stow, and its move runs in the stop. A strip's last zone cannot be
  moved this way (its end is the strip's), so about half the moves keep their full time.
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

## The cell's move (task 339, R2)

Run 325's method (library `cell-mass-and-transport.md`, "Setting the platforms without a crane"),
step by step: `reference_site.json` `move_steps` (each step's hours, low and high, whether it needs
the cell's power, its basis); `move_hours` is their sum. No maker publishes a time for the whole.
The move crew (ours): two truck drivers with two tilt-bed trailers, two riggers, a surveyor with a
total station; lighting towers at night. Both skids move at once.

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
| 12 | **test bay**: one bay through the cell (a cycle of 136 s at today's version) and its check: rivets, module positions | 0.25 | 0.15 | 0.50 | yes | ours: needs the cell's power |
| | **The move** | **4.17** | 2.61 | 8.12 | | the sum; without cell power 3.42 / 2.16 / 6.62 h |

Published figures used: S8 (a 20,000 lb recovery winch's first-layer line speed, 28 fpm = 8.5 m/min),
S9 (Landoll 440/455 winch options, 85 ft of cable; the 6.5° load angle and 13.2 m deck from the
library), S10 (four tiedowns), S11 (28 s a staked point by total station), S12 (73 s a driven pile).
Before the move and off its path, not counted: the new pad's marks staked out and two posts a skid
driven by the move crew while the cell works. Against the old guess of 8 h the derived move is
4.17 h (2.61-8.12); its pulls, lifts and survey are minutes, and the hours are hand work (securing,
levelling, reconnecting), which is ours. **The 3.42 h without cell power fit the 4 h daily stop
with 0.58 h to spare; the high case's 6.62 h do not** (`site_sensitivity.py --move`).

## The record

JSON lines (gzipped if the path ends `.gz`), one object a line, keys sorted. Times are working
seconds from the first bay (day *d* is [*d H*, (*d*+1) *H*), *H* = hours a day x 3,600; between days
the site stands still). Positions in metres, x east, y north, origin the south-west corner of the tracks.

| `type` | Fields |
|---|---|
| `header` (first) | `format` "site-record 1", `rule`, `rows_per_zone`, `move_in_stop`, `move_h` (hours a move), `zone_sizes` (each strip's zone widths in building order when the cuts are timed; null otherwise), `params` (every operation value, `work_starts_h` among them), `version` (the cell), `inputs` (files read), `commit` (the tree's, 7 characters; "+changes" when the model or an input differs from it; "unknown" outside git), `case` (the params that differ from the reference case; `{}` for it), `site` (`name`, `module_w`, `latitude_deg`, `start_date`), `clock`, `cell`, `placing`, `rover` (the values read), `time`, `geometry`: `width_m`, `height_m`, `pitch_m`, `row_length_m`, `module_m`, `row_bays`, `bay_offsets_m` (bay centres from a row's south end), `bay_length_m`, `blocks` (`columns`, `bands`, `rows_each`, `x0`, `y0`), `corridors_y`, `corridor_width_m`, `lane_offset_m`, `roads_x`, `road_width_m`, `cell_pad_m`, `laydown` |
| `row` | `row` [column, band, index], `x` (its line), `y0`, `y1`, `station` the pad it is built from [x, corridor] |
| `cell` | `t`, `x`, `y`, `state` "standing" or "moving" (then `path` and `until`) |
| `rover` | `rover`, `trip` "cell" (through the cell), "out" (laden, ends with the entry and the placing), "back", "relocate", `laden`, `modules`, `points` [[t, x, y], ...]: linear between points; between two trips the rover stands where the first ended |
| `bay` | `row`, `k` (bay in the row from its south end), `modules`, `x`, `y` (its centre), `built` (left the cell), `set` (released), `rover` (that carried it), `station`, `by` ("rover", or "crew" for a row's first bay) |
| `wait` | `who` ("cell" or "rover:N"), `t0`, `t1`, `cause`: cell "fleet", "deliveries", "move", "fault"; rover "queue at the cell", "traffic", "row order", "fault" |
| `delivery` | `t0` (shuttle leaves the laydown), `t1` (kit in the yard), `bays`, `pallets`, `distance_m` |
| `day` (before the summary) | `day` (working day from 0), `date`, `sunrise_h`, `sunset_h` (local solar time at `latitude_deg`; `site_clock.py`), one a day from `start_date` |
| `summary` (last) | the figures |

Working day *d* starts at `work_starts_h` (06:00, ours) of its day line's date; the site stands
still for the 24 - *H* hours after it (02:00 to 06:00). The latitude (-35.06, Bomen) and the start
date (2019-06-01, the published month) set only the daylight the films show.

## The films (task 334)

```
tools/video/site_film.sh
```

makes a fresh record of the reference case at the commit checked out (refused while `site/` or an
input has uncommitted changes) and one of the table's case where the cell is the limit (fleet 15 at
2 m/s), checks the first with `site_check.py`, and writes, from the records alone
(`site_film.py`): `docs/site/site.mp4` (the whole build from above, 1920x1080, 36 s),
`docs/site/site.gif` (the same at 720 px, the README's), `docs/site/site_close.gif` (a few rows
next to the cell over 2 h of working time, the window the record itself picks: the cell standing
still, the bays set closest to it), `docs/site/site_best.gif` (the other case), the four frames
`site_frames.png` beside them (for review; not committed, since `.gitignore` keeps
`*.png` out of `docs/site/`) and `docs/site/site.json` (what they show and the last frame's
counters), then the README's site section (`tools/evolution/pages.py write`; `pages.py check`
holds it to `site.json`). About 2 min; ffmpeg and DejaVu Sans Mono; raw frames under `$V`
(default `~/video`).

The films in `docs/site/` were made at task 334's commit and show its figure (3,570, which still
counted each row's first bay) until `tools/video/site_film.sh` is run again; they name their commit.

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
rover-set modules and the crew's together are the site's, the crew sets each row's first bay
(task 339, R1); a move's unpowered steps run through the stop, timed zones build the site no later
than plain ones and their record passes `site_check.py` (R3). `site_check.py` on the reference
record (task 339): ok. A back trip may pass under the row line of a bay its rover set (the crew's
bays, from the aisle beside them).

## The figures at this commit

`python3 site/site_run.py` after task 339 (cell v52, placing at 305's record, the envelope of 327):

```
site: Bomen Solar Farm, Wagga Wagga NSW (reference), rebuilt with 620 W modules; 194480 modules of 620 W in 22880 bays, 120.6 MWdc
inputs at solar-bay-assembly: cell v52 (cycle 136.16 / 128.71 s a bay of 9 / 8, in the cell 146.95 / 143.66 s); placing 13.391 / 12.173 s with the entry; rover 1.00 m/s, 1.00 m/s^2
case: fleet 10, field speed 1.0 m/s, uptime 0.85, 20 h a day, cell a station each 104 rows, moves timed to the daily stop (rule best), 11 moves of 4.17 h

modules placed a day by the working system's rovers (over the whole build): 3359
beside it, set by others: 371 modules a day, each row's first bay (2288 bays, 9.9 % of the modules), set by the row-end crew (a telehandler and two people, ours: 10 min a bay, busy 37 % of the working time); the site's whole: 3730 modules a day
MW a day: 2.082 MWdc
days to build: the site 52.1, 100 MW 43.2, 1 GW 432.5; working systems for 1 GW in 90 days: 5
the cell alone (never waiting, same hours): 4161 a day
limit: the cell's moves -- the cell builds 80.7 % of the working time; it waits for the cell's faults (uptime) 14.2 % (555 modules a day), the cell's moves 3.5 % (123 modules a day), the fleet 1.6 % (53 modules a day), deliveries 0.0 % (0 modules a day)
idle: the cell 19.3 %, the rovers 44.3 % (waiting at the cell for a bay)
rovers' time: in the cell 8.9 %, driving 28.1 %, placing and leaving 4.8 %, waiting for traffic 6.95 %, for the bay ahead 0.00 %, faults 6.9 %
longest laden drive 475 m
to the cell a day: 93.3 pallets of 36 modules, 439 tubes, 4168 rails (9.1 shuttle loads of 48 bays)
people a shift feeding the cell (ours): 3 -- shuttle driver busy 39 %, laydown telehandler busy 15 %, yard hand at the cell busy 43 %
left to people (library field.md): row-end bays 9.9 % of the modules (each row's first bay joins no placed neck; published end spans 6.90-8.06 m are not enterable), set by the row-end crew and not counted in the figure; dipped ground up to 0.4-1.0 % more (run 312's fleet bound), still counted
move rules tried (working days): a station each 104 rows, moves timed to the daily stop 52.1, a station each 104 rows 52.5, a station each 52 rows, moves timed to the daily stop 53.7, a station each 52 rows 54.3, a station each 208 rows, moves timed to the daily stop 57.9, a station each 208 rows 57.9, a station each 26 rows, moves timed to the daily stop 58.6, a station each 26 rows 59.3, a station each 13 rows, moves timed to the daily stop 67.1, a station each 13 rows 69.4, never moved 75.6
```

**Before and after task 339** (modules the rovers set a day; each step on top of the one before;
the best rule chosen again each time):

| | Modules a day | Change |
|---|---|---|
| `main` before (task 333's model, every bay counted, moves of 8 h) | 3,570 | |
| R1: each row's first bay set by the row-end crew and not counted (moves still 8 h) | 3,206 | -364 (-10.2 %) |
| R2: the move derived step by step, 4.17 h | 3,335 | +129 (+4.0 %) |
| R3: moves timed to the daily stop (the best rule picks it) | **3,359** | +24 (+0.7 %) |
| Beside it: set by the row-end crew | 371 | the site's whole 3,730 |

R1 alone at no crew time gives 3,215: the crew's 10 min a bay costs 9 modules a day when the
row's first bay is built a row ahead, 220 (2,995) when it is not. R3 at the old 8 h moves gives
+47 (+1.5 %); at 4.17 h the plain rule's moves already cost only 4.4 % of the working time.
`site_sensitivity.py --move`: the move's low case (2.61 h) 3,411 (+1.6 %), its high case (8.12 h,
6.62 h without power: 2.62 h more than the stop) 3,249 (-3.3 %).

`half_built.svg` is the reference case's record at the moment half the bays are set.

**Over fleets, field speeds, move rules and uptimes** (`site_run.py --sweep`; "never" and
"max200" at uptime 1.0 only for the reference fleet and speed). Columns: modules a day, MW a
day, days for the site and for 1 GW, working systems for 1 GW in 90 days, the cell's and the
rovers' idle shares, the cell's waits for the fleet, its moves, its faults and deliveries (%
of the working time), the longest laden drive, and what limits the day:

```
rule    uptime fleet speed  mod/day  MW/day  days  1GW-days sys90 cell-idle rover-idle fleet% moves% faults% deliv% longest-m limit
best     0.85     5   1.0     3235   2.005   60.1    498.6     6     30.0      41.9    2.4   15.3    12.2    0.0       280 the cell's moves
best     0.85     5   2.0     3593   2.227   54.1    448.9     5     22.3      47.8    0.5    8.1    13.6    0.0       441 the cell's moves
best     0.85     5   3.0     3722   2.307   52.3    433.4     5     19.5      41.4    1.4    3.8    14.2    0.0       763 the cell's moves
best     0.85    10   1.0     3570   2.213   54.5    451.8     6     22.7      51.1    1.1    8.1    13.5    0.0       441 the cell's moves
best     0.85    10   2.0     3823   2.370   50.9    421.9     5     17.3      32.9    2.7    0.0    14.6    0.0      1348 the fleet
best     0.85    10   3.0     3908   2.423   49.8    412.7     5     15.4      48.9    0.5    0.0    14.9    0.0      1348 the cell
best     0.85    15   1.0     3652   2.264   53.3    441.6     5     21.0      42.6    3.2    3.8    13.9    0.0       763 the cell's moves
best     0.85    15   2.0     3925   2.433   49.6    411.0     5     15.1      53.1    0.1    0.0    14.9    0.0      1348 the cell
best     0.85    15   3.0     3929   2.436   49.5    410.5     5     15.0      65.5    0.0    0.0    15.0    0.0      1348 the cell
best     0.85    20   1.0     3743   2.321   52.0    430.9     5     19.0      54.7    0.8    3.9    14.3    0.0       763 the cell's moves
best     0.85    20   2.0     3929   2.436   49.5    410.5     5     15.0      64.7    0.0    0.0    15.0    0.0      1348 the cell
best     0.85    20   3.0     3929   2.436   49.5    410.5     5     15.0      74.1    0.0    0.0    15.0    0.0      1348 the cell
best     1.00     5   1.0     3709   2.299   52.4    434.9     5     19.7      37.5    2.2   17.6     0.0    0.0       280 the cell's moves
best     1.00     5   2.0     4180   2.591   46.5    385.9     5      9.6      44.9    0.1    9.5     0.0    0.0       441 the cell's moves
best     1.00     5   3.0     4411   2.735   44.1    365.7     5      4.6      37.8    0.0    4.5     0.0    0.0       763 the cell's moves
best     1.00    10   1.0     4097   2.540   47.5    393.7     5     11.3      44.4    2.0    9.3     0.0    0.0       441 the cell's moves
best     1.00    10   2.0     4451   2.759   43.7    362.4     5      3.7      25.8    3.7    0.0     0.0    0.0      1348 the fleet
best     1.00    10   3.0     4567   2.831   42.6    353.2     4      1.2      42.0    1.2    0.0     0.0    0.0      1348 the cell
best     1.00    15   1.0     4207   2.609   46.2    383.3     5      9.0      38.5    4.6    4.3     0.0    0.0       763 the fleet
best     1.00    15   2.0     4607   2.856   42.2    350.1     4      0.3      46.3    0.3    0.0     0.0    0.0      1348 the cell
best     1.00    15   3.0     4620   2.865   42.1    349.1     4      0.0      60.0    0.0    0.0     0.0    0.0      1348 the cell
best     1.00    20   1.0     4374   2.712   44.5    368.7     5      5.3      51.1    0.8    4.5     0.0    0.0       763 the cell's moves
best     1.00    20   2.0     4619   2.864   42.1    349.2     4      0.0      59.1    0.0    0.0     0.0    0.0      1348 the cell
best     1.00    20   3.0     4620   2.865   42.1    349.1     4      0.0      70.0    0.0    0.0     0.0    0.0      1348 the cell
never    0.85     5   1.0     1639   1.016  118.6    984.0    11     64.5       1.9   58.3    0.0     6.2    0.0      1348 the fleet
never    0.85     5   2.0     2806   1.740   69.3    574.8     7     39.3       8.5   28.6    0.0    10.7    0.0      1348 the fleet
never    0.85     5   3.0     3412   2.115   57.0    472.8     6     26.2      17.6   13.2    0.0    13.0    0.0      1348 the fleet
never    0.85    10   1.0     2604   1.614   74.7    619.4     7     43.7       6.5   33.7    0.0     9.9    0.0      1348 the fleet
never    0.85    10   2.0     3823   2.370   50.9    421.9     5     17.3      32.9    2.7    0.0    14.6    0.0      1348 the fleet
never    0.85    10   3.0     3908   2.423   49.8    412.7     5     15.4      48.9    0.5    0.0    14.9    0.0      1348 the cell
never    0.85    15   1.0     3106   1.926   62.6    519.3     6     32.8      11.7   20.9    0.0    11.8    0.0      1348 the fleet
never    0.85    15   2.0     3925   2.433   49.6    411.0     5     15.1      53.1    0.1    0.0    14.9    0.0      1348 the cell
never    0.85    15   3.0     3929   2.436   49.5    410.5     5     15.0      65.5    0.0    0.0    15.0    0.0      1348 the cell
never    0.85    20   1.0     3408   2.113   57.1    473.3     6     26.3      17.8   13.2    0.0    13.0    0.0      1348 the fleet
never    0.85    20   2.0     3929   2.436   49.5    410.5     5     15.0      64.7    0.0    0.0    15.0    0.0      1348 the cell
never    0.85    20   3.0     3929   2.436   49.5    410.5     5     15.0      74.1    0.0    0.0    15.0    0.0      1348 the cell
never    1.00    10   1.0     2909   1.804   66.9    554.5     7     37.1       4.9   37.0    0.0     0.0    0.0      1348 the fleet
max200   0.85     5   1.0     2222   1.378   87.5    725.8     9     51.9      69.9    0.1   43.4     8.4    0.0       162 the cell's moves
max200   0.85     5   2.0     2224   1.379   87.4    725.2     9     51.9      79.0    0.0   43.5     8.4    0.0       162 the cell's moves
max200   0.85     5   3.0     2224   1.379   87.4    725.2     9     51.9      81.6    0.0   43.5     8.4    0.0       162 the cell's moves
max200   0.85    10   1.0     2224   1.379   87.4    725.2     9     51.9      83.7    0.0   43.5     8.4    0.0       162 the cell's moves
max200   0.85    10   2.0     2224   1.379   87.4    725.2     9     51.9      88.4    0.0   43.5     8.4    0.0       162 the cell's moves
max200   0.85    10   3.0     2224   1.379   87.4    725.2     9     51.9      89.7    0.0   43.5     8.4    0.0       162 the cell's moves
max200   0.85    15   1.0     2224   1.379   87.4    725.2     9     51.9      87.8    0.0   43.5     8.4    0.0       162 the cell's moves
max200   0.85    15   2.0     2224   1.379   87.4    725.2     9     51.9      91.0    0.0   43.5     8.4    0.0       162 the cell's moves
max200   0.85    15   3.0     2224   1.379   87.4    725.2     9     51.9      91.8    0.0   43.5     8.4    0.0       162 the cell's moves
max200   0.85    20   1.0     2224   1.379   87.4    725.2     9     51.9      89.3    0.0   43.5     8.4    0.0       162 the cell's moves
max200   0.85    20   2.0     2224   1.379   87.4    725.2     9     51.9      91.9    0.0   43.5     8.4    0.0       162 the cell's moves
max200   0.85    20   3.0     2224   1.379   87.4    725.2     9     51.9      92.5    0.0   43.5     8.4    0.0       162 the cell's moves
max200   1.00    10   1.0     2428   1.505   80.1    664.4     8     47.5      82.6    0.0   47.5     0.0    0.0       162 the cell's moves

the cell becomes the limit (the fleet, moves and deliveries cost it under 2 % of the time) from:
  rule best, uptime 0.85, 2.0 m/s: fleet 15
  rule best, uptime 0.85, 3.0 m/s: fleet 10
  rule best, uptime 1.00, 2.0 m/s: fleet 15
  rule best, uptime 1.00, 3.0 m/s: fleet 10
  rule never, uptime 0.85, 2.0 m/s: fleet 15
  rule never, uptime 0.85, 3.0 m/s: fleet 10
```

**The inputs of other programs** (`site_sensitivity.py --levers`; the cell's failures a bay set
only how often it stops, so they are not a lever here):

```
reference: 3359 modules a day
rover-cell: cycle a bay -10 %                    3622 (+7.9 %)
rover-cell: cycle a bay -20 %                    3985 (+18.7 %)
rover-cell: a rover's time in the cell -20 %     3369 (+0.3 %)
field-placement: placing halved                  3346 (-0.4 %)
rover: field speed 2.0 m/s                       3469 (+3.3 %)
rover: field speed 2.0 m/s, 2.0 m/s^2            3469 (+3.3 %)
```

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
enterable: 9.9 % of the modules (one bay in ten). Since task 339 the row-end crew sets them
(above, "Who sets a bay") and **the figure leaves them out**; `site_run.py` prints them beside it
(modules a day set by others, and the crew's busy share). Dipped ground adds at most 0.4-1.0 % of
bays (run 312's fleet bound); those are still counted.

**A rover entering along the row (task 339, R6; not modelled).** The first bay has no placed bay
behind it, so a rover could come at it along the row's line from the corridor instead of from the
aisle. It carries the bay centred between the masts (holds 3 and 7 at 3.020 / 7.596 m from the
bay's end): its body spans 2.708-7.908 m from the bay's end, its front 7.908 m. Driving in along
the line, the body passes every point from the row's end to 7.908 m, so the row's end support
(published end spans start at the row's end pile, 6.90-8.06 m to the next) must not stand on the
line within 7.908 m + 0.075 m + 0.15 m (library `field.md`'s pile-face margins) = 8.13 m of the
row's end: an on-line end pile blocks it at any end span. It works only if the end bay's corridor
support is off the rover's path: a pair of posts at least 1.40 m (the body) + 2 x 0.075 m = 1.55 m
apart under a cross beam above the body's 0.70 m, or the end pile driven after the bay is set on a
temporary stand. Either is a change to the field's piles: a lever for field placement (Program 3),
worth 9.9 % of the modules (the crew's 357-372 modules a day) if the crew can be dropped.

## Not modelled

Piles, the tubes' joints at a row's end, wiring (left to others); the cell's own pallet changes
(the layout's dock); charging the fleet (inside the 4 h a day not worked); rain, wind and dust;
slopes (the site is flat); the shuttle's own traffic (on the perimeter track).
