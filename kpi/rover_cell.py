#!/usr/bin/env python3
r"""rover_cell.py: rover-cell's KPIs at a commit (kpi/README.md).

    python3 kpi/rover_cell.py [--kpi s_per_module|failures_per_bay|assumed_s|torque_ratio] TREE

TREE is a checkout of the commit to measure. Reads TREE's rover_cell/versions.json,
takes the chosen version of direction rover-cell (the newest with status
"chosen", as ChosenLayout does) and the bays of the test set it is measured on:
three bays back to back of each bay type of TEST_SET, today 8 and 9 modules (the
9-module layout is the version's "layout" and "scores"; the 8-module one, from
task 197 on, its "m8": {"layout", "plan", "scores"}). Every KPI is one number over
the whole test set (the owner, 2026-12-07): building every type is a requirement
of the design, not a figure. A version that lacks a type of the test set has no
value. Prints JSON lines {"kpi", "series": "mix", "value", "note"}:

  s_per_module      all the seconds over all the modules of the test set:
                    sum of cycle_s over the types / sum of their modules
  failures_per_bay  the scorecard's failures_per_bay, the mean over the bays
  assumed_s         P1 (task 205): seconds of bay 0's critical path that rest on a
                    process time with no source but our estimate, the scores file's
                    process.critical_assumed_s (layout/scorecard.md, "Process
                    seconds"), a module as s_per_module counts it: their sum over
                    the types / the sum of the modules
  torque_ratio      P1 (task 199): the scores file's gate motor_torque_ratio, the
                    worst demand of torque over a motor's limit by inverse dynamics
                    over every gated arm, joint and segment (layout/scorecard.md,
                    "The motor torque gate"), the worst over the types

Read from the files alone, no build. Nothing is printed when TREE has no chosen
rover-cell version, or for a KPI one of whose types has no value. Exit 0 also
then; 1 only when a file it names is missing or bad.
"""

import argparse
import json
import os
import re
import sys

DIRECTION = "rover-cell"
KPIS = ("s_per_module", "failures_per_bay", "assumed_s", "torque_ratio")
TORQUE_GATE = "motor_torque_ratio"
# The bay types of the test set and their modules; "m9" is the version itself.
TEST_SET = {"m9": 9, "m8": 8}


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def chosen_version(tree):
    """The newest version of direction rover-cell with status chosen, or None."""
    path = os.path.join(tree, "rover_cell", "versions.json")
    if not os.path.isfile(path):
        return None
    chosen = [v for v in load(path).get("versions", [])
              if v.get("direction") == DIRECTION and v.get("status") == "chosen"]
    return chosen[-1] if chosen else None


def layout_name(entry, vid):
    lay = entry.get("layout")
    path = lay.get("path") if isinstance(lay, dict) else lay
    if not isinstance(path, str) or not path:
        raise SystemExit("rover_cell.py: version %s names no layout" % vid)
    return os.path.splitext(os.path.basename(path))[0]


def card(tree, entry, vid):
    scores = entry.get("scores")
    if not isinstance(scores, str):
        raise SystemExit("rover_cell.py: version %s names no scores file" % vid)
    return load(os.path.join(tree, scores))


def types(tree, version):
    """{"m9": (layout, measures, card), "m8": ...} of the types the version carries."""
    vid = version.get("id")
    out = {}
    for t, entry in (("m9", version), ("m8", version.get("m8"))):
        if isinstance(entry, dict):
            c = card(tree, entry, vid)
            out[t] = (layout_name(entry, vid), {m["name"]: m for m in c.get("measures", [])}, c)
    return out


def value(ms, name):
    v = ms.get(name, {}).get("value")
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def number(x):
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def over_types(have, get):
    """{type: value} of every type of the test set, or None when one lacks it."""
    got = {t: number(get(*have[t])) if t in have else None for t in TEST_SET}
    return None if None in got.values() else got


def lines(tree, want):
    """The (kpi, series, value, note) of TREE, of the KPIs in want."""
    version = chosen_version(tree)
    if version is None:
        return []
    vid = version.get("id")
    have = types(tree, version)
    modules = sum(TEST_SET.values())
    bays = "%d bays, %d modules" % (3 * len(TEST_SET), 3 * modules)
    out = []
    if "s_per_module" in want:
        got = over_types(have, lambda _, ms, __: value(ms, "cycle_s"))
        if got:
            out.append(("s_per_module", "mix", round(sum(got.values()) / modules, 6),
                        "%s: all the seconds over all the modules, %s" % (vid, bays)))
    if "failures_per_bay" in want:
        got = over_types(have, lambda _, ms, __: value(ms, "failures_per_bay"))
        if got:
            out.append(("failures_per_bay", "mix", round(sum(got.values()) / len(got), 6),
                        "%s: modelled, the mean a bay over %s" % (vid, bays)))
    if "assumed_s" in want:
        got = over_types(have, lambda _, __, c: (c.get("process") or {}).get("critical_assumed_s"))
        if got:
            out.append(("assumed_s", "mix", round(sum(got.values()) / modules, 6),
                        "%s: critical path seconds assumed, %s" % (vid, bays)))
    if "torque_ratio" in want:
        gate = lambda c: ([g for g in c.get("gates", []) if g.get("name") == TORQUE_GATE] or [{}])[0]
        got = over_types(have, lambda _, __, c: gate(c).get("figure"))
        if got:
            worst = max(TEST_SET, key=lambda t: got[t])
            g = gate(have[worst][2])
            where = re.search(r"bays: (\S+ \S+), step (\d+)", g.get("basis", ""))
            out.append(("torque_ratio", "mix", round(got[worst], 6), "%s: %s%s, limit %g" % (
                vid, "%s step %s" % where.groups() if where else "worst",
                "" if g.get("pass") else " FAIL", g.get("limit", 1.0))))
    return out


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--kpi", choices=KPIS, default=None, help="print this KPI's lines alone")
    ap.add_argument("tree")
    a = ap.parse_args(argv)
    want = [a.kpi] if a.kpi else list(KPIS)
    try:
        got = lines(os.path.abspath(a.tree), want)
    except (OSError, ValueError, KeyError) as e:
        print("rover_cell.py: %s" % e, file=sys.stderr)
        return 1
    for kpi, series, val, note in got:
        print(json.dumps({"kpi": kpi, "series": series, "value": val, "note": note[:119]}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
