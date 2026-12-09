# Weather at the reference site: the tables of task 356's study

Written by `site/weather/weather.sh` from the fetched records (do not edit). The working windows are read from `site/reference_site.json` (`operations.hours_a_day.windows`); tables A2 and A3 are at the reference window. The site model's hours a day are table A4's reference row (`hours_a_day`, held to it by `//site:weather_test`).

## A1 weather by month, all 24 h (station 94910 Wagga Wagga AMO + ERA5 cell -35.00, 147.50; 2015-2024 local time)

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

## A2 working hours lost a day (of 11, the reference window: 07:00-18:00 every day except the 11 NSW public holidays (Goulburn River's approvals, S20))

| Month | gust>8 only | gust>10 only | gust>12 only | gust>15 only | gust>20 only | rain>0.2 only | rain>1 only | TS(+1 h)/dust only | >35 °C only | >40 °C only | **stricter** | **proposed** | **looser** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jan | 6.14 | 3.39 | 1.32 | 0.21 | 0.01 | 0.78 | 0.36 | 0.26 | 1.19 | 0.26 | **4.67** | **2.66** | **0.63** |
| Feb | 6.06 | 3.33 | 1.31 | 0.27 | 0.02 | 0.36 | 0.14 | 0.15 | 0.45 | 0.06 | **3.82** | **1.84** | **0.40** |
| Mar | 5.49 | 2.99 | 1.30 | 0.30 | 0.01 | 0.68 | 0.27 | 0.14 | 0.15 | 0.00 | **3.51** | **1.69** | **0.38** |
| Apr | 3.86 | 1.79 | 0.67 | 0.17 | 0.01 | 0.74 | 0.23 | 0.06 | 0.00 | 0.00 | **2.33** | **0.90** | **0.21** |
| May | 3.67 | 1.97 | 1.01 | 0.24 | 0.02 | 0.68 | 0.24 | 0.05 | 0.00 | 0.00 | **2.29** | **1.16** | **0.27** |
| Jun | 2.94 | 1.37 | 0.59 | 0.09 | 0.00 | 0.99 | 0.26 | 0.00 | 0.00 | 0.00 | **2.01** | **0.79** | **0.09** |
| Jul | 3.44 | 1.75 | 0.83 | 0.28 | 0.03 | 0.97 | 0.12 | 0.01 | 0.00 | 0.00 | **2.42** | **0.93** | **0.29** |
| Aug | 4.01 | 2.21 | 1.15 | 0.42 | 0.01 | 0.98 | 0.21 | 0.02 | 0.00 | 0.00 | **2.67** | **1.25** | **0.42** |
| Sep | 4.95 | 2.88 | 1.39 | 0.33 | 0.01 | 0.76 | 0.26 | 0.02 | 0.00 | 0.00 | **3.30** | **1.59** | **0.34** |
| Oct | 5.62 | 3.26 | 1.56 | 0.40 | 0.04 | 0.81 | 0.22 | 0.07 | 0.00 | 0.00 | **3.72** | **1.74** | **0.43** |
| Nov | 6.40 | 3.82 | 1.90 | 0.61 | 0.07 | 1.03 | 0.42 | 0.25 | 0.14 | 0.00 | **4.57** | **2.44** | **0.72** |
| Dec | 6.17 | 3.76 | 1.73 | 0.45 | 0.02 | 0.42 | 0.14 | 0.11 | 0.56 | 0.07 | **4.27** | **2.27** | **0.58** |
| Year | 4.89 | 2.71 | 1.23 | 0.32 | 0.02 | 0.77 | 0.24 | 0.10 | 0.20 | 0.03 | **3.30** | **1.61** | **0.40** |

Sensitivity: proposed + rovers stopped while >= 10 mm fell in the past 24 h (wet ground): 1.99 h lost a day over the year.
Sensitivity: proposed with ERA5 gusts only (no METAR gusts): 1.53 h a day before the thunder/dust increment.

## A3 start month (proposed limits; 1st of the month, 2015-2023 starts)

| Start | calendar days to work 1,090 h (mean of years) | min | max |
|---|---|---|---|
| Jan | 126.4 | 118 | 135 |
| Feb | 119.6 | 112 | 122 |
| Mar | 118.1 | 115 | 122 |
| Apr | 115.1 | 109 | 119 |
| May | 111.2 | 105 | 118 |
| Jun | 112.2 | 107 | 118 |
| Jul | 115.0 | 107 | 121 |
| Aug | 120.0 | 111 | 132 |
| Sep | 126.2 | 115 | 143 |
| Oct | 131.8 | 122 | 148 |
| Nov | 129.7 | 119 | 144 |
| Dec | 128.7 | 117 | 140 |

Without weather: 99.1 working days.

## A4 working windows (proposed limits; 2015-2024; public holidays the 11 of NSW)

| Window | case | hours a week | public holidays off | window hours a calendar day | lost to the weather | hours worked a day |
|---|---|---|---|---|---|---|
| reference | 07:00-18:00 every day except the 11 NSW public holidays (Goulburn River's approvals, S20) | 77 | yes | 10.669 | 14.60 % | **9.11** |
| consent | the consent as written: Mon-Fri 07:00-18:00, Sat 08:00-13:00, no Sundays or public holidays (Bomen SSD 8835 Sch 3 C10, S19) | 60 | yes | 8.319 | 14.32 % | **7.13** |
| night | if night work were approved: 06:00-02:00 every day, 20 h (ours, tasks 333-371; no NSW solar precedent) | 140 | no | 20.000 | 11.46 % | **17.71** |

## A5 post-rain days too wet to drive (task 408; ERA5 daily rain, the sum of its hours; proposed limits; 2015-2024)

Days a year with at least 10 mm: 20.2; at least 20 mm: 5.8; rain a year 635 mm.

| Window | rule | mud days a year in the window | their window hours already stopped by the weather | lost to mud, share of the window | lost to mud, share of the hours worked | hours worked a day after mud |
|---|---|---|---|---|---|---|
| reference | low: at least 20 mm, the next 1 day | 5.7 | 27.8 % | 1.16 % | **1.36 %** | 8.99 |
| reference | mid: at least 10 mm, the next 1 day | 20.0 | 25.1 % | 4.23 % | **4.95 %** | 8.66 |
| reference | high: at least 10 mm, the next 2 days | 35.9 | 20.3 % | 8.08 % | **9.46 %** | 8.25 |
| consent | low: at least 20 mm, the next 1 day | 5.2 | 30.7 % | 1.17 % | **1.36 %** | 7.03 |
| consent | mid: at least 10 mm, the next 1 day | 17.1 | 24.6 % | 4.06 % | **4.74 %** | 6.79 |
| consent | high: at least 10 mm, the next 2 days | 29.9 | 20.6 % | 7.56 % | **8.82 %** | 6.50 |
| night | low: at least 20 mm, the next 1 day | 5.8 | 19.4 % | 1.28 % | **1.45 %** | 17.45 |
| night | mid: at least 10 mm, the next 1 day | 20.2 | 17.9 % | 4.54 % | **5.13 %** | 16.80 |
| night | high: at least 10 mm, the next 2 days | 36.2 | 15.1 % | 8.42 % | **9.50 %** | 16.03 |
