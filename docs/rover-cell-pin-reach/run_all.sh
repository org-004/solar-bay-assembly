#!/bin/sh
# Task 247: every floor file, two solvers side by side (1 worker each). From the repository's root.
D=docs/rover-cell-pin-reach
jobs() {
for n in v13 v13_m8; do
  P="rover_cell/plans/rover_cell_$n.json rover_cell/layouts/rover_cell_$n.json"
  echo "$P --reach checker                      > $D/floor_${n}_r1.md"
  echo "$P --reach any                          > $D/floor_${n}_r2_idx0.md"
  echo "$P --reach any --index-s 6.5            > $D/floor_${n}_r2_idx6.5.md"
  echo "$P --reach any --arms 4                 > $D/floor_${n}_r3_idx0.md"
  echo "$P --reach any --arms 4 --index-s 6.5   > $D/floor_${n}_r3_idx6.5.md"
done
for n in v13 v13_m8; do
  P="rover_cell/plans/rover_cell_$n.json rover_cell/layouts/rover_cell_$n.json"
  echo "$P --reach checker --no-moves           > $D/floor_${n}_r1_no_moves.md"
  echo "$P --reach any --no-moves               > $D/floor_${n}_r2_no_moves.md"
  echo "$P --reach any --arms 4 --no-moves      > $D/floor_${n}_r3_no_moves.md"
done
}
jobs | xargs -P 2 -I{} sh -c "python3 -I $D/pin_reach.py {} 2>/dev/null"
