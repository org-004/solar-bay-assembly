#!/usr/bin/env python3
"""Writes the candidate layouts of run 222: a version's two layouts (BASE at 9
modules, BASE_m8 at 8) with first_rail_early, ways_when_clear or both
(layout/layout_ways.h). Nothing else changes. BASE: rover_cell_v13 (v41, the
committed candidates rover_cell_v13_r12 and _m8_r12 under rover_cell/layouts/,
run 222-r2), rover_cell_v12 (v40) or rover_cell_v11 (v39, 222-r1's pricing).

    python3 -B docs/rover-cell-transfer-rules/make_candidates.py OUT_DIR [BASE]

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
    first = sys.argv[2] if len(sys.argv) > 2 else "rover_cell_v13"
    for base in (first, first + "_m8"):
        src = json.load(open(os.path.join(layouts, base + ".json")))
        for tag, fields in FIELDS.items():
            name = f"{base}_{tag}"
            d = dict(src)
            d["name"] = name
            d["title"] = f"{base} with " + " and ".join(fields) + " (run 222, candidate)"
            d.update(fields)
            with open(os.path.join(out, name + ".json"), "w") as f:
                json.dump(d, f, indent=2)
                f.write("\n")
            print(name)


if __name__ == "__main__":
    main()
