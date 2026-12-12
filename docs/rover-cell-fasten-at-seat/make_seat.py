#!/usr/bin/env python3
"""Writes a line layout with its fasteners at the seat (line.fasten_at_seat,
layout/layout_seat.h): rover_cell/layouts/<base>_seat.json from <base>.json.

Nothing of the cell changes: stations, arms, tools, poses, process times and
clearances are the base's. Only the field is set and the words that name the
order (title, summary, the line's note, the notes of the set and fastening
work). Its twin of 8 is made from it by rover_cell/bay_count/make_m8.py.

  python3 -I docs/rover-cell-fasten-at-seat/make_seat.py [BASE]   (from the root)

BASE: rover_cell_line_k unless given.
"""

import json
import os
import sys

SEAT = (
    "Fasteners at the seat (the owner, 2026-12-08; line.fasten_at_seat): each nut arm and "
    "each rivet arm is at its work pose before its rail or module is set down, and its work "
    "starts when the part is seated, so the set and the fastening run together."
)
NOTES = {
    "rail_set": " With line.fasten_at_seat the nut arm waits at the strap as the rail comes down.",
    "module_set": " With line.fasten_at_seat the rivet noses wait in the rails' hats as the module "
    "comes down, and its tack rivets are set during the set.",
    "strap_bolt": " With line.fasten_at_seat the arm is at the bolt before the rail is set and "
    "starts when it is seated.",
    "rivet": " With line.fasten_at_seat the arm is at its first hole before the module is set and "
    "starts when it is seated.",
}


def main(argv):
    base = argv[1] if len(argv) > 1 else "rover_cell_line_k"
    layouts = os.path.join("rover_cell", "layouts")
    with open(os.path.join(layouts, base + ".json")) as f:
        layout = json.load(f)
    if not layout.get("line"):
        sys.exit(base + " is not a line")
    name = base + "_seat"
    layout["name"] = name
    layout["title"] = layout["title"] + ", fasteners at the seat"
    layout["summary"] = (
        layout["summary"]
        + " "
        + SEAT
        + " Made from "
        + base
        + " by docs/rover-cell-fasten-at-seat/make_seat.py."
    )
    layout["line"]["fasten_at_seat"] = True
    layout["line"]["note"] = layout["line"]["note"] + " " + SEAT
    for work in layout["work"]:
        if work["kind"] in NOTES:
            work["note"] = work["note"] + NOTES[work["kind"]]
    path = os.path.join(layouts, name + ".json")
    with open(path, "w") as f:
        json.dump(layout, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("wrote " + path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
