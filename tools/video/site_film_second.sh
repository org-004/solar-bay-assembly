#!/bin/bash
# site_film_second.sh   (task 380) a labelled film of a second site's case, from a fresh record of the site model:
#
#   tools/video/site_film_second.sh [SITE_FILE WINDOW OUT_DIR NAME]
#   (default: site/sites/benban_16_2.json night docs/site-benban benban_night)
#
# As site_film.sh does for the reference (whose films it leaves alone): 1. python3 site/site_run.py --site
# SITE_FILE --window WINDOW --record, a fresh record at the commit checked out (HEAD; the model, its inputs
# and the site file must be committed, or it is refused); 2. site/site_check.py on it; 3. python3
# site/site_film.py: OUT_DIR/NAME.gif (the whole build from above, 720 px, the READMEs'),
# OUT_DIR/NAME_frames.png (start, a quarter, half, the end) and OUT_DIR/NAME.json; then site/site_windows.py
# --json OUT_DIR/<NAME up to its last _>_cases.json (every window of the site file, day against night). Every frame carries the
# site file's label (its 'label': "Simulated: ...") beside the site, the window's clock and its averaged stop
# (the file's stop_label); 4. the sizes against site_film.sh's limits. It is a second case at another site,
# never the reference figure. About 3 min. V: the directory for the record and raw frames (default
# $HOME/video). CASES=0 skips site_windows.py (the publish job's way, task 462). Needs ffmpeg and DejaVu fonts.
set -e
cd "$(dirname "$0")/../.."
site=${1:-site/sites/benban_16_2.json}
window=${2:-night}
out=${3:-docs/site-benban}
name=${4:-benban_night}
V=${V:-$HOME/video}; mkdir -p "$V"
# rover_cell/versions: the registry's sources; the publish job writes the derived versions.json from them in
# the same run, before the films, so that file is not held clean here (task 475: the first promotion).
inputs="site interfaces/rover_envelope.json rover_cell/versions rover_cell/scores field_placement/records $site"
# shellcheck disable=SC2086
# Not in the publish job (FILMS_IN_PUBLISH=1): see site_film.sh.
if [ -z "${FILMS_IN_PUBLISH:-}" ] && [ -n "$(git status --porcelain --untracked-files=no -- $inputs)" ]; then
  echo "site_film_second: the site model, its inputs or the site file have uncommitted changes; commit them first" >&2
  exit 1
fi
rec=$V/$name.jsonl.gz
python3 -B site/site_run.py --site "$site" --window "$window" --record "$rec" > "$V/$name.txt"
grep -E "^(A SECOND CASE|window|modules placed a day|days to build)" "$V/$name.txt"
python3 -B site/site_check.py "$rec"
mkdir -p "$out"
python3 -B site/site_film.py "$rec" --gif "$out/$name.gif" --stills "$out/${name}_frames.png" \
  --json "$out/$name.json" --raw "$V" --command "tools/video/site_film_second.sh $site $window $out $name"
# CASES=0 (the publish job, tools/publish/films.py): the cases are site_figures.py --run benban's, not the film's.
[ "${CASES:-1}" = 0 ] || python3 -B site/site_windows.py --site "$site" --json "$out/${name%_*}_cases.json"
python3 -I - "$out/$name.json" <<'PY'
import json, sys
r = json.load(open(sys.argv[1]))
f = r["films"]
bad = [k for k, cap in (("gif", 4000000),) if f[k]["bytes"] > cap]
if bad:
    sys.exit("site_film_second: over its limits: %s" % ", ".join(bad))
PY
stat -c "%n %s" "$out"/*
