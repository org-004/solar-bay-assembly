"""kpi/rover_cell.py on the current tree and on fixtures: every line it prints
keeps the interface of kpi/README.md (a JSON object with kpi, series, value and
an optional note under 120 characters; the kpi and series named in
kpi/kpis.json), and the figures are the scorecard's and the bound's.

Run by Bazel (//kpi:rover_cell_test) in the runfiles tree, which holds the
files the command reads at the current commit and cycle_bound built from it;
or by hand from the repository's root: python3 kpi/rover_cell_test.py (then
the bound is built with Bazel, as org runs the command).
"""

import json
import math
import os
import subprocess
import sys

ROOT = os.getcwd()
KPI = os.path.join(ROOT, "kpi")
FIELDS = {"program": str, "id": str, "name": str, "unit": str, "better": str, "tier": str,
          "description": str, "series": list, "command": list, "paths": list,
          "timeout_s": (int, float)}
failures = []


def check(ok, what):
    if not ok:
        failures.append(what)
        print("FAIL: " + what)


def manifest():
    with open(os.path.join(KPI, "kpis.json"), encoding="utf-8") as f:
        kpis = json.load(f)["kpis"]
    seen = set()
    for k in kpis:
        for field, kind in FIELDS.items():
            check(isinstance(k.get(field), kind), "%s: %s is not %s" % (k.get("id"), field, kind))
        check((k["program"], k["id"]) not in seen, "%s: id twice in %s" % (k["id"], k["program"]))
        seen.add((k["program"], k["id"]))
        check(k["better"] in ("lower", "higher"), "%s: better %r" % (k["id"], k["better"]))
        check(k["tier"] in ("P0", "P1", "P2"), "%s: tier %r" % (k["id"], k["tier"]))
        for s in k["series"]:
            check(isinstance(s.get("id"), str) and isinstance(s.get("name"), str)
                  and isinstance(s.get("dashed", False), bool), "%s: series %r" % (k["id"], s))
        check(all(isinstance(a, str) for a in k["command"]), "%s: command" % k["id"])
        check(k["timeout_s"] > 0, "%s: timeout_s" % k["id"])
    return {k["id"]: k for k in kpis if k["program"] == "rover-cell"}


def run(kpis, tree, kpi=None, extra=()):
    """The lines of the manifest's command for kpi (all of rover_cell.py's
    KPIs when None) on tree, each checked against the interface."""
    argv = list(kpis[kpi]["command"]) if kpi else ["python3", "kpi/rover_cell.py"]
    argv[0] = sys.executable
    p = subprocess.run(argv + list(extra) + [tree], cwd=ROOT, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, text=True)
    check(p.returncode == 0, "exit %d on %s: %s" % (p.returncode, tree, p.stderr[-400:]))
    out = []
    for line in p.stdout.splitlines():
        obj = json.loads(line)
        check(isinstance(obj, dict), "not an object: " + line)
        check(set(obj) <= {"kpi", "series", "value", "note"} and {"kpi", "series", "value"} <= set(obj),
              "fields: " + line)
        k = kpis.get(obj["kpi"])
        check(k is not None, "kpi not in the manifest: " + line)
        check(kpi in (None, obj["kpi"]), "a line of another kpi than %s: %s" % (kpi, line))
        if k:
            check(obj["series"] in [s["id"] for s in k["series"]], "series not the kpi's: " + line)
        v = obj["value"]
        check(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v),
              "value not a finite number: " + line)
        check(isinstance(obj.get("note", ""), str) and len(obj.get("note", "")) < 120,
              "note: " + line)
        out.append(obj)
    return out, p


def by_series(lines):
    return {(o["kpi"], o["series"]): o["value"] for o in lines}


def main():
    kpis = manifest()
    check(set(kpis) == {"cycle_s", "failures_per_bay"}, "rover-cell's KPIs: %s" % sorted(kpis))
    extra = []
    prog = os.path.join(ROOT, "rover_cell", "bound", "cycle_bound")
    if os.environ.get("TEST_SRCDIR") and os.access(prog, os.X_OK):
        extra = ["--cycle-bound", prog]   # built by Bazel from this tree (no Bazel in a test)

    # The current tree: the chosen rover-cell version's figures and its bound.
    with open(os.path.join(ROOT, "rover_cell", "versions.json"), encoding="utf-8") as f:
        chosen = [v for v in json.load(f)["versions"]
                  if v.get("direction") == "rover-cell" and v.get("status") == "chosen"]
    if chosen:
        scores_path = os.path.join(ROOT, chosen[-1]["scores"])
        if not os.path.isfile(scores_path):
            check(False, "%s is not in the test's data: add it and the layout's bound file to "
                  "//rover_cell:kpi_rover_cell_files and //rover_cell/bound:kpi_chosen_bound"
                  % chosen[-1]["scores"])
            return 1
        with open(scores_path, encoding="utf-8") as f:
            want = {m["name"]: m["value"] for m in json.load(f)["measures"]}
        got = {}
        for kpi in kpis:
            lines, _ = run(kpis, ROOT, kpi, extra)
            got.update(by_series(lines))
        check(got.get(("cycle_s", "chosen")) == want["cycle_s"], "cycle_s chosen %r, scores %r" % (
            got.get(("cycle_s", "chosen")), want["cycle_s"]))
        check(got.get(("failures_per_bay", "chosen")) == want["failures_per_bay"],
              "failures_per_bay %r" % got.get(("failures_per_bay", "chosen")))
        b = got.get(("cycle_s", "bound"))
        check(b is not None and 0 < b <= want["cycle_s"], "bound %r, cycle_s %r" % (b, want["cycle_s"]))
        again, _ = run(kpis, ROOT, None, extra)
        check(by_series(again) == got, "the same tree gave other values: %r" % by_series(again))

    # A fixture with a chosen version, a measure without a value and a bound file holding its value.
    lines, _ = run(kpis, os.path.join(KPI, "testdata", "chosen"))
    check(by_series(lines) == {("cycle_s", "chosen"): 500.5, ("cycle_s", "bound"): 250.25},
          "fixture chosen: %r" % by_series(lines))
    notes = [o.get("note", "") for o in lines]
    check(any("v03 fx_cell" in n for n in notes), "fixture chosen: notes %r" % notes)
    lines, _ = run(kpis, os.path.join(KPI, "testdata", "chosen"), "failures_per_bay")
    check(lines == [], "a measure with value null printed %r" % lines)

    # A fixture with no chosen rover-cell version, and a directory with no registry: nothing.
    for tree in ("none", "."):
        lines, p = run(kpis, os.path.join(KPI, "testdata", tree))
        check(lines == [] and p.stdout == "", "fixture %s printed %r" % (tree, p.stdout))

    # layout_gen.py on a tree without the benchmark: nothing, exit 0.
    p = subprocess.run([sys.executable, "kpi/layout_gen.py", os.path.join(KPI, "testdata", "none")],
                       cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    check(p.returncode == 0 and p.stdout == "", "layout_gen.py without a benchmark: %d %r" % (
        p.returncode, p.stdout))

    if failures:
        print("%d failed" % len(failures))
        return 1
    print("rover_cell_test: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
