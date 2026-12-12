"""kpi/field_placement.py on the current tree and on fixtures (task 200): every line it
prints keeps the interface of kpi/README.md and the manifest's ids and series; each KPI
is one number (the owner, 2026-12-07): placed_s the mean seconds of the bays of every
size placed; task 414: placement_faults_per_1000 and the gates and shares beside it from
the committed fault count and the envelope (placed_ok retired).

Run by Bazel (//kpi:field_placement_test) in the runfiles tree, which holds
placement_sweep built from this tree, its source, the envelope and the record; or by
hand from the repository's root: python3 kpi/field_placement_test.py (then
placement_sweep is built with Bazel, as org runs the command).
"""

import json
import math
import os
import re
import subprocess
import sys

ROOT = os.getcwd()
KPI = os.path.join(ROOT, "kpi")
failures = []


def check(ok, what):
    if not ok:
        failures.append(what)
        print("FAIL: " + what)


def manifest():
    with open(os.path.join(KPI, "kpis.json"), encoding="utf-8") as f:
        kpis = [k for k in json.load(f)["kpis"] if k["program"] == "field-placement"]
    return {k["id"]: k for k in kpis}


def run(kpis, tree, kpi, extra=()):
    argv = list(kpis[kpi]["command"])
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
        check(
            isinstance(obj, dict)
            and set(obj) <= {"kpi", "series", "value", "note"}
            and {"kpi", "series", "value"} <= set(obj),
            "fields: " + line,
        )
        check(obj["kpi"] == kpi, "a line of another kpi than %s: %s" % (kpi, line))
        check(
            obj["series"] in [s["id"] for s in kpis[kpi]["series"]], "series not the kpi's: " + line
        )
        v = obj["value"]
        check(
            isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v),
            "value not a finite number: " + line,
        )
        check(len(obj.get("note", "")) < 120, "note: " + line)
        out.append(obj)
    return out


def main():
    kpis = manifest()
    check(
        set(kpis)
        == {
            "placed_s",
            "placement_faults_per_1000",
            "placement_gate_s",
            "rover_mass_gate",
            "rover_sets_share",
            "placement_assumed_spreads",
        },
        "field-placement's KPIs: %s" % sorted(kpis),
    )
    for k in kpis.values():
        check(
            k["tier"] == ("P1" if k["id"] == "placement_assumed_spreads" else "P0"),
            "%s: tier %r" % (k["id"], k["tier"]),
        )
        check(
            [s["id"] for s in k["series"]] == ["mix"], "%s: one series, %r" % (k["id"], k["series"])
        )
    check(
        kpis["placed_s"]["unit"] == "s" and kpis["placed_s"]["better"] == "lower",
        "placed_s: s, lower",
    )
    check(kpis["placement_faults_per_1000"]["better"] == "lower", "faults: lower")
    check(
        sum(k["timeout_s"] for k in kpis.values()) <= 900,
        "field-placement's job is no longer cheap",
    )

    extra = []
    prog = os.path.join(
        ROOT, "field_placement", "placement_sweep_nolto"
    )  # the sweep without LTO (bazel/lto.bzl)
    if os.environ.get("TEST_SRCDIR") and os.access(prog, os.X_OK):
        extra = ["--placement-sweep", prog]  # built by Bazel from this tree (no Bazel in a test)

    # The current tree: every size placed by one controller, one number, their mean.
    lines = run(kpis, ROOT, "placed_s", extra)
    check([o["series"] for o in lines] == ["mix"], "placed_s: one line, %r" % lines)
    if len(lines) == 1:
        s = lines[0]["value"]
        check(5.60 < s < 60, "seconds a bay %r" % s)
        r = float(re.match(r"([0-9.]+) s without the entry", lines[0]["note"]).group(1))
        # Task 215: the entry driven in the scene, at least its planned motion (5.41 s).
        check(5.40 < s - r < 40, "placed_s: %r with, %r without the entry" % (s, r))

    # Task 414: the committed fault count, as its measure lines say.
    with open(
        os.path.join(ROOT, "field_placement", "records", "fault_count.txt"), encoding="utf-8"
    ) as f:
        text = f.read()
    m = re.search(
        r"^measure faults mix bays (\d+) faulted (\d+) per_1000 ([0-9.]+) person (\d+) "
        r"person_share ([0-9.]+) recovered \d+ placed_s ([0-9.]+)",
        text,
        re.M,
    )
    check(m is not None, "the count's mix line")
    if m:
        bays, faulted, per, person, share, sec = m.groups()
        got = run(kpis, ROOT, "placement_faults_per_1000")
        check(
            len(got) == 1 and abs(got[0]["value"] - float(per)) < 1e-3,
            "faults %r, record %s" % (got, per),
        )
        check(
            abs(float(per) - 1000.0 * int(faulted) / int(bays)) < 1e-3,
            "per 1,000 %s of %s/%s" % (per, faulted, bays),
        )
        # 414's R3 asked 1,000 of each type; task 486's spec (R5) re-counts the first 500 of each.
        check(int(bays) >= 1000, "at least 500 bays of each type (task 486), %s" % bays)
        got = run(kpis, ROOT, "placement_gate_s")
        check(
            len(got) == 1
            and abs(got[0]["value"] - float(sec)) < 1e-3
            and "gate < 15.0 s" in got[0]["note"],
            "gate s %r" % got,
        )
        got = run(kpis, ROOT, "rover_sets_share")
        check(
            len(got) == 1 and abs(got[0]["value"] - 100 * (1 - float(share))) < 1e-3,
            "share %r" % got,
        )
    got = run(kpis, ROOT, "rover_mass_gate")
    check(
        len(got) == 1 and 1000 < got[0]["value"] <= 2600 and "pass" in got[0]["note"],
        "mass %r" % got,
    )
    got = run(kpis, ROOT, "placement_assumed_spreads")
    check(
        len(got) == 1 and got[0]["value"] > 0 and "left out" in got[0]["note"], "assumed %r" % got
    )

    # A tree with neither: nothing.
    for kpi in kpis:
        check(
            run(kpis, os.path.join(KPI, "testdata", "none"), kpi) == [],
            "fixture none: %s printed" % kpi,
        )

    if failures:
        print("%d failed" % len(failures))
        return 1
    print("field_placement_test: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
