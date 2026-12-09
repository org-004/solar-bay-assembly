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
#    match versions.json (tools/evolution/pages.py check); 5. the record of how the design
#    improves by itself matches the tree and the ledger (site/improvement/improvement.py
#    --check, task 354; it reads git's history), and the estimate of a new module or tracker from
#    analogous changes (site/improvement/new_part.py --check, task 384); the cost of one working system
#    (docs/site-cost/site_cost.py --check, task 366); the after-hours case "If the Secretary agreed"
#    (site/site_cell_window.py --check, task 393); the figure tables of site/README.md
#    (site/site_figures.py --check, task 399); 6. after a change to the plan
#    verifier, //layout:plan_replay_weekly_test (task 343). Every step runs; the last
#    line is "check.sh: ok" or names the steps that failed.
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
if [ "$1" = "--all" ]; then scope="--all"; shift; fi
[ "$1" = "--" ] && shift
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
# shellcheck disable=SC2086
bazel test $memory "$@" //... || failed="$failed bazel-test"
# shellcheck disable=SC2086
python3 -B tools/tidy.py $scope $configs || failed="$failed tidy"
# A change to the plan verifier or the measures it reads (layout_replay,
# layout_measure) also runs the weekly replay test: a push leaves it out, and
# run 303 broke R21 there unseen until CI's weekly run (task 343). Its first
# build makes every weekly check report (about 37 minutes in a fresh slot).
if git diff --name-only "$(git merge-base origin/main HEAD 2>/dev/null || echo HEAD)" -- \
    'layout/layout_replay.*' 'layout/layout_measure.*' | grep -q .; then
  echo "check.sh: the change touches the plan verifier; running //layout:plan_replay_weekly_test"
  # shellcheck disable=SC2086
  bazel test $memory "$@" //layout:plan_replay_weekly_test || failed="$failed plan-replay-weekly"
fi
python3 -B tools/links.py || failed="$failed links"
python3 -B tools/evolution/pages.py check || failed="$failed pages"
python3 -B site/improvement/improvement.py --check || failed="$failed improvement"
python3 -B site/improvement/new_part.py --check || failed="$failed new-part"
# The cost of one working system (docs/site-cost, task 366) runs the site model (about a minute) and
# fails when a figure it reads has moved and its README's output or summary bullets (task 403) are stale:
# site_cost.py --write.
python3 -B -I docs/site-cost/site_cost.py --check > /dev/null || failed="$failed site-cost"
# The labelled after-hours case (task 389, landed by 393) runs its cases (about 90 s) and fails when its
# output or site/README.md's section "If the Secretary agreed" is stale: rerun site_cell_window.py --write.
python3 -B site/site_cell_window.py --check || failed="$failed site-cell-window"
# The figure tables of site/README.md (task 399; the crew, Benban and assumptions prose since task 403) fail
# when an output in docs/site-figures/ was run at other inputs than the tree's (a fingerprint, a few seconds) or a table is not its output's: site_figures.py --run.
python3 -B site/site_figures.py --check || failed="$failed site-figures"
if [ -n "$failed" ]; then
  echo "check.sh: failed:$failed"
  exit 1
fi
echo "check.sh: ok"
