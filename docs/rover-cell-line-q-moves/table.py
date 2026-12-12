#!/usr/bin/env python3
"""R3's table of task 476: the fault counts of the lines side by side, from each count's record (JSON)
and its printed text (the margins are text only): faults by kind and by cause, every margin's figure,
and the grips' friction needed dry and wet against the cups' (SAXM 100: dry 0.50, wet 0.20 at
Schmalz's lowest, 0.25 the table's middle; the task's line at 0.18).

  python3 -I docs/rover-cell-line-q-moves/table.py LABEL=RECORD.json,TEXT.txt ...   (from the root)
"""

import gzip
import json
import re
import sys


def margins(text):
    out = {}
    on = False
    for line in open(text):
        if line.startswith("margins ("):
            on = True
            continue
        if on:
            if not line.startswith("  "):
                break
            m = re.match(
                r"  (.+?)\s+(-?[0-9.]+) against\s+(-?[0-9.]+) (.+?)\s+room\s+(-?[0-9.]+)", line
            )
            if m:
                out[m.group(1).strip()] = (
                    float(m.group(2)),
                    float(m.group(3)),
                    m.group(4).strip(),
                    float(m.group(5)),
                )
    return out


def grips(record):
    g = record.get("grips", {})
    cols = g.get("columns", [])
    rows = [dict(zip(cols, r)) for r in g.get("takes", [])]
    wet = [r for r in rows if r["wet"]]
    dry = [r for r in rows if not r["wet"]]
    top = lambda rs, k: max((r[k] for r in rs), default=float("nan"))
    return {
        "takes": len(rows),
        "wet takes": len(wet),
        "need wet": top(wet, "friction_needed"),
        "need dry": top(dry, "friction_needed"),
        "peel wet": top(wet, "peel"),
        "peel dry": top(dry, "peel"),
    }


def main(argv):
    lines = []
    for a in argv[1:]:
        label, files = a.split("=", 1)
        rec, text = files.split(",")
        opener = gzip.open if rec.endswith(".gz") else open
        lines.append((label, json.load(opener(rec, "rt")), margins(text)))
    labels = [l for l, _, _ in lines]
    print("| | " + " | ".join(labels) + " |")
    print("|---|" + "---|" * len(labels))
    print(
        "| faults in %s modules | " % lines[0][1]["modules"]
        + " | ".join(
            "**%d** (%.1f / 1,000)" % (r["faults_total"], r["faults_per_1000"]) for _, r, _ in lines
        )
        + " |"
    )
    kinds = sorted({k["kind"] for _, r, _ in lines for k in r["by_kind"]})
    for kind in kinds:
        print(
            "| %s | " % kind
            + " | ".join(
                str(next((k["faults"] for k in r["by_kind"] if k["kind"] == kind), 0))
                for _, r, _ in lines
            )
            + " |"
        )
    by_cause = [{c["cause"]: c["faults"] for c in r.get("causes", [])} for _, r, _ in lines]
    for c in sorted({c for b in by_cause for c in b}):
        print("| cause: %s | " % c + " | ".join(str(b.get(c, 0)) for b in by_cause) + " |")
    gs = [grips(r) for _, r, _ in lines]
    for key, limit in (
        ("need dry", "0.50"),
        ("need wet", "0.20 (task: 0.18)"),
        ("peel dry", "1"),
        ("peel wet", "1"),
    ):
        print(
            "| grip %s (limit %s) | " % (key, limit)
            + " | ".join("%.4f" % g[key] for g in gs)
            + " |"
        )
    print(
        "| takes (wet) | " + " | ".join("%d (%d)" % (g["takes"], g["wet takes"]) for g in gs) + " |"
    )
    names = sorted({k for _, _, m in lines for k in m})
    for n in names:
        cells = []
        for _, _, m in lines:
            v = m.get(n)
            cells.append("-" if v is None else "%.4f (room %.4f)" % (v[0], v[3]))
        unit = next(m[n][2] for _, _, m in lines if n in m)
        limit = next(m[n][1] for _, _, m in lines if n in m)
        print("| %s, against %g %s | " % (n, limit, unit) + " | ".join(cells) + " |")


if __name__ == "__main__":
    main(sys.argv)
