#!/usr/bin/env python3
"""ci_red: when CI goes red, say which tests failed and which commits it covers (task 451).

tools/check.sh runs only the fast tier by default; the slow tier (size "large" and
"enormous" tests, the weekly replay) is checked on main by CI after a change lands,
and the manager mends a red main. CI's check job runs this after a failed step:

    python3 -B tools/ci_red.py bazel-test.log

It reads Bazel's output and prints:

  - each failed test (FAILED, TIMEOUT, NO STATUS, INCOMPLETE, FAILED TO BUILD), or
    the first build errors when no test result was reached;
  - on a push to main, the last green CI run on main and the commits since it,
    newest first: CI coalesces pushes that wait (one run waits, the newer push
    replaces it), so a red run may cover several landed commits.

The same text goes to the job's summary ($GITHUB_STEP_SUMMARY) and one ::error
annotation names the failed tests and the range, so it shows on the run's page and
in the check run's annotations. It exits 0: the step that failed already failed the
job. The GitHub part needs gh and GH_TOKEN (actions: read, contents: read); without
them the range is left out and said so.
"""

import json
import os
import re
import subprocess
import sys

# Bazel's per-test summary lines, e.g. "//layout:foo_test   FAILED in 12.3s".
RESULT = re.compile(r"^(//\S+)\s+(FAILED TO BUILD|FAILED|TIMEOUT|NO STATUS|INCOMPLETE)\b")
ERROR = re.compile(r"^ERROR: ")


def failed_tests(lines):
    """[(label, status)] of the tests Bazel reported as not passing, in order, once each."""
    seen = {}
    for line in lines:
        m = RESULT.match(line.strip())
        if m and m.group(1) not in seen:
            seen[m.group(1)] = m.group(2)
    return list(seen.items())


def build_errors(lines, limit=5):
    """The first ERROR lines, for a run that failed before any test result."""
    return [l.rstrip() for l in lines if ERROR.match(l)][:limit]


def gh_json(path):
    out = subprocess.run(
        ["gh", "api", path], check=True, capture_output=True, text=True, timeout=120
    ).stdout
    return json.loads(out)


def last_green(repo, workflow, head_sha):
    """The newest successful run of the workflow on main other than this commit's."""
    runs = gh_json(
        f"repos/{repo}/actions/workflows/{workflow}/runs?branch=main&status=success&per_page=20"
    )["workflow_runs"]
    for r in runs:
        if r["head_sha"] != head_sha:
            return r
    return None


def commit_range(repo, base, head):
    """Commits in base..head, newest first, as (sha, subject); None if head is not after base."""
    cmp = gh_json(f"repos/{repo}/compare/{base}...{head}")
    if cmp.get("status") not in ("ahead", "diverged"):
        return None
    commits = [(c["sha"], c["commit"]["message"].splitlines()[0]) for c in cmp["commits"]]
    return list(reversed(commits))


def report(lines, env):
    """The report's lines and its one-line annotation."""
    out = []
    failed = failed_tests(lines)
    if failed:
        out.append(f"Failed tests ({len(failed)}):")
        out += [f"  {label}  {status}" for label, status in failed]
        what = ", ".join(label for label, _ in failed)
    else:
        errors = build_errors(lines)
        if errors:
            out.append("No test result failed; the build did:")
            out += ["  " + e for e in errors]
            what = "the build"
        else:
            out.append("No test or build failed in Bazel's output; see the failed step.")
            what = "a step other than the tests"
    head = env.get("GITHUB_SHA", "")
    repo = env.get("GITHUB_REPOSITORY", "")
    span = ""
    if env.get("GITHUB_REF") == "refs/heads/main" and repo and head:
        try:
            green = last_green(repo, env.get("CI_WORKFLOW", "ci.yml"), head)
            if green is None:
                out.append("No green CI run on main found in the last 20.")
            else:
                base = green["head_sha"]
                commits = commit_range(repo, base, head)
                out.append(f"Last green run on main: {base[:10]} ({green['html_url']}).")
                if commits is None:
                    out.append(f"{head[:10]} is not after it (a newer commit went green first).")
                else:
                    span = f"{base[:10]}..{head[:10]} ({len(commits)} commits)"
                    out.append(
                        f"Commits since it, newest first ({len(commits)}), {base[:10]}..{head[:10]}:"
                    )
                    out += [f"  {sha[:10]} {subject}" for sha, subject in commits]
        except (OSError, subprocess.SubprocessError, ValueError, KeyError) as e:
            out.append(f"The range since the last green run is unknown: {e}")
    title = f"Red: {what}" + (f"; commits since the last green run: {span}" if span else "")
    return out, title


def main(argv):
    if len(argv) != 2:
        print("usage: tools/ci_red.py BAZEL_OUTPUT_LOG", file=sys.stderr)
        return 2
    try:
        with open(argv[1], errors="replace") as f:
            lines = f.readlines()
    except OSError as e:
        lines = []
        print(f"ci_red: no Bazel output ({e})")
    out, title = report(lines, os.environ)
    print("\n".join(out))
    # An annotation is one line; GitHub cuts it near 64 KB, far above a list of tests.
    print(f"::error title=CI red::{title}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a") as f:
            f.write("## CI red\n\n```\n" + "\n".join(out) + "\n```\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
