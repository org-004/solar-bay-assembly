Simulation: the site model at `3ab3fd2+changes` (cell v65, one working system: 10 rovers, the reference's layout and uptime) run at each sampled farm's hours worked after its weather and its mud share. Not a build record; the farms' weather and ground are ERA5 and ERA5-Land with soil maps, checked on the ground only where the last column says.

| Region | Draws counted (of drawn) | MW they stand for | Mud, % of hours worked: P25 / median / P75 | Modules a day: P25 / median / P75 | Share of its MW below Bomen run alike (961 a day) | How it was checked on the ground |
|---|---|---|---|---|---|---|
| US dry: West, Texas and Southeast (492's chain) | 13 of 18 | 46,274 | 1.2 / **7.5** / 35.6 | 1,007 / **1,266** / 1,341 | 15 % | In-situ moisture at 3 of 13 farms (511, python3 -I docs/site-typical/insitu_511.py): at Robins AFB and SR Toombs (GA), AEMN stations 11 and 17 km away on the same sandy soils put 0.3 and 0.8 % of days of a year over the limit where the chain puts 0.6 and 6.1 % (a 30 cm sensor, daily: the only open record there); the thresholds matching the stations lie within the chain's +-0.026 band, so the shares stand. Waco's (TX) is unchecked: SCAN Riesel (26 km) is on a silty clay, where the chain overstates (84 % of hours against 55 %) because that clay's limit lies at its wilting point, as ANSON's does. |
| US Midwest/Northeast (504's corrected chain) | 6 of 6 | 21,357 | 38.3 / **50.5** / 56.4 | 654 / **732** / 952 | 100 % | Corrected chain (504): in-situ moisture stations at 2 of the 6 farms (Darien WI, Arche OH) and dated boring logs near Arche (8 of 13 agree); the other 4 corrected by the same rule, unchecked. |
| US, both above | 19 of 24 | 67,630 | 2.5 / **35.2** / 47.7 | 782 / **1,014** / 1,313 | 42 % | Its two parts' checks: the Midwest/Northeast at 2 farms of 6, the dry regions at 3 of 13 (one of them, Waco, on another soil). |
| Australia (492's chain, AU soil rule; Darlington Point by in-situ moisture) | 8 of 8 | 8,879 | 1.1 / **4.8** / 18.3 | 1,219 / **1,395** / 1,491 | 0 % | Soil classes from a texture rule (SLGA), checked by dated logs at 1 farm of 8 (Wellington, where the logged clay leaves its share at 0 %) and by in-situ moisture at 2 (514, python3 -I docs/site-typical/insitu_514.py). Darlington Point corrected: OzNet Y2 (4 km, 0-5 cm, same sandy clay loam), over the 2.5 years its probe reads the wet range (2015-20), puts 34 % of hours over the farm's limit where ERA5-Land through the chain puts 51 %; the ERA5-Land threshold matching it (0.259, against the chain's 0.209) gives a share of 29 % (was 51 %). Y4 (9 km) and Y2 after Feb 2020 never read above 0.22, under the soil's field capacity (0.29), and are not used. Sunraysia untested: OzNet M5 (17 km, same soil) never reads above 0.21 in 2001-14, so its 6 % stands as the chain gives it. The other 4 farms with a share: no open in-situ record within 50 km. |
| All shown, US and Australia by MW | 27 of 32 | 76,510 | 1.9 / **21.9** / 47.7 | 833 / **1,113** / 1,337 | 37 % | As its regions: compared with the ground at 7 farms of 27. |
| Bomen (NSW), run as the farms are: 07-18 every day, ERA5 weather at its point, no holiday off | - | 120.6 MWdc | **37.6** | **961** | - | Checked by 9 dated strength logs within 44 km (477). |
| **The reference figure**: Bomen as the site figure runs it, NSW public holidays off, the reference's weather tables | - | 120.6 MWdc | 38.3 | **918** | - | Checked by 9 dated strength logs within 44 km (477). |

The two Bomen rows differ by +43.2 modules a day (961 against 918) only in how the days are counted, not in the ground: the farms are all run at 07-18 every day with no holiday off and their weather from ERA5 at their own point (Bomen so: 9.44 h a day after the weather, mud 37.62 %), while the reference keeps NSW public holidays off and the weather tables of the reference site (9.11 h a day after the weather, mud 38.30 %). Compare a region with the first Bomen row; the second is the site figure as published.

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
| US dry: West, Texas and Southeast (492's chain) | 1,007: +88 (Thunder Wolf Energy Center Hybrid) | 1,266: -30 (San Pablo Raceway) | 1,341: -9 (Robins Air Force Base Solar) |
| US Midwest/Northeast (504's corrected chain) | 654: +36 (Wolf Run Solar) | 732: +30 (Wolf Run Solar) | 952: -142 (Fairbanks Solar Project) |
| US, both above | 782: +60 (Wolf Run Solar) | 1,014: +81 (Thunder Wolf Energy Center Hybrid) | 1,313: -39 (San Pablo Raceway) |
| Australia (492's chain, AU soil rule; Darlington Point by in-situ moisture) | 1,219: +154 (Darlington Point Solar Farm) | 1,395: +20 (Darlington Point Solar Farm) | 1,491: -44 (Wellington Solar Farm) |
| All shown, US and Australia by MW | 833: +78 (Wolf Run Solar) | 1,113: +66 (Rexford Solar Farm) | 1,337: -8 (Robins Air Force Base Solar) |

For continuity with 504's table (US with ANSON counted at its 100 % and Powells Creek by 492's chain, 21 draws): 690 / 985 / 1,287 modules a day.
