#!/usr/bin/env python3
"""Writes rover_cell/layouts/rover_cell_v6.json (and rover_cell_v6_two.json) from rover_cell_r1h.json (run 173).

r1h (run 166: lane 1.841 m, the rover's heading counted) carried onto main with:
  - C16 (run 149): margins.clearance_m 0.050, work_clearance_m 0.015 inside a working zone;
  - run 154's fixes where they bear on it: speed_scale 0.80 / 0.75 on the KR 210s that carry
    modules (module_arm, module_arm_a), wrist_turn_deg 90 on the pin arms;
  - the changes below (LEGS_M, BOLT_LEGS_M, WAITS), each asked for by the checker or the
    planner under C16.
`--rovers 2` writes rover_cell_v6_two.json: the same cell with a second rover following the
first in on the drive-through lane (rover.rovers, layout/layout_rover.h).
Standard library only:  python3 -I docs/rover-cell-r1/make_v6.py [--rovers 2]
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
LAYOUTS = os.path.join(ROOT, "rover_cell", "layouts")

SPEED_SCALE = {
    "module_arm": 0.8,
    "module_arm_a": 0.75,
}  # run 154, within the motors carrying a module
WRIST_TURN = {"pin_arm_a": 90, "pin_arm_b": 90}  # run 154
# Changes of geometry made for C16, as the checker asked (run 173): the far poses of the pin
# arms' locate, pin and swage legs are outside the working zone and are held to 0.050 m; at
# r1h's 0.12 m the pin tool's nose stood 0.0477-0.0485 m from the rails' webs (116 rows) and
# link 3 0.028-0.033 m from the rover's body (40 rows). At 0.14 m (as run 149's v5_c16) every
# row passes.
LEGS_M = 0.14
# The bolt arm's strap_bolt legs: at r1h's 0.10 m the socket's far pose stood 0.0510 m from the
# strap, which passes the checker's 0.050 m but not the planner's 0.053 m (clearance_m + plan_pad_m):
# no move to or from a strap_bolt was found. At 0.12 m (as run 149's v5_c16) the far pose is clear.
BOLT_LEGS_M = 0.12
# The pin arms' waits: r1h's [0, -170, 160, 0, 60, 0] is folded the other way from every one of
# their work poses (joint 3 +160 against -4 to -90): a move between them passes the stretched arm
# (joint 3 near 0), and under the built bay at stages 2 and 3 at C16's 0.053 m none was found
# (bay 0 steps 117, 159, 176; run 149's lesson on the portal). These waits are in the work poses'
# family (joint 3 -110, joint 4 180 as at work), the arm folded low along its track with the tool
# tilted down; pin_arm_b's turned to -Y, 2 deg inside joint 1's margin. Clear by 0.065 m (link 3
# to the beam) and of the bay going out with the rover 0.10 m toward platform a.
WAITS = {"pin_arm_a": [0, 20, -110, 180, 100, -81.6], "pin_arm_b": [178, 20, -110, 180, 100, -60.4]}
MOVES = [
    "the pin arms' locate, pin and swage legs 0.12 -> %.2f m" % LEGS_M,
    "the bolt arm's strap_bolt legs 0.10 -> %.2f m" % BOLT_LEGS_M,
    "the pin arms wait folded in their work poses' family (joint 3 -110, not +160)",
]


def main(argv):
    rovers = 2 if "--rovers" in argv and argv[argv.index("--rovers") + 1] == "2" else 1
    with open(os.path.join(LAYOUTS, "rover_cell_r1h.json")) as f:
        d = json.load(f)
    name = "rover_cell_v6" + ("_two" if rovers == 2 else "")
    d["name"] = name
    d["title"] = (
        "The rover cell, version 6: the rover beneath the modules (rover_cell_r1h, runs 163 and "
        "166), planned under C16"
        + (", with a second rover following the first in" if rovers == 2 else "")
    )
    d["summary"] = (
        "rover_cell_r1h (run 163 re-based v4 on the owner's rover beneath the modules: no portal, "
        "lane 1.75 m, pin and bolt arms on the platforms' decks; run 166 widened the lane to "
        "1.841 m for the rover's heading error of 1.0 deg) carried onto main by run 173: C16's "
        "margins (0.050 m, 0.015 m in a working zone), run 154's speed_scale on the KR 210s that "
        "carry modules (module_arm 0.80, module_arm_a 0.75) and its 90 deg bound on the pin arms' "
        "wrist turn between a module's holes. Module order, stages and arms are r1h's. "
        + (
            "Two rovers: the next tube, gripped at the feeder while the bay is built, follows the "
            "finished bay in on the drive-through lane (rover.rovers)."
            if rovers == 2
            else "One rover: it carries the bay out and drives back for the next tube."
        )
        + (" Moves for C16: " + "; ".join(MOVES) + "." if MOVES else "")
    )
    d["margins"] = {
        "clearance_m": 0.05,
        "work_clearance_m": 0.015,
        "joint_margin_deg": d["margins"].get("joint_margin_deg", 5.0),
        "reason": "C16 (the owner, 2026-12-03; run 149): 50 mm between any two objects, 15 mm "
        "only in a working zone (a tool and its part at a still workpiece and the parts "
        "beside it).",
        "basis": "the owner's constraint C16",
    }
    for a in d["arms"]:
        if a["name"] in SPEED_SCALE:
            a["speed_scale"] = SPEED_SCALE[a["name"]]
        if a["name"] in WRIST_TURN:
            a["wrist_turn_deg"] = WRIST_TURN[a["name"]]
    for a in d["approaches"]:
        if a["kind"] in ("locate", "pin", "swage"):
            a["approach_m"] = a["retreat_m"] = LEGS_M
            a["basis"] = "ours; run 173: 0.14 m for C16 (0.12 m in r1h)"
        if a["kind"] == "strap_bolt":
            a["approach_m"] = a["retreat_m"] = BOLT_LEGS_M
            a["basis"] = "ours; run 173: 0.12 m for the planner's pad under C16 (0.10 m in r1h)"
    for a in d["arms"]:
        if a["name"] in WAITS:
            a["wait_joints_deg"] = WAITS[a["name"]]
    if rovers == 2:
        d["rover"]["rovers"] = {
            "count": 2,
            "basis": "derived (run 163, docs/rover-cell-r1/bound_r1.py, case (b)): a second rover "
            "grips the next tube at the feeder while the bay is built and follows the "
            "first in on the same profile as it carries the bay out (drive-through lane); "
            "the first keeps the bay and leaves for the field (no release in the cell).",
        }
    out = os.path.join(LAYOUTS, name + ".json")
    with open(out, "w") as f:
        json.dump(d, f, indent=2)
        f.write("\n")
    print("wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
