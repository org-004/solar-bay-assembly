#!/bin/bash
# Task 241: every table of this directory from the committed plans.
#   docs/rover-cell-topp/run.sh [OUT]   (OUT default /tmp/topp; about 40 min on 4 cores)
# Builds topp_probe (build_probe.sh), then for each plan, arm and bay: the dump
# of the planned paths and their inverse dynamics, TOPP at the gate limit with
# the exact check (topp.py): OUT/topp_<plan>_<arm>_bay<b>.txt and .json beside
# the profiles; then bound.py on both plans (OUT/bound_<plan>.txt). Gate limits:
# KR 210 0.88, KR 20 0.90 (227). The arms and bays are those R2/R3 name and
# those on a critical path (bound.py --need).
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
out="${1:-/tmp/topp}"
mkdir -p "$out"
run="$("$here/build_probe.sh")"
cd "$run"
export MODELS_DIR=models LAYOUT_DIR=rover_cell/layouts PLAN_DIR=rover_cell/plans
one() {  # plan arm bay
  local limit=0.90
  case "$2" in module_arm*) limit=0.88 ;; esac
  local f="$out/topp_$1_$2_bay$3"
  ./topp_probe dump "$1" "$2" "$3" > "$out/dump_$1_$2_bay$3.json"
  python3 -B "$here/topp.py" "$out/dump_$1_$2_bay$3.json" --limit "$limit" --probe ./topp_probe \
    --name "$1" --profiles "$out/profiles_$1_$2_bay$3.txt" --json "$f.json" > "$f.txt"
  rm -f "$out/dump_$1_$2_bay$3.json"
}
export -f one
export here out
{
  for plan in rover_cell_v13_m8 rover_cell_v13; do
    python3 -B "$here/bound.py" "rover_cell/plans/$plan.json" "$out" --need | sed "s/^/$plan /"
  done
  echo "rover_cell_v13 module_arm 0"
  echo "rover_cell_v13 pin_arm_c 0"
} | sort -u | xargs -P 3 -L 1 bash -c 'one "$@"' _
for plan in rover_cell_v13_m8 rover_cell_v13; do
  python3 -B "$here/bound.py" "rover_cell/plans/$plan.json" "$out" > "$out/bound_$plan.txt"
done
