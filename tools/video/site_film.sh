#!/bin/bash
# site_film.sh      (task 334) the site filling with bays, from a fresh record of the site model:
#
#   tools/video/site_film.sh
#
# 1. python3 site/site_run.py --record: a fresh record of the reference case at the commit
#    checked out (HEAD; the model and its inputs must be committed, or it is refused), and one of
#    the case of the site model's table where the cell is the limit (fleet 15 at 2 m/s);
# 2. site/site_check.py on the reference record;
# 3. python3 site/site_film.py: from the reference record, docs/site/site.mp4 (1920x1080, 36 s),
#    docs/site/site.gif (720 px, the README's), docs/site/site_close.gif (a few rows over 2 h),
#    docs/site/site_frames.png (start, a quarter, half, the end) and docs/site/site.json; from the
#    other, docs/site/site_best.gif and docs/site/site_best.json;
# 4. the sizes against their limits (GIFs 4,000,000 bytes, the MP4 12,000,000), the MP4 against
#    1920x1080 and 20-40 s; 5. tools/video/landing_films.sh site: the landing page's film of the
#    same record in its own palette (docs/landing/site.mp4); 6. tools/evolution/pages.py write
#    (the README's site section).
#
# About 4 min (the two records 45 s each, the films 1 min). V is the directory for the records
# and raw frames (default $HOME/video; never a memory-backed /tmp). Needs ffmpeg and DejaVu fonts.
set -e
cd "$(dirname "$0")/../.."
V=${V:-$HOME/video}; mkdir -p "$V"
inputs="site interfaces/rover_envelope.json rover_cell/versions.json rover_cell/scores field_placement/records"
# shellcheck disable=SC2086
if [ -n "$(git status --porcelain --untracked-files=no -- $inputs)" ]; then
  echo "site_film: the site model or its inputs have uncommitted changes; commit them first" >&2
  exit 1
fi
ref=$V/site_reference.jsonl.gz
best=$V/site_best.jsonl.gz
python3 -B site/site_run.py --record "$ref" > "$V/site_reference.txt"
grep -E "^(modules placed a day|days to build)" "$V/site_reference.txt"
python3 -B site/site_run.py --record "$best" --fleet 15 --speed 2.0 > "$V/site_best.txt"
grep -E "^(case|modules placed a day)" "$V/site_best.txt"
python3 -B site/site_check.py "$ref"
mkdir -p docs/site
python3 -B site/site_film.py "$best" --gif docs/site/site_best.gif --json "$V/site_best.json" --raw "$V"
python3 -B site/site_film.py "$ref" --mp4 docs/site/site.mp4 --gif docs/site/site.gif \
  --close docs/site/site_close.gif --stills docs/site/site_frames.png --json docs/site/site.json \
  --best "$V/site_best.json" --raw "$V"
python3 -I - docs/site/site.json <<'PY'
import json, os, sys
r = json.load(open(sys.argv[1]))
f = r["films"]
bad = [k for k, cap in (("gif", 4000000), ("close", 4000000), ("mp4", 12000000)) if f[k]["bytes"] > cap]
if os.path.getsize(r["best"]["gif"]) > 4000000:
    bad.append(r["best"]["gif"])
m = f["mp4"]
if (m["width"], m["height"]) != (1920, 1080) or not 20.0 <= m["seconds"] <= 40.0:
    bad.append("mp4 %dx%d %.1f s" % (m["width"], m["height"], m["seconds"]))
if bad:
    sys.exit("site_film: over its limits: %s" % ", ".join(bad))
PY
stat -c "%n %s" docs/site/*
SITE_RECORD="$ref" V="$V" tools/video/landing_films.sh site
python3 -B tools/evolution/pages.py write
