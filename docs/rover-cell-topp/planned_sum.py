#!/usr/bin/env python3
"""An arm's move segments in one bay of a committed plan, as planned (task 238, AC2).

    python3 -I docs/rover-cell-topp/planned_sum.py rover_cell/plans/rover_cell_v13_m8.json module_arm_a [--bay 0]

Prints each move (step, from -> to, held, its speed scale, planned_s without the settle,
t1 - t0 with it) and the sums. Task 237 read 96.23 s for module_arm_a's 19 bay-0 moves at
8: that is the sum of t1 - t0, the settle (0.3 s a move) included. Standard library only.
"""

import argparse
import json
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("arm")
    ap.add_argument("--bay", type=int, default=0)
    a = ap.parse_args()
    with open(a.plan) as f:
        plan = json.load(f)
    bay = {s["number"]: s["bay"] for s in plan["steps"]}
    segs = [
        s
        for arm in plan["arms"]
        if arm["name"] == a.arm
        for s in arm["segments"]
        if s["kind"] == "move" and bay[s["step"]] == a.bay
    ]
    for s in segs:
        print(
            "%4d %-50s %-7s %.2f %8.3f %8.3f"
            % (
                s["step"],
                s["from"] + " -> " + s["to"],
                s["held"] or "-",
                s.get("speed_scale", 1.0),
                s["planned_s"],
                s["t1"] - s["t0"],
            )
        )
    print(
        "%s bay %d: %d moves, planned %.2f s without the settle, %.2f s with it (t1 - t0)"
        % (
            a.arm,
            a.bay,
            len(segs),
            sum(s["planned_s"] for s in segs),
            sum(s["t1"] - s["t0"] for s in segs),
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
