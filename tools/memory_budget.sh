#!/bin/sh
# The RAM budget Bazel is given inside a container with a memory limit (run 232,
# task 233); the one place the rule lives. tools/bazel and tools/check.sh call it.
#
#   tools/memory_budget.sh        prints the budget in MiB, or nothing
#
# The budget is the container's limit (/sys/fs/cgroup/memory.max) in MiB less
# 2,048 (the Bazel server, its client, the shell and the engineer's agent: see
# bazel/memory.bzl), at least 1,024. It prints nothing, and Bazel keeps its own
# default, when the limit is "max" or the file is absent, and on GitHub Actions
# (GITHUB_ACTIONS=true). SBA_MEMORY_MAX_FILE names another file than
# memory.max, for tools/memory_budget_test.py.
[ "$GITHUB_ACTIONS" = "true" ] && exit 0
limit=$(cat "${SBA_MEMORY_MAX_FILE:-/sys/fs/cgroup/memory.max}" 2>/dev/null)
case "$limit" in
  "" | *[!0-9]*) exit 0 ;;
esac
budget=$((limit / 1048576 - 2048))
[ "$budget" -lt 1024 ] && budget=1024
echo "$budget"
