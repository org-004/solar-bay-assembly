#!/bin/sh
# push.sh BRANCH LOG [PATH ...]: the publish job's commit (task 450); with PATHs, of those paths only (task 506,
# the faults job: tools/publish/faults.py). Run after tools/publish/publish.py run, whose output
# is in LOG, in a checkout of BRANCH's head. Stages only the paths the job owns (publish.py list), and fails when a
# generator wrote anything else (the inventory would be incomplete). Commits them as one commit
# "Publish: <generators> at <short sha of the commit they ran at>", pushes it to BRANCH, and when BRANCH moved
# meanwhile rebases it onto the new head (it touches only derived files, which a branch never changes, so it
# applies) and pushes again; never forced; gives up after 5 tries. Writes sha=<the published head> to
# $GITHUB_OUTPUT when set: the new commit, or the head unchanged when nothing changed.
set -eu
branch=$1
log=$2
cd "$(dirname "$0")/../.."
out=${GITHUB_OUTPUT:-/dev/null}
at=$(git rev-parse --short=7 HEAD)
if [ $# -gt 2 ]; then
  # Task 506: the faults job names its own paths (rover_cell/faults/), which publish.py's inventory does not hold.
  shift 2
  paths=$*
else
  paths=$(python3 -B tools/publish/publish.py list | cut -f2 | sed 's/ (blocks)$//; s/ (entry [^)]*)$//' | sort -u)
fi
# shellcheck disable=SC2086
git add -- $paths
stray=$(git status --porcelain --untracked-files=all | grep -v '^[MAD]  ' || true)
if [ -n "$stray" ]; then
  echo "push.sh: a generator wrote files outside the inventory (tools/publish/publish.py GENERATORS):" >&2
  echo "$stray" >&2
  exit 1
fi
if git diff --cached --quiet; then
  echo "push.sh: every derived file is the tree's at $at; nothing to publish"
  echo "sha=$(git rev-parse HEAD)" >> "$out"
  exit 0
fi
what=$(sed -n 's/^publish: changed: //p' "$log")
[ -n "$what" ] && [ "$what" != nothing ] || what="derived files"
run=""
[ -n "${GITHUB_RUN_ID:-}" ] && run="${GITHUB_SERVER_URL:-https://github.com}/${GITHUB_REPOSITORY:-}/actions/runs/$GITHUB_RUN_ID"
{
  echo "Publish: $what at $at"
  echo
  echo "- Written by tools/publish/publish.py run at $at, the head of $branch when the run started${run:+ ($run)}."
  echo "- Files: $(git diff --cached --name-only | tr '\n' ' ')"
} > "${RUNNER_TEMP:-/tmp}/publish-msg"
git -c user.name="github-actions[bot]" -c user.email="41898282+github-actions[bot]@users.noreply.github.com" \
  commit -q -F "${RUNNER_TEMP:-/tmp}/publish-msg"
try=1
while :; do
  if git push origin "HEAD:refs/heads/$branch"; then
    echo "push.sh: pushed $(git rev-parse --short=7 HEAD) to $branch (try $try)"
    echo "sha=$(git rev-parse HEAD)" >> "$out"
    exit 0
  fi
  if [ "$try" -ge 5 ]; then
    echo "push.sh: $branch kept moving; gave up after $try tries, nothing published" >&2
    exit 1
  fi
  sleep $((try * 10))
  git fetch -q origin "$branch"
  if ! git -c user.name="github-actions[bot]" -c user.email="41898282+github-actions[bot]@users.noreply.github.com" \
      rebase -q "origin/$branch"; then
    git rebase --abort || true
    echo "push.sh: $branch moved and changed a derived file this commit changes; nothing published" >&2
    exit 1
  fi
  echo "push.sh: $branch moved; rebased onto $(git rev-parse --short=7 "origin/$branch")"
  try=$((try + 1))
done
