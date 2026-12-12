#!/usr/bin/env python3
"""Writes a line layout whose rail arms take their rails as they lie and move as mirror images:
rover_cell/layouts/<base>_rails.json from <base>.json (docs/rover-cell-rail-take/README.md).

Two things of the rail station change, nothing else of the cell:

  * the rails' stock gets "pick_x" [1, 0, 0] (layout/layout_parts.h, Stock): the gripper's x is
    along the rail in its lane at the take, as it is along the rail on the tube at the set;
  * each rail arm waits over its own lane with its elbow over its base (OVER; rail_arm_1's pose
    is rail_arm_0's mirrored in the arm's own X-Z plane: A1, A4 and A6 with the other sign), so
    each takes below its wait pose and carries its rail over its own base to the tube.

--side writes <base>_rails_side instead, the variant that does not verify: rail_arm_0's wait and
stow poses are rail_arm_1's mirrored (A1 +175), so it swings its rail round its -Y side, where
the bay before still has its last module.

Its twin of 8 is made from it by rover_cell/bay_count/make_m8.py.

  python3 -I docs/rover-cell-rail-take/make_rail_take.py [--side] [BASE]   (from the root)

BASE: rover_cell_line_k_seat unless given.
"""

import json
import os
import sys

WHAT = (
    "Rails taken as they lie (the owner's remark on the close-up, 2026-12-09): the rails' "
    "stock has pick_x, so each rail arm's jaws are along its rail at the take as at the set, "
    "and each rail arm waits over its own lane, the two poses mirror images, so both carry "
    "their rails over their own bases with the same moves."
)
SIDE = (
    "Rails taken as they lie, rail_arm_0 swinging round its -Y side: the rails' stock has "
    "pick_x and rail_arm_0's wait and stow poses are rail_arm_1's mirrored. It does not "
    "verify back to back (docs/rover-cell-rail-take/README.md)."
)
# Over its lane, the tool down 0.32 m above the take's approach and its x along X, the elbow
# over the base (rail_arm_0; rail_arm_1's is its mirror).
OVER = [-8.3, -118, -55, 180, 97, -8.3]
MIRRORED = (0, 3, 5)  # A1, A4, A6 change sign in the arm's X-Z plane's mirror.


def mirror(joints):
    return [-v if i in MIRRORED and v != 0 else v for i, v in enumerate(joints)]


def main(argv):
    side = "--side" in argv
    argv = [a for a in argv if a != "--side"]
    base = argv[1] if len(argv) > 1 else "rover_cell_line_k_seat"
    layouts = os.path.join("rover_cell", "layouts")
    with open(os.path.join(layouts, base + ".json")) as f:
        layout = json.load(f)
    arms = {a["name"]: a for a in layout["arms"]}
    stock = next((s for s in layout["stocks"] if s["name"] == "rails"), None)
    if stock is None or "rail_arm_0" not in arms or "rail_arm_1" not in arms:
        sys.exit(base + " has no rail station of two rail arms and a stock of rails")
    name = base + ("_rails_side" if side else "_rails")
    layout["name"] = name
    layout["title"] = layout["title"] + ", rails taken as they lie"
    layout["summary"] = (
        layout["summary"]
        + " "
        + (SIDE if side else WHAT)
        + " Made from "
        + base
        + " by docs/rover-cell-rail-take/make_rail_take.py."
    )
    stock["pick_x"] = [1, 0, 0]
    if side:
        for key in ("wait_joints_deg", "stow_joints_deg"):
            arms["rail_arm_0"][key] = mirror(arms["rail_arm_1"][key])
    else:
        arms["rail_arm_0"]["wait_joints_deg"] = OVER
        arms["rail_arm_1"]["wait_joints_deg"] = mirror(OVER)
    for work in layout["work"]:
        if work["kind"] == "rail_take":
            work["note"] = (
                work["note"]
                + " The jaws are along the rail as it lies in its lane (the stock's pick_x)."
            )
    path = os.path.join(layouts, name + ".json")
    with open(path, "w") as f:
        json.dump(layout, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("wrote " + path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
