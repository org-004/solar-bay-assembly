#!/usr/bin/env python3
"""Writes line K (task 319) as a layout: rover_cell/layouts/<name>.json, a bay
of 9. Its twin of 8 is made from it by rover_cell/bay_count/make_m8.py.

K is line J (docs/rover-cell-line-j/make_line_j.py, task 304, v51) with its eight
rivet arms replaced by four (the owner, 2026-12-08: four rivet arms in all, smaller if
they reach): one under each module place on each platform, each setting two of the four
rivets of every module at its place, the two holes of its side (x -0.395 from platform a,
holes 0 and 2; +0.395 from platform b, holes 1 and 3). The rivets are set tack then
finish (line.rivets_held [[2, 3], [0, 1]]): the module arm holds its module until the two
rivets on its outer rail (the rail no other module at the station shares) have been set,
one by each arm, then lets go; each arm then sets its second rivet, on the rail the two
places share, while the module arm fetches the next module, the module located by its two
tack rivets in their slots and resting on its other rail. Everything else is J's (I's
stations).

Holes of a module (bay/bay_hardware.h, Fastenings): 0 on rail m at x -0.395, 1 on rail m
at +0.395, 2 on rail m+1 at -0.395, 3 on rail m+1 at +0.395. Place 0 (y -0.860,
module_arm_b) has its holes 0/1 at y -1.408 and 2/3 at y -0.312; place 1 (y -2.004,
module_arm_a) 0/1 at -2.552 and 2/3 at -1.456.

  python3 -I docs/rover-cell-line-k/make_line_k.py [--name NAME] [--model kr10|kr20|ur10e]
      [--screen "PY"]   (from the root)

--screen runs assignments to the script's globals (how placements were screened).
"""
import argparse
import copy
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "make_line_j", os.path.join(HERE, "..", "rover-cell-line-j", "make_line_j.py"))
J = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(J)
F = J.F

# The tack rivets by module place (line.rivets_held): the two on the module's outer rail, the
# one no other module at the station shares (place 0: holes 2/3, place 1: 0/1), so that a
# tack never waits for the other place's finish rivet 48 mm from it on the shared rail.
HELD = [[2, 3], [0, 1]]
MODELS = {
    "kr20": {"model": "kr20_r1810_2", "maker": "KUKA KR 20 R1810-2", "pedestal_kg": 150.0,
             "limits": (0.89, 0.86, 0.86)},
    "kr10": {"model": "kr10_r1100_2", "maker": "KUKA KR 10 R1100-2", "pedestal_kg": 60.0,
             "limits": (0.92, 0.89, 0.89)},
    # Task 332: the UR10e (no motor model, so no torque-timed moves or legs; pedestal by 321's
    # rule at base 0.90 m, docs/rover-cell-rivet-arm/mass.py).
    "ur10e": {"model": "ur10e", "maker": "Universal Robots UR10e", "pedestal_kg": 75.0,
              "limits": None},
}
MODEL = "kr20"
# Each arm's base (|x| across the tube, y along it, z of the base) by model and name,
# screened with check_layout (docs/rover-cell-line-k/README.md). KR 20: at the place's
# middle (y), 1.4 m out (1.5 m left rivet_arm_0a's forearm 29 mm from the laminate at the
# 400 mm span), its base turned so that it leans back over its base toward the
# lane and reaches both holes at A1 +-26-29 deg (one IK branch). KR 10 (screened for the
# smaller-arm answer): 1.08 m out on a 0.53 m pedestal, reaching forward elbow-down at A1
# +-38.7 deg.
BASES = {
    "kr20": {"rivet_arm_0a": (1.4, -0.86, 0.45), "rivet_arm_0b": (1.4, -0.86, 0.45),
             "rivet_arm_1a": (1.4, -2.004, 0.45), "rivet_arm_1b": (1.4, -2.004, 0.45)},
    "kr10": {"rivet_arm_0a": (1.08, -0.86, 0.9), "rivet_arm_0b": (1.08, -0.86, 0.9),
             "rivet_arm_1a": (1.08, -2.004, 0.9), "rivet_arm_1b": (1.08, -2.004, 0.9)},
    # UR10e (task 332, docs/rover-cell-rivet-arm/): 1.20 m out on a 0.53 m pedestal (base 0.90 m),
    # elbow outboard and up, reaching both holes by turning its base joint 69 deg. At 1.08 m out,
    # base 0.60 m, its upper arm waited 0.126 m from the rover's body (0.007 m with the rover
    # 100 mm across and turned 1 deg); at 1.20 m, base 0.60 m, it could not reach a hole with the
    # rover 100 mm away from it.
    "ur10e": {"rivet_arm_0a": (1.20, -0.86, 0.9), "rivet_arm_0b": (1.20, -0.86, 0.9),
              "rivet_arm_1a": (1.20, -2.004, 0.9), "rivet_arm_1b": (1.20, -2.004, 0.9)},
}
PEDESTAL_HALF = {"kr20": 0.2, "kr10": 0.15, "ur10e": 0.13}
# Each arm's base yaw by model and side (deg): for the KR 20s 180 on platform a and 0 on b
# turns A1 = 0 away from the lane, so that leaning back over its base it reaches both of its
# holes at A1 within +-30 deg of 0 (one IK branch, no turn through A1's stop).
YAW = {"kr20": {"a": 180, "b": 0}, "kr10": {"a": 0, "b": 180}, "ur10e": {"a": 0, "b": 180}}
# Waits (joint degrees): the approach pose of the arm's outer hole (the one on the rail no
# other module shares: place 0's holes 2/3, place 1's 0/1) with A3 dropped 40 deg (KR 20),
# so that no arm waits under the rail the two places share while the other arm works there,
# and the wrist stays clear of the rover's body with the rover 100 mm across.
WAITS = {
    "kr20": {"rivet_arm_0a": [-28.6, -126.2, -98.8, -180.0, -95.0, 70.1],
             "rivet_arm_0b": [28.6, -126.2, -98.8, 180.0, -95.0, 153.0],
             "rivet_arm_1a": [28.6, -126.2, -98.8, 0.0, 95.0, 0.0],
             "rivet_arm_1b": [-28.6, -126.2, -98.8, 180.0, -95.0, 141.4]},
    "kr10": {"rivet_arm_0a": [-38.7, 35, -74.5, 0, -39.6, 180], "rivet_arm_1a": [38.7, 35, -74.5, 0, -39.6, 180],
             "rivet_arm_0b": [38.7, 35, -74.5, 0, -39.6, 0], "rivet_arm_1b": [-38.7, 35, -74.5, 0, -39.6, 0]},
    # UR10e: its outer hole's pose (by IK on Menagerie's model, docs/rover-cell-rivet-arm/ur_ik.py)
    # with the tool 0.25 m down the hole's axis.
    "ur10e": {"rivet_arm_0a": [204.0, -56.0, 85.8, -119.8, 90.0, 44.1],
              "rivet_arm_0b": [135.5, -56.0, 85.8, -119.8, 90.0, 112.5],
              "rivet_arm_1a": [135.5, -56.0, 85.8, -119.8, 90.0, 112.5],
              "rivet_arm_1b": [204.0, -56.0, 85.8, -119.8, 90.0, 44.1]},
}
# In transit: turned along the platform away from the other place's arm and folded.
STOWS = {
    "kr20": {"rivet_arm_0a": [-90, -150, 120, 0, 0, 0], "rivet_arm_1a": [90, -150, 120, 0, 0, 0],
             "rivet_arm_0b": [90, -150, 120, 0, 0, 0], "rivet_arm_1b": [-90, -150, 120, 0, 0, 0]},
    "kr10": {"rivet_arm_0a": [-90, -150, 140, 0, 60, 0], "rivet_arm_1a": [90, -150, 140, 0, 60, 0],
             "rivet_arm_0b": [90, -150, 140, 0, 60, 0], "rivet_arm_1b": [-90, -150, 140, 0, 60, 0]},
    # UR10e: its shoulder's offset turned outboard (away from the band between the racks).
    "ur10e": {"rivet_arm_0a": [-90, 0, -160, 160, 90, 0], "rivet_arm_1a": [-90, -180, 160, 20, 90, 0],
              "rivet_arm_0b": [-90, -180, 160, 20, 90, 0], "rivet_arm_1b": [-90, 0, -160, 160, 90, 0]},
}
FEED_X = 3.05
FEED_Y = {"a": (0.25, -0.20), "b": (-1.65, -2.05)}


def rivet_arms(n):
    """Four arms, rivet_arm_<place><side>, their pedestals and supply units."""
    m = MODELS[MODEL]
    arms, items, work = [], [], []
    feed = {"a": list(FEED_Y["a"]), "b": list(FEED_Y["b"])}
    for place in (0, 1):
        modules = [k for k in range(n) if k % 2 == place]
        for side in ("a", "b"):
            s = -1 if side == "a" else 1
            holes = (0, 2) if side == "a" else (1, 3)
            name = "rivet_arm_%d%s" % (place, side)
            bx, by, bz = BASES[MODEL][name]
            x = s * bx
            tack = [h for h in holes if h in HELD[place]][0]
            finish = [h for h in holes if h not in HELD[place]][0]
            arms.append({
                "name": name, "model": m["model"],
                "does": ("A fixed %s on a pedestal on platform %s under module place %d: sets the "
                         "two rivets of each module there on its side (holes %d and %d, x %+.3f m) "
                         "from below with its robot-fed rivet head, hole %d while the module arm "
                         "holds the module (tack), hole %d after it has let go (finish); folded "
                         "beside the lane, clear of the rover's masts and the tube, while the tube "
                         "indexes." % (m["maker"], side, place, holes[0], holes[1], s * 0.395,
                                       tack, finish)),
                "base_pos": [x, by, bz], "base_rpy_deg": [0, 0, YAW[MODEL][side]],
                "tools": [copy.deepcopy(J.RIVET_TOOL)], "first_tool": "rivet_tool", "stops": {},
                "wait_joints_deg": list(WAITS[MODEL][name]), "wait_track": 0.0,
                "stow_joints_deg": list(STOWS[MODEL][name]), "stow_track": 0.0,
                "stow_tool": "rivet_tool", "tool_change_s": 0.0, "rack": side})
            if m["limits"] is not None:
                arms[-1].update({"move_torque_limit": m["limits"][0], "move_time_optimal": m["limits"][1],
                                 "leg_time_optimal": m["limits"][2], "move_servo_inertia": True})
            items.append(F.pedestal("pedestal_%s" % name, side, x, by, PEDESTAL_HALF[MODEL], bz - 0.07,
                                    m["pedestal_kg"], "%s's pedestal." % name))
            fy = feed[side].pop(0)
            fx = s * FEED_X
            items.append({
                "name": "rivet_feed_%d%s" % (place, side),
                "does": "The supply unit of %s's rivet head: feeds the rivets by hose and drives "
                        "the head (one unit a gun)." % name,
                "travels_inside": True, "mass_kg": 270.0, "rack": side,
                "boxes": [F.box("cabinet", (fx - 0.2, fy - 0.2, F.DECK), (fx + 0.2, fy + 0.2, F.DECK + 1.0))],
                "basis": "ours",
                "source": "282 (P Gesipa 04/2023): a ~270 kg supply unit a GAV HF gun; its envelope "
                          "ours."})
            work.append({
                "kind": "rivet", "arm": name, "tool": "rivet_tool",
                "points": F.fmt([4 * k + h for k in modules for h in holes]), "process_s": 3.0,
                "note": "Blind rivets set from below, start to start (282's GAV HF figure, 2.5-4.5 s, "
                        "positioning excluded): hole %d while the module arm holds the module, hole "
                        "%d after it lets go (line.rivets_held)." % (tack, finish),
                "basis": "ours"})
    return arms, items, work


def make(n, name, src):
    L = J.make(n, name, src)
    L["arms"] = [a for a in L["arms"] if not a["name"].startswith("rivet_arm_")]
    L["items"] = [it for it in L["items"] if not it["name"].startswith(("pedestal_rivet_arm_", "rivet_feed_"))]
    L["work"] = [w for w in L["work"] if w["kind"] != "rivet"]
    arms, items, work = rivet_arms(n)
    L["arms"] += arms
    L["items"] += items
    L["work"] += work
    maker = MODELS[MODEL]["maker"]
    line = L["line"]
    line["rivets_held"] = [list(h) for h in HELD]
    line["note"] = (
        "Line K (task 319): line J's stations with four rivet arms in place of eight, one under "
        "each module place on each platform, each setting the two rivets of its side "
        "(rivet_arms); each rail arm grips its rail until its strap bolt's work ends (rails_held) "
        "and each module arm its module until the two tack rivets on its outer rail have been set "
        "(rivets_held: holes 2/3 at place 0, 0/1 at place 1); the two on the shared rail are set "
        "after it lets go. index_settle_s: run 139's "
        "expected index less its drive. Four rivets at the 790 mm span, a 1.5 mm stainless clip "
        "under each fitted at the rail feeder (283, 287). takes_early: each arm's first take of a "
        "stop starts with the index to it.")
    for a in L["arms"]:
        if a["name"].startswith("module_arm_"):
            a["does"] = a["does"].replace("while the four rivet arms below set its rivets",
                                          "while two rivet arms below set its two tack rivets")
    for w in L["work"]:
        if w["kind"] == "module_set":
            w["note"] = ("Set within the rivet noses' capture (3 s, the cell's; no separate "
                         "locate); the arm then holds the module until the two tack rivets on its "
                         "outer rail are set (line.rivets_held), a wait in the plan.")
    L["title"] = ("Line K (task 319): line J with four %s rivet arms in place of eight, two rivets "
                  "a module each, tack then finish" % maker)
    L["summary"] = (
        "Line J (task 304) with its eight rivet arms replaced by four fixed %s rivet arms (the "
        "owner, 2026-12-08), one under each module place on each platform, each with a robot-fed "
        "blind rivet head and its supply unit, setting the two rivets of its side of every module "
        "at its place from below (3.0 s each): the two tack rivets on the module's outer rail while "
        "the module arm holds the module, the two on the rail the places share after it lets go "
        "(line.rivets_held). Made by "
        "docs/rover-cell-line-k/make_line_k.py." % maker)
    return L


def main(argv):
    global MODEL
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="rover_cell_line_k")
    ap.add_argument("--model", default=MODEL, choices=sorted(MODELS))
    ap.add_argument("--dir", default=os.path.join("rover_cell", "layouts"))
    ap.add_argument("--screen", default="", help="screens: Python assignments to this module's globals")
    a = ap.parse_args(argv[1:])
    MODEL = a.model
    if a.screen:
        exec(a.screen, globals())
    with open(os.path.join("rover_cell", "layouts", "rover_cell_v16_legs.json")) as f:
        src = json.load(f)
    L = make(9, a.name, src)
    path = os.path.join(a.dir, a.name + ".json")
    with open(path, "w") as f:
        json.dump(L, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
