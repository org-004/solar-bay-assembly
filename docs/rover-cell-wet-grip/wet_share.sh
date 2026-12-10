#!/bin/sh
# Task 471, R1: fetches ten years of hourly ERA5 at the reference site (Open-Meteo archive, no key, 4.7 MB,
# ~10 s) and checks wet_share.md against it (wet_share.py --check; ~35 s). The raw data are not committed.
# Usage: docs/rover-cell-wet-grip/wet_share.sh [DATA_DIR] [--write]   (a file already in DATA_DIR is reused)
set -eu
here=$(cd "$(dirname "$0")" && pwd)
data=${1:-$(mktemp -d)}
mode=${2:---check}
mkdir -p "$data"
[ -s "$data/era5_wet.json" ] || curl -fsS --retry 3 -o "$data/era5_wet.json" "$(python3 -I "$here/wet_share.py" --url)"
python3 -I "$here/wet_share.py" "$data/era5_wet.json" "$mode"
