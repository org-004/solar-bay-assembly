#!/bin/sh
# ci.sh
#
# The one entry point of the repository's architecture checks, for CI and for
# an agent before it hands work over. It runs, in this order,
#
#   1. tools/architecture/measure.sh --check   the documents, the dependency
#                                              rules and the figures against
#                                              docs/architecture/baseline.txt;
#   2. tools/architecture/tidy.sh              clang-tidy (ADR 0027): by default
#                                              over the units the change
#                                              against origin/main (or
#                                              --base REV) reaches: each
#                                              changed .cc and each .cc that
#                                              includes a changed header, held
#                                              file by file against
#                                              docs/architecture/tidy_places.txt;
#                                              nothing when no such unit. With
#                                              --all (or --tidy) over every
#                                              unit against the T lines of
#                                              docs/architecture/baseline.txt.
#                                              --no-tidy or TIDY=0 skips it.
#   3. tools/evolution/pages.py check          the pages of the directions,
#                                              their charts and the README's
#                                              results are what pages.py writes
#                                              from versions/versions.json and
#                                              scores/ (ADR 0023);
#   4. tools/architecture/deps_test.py         the dependency rules refuse a
#                                              wrong include or Bazel dep
#                                              between a program's directory,
#                                              interfaces/ and src/, each made
#                                              in a temporary copy (ADR 0026).
#
# The second step makes, when it has units to read, the headers clang-tidy
# reads in Bazel's output base first (tidy.sh --prepare). When the change
# cannot be computed (a shallow clone, no origin/main) the step fails and
# says to use --all. On a GitHub Actions runner without clang-tidy, the step
# is reported as skipped: CI's file must install clang-tidy-18 and fetch the
# history (ADR 0027 says how), and this run could not change that file.
#
# Every step runs even when an earlier one fails, so that one run shows everything.
# Each step's name is printed on standard output as "== step N: ..." before
# it, and "== N: ok" or "== N: FAILED (exit C)" after it; the last line is
# "ci.sh: ok" or "ci.sh: FAILED: <the steps>".
#
# Needs: git and Python 3. When clang-tidy has units to read, also Bazel through Bazelisk (the
# repository's .bazelversion names the version) and clang-tidy 18 (Debian:
# clang-tidy; Ubuntu: clang-tidy-18). The environment variables BAZEL (Bazel's command,
# with its startup options, default bazel) and CLANG_TIDY (default
# clang-tidy-18) are passed on to the tools. Nothing is written into the
# checkout.
#
# Exit codes: 0 every step passed; 1 a step failed.
cd "$(dirname "$0")/../.." || exit 2
here=tools/architecture
failed=
tidy=${TIDY:-changed}
base=origin/main
while [ $# -gt 0 ]; do
    case "$1" in
        --all|--tidy) tidy=1 ;;
        --no-tidy) tidy=0 ;;
        --base)
            [ $# -ge 2 ] || { echo "ci.sh: --base needs a revision" >&2; exit 2; }
            base=$2; shift ;;
        *) echo "ci.sh: unknown argument: $1 (--all, --tidy, --no-tidy, --base REV)" >&2; exit 2 ;;
    esac
    shift
done

echo "== step 1: measure.sh --check (documents, dependency rules, figures)"
"$here/measure.sh" --check
rc=$?
if [ $rc -eq 0 ]; then
    echo "== 1: ok"
else
    echo "== 1: FAILED (exit $rc)"
    failed="$failed measure.sh"
fi

echo "== step 2: tidy.sh (clang-tidy over what the change reaches; --all: every unit)"
if [ "$tidy" = 0 ]; then
    echo "== 2: skipped (--no-tidy or TIDY=0)"
elif [ "${GITHUB_ACTIONS:-}" = true ] && ! command -v "${CLANG_TIDY:-clang-tidy-18}" >/dev/null 2>&1; then
    echo "== 2: skipped (this CI runner has no clang-tidy; ADR 0027 gives the change to CI's file)"
else
    if [ "$tidy" = 1 ]; then
        "$here/tidy.sh" --prepare
    else
        "$here/tidy.sh" --prepare --changed "$base"
    fi
    rc=$?
    if [ $rc -eq 0 ]; then
        echo "== 2: ok"
    else
        echo "== 2: FAILED (exit $rc)"
        failed="$failed tidy.sh"
    fi
fi

echo "== step 3: pages.py check (direction pages, charts, the README's results)"
python3 -B tools/evolution/pages.py check
rc=$?
if [ $rc -eq 0 ]; then
    echo "== 3: ok"
else
    echo "== 3: FAILED (exit $rc)"
    failed="$failed pages.py"
fi

echo "== step 4: deps_test.py (the rules refuse a wrong dependency between directories)"
python3 -B "$here/deps_test.py"
rc=$?
if [ $rc -eq 0 ]; then
    echo "== 4: ok"
else
    echo "== 4: FAILED (exit $rc)"
    failed="$failed deps_test.py"
fi

if [ -z "$failed" ]; then
    echo "ci.sh: ok"
    exit 0
fi
echo "ci.sh: FAILED:$failed"
exit 1
