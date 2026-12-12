#!/usr/bin/env python3
"""Writes a line layout whose arms may wait at a set's approach pose (line.wait_at_approach,
layout/layout_hover.h): rover_cell/layouts/<base>_hover.json from <base>.json
(docs/rover-cell-wait-at-approach/README.md).

Nothing of the cell changes: stations, arms, tools, poses, process times and clearances are the
base's. Only the field is set and the words that name it. Its twin of 8 is made from it by
rover_cell/bay_count/make_m8.py.

  python3 -I docs/rover-cell-wait-at-approach/make_hover.py [BASE]   (from the root)

BASE: rover_cell_line_k_seat_rails_round unless given.
"""

import json
import os
import sys

HOVER = (
    "A wait at the approach pose (the owner, 2026-12-09; line.wait_at_approach): an arm "
    "that carries a rail or a module to its set and finds its way down taken may make "
    "the carry and wait above the place, where before it could wait only before the carry."
)


def main(argv):
    base = argv[1] if len(argv) > 1 else "rover_cell_line_k_seat_rails_round"
    layouts = os.path.join("rover_cell", "layouts")
    with open(os.path.join(layouts, base + ".json")) as f:
        layout = json.load(f)
    if not layout.get("line"):
        sys.exit(base + " is not a line")
    name = base + "_hover"
    layout["name"] = name
    layout["title"] = layout["title"] + ", waits at the approach pose"
    layout["summary"] = (
        layout["summary"]
        + " "
        + HOVER
        + " Made from "
        + base
        + " by docs/rover-cell-wait-at-approach/make_hover.py."
    )
    layout["line"]["wait_at_approach"] = True
    layout["line"]["note"] = layout["line"]["note"] + " " + HOVER
    path = os.path.join(layouts, name + ".json")
    with open(path, "w") as f:
        json.dump(layout, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("wrote " + path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
