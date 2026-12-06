#!/bin/bash
# Task 238, every figure of README.md from the committed plans.
#   docs/rover-cell-topp/run_all.sh OUT [PLAN_NAME...]   (from the repository's root)
# OUT gets each arm's dump (topp_tool dump --all), its TOPP rows and bay 0's profiles
# (topp.py), the physics plays of module_arm_a's bay 0 (topp_tool play) and the tables
# (tables.py). About 15 min on 4 cores, most of it topp.py; at most ~0.5 GB.
# Default plans: rover_cell_v13 rover_cell_v13_m8 (seed 1). A plan outside
# rover_cell/plans: NAME=PATH (its layout is NAME's).
set -euo pipefail
ROOT=$(pwd)
OUT=$(realpath -m "$1")
shift
PLANS=("$@")
[ ${#PLANS[@]} -gt 0 ] || PLANS=(rover_cell_v13 rover_cell_v13_m8)
D=$ROOT/docs/rover-cell-topp
mkdir -p "$OUT"
bazel build --config=agent --config=opt --nocheck_visibility //docs/rover-cell-topp:topp_tool //layout:torque_moves
T=$ROOT/bazel-bin/docs/rover-cell-topp/topp_tool
ARMS=${ARMS:-"module_arm_a module_arm pin_arm_a pin_arm_b pin_arm_c bolt_arm"}
jobs=()
for spec in "${PLANS[@]}"; do
  name=${spec%%=*}
  tag=$name
  plan=()
  if [ "$spec" != "$name" ]; then plan=(--plan "$(realpath "${spec#*=}")"); tag=$(basename "${spec#*=}" .json); fi
  for arm in $ARMS; do
    (cd "$ROOT/bazel-bin/layout/torque_moves.runfiles/_main" && "$T" dump "$name" "$arm" --all "${plan[@]}") \
      > "$OUT/dump_${tag}_$arm.json"
    jobs+=("$tag $arm")
  done
done
# TOPP, three at a time, then the like-for-like reading at the planner's own limit (0.87).
printf '%s\n' "${jobs[@]}" | xargs -P 3 -L 1 sh -c \
  'python3 -I "$0/topp.py" "$1/dump_$2_$3.json" --json "$1/rows_$2_$3.json" --profiles "$1/profiles_$2_$3.json" > "$1/table_$2_$3.txt"' \
  "$D" "$OUT"
for spec in "${PLANS[@]}"; do
  name=${spec%%=*}
  tag=$name
  [ "$spec" = "$name" ] || tag=$(basename "${spec#*=}" .json)
  python3 -I "$D/topp.py" "$OUT/dump_${tag}_module_arm_a.json" --gate 0.87 --json "$OUT/rows87_${tag}_module_arm_a.json" \
    > "$OUT/table87_${tag}_module_arm_a.txt"
  plan=()
  [ "$spec" = "$name" ] || plan=(--plan "$(realpath "${spec#*=}")")
  (cd "$ROOT/bazel-bin/layout/torque_moves.runfiles/_main" && \
    "$T" play "$name" module_arm_a "$OUT/profiles_${tag}_module_arm_a.json" "${plan[@]}") \
    > "$OUT/play_${tag}_module_arm_a.json"
done
echo "done: $OUT"
