#!/usr/bin/env python3
"""Writes rover_cell/layouts/rover_cell_v7.json (and rover_cell_v7_two.json) from rover_cell_v6 (run 187).

v6 (run 173) with one change: the two KR 210s (module_arm, which sets the rails, and module_arm_a,
which sets the modules) lose speed_scale (0.80 and 0.75, run 154: the worst move set it for every
move) and get move_torque_limit 0.90 (layout/layout_parts.h): the planner times each of their moves
at the largest speed scale (0.30 to 1 by 0.01) at which the move's inverse dynamics, the held part
rigid, ask at most 0.90 of every motor's limit. 0.90 as run 045: inverse dynamics ran 0.025 to 0.05
below physics on v6's takes (run 187; servo feedback on joint 1), so physics stays below 1.0.
`--rovers 2` writes rover_cell_v7_two.json from rover_cell_v6_two.json.
Standard library only:  python3 -I docs/rover-cell-r1/make_v7.py [--rovers 2]
Run 187's evidence is in docs/rover-cell-r1/run187/: plan_layout --summary of both layouts at seeds
1 and 2 (v7_s1.txt ...; the committed plans are seed 1's), //layout:torque_moves of v6 (with
--limit 0.9), v7 and v7_two, and the end of run_physics --bay 0 of v7 and v7_two (phys_*.txt).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
LAYOUTS = os.path.join(ROOT, "rover_cell", "layouts")

TORQUE_LIMIT = {"module_arm": 0.90, "module_arm_a": 0.90}   # run 187, in place of speed_scale


def main(argv):
    two = "--rovers" in argv and argv[argv.index("--rovers") + 1] == "2"
    src = "rover_cell_v6" + ("_two" if two else "")
    with open(os.path.join(LAYOUTS, src + ".json")) as f:
        d = json.load(f)
    name = "rover_cell_v7" + ("_two" if two else "")
    d["name"] = name
    d["title"] = d["title"].replace("version 6", "version 7") + (
        ", each KR 210 move as fast as its torque allows")
    d["summary"] = (
        src + " (run 173) with each move of the two KR 210s timed from its own torque (run 187): "
        "speed_scale 0.80 / 0.75 (run 154, set by the worst move and applied to every move) "
        "replaced by move_torque_limit 0.90, the largest speed scale per move at which inverse "
        "dynamics ask at most 0.90 of every motor. " + d["summary"])
    for a in d["arms"]:
        if a["name"] in TORQUE_LIMIT:
            a.pop("speed_scale", None)
            a["move_torque_limit"] = TORQUE_LIMIT[a["name"]]
    out = os.path.join(LAYOUTS, name + ".json")
    with open(out, "w") as f:
        json.dump(d, f, indent=2)
        f.write("\n")
    print("wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
