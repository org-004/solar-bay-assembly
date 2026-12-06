#!/usr/bin/env python3
"""The planned time of each arm's `move` segments in one bay of a committed plan (task 241).

    python3 -B docs/rover-cell-topp/planned.py [PLAN.json ...] [--bay N]

Default plans: rover_cell/plans/rover_cell_v13_m8.json and rover_cell_v13.json.
Per arm: the number of moves, the sum of planned_s (the move's motion) and of
t1 - t0 (with the 0.3 s settle each; run 237's 96.23 s for module_arm_a at 8 is
this one). Needs only python3, from the repository root.
"""

import argparse
import json
import sys


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("plans", nargs="*", default=["rover_cell/plans/rover_cell_v13_m8.json",
                                                  "rover_cell/plans/rover_cell_v13.json"])
    ap.add_argument("--bay", type=int, default=0)
    o = ap.parse_args()
    for f in o.plans:
        p = json.load(open(f))
        bay = {s["number"]: s["bay"] for s in p["steps"]}
        print("%s, bay %d:" % (p["layout"], o.bay))
        for a in p["arms"]:
            mv = [s for s in a["segments"] if s["kind"] == "move" and bay[s["step"]] == o.bay]
            print("  %-13s %2d moves  planned_s %7.2f  with settles %7.2f" % (
                a["name"], len(mv), sum(s["planned_s"] for s in mv),
                sum(s["t1"] - s["t0"] for s in mv)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
