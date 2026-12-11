# What one working system costs to buy, and what it and its crew add to a watt installed

Task 336 made the first figure on a branch; task 366 put it on `main`, computed from the site model's own
current figures, with the crew paid by trade. Task 368 recomputed it on the new chosen cell, v54 (line M:
KR 10 rivet arms with battery rivet tools, no compressed air; its new rows' prices are ours,
`prices.csv`), and task 381 lightened its skids. Task 375 reprices it at the daylight window
(07:00-18:00 every day, the site model's new reference) with the hours paid weighted by the award.
Program 5 (site). **Internal only, not for outsiders: a rough figure, a range, and most of it rests on
our own prices.** One working system is the chosen cell (the version the output below names, on its two skids), the reference
fleet of 10 rovers and a spares kit for both.

<!-- site_cost.py --write: begin summary (from the output below; do not edit) -->
- **Capital: USD 2.33 M to 5.39 M (mid 3.86 M).** The spares kit is USD 0.11-0.23 M of it.
- **78 % of the mid rests on prices that are ours.** Published list, dealer and used-market prices
  carry 22 %. The 10 rovers are 55 % of the mid, and no part of a rover's price is known beyond its
  sensors and scanners.
- **At 5 years and 80 % of days worked, the system costs 0.91-2.91 cents a watt installed (mid 1.89)**,
  over the 830 modules a day (0.514 MW) the rovers set. **The whole site, with the row-end crew's
  people and its 93 modules a day added, costs 1.05-3.34 (mid 2.15).** By hand, mechanical tracker
  labour costs 0.59-1.22 cents a watt, and setting modules alone 0.54-0.73 (run 335's sources).
- **At the reference the system's range overlaps the hand's, and so does the whole site's**
  (tracker labour 0.59-1.22).
  The system's mid (1.89) lies above the hand's range, the whole site's (2.15) above it.
- **People are 61 % of the system's figure** (at the reference, low and high together): 7 a shift on
  the system and 3 at the row end (task 347's crew).
- **The three assumptions it is most sensitive to** (the system at 5 y, 80 %, mid 1.89): the crew by trade at its low / high case (site_crew.py), at the mid hours and factor (1.355 / 2.226); life 3 y / 10 y (2.233 / 1.633); hours paid 15.43 / 17.43 h x loaded factor 1.5 / 2.0, the reference crew (1.664 / 2.137).
  The site model's MW a day: ±10 % gives 2.095 / 1.723.
<!-- site_cost.py --write: end summary -->

The bullets above are written by `python3 -I docs/site-cost/site_cost.py --write` from the output at this commit
(below); `--check` and `//docs/site-cost:summary_test` fail when they differ (task 403). So are the award's
figures in "Cost a watt: how it is counted" and the rovers' total in "What it does not settle" (task 404).

History, not rerun: how the figure moved at each task.

- **How it moved (task 400): the technician based at the cell (the cell's reset 4.08 min, was 4.6)
  sets 2.6 % more modules with the same people: the system's mid fell from 1.21 to 1.18, the whole
  site's from 1.38 to 1.34** (before: `main` 7b88d5b, task 399).
- **How it moved before (task 375): the system's mid rose from 0.75 to 1.21 (+61 %), the whole site's from
  0.86 to 1.38 (+60 %)** (before: `main` 76d8afd, v54 at the 20 h window, as task 368 left it). The
  daylight window halves the modules a day (2,651 to 1,299, -51 %: 9.11 h worked a day for 17.71, and
  the 4.6-min reset), so every dollar a day is spread over half the watts. The hours paid a worked day
  fell only from 20-24 h (two 10 h shifts, unweighted) to 15.43-17.43 (one 11 h shift a day, weighted
  1.403 for overtime past 8 h, Saturdays and Sundays under the award, MA000020; the crew rotated to
  cover 7 days): the people a day cost 26 % less, the watts are 51 % fewer. Capital and wear a watt
  double (0.15 to 0.32 and 0.05 to 0.11 at the mid), people rise half again (0.49 to 0.74).

Before and after (5 y, 80 % of days, US cents a watt):

| | task 336 (branch, 808596e) | task 366 (d4ffb1f; 371 unchanged) | tasks 368, 381 (`main` 76d8afd) | task 375 (9e7912a) | task 400 (362fd4b) |
|---|---|---|---|---|---|
| cell, fleet | v52 line K, 10 rovers | v53 line L, 10 rovers, spares kit | v54 line M, 10 rovers, spares kit | the same | v55 line N, the same |
| capital, USD | 2.38-5.62 M (mid 4.00) | 2.48-5.75 M (mid 4.11) | 2.26-5.14 M (mid 3.70) | the same | the same |
| share on our prices (mid) | 79 % | 81 % | 80 % | 80 % | 80 % |
| hours | 20 h window | 20 h window, 17.71 h worked | the same | 07:00-18:00 every day, 9.11 h worked | the same |
| MW a day counted | 2.213 (every bay, uptime 0.85, 1.0 m/s) | 1.609 rover-set (derived uptime 0.813, 2 m/s); site 1.789 | 1.643 rover-set (uptime 0.809); site 1.827 | 0.805 rover-set (uptime 0.769 at a 4.6-min reset); site 0.895 | 0.826 rover-set (uptime 0.789 at a 4.08-min reset, the technician at the cell); site 0.918 |
| people a shift | 5 (3 feeders and 2 others) | 7 the system's by trade, 3 the row-end crew's, 5 a move | the same | the same, one 11 h shift a day, rotated over 7 days (2.03 people a position) | the same |
| hours paid a worked day | 20-24 | 20-24 | 20-24 | 15.43-17.43 (award-weighted) | the same |
| the system | 0.29-0.61 (mid 0.45) | 0.36-1.23 (mid 0.78) | 0.34-1.18 (mid 0.75) | 0.58-1.86 (mid 1.21) | 0.57-1.82 (mid 1.18) |
| the whole site | not counted | 0.43-1.43 (mid 0.90) | 0.41-1.37 (mid 0.86) | 0.68-2.14 (mid 1.38) | 0.66-2.09 (mid 1.34) |
| against hand (0.59-1.22) | overlapping | overlapping | overlapping | overlapping; the mid at the hand's top | the same |

These figures are costs, not a price to a builder. They include no margin, no warranty and no
first-of-a-kind engineering of the rover or the cell. The business model is out of scope.

## Run it

```
python3 -I docs/site-cost/site_cost.py          # runs the site model and prints every table below (about a minute)
python3 -I docs/site-cost/site_cost.py --write  # also pastes the output below and writes the summary bullets from it
python3 -I docs/site-cost/site_cost.py --check  # fails if a row is unpriced, a trade unpaid, or this README's output or summary differs
```

Since task 440 `--write` also stamps `fingerprint.json` here (a hash of everything a run reads: the site model's
inputs and code, the prices, assumptions, the cell's rows and the chosen version's entry, and of the output pasted
below), and `--check` skips the model (under a second) while the stamp is the tree's; `--check --full` always runs it.

`tools/check.sh` runs `--check`: a change to the site model, its crew, the cell's rows or the prices that
moves a figure fails until `--write` is run again (task 403: it writes the output and the bullets; nothing is
pasted by hand). `//docs/site-cost:summary_test` checks the bullets against the output below without a run.

The script copies no figure of the site model. It runs it at the tree and reads:

- **the site model's reference case** (`site/site_run.py`'s `run_case`, as `python3 site/site_run.py` prints
  it): the chosen cell version and its layout, the fleet, the hours worked a day, modules and MW a day of
  rover-set modules, the row-end crew's modules a day, the days and the cell's moves;
- **the crew** (`site/site_crew.py`'s `crew`, from `site/reference_site.json` `crew`): each trade's people
  a shift (a move for the move crew) in the low, reference and high cases, its part (the system's or the
  others'), and the move crew's person-hours over the build;
- **the cell's items**: the chosen layout's rows of `rover_cell/mass/rows.csv`, the list the scorecard counts;
- `prices.csv`: one price line an item or a group, with low, high, currency, basis, source, URL and date;
- `assumptions.json`: the wage of each trade, hours paid, the loaded factor, power, wear, transport, the
  spares kit's rule and the hand bar, each with its basis.

Each `rows.csv` row is matched to the first `prices.csv` line whose `match` pattern it contains. A row
priced `kg` is costed by its mass, and one priced `each` by its count. Rover lines are counted per rover
and multiplied by the fleet. Integration is a share of the cell's hardware. A spares line whose `match`
is `=key` takes that line's price a unit and its basis.

## Bases

| basis | meaning |
|---|---|
| `list` | a maker's or a distributor's published list price (URL, date) |
| `market` | a dealer's, distributor's or used-market asking price, or a published price guide (URL, date) |
| `steel_kg` | fabricated structural steel per kilogram, with its source, times the row's mass |
| `ours` | our estimate. A line whose low and high have different bases takes the weaker, so a line with any guessed bound counts as ours |

A figure marked "search summary" in `prices.csv` was read from a search engine's extract, not from the
page itself (task 336). The wages were read from the BLS public API (below).

## Cost a watt: how it is counted

- **Capital** is spread straight-line over the life, with no salvage and no interest. An 8 %/yr capital
  charge appears in the sensitivity table.
- **Watts a year** = MW a day x 365 x the share of days worked. The system's MW a day is the rover-set
  modules'; the whole site's adds the row-end crew's. Days lost to moving between sites fall inside the
  days not worked (ours).
- **People, by trade** (task 347's crew). Each trade is paid at the mean of its occupations' wages,
  weighted by its reference people: BLS OEWS May 2025, national, all industries, hourly mean
  (published; series `OEUN0000000000000<SOC>03`, read 2026-12-09). Which occupation stands for which
  trade is ours. **Hours paid (task 375):** each shift position is filled 07:00-18:00 every day (the
  site model's reference window, `site/reference_site.json` `hours_a_day` `windows`), one 11 h shift
  a day, paid whether the weather stops the work or not (MA000020 cl. 24.7, as task 371 found). The
  award (Building and Construction General On-site Award 2020, MA000020, `assumptions.json`
  `people.award`) pays ordinary hours up to 8 a shift on weekdays, then 150 % for 2 h and 200 %; on
  Saturday 150 % for 2 h then 200 %; on Sunday 200 %. `site_cost.py` weights each day of the window by
  it and averages the week (the figures in the bullet below). Before task 375 the shift trades were
  paid 20-24 h a worked day unweighted, the two 10 h shifts of the 20 h window (history, not rerun).
  The move crew is paid its own person-hours over the build (0 at the reference: the cell is never
  moved). Every pay is times a loaded factor of 1.5-2.0 (ours). The row-end crew is counted only in the whole
  site's figure. Task 336's `others_a_shift` (2 people) is gone: every person is in one trade.
<!-- site_cost.py --write: begin award (from the output below; do not edit) -->
- **Hours paid, from the output below:** the award's rates over the window give **1.403** paid hours an hour
  worked, **15.43 h** paid a worked day (ordinary-hour equivalents), and 17.43 h with a 1 h hand-over
  each day (ours). Covering 7 days lawfully means rotating the crew: 77 h a week a position over 38
  ordinary hours a person is 2.03 people on the payroll a position; the rotation changes the head count, not
  the hours paid. The low case takes each trade's low people, 15.43 h and 1.5; the high takes the high,
  17.43 h and 2.0; the mid takes the reference crew at 16.43 h and 1.75.
<!-- site_cost.py --write: end award -->
- **Spares kit** (capital, bought once): for the cell, the spares that `site/cell_parts.csv` puts on site
  (task 361's parts table, whose hardware downtime assumes them), each priced at its own line; for the
  fleet, one wheel drive, one steering actuator, two inverters, two tyres, a battery pack, a scanner,
  a profiler, a navigation set and a charger for each 10 rovers (ours).
- **Power**: cell 30-60 kW and rover 1.5-3 kW averages (ours), over the site model's working hours a
  day, at USD 0.086-0.134/kWh (EIA 2025, industrial to commercial).
- **Wear**: 5-10 % of hardware a year, from published guides (ours); unchanged since task 336.
- **Transport a site**: two heavy loads for the skids, one flatbed for every two rovers and one more,
  over 300-1,500 miles (ours), at published heavy-haul and step-deck rates, plus fees and a crew to
  set the system up at the next site (ours). It is spread over the site's MWdc.
- **By hand**: run 335's 118-244 labour hours a MW, and 11-15 modules a person-hour, both at USD 50 an hour.
- **What each figure covers.** The hand figure counts labour only. The system's figure counts its
  whole cost over the modules the rovers set; the whole site's adds the row-end crew. Neither counts
  piles, electrical work, the telehandlers and the shuttle's flatbed (yard, laydown and row end), nor
  the site's lighting and power supply.

## Output at this commit

<!-- site_cost output -->
```
## The site model's figures at this tree (site/site_run.py's reference case, run here)

cell v62 (rover_cell_line_q_dock), fleet 10, 5.62 h worked a day, the cell's uptime 0.770, 0 moves of the cell
rover-set: 830 modules a day, 0.514 MW a day; the row-end crew's: 93 modules a day; the site's whole: 922 modules a day, 0.572 MW a day; the site 120.6 MWdc in 210.9 days
people a shift low / reference / high: the system's 4 / 7 / 9, the row-end crew 2 / 3 / 4; the move crew 4 / 5 / 6 a move

## Priced list: rover_cell_line_q_dock (140 rows of rover_cell/mass/rows.csv), 10 rovers and the spares kit, USD

| line | scope | qty | low | high | basis |
|---|---|---|---|---|---|
| rv_mast | rover | 20 | 240,000 | 600,000 | ours |
| rv_profiler | rover | 20 | 217,140 | 320,000 | ours |
| integration | system | 1 | 91,666 | 404,264 | ours |
| controls_eng | system | 1 | 96,000 | 360,000 | ours |
| kr10_set | cell | 6 | 131,340 | 239,004 | market |
| rv_wheel_drive | rover | 40 | 120,000 | 240,000 | ours |
| rv_inverters | rover | 100 | 100,000 | 250,000 | ours |
| rv_battery | rover | 300 kWh | 105,000 | 240,000 | ours |
| rv_steer | rover | 40 | 83,800 | 240,000 | ours |
| kr210_set | cell | 2 | 51,205 | 240,000 | market |
| rv_cradle | rover | 20 | 80,000 | 200,000 | ours |
| rv_build | rover | 10 | 50,000 | 200,000 | ours |
| zivid | cell | 10 | 112,761 | 125,290 | market |
| rv_camera | rover | 10 | 112,761 | 125,290 | market |
| commissioning | system | 1 | 60,000 | 150,000 | ours |
| rv_scanner | rover | 20 | 85,780 | 107,820 | market |
| rv_nav | rover | 10 | 50,000 | 120,000 | ours |
| rv_wiring | rover | 10 | 40,000 | 100,000 | ours |
| kr20_set | cell | 2 | 37,000 | 90,000 | market |
| module_gripper | cell | 2 | 30,000 | 80,000 | ours |
| lidar | cell | 4 | 24,000 | 81,990 | ours |
| cell_safety | cell | 2 | 40,000 | 60,000 | ours |
| rv_charger | rover | 10 | 20,000 | 60,000 | ours |
| rv_imu | rover | 10 | 27,530 | 38,430 | list |
| sp_arm_drives | spares_cell | 3 | 18,000 | 45,000 | ours |
| rv_frame | rover | 6,000 kg | 19,860 | 39,660 | steel_kg |
| rail_gripper | cell | 2 | 16,000 | 40,000 | ours |
| pf6000 | cell | 2 | 16,000 | 30,000 | ours |
| presenter_rest | cell | 4 | 12,000 | 32,000 | ours |
| bv4500 | cell | 8 | 12,000 | 28,000 | ours |
| qst | cell | 2 | 12,000 | 24,000 | ours |
| sp_rv_battery | spares_fleet | 30 kWh | 10,500 | 24,000 | ours |
| cell_pc | cell | 2 | 10,000 | 24,000 | ours |
| bowl_drive | cell | 4 | 10,000 | 24,000 | ours |
| bowl | cell | 4 | 8,000 | 24,000 | ours |
| skid_steel | cell | 3,148 kg | 10,420 | 20,808 | steel_kg |
| canopy_c1 | cell | 3,101 kg | 10,015 | 19,999 | ours |
| plc | cell | 1 | 8,000 | 20,000 | ours |
| sp_rv_profiler | spares_fleet | 1 | 10,857 | 16,000 | ours |
| sp_lidar | spares_cell | 1 | 6,000 | 20,497 | ours |
| sp_camera | spares_cell | 1 | 11,276 | 12,529 | market |
| sp_pf6000 | spares_cell | 1 | 8,000 | 15,000 | ours |
| arm_cables | cell | 158 kg | 6,320 | 15,800 | ours |
| platform_cabling | cell | 2 | 6,000 | 16,000 | ours |
| twin_mount | cell | 4 | 6,000 | 16,000 | ours |
| dist_fittings | cell | 2 | 6,000 | 16,000 | ours |
| rv_tyres | rover | 40 | 6,000 | 16,000 | ours |
| pedestal_steel | cell | 2,070 kg | 6,852 | 13,683 | steel_kg |
| xy_float | cell | 4 | 6,000 | 14,000 | ours |
| sp_spindle | spares_cell | 1 | 6,000 | 12,000 | ours |
| sp_computer | spares_cell | 1 | 5,000 | 12,000 | ours |
| sp_rv_nav | spares_fleet | 1 | 5,000 | 12,000 | ours |
| cam_mount | cell | 10 | 3,000 | 8,000 | ours |
| sp_arm_boards | spares_cell | 1 | 3,000 | 8,000 | ours |
| ecbpi | cell | 4 | 3,200 | 7,200 | ours |
| grating | cell | 447 kg | 3,576 | 6,705 | ours |
| sp_scanner | spares_cell | 1 | 4,289 | 5,391 | market |
| sp_rv_scanner | spares_fleet | 1 | 4,289 | 5,391 | market |
| sp_rv_drive | spares_fleet | 1 | 3,000 | 6,000 | ours |
| sp_bowl_drive | spares_cell | 1 | 2,500 | 6,000 | ours |
| sp_rv_steer | spares_fleet | 1 | 2,095 | 6,000 | ours |
| sp_plc | spares_cell | 1 | 2,000 | 6,000 | ours |
| sp_rv_charger | spares_fleet | 1 | 2,000 | 6,000 | ours |
| uline | cell | 4 | 3,880 | 3,980 | list |
| sp_rv_inverters | spares_fleet | 2 | 2,000 | 5,000 | ours |
| huck_nose | cell | 8 | 1,600 | 4,800 | ours |
| sp_rivet_tool | spares_cell | 1 | 1,500 | 3,500 | ours |
| saxm_cup | cell | 32 | 960 | 3,840 | ours |
| magazine_fit | cell | 1 | 1,000 | 3,000 | ours |
| trigger_io | cell | 4 | 800 | 3,200 | ours |
| sp_curtain | spares_cell | 1 | 1,000 | 3,000 | ours |
| rittal | cell | 3 | 1,200 | 2,700 | ours |
| magazine_frame | cell | 64 kg | 1,274 | 2,548 | ours |
| supply_cable | system | 1 | 1,000 | 2,500 | ours |
| tool_battery | cell | 8 | 800 | 2,000 | ours |
| sp_pump | spares_cell | 1 | 800 | 1,800 | ours |
| dock_490_steel | cell | 218 kg | 722 | 1,441 | steel_kg |
| sumner | cell | 2 | 500 | 1,000 | ours |
| dock_490_jack | cell | 2 | 200 | 1,200 | ours |
| tray | cell | 24 | 360 | 960 | ours |
| sp_rv_tyres | spares_fleet | 2 | 300 | 800 | ours |
| tool_charger | cell | 2 | 120 | 400 | ours |
| in_arm_set | cell | 20 | 0 | 0 | market |

## Totals, USD

| part | low | high |
|---|---|---|
| the cell's items | 611,104 | 1,347,547 |
| 10 rovers | 1,357,871 | 2,897,200 |
| integration, engineering, commissioning, supply cable | 248,666 | 916,764 |
| spares kit, the cell (site/cell_parts.csv's spares) | 69,365 | 150,717 |
| spares kit, the fleet | 40,041 | 81,191 |
| **one working system** | **2,327,047** | **5,393,420** |

| basis of the price | share of the low | of the high | of the mid |
|---|---|---|---|
| list | 1.3 % | 0.8 % | 1.0 % |
| market | 23.7 % | 17.6 % | 19.4 % |
| steel_kg | 1.6 % | 1.4 % | 1.5 % |
| ours | 73.4 % | 80.2 % | 78.1 % |

TOTAL one working system: USD 2.33 M to 5.39 M (mid 3.86 M); on prices that are ours: 78 % of the mid (73 % of the low, 80 % of the high)

Five lines that carry most of it (by mid):

1. rv_mast (rover, ours): USD 240 k-600 k, 10.9 % of the mid
2. rv_profiler (rover, ours): USD 217 k-320 k, 7.0 % of the mid
3. integration (system, ours): USD 92 k-404 k, 6.4 % of the mid
4. controls_eng (system, ours): USD 96 k-360 k, 5.9 % of the mid
5. kr10_set (cell, market): USD 131 k-239 k, 4.8 % of the mid

The five together: 35.0 % of the mid.

## People by trade (site/reference_site.json 'crew'; wages BLS OEWS May 2025 means, which occupation is ours)

Hours paid (task 375, the award MA000020 over the reference window, 07:00-18:00 every day): a paid-hour weight of 1.403 on the hours worked, 15.43 h paid a worked day (ordinary-hour equivalents), 17.43 with a 1 h hand-over; the 7 days covered by rotating the crew, 2.03 people on the payroll a position (77 h a week) at 38 ordinary hours a week.

USD a worked day at the reference crew, 16.43 h paid a worked day and a loaded factor of 1.75 (the mids of 15.43-17.43 h and 1.5-2.0).

| trade | part | people low / ref / high | USD an hour | occupations (SOC) | USD a worked day |
|---|---|---|---|---|---|
| yard hand | the system | 1 / 1 / 2 a shift | 23.25 | 1 53-7051 | 668 |
| delivery | the system | 1 / 2 / 2 a shift | 25.98 | 1 53-3032, 1 53-7051 | 1,494 |
| cell attendant | the system | 1 / 1 / 1 a shift | 26.11 | 1 51-9161 | 751 |
| technician | the system | 0 / 1 / 1 a shift | 32.91 | 1 49-9041 | 946 |
| shift lead | the system | 0 / 1 / 1 a shift | 36.83 | 1 51-1011 | 1,059 |
| fleet supervisor | the system | 1 / 1 / 2 a shift | 36.74 | 1 17-3024 | 1,056 |
| row end crew | row end | 2 / 3 / 4 a shift | 29.18 | 1 47-2073, 2 47-2231 | 2,517 |
| move crew | the system | 4 / 5 / 6 a move | 29.91 | 2 53-3032, 2 49-9096, 1 17-3031 | 0 |
| **the system's** | | | | | **5,975** |
| **the whole site's** | | | | | **8,492** |

## Cost a watt installed, US cents (the system: 0.514 MW a day, rover-set; the whole site: 0.572, the row-end crew's modules and its people added; site 120.6 MWdc)

Per worked day: the system's people USD 2,594-9,335 (crew low-high), the row-end crew USD 1,351-4,069, power USD 22-68; wear 5-10 % of hardware a year (hardware USD 1.97 M-4.24 M); transport a site USD 26,170-97,600.

| life | days worked | capital | people | power | wear | transport | the system low-high | mid | the whole site low-high | mid |
|---|---|---|---|---|---|---|---|---|---|---|
| 3 y | 50 % | 0.826-1.915 | 0.504-1.815 | 0.004-0.013 | 0.105-0.452 | 0.022-0.081 | **1.46-4.28** | 2.84 | **1.55-4.57** | 3.00 |
| 3 y | 80 % | 0.516-1.197 | 0.504-1.815 | 0.004-0.013 | 0.066-0.283 | 0.022-0.081 | **1.11-3.39** | 2.23 | **1.24-3.77** | 2.45 |
| 5 y | 50 % | 0.496-1.149 | 0.504-1.815 | 0.004-0.013 | 0.105-0.452 | 0.022-0.081 | **1.13-3.51** | 2.29 | **1.26-3.88** | 2.51 |
| 5 y | 80 % | 0.310-0.718 | 0.504-1.815 | 0.004-0.013 | 0.066-0.283 | 0.022-0.081 | **0.91-2.91** | 1.89 | **1.05-3.34** | 2.15 |
| 10 y | 50 % | 0.248-0.575 | 0.504-1.815 | 0.004-0.013 | 0.105-0.452 | 0.022-0.081 | **0.88-2.94** | 1.88 | **1.03-3.36** | 2.14 |
| 10 y | 80 % | 0.155-0.359 | 0.504-1.815 | 0.004-0.013 | 0.066-0.283 | 0.022-0.081 | **0.75-2.55** | 1.63 | **0.91-3.01** | 1.91 |

By hand (run 335's sources): mechanical tracker labour 0.59-1.22 cents a watt (118-244 h a MW at USD 50 an hour); setting modules only 0.54-0.73 (11-15 modules a person-hour, 620 W).

REFERENCE 5 y, 80 % of days: the system 0.91-2.91 cents a watt (mid 1.89; people 61 % of it), the whole site 1.05-3.34 (mid 2.15); by hand 0.59-1.22
AGAINST HAND (tracker labour 0.59-1.22): the system overlapping hand, the whole site overlapping hand; mids 1.89 and 2.15 against the hand's bottom 0.59: not below and not below. Against setting modules only (0.54-0.73): the system above hand, the whole site above hand

## Sensitivity of the system's cost a watt at 5 y and 80 % of days, mid case 1.890 cents a watt

| assumption swung (others at mid) | first | second | swing |
|---|---|---|---|
| the crew by trade at its low / high case (site_crew.py), at the mid hours and factor | 1.355 | 2.226 | 0.870 |
| life 3 y / 10 y | 2.233 | 1.633 | 0.600 |
| hours paid 15.43 / 17.43 h x loaded factor 1.5 / 2.0, the reference crew | 1.664 | 2.137 | 0.473 |
| capital at its low / high | 1.686 | 2.095 | 0.408 |
| days worked 50 % / 80 % | 2.292 | 1.890 | 0.402 |
| the site model's MW a day -10 % / +10 % (0.463 / 0.566) | 2.095 | 1.723 | 0.372 |
| one person a shift less / more (USD 29.69 an hour, the system's mean) | 1.724 | 2.056 | 0.332 |
| capital charged at 8 %/yr / none | 2.020 | 1.890 | 0.130 |
| wear 5 % / 10 % of hardware a year | 1.839 | 1.942 | 0.103 |
| transport a site low / high | 1.861 | 1.920 | 0.059 |
| power low / high | 1.886 | 1.895 | 0.009 |

MOST SENSITIVE: the crew by trade at its low / high case (site_crew.py), at the mid hours and factor (1.355 / 2.226); life 3 y / 10 y (2.233 / 1.633); hours paid 15.43 / 17.43 h x loaded factor 1.5 / 2.0, the reference crew (1.664 / 2.137)
```
<!-- end -->

## What the figures say

<!-- site_cost.py --write: begin what the figures say (from the output below; do not edit) -->
- **People carry most of the figure.** 7 people a shift on the system, each trade at its own wage and
  paid 16.43 h a worked day at the mid, cost USD 5,975 a worked day. Spread over 0.514 MW a day, people
  alone are 1.16 cents a watt at the mid.
- **Capital is 0.310-0.718 cents a watt at 5 y and 80 %** (history, not rerun: 0.09-0.21 at the 20 h window
  before task 375, when the same system set about twice the watts a year).
- **Below hand does not hold.** At the reference the system's range (0.91-2.91) overlaps the hand's
  (0.59-1.22), and its mid (1.89) lies above the hand's range. The low crew alone
  (4 a shift, other inputs at mid) gives 1.355, above the hand's range. Run 335 found this labour
  under 1 % of a plant's cost: the system's case is time kept and scarce people, not cents a watt.
- **What would move it most:** fewer people on the system (the low crew of 4 a shift gives 1.355), more
  modules a day (an attendant clearing stops in 1 min, `site_sensitivity.py --reset`), and longer
  lawful hours (the case "if night work were approved", site/README.md).
<!-- site_cost.py --write: end what the figures say -->

## What it does not settle

<!-- site_cost.py --write: begin rover total (from the output below; do not edit) -->
- **The rover has no maker's price for anything but its sensors and scanners.** The 10 rovers are
  USD 1.36-2.90 M of the total. A costed rover design, or a builder's quote for one, would move the
  share of ours more than any other line.
<!-- site_cost.py --write: end rover total -->
- **Gesipa (GAV HF, gun) and Atlas Copco (Power Focus 6000, QST) publish no prices**, nor do KUKA's
  spare reducers and motors. Asking a vendor is outside this task.
- **The arm sets assume the controller is in the arm's price.** The low KR 20 and KR 10 listings do
  not say whether they include it.
- **Equipment on site is not priced:** the telehandlers of the yard, the laydown and the row end, the
  shuttle's flatbed, lighting towers.
- **Currency** is converted at EUR 1.10 and GBP 1.30 (ours). VAT is excluded where the source says so;
  the Ouster high bound includes it.
