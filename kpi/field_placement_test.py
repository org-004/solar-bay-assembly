"""kpi/field_placement.py on the current tree and on fixtures (task 200): every line it
prints keeps the interface of kpi/README.md and the manifest's ids and series; placed_s's
mix is the mean of m8 and m9 and its notes the seconds a module and the worse type;
placed_ok is the committed sweep record's share within every limit.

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
    p = subprocess.run(argv + list(extra) + [tree], cwd=ROOT, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, text=True)
    check(p.returncode == 0, "exit %d on %s: %s" % (p.returncode, tree, p.stderr[-400:]))
    out = []
    for line in p.stdout.splitlines():
        obj = json.loads(line)
        check(isinstance(obj, dict) and set(obj) <= {"kpi", "series", "value", "note"}
              and {"kpi", "series", "value"} <= set(obj), "fields: " + line)
        check(obj["kpi"] == kpi, "a line of another kpi than %s: %s" % (kpi, line))
        check(obj["series"] in [s["id"] for s in kpis[kpi]["series"]], "series not the kpi's: " + line)
        v = obj["value"]
        check(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v),
              "value not a finite number: " + line)
        check(len(obj.get("note", "")) < 120, "note: " + line)
        out.append(obj)
    return out


def main():
    kpis = manifest()
    check(set(kpis) == {"placed_s", "placed_ok"}, "field-placement's KPIs: %s" % sorted(kpis))
    for k in kpis.values():
        check(k["tier"] == "P0", "%s: tier %r" % (k["id"], k["tier"]))
        check([s["id"] for s in k["series"]] == ["mix", "m8", "m9"], "%s: series %r" % (k["id"], k["series"]))
    check(kpis["placed_s"]["unit"] == "s" and kpis["placed_s"]["better"] == "lower", "placed_s: s, lower")
    check(kpis["placed_ok"]["unit"] == "1" and kpis["placed_ok"]["better"] == "higher", "placed_ok: 1, higher")
    check(sum(k["timeout_s"] for k in kpis.values()) <= 600, "field-placement's job is no longer cheap")

    extra = []
    prog = os.path.join(ROOT, "field_placement", "placement_sweep")
    if os.environ.get("TEST_SRCDIR") and os.access(prog, os.X_OK):
        extra = ["--placement-sweep", prog]   # built by Bazel from this tree (no Bazel in a test)

    # The current tree: both types placed by one controller, the mix their mean.
    lines = run(kpis, ROOT, "placed_s", extra)
    got = {o["series"]: o for o in lines}
    check([o["series"] for o in lines] == ["mix", "m8", "m9"], "placed_s: series %r" % lines)
    if len(got) == 3:
        s8, s9, mix = got["m8"]["value"], got["m9"]["value"], got["mix"]["value"]
        check(abs(mix - (s8 + s9) / 2) <= 1e-4, "mix %r, (m8 + m9) / 2 = %r" % (mix, (s8 + s9) / 2))
        check(5.60 < s8 < 60 and 5.60 < s9 < 60, "seconds a bay %r %r" % (s8, s9))
        worse = "m9" if s9 >= s8 else "m8"
        check("worse %s %.3f s" % (worse, max(s8, s9)) in got["mix"]["note"], "worse: %r" % got["mix"]["note"])
        check("%.4f s a module" % ((s8 + s9) / 17) in got["mix"]["note"], "a module: %r" % got["mix"]["note"])
        for m, s in (("m8", s8), ("m9", s9)):
            r = float(re.match(r"([0-9.]+) s without the entry", got[m]["note"]).group(1))
            # Task 215: the entry driven in the scene, at least its planned motion (5.41 s).
            check(5.40 < s - r < 40, "%s: %r with, %r without the entry" % (m, s, r))

    # The committed record: each type's share within every limit, as its lines say.
    with open(os.path.join(ROOT, "field_placement", "records", "mix_sweep.txt"), encoding="utf-8") as f:
        rec = dict((m, (int(w), int(d))) for m, d, w in re.findall(
            r"^measure sweep bay (\d) draws (\d+) seed \d+ counted \d+ within (\d+)", f.read(), re.M))
    check(set(rec) == {"8", "9"}, "the record's types: %r" % rec)
    lines = run(kpis, ROOT, "placed_ok")
    got = {o["series"]: o["value"] for o in lines}
    for m, (w, d) in rec.items():
        check(abs(got.get("m" + m, -1) - w / d) < 1e-6, "placed_ok m%s %r, record %d of %d" % (m, got, w, d))
    if len(rec) == 2:
        check(abs(got.get("mix", -1) - (rec["8"][0] / rec["8"][1] + rec["9"][0] / rec["9"][1]) / 2) < 1e-6,
              "placed_ok mix %r" % got)

    # A fixture with a record and no placement_sweep: placed_ok alone.
    tree = os.path.join(KPI, "testdata", "fp_record")
    check(run(kpis, tree, "placed_s") == [], "placed_s on a tree without placement_sweep")
    got = {o["series"]: o["value"] for o in run(kpis, tree, "placed_ok")}
    check(got == {"mix": 0.985, "m8": 1.0, "m9": 0.97}, "fixture fp_record: %r" % got)

    # A tree with neither: nothing.
    for kpi in kpis:
        check(run(kpis, os.path.join(KPI, "testdata", "none"), kpi) == [], "fixture none: %s printed" % kpi)

    if failures:
        print("%d failed" % len(failures))
        return 1
    print("field_placement_test: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
