#!/bin/bash
# transport.sh: the working system on its trucks (task 338). Remakes the pictures under
# docs/transport/ and their record docs/transport/transport.json from the tree: the chosen cell
# stowed on its rollbacks and set down working, the reference fleet of rovers on its rigs (run
# 429's way W2 since task 434: two in file on each pickup-drawn full-tilt gooseneck, drawn with
# the rover's look), and the whole system in a row. The README's section is written from the
# record by the publish job after the branch lands (task 450). tools/video/transport.py says
# what it reads, counts and draws. Needs Xvfb on REC_DISPLAY (default :7); starts one if none
# answers there. About a minute after the build. Exits 1 when a truck is over a limit.
set -e
cd "$(dirname "$0")/../.."
export REC_DISPLAY=${REC_DISPLAY:-:7}
export V=${V:-$HOME/video}; mkdir -p "$V"
started=""
if [ ! -e "/tmp/.X11-unix/X${REC_DISPLAY#:}" ]; then
  Xvfb "$REC_DISPLAY" -screen 0 1920x1200x24 +extension GLX > "$V/xvfb.log" 2>&1 &
  started=$!
  sleep 2
fi
trap '[ -n "$started" ] && kill $started 2>/dev/null || true' EXIT
python3 -I -B tools/video/transport.py "$@"
