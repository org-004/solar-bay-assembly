#!/bin/bash
# landing_films.sh [cell] [module]     the landing page's videos of the chosen cell
#
# Records, from the committed plan of the version rover_cell/versions.json marks chosen, the
# videos tools/landing/build.py shows in place of GIFs of 10 frames a second, and writes what
# each is a recording of into docs/landing/films.json. The page shows the cell's film only
# while that still holds (the version and its plan); otherwise it falls back to the version's GIF.
#
#   cell     one bay from tube in to bay out, 8 schedule seconds a second   docs/landing/cell.mp4
#   module   a pair of modules set and riveted, at the plan's own speed     docs/landing/module.mp4
#
# Each is 1,280 px wide, 30 frames a second, H.264 (tools/video/play_mp4.sh), with a poster
# frame (.jpg) beside it. With no argument both are recorded. The module film's window and
# camera are chosen by hand for one layout (MODULE_LAYOUT): for another chosen layout it is
# refused until they are chosen again. The placement's film is the field placement's and is
# recorded at the commit of field_placement/recording.json: its entry in films.json holds its
# commands.
#
# COMMIT names the commit when the tree is not a git checkout. V and REC_DISPLAY are
# play_mp4.sh's (an Xvfb on :7).
set -e
cd "$(dirname "$0")/../.."
[ $# -eq 0 ] && set -- cell module
commit=${COMMIT:-$(git rev-parse --short=7 HEAD)}
MODULE_LAYOUT=rover_cell_line_n
MODULE_FROM=53.0; MODULE_TO=72.0
MODULE_CAMERA="--lookat 0.0,-1.6,1.5 --distance 4.6 --azimuth 215 --elevation 2"
CELL_SPEED=8
CELL_CAMERA="--lookat 0,0,1.0 --distance 12 --azimuth 215 --elevation -24"

read -r version layout sha planned < <(python3 -I -B - <<'PY'
import json
reg = json.load(open("rover_cell/versions.json"))
v = [x for x in reg["versions"] if x["status"] == "chosen"]
if len(v) != 1:
    raise SystemExit("landing_films: %d chosen versions" % len(v))
v = v[0]
plan = json.load(open(v["plan"]["path"]))
print(v["id"], plan["layout"], v["plan"]["sha256"], plan["bay_planned_s"])
PY
)
[ -n "$planned" ] || exit 1
mkdir -p docs/landing

record() {   # KEY SPEED FROM TO POSTER_AT SHOWS camera...
  local key=$1 speed=$2 from=$3 to=$4 poster=$5 shows=$6; shift 6
  local cmd="tools/video/play_mp4.sh $layout docs/landing/$key.mp4 1920x1200 $speed $from $to 1280 $*"
  echo "landing_films: $key: $cmd"
  POSTER_AT=$poster $cmd
  python3 -I -B - "$key" "$version" "$layout" "$sha" "$commit" "$speed" "$from" "$to" "$shows" \
    "POSTER_AT=$poster $cmd" <<'PY'
import json, os, sys
key, version, layout, sha, commit, speed, t0, t1, shows, cmd = sys.argv[1:]
path = "docs/landing/films.json"
doc = {"about": "The landing page's videos (tools/landing/build.py) and what each is a recording of. "
                "tools/video/landing_films.sh writes the cell's; the page shows the cell's film only "
                "while its version and plan are the chosen ones, and the placement's only while it is "
                "of the commit field_placement/recording.json names; else the GIF the tree records.",
       "films": {}}
if os.path.isfile(path):
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
doc["films"][key] = {
    "video": "docs/landing/%s.mp4" % key, "poster": "docs/landing/%s.jpg" % key,
    "version": version, "layout": layout, "plan_sha256": sha, "recorded_at": commit,
    "schedule_seconds_a_second": float(speed), "from_s": float(t0), "to_s": float(t1),
    "shows": shows, "command": cmd,
}
with open(path, "w", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps(doc, indent=2, sort_keys=True) + "\n")
PY
}

for what in "$@"; do
  case $what in
    cell)
      record cell $CELL_SPEED 0 "$planned" 9.5 \
        "one bay of nine modules from tube in to bay out, the committed plan played back (viewer_layout --play, not physics)" \
        $CELL_CAMERA ;;
    module)
      if [ "$layout" != "$MODULE_LAYOUT" ]; then
        echo "landing_films: the module film's window and camera are $MODULE_LAYOUT's; choose them for $layout" >&2
        exit 1
      fi
      record module 1 $MODULE_FROM $MODULE_TO 10.5 \
        "modules 2 and 1 of bay 0 set as a pair and riveted from below, tack then finish, the committed plan at its own speed (viewer_layout --play, not physics)" \
        $MODULE_CAMERA ;;
    *) echo "usage: $0 [cell] [module]" >&2; exit 2 ;;
  esac
done
