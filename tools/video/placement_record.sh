#!/bin/bash
# placement_record.sh TASK      (task 189) after a new placement baseline:
#
#   tools/video/placement_record.sh 189
#
# re-records docs/img/bay_placement_3d.gif and its record,
# field_placement/recording.json, at the commit checked out (HEAD; the
# simulation's sources must be committed: a dirty field_placement/ or
# interfaces/ is refused), then rewrites the README's generated block
# (tools/evolution/pages.py write). TASK is the task recording it.
#
# 1. bazel run //field_placement:placement_sweep -- --baseline --poses P
#    (its output is printed and kept as $V/placement_baseline.txt; the record's
#    seconds are its "total" and "TOTAL" lines, the tyres and the bay its own);
# 2. bazel run //field_placement:placement_render: 1440x900 frames of P, 10
#    a second of simulated time, the entry replayed before the hand-over;
# 3. tools/video/gif.sh to 720 px at 10 fps (real time), 64 colours; refused
#    over 2,500,000 bytes; 4. the record; 5. pages.py write.
#
# V is the directory for the raw frames (default $HOME/video; never a
# memory-backed /tmp). REC_DISPLAY is the X display (default :7); an Xvfb is
# started there when nothing answers and stopped at the end.
set -e
if [ $# -ne 1 ]; then
  echo "usage: $0 TASK" >&2
  exit 2
fi
task=$1
cd "$(dirname "$0")/../.."
V=${V:-$HOME/video}; mkdir -p "$V"
export PATH=$HOME/.local/bin:$PATH
display=${REC_DISPLAY:-:7}
if [ -n "$(git status --porcelain -- field_placement interfaces ':!field_placement/recording.json')" ]; then
  echo "placement_record: field_placement/ or interfaces/ has uncommitted changes; commit them first" >&2
  exit 1
fi
commit=$(git rev-parse --short=7 HEAD)
gif=docs/img/bay_placement_3d.gif
poses=$V/placement_poses.txt
raw=$V/placement_$$.raw
xvfb=""
if [ ! -S "/tmp/.X11-unix/X${display#:}" ]; then  # no X server's socket there
  Xvfb "$display" -screen 0 1920x1200x24 +extension GLX > "$V/xvfb.log" 2>&1 &
  xvfb=$!
  sleep 2
fi
cleanup() { rm -f "$raw"; [ -n "$xvfb" ] && kill "$xvfb" 2> /dev/null; true; }
trap cleanup EXIT

bazel run --config=opt --config=agent //field_placement:placement_sweep -- --baseline --poses "$poses" \
  > "$V/placement_baseline.txt" 2> "$V/placement_build.log" || { tail -5 "$V/placement_build.log"; exit 1; }
cat "$V/placement_baseline.txt"
figures=$(python3 -I - "$V/placement_baseline.txt" <<'PY'
import re, sys
text = open(sys.argv[1]).read()
def one(pattern):
    m = re.search(pattern, text, re.M)
    if not m:
        sys.exit("placement_record: no line matching %r in the baseline's output" % pattern)
    return m.groups()
if "counts yes" not in text:
    sys.exit("placement_record: the baseline does not count")
total, = one(r"^total\s+([0-9.]+)\s")
entry, = one(r"^entry\s+([0-9.]+)\s")
with_entry, = one(r"^TOTAL\s+([0-9.]+)\s")
tyre, = one(r"^tyres ([0-9.]+) kN/m")
modules, near, far = one(r"^bay: (\d+) modules gripped at (hold_\d+)/(hold_\d+)")
print(total, entry, with_entry, tyre, modules, near, far)
PY
)
read -r total entry with_entry tyre modules near far <<< "$figures"
caption="Baseline at $commit (task $task): the $modules-module bay at $near/$far, $tyre kN/m tyres"
DISPLAY=$display timeout 1800 bazel run --config=opt --config=agent //field_placement:placement_render -- \
  "$poses" "$raw" --caption "$caption" > "$V/placement_render.log" 2>&1 \
  || { tail -5 "$V/placement_render.log"; exit 1; }
grep "placement_render:" "$V/placement_render.log"
tools/video/gif.sh "$raw" 1440x900 10 "$V/placement_3d.gif" 64
bytes=$(stat -c %s "$V/placement_3d.gif")
if [ "$bytes" -gt 2500000 ]; then
  echo "placement_record: $bytes bytes, over 2,500,000; nothing written" >&2
  exit 1
fi
cp "$V/placement_3d.gif" "$gif"
python3 -I - field_placement/recording.json "$gif" "$commit" "$task" "$modules" "$near" "$far" "$tyre" \
  "$total" "$entry" "$with_entry" <<'PY'
import json, sys
path, gif, commit, task, modules, near, far, tyre, total, entry, with_entry = sys.argv[1:]
record = {
    "about": "The field placement's recording and the figures it shows (task 189): written by "
             "tools/video/placement_record.sh from a placement_sweep --baseline run at recorded_at; "
             "tools/evolution/pages.py writes the README's field-placement section from it.",
    "recording": gif,
    "recorded_at": commit,
    "task": task,
    "command": "tools/video/placement_record.sh " + task,
    "bay": "%s modules at %s/%s" % (modules, near, far),
    "tyre_kn_per_m": float(tyre),
    "seconds_without_entry": float(total),
    "entry_seconds": float(entry),
    "seconds_with_entry": float(with_entry),
    "shows": "the entry (replayed) from the aisle, then the placement as simulated from the hand-over "
             "to 2 s after the release; real time, 10 frames a second; an inset on the joint",
}
with open(path, "w", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps(record, indent=2) + "\n")
PY
python3 -B tools/evolution/pages.py write
echo "placement_record: $gif ($bytes bytes) and field_placement/recording.json at $commit:" \
  "$total s hand-over to release, $with_entry s with the entry"
