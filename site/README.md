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
| `header` (first) | `format` "site-record 1", `rule`, `rows_per_zone`, `params` (every operation value, `work_starts_h` among them), `version` (the cell), `inputs` (files read), `commit` (the tree's, 7 characters; "+changes" when the model or an input differs from it; "unknown" outside git), `case` (the params that differ from the reference case; `{}` for it), `site` (`name`, `module_w`, `latitude_deg`, `start_date`), `clock`, `cell`, `placing`, `rover` (the values read), `time`, `geometry`: `width_m`, `height_m`, `pitch_m`, `row_length_m`, `module_m`, `row_bays`, `bay_offsets_m` (bay centres from a row's south end), `bay_length_m`, `blocks` (`columns`, `bands`, `rows_each`, `x0`, `y0`), `corridors_y`, `corridor_width_m`, `lane_offset_m`, `roads_x`, `road_width_m`, `cell_pad_m`, `laydown` |
| `row` | `row` [column, band, index], `x` (its line), `y0`, `y1`, `station` the pad it is built from [x, corridor] |
| `cell` | `t`, `x`, `y`, `state` "standing" or "moving" (then `path` and `until`) |
| `rover` | `rover`, `trip` "cell" (through the cell), "out" (laden, ends with the entry and the placing), "back", "relocate", `laden`, `modules`, `points` [[t, x, y], ...]: linear between points; between two trips the rover stands where the first ended |
| `bay` | `row`, `k` (bay in the row from its south end), `modules`, `x`, `y` (its centre), `built` (left the cell), `set` (released), `rover`, `station` |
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
rover changes the figure; the 200 m rule holds; head-on traffic in an aisle is caught.
`site_check.py` on the reference record (task 333): ok.

## The figures at this commit

`python3 site/site_run.py` on `main` after task 333 (cell v52, placing at 296's record, the
envelope of 217). Task 355 set the envelope's `speed_travel` to 2.0 m/s and `width` to 1.29 m: the
reference case then gives 3,819 modules a day (2.368 MW, the site in 50.9 days, 1 GW in 422.3, 5
working systems for 1 GW in 90 days; the fleet limits it, the cell never moves); the width alone
moves nothing. The printout below is before it (`interfaces/README.md`, task 355):

```
site: Bomen Solar Farm, Wagga Wagga NSW (reference), rebuilt with 620 W modules; 194480 modules of 620 W in 22880 bays, 120.6 MWdc
inputs at solar-bay-assembly: cell v52 (cycle 136.16 / 128.71 s a bay of 9 / 8, in the cell 146.95 / 143.66 s); placing 13.391 / 12.173 s with the entry; rover 1.00 m/s, 1.00 m/s^2
case: fleet 10, field speed 1.0 m/s, uptime 0.85, 20 h a day, cell a station each 104 rows (rule best), 11 moves of 8 h

modules placed a day (over the whole build): 3570
MW a day: 2.213 MWdc
days to build: the site 54.5, 100 MW 45.2, 1 GW 451.8; working systems for 1 GW in 90 days: 6
the cell alone (never waiting, same hours): 4621 a day
limit: the cell's moves -- the cell builds 77.3 % of the working time; it waits for the cell's faults (uptime) 13.5 % (559 modules a day), the cell's moves 8.1 % (314 modules a day), the fleet 1.1 % (40 modules a day), deliveries 0.0 % (0 modules a day)
idle: the cell 22.7 %, the rovers 51.1 % (waiting at the cell for a bay)
rovers' time: in the cell 8.5 %, driving 26.8 %, placing and leaving 1.1 %, waiting for traffic 6.44 %, for the bay ahead 0.00 %, faults 5.9 %
longest laden drive 441 m
to the cell a day: 99.2 pallets of 36 modules, 420 tubes, 3990 rails (8.7 shuttle loads of 48 bays)
people a shift feeding the cell (ours): 3 -- shuttle driver busy 37 %, laydown telehandler busy 15 %, yard hand at the cell busy 41 %
left to people (library field.md): row-end bays 9.9 % of the modules (each row's first bay joins no placed neck; published end spans 6.90-8.06 m are not enterable), dipped ground up to 0.4-1.0 % more (run 312's fleet bound); the figure counts them as placed
move rules tried (working days): a station each 104 rows 54.5, a station each 208 rows 58.2, a station each 52 rows 58.7, a station each 26 rows 68.3, never moved 74.7, a station each 13 rows 87.4
```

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
reference: 3570 modules a day
rover-cell: cycle a bay -10 %                    3854 (+7.9 %)
rover-cell: cycle a bay -20 %                    4087 (+14.5 %)
rover-cell: a rover's time in the cell -20 %     3574 (+0.1 %)
field-placement: placing halved                  3562 (-0.2 %)
rover: field speed 2.0 m/s                       3823 (+7.1 %)
rover: field speed 2.0 m/s, 2.0 m/s^2            3826 (+7.2 %)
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
enterable: 9.9 % of the modules (one bay in ten). Dipped ground adds at most 0.4-1.0 % of bays
(run 312's fleet bound). The figure counts them as placed by the system; a crew setting them
from the rover's bay is not modelled.

## Not modelled

Piles, the tubes' joints at a row's end, wiring (left to others); the cell's own pallet changes
(the layout's dock); charging the fleet (inside the 4 h a day not worked); rain, wind and dust;
slopes (the site is flat); the shuttle's own traffic (on the perimeter track).
