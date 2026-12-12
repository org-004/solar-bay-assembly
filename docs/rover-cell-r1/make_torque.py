#!/usr/bin/env python3
"""Run 187: the layouts with each KR 210 move timed from its own torque.

    python3 -I docs/rover-cell-r1/make_torque.py [NAME]...   writes the named ones (all: none named)

  rover_cell_v9      from rover_cell_v6      (run 173, one rover)
  rover_cell_v9_two  from rover_cell_v6_two  (run 173, a second rover follows the bay out)
  rover_cell_v10     from rover_cell_v8      (run 193: run 142's module order, two rovers, legs
                                              from sources)
  rover_cell_v11     from rover_cell_v8_ta   (run 192: v8 with take_ahead, chosen v35; task 209)

The 8-module twin of v11 is made from it by rover_cell/bay_count/make_m8.py.

Each is its source with one change: the two KR 210s (module_arm, which sets the rails, and
module_arm_a, which sets the modules) lose speed_scale (0.80 and 0.75, run 154: the worst move
set it for every move) and get move_torque_limit 0.90 (layout/layout_parts.h): the planner times
each of their moves at the largest speed scale (0.30 to 1 by 0.01) at which the move's inverse
dynamics, the held part rigid, ask at most 0.90 of every motor's limit. 0.90 as run 045: on v6's
takes and rail set inverse dynamics ran 0.005 to 0.05 below physics (servo feedback on joint 1),
so physics stays below 1.0.
Run 187's evidence is in docs/rover-cell-r1/run187/. Standard library only.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
LAYOUTS = os.path.join(ROOT, "rover_cell", "layouts")

TORQUE_LIMIT = {"module_arm": 0.90, "module_arm_a": 0.90}  # run 187, in place of speed_scale
MADE = {
    "rover_cell_v9": ("rover_cell_v6", "9"),
    "rover_cell_v9_two": ("rover_cell_v6_two", "9"),
    "rover_cell_v10": ("rover_cell_v8", "10"),
    "rover_cell_v11": ("rover_cell_v8_ta", "11"),
}


def make(name, src, version):
    with open(os.path.join(LAYOUTS, src + ".json")) as f:
        d = json.load(f)
    d["name"] = name
    title = d["title"].split(":", 1)
    d["title"] = "The rover cell, version %s:%s, each KR 210 move as fast as its torque allows" % (
        version,
        title[1] if len(title) == 2 else " " + d["title"],
    )
    d["summary"] = (
        src + " with each move of the two KR 210s timed from its own torque (run 187): "
        "speed_scale 0.80 / 0.75 (run 154, set by the worst move and applied to every move) "
        "replaced by move_torque_limit 0.90, the largest speed scale per move at which inverse "
        "dynamics ask at most 0.90 of every motor. " + src + ": " + d["summary"]
    )
    for a in d["arms"]:
        if a["name"] in TORQUE_LIMIT:
            a.pop("speed_scale", None)
            a["move_torque_limit"] = TORQUE_LIMIT[a["name"]]
    out = os.path.join(LAYOUTS, name + ".json")
    with open(out, "w") as f:
        json.dump(d, f, indent=2)
        f.write("\n")
    print("wrote", out)


def main(argv):
    for name in argv[1:] or MADE:
        if name not in MADE:
            print("unknown layout %s; known: %s" % (name, ", ".join(MADE)), file=sys.stderr)
            return 2
        make(name, *MADE[name])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
