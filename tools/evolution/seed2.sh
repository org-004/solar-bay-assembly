#!/bin/bash
# seed2.sh NAME DIR
#
# The seed-2 plan screen of a rover-cell line (task 490, left open by 475): plans NAME and, when it is
# committed, its twin NAME_m8 at seed 2 (plan_layout --seed 2 --summary) and keeps each summary as
# DIR/seed2_<layout>.txt with its "exit: N" line, the record promote.py's gate "seed 2" reads; prints
# the mix (cycle_s at 9 + cycle_s at 8) / 17 and exits 1 when a plan fails or the mix is not under the
# gate (tools/evolution/gates.py), 0 otherwise. tools/evolution/add.sh runs it with --seed2 DIR.
# Plans in the planner's own runfiles, one at a time (~3-6 min a type on line Q).
set -u
if [ $# -ne 2 ]; then
  sed -n 2p "$0" | sed 's/^# \{0,1\}//' >&2
  exit 2
fi
name=$1; dir=$2
cd "$(dirname "$0")/../.."
root=$PWD
mkdir -p "$dir"
dir=$(cd "$dir" && pwd)
flock -o "$HOME/bazel.lock" bazel build --config=opt --config=agent //layout:plan_layout > /dev/null 2>&1 || exit 2
status=0
names=("$name")
[ -f "rover_cell/layouts/${name}_m8.json" ] && [ -f "rover_cell/plans/${name}_m8.json" ] && names+=("${name}_m8")
for n in "${names[@]}"; do
  (cd bazel-bin/layout/plan_layout.runfiles/_main && LAYOUT_DIR=$root/rover_cell/layouts stdbuf -oL \
     ../../plan_layout "$n" --seed 2 --summary --out "${TMPDIR:-/tmp}/seed2_$n.json" > "$dir/seed2_$n.txt" 2>&1)
  code=$?
  echo "exit: $code" >> "$dir/seed2_$n.txt"
  [ "$code" = 0 ] || status=1
done
python3 -I -B - "$dir" "${names[@]}" <<'PY' || status=1
import os, re, sys
sys.path.insert(0, "tools/evolution")
import gates
d, names = sys.argv[1], sys.argv[2:]
cycles = []
for n in names:
    m = re.search(r"^cycle_s: ([0-9.]+)$", open(os.path.join(d, "seed2_%s.txt" % n)).read(), re.M)
    cycles.append(float(m.group(1)) if m else None)
    print("seed2.sh: %s cycle_s %s" % (n, cycles[-1]))
if len(cycles) == 2 and None not in cycles:
    mix, limit = sum(cycles) / 17.0, gates.rules(".")["s_per_module"]["limit"]
    print("seed2.sh: mix at seed 2 %.3f s a module (gate < %.1f)" % (mix, limit))
    sys.exit(0 if mix < limit else 1)
sys.exit(0 if None not in cycles else 1)
PY
exit $status
