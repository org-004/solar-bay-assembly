#!/usr/bin/env python3
"""tools/check.sh [--all] [--base REV] [-- BAZEL_TEST_OPTIONS...]

The one command an engineer runs before landing (ADR 0027). It checks the
change against REV (default origin/main; run `git fetch origin` first): every
file that differs between the merge base of HEAD with REV and the working
tree, committed, staged, unstaged or untracked.

  1. Tests. The Bazel targets the change can affect, by Bazel's own graph
     (`bazel query "rdeps(//..., <changed files>)"`, the rules of
     tools/architecture/affected.py), are built and their tests run:
     `bazel test --config=opt <targets>`. When no target can be affected
     (a change to documents that no rule reads, to a tool's script), nothing
     is built or run.
  2. The architecture checks, tools/architecture/ci.sh --base REV, whose
     second step runs clang-tidy over the changed .cc files and the .cc files
     that include a changed header, and nothing when there is none.

Before it runs anything it prints what it chose and why: each changed file
and what it reaches, the tests, the clang-tidy units. With --all it runs
everything: `bazel test --config=opt //...` (the gate included) and
`ci.sh --all` (clang-tidy over every unit against the T lines of
docs/architecture/baseline.txt).

When the affected set cannot be computed (a shallow clone, no REV here, a
failing `bazel query`), it fails and says to use --all: a check that passes
on what it could not see would mean nothing.

Options after -- go to `bazel test` (for example --config=agent or
--jobs=3 --local_resources=cpu=3). The environment variables BAZEL and
CLANG_TIDY are passed on as tidy.sh describes. Prints "check.sh: ok" or
"check.sh: FAILED: <steps>" last, with the wall time. Exit status 0 ok,
1 a step failed or the set could not be computed, 2 bad usage.
"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import affected  # noqa: E402


def say(msg):
    print(msg)
    sys.stdout.flush()


def run(cmd):
    say("$ " + " ".join(cmd))
    return subprocess.run(cmd, cwd=ROOT).returncode


def main(argv):
    start = time.monotonic()
    base, everything, extra = affected.DEFAULT_BASE, False, []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--all":
            everything = True
        elif a == "--base" and i + 1 < len(argv):
            base = argv[i + 1]
            i += 1
        elif a == "--":
            extra = argv[i + 1:]
            break
        elif a in ("-h", "--help"):
            print(__doc__)
            return 0
        else:
            sys.stderr.write("check.sh: unknown argument %s\n%s" % (a, __doc__))
            return 2
        i += 1
    bazel = affected.bazel_cmd()
    failed = []

    if everything:
        say("check.sh: --all: every test (the gate included) and clang-tidy over every unit")
        rc = run(bazel + ["test", "--config=opt"] + extra + ["//..."])
        if rc != 0:
            failed.append("tests")
        rc = run(["tools/architecture/ci.sh", "--all"])
    else:
        try:
            c = affected.changed(base)
            say("check.sh: against %s (merge base %s): %d files changed"
                % (base, c.merge_base[:12], len(c.files)))
            labels, reasons = affected.targets(c)
            for f, why in reasons:
                say("  %s: %s" % (f, why))
            if labels is None:
                tests, build = ["//..."], []
                say("tests: every test (//...)")
            else:
                tests = affected.tests_of(labels)
                build = sorted(set(labels) - set(tests))
                total = len(affected.bazel_query("tests(//...)"))
                say("tests: %d of %d can be affected (bazel query rdeps)%s"
                    % (len(tests), total, ":" if tests else "; no test is needed"))
                for t in tests:
                    say("  " + t)
                if build:
                    say("other targets to build: %d" % len(build))
        except affected.Unknown as e:
            say("check.sh: the affected set cannot be computed: %s." % e)
            say("check.sh: FAILED: use tools/check.sh --all, which runs everything")
            return 1
        if tests or build:
            # bazel test builds the other targets as well; with no test among
            # them it would refuse, so they are built alone.
            verb = "test" if tests else "build"
            rc = run(bazel + [verb, "--config=opt"] + extra + ["--"] + tests + build)
            if rc != 0:
                failed.append("tests")
        else:
            say("== tests: none run, none built")
        rc = run(["tools/architecture/ci.sh", "--base", base])
    if rc != 0:
        failed.append("ci.sh")
    took = time.monotonic() - start
    if failed:
        say("check.sh: FAILED: %s (%.0f s)" % (" ".join(failed), took))
        return 1
    say("check.sh: ok (%.0f s)" % took)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
