#!/usr/bin/env python3
"""Writes layouts/rover_cell_v3.json from layouts/rover_cell_v2.json (run 118).

v3 is v2 with its schedule's opt-ins and nothing else: the same stations,
parts, poses and process times. What changes:
  - the swages of each stage's middle module of the arm that has two of the
    stage's modules are shared by rail: the module's two holes on the rail
    nearer the other arm are swaged by that arm (modules 1 and 4: pin_arm_b
    swages holes 2 and 3; module 7: pin_arm_a swages holes 0 and 1), with
    swage_after_pins (a swage waits for the module's last pin, whoever pins
    it) and borrowed_last (an arm's borrowed swages after its own modules of
    the stage);
  - retreat_legs and approach_legs at 0.5 m/s and 3.0 m/s^2;
  - path_tries 8 (with --path-tries 8).
  python3 -I tools/r1_118/mk_v3.py --path-tries 8   (the committed file)
"""
import json
import sys

src = "layouts/rover_cell_v2.json"
L = json.load(open(src))
L["name"] = "rover_cell_v3"
L["title"] = ("The rover cell, version 3: rover_cell_v2 with its pin work shared and its legs "
              "quicker: the swages of each stage's middle module split between the pin arms, "
              "approaches and retreats at 0.5 m/s")
L["summary"] = (
    "rover_cell_v2 (run 115) with the same stations, parts, poses and process times and a "
    "different schedule (run 118). On v2 each stage ran the module arm up to its first module "
    "set and then the pin arm with two of the stage's three modules, about 62 s a module (32 s "
    "of process, 14 s of legs, 16 s of moves), while the other pin arm waited; the transfer "
    "waited for that arm. Here the swages of that arm's second module are shared by rail: the "
    "two holes on the rail nearer the other pin arm are swaged by it (modules 1 and 4 by "
    "pin_arm_b, module 7 by pin_arm_a) once all four pins are in (swage_after_pins), after its "
    "own modules of the stage (borrowed_last). Every approach and retreat runs at up to 0.5 m/s "
    "and 3.0 m/s^2 of the working point (approach_legs, new in run 118, and retreat_legs), still "
    "coming to rest at the work point. Each move is searched from eight seeds and the quickest "
    "kept (path_tries 8). Planned with --no-early-steps, as v2.")
L["swage_after_pins"] = True
L["borrowed_last"] = True
for w in L["work"]:
    if w["kind"] == "swage":
        a = w["arm"] == "pin_arm_a"
        w["points"] = "0-5,12-17,24-29" if a else "6-11,18-23,30-35"
        w["note"] = ("Collar on, swaged; the swages of modules 1 and 4 on rail 1 and 4 and of "
                     "module 7 on rail 7 (run 118)." if a else
                     "Collar on, swaged; with the swages of modules 1 and 4 on rails 2 and 5 "
                     "(run 118).")
legs = {"speed": 0.5, "accel": 3.0,
        "basis": "ours: run 036's retreat figures (src/layout.h kMaxRetreatSpeed, "
                 "kMaxRetreatAccel); the leg's law ends at rest at the work point"}
L["retreat_legs"] = dict(legs)
L["approach_legs"] = dict(legs)
if "--path-tries" in sys.argv:
    L["path_tries"] = int(sys.argv[sys.argv.index("--path-tries") + 1])
open("layouts/rover_cell_v3.json", "w").write(json.dumps(L, indent=2) + "\n")
