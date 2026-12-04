#!/bin/bash
# Time-only check of probes_165/NAME.json with the checker of this tree (b9927f6):
#   bazel build --config=opt //:check_layout && probes_165/t.sh NAME [--steps | (nothing) for a full check: FULL=1]
# Prints the '# bay time' line the harness compares with checker.bay_time_cap_s.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
cd "$HERE/../bazel-bin/check_layout.runfiles/_main"
CHECKS="--checks time --steps"; [ -n "$FULL" ] && CHECKS=""
LAYOUT_DIR=$HERE UR10E_XML=../+menagerie_model+menagerie_ur10e/ur10e.xml ../../check_layout "$1" $CHECKS
