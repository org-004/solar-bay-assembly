#!/usr/bin/env python3
"""Two physics records of bay 0 side by side (task 442): clips, each arm's worst motor force over
its limit, the module arms' worst on their carries, set-down along and across, least clearance.

  python3 -I docs/rover-cell-line-p-round/physics_compare.py A.json B.json
"""

import json
import sys


def steps(rec):
    for t in rec["takes"]:
        for s in t["steps"]:
            yield s
    for r in rec["rails"]:
        yield r["step"]
    for s in rec["arm_steps"]:
        yield s


def figures(path):
    with open(path) as f:
        rec = json.load(f)
    out = {"clips": 0, "steps": 0, "arm": {}, "least": (1e9, "")}
    for s in steps(rec):
        out["steps"] += 1
        ratio = max(s["torque_ratio"])
        out["clips"] += ratio >= 1.0
        a = out["arm"].setdefault(s["arm"], (0.0, 0, ""))
        if ratio > a[0]:
            j = s["torque_ratio"].index(ratio)
            out["arm"][s["arm"]] = (ratio, s["number"], "j%d %s" % (j + 1, s["what"]))
        if s["least_clearance_m"] < out["least"][0]:
            out["least"] = (
                s["least_clearance_m"],
                "%s, step %d: %s" % (s["arm"], s["number"], s["least_clearance_pair"]),
            )
    sd = [t["set_down"] for t in rec["takes"]]
    out["along"] = max(abs(x["along_mm"]) for x in sd)
    out["across"] = max(abs(x["across_mm"]) for x in sd)
    out["yaw"] = max(abs(x["yaw_deg"]) for x in sd)
    out["along_mean"] = sum(x["along_mm"] for x in sd) / len(sd)
    out["module_least"] = min(s["least_clearance_m"] for t in rec["takes"] for s in t["steps"])
    return out


def main(argv):
    a, b = figures(argv[1]), figures(argv[2])
    print("%-40s %-34s %-34s" % ("", argv[1].split("/")[-1], argv[2].split("/")[-1]))
    print(
        "%-40s %-34s %-34s"
        % (
            "steps run / clipped",
            "%d / %d" % (a["steps"], a["clips"]),
            "%d / %d" % (b["steps"], b["clips"]),
        )
    )
    for arm in sorted(set(a["arm"]) | set(b["arm"])):
        fa, fb = a["arm"].get(arm, (0, 0, "")), b["arm"].get(arm, (0, 0, ""))
        print(
            "%-40s %-34s %-34s"
            % (
                "worst motor " + arm,
                "%.4f %s" % (fa[0], fa[2])[:34],
                "%.4f %s" % (fb[0], fb[2])[:34],
            )
        )
    for k, label in (
        ("along", "set-down |along| max, mm"),
        ("along_mean", "set-down along mean, mm"),
        ("across", "set-down |across| max, mm"),
        ("yaw", "set-down |yaw| max, deg"),
        ("module_least", "least clearance, module steps, m"),
    ):
        print("%-40s %-34.4f %-34.4f" % (label, a[k], b[k]))
    print("%-40s %-34.4f %-34.4f" % ("least clearance, all steps, m", a["least"][0], b["least"][0]))
    print("  A: " + a["least"][1])
    print("  B: " + b["least"][1])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
