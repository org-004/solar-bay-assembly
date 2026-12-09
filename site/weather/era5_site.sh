#!/bin/sh
# Weather at a second site from ERA5 alone (task 380): the site file's 'weather' block names the grid point,
# the years and the local time zone; this fetches ten years of hourly ERA5 there from the Open-Meteo archive
# (no key) and writes the hours each working window of the site file loses to the reference's limits
# (era5_site.py). The raw data are not committed, as for the reference site's weather (weather.sh); the
# tables are, beside the site file (<site>.weather.md). The reference site's weather is weather.sh's, unchanged.
# Usage: site/weather/era5_site.sh SITE_FILE [DATA_DIR]   e.g. site/weather/era5_site.sh site/sites/benban_16_2.json
# (DATA_DIR default a new temporary directory; a file already there is reused). About 10 s with the download
# (3.6 MB), 3 s without.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
site=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
data=${2:-$(mktemp -d)}
mkdir -p "$data"
url=$(python3 -I "$here/era5_site.py" --url "$site")
[ -s "$data/era5.json" ] || curl -fsS --retry 3 -o "$data/era5.json" "$url"
out=${site%.json}.weather.md
python3 -I "$here/era5_site.py" "$site" "$data/era5.json" "$out"
echo "era5_site.sh: wrote $out (data in $data)"
