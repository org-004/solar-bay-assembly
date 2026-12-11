# Checking the wet-ground figure against the ground (task 504)

**US Midwest/Northeast: fit to show builders only after correction.** Two independent in-situ networks near two of the six humid
draws (Darien WI: Wisconet 10 cm at 14 and 31 km, same silt loam; Arche OH: Enviroweather 0-30 cm at 24 km, same loam) put
44.7-57.7 % of the 07-18 hours above the plants' own limit moisture, where 492's chain puts 72.1-89.3 % over the same hours.
ERA5-Land's raw 0-7 cm moisture is close to the stations' (+0.007 to +0.044 m3/m3); the error is the chain's mapping of
the real soil's limit into ERA5-Land's texture class (wilting point to field capacity), which puts the threshold
0.016-0.105 m3/m3 below the real soil's limit at the six plants (0.073 at Darien, 0.016 at Arche). Corrected chain (threshold = the real soil's limit + the stations' mean bias +0.026): the
six Midwest shares fall from 70-93 % to 35-60 %; the US median stays 35.6 %, P75 falls 75.9 -> 54.0 %, Bomen moves from
the 52nd to the 60th US percentile. The dated Ohio DOT logs near Arche (R2) agree with the corrected threshold in 8 of 13
borings against 5 of 13 for 492's.

**US dry West, Texas and Southeast: as it is, but unchecked.** No station was compared there; the correction is not
carried to them (the sensitivity row shows it would be wrong at sands and clays whose ERA5-Land class differs).

**Australia: as it is, with the caveat that its classes are unchecked.** Dated borehole classes were found for one of the
eight draws (Wellington: CI-CH clay where the rule says CL); its share stays 0.00 %, so the AU quartiles, median and
Bomen's 88th AU percentile are unchanged. R4's four were not met.

Commands (each prints its table below; ERA5-Land into DATA_DIR, not committed):

    python3 -I docs/site-typical/insitu.py [DATA_DIR]        R1, from the committed station records insitu/*.csv.gz
    python3 -I docs/site-typical/ground_504.py [DATA_DIR]    R2, from ground_504.csv (--extract rebuilds it from ODOT)
    python3 -I docs/site-typical/typical.py --table          R3, R4 (the 'Corrected' part; --corrected reruns it, ~1 h)

Searched and not usable: Illinois Climate Network (Perry, 40 km from Wolf Run) needs a registered login; Purdue Mesonet
(Indiana) returned HTTP 500 throughout; Enviroweather stations near Pine River are loamy sand (Mount Pleasant 15 km,
Ithaca 23 km) or sand; USCRN and SCAN have nothing within 50 km of any of the six (nearest 70 km); Maryland Mesonet's open
download has no soil moisture; Darien's PSC docket list is script-loaded and the town's copy of the application 404s;
no Walworth County boring log was found. AU: NSW planning searches for Darlington Point, Nevertire and Sunraysia found no
geotechnical report.

## R1: ERA5-Land against in-situ moisture

| plant (soil) | station (soil at its point) | distance km | depth | period (years; hours 07-18 with both) | mean theta ERA5-Land 0-7 / station | bias ERA5-Land 0-7 minus station (0-28 cm for a 0-30 cm probe) | P10-P90 ERA5-Land / station | threshold ERA5-Land (492) / real soil limit at the plant / at the station's soil | share above threshold: ERA5-Land / station (plant's limit) / station (own soil's limit) | station share at the plant's limit -0.02 / +0.02 (sensor accuracy) | ERA5-Land share over the plant's limit unmapped | 492's share (10 y, hours worked) | ERA5-Land threshold matching the station (shift) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Darien Solar (SIL, ML) | Wisconet DUDA Walworth (SSURGO 425667 (7748A) Plano silt loam, Ap 0-41 cm: SIL, ML) | 14 | 10 cm | 2024-05-22 to 2026-11-30 (2.52; 10102) | 0.315 / 0.308 | +0.007 | 0.225-0.385 / 0.144-0.403 | 0.243 / 0.316 / 0.316 | **86.7 %** / **57.7 %** / 57.7 % | 64.4 / 49.6 % | 58.4 % | 87.1 % | 0.318 (+0.075) |
| Darien Solar (SIL, ML) | Wisconet COSP Cold Spring (SSURGO 7370B Saylesville silt loam, Ap 0-25 cm: SIL, CL) | 31 | 10 cm | 2023-10-19 to 2026-11-30 (3.12; 12505) | 0.326 / 0.281 | +0.044 | 0.238-0.392 / 0.148-0.361 | 0.243 / 0.316 / 0.344 | **89.3 %** / **46.0 %** / 22.1 % | 56.6 / 29.2 % | 65.8 % | 87.1 % | 0.345 (+0.102) |
| Arche Energy Project, LLC (L, CL) | Enviroweather hdn Clayton MI (SSURGO BntaaA Blount loam, Ap 0-23 cm: L, CL/CL-ML) | 24 | 0-30 cm | 2015-01-01 to 2026-11-30 (11.92; 47835) | 0.337 / 0.310 | +0.027 (+0.024) | 0.239-0.400 / 0.217-0.384 | 0.312 / 0.328 / 0.344 | **72.1 %** / **44.7 %** / 29.8 % | 59.7 / 26.6 % | 66.0 % | 69.6 % | 0.361 (+0.049) |

Mean bias, ERA5-Land 0-7 cm minus station, over the 3 stations (each station once): +0.026 m3/m3; typical.py --corrected reads it from insitu/insitu.json.

## R2: dated logs near Arche

| date | report, boring | km from Arche | first stratum (moisture) | sample: HP tsf, LL/PL, MC % dry wt (ODOT class) | log call | relation at MC (class): RCI psi -> call | ERA5-Land 0-7 cm, 07-18 mean -> 492 (0.312) / corrected (0.354) | station hdn 0-30 cm -> call (0.328) |
|---|---|---|---|---|---|---|---|---|
| 2022-04-18 | HEN-110524-GEO B-009-1-22 | 31 | very stiff (moist) | 2.75, 45/24, 37 (A-7-6) | DRY | CL: 16 -> WET | 0.376 -> WET / WET | 0.367 -> WET |
| 2023-09-05 | FUL-118185-GEO B-002-0-23 | 20 | very stiff (damp) | 3.50, 31/17, 16 (A-6a) | DRY | CL: 305 -> DRY | 0.073 -> DRY / DRY | 0.308 -> DRY |
| 2023-09-05 | FUL-118185-GEO B-003-0-23 | 20 | stiff (damp) | 1.25, 31/19, 15 (A-6a) | DRY | CL: 382 -> DRY | 0.073 -> DRY / DRY | 0.308 -> DRY |
| 2023-12-22 | HEN-118189-GEO B-003-0-23 | 23 | very stiff (moist) | 2.25, 35/19, 23 (A-6b) | DRY | CL: 85 -> DRY | 0.343 -> WET / DRY | 0.344 -> WET |
| 2023-12-22 | HEN-118189-GEO B-004-0-23 | 23 | very stiff (moist) | 3.50, 31/17, 20 (A-6a) | DRY | CL: 139 -> DRY | 0.343 -> WET / DRY | 0.344 -> WET |
| 2023-12-22 | HEN-118189-GEO B-005-0-23 | 23 | medium stiff (moist) | 1.00, 38/20, 26 (A-6b) | WET | CL: 55 -> WET | 0.343 -> WET / DRY | 0.344 -> WET |
| 2023-12-22 | HEN-118189-GEO B-008-0-23 | 23 | very stiff (moist) | 3.00, 37/20, 26 (A-6b) | DRY | CL: 55 -> WET | 0.343 -> WET / DRY | 0.344 -> WET |
| 2024-07-03 | WIL-114748-GEO B-001-0-24 | 19 | loose (damp) | -, -/-, 16 (A-3) | - | CL: 305 -> DRY | 0.268 -> DRY / DRY | 0.245 -> DRY |
| 2024-07-12 | HEN-118189-GEO B-004-2-24 | 23 | stiff (damp) | 2.25, -/-, 24 (A-7-6) | DRY | CH: 162 -> DRY | 0.337 -> WET / DRY | 0.374 -> WET |
| 2024-07-12 | HEN-118189-GEO B-005-1-24 | 23 | medium stiff (moist) | 2.50, 53/28, 31 (A-7-6) | WET | CH: 81 -> DRY | 0.337 -> WET / DRY | 0.374 -> WET |
| 2024-07-12 | HEN-118189-GEO B-008-1-24 | 23 | stiff (damp) | 4.25, -/-, 23 (A-7-6) | DRY | CH: 182 -> DRY | 0.337 -> WET / DRY | 0.374 -> WET |
| 2024-07-15 | HEN-118189-GEO B-002-2-24 | 23 | stiff (damp) | 4.25, -/-, 26 (A-7-6) | DRY | CH: 131 -> DRY | 0.375 -> WET / WET | 0.361 -> WET |
| 2024-07-15 | HEN-118189-GEO B-007-1-24 | 23 | stiff (damp) | 3.50, 49/25, 24 (A-7-6) | DRY | CL: 73 -> WET | 0.375 -> WET / WET | 0.361 -> WET |
| 2025-09-29 | WIL-113097-GEO ? | 21 | very stiff (moist) | 3.00, -/-, 28 (A-7-6) | DRY | CH: 107 -> DRY | 0.185 -> DRY / DRY | 0.213 -> DRY |

Agreement with the log calls (14 borings, 7 dates; log calls: 11 DRY, 2 WET):
- relation: 9 of 13 agree; 3 called WET where the log is DRY, 1 called DRY where the log is WET
- ERA5-Land, 492: 5 of 13 agree; 8 called WET where the log is DRY, 0 called DRY where the log is WET
- ERA5-Land, corrected: 8 of 13 agree; 3 called WET where the log is DRY, 2 called DRY where the log is WET
- station: 5 of 13 agree; 8 called WET where the log is DRY, 0 called DRY where the log is WET

## R3, R4: the corrected distribution (typical.py --table)

| check | this code | committed | difference |
|---|---|---|---|
| Bomen, mud % of hours worked (07-18, NSW holidays off but Easter; settled threshold 0.293; ERA5 weather), rerun by --corrected | 37.99 | 38.30 | -0.31 |

Corrected chain: threshold = the plant's real-soil limit moisture by volume (unmapped) +0.026 m3/m3 (the mean bias of ERA5-Land 0-7 cm over 3 in-situ stations, insitu.py).

| # | plant | state | group | USCS | limit theta (real soil) | threshold 492 -> corrected (low/high) | mud % of hours worked 492 -> corrected (low-high) | modules a day 492 -> corrected |
|---|---|---|---|---|---|---|---|---|
| US 10 | Wolf Run Solar | IL | midwest | CL | 0.297 | 0.274 -> 0.323 (0.349/0.297) | 77.70 -> **59.74** (43.61-70.72) | 312.1 -> 559.9 |
| US 11 | Fairbanks Solar Project | IN | midwest | CL | 0.339 | 0.295 -> 0.365 (0.391/0.339) | 75.30 -> **38.30** (13.77-59.54) | 350.6 -> 864.3 |
| US 12 | Pine River Solar Park | MI | midwest | ML | 0.340 | 0.235 -> 0.366 (0.392/0.340) | 92.70 -> **35.18** (11.70-58.24) | 99.0 -> 860.0 |
| US 15 | Arche Energy Project, LLC | OH | midwest | CL | 0.328 | 0.312 -> 0.354 (0.380/0.328) | 69.60 -> **47.66** (22.11-63.63) | 402.4 -> 688.6 |
| US 16 | Great Cove Solar II | PA | midwest | CL | 0.328 | 0.267 -> 0.354 (0.380/0.328) | 87.23 -> **56.39** (35.28-67.85) | 173.8 -> 590.6 |
| US 24 | Darien Solar | WI | midwest | ML | 0.316 | 0.243 -> 0.342 (0.368/0.316) | 87.12 -> **53.26** (30.30-68.33) | 176.7 -> 634.5 |
| AU 4 | Wellington Solar Farm | NSW1 | au_bore | CH (rule CL; Douglas Partners 91256.00 (Feb 2018), Wellington test pits 10 Jan 2018: thin silt topsoil over hard CI-CH clay) | 0.436 | 0.471 -> 0.505 (0.531/0.479) | 0.00 -> **0.00** (0.00-0.00) | 1379.0 -> 1379.0 |
| US 1 | Storey Solar and Storage | AZ | us_other | SC-SM | 0.231 | 0.373 -> 0.257 (0.283/0.231) | 0.32 -> **10.46** (6.40-15.73) | 1144.6 -> 1031.5 |
| US 13 | Harts Mill Solar, LLC | NC | us_other | ML | 0.330 | 0.472 -> 0.356 (0.382/0.330) | 0.00 -> **69.71** (52.46-81.68) | 1388.9 -> 430.4 |
| US 14 | Copper Mountain Solar 5, LLC | NV | us_other | SM | 0.250 | 0.399 -> 0.276 (0.302/0.250) | 0.02 -> **1.94** (1.02-3.42) | 1063.0 -> 1042.9 |
| US 17 | Roadrunner, LLC | TX | us_other | CL | 0.339 | 0.178 -> 0.365 (0.391/0.339) | 11.13 -> **0.00** (0.00-0.01) | 1090.2 -> 1223.0 |
| US 18 | ANSON Solar Center, LLC | TX | us_other | CL | 0.325 | 0.122 -> 0.351 (0.377/0.325) | 100.00 -> **5.82** (2.50-10.60) | 0.0 -> 1075.9 |
| US 19 | Ellis Solar, LLC | TX | us_other | CH | 0.461 | 0.379 -> 0.487 (0.513/0.461) | 58.69 -> **2.41** (0.12-11.80) | 524.6 -> 1220.2 |
| US 2 | San Pablo Raceway | CA | us_other | SC | 0.251 | 0.326 -> 0.277 (0.303/0.251) | 4.11 -> **8.83** (6.23-11.24) | 1198.8 -> 1141.7 |
| US 20 | Waco Solar | TX | us_other | CL | 0.375 | 0.471 -> 0.401 (0.427/0.375) | 7.46 -> **50.04** (35.85-60.34) | 1151.7 -> 628.7 |
| US 21 | Texas Solar Nova 2 | TX | us_other | SM | 0.255 | 0.372 -> 0.281 (0.307/0.255) | 1.51 -> **14.96** (9.83-21.68) | 1208.8 -> 1047.2 |
| US 22 | Hopkins Energy LLC | TX | us_other | CL-ML | 0.337 | 0.347 -> 0.363 (0.389/0.337) | 35.59 -> **25.43** (11.22-41.90) | 890.3 -> 1027.2 |
| US 23 | Powells Creek Solar - Hybrid | VA | us_other | SC | 0.255 | 0.376 -> 0.281 (0.307/0.255) | 73.40 -> **97.67** (92.88-99.98) | 383.2 -> 34.6 |
| US 4 | Rexford Solar Farm | CA | us_other | CH | 0.414 | 0.330 -> 0.440 (0.466/0.414) | 35.60 -> **12.45** (5.95-19.14) | 916.3 -> 1237.2 |
| US 5 | Thunder Wolf Energy Center Hybrid | CO | us_other | CL | 0.328 | 0.192 -> 0.354 (0.380/0.328) | 47.75 -> **1.65** (0.62-3.62) | 761.3 -> 1412.9 |
| US 8 | Robins Air Force Base Solar | GA | us_other | SC-SM | 0.250 | 0.315 -> 0.276 (0.302/0.250) | 1.91 -> **9.71** (3.39-21.16) | 1391.7 -> 1284.1 |
| US 9 | SR Toombs, LLC | GA | us_other | SM | 0.226 | 0.455 -> 0.252 (0.278/0.226) | 11.94 -> **100.00** (93.65-100.00) | 1223.0 -> 0.0 |

### corrected: the Midwest group by the corrected chain, AU by logged classes

Bomen (the reference): mud 38.30 % of hours worked, 829.5 modules a day (v62, this tree); run as the sample is (07-18 every day, ERA5 weather): mud 37.62 %, 868.6 modules a day. Each draw stands for its country's step of MW (sample.csv step_mw), so the quantiles are MW-weighted; the plants with no relation are left out of them.

| group | draws with a share | MW they stand for | mud %: P25 / median / P75 | MW with mud above Bomen's 38.30 % | Bomen's percentile (mud) | modules a day: P25 / median / P75 | MW with fewer modules a day than Bomen as run here (869) | no relation: draws, their own MW, MW they stand for |
|---|---|---|---|---|---|---|---|---|
| all (US + AU, by MW) | 29 of 32 | 83629 | 3.1 / **35.2** / 51.9 | 38 % | 62 | 657 / **911** / 1204 | 44 % | 3, 399 MW, 10678 MW (11 %) |
| US | 21 of 24 | 74750 | 3.6 / **35.6** / 54.0 | 40 % | 60 | 624 / **890** / 1163 | 48 % | 3, 399 MW, 10678 MW (12 %) |
| AU | 8 of 8 | 8879 | 1.1 / **4.8** / 20.9 | 12 % | 88 | 1073 / **1262** / 1349 | 12 % | 0, 0 MW, 0 MW (0 %) |
| all, less the chain out of range (*) | 28 of 31 | 80069 | 2.4 / **34.7** / 48.7 | 35 % | 65 | 684 / **934** / 1206 | 41 % | 3, 399 MW, 10678 MW (12 %) |

(*) a plant whose strength-limit moisture (the relation at VCI50, by volume) lies below its own topsoil's wilting point: the chain then puts the threshold below ERA5-Land's wilting point, and every hour but the driest is mud: US-403962 ANSON Solar Center, LLC (0.325 < 0.347).

### sensitivity, out of the check's range and not a result: every US draw by the corrected chain (the unmapped limit holds only where ERA5-Land's texture class fits the topsoil, as at the checked silt loams and loams; at sands in a fine class it overstates, at clays in a coarse or medium class it understates), AU by logged classes

Bomen (the reference): mud 38.30 % of hours worked, 829.5 modules a day (v62, this tree); run as the sample is (07-18 every day, ERA5 weather): mud 37.62 %, 868.6 modules a day. Each draw stands for its country's step of MW (sample.csv step_mw), so the quantiles are MW-weighted; the plants with no relation are left out of them.

| group | draws with a share | MW they stand for | mud %: P25 / median / P75 | MW with mud above Bomen's 38.30 % | Bomen's percentile (mud) | modules a day: P25 / median / P75 | MW with fewer modules a day than Bomen as run here (869) | no relation: draws, their own MW, MW they stand for |
|---|---|---|---|---|---|---|---|---|
| all (US + AU, by MW) | 29 of 32 | 83629 | 5.8 / **18.9** / 51.9 | 38 % | 62 | 631 / **1030** / 1222 | 44 % | 3, 399 MW, 10678 MW (11 %) |
| US | 21 of 24 | 74750 | 8.1 / **25.4** / 54.0 | 40 % | 60 | 619 / **1027** / 1161 | 48 % | 3, 399 MW, 10678 MW (12 %) |
| AU | 8 of 8 | 8879 | 1.1 / **4.8** / 20.9 | 12 % | 88 | 1073 / **1262** / 1349 | 12 % | 0, 0 MW, 0 MW (0 %) |
| all, less the chain out of range (*) | 29 of 32 | 83629 | 5.8 / **18.9** / 51.9 | 38 % | 62 | 631 / **1030** / 1222 | 44 % | 3, 399 MW, 10678 MW (11 %) |

(*) a plant whose strength-limit moisture (the relation at VCI50, by volume) lies below its own topsoil's wilting point: the chain then puts the threshold below ERA5-Land's wilting point, and every hour but the driest is mud: none.
