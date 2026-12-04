#!/usr/bin/env python3
"""Run 176: compare two committed plans step by step (kind, arm, duration, path).
python3 -I tools/r176/diff_plans.py A.json B.json"""
import json, sys
from collections import defaultdict


def load(p):
    d = json.load(open(p))
    return d


a, b = load(sys.argv[1]), load(sys.argv[2])
print(f"bay_planned_s {a['bay_planned_s']:.3f} -> {b['bay_planned_s']:.3f}; bay_model_s {a['bay_model_s']:.3f} -> {b['bay_model_s']:.3f}")
for key in ("steps", "events"):
    A, B = a.get(key, []), b.get(key, [])
    print(f"{key}: {len(A)} -> {len(B)}")
SA, SB = a["steps"], b["steps"]
same_time = 0
diffs = []
for x, y in zip(SA, SB):
    assert (x["what"], x["arm"]) == (y["what"], y["arm"]), (x, y)
    dx, dy = x["end"] - x["start"], y["end"] - y["start"]
    if abs(dx - dy) < 1e-3:  # 1 ms: below it, rounding of the schedule
        same_time += 1
    else:
        diffs.append((dy - dx, x["what"], x["arm"], x["bay"], dx, dy))
print(f"steps with the same duration {same_time} of {len(SA)}; differing {len(diffs)}, net {sum(d[0] for d in diffs):+.2f} s")
EA, EB = a["events"], b["events"]
same_path = 0
kinds = defaultdict(int)
for x, y in zip(EA, EB):
    if x.get("path") == y.get("path"):
        same_path += 1
    else:
        kinds[x.get("kind")] += 1
print(f"events with the same path {same_path} of {len(EA)}; differing by kind: {dict(kinds)}")
diffs.sort()
print("largest changes of a step's duration (s):")
for d in diffs[:6] + diffs[-6:]:
    print(f"  {d[0]:+.3f} bay {d[3]} {d[2]}: {d[1]}: {d[4]:.3f} -> {d[5]:.3f}")
per = defaultdict(lambda: [0, 0.0])
for d in diffs:
    what = d[1].split(" ")[0] + (" " + d[1].split(" ")[1] if d[1].split(" ")[0] in ("bolt", "back", "take", "set") else "")
    per[(d[2], what)][0] += 1
    per[(d[2], what)][1] += d[0]
print("by arm and step kind (count over 3 bays, net s over 3 bays):")
for k, (n, t) in sorted(per.items(), key=lambda kv: kv[1][1]):
    print(f"  {k[0]:13s} {k[1]:22s} {n:3d} {t:+8.2f}")
