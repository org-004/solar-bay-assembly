#!/bin/sh
# Task 272, R1: 251's R6 table on v44's committed plans (seed 1, bay 0, per stage, free and as
# set): V0, V1 (checker's reach, three pin arms), V0 and V1 with 247's unplaced fourth KR 20
# (pin_arm_d, any reach, index 0 s). Two solvers side by side, 1 worker each. From the
# repository's root. OR-tools 9.15 aborts now and then (251): a job whose file comes out empty
# is run again, up to three times.
D=docs/rover-cell-fourth-pin-arm
C=docs/rover-cell-pin-chain/pin_chain.py
jobs() {
for n in v15_legs v15_legs_m8; do
  P="rover_cell/plans/rover_cell_$n.json rover_cell/layouts/rover_cell_$n.json"
  echo "$D/floor_${n}_v0.md python3 -I $C $P --chain V0 --reach checker"
  echo "$D/floor_${n}_v1.md python3 -I $C $P --chain V1 --reach checker"
  echo "$D/floor_${n}_v0_r3.md python3 -I $C $P --chain V0 --reach any --arms 4"
  echo "$D/floor_${n}_v1_r3.md python3 -I $C $P --chain V1 --reach any --arms 4"
done
}
jobs | xargs -P 2 -L 1 sh -c 'out=$0; for t in 1 2 3; do "$@" > $out 2>/dev/null; [ -s $out ] && break; done'
