#!/bin/bash
# add.sh NAME "TITLE" "CHANGED" "WHY" [--status chosen|candidate] [--commit HASH|this] [--competed-with vNN]
#
# Registers a layout that has a committed plan (rover_cell/plans/NAME.json) as the next
# version in rover_cell/versions.json:
#   1. writes rover_cell/scores/NAME.json (bazel run //layout:score_layout -- NAME --write);
#   2. records the whole bay of the plan as a raw GIF under ${V:-$HOME/video}
#      (tools/video/play_gif.sh; starts Xvfb :7 if no display answers there and
#      stops it at the end);
#   3. appends the version with tools/evolution/pages.py add (the direction
#      comes from the layout; a chosen version supersedes the direction's
#      previous chosen one);
#   4. burns the caption of pages.py caption into docs/evolution/<id>.gif;
#   5. leaves the direction pages, the charts and the README results to the publish job
#      after the branch lands (task 450, tools/publish/README.md).
# Defaults: --status chosen, --commit this. Refuses (exit 2) when the layout has
# no committed plan or is already registered. A chosen rover-cell version carries
# both types of bay (task 197): NAME of 9 modules and its twin NAME_m8 of 8
# (rover_cell/bay_count/make_m8.py), each with its committed plan. Step 1 then
# scores both, and the version is refused before anything is recorded when the
# twin or its plan is missing, a gate of either fails or the two are not one
# cell (tools/evolution/bay_types.py). Run it from anywhere; it works in
# the repository that holds it. Bazel commands go through flock on $HOME/bazel.lock.
set -e
if [ $# -lt 4 ]; then
  sed -n 2,3p "$0" | sed 's/^# \{0,1\}//' >&2
  exit 2
fi
name=$1; title=$2; changed=$3; why=$4; shift 4
status=chosen; commit=this; competed=""
while [ $# -gt 0 ]; do
  case "$1" in
    --status) status=$2; shift 2 ;;
    --commit) commit=$2; shift 2 ;;
    --competed-with) competed=$2; shift 2 ;;
    *) echo "add.sh: unknown argument $1" >&2; exit 2 ;;
  esac
done
case "$status" in chosen|candidate) ;; *) echo "add.sh: --status is chosen or candidate" >&2; exit 2 ;; esac
cd "$(dirname "$0")/../.."
export PATH=$HOME/.local/bin:$PATH
V=${V:-$HOME/video}; export V; mkdir -p "$V"
pages="python3 -I -B tools/evolution/pages.py"

[ -f "rover_cell/layouts/$name.json" ] || { echo "add.sh: rover_cell/layouts/$name.json does not exist" >&2; exit 2; }
if [ ! -f "rover_cell/plans/$name.json" ]; then
  echo "add.sh: rover_cell/layouts/$name.json has no committed plan (rover_cell/plans/$name.json); the scorecard needs one" >&2
  exit 2
fi
if python3 -I -B -c 'import hashlib,json,sys
v = json.load(open("rover_cell/versions.json"))["versions"]
sha = hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest()
sys.exit(0 if any((x.get("layout") or {}).get("sha256") == sha for x in v) else 1)' "rover_cell/layouts/$name.json"; then
  echo "add.sh: rover_cell/layouts/$name.json is already registered with this content; a change adds a new layout file" >&2
  exit 2
fi
base=$(python3 -I -B -c 'import json,sys; print(json.load(open(sys.argv[1])).get("base", ""))' "rover_cell/layouts/$name.json")
both=""
if [ "$status" = chosen ] && [ "$base" = rover_lane ]; then
  both=${name}_m8
  for f in "rover_cell/layouts/$both.json" "rover_cell/plans/$both.json"; do
    if [ ! -f "$f" ]; then
      echo "add.sh: refused: a chosen rover-cell version carries both types of bay (8 and 9 modules), and $name has no 8-module type: $f does not exist. Make it with python3 -I rover_cell/bay_count/make_m8.py $name, plan three bays, then add again" >&2
      exit 2
    fi
  done
fi
id=$(python3 -I -B -c 'import json,sys
v = json.load(open("rover_cell/versions.json"))["versions"]
print("v%02d" % (max(int(x["id"][1:]) for x in v) + 1))')
planned=$(python3 -I -B -c 'import json,sys; print(json.load(open(sys.argv[1]))["bay_planned_s"])' "rover_cell/plans/$name.json")
raw=$V/$id-raw.gif

echo "add.sh: 1/5 scoring $name"
# Exit 1 means a gate fails: the scorecard is written all the same, and a
# version whose gate fails may still be registered (as a candidate).
flock -o "$HOME/bazel.lock" bazel run --config=opt --config=agent //layout:score_layout -- "$name" --write \
  || [ $? -eq 1 ]
if [ -n "$both" ]; then
  echo "add.sh: 1/5 scoring $both, the 8-module type"
  flock -o "$HOME/bazel.lock" bazel run --config=opt --config=agent //layout:score_layout -- "$both" --write \
    || [ $? -eq 1 ]
  python3 -I -B -c 'import sys; sys.path.insert(0, "tools/evolution"); import bay_types
try:
    bay_types.check(".", sys.argv[1])
except ValueError as e:
    sys.exit("add.sh: refused: %s" % e)' "$name" || exit 2
fi

echo "add.sh: 2/5 recording the bay of $name ($planned s)"
xvfb_pid=""
if ! xdpyinfo -display :7 > /dev/null 2>&1; then
  Xvfb :7 -screen 0 1920x1200x24 +extension GLX > "$V/xvfb.log" 2>&1 &
  xvfb_pid=$!
  trap '[ -n "$xvfb_pid" ] && kill "$xvfb_pid" 2> /dev/null || true' EXIT
  sleep 3
fi
tools/video/play_gif.sh "$name" "$raw" 960x600 16 0 "$planned" 64 \
  --lookat 0,0,0.9 --distance 16 --azimuth 215 --elevation -30

echo "add.sh: 3/5 registering $id"
args=(add --layout "$name" --title "$title" --changed "$changed" --why "$why" --status "$status"
      --commit "$commit" --recording "docs/evolution/$id.gif")
[ -n "$competed" ] && args+=(--competed-with "$competed")
$pages "${args[@]}"

echo "add.sh: 4/5 captioning docs/evolution/$id.gif"
mapfile -t lines < <($pages caption "$id")
tools/evolution/caption.sh "$raw" "docs/evolution/$id.gif" "${lines[@]}"
rm -f "$raw"

echo "add.sh: 5/5 writing the pages"
# Task 450: no pages.py write here: the pages are the publish job's (tools/publish/README.md).
echo "add.sh: $id ($status) added for $name: rover_cell/versions.json, rover_cell/scores/$name.json, docs/evolution/$id.gif, docs/directions/, README.md changed"
