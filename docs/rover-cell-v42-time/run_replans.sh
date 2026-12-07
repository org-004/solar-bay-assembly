#!/bin/sh
# Task 257, R3's re-plans: three bays, seed 1, one planner at a time, from a copy of the planner of
# branch org/257-where-v42-s-seconds-go-and-replan (env-gated levers; it does not land):
#   git checkout org/257-where-v42-s-seconds-go-and-replan && bazel build --config=agent //layout:plan_layout
#   cp -rL bazel-bin/layout/plan_layout.runfiles /tmp/plan && cp -L bazel-bin/layout/plan_layout /tmp/plan/
# fme: a stage's first module taken during the transfer (222's first_rail_early rule on module_take;
#      /tmp/lay_fme holds v14 and v14_m8 with "first_rail_early": true)
# topp_path: of the path tries, the quickest by the arm's TOPP timer (not the datasheet profile)
# legs1: legs at the leg law's full speed (no torque scale): the ceiling of legs timed by TOPP
OUT=${OUT:-/tmp/rp}
cd /tmp/plan/_main
run() { # tag env layout_dir name
  env $2 LAYOUT_DIR=$3 taskset -c 0-3 ../plan_layout $4 --bays 3 --seed 1 --threads 3 --summary \
    --out $OUT/$1_$4.json > $OUT/$1_$4.txt 2>&1
}
for n in rover_cell_v14 rover_cell_v14_m8; do run fme SBA_EARLY_KIND=module_take /tmp/lay_fme $n; done
for n in rover_cell_v14 rover_cell_v14_m8; do run topp_path SBA_PATH_BY_TOPP=1 $PWD/rover_cell/layouts $n; done
for n in rover_cell_v14 rover_cell_v14_m8; do run legs1 SBA_LEGS_UNSCALED=1 $PWD/rover_cell/layouts $n; done
