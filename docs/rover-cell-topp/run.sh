#!/bin/bash
# Task 241: every table of this directory from the committed plans.
#   docs/rover-cell-topp/run.sh [OUT]   (OUT default /tmp/topp; about 15 min on 4 cores)
# Builds topp_probe (build_probe.sh), then for each plan and arm: the dump of
# the planned paths and their inverse dynamics, TOPP at the gate limit with the
# exact check (topp.py), tables topp_<plan>_<arm>.txt and .json, beside the
# profiles. The gate limits: KR 210 0.88, KR 20 0.90, KR 10 0.93.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
out="${1:-/tmp/topp}"
mkdir -p "$out"
run="$("$here/build_probe.sh")"
cd "$run"
export MODELS_DIR=models LAYOUT_DIR=rover_cell/layouts PLAN_DIR=rover_cell/plans
one() {  # plan arm limit
  ./topp_probe dump "$1" "$2" 0 > "$out/dump_$1_$2.json"
  python3 -B "$here/topp.py" "$out/dump_$1_$2.json" --limit "$3" --probe ./topp_probe --name "$1" \
    --profiles "$out/profiles_$1_$2.txt" --json "$out/topp_$1_$2.json" | tee "$out/topp_$1_$2.txt"
}
for plan in rover_cell_v13_m8 rover_cell_v13; do one "$plan" module_arm_a 0.88; done
one rover_cell_v13 module_arm 0.88
for arm in pin_arm_a pin_arm_b pin_arm_c; do one rover_cell_v13 "$arm" 0.90; done
