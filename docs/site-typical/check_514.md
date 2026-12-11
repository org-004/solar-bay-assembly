# Correcting Australia's wet-ground figures where the ground shows them wrong (task 514)

**Darlington Point corrected: 50.96 % → 29.38 % of hours worked (25.70-33.66), 674 → 964 modules a day.** In
511's check, OzNet Y2 (4 km) and Y4 (9 km) put 20 % and 1 % of hours over the plant's limit. Both figures come from
probes that, for most of the record, do not read the topsoil's wet hours. Y4 never reads above 0.219 m3/m3 in 5.8
years, below its soil's field capacity by volume (0.290). In the same months ERA5-Land at the plant reaches 0.43, and
in 2015-16 Y2, 9 km away on the same soil, reaches 0.44. Y2 reads up to 0.44 from 2015 to February 2020. From March
2020 to the end of its record (August 2023) it never passes 0.203, through 20 months in which ERA5-Land passes 0.29
(2022 included, a flood year). Over the 2.5 years in which Y2's probe reads the wet range, Y2 puts **34.2 %** of the
07-18 hours over the plant's limit (0.213), where ERA5-Land through 492's chain puts 50.8 %. The ERA5-Land threshold
that matches the station is **0.259** (0.249-0.268 for the probe's ±0.02), outside the chain's band (0.183-0.235).
Over 2015-24, era5_site.py at that threshold gives 29.38 %. 511's suggestion (a share near 20 % from Y2's whole
record) counted the capped years. The correction is smaller than 511 suggested.

**Australia: P25 / median / P75 modules a day 1,073 / 1,262 / 1,349 → 1,102 / 1,262 / 1,349** (mud 1.1 / 4.8 /
20.9 → 1.1 / 4.8 / 18.3 %), by `python3 site/site_regions.py` at this tree (cell v62). Darlington Point (964) is no
longer the lowest Australian draw: Numurkah (906, 34.5 %, not checkable) is now. Darlington Point still moves the P25
by +139 when left out (was +168), the largest one-draw move in the row. No other figure moves, and every US row is
unchanged.

Command (ERA5 and ERA5-Land into DATA_DIR, not committed):

    python3 -I docs/site-typical/insitu_514.py [DATA_DIR]        the comparison and the corrected share; writes
                                                                  results.json 'insitu' and insitu/insitu_514.json
    python3 -I docs/site-typical/insitu_514.py --fetch-stations   OzNet M5's record again (python3-xlrd)

`site/site_regions.py` reads `results.json` 'insitu' and takes a draw's corrected share from there (chain "492,
threshold matched to in-situ moisture (514)"). The publish job rewrites `docs/site-regions/regions.md`.

## The rule (ours)

1. **The probe must read the wet range.** A station's record counts from its start to the end of the last month in
   which it reads above its own soil's field capacity by volume (SLGA's drained upper limit at the point). After that
   month the probe is taken as capped. A station that never reads above it is not used. The months after the cut in
   which ERA5-Land passes the same value are printed as the evidence.
2. **Match the threshold.** On the counted hours (07-18 local, both values, every counted station of the draw
   pooled), take the station's share above the plant's own limit moisture, unmapped. The ERA5-Land 0-7 cm threshold
   with the same share is the matched threshold. The limit ±0.02 (a probe's accuracy) gives its high and low.
3. **Stand or correct.** The share stands when the matched threshold lies in the chain's own band (492's threshold
   ±0.026, the published low-high). Otherwise the matched threshold replaces 492's for that draw only, and
   era5_site.py (unchanged) is run again over the ten years at the draw's committed site file. The script also reruns
   492's chain there and stops unless it gives the committed share (50.96 % again).

Which station: Y2 alone. Y4 fails step 1 for its whole record (it is excluded by the rule, not chosen), and Y2's
capped months after February 2020 are cut. The two stations do not disagree once the capped readings are out,
because nothing of Y4 is left to disagree with.

## R1, R4: stations and draws

| station (soil at its point) | draw | km | depth | months logged | field capacity by volume | last month over it (max) | after it: station max / ERA5-Land max (months ERA5-Land over it) | hours 07-18 compared: all / counted | counted period (years) | bias ERA5-Land − station: all / counted | station over the plant's limit: all / counted | matched threshold: all / counted |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| OzNet Y2 Yanco (SLGA 27/15/58 → SCL, SC) | Darlington Point | 4 | 0-5 cm | 60 (2015-02 to 2023-08) | 0.290 | 2020-02 (0.443) | 0.203 / 0.430 (20) | 17,031 / 10,053 | 2015-03-01 to 2020-02-12 (2.51) | +0.056 / +0.032 | 20.2 % / 34.2 % | 0.303 / 0.259 |
| OzNet Y4 Yanco (SLGA 26/14/60 → SCL, SC) | Darlington Point | 9 | 0-5 cm | 67 (2015-02 to 2020-12) | 0.290 | never (0.219) | 0.219 / 0.430 (41) | 20,976 / 0 | - | +0.056 / - | 1.1 % / - | 0.391 / - |
| OzNet M5 Balranald (SLGA 23/13/65 → SCL, SC) | Sunraysia | 17 | 0-8 cm | 113 (2001-09 to 2014-05) | 0.250 | never (0.205) | 0.205 / 0.439 (80) | 36,033 / 0 | - | +0.100 / - | 0.0 % / - | 0.439 / - |

| draw | plant's limit | 492's threshold (band) | station over the limit (−0.02 / +0.02) | ERA5-Land over 492's threshold, same hours | matched threshold (high / low) | matched by year | verdict | ten-year mud % of hours worked | modules a day |
|---|---|---|---|---|---|---|---|---|---|
| Darlington Point (SCL, SC; medium-fine) | 0.213 | 0.209 (0.183-0.235) | 34.2 % (37.3 / 31.8) | 50.8 % | 0.259 (0.249 / 0.268) | 2015 0.234, 2016 0.243, 2019 0.278, 2020 (Jan-Feb) 0.329 | corrected | 50.96 → **29.38** (25.70-33.66) | 674.0 → **963.9** |
| Sunraysia (SCL, SC; medium) | 0.232 | 0.318 (0.292-0.344) | - | - | - | - | untested: M5 never reads the wet range | 5.88 (unchanged) | 1,279.9 |

M5 is like-soil (SLGA at its point 23/13/65 against the plant's 23/12/65) and 17 km away. Its 0-8 cm probe never
passes 0.205 in 13 years (2010 included), below the soil's field capacity (0.250) and the plant's limit (0.232). On
its raw record it would put 0.0 % of hours over the limit. By step 1 it is not used, and Sunraysia's 5.88 % stands
as the chain gives it, unchecked.

The year-to-year spread at Y2 (matched 0.234-0.278 over the three whole years) is wider than the probe's ±0.02. The
counted years are two wet ones (2015-16) and a dry one (2019). The low-high range (25.7-33.7 %) is the probe's
accuracy only. One year alone would put the share between about 38 % (2015's 0.234) and 23 % (2019's 0.278).

## R4: the other Australian draws with a share (in-situ within 50 km, at least a year)

| draw | share (492) | nearest open in-situ records (km) | result |
|---|---|---|---|
| Nevertire, NSW | 3.71 % | CosmOz Baldry 141, OzNet M4 240 | none in reach |
| Sunraysia, NSW | 5.88 % | **OzNet M5 Balranald 17** (same soil; 0-8 cm, 2001-14) | found; the probe never reads the wet range (above): untested |
| Bluegrass, QLD | 1.30 % | CosmOz Brigalow C1/C3/C5 220 | none in reach |
| Rugby Run, QLD | 7.28 % | OzFlux Emerald ~200, CosmOz Weany Creek 289 | none in reach |
| Bungala Two, SA | 0.94 % | CosmOz Kimba 174, Calperum 311 | none in reach |
| Numurkah, VIC | 34.53 % | OzFlux Riggs Creek 56 (pasture, CS616 at 5 cm, 2011-17; TERN THREDDS), Whroo ~70, Rutherglen ~92 | none within 50 km |

Searched: OzNet's every site (`mdbdata/jsonData.json`: Yanco Y1-Y13, Kyeamba, Adelong, Murrumbidgee M1-M7 with the
coordinates on `m1.html`...`m7.html`, Goulburn River), TERN CosmOz (`landscapes-cosmoz-api.tern.org.au/rest/stations`,
34 stations), and OzFlux towers (TERN THREDDS `ecosystem_process/ozflux`; distances marked ~ are from the network's
published site points). Wellington (0 % by its logged clay, 504) has no share to check. Modelled products (SMIPS,
AWRA-L) are not ground data and were not used.

## R5: Thunder Wolf (CO)

**The share is neither confirmed nor corrected: 47.75 % stays.** The station is 60 km away (beyond R4's 50 km) and
on another soil, and R5 corrects only on like-soil evidence. The only dryland in-situ record in reach is USCRN La Junta
17 WSW (Comanche National Grassland). Its soil is Manvel silt loam (SSURGO 94736 MaB, A 0-18 cm: SIL, CL, 22 % clay);
Thunder Wolf's is Heldt silty clay loam (SICL, CL, 35 % clay, wilting point 0.291). `python3 -I
docs/site-typical/insitu_514.py --r5` reads the station's 5 cm probe (NCEI hourly02, 2015-24, 35,879 hours 07-18):
mean 0.193, P90 0.265, max 0.336. It puts 0.1 % of hours over its own soil's limit (0.320; 0.9 / 0.0 % at
−0.02 / +0.02) and 0.0 % over Thunder Wolf's limit (0.328). The chain gives Thunder Wolf 47.75 % at an ERA5-Land
threshold of 0.192. That points the same way as 511's Riesel and ANSON: where a soil's limit lies near its wilting
point (here 0.037 above), mapping it into ERA5-Land's class puts the threshold low and overstates the share. A silt
loam 60 km away cannot set the number for a silty clay loam, so this is reported, not corrected. Two further notes:
- The chain at the station's own soil (ERA5-Land against the station, as 511 did at Riesel) was not run. Open-Meteo's
  daily request limit was spent by R3's rerun of typical.py --corrected, which fetches every farm again.
- By step 1 above, La Junta would not count either: it never passes its soil's field capacity (0.389). A dry
  climate's working probe can fail step 1, so the rule leaves a draw unchanged rather than corrects it wrongly.

## R3: Bomen and the US rows

`python3 -I docs/site-typical/typical.py --corrected` at this tree's parent prints `Bomen check: 37.99 % (committed
38.30)` (−0.31). This task changes neither era5_site.py, typical.py, the reference nor its threshold (0.293). The
US rows of `site_regions.py`'s output are the same as `main`'s, character for character.

## Assumptions (ours)

- A 0-5 cm probe that does not pass its soil's field capacity in a month when ERA5-Land at the plant does is not
  reading the topsoil's wet hours. The cut is at the station's last month above field capacity, not month by month,
  so dry months within the counted period stay in and the share is not biased upward.
- OzNet M5's logger time is taken as AEST (UTC+10), as 511 took Yanco's. Each hour is the mean of its two 30-minute
  values.
- The corrected threshold is matched over 2.5 years (2015-16, 2019-20) and applied to ERA5-Land's 2015-24, as 504
  applied its bias.
