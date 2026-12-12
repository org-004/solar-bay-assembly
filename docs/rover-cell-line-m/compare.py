#!/usr/bin/env python3
"""Line M against line L (task 368): mass rows by platform, category and basis, the steady stop's
per-arm busy / hold / idle from the committed plans, and arms by model.

  python3 -I docs/rover-cell-line-m/compare.py            # from the root: markdown tables
"""

import csv
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
NAMES = ("rover_cell_line_l", "rover_cell_line_m")


def rows(name):
    with open(os.path.join(ROOT, "rover_cell", "mass", "rows.csv")) as f:
        return [r for r in csv.DictReader(f) if name in r["layouts"].split()]


def kg(r):
    return float(r["qty"]) * float(r["unit_kg"])


def mass_tables():
    by = {n: rows(n) for n in NAMES}
    out = ["| | L (v53) | M | M − L |", "|---|---|---|---|"]

    def line(label, f):
        a, b = (sum(kg(r) for r in by[n] if f(r)) for n in NAMES)
        out.append(
            "| %s | %s | %s | %+.1f |" % (label, "{:,.1f}".format(a), "{:,.1f}".format(b), b - a)
        )

    line("**mass in transit, kg**", lambda r: True)
    for p in "ab":
        line("platform %s" % p, lambda r, p=p: r["platform"] == p)
    cats = sorted(
        {r["category"] for n in NAMES for r in by[n]},
        key=lambda c: -sum(kg(r) for r in by[NAMES[0]] if r["category"] == c),
    )
    for c in cats:
        line(c, lambda r, c=c: r["category"] == c)
    for basis in ("published", "derived", "ours"):
        line("basis %s" % basis, lambda r, basis=basis: r["basis"] == basis)
    return "\n".join(out)


def arms_by_model():
    out = []
    for n in NAMES:
        with open(os.path.join(ROOT, "rover_cell", "layouts", n + ".json")) as f:
            L = json.load(f)
        c = Counter(a["model"] for a in L["arms"])
        out.append(
            "%s: %s (%d)"
            % (n, ", ".join("%d %s" % (v, k) for k, v in sorted(c.items())), sum(c.values()))
        )
    return "\n".join(out)


def steady_stop(name, bay=1, stop=4):
    with open(os.path.join(ROOT, "rover_cell", "plans", name + ".json")) as f:
        p = json.load(f)
    tr = {
        e["to_stage"]: e["t0"] for e in p["events"] if e["bay"] == bay and e["kind"] == "transfer"
    }
    t0, t1 = tr[stop], tr[stop + 1]
    res = {}
    for a in p["arms"]:
        busy = hold = 0.0
        held = False
        for s in a["segments"]:
            lo, hi = max(s["t0"], t0), min(s["t1"], t1)
            if hi <= lo:
                continue
            if s["kind"] == "wait":
                # A wait right after a module set's work, at the work pose, is the hold for the tacks.
                if held:
                    hold += hi - lo
            else:
                busy += hi - lo
            held = s["kind"] == "work" and s.get("held", "") != ""
        res[a["name"]] = (busy, hold, t1 - t0 - busy - hold)
    return t1 - t0, res


def stop_table():
    stops = {n: steady_stop(n) for n in NAMES}
    out = ["| Arm | L busy / hold / idle, s | M busy / hold / idle, s |", "|---|---|---|"]
    out.append(
        "| **stop (bay 1, stop 4, index included)** | **%.2f** | **%.2f** |"
        % (stops[NAMES[0]][0], stops[NAMES[1]][0])
    )
    for arm in stops[NAMES[0]][1]:
        cells = []
        for n in NAMES:
            b, h, i = stops[n][1][arm]
            cells.append("%.2f / %.2f / %.2f" % (b, h, i))
        out.append("| %s | %s | %s |" % (arm, cells[0], cells[1]))
    return "\n".join(out)


def main():
    print(mass_tables())
    print()
    print(arms_by_model())
    print()
    print(stop_table())
    return 0


if __name__ == "__main__":
    sys.exit(main())
