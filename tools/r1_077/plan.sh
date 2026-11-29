#!/bin/bash
# usage: plan.sh <seed> <core> <layout dir>
W=/root/work/plans; N=flat_rack_3_kr20_pin_arms_shared_ordered_fast_retreat_ma_split_paths_torque_clear_out_infeed_rail_mag_early_next_fill_pallet_near_borrowed_early
cd $W/rf/_main
export LAYOUT_DIR=$3 MODELS_DIR=models VERSIONS_JSON=versions/versions.json UR10E_XML=$W/rf/+menagerie_model+menagerie_ur10e/ur10e.xml
t0=$(cat /proc/uptime | cut -d' ' -f1)
taskset -c $2 stdbuf -oL ./plan_layout $N --bays 3 --summary --budgets 5000,40000,160000,640000 --out $W/out/s$1.json > $W/out/s$1.txt 2>&1
rc=$?
t1=$(cat /proc/uptime | cut -d' ' -f1)
echo "exit $rc planning_s $(echo "$t1 - $t0" | bc)" >> $W/out/s$1.txt
