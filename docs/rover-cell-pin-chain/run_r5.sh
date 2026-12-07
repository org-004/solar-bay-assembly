#!/bin/sh
# Task 251, R5: every variant re-solved with exclude_50mm.json (two solvers side by side, 1 worker
# each). From the repository's root. OR-tools 9.15 aborts now and then ("free(): invalid next
# size", not reproducible); a job whose file comes out empty is run again, up to three times.
D=docs/rover-cell-pin-chain
jobs() {
for v in V0 V1 V2 V3; do
  for n in v13 v13_m8; do
    l=$(echo $v | tr V v)
    echo "$n $v $D/floor_${n}_${l}_c16.md"
  done
done
}
jobs | xargs -P 2 -L 1 sh -c 'for t in 1 2 3; do python3 -I '$D'/pin_chain.py rover_cell/plans/rover_cell_$0.json rover_cell/layouts/rover_cell_$0.json --chain $1 --reach checker --exclude '$D'/exclude_50mm.json > $2 2>/dev/null; [ -s $2 ] && break; done'
