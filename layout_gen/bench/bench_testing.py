"""bench_testing.py: what the benchmark's tests share (not a test itself).

A test runs from the runfiles tree, whose root holds rover_cell/layouts/ and
layout_gen/bench/ as the repository does; outside Bazel, from the repository's
root. Failures are counted and the test exits 1 if any.
"""

import copy
import json
import os
import sys
import tempfile
import traceback

import conform
import harness

ROOT = os.getcwd()
BENCH = os.path.join(ROOT, "layout_gen", "bench")
SETS = os.path.join(BENCH, "sets_1")
PY = sys.executable or "python3"


def tmpdir():
    return tempfile.mkdtemp(dir=os.environ.get("TEST_TMPDIR"))


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def public_set(set_id):
    """A committed constraint-set/1 set (sets_1/), e.g. rv_000."""
    return load(os.path.join(SETS, set_id + ".json"))


def as_committed(name):
    return copy.deepcopy(load(os.path.join(ROOT, "rover_cell", "layouts", name + ".json")))


def reaching(lay):
    """The layout with each tool's last box extended to end at its working
    point, as the harness requires (R8, run 103): the committed rover
    layouts have their gripper's cups 1 mm short (0.299 of 0.300)."""
    conform.reach_working_points(lay)
    return lay


def layout(name):
    """A committed layout made to pass the harness's tool reach (reaching)."""
    return reaching(as_committed(name))


def stub_checker():
    return harness.CommandChecker([PY, os.path.join(BENCH, "stub_checker.py")])


def copy_generator(layout_obj, sidecar=None):
    """A generator command that writes the given layout and sidecar."""
    d = tmpdir()
    with open(os.path.join(d, "layout.json"), "w", encoding="utf-8") as f:
        json.dump(layout_obj, f, indent=2)
    with open(os.path.join(d, "generator.json"), "w", encoding="utf-8") as f:
        json.dump(sidecar or {"dollars": 0.0, "checker_calls": 0}, f)
    script = os.path.join(d, "gen.py")
    with open(script, "w", encoding="utf-8") as f:
        f.write("import shutil, sys\nout = sys.argv[1]\n"
                "shutil.copy(%r, out + '/layout.json')\n"
                "shutil.copy(%r, out + '/generator.json')\n"
                % (os.path.join(d, "layout.json"), os.path.join(d, "generator.json")))
    return "%s %s {out}" % (PY, script)


def score_set(cs, generator, checker=None, cap_s=harness.CAP_S, witnesses=None):
    """The harness's row for one set; the set is written to a file first."""
    d = tmpdir()
    path = os.path.join(d, cs["id"] + ".json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(cs, f, indent=2)
    return harness.score_set(cs, path, generator, os.path.join(d, "run"),
                             checker or stub_checker(), "test", ROOT, cap_s, witnesses or {})


def run(tests):
    failed = 0
    for t in tests:
        try:
            t()
            print("PASS %s" % t.__name__)
        except Exception:  # noqa: BLE001 - a test's failure of any kind is reported
            failed += 1
            print("FAIL %s" % t.__name__)
            traceback.print_exc()
    print("%d of %d passed" % (len(tests) - failed, len(tests)))
    return 1 if failed else 0
