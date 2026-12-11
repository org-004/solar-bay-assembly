#!/bin/bash
# site_film.sh      (task 334) the site filling with bays, from a fresh record of the site model:
#
#   tools/video/site_film.sh
#
# 1. python3 site/site_run.py --record: a fresh record of the reference case at the commit
#    checked out (HEAD; the model and its inputs must be committed, or it is refused), and one of
#    the case of the site model's table where the cell is the limit (fleet 15 at 2 m/s);
# 2. site/site_check.py on the reference record;
# 3. python3 site/site_film.py: from the reference record, docs/site/site.gif (the whole build
#    from above, 720 px, the README's), docs/site/site_close.gif (a few rows over 2 h),
#    docs/site/site_frames.png (start, a quarter, half, the end) and docs/site/site.json; from the
#    other, its figure only (no film of it: the owner, 2026-12-09), carried in site.json;
# 4. the sizes against their limit (GIFs 4,000,000 bytes); 5. only with OWNER_WORDS (the owner's
#    words approving it; C18, task 495): tools/video/landing_films.sh site, the landing page's film
#    of the same record in its own palette (docs/landing/site.mp4, 720 lines), with the words written
#    into docs/landing/approved.json. Without them nothing under docs/landing/ is written: the
#    page's film changes only on the owner's word, and the publish job never passes them; 6. the README's site section is written from site.json by the publish job after the branch lands (task 450). No 1080p film is
#    kept (the owner, 2026-12-09).
#
# About 4 min (the two records 45 s each, the films 1 min). V is the directory for the records
# and raw frames (default $HOME/video; never a memory-backed /tmp). Needs ffmpeg and DejaVu fonts.
set -e
cd "$(dirname "$0")/../.."
V=${V:-$HOME/video}; mkdir -p "$V"
inputs="site interfaces/rover_envelope.json rover_cell/versions.json rover_cell/scores field_placement/records"
# shellcheck disable=SC2086
# The publish job (tools/publish/films.py run, FILMS_IN_PUBLISH=1) records after its earlier generators rewrote
# derived inputs such as rover_cell/versions.json, which it commits with the films; the record says "+changes".
if [ -z "${FILMS_IN_PUBLISH:-}" ] && [ -n "$(git status --porcelain --untracked-files=no -- $inputs)" ]; then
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
python3 -B site/site_film.py "$best" --json "$V/site_best.json" --raw "$V"
python3 -B site/site_film.py "$ref" --gif docs/site/site.gif \
  --close docs/site/site_close.gif --stills docs/site/site_frames.png --json docs/site/site.json \
  --best "$V/site_best.json" --raw "$V"
python3 -I - docs/site/site.json <<'PY'
import json, sys
r = json.load(open(sys.argv[1]))
f = r["films"]
bad = [k for k, cap in (("gif", 4000000), ("close", 4000000)) if f[k]["bytes"] > cap]
if bad:
    sys.exit("site_film: over its limits: %s" % ", ".join(bad))
PY
stat -c "%n %s" docs/site/*
if [ -n "$(printf '%s' "${OWNER_WORDS:-}" | tr -d '[:space:]')" ] && [ -z "${FILMS_IN_PUBLISH:-}" ]; then
  SITE_RECORD="$ref" V="$V" tools/video/landing_films.sh site
else
  echo "site_film: the README's films only; the landing page's film changes only on the owner's word (C18):" \
    "OWNER_WORDS=\"...\" tools/video/site_film.sh records it too"
fi
