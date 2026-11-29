#!/bin/bash
# plan.sh <rf dir> <outtag-prefix> <tag>... : three-bay plans, one at a time on core 3
RF=$1; P=$2; shift 2
cd $RF/_main
export LAYOUT_DIR=layouts MODELS_DIR=models VERSIONS_JSON=versions/versions.json UR10E_XML=../+menagerie_model+menagerie_ur10e/ur10e.xml
B=flat_rack_3_kr20_pin_arms_shared_ordered_fast_retreat_ma_split_paths_torque_clear_out_infeed_rail_mag_early_next_fill_pallet_near
O=/root/out
for t in "$@"; do
st=$(date +%s)
timeout 2400 stdbuf -oL taskset -c ${CORES:-1-3} ./plan_layout ${B}_$t --bays ${BAYS:-3} --summary --budgets 5000,40000,160000,640000 --out $O/${P}${t}.json > $O/${P}$t.log 2>&1
echo "$P$t exit=$? secs=$(( $(date +%s) - st ))" >> $O/queue.done
done
