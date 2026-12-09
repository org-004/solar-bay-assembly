# What one working system costs to buy, and what that adds to a watt installed

Task 336, Program 5 (site). **This is a first, rough figure. It is a range, and most of it rests on our own prices.** One working system is the chosen cell (v52, line K, 10 arms, on its two skids) plus the reference fleet of 10 rovers.

- **Capital: USD 2.38 M to 5.62 M (mid 4.00 M).**
- **79 % of the mid rests on prices that are ours.** Published list, dealer and used-market prices carry 21 %. The ten rovers are 53 % of the mid, and no part of a rover's price is known beyond its sensors and scanners.
- **At 5 years and 80 % of days worked, the system costs 0.29-0.61 cents a watt installed (mid 0.45).** That covers capital, people, power, wear and transport between sites. By hand, mechanical tracker labour costs 0.59-1.22 cents a watt, or 0.54-0.73 for setting modules alone (run 335's sources).
- **The system's own people a shift are 45-59 % of the reference figure (half at mid).** They are 3 feeders (run 333) and 2 more (ours).

These figures are costs, not a price to a builder. They include no margin, no warranty and no first-of-a-kind engineering of the rover or the cell. The business model is out of scope.

## Run it

```
python3 -I docs/site-cost/site_cost.py          # prints every table below (under a second)
python3 -I docs/site-cost/site_cost.py --check  # also fails if a row is unpriced or this README's copy differs
```

The script copies nothing. It reads four inputs at run time:

- the cell's items: line K's 106 rows of `rover_cell/mass/rows.csv`, the list the scorecard counts;
- MW a day by fleet and the feeders a shift: the committed figures of run 333 in `site/README.md`;
- `prices.csv`: one price line an item or a group, with low, high, currency, basis, source, URL and date;
- `assumptions.json`: lives, utilisations, people, wages, power, wear, transport and the hand bar, each with its basis.

When the cell or the fleet changes, edit `rows.csv` or the site model. Then run the script and paste its output below. `--check` guards that copy.

Each `rows.csv` row is matched to the first `prices.csv` line whose `match` pattern it contains. A row priced `kg` is costed by its mass, and one priced `each` by its count. Rover lines are counted per rover and multiplied by the fleet. Integration is a share of the cell's hardware.

## Bases

| basis | meaning |
|---|---|
| `list` | a maker's or a distributor's published list price (URL, date) |
| `market` | a dealer's, distributor's or used-market asking price, or a published price guide (URL, date) |
| `steel_kg` | fabricated structural steel per kilogram, with its source, times the row's mass |
| `ours` | our estimate. A line whose low and high have different bases takes the weaker, so a line with any guessed bound counts as ours |

A figure marked "search summary" in `prices.csv` was read from a search engine's extract, not from the page itself. Run 335 used the same marking. The pages opened were the KR 210, KR 20 and KR 10 listings and the Standard Bots price guide.

## Cost a watt: how it is counted

- **Capital** is spread straight-line over the life, with no salvage and no interest. An 8 %/yr capital charge appears in the sensitivity table.
- **Watts a year** = MW a day (run 333) x 365 x the share of days worked. Days lost to moving between sites fall inside the days not worked (ours).
- **People** = (3 feeders x USD 21.98 + 2 others x USD 30.62) an hour (BLS OEWS means) x 20-24 hours paid a worked day x a loaded factor of 1.5-2.0 (ours).
- **Power**: cell 30-60 kW and rover 1.5-3 kW averages (ours), 20 h a day, at USD 0.086-0.134/kWh (EIA 2025, industrial to commercial).
- **Wear**: 5-10 % of hardware a year, from published guides (ours).
- **Transport a site**: two heavy loads for the skids, one flatbed for every two rovers and one more, over 300-1,500 miles (ours), at published heavy-haul and step-deck rates, plus fees and a move crew (ours). It is spread over the reference site's 120.6 MWdc.
- **By hand**: run 335's 118-244 labour hours a MW, and 11-15 modules a person-hour, both at USD 50 an hour.
- **What each figure covers.** The hand figure counts labour only. The system figure counts its whole cost. Neither counts piles, electrical work or the row-end bays. Run 333's MW a day still counts each row's first bay (9.9 %), which the rover cannot set; the sensitivity table shows that correction.

## Output at this commit

<!-- site_cost output -->
```
## Priced list: rover_cell_line_k (106 rows of rover_cell/mass/rows.csv) and 10 rovers, USD

| line | scope | qty | low | high | basis |
|---|---|---|---|---|---|
| rv_mast | rover | 20 | 240,000 | 600,000 | ours |
| integration | system | 1 | 112,375 | 509,951 | ours |
| rv_profiler | rover | 20 | 217,140 | 320,000 | ours |
| gav_supply | cell | 4 | 160,000 | 360,000 | ours |
| controls_eng | system | 1 | 96,000 | 360,000 | ours |
| kr20_set | cell | 6 | 111,000 | 270,000 | market |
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
| rivet_gun | cell | 4 | 40,000 | 100,000 | ours |
| rv_wiring | rover | 10 | 40,000 | 100,000 | ours |
| kr10_set | cell | 2 | 43,780 | 79,668 | market |
| module_gripper | cell | 2 | 30,000 | 80,000 | ours |
| lidar | cell | 4 | 24,000 | 81,990 | ours |
| cell_safety | cell | 2 | 40,000 | 60,000 | ours |
| rv_charger | rover | 10 | 20,000 | 60,000 | ours |
| rv_imu | rover | 10 | 27,530 | 38,430 | list |
| rv_frame | rover | 6,000 kg | 19,860 | 39,660 | steel_kg |
| rail_gripper | cell | 2 | 16,000 | 40,000 | ours |
| pf6000 | cell | 2 | 16,000 | 30,000 | ours |
| qst | cell | 2 | 12,000 | 24,000 | ours |
| compressor | cell | 1 | 11,749 | 22,660 | list |
| cell_pc | cell | 2 | 10,000 | 24,000 | ours |
| skid_steel | cell | 3,392 kg | 11,227 | 22,419 | steel_kg |
| plc | cell | 1 | 8,000 | 20,000 | ours |
| arm_cables | cell | 186 kg | 7,440 | 18,600 | ours |
| pedestal_steel | cell | 2,540 kg | 8,407 | 16,789 | steel_kg |
| dist_fittings | cell | 2 | 6,000 | 16,000 | ours |
| platform_cabling | cell | 2 | 6,000 | 16,000 | ours |
| rv_tyres | rover | 40 | 6,000 | 16,000 | ours |
| hoses | cell | 4 | 4,000 | 12,000 | ours |
| cam_mount | cell | 10 | 3,000 | 8,000 | ours |
| ecbpi | cell | 4 | 3,200 | 7,200 | ours |
| grating | cell | 436 kg | 3,484 | 6,532 | ours |
| uline | cell | 4 | 3,880 | 3,980 | list |
| magazine_fit | cell | 1 | 1,000 | 3,000 | ours |
| air_fittings | cell | 1 | 1,000 | 3,000 | ours |
| rittal | cell | 3 | 1,200 | 2,700 | ours |
| magazine_frame | cell | 64 kg | 1,274 | 2,548 | ours |
| supply_cable | system | 1 | 1,000 | 2,500 | ours |
| receiver | cell | 1 | 700 | 1,500 | ours |
| sumner | cell | 2 | 500 | 1,000 | ours |
| tray | cell | 24 | 360 | 960 | ours |
| in_arm_set | cell | 20 | 0 | 0 | market |

## Totals, USD

| part | low | high |
|---|---|---|
| the cell's items | 749,167 | 1,699,837 |
| 10 rovers | 1,357,871 | 2,897,200 |
| integration, engineering, commissioning, supply cable | 269,375 | 1,022,451 |
| **one working system** | **2,376,414** | **5,619,488** |

| basis of the price | share of the low | of the high | of the mid |
|---|---|---|---|
| list | 1.8 % | 1.2 % | 1.4 % |
| market | 21.8 % | 16.9 % | 18.3 % |
| steel_kg | 1.7 % | 1.4 % | 1.5 % |
| ours | 74.8 % | 80.6 % | 78.8 % |

TOTAL one working system: USD 2.38 M to 5.62 M (mid 4.00 M); on prices that are ours: 79 % of the mid (75 % of the low, 81 % of the high)

Five lines that carry most of it (by mid):

1. rv_mast (rover, ours): USD 240 k-600 k, 10.5 % of the mid
2. integration (system, ours): USD 112 k-510 k, 7.8 % of the mid
3. rv_profiler (rover, ours): USD 217 k-320 k, 6.7 % of the mid
4. gav_supply (cell, ours): USD 160 k-360 k, 6.5 % of the mid
5. controls_eng (system, ours): USD 96 k-360 k, 5.7 % of the mid

The five together: 37.2 % of the mid.

## Cost a watt installed, US cents (MW a day 2.213 from site/README.md; site 120.6 MWdc)

Per worked day: people USD 3,815-6,105, power USD 78-241; wear 5-10 % of hardware a year (hardware USD 2.11 M-4.60 M); transport a site USD 26,170-97,600.

| life | days worked | capital | people | power | wear | transport | total low-high | total mid |
|---|---|---|---|---|---|---|---|---|
| 3 y | 50 % | 0.196-0.464 | 0.172-0.276 | 0.004-0.011 | 0.026-0.114 | 0.022-0.081 | **0.42-0.95** | 0.67 |
| 3 y | 80 % | 0.123-0.290 | 0.172-0.276 | 0.004-0.011 | 0.016-0.071 | 0.022-0.081 | **0.34-0.73** | 0.53 |
| 5 y | 50 % | 0.118-0.278 | 0.172-0.276 | 0.004-0.011 | 0.026-0.114 | 0.022-0.081 | **0.34-0.76** | 0.54 |
| 5 y | 80 % | 0.074-0.174 | 0.172-0.276 | 0.004-0.011 | 0.016-0.071 | 0.022-0.081 | **0.29-0.61** | 0.45 |
| 10 y | 50 % | 0.059-0.139 | 0.172-0.276 | 0.004-0.011 | 0.026-0.114 | 0.022-0.081 | **0.28-0.62** | 0.44 |
| 10 y | 80 % | 0.037-0.087 | 0.172-0.276 | 0.004-0.011 | 0.016-0.071 | 0.022-0.081 | **0.25-0.53** | 0.38 |

By hand (run 335's sources): mechanical tracker labour 0.59-1.22 cents a watt (118-244 h a MW at USD 50 an hour); setting modules only 0.54-0.73 (11-15 modules a person-hour, 620 W).

REFERENCE 5 y, 80 % of days: system 0.29-0.61 cents a watt (mid 0.45); by hand 0.59-1.22

## Sensitivity at 5 y and 80 % of days, mid case 0.445 cents a watt

| assumption swung (others at mid) | first | second | swing |
|---|---|---|---|
| life 3 y / 10 y | 0.528 | 0.383 | 0.144 |
| people a shift 4 / 6 (one tech less / more) | 0.391 | 0.499 | 0.108 |
| people: hours paid x loaded factor low / high | 0.394 | 0.497 | 0.103 |
| capital at its low / high | 0.395 | 0.495 | 0.100 |
| days worked 50 % / 80 % (mid life 5 y) | 0.543 | 0.445 | 0.098 |
| row-end bays (9.9 %) taken out of the MW a day and set by hand at the hand mid / as counted by run 333 | 0.530 | 0.445 | 0.085 |
| transport a site low / high | 0.416 | 0.475 | 0.059 |
| the cell's uptime 0.85 / 1.0 (MW a day 2.213 / 2.540) | 0.445 | 0.395 | 0.051 |
| capital charged at 8 %/yr / none | 0.477 | 0.445 | 0.031 |
| wear 5 % / 10 % of hardware a year | 0.432 | 0.458 | 0.026 |
| power low / high | 0.442 | 0.449 | 0.007 |

## The lighter cell and other fleets (MW a day from site/README.md's sweep; lighter cell at line K's MW a day, ours)

| cell | fleet | MW a day | capital low-high, USD | cents a watt at 5 y, 80 %: low-high (mid) | at 10 y, 80 % |
|---|---|---|---|---|---|
| K (10 arms) | 5 | 2.005 | 1.70 M-4.17 M | 0.28-0.58 (0.43) | 0.25-0.51 |
| K (10 arms) | 10 | 2.213 | 2.38 M-5.62 M | 0.29-0.61 (0.45) | 0.25-0.53 |
| K (10 arms) | 20 | 2.321 | 3.73 M-8.52 M | 0.33-0.75 (0.53) | 0.28-0.62 |
| lighter (one KR 210, two-module gripper) | 5 | 2.005 | 1.64 M-3.95 M | 0.28-0.57 (0.42) | 0.25-0.50 |
| lighter (one KR 210, two-module gripper) | 10 | 2.213 | 2.32 M-5.40 M | 0.29-0.60 (0.44) | 0.25-0.52 |
| lighter (one KR 210, two-module gripper) | 20 | 2.321 | 3.68 M-8.30 M | 0.33-0.74 (0.53) | 0.28-0.62 |
```
<!-- end -->

## What the figures say

- **Low and high are not two machines.** They are the sum of every line's low and the sum of every line's high. Of the five lines that carry most of the total, four are ours and one is market-priced:
  - the rovers' masts;
  - integration;
  - the rovers' line profilers;
  - Gesipa's GAV HF supply units, for which no price is published;
  - controls engineering.
- **The arms are 10 % of the mid.** A3's rule of thumb puts the robot at about a third of a turnkey cell's installed cost. Here the arms are 32 % of the cell's items and 26 % of the cell with its integration, so the cell lines agree with the rule roughly. The rovers are what is new.
- **The three assumptions that move the reference figure most (0.445 cents a watt at mid)** are:
  - the life: 3 years gives 0.528 and 10 years 0.383;
  - the people: one person a shift more or less moves it ±0.054, and the hours paid times the loaded factor ±0.052;
  - the capital range: low 0.395, high 0.495.

  The days worked come level with the capital (0.543 at 50 %). Setting the row-end bays by hand gives 0.530. Power is noise.
- **What favours the system:** at the reference case, the cost a watt sits at or under the bottom of the hand range for mechanical tracker labour. The upper half of our range overlaps it.
- **What weighs against it:** the module-only hand figure (0.54-0.73) is level with our range. Run 335 already found that this labour is under 1 % of a plant's cost, so the system's case is time and scarce people, not cents. Most of our figure is the crew, not the machine.
- **R5, the lighter cell** (one KR 210, a two-module gripper, the same four rivet arms) saves about USD 0.06-0.22 M, under 4 % of the capital and 0.01 cents a watt. Its MW a day has not been modelled; run 326 found the same cycle within 0.3 %.
- **R5, the fleet.** A fleet of 5 costs USD 0.7-1.5 M less for 9 % fewer MW a day, and is slightly cheaper a watt. A fleet of 20 adds USD 1.3-2.9 M for +5 % and costs more a watt. Ten is not the cheapest fleet a watt; it was chosen for speed.

## What it does not settle

- **The rover has no maker's price for anything but its sensors and scanners.** The rover is 1.36-2.90 M of the total. A costed rover design, or a builder's quote for one, would move the share of ours more than any other line.
- **Gesipa (GAV HF, gun) and Atlas Copco (Power Focus 6000, QST) publish no prices.** Asking a vendor is outside this task.
- **The arm sets assume the controller is in the arm's price.** The low KR 20 and KR 10 listings do not say whether they include it.
- **Currency** is converted at EUR 1.10 and GBP 1.30 (ours). VAT is excluded where the source says so; the Ouster high bound includes it.
