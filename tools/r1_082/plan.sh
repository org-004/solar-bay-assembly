#!/bin/bash
# plan.sh <core> <layout name> <tag>: one three-bay plan on one core, from the copied runfiles.
cd /root/work/rf/_main
export LAYOUT_DIR=/root/work/rf/_main/layouts MODELS_DIR=/root/work/rf/_main/models VERSIONS_JSON=/root/work/rf/_main/versions/versions.json UR10E_XML=/root/work/rf/+menagerie_model+menagerie_ur10e/ur10e.xml
s=$(date +%s)
taskset -c $1 ./${BIN:-plan_layout} $2 --bays 3 --budgets 5000,40000,160000,640000 --summary --out /root/work/out/$3.json > /root/work/out/$3.txt 2>&1
echo "exit $? seconds $(( $(date +%s) - s ))" >> /root/work/out/$3.txt
