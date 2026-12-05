#!/usr/bin/env python3
"""Writes the candidate layouts of run 222: v39's two layouts (rover_cell_v11 at 9
modules, rover_cell_v11_m8 at 8) with first_rail_early, ways_when_clear or both
(layout/layout_ways.h). Nothing else changes; no layout goes under rover_cell/layouts/.

    python3 -B docs/rover-cell-transfer-rules/make_candidates.py OUT_DIR

Plan each from the runfiles of //layout:plan_layout with LAYOUT_DIR=OUT_DIR:
    taskset -c 0,1 ../../plan_layout rover_cell_v11_r1 --seed 1 --summary --out PLAN
"""

import json
import os
import sys

FIELDS = {
    "r1": {"first_rail_early": True},
    "r2": {"ways_when_clear": True},
    "r12": {"first_rail_early": True, "ways_when_clear": True},
}


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    layouts = os.path.join(here, "..", "..", "rover_cell", "layouts")
    for base in ("rover_cell_v11", "rover_cell_v11_m8"):
        src = json.load(open(os.path.join(layouts, base + ".json")))
        for tag, fields in FIELDS.items():
            name = f"{base}_{tag}"
            d = dict(src)
            d["name"] = name
            d.update(fields)
            with open(os.path.join(out, name + ".json"), "w") as f:
                json.dump(d, f, indent=2)
                f.write("\n")
            print(name)


if __name__ == "__main__":
    main()
