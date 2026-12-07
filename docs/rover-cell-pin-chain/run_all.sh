#!/bin/sh
# Task 251: every floor file, two solvers side by side (1 worker each). From the repository's root.
D=docs/rover-cell-pin-chain
jobs() {
for v in V0 V1 V2 V3; do
  for n in v13 v13_m8; do
    l=$(echo $v | tr V v)
    echo "rover_cell/plans/rover_cell_$n.json rover_cell/layouts/rover_cell_$n.json --chain $v --reach checker > $D/floor_${n}_$l.md"
  done
done
# R6: V1 with 247's R3 fourth KR 20 (unplaced; any reach, index 0 s)
for n in v13 v13_m8; do
  echo "rover_cell/plans/rover_cell_$n.json rover_cell/layouts/rover_cell_$n.json --chain V1 --reach any --arms 4 > $D/floor_${n}_v1_r3.md"
done
}
jobs | xargs -P 2 -I{} sh -c "python3 -I $D/pin_chain.py {} 2>/dev/null"
# OR-tools 9.15 aborts now and then ("free(): invalid next size", not reproducible): re-run any file left empty.
