#!/bin/sh
# ci.sh
#
# The one entry point of the repository's architecture checks, for CI and for
# an agent before it hands work over. It runs, in this order,
#
#   1. tools/architecture/measure.sh --check   the documents, the dependency
#                                              rules and the figures against
#                                              docs/architecture/baseline.txt;
#   2. tools/architecture/tidy.sh              clang-tidy over every file of
#                                              src/ and tests/ against the
#                                              same baseline. OFF by default
#                                              (ADR 0025): it runs only with
#                                              --tidy or TIDY=1, and is
#                                              otherwise reported as skipped.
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
# Before the second step, when it runs, it makes sure that the headers clang-tidy reads are
# in Bazel's output base: the outside libraries' headers (Eigen, MuJoCo,
# GLFW, Boost, OMPL, ...) and the headers that a rule generates (OMPL's
# config.h). The command is
#   bazel build --config=opt --output_groups=compilation_prerequisites_INTERNAL_ //...
# which fetches the libraries and makes those files but compiles nothing, so
# MuJoCo and OMPL are not built. Its failure is reported and the checks run
# anyway; a header it did not provide then shows up as a unit that does not
# parse.
#
# Every step runs even when an earlier one fails, so that one run shows everything.
# Each step's name is printed on standard output as "== step N: ..." before
# it, and "== N: ok" or "== N: FAILED (exit C)" after it; the last line is
# "ci.sh: ok" or "ci.sh: FAILED: <the steps>".
#
# Needs: git and Python 3. With --tidy also Bazel through Bazelisk (the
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
tidy=${TIDY:-0}
for arg in "$@"; do
    case "$arg" in
        --tidy) tidy=1 ;;
        *) echo "ci.sh: unknown argument: $arg (the only one is --tidy)" >&2; exit 2 ;;
    esac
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

echo "== step 2: tidy.sh (headers of the outside libraries, then clang-tidy)"
if [ "$tidy" != 1 ]; then
    echo "== 2: skipped (clang-tidy is off by default, ADR 0025; ci.sh --tidy runs it)"
else
    # $BAZEL is not quoted on purpose: it may carry startup options.
    ${BAZEL:-bazel} build --config=opt \
        --output_groups=compilation_prerequisites_INTERNAL_ //...
    rc=$?
    if [ $rc -ne 0 ]; then
        echo "== 2: the headers of the outside libraries could not be made (exit $rc)"
    fi
    "$here/tidy.sh"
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
