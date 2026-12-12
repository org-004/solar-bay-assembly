#!/usr/bin/env python3
"""Writes line P (task 409) as a layout: rover_cell/layouts/<name>.json, a bay of 9. Its twin of
8 is made by rover_cell/bay_count/make_m8.py.

P is line K's module station (docs/rover-cell-line-k/make_line_k.py, task 319, v52: one KUKA KR
210 R2700-2 a module pallet, each on its own platform beside its own pallet, taking one module at
a time with K's one-module gripper and setting it at its own place) with what later lines added:

  * M's rivet station (task 368, v54): four KUKA KR 10 R1100-2 rivet arms at run 332's
    placement, each with a twin battery rivet head (two Huck BV4500-118) on a SCHUNK XY float and
    a bowl presenter beside it; no compressed air; line.rivet_move_early;
  * run 292's rail (adopted by the manager after run 398): slots 7.1 x 13.5 mm over a caged
    24x20x2.5 S700MC plate, rivet ABP-4U8-M9, +0.71 kg a bay of 9 (0.071 kg a rail), and the set
    +0.3 s (estimate): each rivet 3.3 s start to start in place of 3.0;
  * L's index_settle_s 1.15 (run 309's shaped move);
  * the KR 210s timed at LIMIT of their motors' torque throughout (the scorecard's gate for one
    module on the flange's axis is 0.88; physics reads the KR 210 ~+0.12 over inverse dynamics).

  python3 -I docs/rover-cell-line-p/make_line_p.py [--name NAME] [--limit X] [--screen "PY"]
      (from the repository's root)
"""

import argparse
import copy
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", rel))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


LM = _load("make_line_m", os.path.join("rover-cell-line-m", "make_line_m.py"))
K = LM.K
J = K.J

LIMIT = 0.86
INDEX_SETTLE_S = 1.15
# Run 292's rail (parts.md, "Rail"): the 790 rail with its slots widened to 13.5 mm along the
# tube over a caged plate, 0.071 kg more a rail (0.71 kg a bay of 9's ten), the plates at the
# rivet holes, x +-0.395 m.
RIVET_SET_S = 3.3
RAIL_PLATE_KG = 0.071
RIVET_SPAN_HALF = 0.395


def make(n, name, src, limit=LIMIT):
    K.MODEL = LM.ARM_MODEL
    J.RIVET_TOOL = copy.deepcopy(LM.TWIN_HEAD)
    L = K.make(n, name, src)
    L["name"] = name
    line = L["line"]
    line["index_settle_s"] = INDEX_SETTLE_S
    line["rivet_move_early"] = LM.RIVET_MOVE_EARLY
    rail = line["rail"]
    rail["mass_kg"] = round(rail["mass_kg"] + RAIL_PLATE_KG, 3)
    rail["yaw_inertia_kgm2"] = round(
        rail["yaw_inertia_kgm2"] + RAIL_PLATE_KG * RIVET_SPAN_HALF**2, 4
    )
    rail["source"] = (
        "Run 287 (docs/rover-cell-rail-790/README.md, R1): hat 100/80/10 in 2.5 mm S350GD with "
        "saddle plate, 850 mm across the tube, 4.67 kg rail + 0.45 kg strap, pins and bolt; with "
        "run 292's slots (adopted after run 398, task 409): 7.1 x 13.5 mm at X = +/-0.395 over a "
        "caged 24x20x2.5 S700MC plate clinched in by the rail maker, +0.071 kg a rail (0.71 kg a "
        "bay of 9), rivet ABP-4U8-M9, the module's joint +/-3.65 mm along the tube; yaw inertia "
        "m L^2/12 of the rail plus the plates at the rivet holes."
    )
    rail["basis"] = "derived (run 287's design arithmetic, rail.py; run 292's plate)"
    maker = K.MODELS[LM.ARM_MODEL]["maker"]
    for a in L["arms"]:
        if a["name"].startswith("rivet_arm_"):
            a["does"] = a["does"].replace(
                "with its robot-fed rivet head",
                "with its twin battery rivet head (tack by one tool, finish by the other)",
            )
        if a["name"].startswith("module_arm_"):
            for k in ("move_torque_limit", "move_time_optimal", "leg_time_optimal"):
                a[k] = limit
            a["does"] = a["does"].replace(
                "takes each module of its place from its own pallet",
                "takes each module of its place, one at a time with its one-module gripper, from "
                "its own pallet (no other arm takes from it)",
            )
    LM.presenters(L)
    for w in L["work"]:
        if w["kind"] == "rivet":
            w["process_s"] = RIVET_SET_S
            w["note"] = (
                "Blind rivets ABP-4U8-M9 set from below through run 292's 7.1 x 13.5 mm "
                "slots, start to start 3.3 s (K's 3.0 s and 292's +0.3 s for the caged "
                "slot, an estimate: no maker publishes a battery tool's cycle, run 350), "
                "the tack by one tool of the twin head while the module arm holds the "
                "module, the finish by the other after it lets go (line.rivets_held); "
                "both noses loaded at the arm's presenter in its wait."
            )
    line["note"] = (
        line["note"]
        .replace(
            "Line K (task 319)",
            "Line P (task 409), line K's stations with M's rivet station and run 292's rail",
        )
        .replace(
            "index_settle_s: run 139's expected index less its drive",
            "index_settle_s 1.15: run 309's shaped move; rivet_move_early: a rivet arm moves to its "
            "approach while the set ends (task 368)",
        )
    )
    L["title"] = (
        "Line P (task 409): one KR 210 a module pallet, one module at a time, with four "
        "%s battery rivet arms on a float and run 292's rail" % maker
    )
    L["summary"] = (
        "Line K's module station (task 319, v52: two KUKA KR 210 R2700-2 on pedestals, one on "
        "each platform beside its own pallet, each taking one module at a time with a one-module "
        "gripper and setting it at its own place, holding it until its two tack rivets are set) "
        "with line M's rivet station (task 368: four %s, each with a twin battery rivet head on "
        "an XY float and a bowl presenter, no compressed air, the rivet move started early), run "
        "292's rail (7.1 x 13.5 mm slots over a caged plate, rivet ABP-4U8-M9, 3.3 s a set), "
        "index_settle_s 1.15 (run 309) and the KR 210s timed at %.2f of their motors' torque. "
        "Made by docs/rover-cell-line-p/make_line_p.py." % (maker, limit)
    )
    return L


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="rover_cell_line_p")
    ap.add_argument("--dir", default=os.path.join("rover_cell", "layouts"))
    ap.add_argument("--limit", type=float, default=LIMIT)
    ap.add_argument(
        "--screen", default="", help="screens: Python assignments to this module's globals"
    )
    a = ap.parse_args(argv[1:])
    if a.screen:
        exec(a.screen, globals())
    with open(os.path.join("rover_cell", "layouts", "rover_cell_v16_legs.json")) as f:
        src = json.load(f)
    L = make(9, a.name, src, a.limit)
    path = os.path.join(a.dir, a.name + ".json")
    with open(path, "w") as f:
        json.dump(L, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
