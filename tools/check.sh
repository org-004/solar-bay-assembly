#!/bin/sh
# Purpose: Run the checks required before landing a change and remember which steps failed so
# an engineer can retry them after a fix.

# What an engineer runs before landing:
#
#   tools/check.sh [--slow] [--all] [-- BAZEL_TEST_OPTIONS...]     e.g. tools/check.sh -- --config=agent
#   tools/check.sh --failed [--slow] [-- BAZEL_TEST_OPTIONS...]    only the steps the last call failed
#
# Two tiers (task 451). By default only the fast tier: every test of size small
# or medium (--test_size_filters=small,medium), the steps without Bazel and
# clang-tidy; minutes after a typical change. --slow adds the slow tier, as
# check.sh ran before 451: the tests of size large or enormous (they replay,
# score or simulate committed plans, minutes each; list them with
#   bazel query 'attr(size, "large|enormous", tests(//...))')
# and, after a change to the plan verifier, //layout:plan_replay_weekly_test.
# A test's tier is its size in its BUILD file: a test that takes over a minute
# in a slot is "large". main is checked fully after landing: CI's push run
# (.github/workflows/ci.yml) runs every test, the slow tier included, and when
# it goes red names the failed tests and the commits since the last green run
# (tools/ci_red.py); the manager mends a red main. Run --slow when your change
# is about a slow test, or can move a plan, a score or a physics record.
#
# --all: clang-tidy over every unit, not only those the change reaches, and every generator of a derived file
# proved to run (tools/publish/publish.py check --all), whatever the change read.
#
# Derived files are the publish job's (task 450): the pages, the README's results, the improvement and
# new-part pages, the site models' outputs, stamps and README blocks (tools/publish/README.md lists every
# one) are written after a change lands, by .github/workflows/publish.yml on each push to main, never on a
# branch. A branch changes sources and adds its own new files (a version's card, GIF or records).
#
# The steps that need no Bazel build run first, so that a failure shows in
# seconds (task 435): 1. the links of the READMEs (tools/links.py) and the
# format of every C++, Bazel and Python file (tools/format.py --check); 2. derived
# files (tools/publish/publish.py check, task 450): fails when the branch
# changes a derived file or block, naming each and the one command that puts
# origin/main's back (python3 tools/publish/publish.py restore); and proves, in
# a temporary worktree, that each generator whose inputs the branch changed
# still runs (about 3 s when the site models' inputs are unchanged, at most
# about 45 s when they all changed). It never fails a branch on a stale
# derived file. If either failed, a line
# "check.sh: failed: <steps> (before Bazel; ...)" says so before Bazel starts.
# Then 4. bazel test //... with the options given, the fast tier only unless
# --slow (Bazel's cache skips what the change does not touch); 5. clang-tidy
# over the units the change against origin/main reaches (tools/tidy.py, with
# the same --config options); 6. with --slow, after a change to the plan
# verifier, //layout:plan_replay_weekly_test (task 343).
# Every step runs and prints its time; the last line is "check.sh: ok" or "check.sh: failed: <steps>".
# A new step that needs no Bazel build goes with the first group.
#
# --failed: reruns only the steps that failed in the last call in this checkout
# (they are kept in the git directory, file check.sh-failed), with the options
# given now; the failure lines print the command. It is for iterating on a fix:
# its success line is not "check.sh: ok", and a landing still needs a full call
# ending "check.sh: ok".
#
# Memory (run 232, 233): inside a container with a memory limit, Bazel is given
# that limit less 2,048 MiB (its server, client and this shell) as its RAM
# budget, by tools/memory_budget.sh, the rule shared with tools/bazel (which
# gives it to every build and test); it otherwise sizes itself by the node's
# 16 GiB. The heavy actions declare what they take (bazel/memory.bzl), so a
# checker edit's reports and tests start side by side only while they fit. No
# limit (memory.max "max" or absent) or GITHUB_ACTIONS=true: Bazel's own
# default. A --local_resources=memory=... given after -- wins.
cd "$(dirname "$0")/.." || exit 2
scope="--base origin/main"
all=""
mode=full
slow=""
while :; do
  case "$1" in
    --all) scope="--all"; all=" --all"; shift ;;
    --slow) slow=" --slow"; shift ;;
    --failed) mode=failed; shift ;;
    *) break ;;
  esac
done
[ "$1" = "--" ] && shift
rerun="tools/check.sh --failed$slow$all${*:+ -- $*}"
state="$(git rev-parse --git-dir 2>/dev/null || echo .)/check.sh-failed"
only=""
if [ "$mode" = failed ]; then
  only=$(cat "$state" 2>/dev/null)
  if [ -z "$only" ]; then
    echo "check.sh: no failed steps recorded by the last call here; run tools/check.sh"
    exit 2
  fi
  echo "check.sh: --failed: only$only; a landing needs a full tools/check.sh ending \"check.sh: ok\""
fi
configs=""
for a in "$@"; do
  case "$a" in --config=*) configs="$configs --config ${a#--config=}" ;; esac
done
memory=""
budget=$(tools/memory_budget.sh)
if [ -n "$budget" ]; then
  memory="--local_resources=memory=$budget"
  echo "check.sh: Bazel's memory budget $budget MiB (tools/memory_budget.sh: the limit less 2,048)"
fi
failed=""
# wants STEP: a full call runs every step; --failed only those recorded.
wants() {
  [ "$mode" = full ] && return 0
  case "$only " in *" $1 "*) return 0 ;; esac
  return 1
}
# step NAME COMMAND...: runs COMMAND if wanted, and records NAME if it fails.
step() {
  s=$1
  shift
  wants "$s" || return 0
  t0=$(date +%s)
  "$@" || failed="$failed $s"
  echo "check.sh: step $s took $(($(date +%s) - t0)) s"
}
# The change touches the plan verifier or the measures it reads (layout_replay, layout_measure).
verifier_changed() {
  git diff --name-only "$(git merge-base origin/main HEAD 2>/dev/null || echo HEAD)" -- \
    'layout/layout_replay.*' 'layout/layout_measure.*' | grep -q .
}

# The steps that need no Bazel build.
step file-purpose python3 -B tools/file_purpose.py
step links python3 -B tools/links.py
# Every C++, Bazel and Python file as its formatter writes it; python3 tools/format.py rewrites those named.
step format python3 -B tools/format.py --check
# Task 450: derived files are the publish job's; a branch that changes one fails here with the command that
# restores it, and each generator whose inputs changed is proved to run in a temporary worktree.
# shellcheck disable=SC2086
step derived python3 -B tools/publish/publish.py check$all

# Said before Bazel starts, and kept for --failed should the call be stopped there.
bazel_steps=no
for s in fast-inventory bazel-test tidy plan-replay-weekly; do wants "$s" && bazel_steps=yes; done
if [ "$bazel_steps" = yes ]; then
  if [ -n "$failed" ]; then
    printf '%s\n' "$failed" > "$state"
    echo "check.sh: failed:$failed (before Bazel; its steps run now; rerun only what failed: $rerun)"
  elif [ "$mode" = full ]; then
    rm -f "$state"
  fi
fi

# Validate the exception list even on machines without delegated cgroups.
step fast-inventory python3 -B tools/fast_budgets.py --check-only --base origin/main

# The steps that build with Bazel. The fast tier is the tests of size small or
# medium; a --test_size_filters given after -- wins.
tier="--test_size_filters=small,medium"
if [ -n "$slow" ]; then
  tier=""
  echo "check.sh: --slow: every test, the large ones included, and the weekly replay after a verifier change"
else
  echo "check.sh: the fast tier (tests of size small or medium); tools/check.sh --slow adds the large tests, CI on main runs them after landing"
fi
# shellcheck disable=SC2086
step bazel-test bazel test $memory $tier "$@" //...
# shellcheck disable=SC2086
step tidy python3 -B tools/tidy.py $scope $configs
# With --slow, a change to the plan verifier or the measures it reads (layout_replay,
# layout_measure) also runs the weekly replay test: a push leaves it out, and
# run 303 broke R21 there unseen until CI's weekly run (task 343). Its first
# build makes every weekly check report (about 37 minutes in a fresh slot).
if [ -n "$slow" ] && wants plan-replay-weekly && { [ "$mode" = failed ] || verifier_changed; }; then
  echo "check.sh: the change touches the plan verifier; running //layout:plan_replay_weekly_test"
  # shellcheck disable=SC2086
  step plan-replay-weekly bazel test $memory "$@" //layout:plan_replay_weekly_test
fi
if [ -n "$failed" ]; then
  printf '%s\n' "$failed" > "$state"
  echo "check.sh: rerun only the steps that failed: $rerun"
  echo "check.sh: failed:$failed"
  exit 1
fi
rm -f "$state"
if [ "$mode" = failed ]; then
  echo "check.sh: the steps that failed pass now:$only; land after a full tools/check.sh ending \"check.sh: ok\""
  exit 0
fi
echo "check.sh: ok"
