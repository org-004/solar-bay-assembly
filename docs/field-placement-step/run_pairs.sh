#!/usr/bin/env bash
# Task 461: every case at 0.05 ms (the default) and at 0.1 ms (--dt 0.1), the same draws (seed 1),
# one thread a process, four processes at once. Run from a copy of the runfiles' _main of
#   bazel build --config=opt //field_placement:placement_sweep   (with local_patch.diff applied)
# usage: run_pairs.sh BINARY RUNFILES_MAIN OUTDIR [jobs]
set -u
BIN=$1; RUN=$2; OUT=$3; JOBS=${4:-4}
mkdir -p "$OUT"
jobs() {  # case | flags | draws | chunk
  cat <<'J'
k500_b8|--bay 8 --tyre-k 500|100|25
dip_b8_p1.47_c-0.75|--bay 8 --pile-top 1.47 --crest -0.75|20|20
dip_b8_p1.47_c-1|--bay 8 --pile-top 1.47 --crest -1|20|20
dip_b8_p1.21_c-0.75|--bay 8 --pile-top 1.21 --crest -0.75|20|20
dip_b8_p1.21_c-1|--bay 8 --pile-top 1.21 --crest -1|20|20
dip_b9_p1.47_c-1|--bay 9 --pile-top 1.47 --crest -1|20|20
dip_b9_p1.47_c-1.3|--bay 9 --pile-top 1.47 --crest -1.3|20|20
dip_b9_p1.21_c-1|--bay 9 --pile-top 1.21 --crest -1|20|20
dip_b9_p1.21_c-1.3|--bay 9 --pile-top 1.21 --crest -1.3|20|20
k400_b8|--bay 8 --tyre-k 400|100|25
und_b8_p1.21_c-0.25|--bay 8 --pile-top 1.21 --crest -0.25|10|10
und_b8_p1.21_c1|--bay 8 --pile-top 1.21 --crest 1|10|10
und_b8_p1.21_c2|--bay 8 --pile-top 1.21 --crest 2|10|10
und_b8_p1.47_c-0.25|--bay 8 --pile-top 1.47 --crest -0.25|10|10
und_b8_p1.47_c1|--bay 8 --pile-top 1.47 --crest 1|10|10
und_b8_p1.47_c2|--bay 8 --pile-top 1.47 --crest 2|10|10
und_b9_p1.21_c-0.5|--bay 9 --pile-top 1.21 --crest -0.5|10|10
und_b9_p1.21_c0.75|--bay 9 --pile-top 1.21 --crest 0.75|10|10
und_b9_p1.21_c1.5|--bay 9 --pile-top 1.21 --crest 1.5|10|10
und_b9_p1.47_c-0.5|--bay 9 --pile-top 1.47 --crest -0.5|10|10
und_b9_p1.47_c0.75|--bay 9 --pile-top 1.47 --crest 0.75|10|10
und_b9_p1.47_c1.5|--bay 9 --pile-top 1.47 --crest 1.5|10|10
first_b9_k300|--first-bay --bay 9|10|10
first_b8_k500|--first-bay --bay 8 --tyre-k 500|10|10
J
}
one() {  # case flags first n step
  local c=$1 f=$2 first=$3 n=$4 step=$5 dt=""
  [ "$step" != "0.05" ] && dt="--dt $step"
  local o="$OUT/${c}_dt${step}_f${first}.txt"
  [ -s "$o" ] && grep -q '^CPU|' "$o" && return 0
  local cmd="placement_sweep $f --sweep $n --first $first --seed 1 --threads 1 --each $dt"
  { echo "$cmd"; cd "$RUN" && /usr/bin/time -f 'CPU|user=%U|sys=%S|wall=%e|maxrss_kb=%M' -o "$o.time" \
      "$BIN" $f --sweep "$n" --first "$first" --seed 1 --threads 1 --each $dt; cat "$o.time"; rm -f "$o.time"; } > "$o.part" 2>&1
  mv "$o.part" "$o"
}
export -f one; export BIN RUN OUT
# In the order listed (the MUST cases first), both steps of a chunk queued together.
# 'control' as a fifth argument: the control's cases at 0.025 ms (20 substeps a 0.5 ms control period; the scene writes
# the step with %.6f, so a step such as 0.0495 ms is written 0.000050, the default).
if [ "${5:-}" = control ]; then
  jobs() { printf '%s\n' 'dip_b9_p1.47_c-1.3|--bay 9 --pile-top 1.47 --crest -1.3|20|10' 'dip_b8_p1.21_c-1|--bay 8 --pile-top 1.21 --crest -1|20|10' \
    'dip_b8_p1.47_c-1|--bay 8 --pile-top 1.47 --crest -1|20|10' 'k500_b8|--bay 8 --tyre-k 500|100|25'; }
  STEPS_RUN="0.025"
else
  STEPS_RUN="0.05 0.1"
fi
export STEPS_RUN
jobs | while IFS='|' read -r c f n chunk; do
  for ((first = 0; first < n; first += chunk)); do
    for step in $STEPS_RUN; do printf '%s\t%s\t%s\t%s\t%s\n' "$c" "$f" "$first" "$chunk" "$step"; done
  done
done |
  tr '\t' '\037' | xargs -d '\n' -P "$JOBS" -I{} bash -c 'IFS=$'"'"'\037'"'"' read -r c f first n step <<< "{}"; one "$c" "$f" "$first" "$n" "$step"'
echo "run_pairs: done"
