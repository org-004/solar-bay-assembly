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
`--uptime U` (one uptime for the cell and each rover in place of the derived, the rule before task 361), `--rule best|never|max200|ROWS`,
`--in-stop best|yes|no` (moves timed to the daily stop; `best` tries both). `--sweep` prints the same figures over fleets of
5-20, field speeds 1-3 m/s, the three move rules, the derived uptime and 1.0 (about 15 min);
`--figure` prints the reference case as one JSON line (`kpi/site.py`, KPI `modules_per_day`).
`python3 site/site_sensitivity.py` halves and doubles each assumption of ours (about 25 min;
`--levers`: the other programs' inputs; `--move`: the move's low and high cases; `--reset`: the
cell's reset cases, "Stops and uptime"). `python3 site/site_check.py RECORD` checks a record.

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
| `weather_test.py` | `//site:weather_test`: the hours a day are the weather table's (task 358). |
| `weather/` | Task 356's weather study, committed by task 358: `weather.sh` (the one command: fetch, `load.py`, `weather.py`), its tables `tables.md` and `start_month.csv`, and `tip.py` (the wind limits' arithmetic). Below, "Weather". |
| `improvement/` | How the rover cell's design improved by itself, each step with its inference dollars, from `versions.json`, the scorecards' history and `ledger/` (`improvement/improvement.py`, task 354). |
| `improvement/new_part.md` | What a new module or tracker would cost to bring to a passing design: low / central / high in inference dollars and hours, an estimate from analogous changes classified in `improvement/analogues.csv` (`improvement/new_part.py`, task 384). |
| `half_built.svg` | The picture of the reference case at this commit (`--picture`). |

## Inputs (read at the tree, never copied)

| What | From | Today (v53, `main`) |
|---|---|---|
| The cell's cycle a bay (seconds between bays back to back) | `rover_cell/versions.json`: the newest `chosen` of direction `rover-cell`; its `scores` (bay of 9) and its `m8` twin's: measure `cycle_s` | 153.35 s (9), 150.38 s (8) |
| A rover's time in the cell (tube in to bay out) | the same scores files: figure `one_bay_s` | 163.54 s (9), 157.92 s (8) |
| The cell's faults a bay | the same: measure `failures_per_bay` | 0.1657 (9), 0.1494 (8) |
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
- **Hours.** 17.71 working hours a day, every day: the window of 20 h (06:00-02:00, ours)
  less the weather's year average of 2.29 h (below, "Weather"); the hours lost are spread evenly
  over the days, and the rest of the day (6.29 h) is the stop.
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
| 12 | **test bay**: one bay through the cell (a cycle of 153 s at v53) and its check: rivets, module positions | 0.25 | 0.15 | 0.50 | yes | ours: needs the cell's power |
| | **The move** | **4.17** | 2.61 | 8.12 | | the sum; without cell power 3.42 / 2.16 / 6.62 h |

Published figures used: S8 (a 20,000 lb recovery winch's first-layer line speed, 28 fpm = 8.5 m/min),
S9 (Landoll 440/455 winch options, 85 ft of cable; the 6.5° load angle and 13.2 m deck from the
library), S10 (four tiedowns), S11 (28 s a staked point by total station), S12 (73 s a driven pile).
Before the move and off its path, not counted: the new pad's marks staked out and two posts a skid
driven by the move crew while the cell works. Against the old guess of 8 h the derived move is
4.17 h (2.61-8.12); its pulls, lifts and survey are minutes, and the hours are hand work (securing,
levelling, reconnecting), which is ours. **The 3.42 h without cell power fit the daily stop
of 6.29 h (task 358: 4 h outside the window and the weather's 2.29 h) with 2.87 h to spare; the
high case's 6.62 h do not, by 0.33 h** (`site_sensitivity.py --move`; at 20 h the stop was 4 h).

## Weather (task 358; the study is task 356's)

The model works the year-average hours the weather leaves: **17.71 h a day** (`reference_site.json`
`hours_a_day`, basis "derived", source S15), the window of 20 h (06:00-02:00, ours) less **2.29 h**
lost a day over the year at the proposed limits. Task 356's study
(`docs/site-weather/report.md`) found it from ten years (2015-2024) of hourly records at Wagga
Wagga AMO (the airport): NOAA ISD `94910099999` (mean wind, temperature, METAR thunder and dust to
2022-06) and ERA5 gusts and rain (Open-Meteo archive). Its scripts are in `weather/`, and one
command fetches the public records again (no key, about 65 MB, not committed) and writes the
tables, `weather/tables.md` (A1 weather by month, A2 hours lost a day, A3 start month) and
`weather/start_month.csv` (hours banked by day from each month's 1st):

```
site/weather/weather.sh [DATA_DIR]
```

Rerun on 2026-12-09 for task 358, it wrote the study's tables byte for byte (17.71 h stands).
`//site:weather_test` holds `hours_a_day` to table A2's year at the proposed limits, reading the
committed table (never the raw records). An hour is lost when any limit is passed in it; the
limits are derived (no automated builder publishes one; the study's "Limits"):

| Limit set | Gust at 10 m | Rain | Thunder | Heat | Hours lost a day (worst month / best) | Hours worked | Modules a day | Site, days |
|---|---|---|---|---|---|---|---|---|
| stricter | 10 m/s | over 0.2 mm/h | the hour and the next | 35 degC | 4.84 (7.27 Jan / 2.96 Jun) | 15.16 | 2,222 (-14.4 %) | 78.7 |
| **proposed** (the reference) | **12 m/s** | **over 1 mm/h** | **the hour and the next** | **35 degC** | **2.29 (4.12 Jan / 1.05 Jun)** | **17.71** | **2,595** | **67.4** |
| looser | 15 m/s | none | the hour only | 40 degC | 0.53 (0.94 Jan / 0.13 Jun) | 19.47 | 2,853 (+9.9 %) | 61.3 |

Modules the rovers set a day, the best move rule chosen again for each (`site_sensitivity.py
--weather`, task 371 at 646573c: the reference case, cell v53, the cell's uptime derived (3.6-min
reset), fleet 10 at 2 m/s; the change against the proposed limits). Without the weather (the whole
window worked) task 358 had 3,042 at an uptime of 0.85, before the stops were counted. Dust stops every set. Gusts take most of it (1.69 h at 12 m/s), rain over 1 mm/h 0.41,
heat 0.28, thunder and dust 0.15 (each counted alone); each 1 m/s of gust limit near 12 m/s is
about 1 h a day. The hours lost are spread evenly over the days of the year: the model has no
calendar, and its longer daily stop (6.29 h) is where the cell's unpowered move steps may run.

**The start month** (R4; the reference case's year average unchanged). The weather is not even
over the year: January loses 4.12 h a day, June 1.05. Days to build the site from the 1st of each
month at the proposed limits, banking the reference case's working hours (1,194 h: 67.4 days at
17.71 h) as each start's weather allows (`site_sensitivity.py --weather`, task 371 at 646573c, the
reference case; from
`weather/start_month.csv`, the mean of the 2015-2023 starts):

| Start (1st of) | Days to build the site | Against the year average (67.4) |
|---|---|---|
| Jan | 71.9 | +4.5 (+7 %) |
| Feb | 68.1 | +0.7 (+1 %) |
| Mar | 65.8 | -1.6 (-2 %) |
| Apr | 64.1 | -3.3 (-5 %) |
| May | 63.8 | -3.6 (-5 %) |
| Jun | 63.7 | -3.7 (-5 %) |
| Jul | 64.9 | -2.5 (-4 %) |
| Aug | 66.5 | -0.9 (-1 %) |
| Sep | 68.4 | +1.0 (+1 %) |
| Oct | 70.5 | +3.1 (+5 %) |
| Nov | 72.1 | +4.7 (+7 %) |
| Dec | 73.9 | +6.5 (+10 %) |

A June start (Bomen's own, 2019) builds it in 63.7 days, a December start in 73.9: the start month
moves the build by -5 % to +10 % of the year average. The days are interpolated between whole days
(the study's A3, at 1,090 h, counts whole days: 0.3-0.8 days more; `//site:weather_test` holds the
two to within a day).

## Stops and uptime (task 361)

Until task 361 the cell and each rover had one assumed uptime, 0.85 (ours, no basis): each stop was
as long as made the share come out at 0.85, a 2.4-min stop at line K. Runs 357 and 364 found that
hardware costs the cell under 1 %; what sets its uptime is its many small stops (the scorecard's
`failures_per_bay`, each a stop that needs a person: `rover_cell/scores/rates.json`) times how long
a person takes to clear each. The model now counts the cell's downtime from those causes:

- **Process stops.** After a bay that fails (probability `failures_per_bay`, read from the chosen
  version's scorecard as before: 0.1657 a bay of 9, 0.1494 a bay of 8 at v53, 3.89 stops an hour at
  the bay of 9's 153.35 s) the cell stands for `cell_reset_min`, **3.6 min**: an attendant within
  ~30 m of the cell clears a stop in 2 min (S16 Vorne: minor stops "a minute or two"; S17 Chalmers
  2025: micro-stops up to 2 min), 20 % are escalated to a site technician at 10 min (share ours;
  time S17: Chalmers 2025 7-12 min, Alaka et al. 2025 8-10 min a fault): 0.8 x 2 + 0.2 x 10 = 3.6
  (run 364). Automatic retries are not counted: the scorecard's rates count only stops that need a
  person, and no source publishes the share retries clear.
- **Hardware.** `cell_parts.csv`: the cell's parts in series at line L (9 arms, their controllers
  and cameras, the rivet guns and supply units, nutrunners, vacuum pumps, the compressor, the PLC
  and safety, site power), each with its count, MTBF (the arms' from makers' published 40,000-100,000 h,
  S18; the rest ours), repair time and the spares kept on site. q = sum(count x MTTR / MTBF) =
  **0.00603 h down a working hour** (A 0.994; the arms 0.00144). The share is carried on the process
  stops (each stop longer by q x cycle / failures a bay, about 5.6 s), so its expected downtime is
  counted without drawing rare long repairs. Without a spare reducer or motor an arm waits about two
  weeks (~6.7 % of hours, run 357): the spares are part of the reference.
- **The cell's uptime, derived:** A = 1 / (1 + q + failures a bay x reset / cycle) = 0.807 (bay of 9),
  0.819 (bay of 8), **0.813** over the site's bays; `site_run.py` prints it on its `uptime:` line. On
  357's line K inputs (4.39 stops an hour, q 0.00645) the same formula gives 0.787; v53's slower cycle
  makes fewer stops an hour, hence 0.813.
- **Rovers:** `rover_uptime` 0.90 (ours, run 357: hardware q 0.00805, masts dominate; process stops
  0.10 a trip, `rover_stops_a_trip`, with 15 min to reach and reset a rover), separate from the cell's.
  Moving it moves the figure little: 0.85 2,586 (-0.4 %), 1.0 2,602 (+0.3 %).

**The reset time is the lever** (`site_sensitivity.py --reset` for 1.0, 3.6 and 10 min, and
`site_run.py --reset MIN` for 2.0 and 5.0; task 371 at 646573c, the reference case: cell v53,
17.71 h, fleet 10 at 2 m/s), the best move rule chosen again:

| Who clears a stop | Reset | The cell's uptime | Modules the rovers set a day | Days for the site |
|---|---|---|---|---|
| An attendant at the cell, few escalations | 1.0 min | 0.936 | 2,954 (+13.8 %) | 59.2 |
| An attendant at the cell, 2 min | 2.0 min | 0.885 | 2,808 (+8.2 %) | 62.3 |
| **Reference: an attendant, 20 % escalated to a technician** | **3.6 min** | **0.813** | **2,595** | **67.4** |
| A person resets it (357's middle case, ours) | 5.0 min | 0.759 | 2,429 (-6.4 %) | 72.0 |
| No attendant: a roaming technician | 10 min | 0.614 | 1,972 (-24.0 %) | 88.7 |

Each minute a stop takes costs about 125 modules a day (5 %) near the reference. What staffs it:
**one attendant at the cell every shift** (the crew's `cell_attendant`, "The crew"), standing within
~30 m so that a stop is cleared in about 2 min, with the shift's technician for the escalations.
Without the attendant the figure falls by a quarter. Every cut the rover cell makes to its failures a
bay now reaches the site figure by itself: failures a bay -20 % gives 2,682 (+3.4 %, the cell's uptime
0.844), where before task 361 it moved nothing (the uptime was fixed). The cell's hardware is small
beside the stops: q halved 2,601 (+0.2 %), doubled 2,583 (-0.4 %), none 2,608 (+0.5 %).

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
| cell supervision and recovery from faults | technician | 1 a shift | 0 | 1 | shift | the system's |
| cell supervision and recovery from faults | shift lead | 1 a shift | 0 | 1 | shift | the system's |
| rover fleet supervision | fleet supervisor | 1 a shift | 1 | 2 | fleet (one for each 10 rovers) | the system's |
| row-end bays (set by people, not the rovers) | row end crew | 3 a shift | 2 | 4 | shift | others' |
| moving the cell | move crew | 5 a move | 4 | 6 | move | the system's |

- **People a shift are paid the whole 20 h window, the weather's stops included** (task 371;
  `reference_site.json` `crew` `paid`): person-hours = people a shift x the record's working hours
  (its `working_s`: days x `hours_a_day`, 17.71 h) x paid / worked hours a day (20.00 / 17.71). Basis
  (published): the Building and Construction General On-site Award 2020 (MA000020), clause 24.7, the
  award for on-site construction workers in Australia (Bomen, NSW): a worker stood down by inclement
  weather (24.2: rain, high wind, extreme heat, dust) is paid the ordinary rate for ordinary hours, up
  to **32 hours in any 4 weeks**. A rostered worker has 152 ordinary hours in 4 weeks; the weather
  takes 2.29 of each 20 h, 152 x 2.29 / 20 = **17.4 h** a period on the year's mean (January's 4.12 h
  a day: 31.3 h), under the 32 h, so the whole stop is paid (the limit would bind above 32 / 152 x 20 =
  4.21 h a day; `site_crew.py` pays the stop up to it). Ours: every shift hour is an ordinary hour of a
  rostered worker (24.11 pays no stop in overtime) and nobody is sent home (24.13). Until task 371 the
  person-hours counted the 17.71 h worked only (tasks 347, 358), which flattered modules a person-hour
  by 12.9 %. The **move crew** works each move's hours
  (`move_hours`, 4.17 h) and 1 person-hour of prep a move (the new pad staked out, the skids' posts
  driven): person-hours = the record's `moves` x (people x `move_h` + prep). The cell's attendant runs
  the move's powered steps on shift. The daily stop (6.29 h since task 358, the weather's 2.29 h in it) is not crewed but for the move crew.
- **Modules a person-hour, the system's own work:** the modules the rovers set over the system's crew
  (all but the row-end crew). **Everything the site gets from the system:** all the site's modules
  (the rovers' and the row-end crew's) over everyone in the table. Both are simulated.
- **The cases:** low takes each trade's fewest (the feeders' driver also loads, no technician or lead
  of the system's own, two at the row end, four to move); high each trade's most (two yard hands, two
  watching the fleet, four at the row end with a signaller, six to move). Each trade's `how` says why.
- **Left out** (the project's objectives; library `field.md`): piles and their setting, electrical
  work, the fastening of the tubes' joints after placing, commissioning. No wage or cost is modelled.
- **The bar** (claimed, by the makers or the press, S13): by hand 11-15 modules a person-hour; Maximo
  24, Luminous 37.5; Gritt claims 3,000-4,000 panels a day for 8 people (375-500 a person a day; its
  hours are not published).

The lines `site_run.py` prints for the crew are in "The figures at this commit" below.

**At this commit** (paid over the 20 h window, cell v53, 2,595 a day): the system's own work gives **18.5**
modules a paid person-hour, **below** the robot-assisted crews' claimed 24 (Maximo) and 37.5
(Luminous), above the 11-15 by hand; the low crew (4 a shift) gives 32.4, the high (9) 14.4. Over
everyone, **14.4** (11.1-24.0), inside the 11-15 by hand. (Counted over the 17.71 h worked, before task 371,
it was 20.9; task 347's 24.4, level with Maximo's 24, was at 3,469 a day, before the weather and the
cell's stops were counted.) Run 335's
59.5 a feeder-hour counted the 3 feeders only.

What this crew and the system cost, by trade, and their cost a watt beside the cost by hand (internal
only): [`docs/site-cost/README.md`](../docs/site-cost/README.md) (task 366), computed from this model's run.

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

The films in `docs/site/` were remade by `tools/video/site_film.sh` at task 371 (commit 6a42c61:
2,595 modules a day, the rovers' only, 17.71 h worked a day, the cell's uptime 0.813, 67.4 days;
fleet 15, the other film, 2,614 a day; their counters count every module set, the row-end crew's
included); they name their commit. `docs/site/site.json` carries the crew (`site_crew.py`) for the
README's site section.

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
than plain ones and their record passes `site_check.py` (R3); the crew's trades sum to the crew a shift, its person-hours are the record's working hours
(with the weather's stop paid, task 371) and moves times the crews, its feeders cover the model's busy shares, the low crew gives the most
modules a person-hour (task 347); the cell's uptime is 1 / (1 + q + stops a second x reset), q is
the parts table's, the rovers keep their own uptime, a shorter reset raises the figure and
`--uptime` still sets one uptime for the cell and each rover (task 361). `site_check.py` on the reference
record (task 339): ok. A back trip may pass under the row line of a bay its rover set (the crew's
bays, from the aisle beside them).

## The figures at this commit

`python3 site/site_run.py`, rerun by task 371 at 646573c (the site model and inputs as landed; the
reference case: cell v53, placing at 305's record, the envelope of 355: 2.0 m/s in the field; 17.71 h
worked a day of the 20 h window, the weather's year average; the cell's uptime derived from a
3.6-min reset and its parts, the rovers' 0.90; the crew paid the whole window):

```
site: Bomen Solar Farm, Wagga Wagga NSW (reference), rebuilt with 620 W modules; 194480 modules of 620 W in 22880 bays, 120.6 MWdc
inputs at sba: cell v53 (cycle 153.35 / 150.38 s a bay of 9 / 8, in the cell 163.54 / 157.92 s); placing 13.391 / 12.173 s with the entry; rover 2.00 m/s, 1.00 m/s^2
case: fleet 10, field speed 2.0 m/s, uptime 0.81, 17.71 h a day, cell never moved (rule best), 0 moves of 4.17 h
uptime: the cell's 0.813, derived -- stops 0.1657 / 0.1494 a bay of 9 / 8 (3.89 an hour at the bay of 9's cycle) each cleared in 3.6 min (cell_reset_min), and its hardware down 0.00603 h a working hour (site/cell_parts.csv, spares on site); each rover's 0.90 (rover_uptime, ours)

modules placed a day by the working system's rovers (over the whole build): 2595
beside it, set by others: 290 modules a day, each row's first bay (2288 bays, 10.1 % of the modules), set by the row-end crew (a telehandler and two people, ours: 10 min a bay, busy 32 % of the working time); the site's whole: 2885 modules a day
MW a day: 1.609 MWdc
days to build: the site 67.4, 100 MW 55.9, 1 GW 559.0; working systems for 1 GW in 90 days: 7
the cell alone (never waiting, same hours): 3210 a day
limit: the cell -- the cell builds 80.9 % of the working time; it waits for the cell's stops (resets and hardware) 18.4 % (586 modules a day), the fleet 0.7 % (18 modules a day), deliveries 0.0 % (0 modules a day), the cell's moves 0.0 % (0 modules a day)
idle: the cell 19.1 %, the rovers 42.6 % (waiting at the cell for a bay)
rovers' time: in the cell 8.6 %, driving 35.6 %, placing and leaving 4.2 %, waiting for traffic 4.19 %, for the bay ahead 0.00 %, faults 4.9 %
longest laden drive 1348 m
to the cell a day: 72.1 pallets of 36 modules, 339 tubes, 3225 rails (7.1 shuttle loads of 48 bays)
people a shift feeding the cell (ours): 3 -- shuttle driver busy 33 %, laydown telehandler busy 13 %, yard hand at the cell busy 37 %
left to people (library field.md): row-end bays 10.1 % of the modules (each row's first bay joins no placed neck; published end spans 6.90-8.06 m are not enterable), set by the row-end crew and not counted in the figure; dipped ground up to 0.4-1.0 % more (run 312's fleet bound), still counted
people a shift (reference_site.json 'crew', every number ours): 10 -- the system's 7 (yard hand 1, delivery 2, cell attendant 1, technician 1, shift lead 1, fleet supervisor 1), others' 3 (row end crew 3); a move: move crew 5 (0 moves of 4.17 h)
paid hours a day (crew 'paid'): 20.00 -- 17.71 h worked and 2.29 of the weather's 2.29 h stop (MA000020 cl. 24.7: up to 32 h in 152 ordinary hours, 4.21 h a day of the 20 h window; the stop takes 17.4 h of them)
person-hours a day (paid): the system's 140.0, the site's 200.0 (7 and 10 people a shift over 20.00 paid h a day; the move crew 0 person-hours over the build's 67.4 days)
modules a person-hour (simulated): the system's own work 18.5 (2595 rover-set modules a day over 140.0 paid person-hours); everything the site gets from the system 14.4 (2885 modules a day, rover-set and the row-end crew's, over 200.0)
crew cases low / reference / high (each trade's in reference_site.json): people a shift, the system's 4 / 7 / 9, the site's 6 / 10 / 13; modules a person-hour (simulated), the system's 32.4 / 18.5 / 14.4, the site's 24.0 / 14.4 / 11.1
the published bar (claimed, run 335's study, S13): by hand 11-15 modules a person-hour; robot-assisted crews 24 (Maximo) and 37.5 (Luminous); Gritt claims 375-500 panels a person a day (3,000-4,000 for an 8-person crew; hours not published)
move rules tried (working days): never moved 67.4, a station each 208 rows 68.1, a station each 208 rows, moves timed to the daily stop 68.1, a station each 104 rows, moves timed to the daily stop 69.0, a station each 104 rows 69.6, a station each 52 rows, moves timed to the daily stop 71.5, a station each 52 rows 72.4, a station each 26 rows, moves timed to the daily stop 77.0, a station each 26 rows 78.1, a station each 13 rows, moves timed to the daily stop 88.2, a station each 13 rows 89.4
```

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
| Each rover's uptime | 0.85 (ours) | 0.90 (ours, run 357) | +0.05 |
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
task 358's weather, 17.71 working hours of the window, 2,693 (-11.5 %: every wait keeps its share of
the working time, so the figure falls with the hours); task 361's stops, 2,595 (-3.6 %, above).
Task 371 moves no modules: it pays the crew through the weather (modules a person-hour, "The crew").

**History: task 339's steps, at 20 h a day and cell v52, not rerun** (before the weather and v53; modules the rovers set a day; each step on top of the one before;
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
inside a strip: 104 rows 51.8 -> 51.2 days, 52 rows 54.3 -> 53.7 (task 339's "move rules tried" at 20 h),
and at the old 8 h moves +9 a day (3,414). On task 333's tree (1.0 m/s) the same steps gave
3,570 -> 3,206 -> 3,335 -> 3,359 (R3 +24, +0.7 %, at 104 rows).
`site_sensitivity.py --move` at 20 h and v52: the move's low case (2.61 h) 3,496 (+0.8 %), its high case (8.12 h,
6.62 h without power: 2.62 h more than the stop) 3,413 (-1.6 %), there with its moves timed to the stop.

**The move's cases at this tree** (`site_sensitivity.py --move`, task 371 at 646573c, the reference
case: cell v53, 17.71 h, the stop 6.29 h): reference 4.17 h, low 2.61 h and high 8.12 h all give
**2,595** (+0.0 %): the best rule never moves the cell at v53, so the move's time moves nothing. Its
high case's 6.62 h without the cell's power would overrun the stop by 0.33 h, its low leave 4.13 h.

`half_built.svg` is the reference case's record at the moment half the bays are set.

**Over fleets, field speeds, move rules and uptimes** (`site_run.py --sweep`, task 371 at a5eb768, the
site model and inputs as landed: cell v53, 17.71 h a day, the reference case's every other input; "never"
and "max200" at uptime 1.0 only for the reference fleet and speed; "max200" with plain moves). The
uptime column is the cell's: 0.813 is the derived (3.6-min reset, the rovers at their own 0.90), 1.000
sets the cell and each rover to 1.0. Columns: modules the rovers set a day, MW a
day, days for the site and for 1 GW, working systems for 1 GW in 90 days, the cell's and the
rovers' idle shares, the cell's waits for the fleet, its moves, its faults and deliveries (%
of the working time), the longest laden drive, and what limits the day:

```
rule    uptime fleet speed  mod/day  MW/day  days  1GW-days sys90 cell-idle rover-idle fleet% moves% faults% deliv% longest-m limit
best    0.813     5   1.0     2399   1.487   73.0    605.4     7     25.3      39.2    1.7    6.6    17.1    0.0       323 the cell's moves
best    0.813     5   2.0     2529   1.568   69.2    574.2     7     21.3      46.4    0.4    2.9    18.0    0.0       468 the cell's moves
best    0.813     5   3.0     2554   1.583   68.6    568.8     7     20.5      42.0    0.9    1.5    18.1    0.0       763 the cell's moves
best    0.813    10   1.0     2530   1.569   69.2    574.0     7     21.3      56.2    0.2    3.0    18.0    0.0       462 the cell's moves
best    0.813    10   2.0     2595   1.609   67.4    559.0     7     19.1      42.6    0.7    0.0    18.4    0.0      1348 the cell
best    0.813    10   3.0     2613   1.620   66.9    555.1     7     18.6      56.9    0.0    0.0    18.6    0.0      1348 the cell
best    0.813    15   1.0     2556   1.585   68.5    568.2     7     20.4      52.2    0.7    1.6    18.1    0.0       763 the cell's moves
best    0.813    15   2.0     2614   1.620   66.9    555.1     7     18.6      61.3    0.0    0.0    18.6    0.0      1348 the cell
best    0.813    15   3.0     2614   1.621   66.9    555.0     7     18.6      71.2    0.0    0.0    18.6    0.0      1348 the cell
best    0.813    20   1.0     2571   1.594   68.1    564.9     7     20.0      63.3    0.0    1.7    18.2    0.0       763 the cell
best    0.813    20   2.0     2614   1.620   66.9    555.1     7     18.6      71.0    0.0    0.0    18.6    0.0      1348 the cell
best    0.813    20   3.0     2614   1.621   66.9    555.0     7     18.6      78.4    0.0    0.0    18.6    0.0      1348 the cell
best    1.000     5   1.0     2896   1.795   60.5    501.6     6      9.9      28.7    2.6    7.3     0.0    0.0       359 the cell's moves
best    1.000     5   2.0     3092   1.917   56.6    469.7     6      3.8      37.4    0.2    3.6     0.0    0.0       478 the cell's moves
best    1.000     5   3.0     3139   1.946   55.8    462.7     6      2.3      32.2    0.5    1.8     0.0    0.0       763 the cell's moves
best    1.000    10   1.0     3055   1.894   57.3    475.4     6      4.9      45.3    1.2    3.7     0.0    0.0       487 the cell's moves
best    1.000    10   2.0     3185   1.975   55.0    456.1     6      0.9      54.8    0.0    0.9     0.0    0.0       763 the cell
best    1.000    10   3.0     3205   1.987   54.6    452.7     6      0.2      47.8    0.1    0.0     0.0    0.0      1348 the cell
best    1.000    15   1.0     3180   1.972   55.1    456.7     6      1.0      60.4    0.0    1.0     0.0    0.0       502 the cell
best    1.000    15   2.0     3208   1.989   54.5    452.2     6      0.0      53.1    0.0    0.0     0.0    0.0      1348 the cell
best    1.000    15   3.0     3209   1.990   54.5    452.0     6      0.0      65.1    0.0    0.0     0.0    0.0      1348 the cell
best    1.000    20   1.0     3182   1.973   55.0    456.5     6      1.0      69.9    0.0    1.0     0.0    0.0       505 the cell
best    1.000    20   2.0     3209   1.990   54.5    452.1     6      0.0      64.7    0.0    0.0     0.0    0.0      1348 the cell
best    1.000    20   3.0     3209   1.990   54.5    452.0     6      0.0      73.8    0.0    0.0     0.0    0.0      1348 the cell
never   0.813     5   1.0     1301   0.807  134.4   1114.7    13     59.5       3.0   50.2    0.0     9.2    0.0      1348 the fleet
never   0.813     5   2.0     2071   1.284   84.5    700.6     8     35.5      12.5   20.8    0.0    14.7    0.0      1348 the fleet
never   0.813     5   3.0     2399   1.488   72.9    604.6     7     25.2      22.7    8.2    0.0    17.0    0.0      1348 the fleet
never   0.813    10   1.0     2027   1.257   86.3    715.6     8     36.8      11.4   22.4    0.0    14.4    0.0      1348 the fleet
never   0.813    10   2.0     2595   1.609   67.4    559.0     7     19.1      42.6    0.7    0.0    18.4    0.0      1348 the cell
never   0.813    10   3.0     2613   1.620   66.9    555.1     7     18.6      56.9    0.0    0.0    18.6    0.0      1348 the cell
never   0.813    15   1.0     2338   1.450   74.8    620.5     7     27.2      21.1   10.5    0.0    16.6    0.0      1348 the fleet
never   0.813    15   2.0     2614   1.620   66.9    555.1     7     18.6      61.3    0.0    0.0    18.6    0.0      1348 the cell
never   0.813    15   3.0     2614   1.621   66.9    555.0     7     18.6      71.2    0.0    0.0    18.6    0.0      1348 the cell
never   0.813    20   1.0     2482   1.539   70.5    584.5     7     22.7      30.7    5.0    0.0    17.6    0.0      1348 the fleet
never   0.813    20   2.0     2614   1.620   66.9    555.1     7     18.6      71.0    0.0    0.0    18.6    0.0      1348 the cell
never   0.813    20   3.0     2614   1.621   66.9    555.0     7     18.6      78.4    0.0    0.0    18.6    0.0      1348 the cell
never   1.000    10   2.0     3165   1.963   55.3    458.3     6      1.4      31.6    1.4    0.0     0.0    0.0      1348 the cell
max200  0.813     5   1.0     1945   1.206   90.0    746.7     9     39.5      59.0    0.7   24.9    13.9    0.0       162 the cell's moves
max200  0.813     5   2.0     1954   1.212   89.6    743.3     9     39.2      68.3    0.2   25.0    14.0    0.0       162 the cell's moves
max200  0.813     5   3.0     1955   1.212   89.6    743.0     9     39.2      70.7    0.2   25.0    14.0    0.0       162 the cell's moves
max200  0.813    10   1.0     1959   1.214   89.4    741.6     9     39.1      77.7    0.0   25.0    14.0    0.0       162 the cell's moves
max200  0.813    10   2.0     1959   1.214   89.4    741.6     9     39.1      82.7    0.0   25.0    14.0    0.0       162 the cell's moves
max200  0.813    10   3.0     1959   1.214   89.4    741.6     9     39.1      83.8    0.0   25.0    14.0    0.0       162 the cell's moves
max200  0.813    15   1.0     1959   1.214   89.4    741.6     9     39.1      83.4    0.0   25.0    14.0    0.0       162 the cell's moves
max200  0.813    15   2.0     1959   1.214   89.4    741.6     9     39.1      86.8    0.0   25.0    14.0    0.0       162 the cell's moves
max200  0.813    15   3.0     1959   1.214   89.4    741.6     9     39.1      87.6    0.0   25.0    14.0    0.0       162 the cell's moves
max200  0.813    20   1.0     1959   1.214   89.4    741.6     9     39.1      85.7    0.0   25.0    14.0    0.0       162 the cell's moves
max200  0.813    20   2.0     1959   1.214   89.4    741.6     9     39.1      88.4    0.0   25.0    14.0    0.0       162 the cell's moves
max200  0.813    20   3.0     1959   1.214   89.4    741.6     9     39.1      88.9    0.0   25.0    14.0    0.0       162 the cell's moves
max200  1.000    10   2.0     2278   1.412   76.9    637.6     8     29.1      80.1    0.0   29.1     0.0    0.0       162 the cell's moves

the cell becomes the limit (the fleet, moves and deliveries cost it under 2 % of the time) from:
  rule best, uptime 0.813, 1.0 m/s: fleet 20
  rule best, uptime 0.813, 2.0 m/s: fleet 10
  rule best, uptime 0.813, 3.0 m/s: fleet 10
  rule best, uptime 1.000, 1.0 m/s: fleet 15
  rule best, uptime 1.000, 2.0 m/s: fleet 10
  rule best, uptime 1.000, 3.0 m/s: fleet 10
  rule never, uptime 0.813, 2.0 m/s: fleet 10
  rule never, uptime 0.813, 3.0 m/s: fleet 10
  rule never, uptime 1.000, 2.0 m/s: fleet 10
```

**The inputs of other programs** (`site_sensitivity.py --levers`, task 371 at 6a42c61, the site model
as landed; the reference case: cell v53, 17.71 h, the cell's uptime derived from a 3.6-min reset,
fleet 10 at 2 m/s). The field speed is the envelope's since task 355, so its first line repeats the
reference. The cell's cycle is the lever (-10 % gives +7.9 %), then its failures a bay (-20 % gives
+3.4 %); a rover's time in the cell, the placing and the rover's acceleration are noise:

```
reference: 2595 modules a day
rover-cell: cycle a bay -10 %                    2801 (+7.9 %)
rover-cell: cycle a bay -20 %                    3065 (+18.1 %)
rover-cell: failures a bay -20 %                 2682 (+3.4 %)
rover-cell: a rover's time in the cell -20 %     2598 (+0.1 %)
field-placement: placing halved                  2597 (+0.1 %)
rover: field speed 2.0 m/s                       2595 (+0.0 %)
rover: field speed 2.0 m/s, 2.0 m/s^2            2597 (+0.1 %)
```

## Assumptions of ours

Every value below is ours (`reference_site.json`) but the move, derived from its steps (above), and
the hours, derived from the weather (above, "Weather"; the 20 h window they come from is ours), and
the cell's uptime, derived from its stops (above, "Stops and uptime").
Modules the rovers set a day at the reference case (2,595) with the value halved and doubled, the
best move rule chosen again each time (`site_sensitivity.py`, task 371 at 646573c, the reference
case: cell v53, 17.71 h, the cell's uptime derived from a 3.6-min reset, fleet 10 at 2 m/s, the
envelope of 355); the figure is most sensitive to the first rows.

| Assumption | Value | Basis | Halved | Doubled |
|---|---|---|---|---|
| Hours worked a day | 17.71 h, every day (derived) | the window of 20 h (06:00-02:00, ours: two 10 h shifts; 4 h for shift changes, charging the fleet, daily checks) less the weather's 2.29 h a day ("Weather"; its three limit sets there) | 8.86 h: 1,298 (-50.0 %) | 24 h (bound): 3,517 (+35.5 %) |
| Kits the cell's yard holds | 2 | room for the next load while one is used | 1: 2,034 (-21.6 %): the cell waits for every load | 4: 2,595 (0.0 %) |
| Minutes to clear a stop of the cell | 3.6 min | an attendant at the cell clears a stop in 2 min (S16, S17), 20 % escalated to a technician at 10 min (share ours; time S17); the cell's uptime is derived from it (0.813, "Stops and uptime") | 1.8: 2,837 (+9.3 %) | 7.2: 2,204 (-15.1 %) |
| Bays a row | 10 (85 modules) | published NX rows hold 78-89 modules; 10 keeps the owner's mix in every row | 5: 2,304 (-11.2 %): a row's first bay is a fifth of the modules | 20: 2,731 (+5.2 %) |
| Each rover's uptime | 0.90 | run 357: hardware q 0.00805, 0.10 stops a trip, 15 min to reach and reset a rover (ours) | 0.45: 2,531 (-2.5 %) | 1 (bound): 2,602 (+0.3 %) |
| Columns of blocks | 4 (x 11 bands) | a square field like Bomen's | 2: 2,531 (-2.5 %) | 8: 2,591 (-0.2 %) |
| Corridor width | 20 m | two lanes with headland for a laden turn, the cell's pad between | 10 m: 2,597 (+0.1 %) | 40 m: 2,573 (-0.9 %) |
| Gap kept between rovers | 1 m | beyond their half lengths | 0.5: 2,594 (-0.1 %) | 2: 2,580 (-0.6 %) |
| The cell's hardware downtime | 0.00603 h an hour (derived) | `cell_parts.csv`: each part's count x MTTR / MTBF, the arms' MTBF published (S18), the rest ours, spares on site | 0.00302: 2,601 (+0.2 %) | 0.01206: 2,583 (-0.5 %) |
| The row-end crew's time a bay | 600 s | a telehandler and two people lift the bay off the rover and seat it ("Who sets a bay") | 300 s: 2,599 (+0.2 %) | 1,200 s: 2,588 (-0.3 %) |
| Lateral acceleration at a corner | 1.0 m/s² | about a tenth of the rover's tip limit | 0.5: 2,596 (0.0 %) | 2: 2,596 (0.0 %) |
| Road width | 6 m | a 4 m track (S5) and the inverter stations' pads | 3: 2,596 (0.0 %) | 12: 2,595 (0.0 %) |
| Rover stops a trip | 0.10 | how often (not how long: the rovers' uptime) | no change | no change |
| A shuttle load | 48 bays | 12 pallets, 48 tubes, 456 rails, about 21 t on a 13.6 m flatbed | no change | no change |
| A move of the cell | 4.17 h (derived) | the sum of `move_steps` ("The cell's move"); every step scaled | no change | no change |
| Yard hand's seconds a bay | 45 s | a quarter pallet change, a tube, ten rails | no change (sets people only) | no change |
| Shuttle speed; loading; unloading | 4.2 m/s; 20 min; 20 min | a laden flatbed on site tracks; a telehandler | no change | no change |
| Module rating | 620 W | a mid bin of the published 610-635 W | MW a day only, in proportion | |
| Unladen speed | the laden field speed | the step on the tyres binds it, not the load | not varied | |

The fleet (10, the owner's) and the field speed (the envelope's) are not ours: the sweep above
varies them. The working figure rests most on the hours and the cell's reset time: the hours are a
window of ours less a measured weather loss at derived limits; the reset is published for an
attended cell (S16, S17) but its escalated share is ours, and a cell that has not yet run has no
stops of its own to time. Before task 361 one uptime of 0.85 (cell and each rover, ours: S7, a first
machine below a world-class line's 90 %) stood here.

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
(the layout's dock); charging the fleet (inside the 4 h a day outside the window); the weather day by day
and month by month (since task 358 its year average is counted, as hours not worked: "Weather"),
and the wet ground that stops only the rovers (+0.76 h a day lost, the study's sensitivity);
slopes (the site is flat); the shuttle's own traffic (on the perimeter track).
