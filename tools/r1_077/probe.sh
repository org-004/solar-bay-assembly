#!/bin/bash
# usage: probe.sh <tag> <layout dir> <plan dir> <interval> <core>
cd /root/work/probe/rf/_main
export LAYOUT_DIR=$2 MODELS_DIR=models VERSIONS_JSON=versions/versions.json PLAN_DIR=$3 UR10E_XML=/root/work/probe/rf/+menagerie_model+menagerie_ur10e/ur10e.xml
t0=$(cut -d' ' -f1 /proc/uptime)
taskset -c $5 ../clearance_dips flat_rack_3_kr20_pin_arms_shared_ordered_fast_retreat_ma_split_paths_torque_clear_out_infeed_rail_mag_early_next_fill_pallet_near_borrowed_early $4 > /root/work/probe/out/$1_$4.tsv 2> /root/work/probe/out/$1_$4.err
echo "exit $? s $(echo "$(cut -d' ' -f1 /proc/uptime) - $t0" | bc)" >> /root/work/probe/out/$1_$4.err
