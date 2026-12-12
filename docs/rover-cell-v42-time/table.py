#!/usr/bin/env python3
"""Task 257: R2's per-stage table and R3's re-plan table from the files of this directory.

    python3 -I docs/rover-cell-v42-time/table.py            (from the repository's root)

R2: plan span and module sets (the plans), re-time variants (retime.py), and the pin side's floors
as set (234's tools `pin_floor_<t>.md`; 242's `floor_<t>_c_pins.md`; 251's V0 and V1 with
`--exclude`, `floor_<t>_v0_c16.md`, `floor_<t>_v1_c16.md`). R3: every `replan/<lever>_<name>.txt`
(`plan_layout --summary`) against the committed plans' cycle_s.
"""

import glob
import os
import re
import sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import retime as rt  # noqa: E402

BASE = {"rover_cell_v14": 390.8073, "rover_cell_v14_m8": 354.8581}


def floor_rows(path):
    """{stage: (free, as set)} from a floor file's table (first number of each column)."""
    out = {}
    head = None
    for line in open(path):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("| stage |"):
            head = cells
            continue
        if head and re.match(r"^\| [123] \|", line):
            fi = next(i for i, h in enumerate(head) if h.startswith("free"))
            ai = next(i for i, h in enumerate(head) if h.startswith("as set"))
            num = lambda c: float(re.match(r"[\d.]+", c).group(0))
            out[int(cells[0])] = (num(cells[fi]), num(cells[ai]))
            if "plan's split, as set" in head:
                out[(int(cells[0]), "split")] = num(cells[head.index("plan's split, as set")])
    return out


def r2(t):
    plan = rt.json.load(open("rover_cell/plans/rover_cell_%s.json" % t))
    f234 = floor_rows("%s/pin_floor_%s.md" % (D, t))
    f242 = floor_rows("%s/floor_%s_c_pins.md" % (D, t))
    v0 = floor_rows("%s/floor_%s_v0_c16.md" % (D, t))
    v1 = floor_rows("%s/floor_%s_v1_c16.md" % (D, t))
    print("\n### %s, bay 0 (s from the stage's opening; floors as set, proven)\n" % plan["layout"])
    print(
        "| stage | plan span | last set ends | floor at the plan's split (234) | floor, best "
        "split (234) | 242: pin_arm_c locates too | 251 V0, --exclude | 251 V1, --exclude | "
        "re-time: no passing waits | re-time: V1, plan's arms | re-time: 242's C + V1 |"
    )
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for k, (o, c) in enumerate(rt.stages(plan, 0)):
        acts, sets = rt.stage_model(plan, 0, o, c)
        e0, _ = rt.run(acts, sets, o, "V0", True, False)
        close = c - e0
        nopass = rt.run(acts, sets, o, "V0", False, False)[0] + close - o
        v1rt = rt.run(acts, sets, o, "V1", True, False)[0] + close - o
        cv1 = rt.run(rt.with_c(acts), sets, o, "V1", True, False)[0] + close - o
        f = lambda v: "blocked" if v != v else "%.2f" % v
        s = k + 1
        print(
            "| %d | %.2f | %.2f | %.2f | %.2f | %.2f | %.2f | %.2f | %s | %s | %s |"
            % (
                s,
                c - o,
                max(sets.values()) - o,
                f234[(s, "split")],
                f234[s][1],
                f242[s][1],
                v0[s][1],
                v1[s][1],
                f(nopass),
                f(v1rt),
                f(cv1),
            )
        )


def set_binders(plan, bay, o, c):
    """[(module, set end, binder, margin)] of a stage's sets, as sets.py reads them."""
    steps = [x for x in plan["steps"] if x.get("bay", 0) == bay]
    by = {x["what"]: x for x in steps}
    out = []
    for x in sorted(
        [
            x
            for x in steps
            if re.match(r"set module \d+$", x["what"]) and o - 1e-6 <= x["end"] <= c + 1e-6
        ],
        key=lambda x: x["start"],
    ):
        m = int(x["what"].split()[-1])
        cands = {"take": by["take module %d" % m]["end"], "opening": o}
        for r in (m, m + 1):
            if "bolt rail %d" % r in by:
                cands["bolt rail %d" % r] = by["bolt rail %d" % r]["end"]
        for a in plan["arms"]:
            if a["name"] == "module_arm_a":
                for g in a["segments"]:
                    if (
                        g["kind"] == "wait"
                        and "pin_arm_c" in g["reason"]
                        and x["start"] - 1e-6 <= g["t1"] <= x["end"] + 1e-6
                    ):
                        cands["magazine"] = g["t1"]
        top = sorted(cands.items(), key=lambda kv: -kv[1])
        out.append((m, x["end"], top[0][0], x["start"] - cands["take"], top[0][1] - top[1][1]))
    return out


def rails_ahead(t):
    """Re-time: a stage's sets not held by the rails' bolts (and stage 1's first set not by
    rails 0-1, their bolts and pin_arm_c's magazine): each such set, and the sets after it, earlier
    by what held it beyond its own take."""
    plan = rt.json.load(open("rover_cell/plans/rover_cell_%s.json" % t))
    print(
        "\n### %s, bay 0: the sets not held by the rails and bolts (re-time, s)\n" % plan["layout"]
    )
    print(
        "| stage | sets: module (binder, s beyond its take) | plan span | first set not held | "
        "later sets not held by bolts | both | every set at the opening |"
    )
    print("|---|---|---:|---:|---:|---:|---:|")
    for k, (o, c) in enumerate(rt.stages(plan, 0)):
        acts, sets = rt.stage_model(plan, 0, o, c)
        close = c - rt.run(acts, sets, o, "V0", True, False)[0]
        b = set_binders(plan, 0, o, c)

        def span(first, later):
            # The first set alone moves (the next take follows the set before it, held by its own
            # bolts); a later set held by bolts moves by its margin, and the sets after it with it.
            ns, shift = dict(sets), 0.0
            for i, (m, end, who, beyond, margin) in enumerate(b):
                if i > 0 and later and who.startswith("bolt"):
                    shift += margin
                ns[m] = end - (beyond if i == 0 and first else shift)
            return rt.run(acts, ns, o, "V0", True, False)[0] + close - o

        print(
            "| %d | %s | %.2f | %.2f | %.2f | %.2f | %.2f |"
            % (
                k + 1,
                ", ".join("%d (%s, %.2f)" % (m, w, bb) for m, _, w, bb, _ in b),
                c - o,
                span(True, False),
                span(False, True),
                span(True, True),
                rt.run(acts, sets, o, "V0", True, True)[0] + close - o,
            )
        )


def summary(path):
    txt = open(path).read()
    g = lambda k: float(re.search(r"^%s: ([\d.]+)" % k, txt, re.M).group(1))
    ok = "complete: true" in txt and "fault:" not in txt
    return g("cycle_s"), g("one_bay_s"), ok


def r3():
    print("\n### R3's re-plans (three bays, seed 1; s off the committed plan)\n")
    print(
        "| lever | cycle_s at 9 (Δ) | cycle_s at 8 (Δ) | mix s a module (Δ) | one_bay_s 9 / 8 | complete |"
    )
    print("|---|---:|---:|---:|---:|---|")
    for lever in sorted(
        {
            os.path.basename(p).split("_rover_cell")[0]
            for p in glob.glob(D + "/replan/*_rover_cell_*.txt")
        }
    ):
        r = {}
        for n in BASE:
            p = "%s/replan/%s_%s.txt" % (D, lever, n)
            if os.path.exists(p):
                r[n] = summary(p)
        if len(r) < 2:
            n = list(r)[0]
            print(
                "| %s | %s | | | %.2f | %s |"
                % (lever, "%.2f (%+.2f)" % (r[n][0], r[n][0] - BASE[n]), r[n][1], r[n][2])
            )
            continue
        c9, c8 = r["rover_cell_v14"], r["rover_cell_v14_m8"]
        mix = (c9[0] + c8[0]) / 17
        base = (BASE["rover_cell_v14"] + BASE["rover_cell_v14_m8"]) / 17
        print(
            "| %s | %.2f (%+.2f) | %.2f (%+.2f) | %.2f (%+.2f) | %.2f / %.2f | %s |"
            % (
                lever,
                c9[0],
                c9[0] - BASE["rover_cell_v14"],
                c8[0],
                c8[0] - BASE["rover_cell_v14_m8"],
                mix,
                mix - base,
                c9[1],
                c8[1],
                "yes" if c9[2] and c8[2] else "NO",
            )
        )


def account_totals(path):
    """[(term, source, bay 0 total)], [(term, source, cycle_s total)] from an account file."""
    secs, cur = {}, None
    for line in open(path):
        if line.startswith("## "):
            cur = line[3:].strip()
            secs[cur] = []
        elif (
            cur
            and line.startswith("| ")
            and not line.startswith("| term")
            and line.count("|") >= 4
            and cur.startswith(("Bay 0 (", "Three bays"))
        ):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            secs[cur].append((cells[0], cells[1], cells[-1]))
    return [secs[k] for k in secs if k.startswith(("Bay 0 (", "Three bays"))]


def r1():
    print("## R1: from the floor to the plan (s; account_v14*.md, `total` columns)\n")
    a9, c9 = account_totals(D + "/account_v14.md")
    a8, c8 = account_totals(D + "/account_v14_m8.md")
    keys = []
    for rows in (a9, c9, a8, c8):
        for t, src, _ in rows:
            if t not in [k[0] for k in keys]:
                keys.append((t, src))
    print("| term | source | 9, bay 0 | 9, cycle_s | 8, bay 0 | 8, cycle_s |")
    print("|---|---|---:|---:|---:|---:|")
    for t, src in keys:
        vals = [dict((r[0], r[2]) for r in rows).get(t, "") for rows in (a9, c9, a8, c8)]
        print("| %s | %s | %s |" % (t, src, " | ".join(vals)))
    print()


def main():
    r1()
    print("## R2: each stage of bay 0, held where, and the pin side's floors")
    for t in ("v14", "v14_m8"):
        r2(t)
    for t in ("v14", "v14_m8"):
        rails_ahead(t)
    r3()
    return 0


if __name__ == "__main__":
    sys.exit(main())
