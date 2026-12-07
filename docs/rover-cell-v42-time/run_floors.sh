#!/bin/sh
# Task 257, R2: the pin side's floors on v42's committed plans (bay 0, per stage, free and as set),
# two solvers side by side, 1 worker each where the tool allows. From the repository's root.
# OR-tools 9.15 aborts now and then (251); a job whose file comes out empty is run again.
D=docs/rover-cell-v42-time
jobs() {
for n in v14 v14_m8; do
  P="rover_cell/plans/rover_cell_$n.json rover_cell/layouts/rover_cell_$n.json"
  echo "$D/floor_${n}_v0_c16.md python3 -I docs/rover-cell-pin-chain/pin_chain.py $P --chain V0 --reach checker --exclude docs/rover-cell-pin-chain/exclude_50mm.json"
  echo "$D/floor_${n}_v1_c16.md python3 -I docs/rover-cell-pin-chain/pin_chain.py $P --chain V1 --reach checker --exclude docs/rover-cell-pin-chain/exclude_50mm.json"
  echo "$D/floor_${n}_c_pins.md python3 -I docs/rover-cell-pin-floor/pin_floor_c.py $P --c-pins"
  echo "$D/pin_floor_${n}.md python3 -I docs/rover-cell-v41-time/pin_floor.py $P"
done
}
jobs | xargs -P 2 -L 1 sh -c 'out=$0; for t in 1 2 3; do "$@" > $out 2>/dev/null; [ -s $out ] && break; done'
