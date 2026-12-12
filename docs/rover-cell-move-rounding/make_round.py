#!/usr/bin/env python3
"""Writes a line layout whose moves round their corners as far as their own free-test allows:
rover_cell/layouts/<base>_round.json from <base>.json (docs/rover-cell-move-rounding/README.md).

One field is added, "move_rounding" (layout/layout.h): nothing of the cell changes, only how its
moves are timed through the corners their searches gave them.

Its twin of 8 is made from it by rover_cell/bay_count/make_m8.py.

  python3 -I docs/rover-cell-move-rounding/make_round.py [BASE]   (from the root)

BASE: rover_cell_line_k_seat_rails unless given.
"""

import json
import os
import sys

ROUNDING = 0.3  # rad; 0.5 (the most a layout may ask) gains nothing on this cell (README).
WHAT = (
    "Moves that do not halt at their corners (the owner's remark on the modules close-up, "
    "2026-12-09): move_rounding %s lets each move round its corners up to that many radians "
    "off its waypoints, as far as the rounded path is free by the test its edges passed, "
    "where before every sharp corner of a carry was a stop." % ROUNDING
)


def main(argv):
    base = argv[1] if len(argv) > 1 else "rover_cell_line_k_seat_rails"
    layouts = os.path.join("rover_cell", "layouts")
    with open(os.path.join(layouts, base + ".json")) as f:
        layout = json.load(f)
    name = base + "_round"
    layout["name"] = name
    layout["title"] = layout["title"] + ", moves rounded"
    layout["summary"] = (
        layout["summary"]
        + " "
        + WHAT
        + " Made from "
        + base
        + " by docs/rover-cell-move-rounding/make_round.py."
    )
    layout["move_rounding"] = ROUNDING
    path = os.path.join(layouts, name + ".json")
    with open(path, "w") as f:
        json.dump(layout, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("wrote " + path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
