# Weather at the reference site: the tables of task 356's study

Written by `site/weather/weather.sh` from the fetched records (do not edit). The site model's hours a day are 20 less table A2's Year at the proposed limits (`site/reference_site.json` `hours_a_day`, held to it by `//site:weather_test`).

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

## A2 working hours lost a day (of 20, 06:00-02:00 local)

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

## A3 start month (proposed limits; 1st of the month, 2015-2023 starts)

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
