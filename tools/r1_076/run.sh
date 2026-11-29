#!/bin/bash
# Run 076: replays a committed plan with the verifier at another interval.
# usage: tools/r1_076/run.sh <runfiles dir> <out dir> <tag> <layout name> <interval s> [<from s> <to s>]
# <runfiles dir> is a copy of bazel-bin/clearance_dips.runfiles (cp -rL) with
# the binary copied beside _main. Writes <out dir>/<tag>_<interval>[_<from>].tsv.
rf=$1 out=$2 tag=$3 name=$4 iv=$5
cd "$rf/_main" || exit 2
export LAYOUT_DIR=layouts MODELS_DIR=models VERSIONS_JSON=versions/versions.json PLAN_DIR=plans \
  UR10E_XML=../+menagerie_model+menagerie_ur10e/ur10e.xml
../clearance_dips "$name" "$iv" $6 $7 > "$out/${tag}_${iv}${6:+_$6}.tsv"
