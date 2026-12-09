# Weather at Benban plot 16-2 (Aswan PV): the hours each working window loses

Written by `site/weather/era5_site.sh sites/benban_16_2.json` (do not edit) from ERA5 hourly at 24.43 N, 32.73 E (the Open-Meteo archive, 2015-2024, 87672 hours; local time Africa/Cairo), at the reference site's proposed limits: a gust over 12 m/s, rain over 1 mm/h, over 35 degC, thunder (ERA5 weather code 95-99) in the hour or the hour before. Dust is not counted: no station here. The working windows are read from the site file (`operations.hours_a_day.windows`); table B3's hours worked a day are the site file's, held to it by `//site:sites_test`.

## B1 weather by month, all 24 h (share of hours, %)

| Month | gust>12 | rain>1 | thunder (95-99) | >35 degC | >40 degC | mean max degC |
|---|---|---|---|---|---|---|
| Jan | 0.4 | 0.00 | 0.00 | 0.0 | 0.0 | 22.4 |
| Feb | 1.3 | 0.00 | 0.00 | 0.0 | 0.0 | 25.0 |
| Mar | 3.5 | 0.00 | 0.00 | 2.1 | 0.1 | 29.6 |
| Apr | 2.2 | 0.00 | 0.00 | 12.8 | 1.6 | 34.5 |
| May | 1.6 | 0.00 | 0.00 | 31.9 | 9.4 | 38.8 |
| Jun | 2.5 | 0.00 | 0.00 | 47.3 | 17.5 | 41.2 |
| Jul | 1.2 | 0.00 | 0.00 | 49.6 | 16.0 | 40.9 |
| Aug | 1.7 | 0.00 | 0.00 | 52.0 | 19.0 | 41.4 |
| Sep | 0.6 | 0.00 | 0.00 | 38.1 | 8.8 | 39.7 |
| Oct | 0.2 | 0.00 | 0.00 | 15.4 | 1.1 | 35.8 |
| Nov | 0.1 | 0.00 | 0.00 | 0.4 | 0.0 | 29.4 |
| Dec | 0.2 | 0.00 | 0.00 | 0.0 | 0.0 | 24.5 |
| Year | 1.3 | 0.00 | 0.00 | 20.9 | 6.2 | 33.6 |

## B2 working hours lost a day by month, each window (all causes)

| Month | daylight | night | 06-02 |
|---|---|---|---|
| Jan | 0.11 | 0.08 | 0.11 |
| Feb | 0.31 | 0.21 | 0.32 |
| Mar | 1.20 | 0.81 | 1.30 |
| Apr | 3.28 | 1.73 | 3.51 |
| May | 6.58 | 4.54 | 7.84 |
| Jun | 8.93 | 7.49 | 11.47 |
| Jul | 9.19 | 7.94 | 11.94 |
| Aug | 9.26 | 8.52 | 12.50 |
| Sep | 7.71 | 5.36 | 9.18 |
| Oct | 3.55 | 1.83 | 3.75 |
| Nov | 0.10 | 0.05 | 0.10 |
| Dec | 0.04 | 0.04 | 0.04 |
| Year | 4.21 | 3.23 | 5.20 |

## B3 working windows (2015-2024; every day, no public holiday off)

| Window | case | hours a week | window hours a calendar day | lost a day: heat / gust / rain / thunder | lost to the weather | hours worked a day |
|---|---|---|---|---|---|---|
| daylight | daylight: 07:00-18:00 every day (the reference's window) | 77 | 11.000 | 4.05 / 0.16 / 0.00 / 0.00 | 38.26 % | **6.79** |
| night | night: 18:00-14:00 every day (20 h; lawful here by noise level, B3; ours) | 140 | 20.000 | 3.09 / 0.14 / 0.00 / 0.00 | 16.16 % | **16.77** |
| 06-02 | 06:00-02:00 every day (20 h; the reference's old night-work window, ours) | 140 | 20.000 | 5.02 / 0.18 / 0.00 / 0.00 | 25.98 % | **14.80** |

## B4 post-rain days too wet to drive (task 408; ERA5 daily rain; the reference's rules)

Days a year with at least 10 mm: 0.0; at least 20 mm: 0.0; rain a year 1 mm.

| Window | rule | lost to mud, share of the hours worked | hours worked a day after mud |
|---|---|---|---|
| daylight | low: at least 20 mm, the next 1 day | **0.00 %** | 6.79 |
| daylight | mid: at least 10 mm, the next 1 day | **0.00 %** | 6.79 |
| daylight | high: at least 10 mm, the next 2 days | **0.00 %** | 6.79 |
| night | low: at least 20 mm, the next 1 day | **0.00 %** | 16.77 |
| night | mid: at least 10 mm, the next 1 day | **0.00 %** | 16.77 |
| night | high: at least 10 mm, the next 2 days | **0.00 %** | 16.77 |
| 06-02 | low: at least 20 mm, the next 1 day | **0.00 %** | 14.80 |
| 06-02 | mid: at least 10 mm, the next 1 day | **0.00 %** | 14.80 |
| 06-02 | high: at least 10 mm, the next 2 days | **0.00 %** | 14.80 |
