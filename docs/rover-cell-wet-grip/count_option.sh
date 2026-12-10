#!/bin/sh
# Task 471, R3/R4: the fault count of one way of holding a module on line P, as docs/rover-cell-wet-grip/README.md
# gives it. Builds count_faults, copies its runfiles to a scratch directory (two counts may run at once there,
# SBA_HEAVY_PARALLEL=1; each ~2.5 GB) and prints the count's text; the record goes to OUT_DIR/<option>.json.
# Usage (from the root): docs/rover-cell-wet-grip/count_option.sh OPTION [OUT_DIR]
#   base     the cups of line P (16 SAB 100) with the count's grip model and wet share (task 471)
#   a        hooks under the long-side flange during carries and waits (--capture grip_support=2)
#   b        16 SAXM 100 at 412 N, short pitch 0.112 (--capture cup_force=412 --capture cup_pitch_short=0.112)
#   c70 c65  the module arms' torque capped at 0.70 / 0.65 (make_slow.py; planned here first, ~7 min a type)
#   d_roof   a roof over the pallets: wet share 0.0340 (--scale glass_wet=0.2801)
#   d_knife  an air knife before each take: no wet glass (--fix glass_wet=0)
#   round_b  b on line P with 442's rounded moves (rover_cell_line_p_round)
#   q_base q_b  base and b on line Q (P under task 430's canopy; chosen as v60 by task 475 during this study)
# 40-75 min a count at --threads 4.
set -eu
opt=$1
out=$(cd "${2:-.}" && pwd)
root=$(pwd)
bazel build //physics:count_faults //layout:plan_layout >/dev/null 2>&1
scratch=$(mktemp -d)
cp -rL bazel-bin/physics/count_faults.runfiles "$scratch/rf"
cd "$scratch/rf/_main"
export MODELS_DIR=models VERSIONS_JSON=rover_cell/versions.json UR10E_XML=$(ls "$scratch"/rf/*/ur10e.xml | head -1) \
  LAYOUT_DIR=rover_cell/layouts PLAN_DIR=rover_cell/plans PHYSICS_DIR=rover_cell/physics SBA_HEAVY_PARALLEL=1
layout=rover_cell_line_p
set --
case $opt in
  base) ;;
  a) set -- --capture grip_support=2 ;;
  b) set -- --capture cup_force=412 --capture cup_pitch_short=0.112 ;;
  round_b) layout=rover_cell_line_p_round; set -- --capture cup_force=412 --capture cup_pitch_short=0.112 ;;
  q_base) layout=rover_cell_line_q ;;
  q_b) layout=rover_cell_line_q; set -- --capture cup_force=412 --capture cup_pitch_short=0.112 ;;
  d_roof) set -- --scale glass_wet=0.2801 ;;
  d_knife) set -- --fix glass_wet=0 ;;
  c70|c65)
    nn=${opt#c}
    layout=rover_cell_line_p_slow$nn
    (cd "$root" && python3 -I docs/rover-cell-wet-grip/make_slow.py "$nn" "$scratch/rf/_main/rover_cell/layouts" >/dev/null)
    python3 -I "$root/rover_cell/bay_count/make_m8.py" "$layout" >/dev/null
    for n in "$layout" "${layout}_m8"; do
      (cd "$root/bazel-bin/layout/plan_layout.runfiles/_main" &&
       LAYOUT_DIR="$scratch/rf/_main/rover_cell/layouts" PLAN_DIR="$scratch/rf/_main/rover_cell/plans" \
       ../../plan_layout "$n" --threads 4 --summary --out "$scratch/rf/_main/rover_cell/plans/$n.json" |
       grep -E '^(cycle_s|complete):')
    done ;;
  *) echo "count_option.sh: unknown option $opt" >&2; exit 2 ;;
esac
./physics/count_faults "$layout" --slots 7.1x13.5 --threads 4 "$@" --out "$out/$opt.json"
