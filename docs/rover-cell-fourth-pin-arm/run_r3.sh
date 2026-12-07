#!/bin/sh
# Task 272, R3: 251's floor with pin_arm_d placed as the candidate cb:h13r (its own poses at the
# holes the candidate gives it, its wait pose and track), seed 1, bay 0, both types. V0 and V1
# with the four arms free (each arm any hole it reaches), and V1 alone split between pin_arm_a
# and the placed arm (--split-a). Two solvers side by side, 1 worker each; an empty file (an
# OR-tools abort, 251) is run again, up to three times. From the repository's root.
D=docs/rover-cell-fourth-pin-arm
jobs() {
for n in v15_legs v15_legs_m8; do
  c=$(echo $n | sed 's/v15_legs/v15_dcb_h13r/')
  P="rover_cell/plans/rover_cell_$n.json rover_cell/layouts/rover_cell_$n.json $D/candidates/rover_cell_$c.json $D/reach_dcb.json"
  echo "$D/floor_${n}_v1_placed.md python3 -I $D/placed.py floor $P --chain V1"
  echo "$D/floor_${n}_v0_placed.md python3 -I $D/placed.py floor $P --chain V0"
  echo "$D/floor_${n}_v1_split_a.md python3 -I $D/placed.py floor $P --chain V1 --split-a"
  echo "$D/floor_${n}_v0_plan_split.md python3 -I $D/placed.py floor $P --chain V0 --plan-split"
  # C16 at one module: 251's pairs and pin_arm_d's under 50 mm (exclude_d_50mm.json) kept apart
  X="--exclude $D/exclude_d_50mm.json"
  echo "$D/floor_${n}_v0_c16.md python3 -I docs/rover-cell-pin-chain/pin_chain.py rover_cell/plans/rover_cell_$n.json rover_cell/layouts/rover_cell_$n.json --chain V0 --reach checker --exclude docs/rover-cell-pin-chain/exclude_50mm.json"
  echo "$D/floor_${n}_v1_placed_c16.md python3 -I $D/placed.py floor $P --chain V1 $X"
  echo "$D/floor_${n}_v0_placed_c16.md python3 -I $D/placed.py floor $P --chain V0 $X"
  echo "$D/floor_${n}_v1_split_a_c16.md python3 -I $D/placed.py floor $P --chain V1 --split-a $X"
  echo "$D/floor_${n}_v1_placed_c16_ccap.md python3 -I $D/placed.py floor $P --chain V1 $X --c-cap 0.4"
  echo "$D/floor_${n}_v0_placed_c16_ccap.md python3 -I $D/placed.py floor $P --chain V0 $X --c-cap 0.4"
  echo "$D/floor_${n}_v0_plan_split_c16.md python3 -I $D/placed.py floor $P --chain V0 --plan-split $X"
done
}
F="${1:-.}"  # a pattern: only the jobs whose line holds it
jobs | grep -e "$F" | xargs -P 2 -L 1 sh -c 'out=$0; for t in 1 2 3; do "$@" > $out 2>/dev/null; [ -s $out ] && break; done'
