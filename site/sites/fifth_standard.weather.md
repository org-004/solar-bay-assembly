# Weather at Fifth Standard Solar: the hours each working window loses

Written by `site/weather/era5_site.sh sites/fifth_standard.json` (do not edit) from ERA5 hourly at 36.158 N, -120.116 E (the Open-Meteo archive, 2015-2024, 87672 hours; local time America/Los_Angeles), at the reference site's proposed limits: a gust over 12 m/s, rain over 1 mm/h, over 35 degC, thunder (ERA5 weather code 95-99) in the hour or the hour before. Dust is not counted: no station here. The working windows are read from the site file (`operations.hours_a_day.windows`); table B3's hours worked a day are the site file's, held to it by `//site:sites_test`.

## B1 weather by month, all 24 h (share of hours, %)

| Month | gust>12 | rain>1 | thunder (95-99) | >35 degC | >40 degC | mean max degC |
|---|---|---|---|---|---|---|
| Jan | 1.0 | 2.43 | 0.00 | 0.0 | 0.0 | 16.4 |
| Feb | 2.3 | 1.74 | 0.00 | 0.0 | 0.0 | 19.0 |
| Mar | 2.5 | 1.49 | 0.00 | 0.0 | 0.0 | 21.6 |
| Apr | 3.2 | 0.44 | 0.00 | 0.4 | 0.0 | 26.4 |
| May | 1.5 | 0.36 | 0.00 | 3.1 | 0.2 | 30.2 |
| Jun | 1.1 | 0.00 | 0.00 | 16.7 | 3.0 | 35.8 |
| Jul | 0.2 | 0.00 | 0.00 | 27.6 | 5.9 | 38.9 |
| Aug | 0.0 | 0.05 | 0.00 | 21.1 | 2.8 | 37.5 |
| Sep | 0.1 | 0.10 | 0.00 | 9.2 | 1.3 | 34.0 |
| Oct | 1.0 | 0.22 | 0.00 | 0.9 | 0.0 | 28.2 |
| Nov | 0.6 | 0.76 | 0.00 | 0.0 | 0.0 | 20.7 |
| Dec | 0.6 | 1.76 | 0.00 | 0.0 | 0.0 | 16.0 |
| Year | 1.2 | 0.78 | 0.00 | 6.6 | 1.1 | 27.1 |

## B2 working hours lost a day by month, each window (all causes)

| Month | permit | reference-hours |
|---|---|---|
| Jan | 0.36 | 0.38 |
| Feb | 0.46 | 0.47 |
| Mar | 0.62 | 0.61 |
| Apr | 0.86 | 0.82 |
| May | 0.95 | 0.89 |
| Jun | 3.78 | 3.53 |
| Jul | 5.83 | 5.39 |
| Aug | 4.65 | 4.47 |
| Sep | 1.86 | 1.90 |
| Oct | 0.33 | 0.33 |
| Nov | 0.19 | 0.19 |
| Dec | 0.26 | 0.27 |
| Year | 1.69 | 1.61 |

## B3 working windows (2015-2024; US federal holidays off where a window says so (125 dates); only while the sun is up where a window says so)

| Window | case | hours a week | window hours a calendar day | lost a day: heat / gust / rain / thunder | lost to the weather | hours worked a day |
|---|---|---|---|---|---|---|
| permit | permit by daylight: Mon-Fri 06:00-21:00, Sat-Sun 07:00-17:00 while the sun is up, federal holidays off (U3, U5) | 95 | 11.150 | 1.41 / 0.20 / 0.07 / 0.00 | 15.13 % | **9.46** |
| reference-hours | the reference's hours: 07:00-18:00 every day, federal holidays off (a comparison; Sat-Sun 17-18 is outside the permit) | 77 | 10.687 | 1.34 / 0.20 / 0.07 / 0.00 | 15.09 % | **9.07** |

## B4 post-rain days too wet to drive (task 408; ERA5 daily rain; the reference's rules)

Days a year with at least 10 mm: 6.1; at least 20 mm: 1.4; rain a year 229 mm.

| Window | rule | lost to mud, share of the hours worked | hours worked a day after mud |
|---|---|---|---|
| permit | low: at least 20 mm, the next 1 day | **0.34 %** | 9.43 |
| permit | mid: at least 10 mm, the next 1 day | **1.60 %** | 9.31 |
| permit | high: at least 10 mm, the next 2 days | **3.12 %** | 9.17 |
| reference-hours | low: at least 20 mm, the next 1 day | **0.38 %** | 9.04 |
| reference-hours | mid: at least 10 mm, the next 1 day | **1.77 %** | 8.91 |
| reference-hours | high: at least 10 mm, the next 2 days | **3.43 %** | 8.76 |

## B5 hours too wet to drive (task 472, the reference's method: ERA5-Land hourly 0-7 cm soil moisture over the threshold; the proposed limits; 2015-2024)

The chain (task 469's, at this site's topsoil): the laden rover's VCI50 75.7 psi; NRCS SSURGO map unit 467055 (474): Westhaven loam, 0 to 2 percent slopes, Westhaven, 85 % of the map unit (major), horizon Ap 0-18 cm, USCS CL: remoulded cone index exp(15.506 - 3.530 ln MC) psi (CRREL SR04-1) meets it at 23.7 % by weight; x bulk density 1.50 g/cm3 = 0.356 m3/m3, between its wilting point 0.205 and field capacity 0.432 (saturation 0.434); onto ERA5-Land's medium texture (0.151 / 0.347 / 0.439; ERA5-Land's wettest hour here 0.439) by relative wetness: **0.281 m3/m3** (low loss 0.307, high loss 0.255: the chain's +/-0.026). Window hours' soil moisture: mean 0.175 m3/m3.

| Window | threshold | days a year with a mud hour in the window | wet window hours already stopped by the weather | lost to mud, share of the window | lost to mud, share of the hours worked | hours worked a day before mud (B3) | hours worked a day after mud |
|---|---|---|---|---|---|---|---|
| permit | low: soil moisture over 0.307 m3/m3 | 36.3 | 8.3 % | 7.85 % | **9.25 %** | 9.46 | 8.58 |
| permit | mid: soil moisture over 0.281 m3/m3 | 49.6 | 6.5 % | 11.22 % | **13.22 %** | 9.46 | 8.21 |
| permit | high: soil moisture over 0.255 m3/m3 | 63.8 | 6.0 % | 14.61 % | **17.22 %** | 9.46 | 7.83 |
| reference-hours | low: soil moisture over 0.307 m3/m3 | 36.4 | 8.1 % | 8.67 % | **10.21 %** | 9.07 | 8.14 |
| reference-hours | mid: soil moisture over 0.281 m3/m3 | 49.9 | 6.4 % | 12.36 % | **14.56 %** | 9.07 | 7.75 |
| reference-hours | high: soil moisture over 0.255 m3/m3 | 63.6 | 5.8 % | 16.07 % | **18.92 %** | 9.07 | 7.35 |
