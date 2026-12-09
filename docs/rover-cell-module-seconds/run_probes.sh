#!/bin/bash
# Plans task 402's probes one at a time (one heavy process: library build-and-test.md), three bays
# of each type, on the seeds given, and writes each plan's extract (plans.py extract) here.
#
#   BIN=DIR LAYOUTS=DIR OUT=DIR docs/rover-cell-module-seconds/run_probes.sh SEED PROBE...
#
# BIN holds plan_layout, plan_layout_patched (no_refusal.patch applied; used for "offaxis" only,
# with SBA_PROBE_OVER_LIMIT=1) and plan_rf (a copy of plan_layout.runfiles); LAYOUTS is probes.py's
# DIR; OUT keeps the full plans and logs (not committed: 4 MB a plan).
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
SEED=$1; shift
for probe in "$@"; do
  for m8 in "" "_m8"; do
    if [ "$probe" = n ]; then name=rover_cell_line_n$m8; else name=rover_cell_line_n_${probe}$m8; fi
    tag=$name.s$SEED
    [ -s "$HERE/plans/$tag.json.gz" ] && { echo "have $tag"; continue; }
    bin=$BIN/plan_layout; envs=()
    if [ "$probe" = offaxis ]; then bin=$BIN/plan_layout_patched; envs=(SBA_PROBE_OVER_LIMIT=1); fi
    t0=$(date +%s)
    (cd "$BIN/plan_rf/_main" && env "${envs[@]}" LAYOUT_DIR="$LAYOUTS" stdbuf -oL \
      /usr/bin/time -f "peak_kb %M" "$bin" "$name" --seed "$SEED" --threads 4 --summary \
      --out "$OUT/$tag.json" > "$OUT/$tag.log" 2>&1)
    code=$?
    echo "$tag exit $code $(( $(date +%s) - t0 )) s $(grep peak_kb "$OUT/$tag.log") $(grep -c 'fault:' "$OUT/$tag.log") faults"
    [ $code = 0 ] && python3 -I "$HERE/plans.py" extract "$OUT/$tag.json" "$HERE/plans/$tag.json.gz" "$SEED"
  done
done
