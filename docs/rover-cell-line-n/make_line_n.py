#!/usr/bin/env python3
"""Writes line N (task 385) as a layout: rover_cell/layouts/<name>.json, a bay of 9. Its twin of
8 is made by rover_cell/bay_count/make_m8.py.

N is line M (docs/rover-cell-line-m/make_line_m.py, task 368, v54) with its module arm (the KR 210
R2700-2 with the two-module gripper) timed within the KR 210's physics limit with the pair, 0.86
(run 369: physics minus inverse dynamics +0.131 on L's frame-2 take with frame 1's module held
0.572 m off the flange's axis; layout/torque_limits.h, kTorqueLimitKr210Pair). M timed it at
0.87 against the single-module gate of 0.88. Everything else is M's.

  python3 -I docs/rover-cell-line-n/make_line_n.py [--name NAME] [--limit X]   (from the root)
"""
import argparse
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "make_line_m", os.path.join(HERE, "..", "rover-cell-line-m", "make_line_m.py"))
LM = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(LM)

# The KR 210's limit with the pair gripper (layout/torque_limits.h): the planner refuses more.
PAIR_LIMIT = 0.86


def make(n, name, src, limit=PAIR_LIMIT):
    L = LM.make(n, name, src)
    for a in L["arms"]:
        if a["name"] == "module_arm":
            for k in ("move_torque_limit", "move_time_optimal", "leg_time_optimal"):
                a[k] = limit
    L["title"] = ("Line N (task 385): line M with its KR 210 and the two-module gripper timed "
                  "within the pair's physics limit, %.2f" % limit)
    L["summary"] = (
        "Line M (task 368, v54: line L with four KUKA KR 10 R1100-2 rivet arms carrying twin "
        "battery rivet heads on an XY float, the rivet move started early) with its module arm "
        "timed at %.2f of its motors' torque, the KR 210's physics limit with the pair gripper "
        "(run 369), in place of M's 0.87. Made by docs/rover-cell-line-n/make_line_n.py." % limit)
    return L


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="rover_cell_line_n")
    ap.add_argument("--dir", default=os.path.join("rover_cell", "layouts"))
    ap.add_argument("--limit", type=float, default=PAIR_LIMIT)
    a = ap.parse_args(argv[1:])
    with open(os.path.join("rover_cell", "layouts", "rover_cell_v16_legs.json")) as f:
        src = json.load(f)
    L = make(9, a.name, src, a.limit)
    path = os.path.join(a.dir, a.name + ".json")
    with open(path, "w") as f:
        json.dump(L, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
