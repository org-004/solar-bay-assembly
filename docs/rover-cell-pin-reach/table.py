#!/usr/bin/env python3
"""Task 247, R4: the floors as s off bay 0 at 9 and at 8 and s a module on the mix, against 242's
floor with its full tool set (`docs/rover-cell-pin-floor/floor_<type>_c_pins.md`, plan reach).

    python3 -I docs/rover-cell-pin-reach/table.py

Every figure is a bound (a floor change, not a plan). Where a floor is not proven, its best span
and the solver's lower bound differ: the table's Δ uses the lower bound (the most the lever could
give) and gives the best span's Δ beside it. The expectation line applies 244's realized share of
an as-set bound (stage 3: 70 %, stages 1-2: 0 %) per stage, to both types.
"""

import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
F242 = os.path.join(HERE, "..", "rover-cell-pin-floor")
SHARE = {1: 0.0, 2: 0.0, 3: 0.70}
ROWS = [
    ("242's floor: all three arms locate, pin, swage; reach = plan poses", None, "c_pins"),
    ("R1: reach = the checker's, from each arm's present base", "r1", None),
    ("R2: any arm at any hole, index 0 s", "r2_idx0", None),
    ("R2: any arm at any hole, index 6.5 s", "r2_idx6.5", None),
    ("R3: R2 + a fourth KR 20 (unplaced), index 0 s", "r3_idx0", None),
    ("R3: R2 + a fourth KR 20 (unplaced), index 6.5 s", "r3_idx6.5", None),
]
NOMOVE = [
    ("242's floor, 0 s moves", None, "c_pins_no_moves"),
    ("R1, 0 s moves", "r1_no_moves", None),
    ("R2, 0 s moves (index 0 s)", "r2_no_moves", None),
    ("R3, 0 s moves (index 0 s)", "r3_no_moves", None),
]


def cell(text):
    t = text.strip()
    m = re.match(r"([\d.]+) \(proven\)", t)
    if m:
        return float(m.group(1)), float(m.group(1))
    m = re.match(r"([\d.]+), (?:bound|floor) ([\d.]+), gap", t)
    return float(m.group(1)), float(m.group(2))


def stages(path):
    """{stage: {"free": (best, bound), "as set": (best, bound)}}"""
    out = {}
    for line in open(path):
        c = line.split("|")
        if len(c) > 6 and c[1].strip().isdigit():
            out[int(c[1])] = {"free": cell(c[4]), "as set": cell(c[5])}
    return out


def load(typ, mine, theirs):
    if mine:
        return stages(os.path.join(HERE, "floor_%s_%s.md" % (typ, mine)))
    return stages(os.path.join(F242, "floor_%s_%s.md" % (typ, theirs)))


def table(rows, base_key):
    base = {t: load(t, None, base_key) for t in ("v13", "v13_m8")}
    for label in ("free", "as set"):
        print(
            "\n%s (bay 0, Σ of the three stages, s; a bound, a floor change, not a plan):\n" % label
        )
        print(
            "| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix "
            "(Δ9 + Δ8) / 17 | Δ by best span | expected at 244's share (s a module) |"
        )
        print("|---|---:|---:|---:|---:|---:|---:|---:|")
        for name, mine, theirs in rows:
            f, d, db, ex = {}, {}, {}, {}
            for t in ("v13", "v13_m8"):
                s = load(t, mine, theirs)
                best = sum(v[label][0] for v in s.values())
                lo = sum(v[label][1] for v in s.values())
                b0 = sum(v[label][1] for v in base[t].values())
                f[t] = (best, lo)
                d[t] = lo - b0
                db[t] = best - sum(v[label][0] for v in base[t].values())
                ex[t] = sum(SHARE[k] * (s[k][label][1] - base[t][k][label][1]) for k in s)
            fmt = lambda x: (
                "%.2f" % x[0] if abs(x[0] - x[1]) < 1e-6 else "%.2f (best %.2f)" % (x[1], x[0])
            )
            print(
                "| %s | %s | %+.2f | %s | %+.2f | **%+.2f** | %+.2f | %+.2f |"
                % (
                    name,
                    fmt(f["v13"]),
                    d["v13"],
                    fmt(f["v13_m8"]),
                    d["v13_m8"],
                    (d["v13"] + d["v13_m8"]) / 17,
                    (db["v13"] + db["v13_m8"]) / 17,
                    (ex["v13"] + ex["v13_m8"]) / 17,
                )
            )


def per_stage(rows):
    print("\nPer stage (best span; `/b` the bound where not proven):\n")
    print("| type, stage | " + " | ".join(r[1] or "242" for r in rows for _ in (0, 1)) + " |")
    print("|---|" + "---:|" * (2 * len(rows)))
    print("| | " + " | ".join(x for _ in rows for x in ("free", "as set")) + " |")
    for t, n in (("v13", 9), ("v13_m8", 8)):
        data = [load(t, mine, theirs) for _, mine, theirs in rows]
        for k in (1, 2, 3):
            cells = []
            for s in data:
                for label in ("free", "as set"):
                    b, lo = s[k][label]
                    cells.append("%.2f" % b if abs(b - lo) < 1e-6 else "%.2f/b%.2f" % (b, lo))
            print("| %d, %d | %s |" % (n, k, " | ".join(cells)))


if __name__ == "__main__":
    print("## With moves (242's move model)")
    table(ROWS, "c_pins")
    per_stage(ROWS)
    print("\n## R6: 0 s moves (process time, legs and order alone); Δ against 242's 0 s-move floor")
    table(NOMOVE, "c_pins_no_moves")
    per_stage(NOMOVE)


def binding():
    """R5: per stage, the arm with the most process, the last step and, as set, the module set
    last and how long the stage runs after it."""
    print(
        "\n## What binds (R5): busiest arm (s of process), last step; as set: last module set and the span after it\n"
    )
    print(
        "| variant | type, stage | free: busiest; last step | as set: busiest; last step | "
        "as set: last set (s) → span after it |"
    )
    print("|---|---|---|---|---|")
    for name, mine, _ in ROWS[1:]:
        for t, n in (("v13", 9), ("v13_m8", 8)):
            text = open(os.path.join(HERE, "floor_%s_%s.md" % (t, mine))).read()
            sets = {}
            for line in text.splitlines():
                c = line.split("|")
                if len(c) > 6 and c[1].strip().isdigit():
                    sets[int(c[1])] = max(float(x.split(":")[1]) for x in c[3].split(","))
            for k in (1, 2, 3):
                out = []
                for label in ("free", "as set"):
                    sec = text.split("## Stage %d, %s: " % (k, label))[1].split("\n## ")[0]
                    span = float(sec.split(" s")[0])
                    load, last = {}, None
                    for mm in re.finditer(r"- +([\d.]+) - +([\d.]+) (pin_arm_\w) (\S+ \S+)", sec):
                        t0, t1, an, op = (
                            float(mm.group(1)),
                            float(mm.group(2)),
                            mm.group(3),
                            mm.group(4),
                        )
                        load[an] = load.get(an, 0.0) + t1 - t0
                        if last is None or t1 >= last[0]:
                            last = (t1, an, op)
                    who = max(sorted(load), key=lambda a: load[a])
                    out.append("%s %.0f; %s %s" % (who, load[who], last[1], last[2]))
                out.append("%.2f → %.2f" % (sets[k], span - sets[k]))
                print("| %s | %d, %d | %s |" % (mine, n, k, " | ".join(out)))


binding()
