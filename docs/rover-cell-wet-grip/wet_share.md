# Wet glass at the take, the reference site (task 471, R1)

Written by `python3 -I docs/rover-cell-wet-grip/wet_share.py ERA5_JSON --write` (`wet_share.sh` fetches
the data and checks). ERA5 at -35.06, 147.42 (Open-Meteo archive), 2015-2024, 07-18 local every day, hours the
cell stops for weather left out. Rules in the script's header.

| | hours | share of takes |
|---|---|---|
| hours worked | 34497 | |
| W1 drizzle (0.1-1 mm in the hour) | 3059 | 8.87 % |
| W2 sweat (stack below the air's dew point) | 1173 | 3.40 % |
| **wet, no roof (W1 or W2)** | 4187 | **12.14 %** |
| **wet, roof over the pallets (W2)** | 1173 | **3.40 %** |
| W0 dew on open vertical glass (not a take's case) | 1576 | 4.57 % |

Sensitivity (share of takes wet, no roof / roof):

| case | no roof | roof |
|---|---|---|
| stack lag tau x 0.5 | 10.57 % | 1.75 % |
| stack lag tau x 2 | 14.54 % | 5.94 % |
| sweat only 0.5 K below the dew point | 10.99 % | 2.14 % |

By month (no roof / roof):

| month | hours | wet | sweat |
|---|---|---|---|
| Jan | 2619 | 9.0 % | 0.0 % |
| Feb | 2608 | 4.3 % | 0.0 % |
| Mar | 2917 | 6.2 % | 0.3 % |
| Apr | 3036 | 9.1 % | 1.3 % |
| May | 3056 | 11.7 % | 4.7 % |
| Jun | 3070 | 21.5 % | 10.0 % |
| Jul | 3121 | 22.0 % | 9.5 % |
| Aug | 3025 | 20.2 % | 7.8 % |
| Sep | 2833 | 11.3 % | 3.2 % |
| Oct | 2897 | 11.1 % | 1.4 % |
| Nov | 2614 | 10.7 % | 0.3 % |
| Dec | 2701 | 5.4 % | 0.0 % |
