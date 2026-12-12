#!/usr/bin/env python3
"""Task 438: one row a take from a run_physics trace (trace.patch, SBA_SETDOWN_TRACE=<file>).

Per take: the module's place in the tool's frame just before the grip, less the plan's (y: the
tool's y, which the carry turns to along the tube; z: along the tool's axis), mm; at the last
sample before the release, the tool tip's error (achieved less commanded) along the tube and in
all, and the module's set-down along the tube; and the set-down at the end of the settling.
Usage: trace_table.py TRACE...
"""

import sys, re, collections


def parse(path):
    takes = collections.OrderedDict()
    hold = {}
    for line in open(path):
        f = line.split()
        if f[0] == "HOLD":
            hold[int(f[1][1:])] = line
            continue
        if not f[0].startswith("T"):
            continue
        T = int(f[0][1:])
        M = int(f[1][1:])
        if T < 0:
            continue
        i = f.index("tip")
        tip = list(map(float, f[i + 1 : i + 4]))
        i = f.index("mod")
        mod = list(map(float, f[i + 1 : i + 4]))
        i = f.index("intip")
        intip = list(map(float, f[i + 1 : i + 4]))
        i = f.index("plan")
        plan = list(map(float, f[i + 1 : i + 4]))
        rec = dict(
            t=float(f[2]),
            step=int(f[3]),
            kind=f[4],
            g=f[5] == "g1",
            r=f[6] == "r1",
            tip=tip,
            mod=mod,
            intip=intip,
            plan=plan,
        )
        takes.setdefault(T, dict(M=M, rows=[]))["rows"].append(rec)
    out = []
    for T, d in takes.items():
        rows = d["rows"]
        before = [r for r in rows if not r["g"]][-1]  # just before the grip
        grip = [r for r in rows if r["g"]][0]
        rel = [r for r in rows if r["g"] and not r["r"]][-1]  # last sample before release
        end = rows[-1]
        out.append((T, d["M"], before, grip, rel, end))
    return out, hold


for path in sys.argv[1:]:
    out, hold = parse(path)
    print(path)
    print(
        "take module | before grip: module in tool y,z minus plan (mm) | at release: tip along cmd-vs-achieved, module along | end: module along"
    )
    for T, M, b, g, r, e in out:
        print(
            "%2d %d | %+.4f %+.4f | step %d %s t %.2f tip_along %+.4f tip_err %.4f mod_along %+.4f | %+.4f"
            % (
                T,
                M,
                b["intip"][1] - b["plan"][1],
                b["intip"][2] - b["plan"][2],
                r["step"],
                r["kind"],
                r["t"],
                r["tip"][1],
                sum(x * x for x in r["tip"]) ** 0.5,
                r["mod"][1],
                e["mod"][1],
            )
        )
