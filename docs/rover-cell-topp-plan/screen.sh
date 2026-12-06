#!/bin/bash
# screen.sh NAME TAG [extra plan args]: one-bay plan, then (if PHYS=1) torque_steps + lifted physics + offset
set -u
NAME=$1; TAG=$2; shift 2
R=/root/work/240-v41-s-moves-timed-torque-r1/solar-bay-assembly
O=/root/work/plans
cd $R/bazel-bin/layout/plan_layout.runfiles/_main
LAYOUT_DIR=/root/work/lay /usr/bin/time -v ../../plan_layout $NAME --summary --out $O/$TAG.json "$@" > $O/$TAG.txt 2> $O/$TAG.err
echo "plan exit $?"
grep -E "Elapsed|Maximum res" $O/$TAG.err
grep -E "stage_[0-9]:|one_bay_s|cycle_s|complete" $O/$TAG.txt
grep -c "^fault" $O/$TAG.txt
if [ "${PHYS:-0}" = 1 ]; then
  mkdir -p /root/work/pd_$TAG; cp $O/$TAG.json /root/work/pd_$TAG/$NAME.json
  cd $R/bazel-bin/layout/torque_steps.runfiles/_main && LAYOUT_DIR=/root/work/lay PLAN_DIR=/root/work/pd_$TAG ../../torque_steps $NAME --bay 0 > $O/ts_$TAG.jsonl
  cd $R/bazel-bin/physics/run_physics.runfiles/_main && MODELS_DIR=/root/work/lifted LAYOUT_DIR=/root/work/lay PLAN_DIR=/root/work/pd_$TAG ../../run_physics $NAME --bay 0 --json > $O/phys_$TAG.json 2> $O/phys_$TAG.err
  echo "physics exit $?"
  cd $R && python3 -I docs/rover-cell-topp-plan/offset.py $O/phys_$TAG.json $O/ts_$TAG.jsonl --lifted 4 --all-arms
fi
