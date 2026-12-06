#!/bin/bash
# Builds topp_probe (task 241) into the runfiles directory of
# //layout:torque_moves and prints that directory: run it from there. The layout targets are
# private to layout/, so a BUILD file is written here only for the build,
# with --nocheck_visibility, and removed again: nothing in //... names it.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
dir=docs/rover-cell-topp/probe
mkdir -p "$dir"
trap 'rm -rf "$dir"' EXIT
ln -sf ../topp_probe.cc "$dir/topp_probe.cc"
cat > "$dir/BUILD.bazel" <<'B'
load("@rules_cc//cc:cc_binary.bzl", "cc_binary")
cc_binary(
    name = "topp_probe",
    srcs = ["topp_probe.cc"],
    deps = ["//layout:layout", "//layout:layout_model", "//layout:layout_plan", "//arm:arm", "//arm:arm_follower"],
)
B
# //layout:torque_moves is built for its runfiles (models, meshes, layouts, plans).
bazel build -c opt --config=agent --nocheck_visibility "//$dir:topp_probe" //layout:torque_moves >&2
cp -f "bazel-bin/$dir/topp_probe" bazel-bin/layout/torque_moves.runfiles/_main/topp_probe
echo "$PWD/bazel-bin/layout/torque_moves.runfiles/_main"
