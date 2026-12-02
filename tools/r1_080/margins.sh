#!/bin/bash
# margins.sh <core> <layout name> <tag>: --margins of a screened plan, copied into the runfiles' plans.
cd /root/work/rf/_main
export LAYOUT_DIR=/root/work/rf/_main/layouts MODELS_DIR=/root/work/rf/_main/models VERSIONS_JSON=/root/work/rf/_main/versions/versions.json UR10E_XML=/root/work/rf/+menagerie_model+menagerie_ur10e/ur10e.xml PLAN_DIR=/root/work/rf/_main/plans
cp /root/work/out/$3.json plans/$2.json
taskset -c $1 ./plan_layout $2 --margins > /root/work/out/$3.margins.txt 2>&1; echo "exit $?" >> /root/work/out/$3.margins.txt
