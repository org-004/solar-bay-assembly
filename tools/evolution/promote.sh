#!/bin/bash
# promote.sh NAME [--no-commit] [--no-transport] [--no-closeups]
#
# Makes the landed candidate of layout NAME the chosen version of its direction (task 452), in a step of its
# own, after the candidate has landed on main and been read. tools/evolution/promote.py checks every gate of a
# chosen version from the committed records (bay types and scorecards, platforms, seed 2, mixed runs, physics)
# and refuses, exit 1, naming each failing gate. On success it writes the flip: rover_cell/versions/NAME.json
# "chosen" (with its 8-module type) and the direction's chosen version's file "superseded". For a rover-cell
# version it then remakes the transport record and pictures of the new chosen cell (tools/video/transport.sh,
# about 9 min with Xvfb and Bazel: the one derived record the publish job cannot write, and
# //docs/transport:transport_test holds it to the chosen version); a truck over a limit undoes the flip and
# refuses ("transport"). Then it records the README's close-ups of the new chosen version (task 494,
# tools/video/closeups.sh, about 9 min with the same Bazel, Xvfb and ffmpeg; //docs/closeups:closeups_test holds
# them to the chosen version; --no-closeups skips them, and that test fails until closeups.sh is run; a version
# the close-ups' rule cannot frame undoes the flip and refuses). It commits those files alone, as
# "Versions: NAME (vNN) chosen" (--no-commit: leaves them changed; --no-transport: the flip alone, and transport_test fails until transport.sh is run).
# Nothing else is changed: on main the publish job writes rover_cell/versions.json and every page from the
# version files, and the tests follow rover_cell/versions.json's chosen version. Run it from anywhere.
set -euo pipefail
if [ $# -lt 1 ]; then
  sed -n 2p "$0" | sed 's/^# //' >&2
  exit 2
fi
name=$(basename "$1" .json); shift; commit=yes; transport=yes; closeups=yes
while [ $# -gt 0 ]; do
  case "$1" in
    --no-commit) commit=no ;;
    --no-transport) transport=no ;;
    --no-closeups) closeups=no ;;
    *) echo "promote.sh: unknown argument $1" >&2; exit 2 ;;
  esac
  shift
done
cd "$(dirname "$0")/../.."
id=$(python3 -I -B -c 'import json,sys
v = [x for x in json.load(open("rover_cell/versions.json"))["versions"]
     if x.get("layout", {}).get("path") == "rover_cell/layouts/%s.json" % sys.argv[1]]
print(v[0]["id"] if v else "")' "$name")
direction=$(python3 -I -B -c 'import json,sys; print(json.load(open(sys.argv[1])).get("direction", ""))' \
  "rover_cell/versions/$name.json" 2> /dev/null || true)
files=$(python3 -I -B tools/evolution/promote.py flip "$name")
echo "promote.sh: $name ($id) chosen; changed: $(echo "$files" | tr '\n' ' ')"
if [ "$transport" = yes ] && [ "$direction" = rover-cell ]; then
  echo "promote.sh: the transport record and pictures of the chosen cell (tools/video/transport.sh)"
  if ! tools/video/transport.sh > "${TMPDIR:-/tmp}/promote-transport.log" 2>&1; then
    tail -20 "${TMPDIR:-/tmp}/promote-transport.log" >&2
    # shellcheck disable=SC2086
    git checkout -- $files docs/transport
    echo "promote: refused: $name fails transport (tools/video/transport.sh; the flip is undone)" >&2
    exit 1
  fi
  files="$files $(git diff --name-only -- docs/transport)"
fi
if [ "$closeups" = yes ] && [ "$direction" = rover-cell ]; then
  # Task 494: the README's close-ups of a rail and a module being fastened, of the new chosen version.
  echo "promote.sh: the close-ups of the chosen cell (tools/video/closeups.sh)"
  if ! tools/video/closeups.sh "$name" > "${TMPDIR:-/tmp}/promote-closeups.log" 2>&1; then
    tail -20 "${TMPDIR:-/tmp}/promote-closeups.log" >&2
    # shellcheck disable=SC2086
    git checkout -- $files docs/closeups
    echo "promote: refused: the close-ups of $name could not be recorded (tools/video/closeups.sh; the flip is undone)" >&2
    exit 1
  fi
  git add -- docs/closeups/closeups.json docs/closeups/rail.gif docs/closeups/module.gif
  files="$files docs/closeups/closeups.json docs/closeups/rail.gif docs/closeups/module.gif"
fi
if [ "$commit" = yes ]; then
  # shellcheck disable=SC2086
  git commit -q -m "Versions: $name ($id) chosen" \
    -m "- tools/evolution/promote.sh $name: every gate of a chosen version passes; this commit flips the statuses (and remakes the transport record and the README's close-ups of the chosen cell); the publish job writes rover_cell/versions.json and the pages from them." \
    -- $files
  git log -1 --stat --format='promote.sh: committed %h %s' | cat
fi
