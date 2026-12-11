#!/bin/bash
# add.sh NAME "TITLE" "CHANGED" "WHY" [--commit HASH|this] [--competed-with vNN|LAYOUT] [--seed2 DIR]
#
# Registers a layout that has a committed plan (rover_cell/plans/NAME.json) as a candidate (task 452). It adds
# files only, none that another branch's registration edits, and gives no number: the version is numbered on
# main, in landing order, by the publish job (tools/evolution/registry.py), and named by its layout until then.
#   1. writes rover_cell/scores/NAME.json (bazel run //layout:score_layout -- NAME --write), after its
#      8-module twin's (NAME_m8) when the twin and its plan are committed, so NAME's card states the mix;
#   2. records the whole bay of the plan as rover_cell/versions/NAME.gif, without a caption
#      (tools/video/play_gif.sh; starts Xvfb :7 if no display answers there and stops it at the end);
#   3. writes rover_cell/versions/NAME.json, status "candidate" (tools/evolution/registry.py add; the
#      direction comes from the layout).
# On main the publish job then numbers it (vNN), burns the caption with that number into
# docs/evolution/vNN.gif, and writes rover_cell/versions.json and the pages (tools/publish/README.md).
# Making it chosen is a step of its own, after it has landed and been read: tools/evolution/promote.sh NAME.
# --seed2 DIR (task 490): before registering, the seed-2 screen of tools/evolution/seed2.sh: both types planned
# at seed 2, kept as DIR/seed2_NAME{,_m8}.txt (promote.sh's gate "seed 2"), the mix printed.
# Defaults: --commit this (the job writes the hash of the commit that lands it). Refuses (exit 2) when the
# layout has no committed plan or is already registered. Run it from anywhere; it works in the repository
# that holds it. Bazel commands go through flock on $HOME/bazel.lock.
set -e
if [ $# -lt 4 ]; then
  sed -n 2p "$0" | sed 's/^# \{0,1\}//' >&2
  exit 2
fi
name=$1; title=$2; changed=$3; why=$4; shift 4
commit=this; competed=""; seed2=""
while [ $# -gt 0 ]; do
  case "$1" in
    --commit) commit=$2; shift 2 ;;
    --competed-with) competed=$2; shift 2 ;;
    --seed2) seed2=$2; shift 2 ;;
    --status)
      echo "add.sh: registers candidates only (task 452); a landed candidate is made chosen by tools/evolution/promote.sh $name" >&2
      exit 2 ;;
    *) echo "add.sh: unknown argument $1" >&2; exit 2 ;;
  esac
done
cd "$(dirname "$0")/../.."
export PATH=$HOME/.local/bin:$PATH
V=${V:-$HOME/video}; export V; mkdir -p "$V"

[ -f "rover_cell/layouts/$name.json" ] || { echo "add.sh: rover_cell/layouts/$name.json does not exist" >&2; exit 2; }
if [ ! -f "rover_cell/plans/$name.json" ]; then
  echo "add.sh: rover_cell/layouts/$name.json has no committed plan (rover_cell/plans/$name.json); the scorecard needs one" >&2
  exit 2
fi
if [ -e "rover_cell/versions/$name.json" ] || python3 -I -B -c 'import hashlib,json,os,sys
d = "rover_cell/versions"
sha = hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest()
v = [json.load(open(os.path.join(d, f))) for f in os.listdir(d) if f.endswith(".json") and f != "directions.json"]
sys.exit(0 if any((x.get("layout") or {}).get("sha256") == sha for x in v) else 1)' "rover_cell/layouts/$name.json"; then
  echo "add.sh: rover_cell/layouts/$name.json is already registered; a change adds a new layout file" >&2
  exit 2
fi
planned=$(python3 -I -B -c 'import json,sys; print(json.load(open(sys.argv[1]))["bay_planned_s"])' "rover_cell/plans/$name.json")
raw=$V/$name-raw.gif

# Exit 1 means a gate fails: the scorecard is written all the same (a candidate may fail a gate).
if [ -f "rover_cell/layouts/${name}_m8.json" ] && [ -f "rover_cell/plans/${name}_m8.json" ]; then
  echo "add.sh: 1/3 scoring ${name}_m8, the 8-module type"
  flock -o "$HOME/bazel.lock" bazel run --config=opt --config=agent //layout:score_layout -- "${name}_m8" --write \
    || [ $? -eq 1 ]
fi
echo "add.sh: 1/3 scoring $name"
flock -o "$HOME/bazel.lock" bazel run --config=opt --config=agent //layout:score_layout -- "$name" --write \
  || [ $? -eq 1 ]

echo "add.sh: 2/3 recording the bay of $name ($planned s)"
xvfb_pid=""
if [ ! -e /tmp/.X11-unix/X7 ]; then
  Xvfb :7 -screen 0 1920x1200x24 +extension GLX > "$V/xvfb.log" 2>&1 &
  xvfb_pid=$!
  trap '[ -n "$xvfb_pid" ] && kill "$xvfb_pid" 2> /dev/null || true' EXIT
  sleep 3
fi
tools/video/play_gif.sh "$name" "$raw" 960x600 16 0 "$planned" 64 \
  --lookat 0,0,0.9 --distance 16 --azimuth 215 --elevation -30
mkdir -p rover_cell/versions
mv "$raw" "rover_cell/versions/$name.gif"

if [ -n "$seed2" ]; then  # Task 490: the seed-2 plan screen promote.sh reads (tools/evolution/seed2.sh).
  echo "add.sh: seed 2 of $name and its twin into $seed2"
  tools/evolution/seed2.sh "$name" "$seed2" || echo "add.sh: seed 2 screen fails (registered all the same; promote.sh will refuse)" >&2
fi

echo "add.sh: 3/3 registering $name as a candidate"
args=(add --layout "$name" --title "$title" --changed "$changed" --why "$why" --commit "$commit")
[ -n "$competed" ] && args+=(--competed-with "$competed")
python3 -I -B tools/evolution/registry.py "${args[@]}"
echo "add.sh: $name added as a candidate: rover_cell/versions/$name.json, rover_cell/versions/$name.gif, rover_cell/scores/$name.json; numbered on main when it lands; chosen only by tools/evolution/promote.sh $name"
