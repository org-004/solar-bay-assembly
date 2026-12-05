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
cd "$(dirname "$0")/.." || exit 2
scope="--base origin/main"
if [ "$1" = "--all" ]; then scope="--all"; shift; fi
[ "$1" = "--" ] && shift
configs=""
for a in "$@"; do
  case "$a" in --config=*) configs="$configs --config ${a#--config=}" ;; esac
done
failed=""
bazel test "$@" //... || failed="$failed bazel-test"
# shellcheck disable=SC2086
python3 -B tools/tidy.py $scope $configs || failed="$failed tidy"
python3 -B tools/links.py || failed="$failed links"
python3 -B tools/evolution/pages.py check || failed="$failed pages"
if [ -n "$failed" ]; then
  echo "check.sh: failed:$failed"
  exit 1
fi
echo "check.sh: ok"
