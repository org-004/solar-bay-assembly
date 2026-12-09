# Weather at the reference site (task 356 study, 2026-12-08)

> Note (task 375, 2026-12-09): the 20 h working window this study used (06:00-02:00, every day) is
> now only the case "if night work were approved"; no NSW solar build has been allowed night work.
> The site model's reference window is 07:00-18:00 every day but public holidays (9.11 h worked a
> day): `site/README.md`, "Working hours and weather", and `site/weather/tables.md` table A4.

This is the report of the study run of task 356, committed as it was delivered. It was run at
b814f0b and changed no file. Its scripts (Appendix B) are given in full and run with the Python
standard library; the data commands fetch public records (NOAA ISD, ERA5 through the Open-Meteo
archive, Meteostat). The site model does not use these figures yet.


## Outcome

**done.** Ten years of hourly records (2015-2024) at the site show that at the proposed limits the weather takes **2.29 of the 20 working hours a day** over the year (11.5 %). Wind gusts cause most of it (1.69 h). The loss is 1.05 h a day in June and 4.12 h in January. Run at 17.71 h a day, the site model at `main` b814f0b gives **3,161 modules a day (−11.5 % from 3,570)**. A stricter set of limits gives 2,706 (−24.2 %) and a looser set 3,476 (−2.6 %). Wind is the hinge: no published limit exists for automated handling of a 25 m² bay, so each 1 m/s change in the gust limit near 12 m/s moves the figure by about 5 % (about 1 h a day).

## Delivered

| Repository | Branch / commit | Note |
|---|---|---|
| org-004/solar-bay-assembly | none (delivery `none`) | Read only. Runs at `origin/main` b814f0bcd093e6df12f6450dff0a467c7954879d, with only `site/reference_site.json` hours edited in local worktrees. Nothing was pushed. |

The scripts (all standard-library Python) and the data commands are in Appendix B.

## Acceptance criteria

| id | verdict | evidence |
|---|---|---|
| AC1 | pass | Appendix A, table A1: monthly shares of hours over mean wind and gust thresholds of 8/10/12/15/20 m/s, rain over 0.2 and 1 mm/h, thunder hours, dust days and hours over 35 and 40 °C. Sources: NOAA ISD station 94910099999 (BoM 072150 Wagga Wagga AMO, −35.165, 147.466, 221 m) and ERA5 cell −35.00, 147.50 via the Open-Meteo archive, 2015-01-01 to 2024-12-31, from `python3 -I weather.py hours.json`. |
| AC2 | pass | Table "Limits" below: every published limit has its URL and date (or "date not shown", plus the date read), and every derived limit has its arithmetic (`tip.py`, Appendix B). |
| AC3 | pass | The command below, run at b814f0b, printed `modules placed a day (over the whole build)`: 3570 at 20.0 h (the baseline reproduced), 3161 at 17.71, 2706 at 15.16 and 3476 at 19.47. |

AC3 command (replace H with 17.71, 15.16 or 19.47):
`git clone https://github.com/org-004/solar-bay-assembly sba && cd sba && git checkout b814f0bcd093e6df12f6450dff0a467c7954879d && sed -i '193s/"value": 20.0,/"value": H,/' site/reference_site.json && python3 site/site_run.py`

## Limits (R2). Read 2026-12-09 unless a date is given.

| Operation / rule | Value | Basis | Source |
|---|---|---|---|
| Module maker (Trina, IEC/UL manual) | no handling when wet or in "high wind"; no number given | pub | https://cdn.shopify.com/s/files/1/0079/6003/5417/files/Trina-Solar-Panel-Installation-Manual-IEC-UL-July-2017-EN.pdf (July 2017) |
| Tracker maker (Nextracker NX Horizon) | design wind up to 240 km/h, 3-s gust, at 10 m. No installation wind limit is public (manuals sit behind installer logins). | pub | https://info.nextracker.com/hubfs/2024%20Datasheets/nxt_NX_Horizon_Datasheet_090723.pdf (2023-09-07) |
| Crane (Liebherr, EN 13000 basis) | load charts hold to a 9 m/s gust at 1.2 m² of load area per tonne; above that area, v = v_tab·√(1.2·m_H/A_W). For one bay (m_H 0.6 t with rigging, A_W 25.3 m² × c_w 1.2) this gives **1.4 m/s**: a crane cannot lift a bay in any wind. | pub + der | https://assets-cdn.liebherr.com/versions/61d28acb-d5bc-4fad-8941-6b243f024396/original (lwe-P403.EN.12.2024, Dec 2024) |
| Elevating work platform (AS/NZS 1418.10; IPAF) | outdoor rating **12.5 m/s** at the platform; Safe Work Australia: stop if wind may exceed the platform's rating | pub | https://www.ipaf.org/sites/default/files/2021-12/IPAF%20Wind%20Rating%20Guidance%20%28TE-1092-0620-1-en-US%29.pdf (2021-12); https://www.safeworkaustralia.gov.au/safety-topic/hazards/elevating-work-platforms/managing-risks (date not shown) |
| Glass and panel vacuum lifters (GGR) | **8 m/s**; no lifting in rain | pub | https://www.ggrgroup.com/news/ggrs-guide-to-using-cranes-and-vacuum-lifters-in-windy-weather/ (2022-02-18) |
| Telehandler (JLG; CPA) | attachments and loads limited by the rated wind and their area; no number found | pub | https://www.cpa.uk.net/downloads/103/SFPSG-Guidance-Lifting-Suspended-Loads-with-Telehandlers-2014-05-16.pdf (2014-05-16) |
| Lightning (Essential Energy, the network operator for the Riverina) | stop work; lightning reaches 10 km ahead of a storm; restart 30 min after the last strike | pub | https://engage.essentialenergy.com.au/ec/news_feed/essential-energy-safety-briefing-lightning-strikes-near-work-areas (date not shown) |
| Heat (CFMEU NSW agreements) | stop and leave site at **35 °C** (nearest BoM station) or humidity over 75 %. SafeWork NSW sets no figure. | pub | https://nsw.cfmeu.org/wp-content/uploads/2024/11/CFMEUNSW-35360-heat-flyer.pdf (Nov 2024); https://www.safework.nsw.gov.au/resource-library/heat-and-environment/working-in-extreme-heat-the-facts |
| Automated builders | Maximo: works "in a variety of outdoor environments and weather" with an on-site weather station, no threshold. Terabase, Sarcos, Built Robotics, Charge Robotics: **none found**. | pub | https://www.aes.com/sites/aesvault.com/files/2025-05/Maximo-Fact-Sheet-May-2025.pdf (May 2025); https://www.therobotreport.com/sarcos-completes-solar-panel-installation-demonstration/ |
| **(a) Cell** | gust **12 m/s** at 10 m; rain over 1 mm/h; thunder (that hour and the next); dust; over 35 °C (crew) | der | Log-law gust 12 → 8.7 m/s at the arm's 2 m (z0 0.03). Force on a module = ½·1.2·8.7²·2.70 m²·1.2 = 146 N, 0.46 of its 318 N weight (10 m/s: 0.32; 15 m/s: 0.72). Criterion ours: under half the weight. Rain: Trina's "not wet", taken as over 1 mm/h. |
| **(b) Rover carrying a bay** | gust **15 m/s** | der | Tip ≥ 1.33 holds to 26.6-32.9 m/s gust on the flat, 23.3-28.8 on a 5 % cross slope at 0.5 m/s², but only **11.2-13.8** at the envelope's design case (15 % cross, 2 m/s²). Normal force on the 25.3 m² bay uses Cn 0.5-1.0 at the quarter chord (ours), and the rover's CoG height is calibrated to the published 1.62. 15 m/s is ours. It never binds before (a) or (c). |
| **(c) Setting a bay** | gust **12 m/s** | der | Nearest published outdoor lifting rating is the work platform's 12.5 m/s, rounded down to the table's step. Lift-off of a released 410 kg bay (0.9 G vs 1.5 W) comes at 18.4-33.6 m/s for Cn 1.0-0.3, so it does not bind. Placing precision in wind is not modelled. |
| System (stops when any of a-c stops) | **12 m/s**; stricter 10 m/s + rain over 0.2 + 35 °C; looser 15 m/s, no rain stop, thunder hour only, 40 °C | der | The cell builds the bay on the rover, so the two stop together beyond the 10-rover buffer. |

## Figures and tightest margins

| Measure | Before | Stricter | **Proposed** | Looser |
|---|---|---|---|---|
| Hours worked a day (year average) | 20 | 15.16 | **17.71** | 19.47 |
| Hours lost a day: worst month / best | 0 | 7.27 Jan / 2.96 Jun | **4.12 Jan / 1.05 Jun** | 0.94 Jan / 0.13 Jun |
| Modules a day (site model, b814f0b) | 3,570 | 2,706 (−24.2 %) | **3,161 (−11.5 %)** | 3,476 (−2.6 %) |
| Site days | 54.5 | 71.9 | **61.5** | 56.0 |

Hours lost a day over the year by cause (each counted alone): gust over 12 m/s 1.69, rain over 1 mm/h 0.41, over 35 °C 0.28, thunder or dust 0.15. With wet ground (rovers stopped while 10 mm or more has fallen in the past 24 h) the total rises from 2.29 to 3.05 h. Monthly detail is in table A2.

Tightest margins:
1. **The rover's tip in wind at the design case:** 11.2-13.8 m/s gust against the proposed 15 m/s carrying limit, a negative margin. On a 15 % cross slope a laden rover should stop at about 11 m/s. Bomen is flat, so this does not count here.
2. **The system wind limit of 12 m/s against the 12.5 m/s outdoor rating for work platforms:** 0.5 m/s. Each step of the gust limit moves about 1 h a day (10 → 3.78, 12 → 1.69, 15 → 0.41 h lost).
3. **The gust record:** when the station reported a gust (1,345 METARs), ERA5's hourly gust was below it 58 % of the time. The data may understate the strongest gusts, while a whole hour counted as stopped for one gust overstates the loss.

## Deviations

- Gusts come from ERA5 (a modelled grid cell) or the station's METAR gust if higher. NOAA ISD carries a gust for this station only when it is notable, and BoM's half-hourly gusts are not openly downloadable. The station's 10-min mean × 1.6 gives a lower 5.7 % of hours over 12 m/s (ERA5: 7.3-7.7 %).
- Rain hours come from ERA5, the only 10-year hourly series found. Station hourly rain (Meteostat) exists only from 2021: over 0.2 mm/h 7.0 % (station) against 7.3 % (ERA5); over 1 mm/h 2.9 % against 2.3 %.
- Thunder and dust use METAR present weather from 2015-01 to 2022-06 only (7.5 years), because the ISD file stops carrying METARs after that. Their loss is added month by month over that period.
- An hour is lost if its maximum gust or rain is over the limit. Lightning stops that hour and the next (Essential Energy's 30-minute rule at hourly resolution). Working window 06:00-02:00 Sydney time, as in `reference_site.json`.
- The 35 °C heat stop is a union-agreement rule, applied because a NSW EPC would likely face it. Without it, 0.22 h a day returns (2.07 h lost instead of 2.29).
- The scripts are given in full (R1), so the report runs past its 1,200 words in the appendices.
- The site model prints hours rounded ("18 h a day") but runs the value it was given (17.71).

## R4: hand builds

Bomen: no weather delay was found. Spark Renewables' newsletters (1 Aug 2019) report schedule only, and pv magazine Australia attributes the late full operation to COVID-19. Comparable NSW sites: NBN Co's 75 MW Wyalong farm (built from July 2022) slipped to the second half of FY23 for "weather-related impacts" (SolarQuotes, 2023-02-16). ACEN's New England Solar Farm (Uralla) lost about A$30 M of earnings in 2023 to "construction delays caused by heavy rains" (RenewEconomy, 2024-03-15). Neither publishes hours or days lost.

## R5: start month and rain

Working 1,090 h at the proposed limits takes 58.7 calendar days from a June start (Bomen's own start month), against 68.3 from December and 62.5 on average. Starting in April-June saves about 4 days against the average and 9.6 against the worst month (table A3). Rain at over 1 mm/h costs 0.41 h a day if it stops everything. Wet ground stops only the rovers and adds 0.76 h, because Bomen's tracks are all-weather but the rovers drive on soil. The module maker's "not wet" rule is the only thing that stops the cell in rain. The arms' ingress rating was not checked.

## For the next run

- Adopt 17.71 h a day as the reference input (or a monthly calendar from table A2) once task 339 lands; it is a new "ours" value with this report as its basis.
- Set a real wind limit for setting a bay: a placement run in wind (masts' lateral k 206-2,167 kN/m) would replace the 12 m/s analogue. The figure moves about 5 % for each 1 m/s here.
- Buy or ask BoM for Wagga's one-minute AWS data (gusts and rain), which would remove the reliance on ERA5. That is paid data, so it was out of scope here.
- About 10 % of the run went to finding that Meteostat has no gusts and only 2021+ rain for this station, and that ISD carries METARs only to 2022.

## For the library

- Wagga Wagga AMO hourly data: ISD `94910099999` (mean wind and temperature hourly 2014+, METAR to 2022-06); ERA5 gusts and rain via `archive-api.open-meteo.com` (no key); Meteostat has no gusts and rain only from 2021. Page: site.md
- Weather at the reference site takes 2.29 of the 20 h a day at a 12 m/s gust limit (3,161 modules a day); each 1 m/s of gust limit near 12 m/s is worth about 1 h a day. Page: site.md
- A laden rover's tip in wind: 1.33 holds to 23-33 m/s on ≤ 5 % cross slope, only 11-14 m/s at the 15 %/2 m/s² design case. Page: rover.md


## Appendix A: tables (output of weather.py)

### A1 R1 weather by month, all 24 h (station 94910 Wagga Wagga AMO + ERA5 cell -35.00, 147.50; 2015-2024 local time)

| Month | mean>8 | mean>10 | mean>12 | mean>15 | mean>20 | gust>8 | gust>10 | gust>12 | gust>15 | gust>20 | rain>0.2 | rain>1 | TS h | dust days/mo | >35 °C h | >40 °C h |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jan | 5.1 | 1.0 | 0.1 | 0.0 | 0.0 | 44.5 | 24.8 | 9.8 | 1.7 | 0.1 | 6.0 | 2.7 | 1.2 | 0.12 | 7.0 | 1.4 |
| Feb | 6.0 | 1.1 | 0.3 | 0.0 | 0.0 | 44.8 | 24.1 | 9.3 | 2.0 | 0.1 | 3.1 | 1.2 | 0.6 | 0.25 | 2.4 | 0.3 |
| Mar | 5.1 | 0.9 | 0.2 | 0.0 | 0.0 | 38.5 | 19.6 | 7.9 | 1.6 | 0.1 | 5.0 | 2.0 | 0.4 | 0.12 | 0.8 | 0.0 |
| Apr | 2.2 | 0.4 | 0.1 | 0.0 | 0.0 | 24.4 | 10.2 | 3.8 | 1.1 | 0.1 | 6.4 | 2.1 | 0.2 | 0.00 | 0.0 | 0.0 |
| May | 2.5 | 0.4 | 0.0 | 0.0 | 0.0 | 23.7 | 11.8 | 5.5 | 1.2 | 0.1 | 6.0 | 2.0 | 0.1 | 0.12 | 0.0 | 0.0 |
| Jun | 1.0 | 0.2 | 0.0 | 0.0 | 0.0 | 19.3 | 8.7 | 3.4 | 0.6 | 0.0 | 8.3 | 2.0 | 0.0 | 0.00 | 0.0 | 0.0 |
| Jul | 2.3 | 0.6 | 0.1 | 0.0 | 0.0 | 24.6 | 12.5 | 5.6 | 1.8 | 0.1 | 8.3 | 1.1 | 0.1 | 0.00 | 0.0 | 0.0 |
| Aug | 2.9 | 0.6 | 0.1 | 0.0 | 0.0 | 25.5 | 13.8 | 6.8 | 2.2 | 0.1 | 8.5 | 1.7 | 0.1 | 0.00 | 0.0 | 0.0 |
| Sep | 3.4 | 0.6 | 0.1 | 0.0 | 0.0 | 31.9 | 16.9 | 7.8 | 1.8 | 0.1 | 6.7 | 2.4 | 0.1 | 0.00 | 0.0 | 0.0 |
| Oct | 4.6 | 0.8 | 0.1 | 0.0 | 0.0 | 37.3 | 21.0 | 9.7 | 2.4 | 0.2 | 7.1 | 2.2 | 0.4 | 0.00 | 0.0 | 0.0 |
| Nov | 6.2 | 1.4 | 0.2 | 0.0 | 0.0 | 42.7 | 23.5 | 10.9 | 3.3 | 0.3 | 8.5 | 3.3 | 0.9 | 0.29 | 0.7 | 0.0 |
| Dec | 6.1 | 1.2 | 0.2 | 0.0 | 0.0 | 42.3 | 24.9 | 11.5 | 2.4 | 0.1 | 4.2 | 1.5 | 0.5 | 0.14 | 3.2 | 0.3 |
| Year | 3.9 | 0.8 | 0.1 | 0.0 | 0.0 | 33.2 | 17.6 | 7.7 | 1.8 | 0.1 | 6.5 | 2.0 | 0.4 | 1.1/yr | 1.2 | 0.2 |

Shares are % of hours. mean = station 10-min mean at 10 m (synop, hourly); gust = hour's max 3-s gust at 10 m, ERA5 (fg10) or the station's METAR gust if higher; rain = ERA5 hourly precipitation; TS = METAR/SPECI TS or VCTS or synop thunder code in the hour (2015-01 to 2022-06, METAR coverage); dust = METAR DU/BLDU/DS/SS or synop dust code (same period); temperature = station hourly.

Cross-checks (all hours): gust>10 ERA5 only 17.5 %, station mean x1.6 10.4 %; gust>12 ERA5 only 7.3 %, station mean x1.6 5.7 %; gust>15 ERA5 only 1.6 %, station mean x1.6 1.2 %
Rain 2021-2024 where both: station (Meteostat) >0.2 7.0 % vs ERA5 7.3 %; >1 station 2.9 % vs ERA5 2.3 % (n 34772 h)

### A2 R3 working hours lost a day (of 20, 06:00-02:00 local)

| Month | gust>8 only | gust>10 only | gust>12 only | gust>15 only | gust>20 only | rain>0.2 only | rain>1 only | TS(+1 h)/dust only | >35 °C only | >40 °C only | **stricter** | **proposed** | **looser** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jan | 9.11 | 5.17 | 2.11 | 0.39 | 0.03 | 1.25 | 0.55 | 0.40 | 1.66 | 0.34 | **7.27** | **4.12** | **0.94** |
| Feb | 9.24 | 5.22 | 2.10 | 0.46 | 0.02 | 0.65 | 0.27 | 0.23 | 0.58 | 0.08 | **6.09** | **2.88** | **0.65** |
| Mar | 7.96 | 4.21 | 1.78 | 0.36 | 0.02 | 1.03 | 0.41 | 0.15 | 0.18 | 0.00 | **5.02** | **2.32** | **0.45** |
| Apr | 5.18 | 2.26 | 0.83 | 0.25 | 0.02 | 1.26 | 0.37 | 0.09 | 0.00 | 0.00 | **3.25** | **1.21** | **0.30** |
| May | 5.07 | 2.56 | 1.21 | 0.26 | 0.02 | 1.21 | 0.39 | 0.06 | 0.00 | 0.00 | **3.25** | **1.49** | **0.29** |
| Jun | 4.08 | 1.84 | 0.73 | 0.13 | 0.00 | 1.69 | 0.42 | 0.02 | 0.00 | 0.00 | **2.96** | **1.05** | **0.13** |
| Jul | 5.15 | 2.64 | 1.17 | 0.36 | 0.03 | 1.66 | 0.22 | 0.03 | 0.00 | 0.00 | **3.78** | **1.37** | **0.39** |
| Aug | 5.39 | 2.94 | 1.47 | 0.50 | 0.02 | 1.68 | 0.35 | 0.02 | 0.00 | 0.00 | **3.89** | **1.69** | **0.50** |
| Sep | 6.79 | 3.70 | 1.72 | 0.39 | 0.01 | 1.36 | 0.49 | 0.05 | 0.00 | 0.00 | **4.51** | **2.11** | **0.42** |
| Oct | 7.88 | 4.49 | 2.16 | 0.55 | 0.05 | 1.42 | 0.43 | 0.14 | 0.00 | 0.00 | **5.36** | **2.53** | **0.61** |
| Nov | 8.95 | 5.12 | 2.43 | 0.74 | 0.07 | 1.73 | 0.67 | 0.36 | 0.17 | 0.00 | **6.43** | **3.28** | **0.92** |
| Dec | 8.84 | 5.30 | 2.53 | 0.56 | 0.02 | 0.82 | 0.31 | 0.23 | 0.76 | 0.08 | **6.35** | **3.44** | **0.76** |
| Year | 6.96 | 3.78 | 1.69 | 0.41 | 0.02 | 1.32 | 0.41 | 0.15 | 0.28 | 0.04 | **4.84** | **2.29** | **0.53** |

Sensitivity: proposed + rovers stopped while >= 10 mm fell in the past 24 h (wet ground): 3.05 h lost a day over the year.
Sensitivity: proposed with ERA5 gusts only (no METAR gusts): 2.15 h a day before the thunder/dust increment.

### A3 R5 start month (proposed limits; 1st of the month, 2015-2023 starts)

| Start | calendar days to work 1,090 h (mean of years) | min | max |
|---|---|---|---|
| Jan | 66.7 | 61 | 75 |
| Feb | 62.7 | 58 | 67 |
| Mar | 60.3 | 58 | 62 |
| Apr | 59.0 | 57 | 61 |
| May | 58.8 | 56 | 63 |
| Jun | 58.7 | 56 | 64 |
| Jul | 59.9 | 57 | 62 |
| Aug | 61.1 | 57 | 65 |
| Sep | 62.7 | 58 | 67 |
| Oct | 64.7 | 60 | 69 |
| Nov | 66.7 | 62 | 76 |
| Dec | 68.3 | 59 | 78 |

Without weather: 54.5 days.

## Appendix B: scripts and data, in full

Data (run from an empty data directory, read on 2026-12-09):

```sh
for y in $(seq 2015 2024); do curl -s -o isd$y.csv "https://noaa-global-hourly-pds.s3.amazonaws.com/$y/94910099999.csv"; done
curl -s -o era5.json "https://archive-api.open-meteo.com/v1/archive?latitude=-35.06&longitude=147.42&start_date=2015-01-01&end_date=2024-12-31&hourly=temperature_2m,precipitation,wind_speed_10m,wind_gusts_10m,weather_code&wind_speed_unit=ms&timezone=GMT&models=era5"
curl -s -o ms.csv.gz https://bulk.meteostat.net/v2/hourly/94910.csv.gz
python3 -I load.py . hours.json && python3 -I weather.py hours.json && python3 -I tip.py
```

### load.py

```python
"""Load station (NOAA ISD 94910099999 = BoM 072150 Wagga Wagga AMO) and ERA5 (Open-Meteo archive) hourly data
into one table keyed by UTC hour. Stdlib only. Usage: python3 -I load.py DATA_DIR OUT.json"""
import csv, json, sys, re, gzip
from datetime import datetime, timedelta, timezone
D = sys.argv[1]
Y0, Y1 = 2015, 2024
def hkey(dt):  # UTC hour key 'YYYY-MM-DDTHH'
    return dt.strftime('%Y-%m-%dT%H')
st = {}  # hour -> dict
TS = re.compile(r' (?:\+|-)?(?:VC)?TS\w*(?= |=)')
DU = re.compile(r' (?:\+|-)?(?:VC|BL)?(?:DU|DS|SS|PO)(?= |=)')
RA = re.compile(r' (?:\+|-)?(?:SH|TS)?(?:RA|DZ)\w*(?= |=)')
for y in range(Y0, Y1 + 1):
    for x in csv.DictReader(open(f'{D}/isd{y}.csv')):
        t = datetime.fromisoformat(x['DATE']).replace(tzinfo=timezone.utc)
        rt = x['REPORT_TYPE'].strip()
        if rt == 'FM-12':  # hourly synop: 10-min mean wind, air temperature
            if t.minute: continue
            h = st.setdefault(hkey(t), {})
            w = x['WND'].split(',')
            if w[3] != '9999' and w[4] in '0145': h['wspd'] = int(w[3]) / 10
            tt = x['TMP'].split(',')
            if tt[0] != '+9999' and tt[1] in '0145': h['temp'] = int(tt[0]) / 10
        elif rt in ('FM-15', 'FM-16'):  # METAR/SPECI: weather codes, gust when reported
            # convention: obs at HH:00 belongs to hour HH-1..HH; obs at HH:30 / HH:01 belongs to HH..HH+1 -> key = start hour
            k = hkey((t - timedelta(minutes=1)).replace(minute=0))
            h = st.setdefault(k, {})
            rem = ' ' + x['REM'].replace('=', ' =') + ' '
            if 'METAR' not in rem and 'SPECI' not in rem: continue
            h['metar'] = 1
            if TS.search(rem): h['ts'] = 1
            if DU.search(rem): h['dust'] = 1
            if RA.search(rem): h['rain_wx'] = 1
            if x['OC1']:
                g = x['OC1'].split(',')
                if g[0] != '9999': h['gust_rep'] = max(h.get('gust_rep', 0), int(g[0]) / 10)
# FM-12 synop present weather (MW1 manual, AW1 automatic) for thunder and dust in years without METAR in ISD
for y in range(Y0, Y1 + 1):
    for x in csv.DictReader(open(f'{D}/isd{y}.csv')):
        if x['REPORT_TYPE'].strip() != 'FM-12': continue
        t = datetime.fromisoformat(x['DATE']).replace(tzinfo=timezone.utc)
        k = hkey((t - timedelta(minutes=1)).replace(minute=0))
        for f in ('MW1', 'MW2'):
            c = x.get(f, '').split(',')[0]
            if c.isdigit():
                c = int(c)
                if c in (17, 29) or 91 <= c <= 99: st.setdefault(k, {})['ts_syn'] = 1
                if c in (6, 7, 8, 9, 30, 31, 32, 33, 34, 35, 98): st.setdefault(k, {})['dust_syn'] = 1
        c = x.get('AW1', '').split(',')[0]
        if c.isdigit():
            c = int(c)
            if c in (13, 17, 90, 91, 92, 93, 94, 95, 96, 99): st.setdefault(k, {})['ts_syn'] = 1
            if c in (6, 7, 27, 28, 29, 30, 31, 32, 33, 34, 35): st.setdefault(k, {})['dust_syn'] = 1
# ERA5 via Open-Meteo: values at T are for the hour ending at T (precip sum, gust max) -> key by T-1h
e = json.load(open(f'{D}/era5.json'))['hourly']
for i, ts in enumerate(e['time']):
    t = datetime.fromisoformat(ts).replace(tzinfo=timezone.utc) - timedelta(hours=1)
    h = st.setdefault(hkey(t), {})
    h['e_gust'] = e['wind_gusts_10m'][i]; h['e_wspd'] = e['wind_speed_10m'][i]
    h['e_prcp'] = e['precipitation'][i]; h['e_temp'] = e['temperature_2m'][i]
# Meteostat station hourly precipitation (2021+ only): column 6 prcp mm, keyed by obs hour (hour ending) -> T-1h
for row in csv.reader(gzip.open(f'{D}/ms.csv.gz', 'rt')):
    if row[0][:4] < '2021' or row[0][:4] > '2025' or row[5] == '': continue
    t = datetime.fromisoformat(row[0]).replace(hour=int(row[1]), tzinfo=timezone.utc) - timedelta(hours=1)
    st.setdefault(hkey(t), {})['m_prcp'] = float(row[5])
json.dump(st, open(sys.argv[2], 'w'))
print(len(st), 'hours')
```

### weather.py

```python
"""Weather at Bomen / Wagga Wagga and the working hours it takes. Stdlib only.
Usage: python3 -I weather.py hours.json   (hours.json from load.py)"""
import json, sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from collections import defaultdict
H = json.load(open(sys.argv[1]))
TZ = ZoneInfo('Australia/Sydney')
MON = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
WORK = set(range(6, 24)) | {0, 1}                 # 06:00-02:00 local, 20 h (reference_site.json work_starts_h 6)
T0 = datetime(2015, 1, 1, tzinfo=TZ).astimezone(timezone.utc)
T1 = datetime(2025, 1, 1, tzinfo=TZ).astimezone(timezone.utc)
COV_END = datetime(2022, 7, 1, tzinfo=TZ).astimezone(timezone.utc)   # METAR in the ISD file to mid-2022 only
rows = []
t = T0
while t < T1:
    k = t.strftime('%Y-%m-%dT%H'); x = H.get(k, {}); lt = t.astimezone(TZ)
    # working day: the day a shift starts (hours 00-01 belong to the previous day's second shift)
    wd = (lt - timedelta(hours=2)).date()
    g = x.get('e_gust'); gr = x.get('gust_rep')
    rows.append(dict(t=t, lt=lt, m=lt.month - 1, work=lt.hour in WORK, wd=wd,
                     gust=None if g is None else max(g, gr or 0), gust_e=g, wspd=x.get('wspd'), rain=x.get('e_prcp'),
                     temp=x.get('temp', x.get('e_temp')), ts=bool(x.get('ts') or x.get('ts_syn')),
                     dust=bool(x.get('dust') or x.get('dust_syn')), cov=t < COV_END, m_prcp=x.get('m_prcp')))
    t += timedelta(hours=1)
for i in range(1, len(rows)): rows[i]['ts_prev'] = rows[i - 1]['ts']
rows[0]['ts_prev'] = False
def share(sel, f, key):
    s = [r for r in rows if sel(r) and r[key] is not None]
    return (sum(1 for r in s if f(r)) / len(s)) if s else float('nan'), len(s)
pc = lambda v: f'{100 * v:.1f}'
out = []
P = out.append
P('## R1 weather by month, all 24 h (station 94910 Wagga Wagga AMO + ERA5 cell -35.00, 147.50; 2015-2024 local time)\n')
P('| Month | ' + ' | '.join(f'mean>{v}' for v in (8, 10, 12, 15, 20)) + ' | ' + ' | '.join(f'gust>{v}' for v in (8, 10, 12, 15, 20)) +
  ' | rain>0.2 | rain>1 | TS h | dust days/mo | >35 °C h | >40 °C h |')
P('|' + '---|' * 17)
def dust_days(sel):
    d = defaultdict(set); mon = defaultdict(set)
    for r in rows:
        if r['cov'] and sel(r):
            mon[r['m']].add((r['lt'].year, r['m']))
            if r['dust']: d[r['m']].add(r['lt'].date())
    return d, mon
dd, dmon = dust_days(lambda r: True)
tot = dict(n=0)
for m in list(range(12)) + ['yr']:
    sel = (lambda r, m=m: r['m'] == m) if m != 'yr' else (lambda r: True)
    c = [pc(share(sel, lambda r, v=v: r['wspd'] > v, 'wspd')[0]) for v in (8, 10, 12, 15, 20)]
    c += [pc(share(sel, lambda r, v=v: r['gust'] > v, 'gust')[0]) for v in (8, 10, 12, 15, 20)]
    c += [pc(share(sel, lambda r: r['rain'] > 0.2, 'rain')[0]), pc(share(sel, lambda r: r['rain'] > 1.0, 'rain')[0])]
    c += [pc(share(lambda r: sel(r) and r['cov'], lambda r: r['ts'], 'ts')[0])]
    if m != 'yr': c += [f"{len(dd[m]) / max(1, len(dmon[m])):.2f}"]
    else: c += [f"{sum(len(v) for v in dd.values()) / sum(len(v) for v in dmon.values()) * 12:.1f}/yr"]
    c += [pc(share(sel, lambda r: r['temp'] > 35, 'temp')[0]), pc(share(sel, lambda r: r['temp'] > 40, 'temp')[0])]
    P(f"| {MON[m] if m != 'yr' else 'Year'} | " + ' | '.join(c) + ' |')
P('\nShares are % of hours. mean = station 10-min mean at 10 m (synop, hourly); gust = hour\'s max 3-s gust at 10 m, ERA5 (fg10) or the station\'s METAR gust if higher; rain = ERA5 hourly precipitation; TS = METAR/SPECI TS or VCTS or synop thunder code in the hour (2015-01 to 2022-06, METAR coverage); dust = METAR DU/BLDU/DS/SS or synop dust code (same period); temperature = station hourly.\n')
# cross-checks
P('Cross-checks (all hours): ' + '; '.join(
    [f"gust>{v} ERA5 only {pc(share(lambda r: True, lambda r, v=v: r['gust_e'] > v, 'gust_e')[0])} %, station mean x1.6 {pc(share(lambda r: True, lambda r, v=v: r['wspd'] * 1.6 > v, 'wspd')[0])} %" for v in (10, 12, 15)]))
q = [r for r in rows if r['m_prcp'] is not None and r['rain'] is not None]
P(f"Rain 2021-2024 where both: station (Meteostat) >0.2 {pc(sum(r['m_prcp'] > 0.2 for r in q) / len(q))} % vs ERA5 {pc(sum(r['rain'] > 0.2 for r in q) / len(q))} %; >1 station {pc(sum(r['m_prcp'] > 1 for r in q) / len(q))} % vs ERA5 {pc(sum(r['rain'] > 1 for r in q) / len(q))} % (n {len(q)} h)\n")
# stop rules
TIERS = {
    'stricter': dict(g=10, rain=0.2, ts_next=True, dust=True, heat=35),
    'proposed': dict(g=12, rain=1.0, ts_next=True, dust=True, heat=35),
    'looser':   dict(g=15, rain=None, ts_next=False, dust=True, heat=40),
}
def base_stop(r, T):   # causes known for all 10 years
    return ((r['gust'] or 0) > T['g'] or (T['rain'] is not None and (r['rain'] or 0) > T['rain'])
            or (r['temp'] is not None and r['temp'] > T['heat']))
def ts_stop(r, T): return r['ts'] or (T['ts_next'] and r['ts_prev']) or (T['dust'] and r['dust'])
W = [r for r in rows if r['work']]
def lost(T, sel=lambda r: True, extra=None):
    """lost share of working hours: base causes over 2015-2024 + thunder/dust increment over the covered period"""
    s = [r for r in W if sel(r)]
    b = sum(1 for r in s if base_stop(r, T) or (extra and extra(r))) / len(s)
    c = [r for r in s if r['cov']]
    inc = sum(1 for r in c if ts_stop(r, T) and not (base_stop(r, T) or (extra and extra(r)))) / len(c)
    return b + inc
P('## R3 working hours lost a day (of 20, 06:00-02:00 local)\n')
P('| Month | ' + ' | '.join(f'gust>{v} only' for v in (8, 10, 12, 15, 20)) + ' | rain>0.2 only | rain>1 only | TS(+1 h)/dust only | >35 °C only | >40 °C only | **stricter** | **proposed** | **looser** |')
P('|' + '---|' * 14)
res = {}
for m in list(range(12)) + ['yr']:
    sel = (lambda r, m=m: r['m'] == m) if m != 'yr' else (lambda r: True)
    s = [r for r in W if sel(r)]; c = [r for r in s if r['cov']]
    cells = [sum((r['gust'] or 0) > v for r in s) / len(s) * 20 for v in (8, 10, 12, 15, 20)]
    cells += [sum((r['rain'] or 0) > v for r in s) / len(s) * 20 for v in (0.2, 1.0)]
    cells += [sum(1 for r in c if r['ts'] or r['ts_prev'] or r['dust']) / len(c) * 20]
    cells += [sum(1 for r in s if r['temp'] is not None and r['temp'] > v) / len(s) * 20 for v in (35, 40)]
    tiers = {k: lost(T, sel) * 20 for k, T in TIERS.items()}
    res[m] = tiers
    P(f"| {MON[m] if m != 'yr' else 'Year'} | " + ' | '.join(f'{v:.2f}' for v in cells) + ' | ' + ' | '.join(f'**{tiers[k]:.2f}**' for k in TIERS) + ' |')
# wet ground sensitivity: rovers also stop while >= 10 mm fell in the past 24 h
idx = {id(r): i for i, r in enumerate(rows)}
def wet(r):
    i = idx[id(r)]; return sum((rows[j]['rain'] or 0) for j in range(max(0, i - 24), i + 1)) >= 10
wetl = lost(TIERS['proposed'], extra=wet) * 20
P(f"\nSensitivity: proposed + rovers stopped while >= 10 mm fell in the past 24 h (wet ground): {wetl:.2f} h lost a day over the year.")
P(f"Sensitivity: proposed with ERA5 gusts only (no METAR gusts): {sum(1 for r in W if (r['gust_e'] or 0) > 12 or (r['rain'] or 0) > 1 or (r['temp'] or 0) > 35) / len(W) * 20:.2f} h a day before the thunder/dust increment.")
# R5 start month: calendar days to bank the reference build's working hours
NEED = 54.5 * 20
avail = defaultdict(float)
for r in W:
    avail[r['wd']] += 0 if (base_stop(r, TIERS['proposed']) or (r['cov'] and ts_stop(r, TIERS['proposed']))) else 1
days = sorted(avail)
P('\n## R5 start month (proposed limits; 1st of the month, 2015-2023 starts)\n\n| Start | calendar days to work 1,090 h (mean of years) | min | max |\n|---|---|---|---|')
r5 = {}
for m in range(12):
    ds = []
    for y in range(2015, 2024):
        d0 = datetime(y, m + 1, 1).date(); acc = 0; n = 0; d = d0
        while acc < NEED and d in avail:
            acc += avail[d]; n += 1; d += timedelta(days=1)
        if acc >= NEED: ds.append(n)
    r5[m] = sum(ds) / len(ds)
    P(f'| {MON[m]} | {r5[m]:.1f} | {min(ds)} | {max(ds)} |')
P(f'\nWithout weather: {NEED / 20:.1f} days.')
json.dump({'tiers_year_h': res['yr'], 'tiers_month_h': {MON[m]: res[m] for m in range(12)}, 'r5': {MON[m]: r5[m] for m in range(12)}, 'wet_sens': wetl}, open('weather_summary.json', 'w'), indent=1)
print('\n'.join(out))
```

### tip.py

```python
"""Wind on a rover carrying a 9-module bay: gust (10 m, 3 s) at which the tip ratio across falls to 1.33.
Stdlib only. Inputs from interfaces/rover_envelope.json (main b814f0b) unless marked ours."""
import math
g = 9.81
M_R, M_B = 1500 + 120, 450.0       # rover + drive max (327), bay at the grip (objectives) kg
TRACK = 1.10; B2 = TRACK / 2       # track (140)
SHIFT = 0.245                      # side-shift toward the low side (140)
L, W = 10.616, 2.382               # bay plan (envelope 'bays')
A = L * W                          # 25.29 m2 plan area
E = 0.25 * W                       # centre of pressure off the tube axis, flat plate (quarter chord), ours
RHO = 1.2
def ratio(v10, cross, acc, zb, cn, h_r, z0=0.03):
    """tip ratio = restoring / overturning about the low (leeward) wheel line, each force counted on its own"""
    th = math.atan(cross)
    k = lambda z: math.log(max(z, 0.2) / z0) / math.log(10 / z0)   # log-law gust profile, open terrain (ours)
    qb = 0.5 * RHO * (v10 * k(zb)) ** 2
    qr = 0.5 * RHO * (v10 * k(0.45)) ** 2
    m = M_R + M_B
    restore = m * g * math.cos(th) * B2 - M_B * g * math.cos(th) * SHIFT   # bay shifted 0.245 m toward the low side
    over = (M_R * h_r + M_B * zb) * (g * math.sin(th) + acc)
    over += cn * qb * A * (B2 - SHIFT + E)          # uplift at the quarter chord on the windward side, lever to the low wheel line
    over += qb * 2.0 * L * 0.20 * zb + qr * 1.2 * 5.2 * 0.5 * 0.45   # edge drag of bay (Cd 2.0 x 0.20 m deep, ours), body side
    return restore / over if over > 0 else 99.0
# calibrate the rover's own CoG height so that the design case (15 % cross, 2 m/s2, no wind, cradle 2.145 m) gives 1.62 (run 140)
zb_entry = 2.145 + 0.062
lo, hi = 0.1, 2.0
for _ in range(60):
    mid = (lo + hi) / 2
    if ratio(0, 0.15, 2.0, zb_entry, 0, mid) > 1.62: lo = mid
    else: hi = mid
H_R = lo
print(f'rover CoG height calibrated to 1.62 at the design case: {H_R:.3f} m')
def limit(cross, acc, zb, cn):
    lo, hi = 0.0, 80.0
    if ratio(0, cross, acc, zb, cn, H_R) < 1.33: return 0.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if ratio(mid, cross, acc, zb, cn, H_R) > 1.33: lo = mid
        else: hi = mid
    return lo
print('case | cross | accel m/s2 | tube axis m | Cn | gust at 10 m for tip 1.33 (m/s)')
for name, c, a, z in [('flat, standing at the pile', 0.0, 0.0, zb_entry), ('flat, driving (turn/brake 0.5)', 0.0, 0.5, 1.6),
                      ('5 % cross, 0.5 m/s2', 0.05, 0.5, zb_entry), ('design case 15 %, 2 m/s2', 0.15, 2.0, zb_entry)]:
    print(name, '|', c, '|', a, '|', round(z, 3), '|', ' / '.join(f'Cn {cn}: {limit(c, a, z, cn):.1f}' for cn in (0.5, 1.0)))
# setting: uplift on the released flat bay against its weight (before it is fastened), 0.9 G vs 1.5 W (AS/NZS 1170.0 style factors, ours)
for cn in (0.3, 0.5, 1.0):
    q = 0.9 * 410.3 * g / (1.5 * cn * A); print(f'bay lifts off its saddles at Cn {cn}: gust {math.sqrt(2 * q / RHO) / (math.log(1.6/0.03)/math.log(10/0.03)):.1f} m/s at 10 m (z 1.6 m)')
# the module the cell's arm carries: wind force against its weight at 2 m
mod_A, mod_m = 2.382 * 1.134, 291.6 / 9   # parts.md: 291.60 kg of modules a bay of 9
for v in (8, 10, 12, 15, 20):
    vz = v * math.log(2 / 0.03) / math.log(10 / 0.03); F = 0.5 * RHO * vz ** 2 * mod_A * 1.2
    print(f'cell: gust {v} m/s at 10 m -> {vz:.1f} m/s at 2 m -> {F:.0f} N on a module = {F / (mod_m * g):.2f} of its weight')
# crane (Liebherr, EN 13000 constant 1.2 m2/t): v_max = v_tab * sqrt(1.2 * m_H / A_W)
mH, AW = 0.45 + 0.15, A * 1.2
print(f'crane lifting one bay flat-on to the wind: {9.0 * math.sqrt(1.2 * mH / AW):.1f} m/s (v_tab 9.0), {11.2 * math.sqrt(1.2 * mH / AW):.1f} (v_tab 11.2)')
```

### tip.py output

```
rover CoG height calibrated to 1.62 at the design case: 0.487 m
case | cross | accel m/s2 | tube axis m | Cn | gust at 10 m for tip 1.33 (m/s)
flat, standing at the pile | 0.0 | 0.0 | 2.207 | Cn 0.5: 32.9 / Cn 1.0: 26.6
flat, driving (turn/brake 0.5) | 0.0 | 0.5 | 1.6 | Cn 0.5: 35.9 / Cn 1.0: 28.4
5 % cross, 0.5 m/s2 | 0.05 | 0.5 | 2.207 | Cn 0.5: 28.8 / Cn 1.0: 23.3
design case 15 %, 2 m/s2 | 0.15 | 2.0 | 2.207 | Cn 0.5: 13.8 / Cn 1.0: 11.2
bay lifts off its saddles at Cn 0.3: gust 33.6 m/s at 10 m (z 1.6 m)
bay lifts off its saddles at Cn 0.5: gust 26.1 m/s at 10 m (z 1.6 m)
bay lifts off its saddles at Cn 1.0: gust 18.4 m/s at 10 m (z 1.6 m)
cell: gust 8 m/s at 10 m -> 5.8 m/s at 2 m -> 65 N on a module = 0.20 of its weight
cell: gust 10 m/s at 10 m -> 7.2 m/s at 2 m -> 102 N on a module = 0.32 of its weight
cell: gust 12 m/s at 10 m -> 8.7 m/s at 2 m -> 146 N on a module = 0.46 of its weight
cell: gust 15 m/s at 10 m -> 10.8 m/s at 2 m -> 229 N on a module = 0.72 of its weight
cell: gust 20 m/s at 10 m -> 14.5 m/s at 2 m -> 407 N on a module = 1.28 of its weight
crane lifting one bay flat-on to the wind: 1.4 m/s (v_tab 9.0), 1.7 (v_tab 11.2)
```
