#!/bin/bash
# Plans the mixed runs of a line and its twin (run 295) and keeps each
# summary: plan_layout --summary prints each bay's interval, the steady
# interval of each count, the changeover each way (ChangeoverOf, the lane
# cell's method of run 206) and the least clearances; exit 0 is planned and
# verified. One planner at a time (memory).
#
#   docs/rover-cell-line-mixed/run_mixed.sh [layout] [out_dir]
#
# Default rover_cell_line_g into docs/rover-cell-line-mixed/. Plans go to
# $PLANS (default /tmp/line-mixed), not into the repository: a plan under
# rover_cell/plans/mixed/ would enter the version's scorecard.
# THREADS=N passes --threads N to the planner (line J's 14 arms plan in
# ~5.4 GB at 1; the plan does not depend on it).
set -u
name=${1:-rover_cell_line_g}
here=$(cd "$(dirname "$0")" && pwd)
out=${2:-$here}
plans=${PLANS:-/tmp/line-mixed}
mkdir -p "$plans" "$out"
cd "$(git -C "$here" rev-parse --show-toplevel)" || exit 2
bazel build --config=agent //layout:plan_layout >/dev/null 2>&1 || exit 2
cd bazel-bin/layout/plan_layout.runfiles/_main || exit 2
status=0
for run in 9,9,9,8,8,8 8,8,8,9,9,9; do
  tag=${run//,/}
  LAYOUT_DIR=$PWD/rover_cell/layouts stdbuf -oL ../../plan_layout "$name" --bays "$run" \
    ${THREADS:+--threads "$THREADS"} --summary --out "$plans/${name}_$tag.json" > "$out/${name}_$tag.txt" 2>&1
  code=$?
  echo "exit: $code" >> "$out/${name}_$tag.txt"
  [ "$code" = 0 ] || status=1
done
exit $status
