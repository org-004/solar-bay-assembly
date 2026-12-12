#!/usr/bin/env python3
"""Task 223: rover_cell_v12, v11 with the KR 20 pin arms and the KR 10 bolt arm timed from their torque.

    python3 -I docs/rover-cell-r1/make_small_torque.py      (from the root) writes rover_cell_v12

rover_cell_v12 is rover_cell_v11 (chosen v39) with one change: pin_arm_a and pin_arm_b (KR 20
R1810-2) get move_torque_limit 0.86 and bolt_arm (KR 10 R1100-2) 0.85 (layout/layout_parts.h,
run 187): the planner times each of their moves and legs at the largest speed scale (0.30 to 1
by 0.01) at which the move's inverse dynamics, the held part rigid, ask at most that fraction of
every motor's limit. Task 220's torque gate holds these models to 0.87 and 0.86 (physics-safe:
1.0 less physics' largest excess over inverse dynamics); the timing limit is one hundredth
below the gate's, as the KR 210s time at 0.90 under a gate of 0.92. The KR 210s keep 0.90.
v11 timed the small arms from datasheet joint speeds and accelerations only; by inverse dynamics
its plan asks up to 1.4499 of pin_arm_b's j2 (task 220), and physics finds 118 of 173 steps of
bay 0 infeasible (task 204). This is a correction of v39, not an improvement.

The 8-module twin is made from it by rover_cell/bay_count/make_m8.py. Standard library only.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
LAYOUTS = os.path.join(ROOT, "rover_cell", "layouts")

TORQUE_LIMIT = {"pin_arm_a": 0.86, "pin_arm_b": 0.86, "bolt_arm": 0.85}  # gate less 0.01


def main(argv):
    src, name = "rover_cell_v11", "rover_cell_v12"
    if len(argv) > 1 and argv[1:] != [name]:
        print("usage: make_small_torque.py [%s]" % name, file=sys.stderr)
        return 2
    with open(os.path.join(LAYOUTS, src + ".json")) as f:
        d = json.load(f)
    d["name"] = name
    d["title"] = (
        "The rover cell, version 12: rover_cell_v11 with every arm's moves timed "
        "within its motors' torque (a correction, task 223)"
    )
    d["summary"] = (
        src + " with each move and leg of the KR 20 pin arms and the KR 10 bolt arm timed from "
        "its own torque (task 223), as the KR 210s' since run 187: move_torque_limit 0.86 on "
        "pin_arm_a and pin_arm_b and 0.85 on bolt_arm, one hundredth below task 220's gate "
        "(0.87, 0.86). A correction: v11 drove KR 20 j2 at about 10 rad/s^2 and asked up to "
        "1.45 of its torque. " + src + ": " + d["summary"]
    )
    for a in d["arms"]:
        if a["name"] in TORQUE_LIMIT:
            if "speed_scale" in a or "move_torque_limit" in a:
                print("%s already has a speed field" % a["name"], file=sys.stderr)
                return 1
            a["move_torque_limit"] = TORQUE_LIMIT[a["name"]]
    out = os.path.join(LAYOUTS, name + ".json")
    with open(out, "w") as f:
        json.dump(d, f, indent=2)
        f.write("\n")
    print("wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
