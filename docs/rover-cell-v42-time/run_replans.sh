#!/bin/sh
# Task 257, R3's re-plans and R5: three bays, one planner at a time, from a copy of the planner of
# branch org/257-where-v42-s-seconds-go-and-replan (env-gated levers; it does not land; with no
# SBA_* variable set it plans as main):
#   git checkout org/257-where-v42-s-seconds-go-and-replan && bazel build --config=agent //layout:plan_layout
#   cp -rL bazel-bin/layout/plan_layout.runfiles /tmp/plan && cp -L bazel-bin/layout/plan_layout /tmp/plan/
# fme:       a stage's first module taken during the transfer (222's first_rail_early rule applied
#            to module_take: SBA_EARLY_KIND=module_take; /tmp/lay_fme holds v14 and v14_m8 with
#            "first_rail_early": true)
# topp_path: of the path tries, the quickest by the arm's own TOPP timer (SBA_PATH_BY_TOPP)
# sar:       a module's set after its two rails' sets, not their strap bolts (SBA_SETS_AFTER_RAILS):
#            the ceiling of "rails and bolts ahead of the sets"
# seed2:     R5, v14 at seed 2, no lever
# (legs1, SBA_LEGS_UNSCALED: legs at the leg law's full speed, is on the branch but was not planned:
#  the six-plan cap went to the three levers above.)
# Make the fme layouts:
#   mkdir -p /tmp/lay_fme && for n in rover_cell_v14 rover_cell_v14_m8; do python3 -c "import json,sys;
#   d=json.load(open('rover_cell/layouts/$n.json'));d['first_rail_early']=True;json.dump(d,open('/tmp/lay_fme/$n.json','w'))"; done
OUT=${OUT:-/tmp/rp}
L=$PWD/rover_cell/layouts
cd /tmp/plan/_main
run() { # tag env layout_dir name seed
  env $2 LAYOUT_DIR=$3 taskset -c 0-3 ../plan_layout $4 --bays 3 --seed $5 --threads 3 --summary \
    --out $OUT/$1_$4.json > $OUT/$1_$4.txt 2>&1
}
for n in rover_cell_v14 rover_cell_v14_m8; do run fme SBA_EARLY_KIND=module_take /tmp/lay_fme $n 1; done
for n in rover_cell_v14 rover_cell_v14_m8; do run topp_path SBA_PATH_BY_TOPP=1 $L $n 1; done
for n in rover_cell_v14 rover_cell_v14_m8; do run sar SBA_SETS_AFTER_RAILS=1 $L $n 1; done
run seed2 SBA_NONE=1 $L rover_cell_v14 2
