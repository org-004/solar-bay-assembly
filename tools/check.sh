#!/bin/sh
# What an engineer runs before landing:
#
#   tools/check.sh [--all] [-- BAZEL_TEST_OPTIONS...]     e.g. tools/check.sh -- --config=agent
#   tools/check.sh --failed [-- BAZEL_TEST_OPTIONS...]    only the steps the last call failed
#
# --all: clang-tidy over every unit, not only those the change reaches, and the site models run in full
# (site_cost.py and site_cell_window.py --check --full) even when their fingerprints match.
#
# The steps that need no Bazel build run first, so that a stale record fails in
# minutes (task 435): 1. the links of the READMEs (tools/links.py); 2. the
# generated pages match versions.json (tools/evolution/pages.py check); 3. the
# record of how the design improves by itself matches the tree and the ledger
# (site/improvement/improvement.py --check, task 354; it reads git's history),
# and the estimate of a new module or tracker from analogous changes
# (site/improvement/new_part.py --check, task 384); the cost of one working system
# (docs/site-cost/site_cost.py --check, task 366); the after-hours case "If the Secretary agreed"
# (site/site_cell_window.py --check, task 393); the figure tables of site/README.md
# (site/site_figures.py --check, task 399). If any of them failed, a line
# "check.sh: failed: <steps> (before Bazel; ...)" says so before Bazel starts.
# Then 4. bazel test //... with the options given (Bazel's cache skips what the
# change does not touch); 5. clang-tidy over the units the change against
# origin/main reaches (tools/tidy.py, with the same --config options); 6. after
# a change to the plan verifier, //layout:plan_replay_weekly_test (task 343).
# Every step runs; the last line is "check.sh: ok" or "check.sh: failed: <steps>".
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
full=""
mode=full
while :; do
  case "$1" in
    --all) scope="--all"; all=" --all"; full="--full"; shift ;;
    --failed) mode=failed; shift ;;
    *) break ;;
  esac
done
[ "$1" = "--" ] && shift
rerun="tools/check.sh --failed$all${*:+ -- $*}"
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
  "$@" || failed="$failed $s"
}
# The cost of one working system (docs/site-cost, task 366) runs the site model (about a minute) and
# fails when a figure it reads has moved and its README's output or summary bullets (task 403) are stale:
# site_cost.py --write. Since task 440 it runs the model only when the fingerprint of what it reads is not
# the one stamped by its last --write (docs/site-cost/fingerprint.json), or under --all ($full).
site_cost() { python3 -B -I docs/site-cost/site_cost.py --check $full > /dev/null; }
# The change touches the plan verifier or the measures it reads (layout_replay, layout_measure).
verifier_changed() {
  git diff --name-only "$(git merge-base origin/main HEAD 2>/dev/null || echo HEAD)" -- \
    'layout/layout_replay.*' 'layout/layout_measure.*' | grep -q .
}

# The steps that need no Bazel build.
step links python3 -B tools/links.py
step pages python3 -B tools/evolution/pages.py check
step improvement python3 -B site/improvement/improvement.py --check
step new-part python3 -B site/improvement/new_part.py --check
step site-cost site_cost
# The labelled after-hours case (task 389, landed by 393) runs its cases (about 90 s) and fails when its
# output or site/README.md's section "If the Secretary agreed" is stale: rerun site_cell_window.py --write.
# Task 440: the cases run only when the fingerprint of what they read is not the one stamped by the last
# --write (docs/site-cell-window/fingerprint.json), or under --all ($full); a few seconds otherwise.
step site-cell-window python3 -B site/site_cell_window.py --check $full
# The figure tables of site/README.md (task 399; the crew, Benban and assumptions prose since task 403) fail
# when an output in docs/site-figures/ was run at other inputs than the tree's (a fingerprint, a few seconds) or a table is not its output's: site_figures.py --run.
step site-figures python3 -B site/site_figures.py --check

# Said before Bazel starts, and kept for --failed should the call be stopped there.
bazel_steps=no
for s in bazel-test tidy plan-replay-weekly; do wants "$s" && bazel_steps=yes; done
if [ "$bazel_steps" = yes ]; then
  if [ -n "$failed" ]; then
    printf '%s\n' "$failed" > "$state"
    echo "check.sh: failed:$failed (before Bazel; its steps run now; rerun only what failed: $rerun)"
  elif [ "$mode" = full ]; then
    rm -f "$state"
  fi
fi

# The steps that build with Bazel.
# shellcheck disable=SC2086
step bazel-test bazel test $memory "$@" //...
# shellcheck disable=SC2086
step tidy python3 -B tools/tidy.py $scope $configs
# A change to the plan verifier or the measures it reads (layout_replay,
# layout_measure) also runs the weekly replay test: a push leaves it out, and
# run 303 broke R21 there unseen until CI's weekly run (task 343). Its first
# build makes every weekly check report (about 37 minutes in a fresh slot).
if wants plan-replay-weekly && { [ "$mode" = failed ] || verifier_changed; }; then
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
