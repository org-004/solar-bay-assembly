#!/usr/bin/env python3
"""Task 251, R3/R6: the chain variants' floors as s off bay 0 at 9 and at 8 and s a module on the
mix ((Δ9 + Δ8) / 17), against V0 (247's R1), free and as set; what binds each stage.

    python3 -I docs/rover-cell-pin-chain/table.py

Every figure is a bound (a floor change, not a plan). Where a floor is not proven, its best span
and the solver's lower bound differ: Δ uses the lower bounds (as 247's table) and the best span's
Δ is beside it. The expectation applies 244's realized share of an as-set bound per stage
(stage 3: 70 %, stages 1-2: 0 %) to both types.
"""

import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REACH = os.path.join(HERE, "..", "rover-cell-pin-reach")
SHARE = {1: 0.0, 2: 0.0, 3: 0.70}
TYPES = (("v13", "9"), ("v13_m8", "8"))
ROWS = [
    ("V0: serial chain h0, h2, h3, h1; swages after h1 (247's R1)", "v0"),
    ("V1: h0 then h2; h3 and h1 at once; swages after all four", "v1"),
    ("V2: V1, each swage after its own pin", "v2"),
    ("V3: no order inside a module (ceiling)", "v3"),
]
R6 = [
    (
        "247's R3: V0 + a fourth KR 20 (unplaced), any reach, index 0 s",
        os.path.join(REACH, "floor_%s_r3_idx0.md"),
    ),
    ("V1 + the same fourth KR 20, any reach, index 0 s", os.path.join(HERE, "floor_%s_v1_r3.md")),
]


def cell(text):
    t = text.strip()
    m = re.match(r"([\d.]+) \(proven\)", t)
    if m:
        return float(m.group(1)), float(m.group(1))
    m = re.match(r"([\d.]+), (?:bound|floor) ([\d.]+), gap", t)
    return float(m.group(1)), float(m.group(2))


def parse(path):
    """{stage: {"free"/"as set": (best, bound)}, "sets": {...}}, {(stage, label): schedule}"""
    out, sched, cur = {}, {}, None
    for line in open(path):
        c = line.split("|")
        if len(c) > 6 and c[1].strip().isdigit():
            k = int(c[1])
            sets = dict((int(a), float(b)) for a, b in re.findall(r"(\d+): ([\d.]+)", c[3]))
            out[k] = {"free": cell(c[4]), "as set": cell(c[5]), "sets": sets}
        m = re.match(r"## Stage (\d+), (free|as set):", line)
        if m:
            cur = (int(m.group(1)), m.group(2))
            sched[cur] = []
            continue
        m = re.match(r"- +([\d.]+) - +([\d.]+) (\S+) (lp|swage) (\d+)/(\d+)", line)
        if m and cur:
            sched[cur].append(
                (
                    float(m.group(1)),
                    float(m.group(2)),
                    m.group(3),
                    "%s %s/%s" % (m.group(4), m.group(5), m.group(6)),
                )
            )
    return out, sched


def sums(st, label, i):
    return sum(st[k][label][i] for k in st)


def fmt(best, bound):
    return "%.2f" % bound if abs(best - bound) < 0.005 else "%.2f (best %.2f)" % (bound, best)


def table(rows, base_path, title):
    base = {t: parse(base_path % t)[0] for t, _ in TYPES}
    for label in ("free", "as set"):
        print(
            "\n%s, %s (bay 0, Σ of the three stages, s; a bound, a floor change, not a plan):\n"
            % (title, label)
        )
        print(
            "| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the mix "
            "(Δ9 + Δ8) / 17 | Δ by best span | expected at 244's share (s a module) |"
        )
        print("|---|---:|---:|---:|---:|---:|---:|---:|")
        for name, path in rows:
            d, db, ex, cells = {}, {}, {}, []
            for t, n in TYPES:
                st = parse(path % t)[0]
                b0 = base[t]
                d[t] = sums(st, label, 1) - sums(b0, label, 1)
                db[t] = sums(st, label, 0) - sums(b0, label, 0)
                ex[t] = sum(SHARE[k] * (st[k][label][1] - b0[k][label][1]) for k in st)
                cells += [fmt(sums(st, label, 0), sums(st, label, 1)), "%+.2f" % d[t]]
            mix = lambda x: (x["v13"] + x["v13_m8"]) / 17.0
            print(
                "| %s | %s | **%+.2f** | %+.2f | %s |"
                % (
                    name,
                    " | ".join(cells),
                    mix(d),
                    mix(db),
                    "%+.2f" % mix(ex) if label == "as set" else "-",
                )
            )


def per_stage(rows):
    print("\nPer stage (best span; `/b` the solver's bound where not proven):\n")
    print("| type, stage | " + " | ".join("%s free | %s as set" % (p, p) for _, p in rows) + " |")
    print("|---|" + "---:|" * (2 * len(rows)))
    data = {
        p: {t: parse(os.path.join(HERE, "floor_%s_%s.md" % (t, p)))[0] for t, _ in TYPES}
        for _, p in rows
    }
    for t, n in TYPES:
        for k in (1, 2, 3):
            out = []
            for _, p in rows:
                for label in ("free", "as set"):
                    b, lb = data[p][t][k][label]
                    out.append("%.2f" % b if abs(b - lb) < 0.005 else "%.2f/b%.2f" % (b, lb))
            print("| %s, %d | %s |" % (n, k, " | ".join(out)))


def binding(rows):
    print(
        "\nWhat binds: the arm and step that end each stage (busiest arm, s of process); as set "
        "also the last module set and the span after it:\n"
    )
    print(
        "| variant | type, stage | free: last step (busiest) | as set: last step (busiest) | "
        "as set: last set (s) → span after it |"
    )
    print("|---|---|---|---|---|")
    for name, path in rows:
        for t, n in TYPES:
            st, sc = parse(path % t)
            for k in (1, 2, 3):
                out = []
                for label in ("free", "as set"):
                    s = sc[(k, label)]
                    last = max(s, key=lambda x: x[1])
                    load = {}
                    for t0, t1, an, op in s:
                        load[an] = load.get(an, 0.0) + t1 - t0
                    bz = max(sorted(load), key=lambda a: load[a])
                    out.append("%s %s (%s %.0f)" % (last[2], last[3], bz, load[bz]))
                ls = max(st[k]["sets"].values())
                out.append("%.2f → %.2f" % (ls, st[k]["as set"][0] - ls))
                print("| %s | %s, %d | %s |" % (name.split(":")[0], n, k, " | ".join(out)))


def main():
    rows = [(name, os.path.join(HERE, "floor_%%s_%s.md" % p)) for name, p in ROWS]
    print("### R3: the chain variants against V0 (247's R1, the checker's reach, 3 pin arms)")
    table(rows, rows[0][1], "Chain")
    per_stage([(n, p) for n, p in ROWS])
    binding(rows)
    c16 = [(name, os.path.join(HERE, "floor_%%s_%s_c16.md" % p)) for name, p in ROWS]
    if all(os.path.exists(f % t) and os.path.getsize(f % t) for _, f in c16 for t, _ in TYPES):
        print(
            "\n### R5: every variant re-solved with the pairs under C16's 50 mm kept apart "
            "(exclude_50mm.json), against V0 so re-solved"
        )
        table(c16, c16[0][1], "C16")
        per_stage([(n, p + "_c16") for n, p in ROWS])
        binding(c16)
    print("\n### R6: a fourth KR 20 once the chain is relaxed (V1), against V0 with three arms")
    table([rows[0], rows[1]] + R6, rows[0][1], "Fourth arm")
    binding(R6[1:])


if __name__ == "__main__":
    main()
