# Checking the dry-region wet-ground figures against the ground (task 511)

**US dry West, Texas and Southeast: the shares stand where they could be checked; no correction.** Three of the 13
counted dry draws have an in-situ moisture record without a key within 50 km. At the two Southeast draws the stations
stand on the plants' own sandy soils and agree with 492's chain: over the one year Georgia's AEMN keeps open, Robins AFB
(Byron, 11 km) has 0.6 % of days over the threshold by ERA5-Land and 0.3 % by the station, SR Toombs (Vidalia, 17 km)
6.1 % and 0.8 %; the ERA5-Land thresholds that would match the stations (0.318, 0.479) lie inside the chain's own
+-0.026 band (0.289-0.341, 0.429-0.481), so the published shares (1.91 %, 11.94 %) stand. 504's correction would be
wrong there (86.9-100 % at these sands in a fine class), which confirms 504's warning. Texas: the only record in reach
of any Texas draw, SCAN Riesel (26 km from Waco), is on a silty clay where Waco's topsoil is a fine sandy loam, so
Waco's 7.46 % is not tested. At Riesel's own soil the chain puts 83.6 % of hours over the limit where the station puts
54.7 % (50.0-58.9 at +-0.02): it overstates where the relation's limit (0.309) lies at the soil's wilting point (0.315),
ANSON's case (limit 0.022 below it, left out at 100 %); 504's unmapped chain gives 64.6 % there. ANSON therefore stays
out of the quantiles. No dry figure moves: dry median 1,145 modules a day, as published; the region's "How it was
checked" text (site/site_regions.py) now says this, and the publish job rewrites docs/site-regions/regions.md.

**Australia (R4): Darlington Point's share does not stand.** (Task 514, check_514.md: Y4 never reads above 0.219 and Y2 never above 0.203 after February 2020, below the soil's field capacity 0.290, so the 20 % and 1 % below count capped probes; over Y2's readable 2.5 years the station puts 34 % and the corrected share is 29.38 %.) OzNet Y2 (4 km, 0-5 cm, same sandy clay loam by SLGA,
4.4 years of 2015-23) puts 20.2 % of the 07-18 hours over the plant's limit where ERA5-Land through the chain puts
56.7 %; Y4 (9 km, 5.2 years) 1.1 % against 45.2 %. ERA5-Land is wetter than both by +0.056 m3/m3 (504's Midwest
stations: +0.007 to +0.044; 466's CHAIN_ERR 0.026), and the threshold matching Y2 is 0.303, outside the chain's band
0.183-0.235. The published share (50.96 %) is overstated, so Australia's P25 (1,073, which Darlington Point moves by
+168) is low. Not corrected here (R4 asks for the report; one farm of eight is checked); the AU text says so.

Commands (ERA5-Land into DATA_DIR, not committed):

    python3 -I docs/site-typical/insitu_511.py [DATA_DIR]       the table below, from the committed records insitu/
    python3 -I docs/site-typical/insitu_511.py --fetch-stations [CACHE_DIR]   the records again (AWDB, AEMN, OzNet)

Bomen's check (R3), rerun by `typical.py --corrected` at this commit: 37.99 % against 38.30 % (-0.31); the Midwest
figures of 504 are unchanged (results.json is not changed by this task; the first two Midwest draws were rerun to the
same figures: Wolf Run 59.74 %, Fairbanks 38.30 %).

## R1, R4: ERA5-Land against in-situ moisture

| draw (soil; ERA5-Land class) | station (soil at its point) | distance km | depth, step | period (years; hours 07-18 or days with both) | mean theta ERA5-Land 0-7 / station | bias ERA5-Land 0-7 minus station (7-28 cm for the 30 cm sensor) | P10-P90 ERA5-Land / station | threshold 492 (ERA5-Land) / plant's limit / station soil's limit | **share above threshold: ERA5-Land (492) / station (plant's limit)** | station at the plant's limit -0.02 / +0.02 | the chain at the station's soil: ERA5-Land / station (own limit; -0.02 / +0.02) | 504's corrected chain (limit unmapped + 504's bias): ERA5-Land at the plant's limit / at the station soil's limit | 492's share (10 y, hours worked) | ERA5-Land threshold matching the station (shift) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Waco Solar, TX (FSL, CL; fine) | SCAN 2199 Riesel TX (SSURGO 365457 (38) Lott silty clay, H1 0-38 cm: SIC, CL (CH/CL; 42.5 % clay)) | 26 | 5 cm, hourly | 2015-01-01 to 2026-12-04 (8.72; 34747) | 0.370 / 0.341 | +0.028 | 0.254-0.464 / 0.129-0.580 | 0.471 / 0.375 / 0.309 | **7.2 %** / **38.5 %** | 42.9 / 35.0 % | 83.6 % / 54.7 % (58.9 / 50.0) | 43.0 % / 64.6 % | 7.46 % | 0.412 (-0.059) |
| Robins Air Force Base Solar, GA (SL, SC-SM; medium-fine) | AEMN Byron GA (SSURGO 325917 (NgA) Norfolk loamy fine sand, Ap 0-15 cm: LFS, SC-SM) | 11 | 30 cm (12 in), daily | 2025-12-10 to 2026-12-03 (0.98; 359) | 0.171 / 0.152 | +0.019 (+0.020) | 0.082-0.259 / 0.088-0.200 | 0.315 / 0.250 / 0.253 | **0.6 %** / **0.3 %** | 0.6 / 0.3 % | 0.0 % / 0.3 % (0.6 / 0.3) | 4.5 % / 4.5 % | 1.91 % | 0.318 (+0.003) |
| SR Toombs, LLC, GA (LS, SM; fine) | AEMN Vidalia GA (SSURGO 326067 (TqA) Tifton loamy sand, Apc 0-28 cm: LS, SM (SP-SM/SM)) | 17 | 30 cm (12 in), daily | 2025-12-10 to 2026-12-03 (0.98; 359) | 0.368 / 0.127 | +0.241 (+0.233) | 0.284-0.446 / 0.080-0.166 | 0.455 / 0.226 / 0.263 | **6.1 %** / **0.8 %** | 1.4 / 0.3 % | 3.9 % / 0.0 % (0.3 / 0.0) | 100.0 % / 86.9 % | 11.94 % | 0.479 (+0.024) |
| Darlington Point Solar Farm, NSW1 (SCL, SC; medium-fine) | OzNet Y2 Yanco (SLGA 0-5 cm at the point: 27/15/58 clay/silt/sand -> USDA SCL, SC (the AU rule)) | 4 | 0-5 cm, hourly | 2015-03-01 to 2023-08-31 (4.40; 17031) | 0.229 / 0.173 | +0.056 | 0.132-0.342 / 0.086-0.333 | 0.209 / 0.213 / 0.216 | **56.7 %** / **20.2 %** | 24.7 / 18.8 % | 43.4 % / 20.0 % (23.8 / 18.5) | 44.4 % / 42.9 % | 50.96 % | 0.303 (+0.094) |
| Darlington Point Solar Farm, NSW1 (SCL, SC; medium-fine) | OzNet Y4 Yanco (SLGA 0-5 cm at the point: 26/14/60 clay/silt/sand -> USDA SCL, SC (the AU rule)) | 9 | 0-5 cm, hourly | 2015-03-01 to 2020-12-06 (5.23; 20976) | 0.210 / 0.154 | +0.056 | 0.130-0.319 / 0.096-0.199 | 0.209 / 0.213 / 0.210 | **45.2 %** / **1.1 %** | 16.8 / 0.0 % | 28.7 % / 2.5 % (20.7 / 0.0) | 32.6 % / 34.2 % | 50.96 % | 0.391 (+0.182) |

Verdict by draw (a share stands when the ERA5-Land threshold matching the station lies within the chain's own band, its threshold +-0.026, the published low-high range):
- Waco Solar, by SCAN 2199 Riesel TX: no test of the draw: the station is on another soil (matched 0.412).
- Robins Air Force Base Solar, by AEMN Byron GA: stands: the matched threshold lies in the chain's band 0.289-0.341 (matched 0.318).
- SR Toombs, LLC, by AEMN Vidalia GA: stands: the matched threshold lies in the chain's band 0.429-0.481 (matched 0.479).
- Darlington Point Solar Farm, by OzNet Y2 Yanco: does not stand: the matched threshold lies outside the chain's band 0.183-0.235 (matched 0.303).
- Darlington Point Solar Farm, by OzNet Y4 Yanco: does not stand: the matched threshold lies outside the chain's band 0.183-0.235 (matched 0.391).

Station readings above their soil's porosity (1 - bulk density / 2.65): SCAN 2199 Riesel TX 17.0 %; AEMN Byron GA 0.0 %; AEMN Vidalia GA 0.0 %; OzNet Y2 Yanco 0.0 %; OzNet Y4 Yanco 0.0 %.

How to read it: 'ERA5-Land (492)' is ERA5-Land 0-7 cm over the plant's published threshold (what the published share
counts, here over the compared hours or days, not the 10 years); 'station (plant's limit)' is the station over the
plant's real-soil limit, unmapped. For the 30 cm AEMN sensor the comparison is of daily means (ERA5-Land's 24 local
hours), 359 days (the open page keeps the last year; ERA5-Land reached 2026-12-04): short of a full year by 6 days and
deeper than the 10 cm asked; it damps the surface's wet spells, so its share is a lower bound for the topsoil's.

## Searched and not usable (R1, 50 km of the 13 dry draws with a share)

- USCRN: nearest with soil moisture 60-89 km (La Junta CO 60 km from Thunder Wolf, Monahans TX 73 km from Roadrunner);
  Coolidge 5 W (AZ), 11 km from Storey, logged no soil moisture (2010-14 files all -99).
- NRCS SCAN/CSCAN (AWDB): Tule River (CSCAN, 39 km from Rexford) stands on Auberry-Rock outcrop in the foothills (Rexford:
  Centerville clay in the valley); Knox City 73 km from ANSON; every other station over 70 km.
- TexMesonet (TWDB): stations 17-46 km from Ellis (City of Alvarado, Heiden clay as Ellis's), Waco, Roadrunner and
  ANSON record 5/10 cm moisture, but its open API gives only the last ~2 weeks; the history is served only through
  Synoptic with the agency's own token, which we did not use.
- West Texas Mesonet: latest values only; history by request. Oklahoma Mesonet: none within 80 km of a draw.
- Georgia AEMN: hourly history not offered; daily history (content=HI) has no soil moisture; content=YG gives the daily
  12 in moisture of the last year only (used).
- CoAgMet (CO): Avondale 6 km and Fowler 31 km from Thunder Wolf are irrigated sites (Fowler a golf course, 4 in
  2015-21); Pueblo West (dry, 37 km) has no soil moisture.
- AZMET, CIMIS (CA): no soil moisture. Copper Mountain (NV), San Pablo (CA), Texas Solar Nova 2, Hopkins: nothing within
  50 km.

## Assumptions (ours)

- Station soils: SSURGO's major component's top horizon (soil.py's rule for the Unified class) or SLGA 0-5 cm with the
  AU rule, at the station's point. Riesel's Lott silty clay is CH/CL; the rule takes CL (CH would put its limit at 0.413).
- AWDB hourly values are in local standard time (UTC-6); OzNet logger times are taken as AEST (UTC+10), each hour the
  mean of its 20-minute values (at least two); AEMN days are local days.
- A share stands when the threshold matching the station lies in the chain's own band (+-CHAIN_ERR 0.026, the published
  low-high range); a station on another soil tests the chain at its own soil, not the draw.
