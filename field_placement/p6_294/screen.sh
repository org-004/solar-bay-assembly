#!/bin/bash
cd "${SWEEP_RUNFILES:?the copied placement_sweep runfiles _main}"
for c in "9 500 34" "9 500 37" "8 500 82" "9 150 37" "8 150 25" "8 150 27" "8 150 79"; do
  set -- $c
  for v in base one oneff; do
    o=${OUT:?an output directory}/${v}_$1_$2_$3
    case $v in
      base) P6_EST=${OUT:?an output directory}/tr_$2 ../placement_sweep --baseline --draw $3 --bay $1 --tyre-k $2 > $o.out 2>&1 ;;
      one) ../placement_sweep --baseline --draw $3 --bay $1 --tyre-k $2 --pre-seat 2 --pre-seat-zone 0.4 > $o.out 2>&1 ;;
      oneff) P6_FF=1 ../placement_sweep --baseline --draw $3 --bay $1 --tyre-k $2 --pre-seat 2 --pre-seat-zone 0.4 > $o.out 2>&1 ;;
    esac
  done
done
echo done > ${OUT:?an output directory}/DONE
