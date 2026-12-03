#!/bin/sh
# tools/check.sh [--all] [--base REV] [-- BAZEL_TEST_OPTIONS...]
#
# What an engineer runs before landing (ADR 0027): the tests the change
# against origin/main can affect, by Bazel's dependency graph, then
# tools/architecture/ci.sh with clang-tidy over the files the change reaches.
# It prints what it chose and why; --all runs everything. The work is in
# tools/architecture/check.py, whose opening comment (`tools/check.sh --help`)
# says the rest.
exec python3 -B "$(dirname "$0")/architecture/check.py" "$@"
