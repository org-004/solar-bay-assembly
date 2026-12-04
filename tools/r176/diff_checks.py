#!/usr/bin/env python3
"""Run 176: the check rows of two check_layout CSV outputs that differ.
python3 -I tools/r176/diff_checks.py A.csv B.csv"""
import csv, sys


def rows(p):
    out = {}
    with open(p) as f:
        lines = [l for l in f if not l.startswith("#") and l.strip()]
    rd = csv.reader(lines)
    head = next(rd)
    for r in rd:
        if len(r) < 9:
            continue
        key = tuple(r[:4])
        out.setdefault(key, []).append(r)
    return head, out


ha, a = rows(sys.argv[1])
hb, b = rows(sys.argv[2])
same = diff = 0
for k in sorted(set(a) | set(b)):
    ra, rb = a.get(k, []), b.get(k, [])
    if ra == rb:
        same += len(ra)
        continue
    for i in range(max(len(ra), len(rb))):
        x = ra[i] if i < len(ra) else None
        y = rb[i] if i < len(rb) else None
        if x == y:
            same += 1
            continue
        diff += 1
        fx = "-" if x is None else f"{x[4]} {x[5]} {x[7]}"
        fy = "-" if y is None else f"{y[4]} {y[5]} {y[7]}"
        print(f"{'/'.join(k)} | A: {fx} | B: {fy} | B detail: {'' if y is None else y[8][:110]}")
print(f"# {same} rows identical, {diff} differ")
