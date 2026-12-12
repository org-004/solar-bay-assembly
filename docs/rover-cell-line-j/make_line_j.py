#!/usr/bin/env python3
"""Writes line J (task 304) as a layout: rover_cell/layouts/<name>.json, a bay
of 9. Its twin of 8 is made from it by rover_cell/bay_count/make_m8.py.

J is line I (docs/rover-cell-line-i/make_line_i.py, task 303, v50) with the
module station's four 2-head rivet units (rivet_frame_* and rivet_heads_*)
replaced by eight rivet arms (the owner, 2026-12-07 evening): four KUKA KR 20
R1810-2 under each module place, two on each platform, each carrying one
robot-fed blind rivet head (Gesipa GAV HF class, 282) and setting one of the
four rivets of every module at its place from below (work kind "rivet", 3.0 s
a rivet, the hole at the rail's 790 mm span), while the module arm holds the
module at its set pose (line.rivet_arms: the module_set ends at its work and
its arm lets go once the module's four rivets have ended). Each arm's supply
unit (~270 kg) stands on its platform's deck. Everything else is I's.

Holes of a module (bay/bay_hardware.h, Fastenings): 0 on rail m at x -0.395,
1 on rail m at +0.395, 2 on rail m+1 at -0.395, 3 on rail m+1 at +0.395; rail m
is the module's -Y rail. Module place 0 (y -0.860, the even modules, set by
module_arm_b) has its holes 0/1 at y -1.408 and 2/3 at y -0.312; place 1
(y -2.004, the odd modules, module_arm_a) 0/1 at -2.552 and 2/3 at -1.456.
Holes at x < 0 are worked from platform a, x > 0 from platform b.

  python3 -I docs/rover-cell-line-j/make_line_j.py [--name NAME]   (from the root)
"""

import argparse
import copy
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "make_line_i", os.path.join(HERE, "..", "rover-cell-line-i", "make_line_i.py")
)
I = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(I)
F = I.H.load_g().F

HOLE_ROW = F.HOLE_ROW  # 0.548: the hole rows, 1,096 mm apart.
Y_PLACE = (F.Y_MOD0, F.Y_MOD1)
BASE_Z = 0.45  # Each arm's base above the ground, on a low pedestal on the deck.
# Each arm's base (|x| across the tube, y along it), wait and stow, by name; screened with
# check_layout's reach, clearance, approach, transport and gap rows
# (docs/rover-cell-line-j/README.md). Each reaches its hole elbow up, its upper arm
# leaning back and its forearm level under the rails. Place 0's hole 0 and place 1's
# hole 2 (48 mm apart on the rail the two modules share, never worked at once) stand
# 0.8 m apart; the arms beside a module arm's pedestal stand in at 1.22-1.24 m (their
# turrets 2 mm inside the lane's band in transit), the others out at 1.4-1.9 m.
BASES = {
    "rivet_arm_02": (1.6, -0.312),
    "rivet_arm_00": (1.5, -1.05),
    "rivet_arm_12": (1.24, -1.82),
    "rivet_arm_10": (1.22, -2.6),
    "rivet_arm_03": (1.22, -0.312),
    "rivet_arm_01": (1.24, -1.05),
    "rivet_arm_13": (1.9, -2.1),
    "rivet_arm_11": (1.4, -2.552),
}
FEED_X = 3.05  # The supply units along each platform's outer edge.
FEED_Y = {"a": (0.25, -0.20, -0.65, -1.10), "b": (-1.65, -2.05, -2.45, -2.82)}
# Each arm waits in the branch its IK takes at its hole (turned from the lane, its upper
# arm leaning back over the base toward the lane; rivet_arm_13, out at 1.9 m and 0.65 m
# up, reaches forward), its forearm dropped 42-55 deg (A3; at most to 5.5 deg inside its
# stop) from the approach pose and its turret and wrist then turned clear of its
# neighbours and the masts under the rover rows, so that it reaches its hole in one short
# move. Screened with check_layout.
WAITS = {
    "rivet_arm_00": [-167.0, -127.5, -121.7, 0.0, 94.3, -1.3],
    "rivet_arm_01": [157.0, -110.1, -132.5, 180.0, -102.1, -121.2],
    "rivet_arm_02": [-179.5, -131.0, -116.3, -180.0, -112.3, 83.2],
    "rivet_arm_03": [-179.5, -103.8, -132.5, -180.0, -103.9, -89.7],
    "rivet_arm_10": [176.7, -103.9, -132.5, -180.0, -103.9, -117.9],
    "rivet_arm_11": [179.5, -116.1, -128.8, 0.0, 99.9, 62.8],
    "rivet_arm_12": [141.7, -105.3, -132.5, -180.0, -72.1, -158.4],
    "rivet_arm_13": [23.2, 29.3, -26.3, 90.0, 87.9, -123.7],
}
STOW = [180, -90, 150, 0, 90, 0]  # In transit: turned away from the lane, folded.
FOLD = [90, -150, 120, 0, 0, 0]  # In transit: turned along the tube, folded tight.
STOWS = {
    "rivet_arm_00": FOLD,
    "rivet_arm_01": FOLD,
    "rivet_arm_12": FOLD,
    "rivet_arm_13": [-90, -150, 120, 0, 0, 0],
    "rivet_arm_03": [150, -90, 150, 0, 90, 0],
}
BASE_ZS = {"rivet_arm_13": 0.65}  # By arm, where its base's height differs.

RIVET_TOOL = {
    "name": "rivet_tool",
    "does": "A robot-fed blind rivet head (Gesipa GAV HF class, 282): its nose rises up the "
    "hole's axis into the rail's hat, the rivet blown in from its supply unit by hose, "
    "and pulls it from below; one rivet a visit.",
    "mass_kg": 8.0,
    "length": 0.30,
    "boxes": [
        {"name": "body", "size": [0.10, 0.10, 0.20], "pos": [0, 0, 0.10]},
        {"name": "nose", "size": [0.016, 0.016, 0.10], "pos": [0, 0, 0.25]},
    ],
    "waits_at": [0, 0, 0],
    "wait_size": [0, 0, 0],
    "basis": "ours",
    "source": "Designed here as an envelope (task 304): the gun ~7 kg (282, P Gesipa 04/2023, "
    "GAV HF) and its mount 1 kg; the nose a 16 mm square, inside the 13 mm free "
    "radius of Fastenings, 0.10 m long so the body stays under the hat's 80 mm.",
}


def hole_y(place, row):
    return Y_PLACE[place] + (-HOLE_ROW if row == 0 else HOLE_ROW)


def rivet_arms(L, n):
    """Eight KR 20s, rivet_arm_<place><hole>, and their pedestals and supply units."""
    arms, items, work = [], [], []
    feed = {"a": list(FEED_Y["a"]), "b": list(FEED_Y["b"])}
    for place in (0, 1):
        modules = [m for m in range(n) if m % 2 == place]
        for hole in range(4):
            side = "a" if hole % 2 == 0 else "b"
            s = -1 if side == "a" else 1
            row = hole // 2
            name = "rivet_arm_%d%d" % (place, hole)
            x, y = s * BASES[name][0], BASES[name][1]
            z = BASE_ZS.get(name, BASE_Z)
            arms.append(
                {
                    "name": name,
                    "model": "kr20_r1810_2",
                    "does": (
                        "A fixed KUKA KR 20 R1810-2 on a pedestal on platform %s under module "
                        "place %d: sets hole %d's blind rivet of each module there from below "
                        "(rail m%s at x %+.3f m) with its robot-fed rivet head while the module "
                        "arm holds the module; folded beside the lane, clear of the rover's "
                        "masts and the tube, while the tube indexes."
                        % (side, place, hole, "" if row == 0 else "+1", s * 0.395)
                    ),
                    "base_pos": [x, y, z],
                    "base_rpy_deg": [0, 0, 0 if side == "a" else 180],
                    "tools": [copy.deepcopy(RIVET_TOOL)],
                    "first_tool": "rivet_tool",
                    "stops": {},
                    "wait_joints_deg": list(WAITS[name]),
                    "wait_track": 0.0,
                    "stow_joints_deg": list(STOWS.get(name, STOW)),
                    "stow_track": 0.0,
                    "stow_tool": "rivet_tool",
                    "tool_change_s": 0.0,
                    "rack": side,
                    "move_torque_limit": 0.89,
                    "move_time_optimal": 0.86,
                    "leg_time_optimal": 0.86,
                    "move_servo_inertia": True,
                }
            )
            items.append(
                F.pedestal(
                    "pedestal_%s" % name, side, x, y, 0.2, z - 0.07, 150.0, "%s's pedestal." % name
                )
            )
            fy = feed[side].pop(0)
            fx = s * FEED_X
            items.append(
                {
                    "name": "rivet_feed_%d%d" % (place, hole),
                    "does": "The supply unit of %s's rivet head: feeds the rivets by hose and drives "
                    "the head (one unit a gun)." % name,
                    "travels_inside": True,
                    "mass_kg": 270.0,
                    "rack": side,
                    "boxes": [
                        F.box(
                            "cabinet",
                            (fx - 0.2, fy - 0.2, F.DECK),
                            (fx + 0.2, fy + 0.2, F.DECK + 1.0),
                        )
                    ],
                    "basis": "ours",
                    "source": "282 (P Gesipa 04/2023): a ~270 kg supply unit a GAV HF gun; its envelope ours.",
                }
            )
            work.append(
                {
                    "kind": "rivet",
                    "arm": name,
                    "tool": "rivet_tool",
                    "points": F.fmt([4 * m + hole for m in modules]),
                    "process_s": 3.0,
                    "note": "One blind rivet set from below, start to start (282's GAV HF figure, "
                    "2.5-4.5 s, positioning excluded), the module held by its arm.",
                    "basis": "ours",
                }
            )
    return arms, items, work


def make(n, name, src):
    L = I.make(n, name, src, 3.0, "lanes", True)
    L["items"] = [it for it in L["items"] if not it["name"].startswith("rivet_")]
    line = L["line"]
    for k in (
        "rivet_heads",
        "rivet_set_s",
        "heads_clear_s",
        "head_span_m",
        "heads_park_x_m",
        "head_size",
        "heads_drop_m",
    ):
        del line[k]
    line["rivet_arms"] = True
    line["note"] = (
        "Line J (task 304): line I's stations with the rivet units replaced by eight rivet arms, "
        "four under each module place (rivet_arms); each rail arm grips its rail until its strap "
        "bolt's work ends (rails_held) and each module arm its module until its four rivets' work "
        "ends. index_settle_s: run 139's expected index less its drive. Four rivets at the 790 mm "
        "span, a 1.5 mm stainless clip under each fitted at the rail feeder (283, 287). "
        "takes_early: each arm's first take of a stop starts with the index to it."
    )
    arms, items, work = rivet_arms(L, n)
    L["arms"] += arms
    L["items"] += items
    L["work"] += work
    for a in L["arms"]:
        if a["name"].startswith("module_arm_"):
            a["does"] = a["does"].replace(
                "while the rivet units below set its rivets",
                "while the four rivet arms below set its rivets",
            )
    for w in L["work"]:
        if w["kind"] == "module_set":
            w["note"] = (
                "Set within the rivet noses' capture (3 s, the cell's; no separate "
                "locate); the arm then holds the module until its four rivets are set "
                "(line.rivet_arms), a wait in the plan."
            )
    L["approaches"].append(
        {
            "kind": "rivet",
            "approach_frame": "tool",
            "approach_dir": [0, 0, -1],
            "approach_m": 0.14,
            "retreat_frame": "tool",
            "retreat_dir": [0, 0, -1],
            "retreat_m": 0.14,
            "note": "Along the hole's axis from below: the nose rises into the rail's hat and comes "
            "down out of it (as the pin arms' locate, run 173).",
            "basis": "ours",
        }
    )
    L["title"] = (
        "Line J (task 304): line I with the four rivet units replaced by eight KR 20 "
        "rivet arms, four under each module place, each setting one rivet a module"
    )
    L["summary"] = (
        "Line I (task 303) with the module station's four 2-head rivet units replaced by eight "
        "fixed KUKA KR 20 R1810-2 rivet arms (the owner, 2026-12-07 evening), four under each "
        "module place, two on each platform, each with a robot-fed blind rivet head and its "
        "supply unit: each sets one of the four rivets of every module at its place from below "
        "(3.0 s), while the module arm holds the module until all four are set "
        "(line.rivet_arms). Made by docs/rover-cell-line-j/make_line_j.py."
    )
    assert "rivet_frame" not in json.dumps(L) and "rivet_heads" not in json.dumps(L)
    return L


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="rover_cell_line_j")
    ap.add_argument("--dir", default=os.path.join("rover_cell", "layouts"))
    ap.add_argument(
        "--screen", default="", help="screens: Python assignments to this module's globals"
    )
    a = ap.parse_args(argv[1:])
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
