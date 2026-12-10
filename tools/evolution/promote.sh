#!/bin/bash
# promote.sh NAME [--no-commit]
#
# Makes the landed candidate of layout NAME the chosen version of its direction (task 452), in a step of its
# own, after the candidate has landed on main and been read. tools/evolution/promote.py checks every gate of a
# chosen version from the committed records (bay types and scorecards, platforms, seed 2, mixed runs, physics)
# and refuses, exit 1, naming each failing gate. On success it writes the flip: rover_cell/versions/NAME.json
# "chosen" (with its 8-module type) and the direction's chosen version's file "superseded", and this script
# commits those files alone, as "Versions: NAME (vNN) chosen" (--no-commit: leaves them changed, uncommitted).
# Nothing else is changed here: on main the publish job writes rover_cell/versions.json and every page from
# them, and the tests follow rover_cell/versions.json's chosen version. Run it from anywhere.
set -euo pipefail
if [ $# -lt 1 ] || [ $# -gt 2 ]; then
  sed -n 2p "$0" | sed 's/^# //' >&2
  exit 2
fi
name=$(basename "$1" .json); commit=yes
[ "${2:-}" = --no-commit ] && commit=no
cd "$(dirname "$0")/../.."
id=$(python3 -I -B -c 'import json,sys
v = [x for x in json.load(open("rover_cell/versions.json"))["versions"]
     if x.get("layout", {}).get("path") == "rover_cell/layouts/%s.json" % sys.argv[1]]
print(v[0]["id"] if v else "")' "$name")
files=$(python3 -I -B tools/evolution/promote.py flip "$name")
echo "promote.sh: $name ($id) chosen; changed: $(echo "$files" | tr '\n' ' ')"
if [ "$commit" = yes ]; then
  # shellcheck disable=SC2086
  git commit -q -m "Versions: $name ($id) chosen" \
    -m "- tools/evolution/promote.sh $name: every gate of a chosen version passes; this commit flips the statuses only, and the publish job writes rover_cell/versions.json and the pages from them." \
    -- $files
  git log -1 --stat --format='promote.sh: committed %h %s' | cat
fi
