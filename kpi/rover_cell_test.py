"""kpi/rover_cell.py on the current tree and on fixtures: every line it prints
keeps the interface of kpi/README.md (a JSON object with kpi, series, value and
an optional note under 120 characters; the kpi and series named in
kpi/kpis.json), each KPI is one number over the bay sizes of the test set, and
the figures are the scorecards'.

Run by Bazel (//kpi:rover_cell_test) in the runfiles tree, which holds the
files the command reads at the current commit; or by hand from the
repository's root: python3 kpi/rover_cell_test.py.
"""

import json
import math
import os
import re
import subprocess
import sys

ROOT = os.getcwd()
KPI = os.path.join(ROOT, "kpi")
FIELDS = {
    "program": str,
    "id": str,
    "name": str,
    "unit": str,
    "better": str,
    "tier": str,
    "description": str,
    "series": list,
    "command": list,
    "paths": list,
    "timeout_s": (int, float),
}
failures = []
# What a dashboard reader should never meet in a KPI's name or description: a path, a file,
# a code identifier, a task or a run (the owner, 2026-12-07: written for someone outside the
# implementation; the definition for engineers is kpi/README.md and the scripts).
PLUMBING = re.compile(
    r"/|\.(?:json|py|cc|h|txt|md)\b|\w_\w|\b(?:task|run|turn)s? \d+|\b[0-9a-f]{7,40}\b",
    re.IGNORECASE,
)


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
            check(
                isinstance(s.get("id"), str)
                and isinstance(s.get("name"), str)
                and isinstance(s.get("dashed", False), bool),
                "%s: series %r" % (k["id"], s),
            )
        check(all(isinstance(a, str) for a in k["command"]), "%s: command" % k["id"])
        for field, most in (("name", 60), ("description", 600)):
            words = k.get(field) if isinstance(k.get(field), str) else ""
            check(
                len(words) <= most and not PLUMBING.search(words),
                "%s: the %s is for a reader outside the code (the owner, 2026-12-07): at most %d "
                "characters, no file, identifier, task or run: %r"
                % (k["id"], field, most, PLUMBING.findall(words)[:3] or len(words)),
            )
        check(k["timeout_s"] > 0, "%s: timeout_s" % k["id"])
    return {k["id"]: k for k in kpis if k["program"] == "rover-cell"}


def run(kpis, tree, kpi=None, extra=()):
    """The lines of the manifest's command for kpi (all of rover_cell.py's
    KPIs when None) on tree, each checked against the interface."""
    argv = list(kpis[kpi]["command"]) if kpi else ["python3", "kpi/rover_cell.py"]
    argv[0] = sys.executable
    p = subprocess.run(
        argv + list(extra) + [tree],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    check(p.returncode == 0, "exit %d on %s: %s" % (p.returncode, tree, p.stderr[-400:]))
    out = []
    for line in p.stdout.splitlines():
        obj = json.loads(line)
        check(isinstance(obj, dict), "not an object: " + line)
        check(
            set(obj) <= {"kpi", "series", "value", "note"}
            and {"kpi", "series", "value"} <= set(obj),
            "fields: " + line,
        )
        k = kpis.get(obj["kpi"])
        check(k is not None, "kpi not in the manifest: " + line)
        check(kpi in (None, obj["kpi"]), "a line of another kpi than %s: %s" % (kpi, line))
        if k:
            check(obj["series"] in [s["id"] for s in k["series"]], "series not the kpi's: " + line)
        v = obj["value"]
        check(
            isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v),
            "value not a finite number: " + line,
        )
        check(
            isinstance(obj.get("note", ""), str) and len(obj.get("note", "")) < 120, "note: " + line
        )
        out.append(obj)
    return out, p


def by_series(lines):
    return {(o["kpi"], o["series"]): o["value"] for o in lines}


def main():
    kpis = manifest()
    check(
        set(kpis)
        == {"s_per_module", "assumed_s", "torque_ratio", "faults_per_1000", "assumed_spreads"},
        "rover-cell's KPIs: %s" % sorted(kpis),
    )
    for k in kpis.values():
        # One number a KPI (the owner, 2026-12-07): no series a bay size, no bound beside it.
        check(
            [s["id"] for s in k["series"]] == ["mix"], "%s: one series, %r" % (k["id"], k["series"])
        )
    for kid, tier, unit in (
        ("s_per_module", "P0", "s"),
        ("assumed_s", "P1", "s"),
        ("torque_ratio", "P1", "%"),
        ("faults_per_1000", "P0", "faults"),
        ("assumed_spreads", "P1", "rows"),
    ):
        k = kpis.get(kid, {})
        check(
            k.get("tier") == tier and k.get("unit") == unit and k.get("better") == "lower",
            "%s: %s, %s, lower" % (kid, tier, unit),
        )
    for gone in ("changeover_s", "cycle_s", "failures_per_bay"):
        check(gone not in kpis, "%s is still in the manifest" % gone)
    check(sum(k["timeout_s"] for k in kpis.values()) <= 900, "rover-cell's job is no longer cheap")

    # The current tree: the chosen rover-cell version's bay sizes, each KPI one number over
    # them, s_per_module as the scorecard of the 9-module layout states it for the mix.
    with open(os.path.join(ROOT, "rover_cell", "versions.json"), encoding="utf-8") as f:
        chosen = [
            v
            for v in json.load(f)["versions"]
            if v.get("direction") == "rover-cell" and v.get("status") == "chosen"
        ]
    if chosen:
        v = chosen[-1]
        check(
            isinstance(v.get("m8"), dict),
            "the chosen version %s carries no 8-module type" % v["id"],
        )
        cards = {}
        for t, entry in (("m9", v), ("m8", v.get("m8") or {})):
            path = os.path.join(ROOT, entry.get("scores", "missing"))
            if not os.path.isfile(path):
                check(
                    False,
                    "%s is not in the test's data: add it to //rover_cell:kpi_rover_cell_files"
                    % entry.get("scores"),
                )
                return 1
            with open(path, encoding="utf-8") as f:
                cards[t] = json.load(f)
        want = {t: {m["name"]: m["value"] for m in c["measures"]} for t, c in cards.items()}
        got = {}
        for kpi in kpis:
            lines, _ = run(kpis, ROOT, kpi)
            check([o["series"] for o in lines] == ["mix"], "%s: one line, %r" % (kpi, lines))
            got.update({k: x for (k, _), x in by_series(lines).items()})
        near = lambda a, b, tol=1e-5: a is not None and b is not None and abs(a - b) <= tol
        c8, c9 = want["m8"]["cycle_s"], want["m9"]["cycle_s"]
        spm = got.get("s_per_module")
        check(
            near(spm, (c8 + c9) / 17),
            "s_per_module %r, (c8 + c9) / 17 = %r" % (spm, (c8 + c9) / 17),
        )
        card_mix = {m["name"]: m["value"] for m in cards["m9"].get("mix", {}).get("measures", [])}
        check(
            near(spm, card_mix.get("s_per_module")),
            "s_per_module %r, the scorecard's %r" % (spm, card_mix.get("s_per_module")),
        )
        a8, a9 = (cards[t].get("process", {}).get("critical_assumed_s") for t in ("m8", "m9"))
        check(
            a8 is not None and a9 is not None and near(got.get("assumed_s"), (a8 + a9) / 17),
            "assumed_s %r, the scores files' %r %r over 17" % (got.get("assumed_s"), a8, a9),
        )
        check(
            spm is not None and 0 < got.get("assumed_s", 0) <= spm, "assumed_s within s_per_module"
        )
        gates = [
            [g for g in cards[t].get("gates", []) if g["name"] == "motor_torque_ratio"]
            for t in ("m9", "m8")
        ]
        check(
            all(gates) and got.get("torque_ratio") == max(g[0]["figure"] for g in gates),
            "torque_ratio %r, the scores files' gates %r" % (got.get("torque_ratio"), gates),
        )
        # Task 410: the fault count's figure and its assumed spreads, as the committed record has them.
        name = os.path.splitext(os.path.basename(v["layout"]["path"]))[0]
        path = os.path.join(ROOT, "rover_cell", "faults", name + ".json")
        check(
            os.path.isfile(path),
            "no committed fault count %s: add it to //rover_cell:fault_records "
            "(bazel run //physics:count_faults -- --write)" % path,
        )
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                record = json.load(f)
            check(
                got.get("faults_per_1000") == record["faults_per_1000"]
                and record["modules"] >= 150,
                "faults_per_1000 %r, the record's %r over %r modules"
                % (got.get("faults_per_1000"), record["faults_per_1000"], record["modules"]),
            )
            check(
                got.get("assumed_spreads") == record["assumed_spreads"]["rows_ours"],
                "assumed_spreads %r, the record's %r"
                % (got.get("assumed_spreads"), record["assumed_spreads"]["rows_ours"]),
            )
            check(
                record["types"][0]["layout_sha256"] == v["layout"]["sha256"],
                "the fault count is of another %s: count it again" % name,
            )
        again, _ = run(kpis, ROOT, None)
        check(
            {k: x for (k, _), x in by_series(again).items()} == got,
            "the same tree gave other values: %r" % by_series(again),
        )

    # A fixture with both sizes: one number a KPI over them.
    lines, _ = run(kpis, os.path.join(KPI, "testdata", "both"))
    check(
        by_series(lines)
        == {
            ("s_per_module", "mix"): round(899 / 17, 6),
            ("assumed_s", "mix"): round(340.75 / 17, 6),
        },
        "fixture both: %r" % by_series(lines),
    )

    # A fixture of a version that lacks the 8-module size (every version before task 197):
    # nothing, since a design that cannot build a size has no value.
    lines, _ = run(kpis, os.path.join(KPI, "testdata", "chosen"))
    check(lines == [], "a version without every size printed %r" % lines)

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
