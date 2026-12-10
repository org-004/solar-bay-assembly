#!/bin/sh
# Weather at the reference site (task 358; the study is task 356's, docs/site-weather/report.md).
# The one command: fetches ten years (2015-2024) of public hourly records at Wagga Wagga AMO
# (NOAA ISD over HTTPS from S3, ERA5 from the Open-Meteo archive, Meteostat bulk; no key), loads
# them (load.py) and writes site/weather/tables.md (the study's tables A1-A3; A2 gives the hours
# lost a day by month and over the year at the three limit sets) and site/weather/start_month.csv
# (weather.py) and, since task 478, site/weather/day_hours.csv (each day's hours worked, from which
# site/site_start_years.py takes each start year's days); since task 467 also ERA5-Land's hourly 0-7 cm soil moisture (sm.json), from which
# weather.py decides the mud hours (table A5). The raw data are not committed.
# Usage: site/weather/weather.sh [DATA_DIR]   (default a new temporary directory; files already
# in DATA_DIR are reused). About 2 min with the downloads (about 65 MB), 6 s without.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
data=${1:-$(mktemp -d)}
mkdir -p "$data"
cd "$data"
get() { [ -s "$1" ] || curl -fsS --retry 3 -o "$1" "$2"; }
for y in $(seq 2015 2024); do
  get "isd$y.csv" "https://noaa-global-hourly-pds.s3.amazonaws.com/$y/94910099999.csv"
done
get era5.json "https://archive-api.open-meteo.com/v1/archive?latitude=-35.06&longitude=147.42&start_date=2015-01-01&end_date=2024-12-31&hourly=temperature_2m,precipitation,wind_speed_10m,wind_gusts_10m,weather_code&wind_speed_unit=ms&timezone=GMT&models=era5"
# task 467: ERA5-Land hourly soil moisture 0-7 cm at the same point (the mud hours, weather.py table A5; one call, ~10 s)
get sm.json "https://archive-api.open-meteo.com/v1/archive?latitude=-35.06&longitude=147.42&start_date=2014-12-31&end_date=2024-12-31&hourly=soil_moisture_0_to_7cm&timezone=GMT&models=era5_land"
get ms.csv.gz "https://bulk.meteostat.net/v2/hourly/94910.csv.gz"
python3 -I "$here/load.py" . hours.json
python3 -I "$here/weather.py" hours.json "$here" > /dev/null
echo "weather.sh: wrote $here/tables.md, $here/start_month.csv and $here/day_hours.csv (data in $data)"
