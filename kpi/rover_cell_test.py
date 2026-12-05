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
    check(set(kpis) == {"s_per_module", "failures_per_bay", "assumed_s", "changeover_s", "torque_ratio"},
          "rover-cell's KPIs: %s" % sorted(kpis))
    asm = kpis.get("assumed_s", {})
    check([s["id"] for s in asm.get("series", [])] == ["m9", "m8"], "assumed_s's series: %r" % asm.get("series"))
    check(asm.get("tier") == "P1" and asm.get("unit") == "s" and asm.get("better") == "lower",
          "assumed_s: P1, s, lower")
    co = kpis.get("changeover_s", {})
    check([x["id"] for x in co.get("series", [])] == ["9to8", "8to9"], "changeover_s's series")
    check("cycle_s" not in kpis, "cycle_s is still in the manifest")
    spm = kpis.get("s_per_module", {})
    check([s["id"] for s in spm.get("series", [])] == ["mix", "m8", "m9", "bound"],
          "s_per_module's series: %r" % spm.get("series"))
    check([s.get("dashed", False) for s in spm.get("series", [])] == [False, False, False, True],
          "s_per_module: only bound is dashed")
    check(spm.get("tier") == "P0" and spm.get("unit") == "s" and spm.get("better") == "lower",
          "s_per_module: P0, s, lower")
    for words in ("three bays back to back of 8 modules and three of 9", "all 51 modules",
                  "(cycle_s at 8 + cycle_s at 9) / 17"):
        check(words in spm.get("description", ""), "s_per_module's description lacks %r" % words)
    rover = [k for k in json.load(open(os.path.join(KPI, "kpis.json"), encoding="utf-8"))["kpis"]
             if k["program"] == "rover-cell"]
    check(sum(k["timeout_s"] for k in rover) <= 900, "rover-cell's job is no longer cheap")
    extra = []
    prog = os.path.join(ROOT, "rover_cell", "bound", "cycle_bound")
    if os.environ.get("TEST_SRCDIR") and os.access(prog, os.X_OK):
        extra = ["--cycle-bound", prog]   # built by Bazel from this tree (no Bazel in a test)

    # The current tree: the chosen rover-cell version's two types, their figures and bounds,
    # and the mix as the scorecard of the 9-module layout states it.
    with open(os.path.join(ROOT, "rover_cell", "versions.json"), encoding="utf-8") as f:
        chosen = [v for v in json.load(f)["versions"]
                  if v.get("direction") == "rover-cell" and v.get("status") == "chosen"]
    if chosen:
        v = chosen[-1]
        check(isinstance(v.get("m8"), dict), "the chosen version %s carries no 8-module type" % v["id"])
        cards = {}
        for t, entry in (("m9", v), ("m8", v.get("m8") or {})):
            path = os.path.join(ROOT, entry.get("scores", "missing"))
            if not os.path.isfile(path):
                check(False, "%s is not in the test's data: add it and the layout's bound file to "
                      "//rover_cell:kpi_rover_cell_files and //rover_cell/bound:kpi_chosen_bound"
                      % entry.get("scores"))
                return 1
            with open(path, encoding="utf-8") as f:
                cards[t] = json.load(f)
        want = {t: {m["name"]: m["value"] for m in c["measures"]} for t, c in cards.items()}
        got = {}
        for kpi in kpis:
            lines, _ = run(kpis, ROOT, kpi, extra)
            check([o["series"] for o in lines] == [s["id"] for s in kpis[kpi]["series"]],
                  "%s: series in the manifest's order, all of them: %r" % (kpi, lines))
            got.update(by_series(lines))
        c8, c9 = want["m8"]["cycle_s"], want["m9"]["cycle_s"]
        near = lambda a, b, tol=1e-5: a is not None and b is not None and abs(a - b) <= tol
        check(near(got.get(("s_per_module", "m9")), c9 / 9), "m9 %r, scores %r" % (
            got.get(("s_per_module", "m9")), c9))
        check(near(got.get(("s_per_module", "m8")), c8 / 8), "m8 %r, scores %r" % (
            got.get(("s_per_module", "m8")), c8))
        mix = got.get(("s_per_module", "mix"))
        check(near(mix, (c8 + c9) / 17), "mix %r, (c8 + c9) / 17 = %r" % (mix, (c8 + c9) / 17))
        card_mix = {m["name"]: m["value"] for m in cards["m9"].get("mix", {}).get("measures", [])}
        check(near(mix, card_mix.get("s_per_module")), "mix %r, the scorecard's %r" % (
            mix, card_mix.get("s_per_module")))
        b = got.get(("s_per_module", "bound"))
        check(near(b, card_mix.get("s_per_module_bound"), 1e-3), "bound %r, the scorecard's %r" % (
            b, card_mix.get("s_per_module_bound")))
        check(b is not None and mix is not None and 0 < b <= mix, "bound %r, mix %r" % (b, mix))
        f8, f9 = want["m8"]["failures_per_bay"], want["m9"]["failures_per_bay"]
        check(got.get(("failures_per_bay", "m8")) == f8 and got.get(("failures_per_bay", "m9")) == f9,
              "failures_per_bay %r %r" % (got.get(("failures_per_bay", "m8")), got.get(("failures_per_bay", "m9"))))
        check(near(got.get(("failures_per_bay", "mix")), (f8 + f9) / 2), "failures_per_bay mix")
        for t in ("m9", "m8"):
            want_s = cards[t].get("process", {}).get("critical_assumed_s")
            check(want_s is not None and got.get(("assumed_s", t)) == want_s,
                  "assumed_s %s %r, the scores file's %r" % (t, got.get(("assumed_s", t)), want_s))
            check(0 < got.get(("assumed_s", t), 0) <= cards[t]["process"]["span_s"],
                  "assumed_s %s within the bay's span" % t)
        for t in ("m9", "m8"):
            gate = [g for g in cards[t].get("gates", []) if g["name"] == "motor_torque_ratio"]
            check(gate and got.get(("torque_ratio", t)) == gate[0]["figure"]
                  and gate[0]["pass"] == (gate[0]["figure"] <= gate[0]["limit"]),
                  "torque_ratio %s %r, the scores file's gate %r" % (t, got.get(("torque_ratio", t)), gate))
        for series in ("9to8", "8to9"):
            check(near(got.get(("changeover_s", series)), card_mix.get("changeover_s_" + series)),
                  "changeover_s %s %r, the scorecard's %r" % (series, got.get(("changeover_s", series)),
                                                              card_mix.get("changeover_s_" + series)))
        again, _ = run(kpis, ROOT, None, extra)
        check(by_series(again) == got, "the same tree gave other values: %r" % by_series(again))

    # A fixture with both types, each bound file holding its value.
    lines, _ = run(kpis, os.path.join(KPI, "testdata", "both"), "s_per_module")
    check([o["series"] for o in lines] == ["mix", "m8", "m9", "bound"], "fixture both: %r" % lines)
    check(by_series(lines) == {("s_per_module", "mix"): round(899 / 17, 6), ("s_per_module", "m8"): 55.0,
                               ("s_per_module", "m9"): 51.0,
                               ("s_per_module", "bound"): round(412 / 17, 6)},
          "fixture both: %r" % by_series(lines))
    lines, _ = run(kpis, os.path.join(KPI, "testdata", "both"), "failures_per_bay")
    check(by_series(lines) == {("failures_per_bay", "mix"): 0.29, ("failures_per_bay", "m8"): 0.28,
                               ("failures_per_bay", "m9"): 0.3}, "fixture both: %r" % by_series(lines))

    lines, _ = run(kpis, os.path.join(KPI, "testdata", "both"), "assumed_s")
    check(by_series(lines) == {("assumed_s", "m9"): 150.5, ("assumed_s", "m8"): 190.25},
          "fixture both: %r" % by_series(lines))
    check([o["series"] for o in lines] == ["m9", "m8"], "fixture both: assumed_s's order %r" % lines)
    lines, _ = run(kpis, os.path.join(KPI, "testdata", "both"), "changeover_s")
    check(by_series(lines) == {("changeover_s", "9to8"): -2.5, ("changeover_s", "8to9"): 4.25},
          "fixture both: %r" % by_series(lines))
    lines, _ = run(kpis, os.path.join(KPI, "testdata", "chosen"), "changeover_s")
    check(lines == [], "a version without a mixed run printed %r" % lines)

    # A fixture of a version that lacks the 8-module type (every version before task 197),
    # a measure without a value and a bound file holding its value: no mix, no bound, and
    # the type it has.
    lines, _ = run(kpis, os.path.join(KPI, "testdata", "chosen"), "s_per_module")
    check(by_series(lines) == {("s_per_module", "m9"): round(500.5 / 9, 6)},
          "fixture chosen: %r" % by_series(lines))
    notes = [o.get("note", "") for o in lines]
    check(any("v03 fx_cell" in n for n in notes), "fixture chosen: notes %r" % notes)
    lines, _ = run(kpis, os.path.join(KPI, "testdata", "chosen"), "failures_per_bay")
    check(lines == [], "a measure with value null printed %r" % lines)
    lines, _ = run(kpis, os.path.join(KPI, "testdata", "chosen"), "assumed_s")
    check(lines == [], "a scores file without a process block printed %r" % lines)

    # A fixture with no chosen rover-cell version, and a directory with no registry: nothing.
    for tree in ("none", "."):
        lines, p = run(kpis, os.path.join(KPI, "testdata", tree))
        check(lines == [] and p.stdout == "", "fixture %s printed %r" % (tree, p.stdout))

    if failures:
        print("%d failed" % len(failures))
        return 1
    print("rover_cell_test: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
