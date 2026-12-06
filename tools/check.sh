#!/bin/sh
# What an engineer runs before landing:
#
#   tools/check.sh [--all] [-- BAZEL_TEST_OPTIONS...]     e.g. tools/check.sh -- --config=agent
#
# --all: clang-tidy over every unit, not only those the change reaches.
#
# 1. bazel test //... with the options given (Bazel's cache skips what the
#    change does not touch); 2. clang-tidy over the units the change against
#    origin/main reaches (tools/tidy.py, with the same --config options);
#    3. the links of the READMEs (tools/links.py); 4. the generated pages
#    match versions.json (tools/evolution/pages.py check). Every step runs; the last
#    line is "check.sh: ok" or names the steps that failed.
#
# Memory (run 232): inside a container with a memory limit, Bazel is given
# that limit less 2,048 MiB (its server, client and this shell) as its RAM
# budget; it otherwise sizes itself by the node's 16 GiB. The heavy actions
# declare what they take (bazel/memory.bzl), so a checker edit's reports and
# tests start side by side only while they fit. No limit (memory.max "max"
# or absent): Bazel's own default. A --local_resources=memory=... given after
# -- wins.
cd "$(dirname "$0")/.." || exit 2
scope="--base origin/main"
if [ "$1" = "--all" ]; then scope="--all"; shift; fi
[ "$1" = "--" ] && shift
configs=""
for a in "$@"; do
  case "$a" in --config=*) configs="$configs --config ${a#--config=}" ;; esac
done
reserve_mib=2048
memory=""
limit=$(cat /sys/fs/cgroup/memory.max 2>/dev/null)
case "$limit" in
  "" | *[!0-9]*) ;;
  *)
    budget=$((limit / 1048576 - reserve_mib))
    [ "$budget" -lt 1024 ] && budget=1024
    memory="--local_resources=memory=$budget"
    echo "check.sh: Bazel's memory budget $budget MiB (the limit $((limit / 1048576)) MiB less $reserve_mib)"
    ;;
esac
failed=""
# shellcheck disable=SC2086
bazel test $memory "$@" //... || failed="$failed bazel-test"
# shellcheck disable=SC2086
python3 -B tools/tidy.py $scope $configs || failed="$failed tidy"
python3 -B tools/links.py || failed="$failed links"
python3 -B tools/evolution/pages.py check || failed="$failed pages"
if [ -n "$failed" ]; then
  echo "check.sh: failed:$failed"
  exit 1
fi
echo "check.sh: ok"
