#!/usr/bin/env python3
"""Writes layouts/rover_cell_v4.json from layouts/rover_cell_v2_ma2.json (run 130).

v4 is run 125's rover_cell_v2_ma2 (v2 and a second KR 210, module_arm_a on
platform a, setting every module while v2's module_arm sets every rail) with
run 118's schedule opt-ins, the ones that made rover_cell_v3 from v2
(tools/r1_118/mk_v3.py): the swages of each stage's middle module shared by
rail with swage_after_pins and borrowed_last, retreat_legs and approach_legs
at 0.5 m/s and 3.0 m/s^2, and path_tries 8. Same geometry, parts, poses and
process times as v2_ma2. With two leaders (one arm sets the rails, another
the modules) modules are set while rails are still set and bolted:
modules_while_bolting (src/layout.h, new in run 130) has the module takes wait
for the rail arms to move on and plans those arms' moves with the modules.
  python3 -I tools/r1_130/mk_v4.py   (the committed file)
"""
import json

L = json.load(open("layouts/rover_cell_v2_ma2.json"))
v3 = json.load(open("layouts/rover_cell_v3.json"))
L["name"] = "rover_cell_v4"
L["title"] = ("The rover cell, version 4: rover_cell_v2_ma2's second module arm with rover_cell_v3's "
              "schedule: v2's module arm sets the rails, module_arm_a on platform a sets the modules, "
              "the pin work shared and the legs quicker")
L["summary"] = (
    "rover_cell_v2_ma2 (run 125: rover_cell_v2 and a second KUKA KR 210 R2700-2, module_arm_a, on "
    "a track on platform a, which takes every module from the pallet at platform a's -Y end and "
    "sets it, while v2's module_arm sets every rail from the rail rack) planned with run 118's "
    "schedule (rover_cell_v3): the swages of each stage's middle module of the arm with two of "
    "the stage's modules shared by rail (modules 1 and 4 by pin_arm_b, module 7 by pin_arm_a) "
    "with swage_after_pins and borrowed_last, approaches and retreats at up to 0.5 m/s and "
    "3.0 m/s^2 (approach_legs, retreat_legs), path_tries 8; modules_while_bolting, as rails and modules are set by two arms (run 130). Same stations, parts, "
    "poses and process times as rover_cell_v2_ma2. Planned with --no-early-steps, as v2 and v3.")
L["modules_while_bolting"] = True
for key in ("swage_after_pins", "borrowed_last", "retreat_legs", "approach_legs", "path_tries"):
    L[key] = v3[key]
v3_swage = {w["arm"]: w for w in v3["work"] if w["kind"] == "swage"}
for w in L["work"]:
    if w["kind"] == "swage":
        w["points"] = v3_swage[w["arm"]]["points"]
        w["note"] = v3_swage[w["arm"]]["note"]
open("layouts/rover_cell_v4.json", "w").write(json.dumps(L, indent=2) + "\n")
