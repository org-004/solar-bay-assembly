#!/usr/bin/env python3
"""Writes line L (task 331: run 326's C5, its C6 with the arm on a pedestal) or line M (326's C3)
as a layout:
rover_cell/layouts/<name>.json, a bay of 9. Its twin of 8 is made by
docs/rover-cell-line/make_m8.py's rule (rover_cell/bay_count/make_m8.py).

L is line K (docs/rover-cell-line-k/make_line_k.py, task 319, v52) with its two module
arms on pedestals replaced by ONE KUKA KR 210 R2700-2 on K's 1.2 m pedestal (PEDESTAL; False
gives C6: bolted to skid a on an adapter plate, which fails C16, README), between the two
module places, with a two-module gripper (tool "pair",
layout/layout_pair.h): two vacuum frames 1.144 m apart (the bay's pitch) on a spreading axis
across the tool. It takes a stop's two modules one after the other, frame 1's from pallet 0
and frame 2's from pallet 1 (both beside platform a), and sets them together as one rigid load
on their rails; it holds the pair until the four tack rivets are set (line.rivets_held, K's
rivet station as it is: four KR 20 rivet arms). The gripper travels off the arm, flat on
skid b where module_arm_b stood.

M is line K with both KR 210 module arms off their pedestals, bolted to the skids on adapter
plates (base 0.41 m), K's rivet station kept.

  python3 -I docs/rover-cell-line-l/make_line_l.py [--name NAME] [--c3] [--screen "PY"]
"""

import argparse
import copy
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "make_line_k", os.path.join(HERE, "..", "rover-cell-line-k", "make_line_k.py")
)
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)
J = K.J
F = J.F

PITCH = 1.144
Y_PLACE = (-0.86, -2.004)  # module places 0 and 1 (K)
Y_PAIR = sum(Y_PLACE) / 2  # the pair's centre, -1.432
BASE_Z = 0.48  # the base frame: its foot on a 40 mm adapter plate on the deck (0.37), the KR 210 model's frame 0.07 m above its foot (as on a pedestal)
PLATE = 0.854  # the adapter plate, square (326: pedestal.py's top plate)
PLATE_KG = 229.0
# Where the single KR 210 stands (|x| out from the lane's centre) and turns; screened with
# check_layout (README).
ARM_X = 2.3
ARM_YAW = -90
# C5 (run 326): the KR 210 on line K's pedestal (base 1.2 m, top 0.07 below), since on the skid
# (C6, base 0.48) its links pass into the module it sets (README, "What stops C6").
PEDESTAL = True
PED_Z = 1.2
PED_KG = 900.0
OPEN_M = 0.04  # frame 2's spread for its take (gap 50 mm to the stack)
GRIPPER_KG = 90.0
PALLET_X = 4.05
PALLET_Y = (
    Y_PAIR + 1.22,
    Y_PAIR - 1.28,
)  # pallet 0 (frame 1), pallet 1 (frame 2); zones clear of the rails port
WAIT = [
    150,
    -65,
    155,
    62,
    -76,
    246,
]  # over pallet 0, frame 1 take's wrist nearest the set's (screened: 0 failing rows; the pair arm's postures anchor here, README)
STOW = [180, -140, 150, 0, 15, 0]
# C3: each module arm off its pedestal on its own skid (|x|).
C3_X = 2.30
C3_DY = 0.0  # each module arm moved this far along y away from the other place
GRIP_STOW = (1.9, 3.1, -1.30, 0.45)  # x0, x1, y0, y1 of the gripper stowed on skid b
INDEX_SETTLE_S = 1.15  # run 309's shaped move: the program's corrected value


def pair_gripper():
    h = PITCH / 2
    return {
        "name": "pair_gripper",
        "does": (
            "Holds two modules by their glass, side by side at the bay's pitch: two vacuum "
            "frames (frame 1 at the tool's -y, frame 2 at +y) on a spreading axis across "
            "the tool, the working point between them."
        ),
        "mass_kg": GRIPPER_KG,
        "length": 0.3,
        "boxes": [
            F.box("standoff", (-0.08, -0.08, 0.0), (0.08, 0.08, 0.2)),
            F.box("beam", (-0.1, -h - 0.15, 0.2), (0.1, h + 0.15, 0.24)),
            F.box("frame_1", (-0.6, -h - 0.3, 0.24), (0.6, -h + 0.3, 0.28)),
            F.box("cups_1", (-0.5, -h - 0.22, 0.28), (0.5, -h + 0.22, 0.298)),
            F.box("frame_2", (-0.6, h - 0.3, 0.24), (0.6, h + 0.3, 0.28)),
            F.box("cups_2", (-0.5, h - 0.22, 0.28), (0.5, h + 0.22, 0.298)),
        ],
        "waits_at": [0, 0, 0],
        "wait_size": [0, 0, 0],
        "pair": {
            "pitch_m": PITCH,
            "open_m": OPEN_M,
            "note": (
                "Frame 2 runs on the spreading axis: at the bay's pitch to set, %.0f mm "
                "wider to take its module with frame 1's held clear of the stack (gap "
                "50 mm); it closes after the take's retreat, in free air. Run 326's "
                "design: 90 kg, ours." % (OPEN_M * 1000)
            ),
        },
        "basis": "ours",
        "source": "Run 326 (docs/rover-cell-light-stations/README.md, C5/C6): two vacuum frames on "
        "a spreading axis, 90 kg; envelope here: each frame J's 1.2 x 0.6 m plate.",
    }


def c6(L, n):
    arms = [a for a in L["arms"] if not a["name"].startswith("module_arm_")]
    src = next(a for a in L["arms"] if a["name"] == "module_arm_a")
    arm = copy.deepcopy(src)
    arm.update(
        {
            "name": "module_arm",
            "does": (
                "A fixed KUKA KR 210 R2700-2 "
                + (
                    "on line K's 1.2 m pedestal on skid a"
                    if PEDESTAL
                    else "bolted to skid a on an adapter plate (no pedestal)"
                )
                + ", between the two module places: takes a stop's two modules with its two-module "
                "gripper, frame 1's from pallet 0 and frame 2's from pallet 1 beside platform a, "
                "turning through -Y, sets both on their rails at once and holds them while the "
                "four rivet arms below set the four tack rivets."
            ),
            "base_pos": [-ARM_X, round(Y_PAIR, 4), PED_Z if PEDESTAL else BASE_Z],
            "base_rpy_deg": [0, 0, ARM_YAW],
            "tools": [pair_gripper()],
            "first_tool": "pair_gripper",
            "stow_tool": "",
            "wait_joints_deg": list(WAIT),
            "stow_joints_deg": list(STOW),
        }
    )
    L["arms"] = arms + [arm]
    items = [it for it in L["items"] if not it["name"].startswith("pedestal_module_")]
    if PEDESTAL:
        items.append(
            F.pedestal(
                "pedestal_module_arm",
                "a",
                -ARM_X,
                Y_PAIR,
                0.5,
                PED_Z - 0.07,
                PED_KG,
                "module_arm's pedestal.",
            )
        )
    else:
        items.append(
            {
                "name": "adapter_module_arm",
                "does": "module_arm's adapter plate, bolted over the skid's cross members (no pedestal).",
                "travels_inside": True,
                "mass_kg": PLATE_KG,
                "rack": "a",
                "boxes": [
                    F.box(
                        "plate",
                        (-ARM_X - PLATE / 2, Y_PAIR - PLATE / 2, F.DECK),
                        (-ARM_X + PLATE / 2, Y_PAIR + PLATE / 2, F.DECK + 0.04),
                    )
                ],
                "basis": "derived",
                "source": "Run 326: pedestal.py's top plate for a KR 210, 0.854 m square, 40 mm, 229 kg.",
            }
        )
    x0, x1, y0, y1 = GRIP_STOW
    items.append(
        {
            "name": "pair_gripper_stowed",
            "does": "The two-module gripper off the arm in transit, flat on "
            "skid b where line K's module_arm_b stood; fitted to the arm on site (its 90 kg is the "
            "tool's).",
            "travels_inside": True,
            "mass_kg": 0.0,
            "rack": "b",
            "boxes": [F.box("gripper", (x0, y0, F.DECK), (x1, y1, F.DECK + 0.3))],
            "basis": "ours",
            "source": "Run 326's stowed place (C5/C6), moved clear of K's rivet arms.",
        }
    )
    L["items"] = items
    # Takes: the stop's first module in the order (or its only one) by frame 1 from pallet 0,
    # the second by frame 2 from pallet 1.
    order = F.take_order(n)
    stops = [m for _, _, m in F.stages(n)]
    frame = {}
    for ms in stops:
        seq = [m for m in order if m in ms]
        for i, m in enumerate(seq):
            frame[m] = "a" if i == 0 else "b"
    pts = F.pallet_points(order, frame)
    pal = []
    for k, (side, y) in enumerate((("a", PALLET_Y[0]), ("b", PALLET_Y[1]))):
        p = copy.deepcopy(L["pallets"][0])
        p["pos"] = [-PALLET_X, round(y, 4), 0.0]
        p["points"] = F.fmt(pts[side])
        p["frame"] = k + 1
        p["how"] = (
            "Task 331: the maker's pallet of 36 modules on a dock beside platform a's -X side, "
            "standing on their long edge, the stack along X, the glass of each toward the "
            "cell; module_arm takes the nearest one with frame %d of its gripper." % (k + 1)
        )
        pal.append(p)
    L["pallets"] = pal
    ports = [p for p in L["ports"] if p["name"] not in ("modules_a", "modules_b")]
    mp = next(p for p in L["ports"] if p["name"] == "modules_a")
    for k, y in enumerate(PALLET_Y):
        p = copy.deepcopy(mp)
        p["name"] = "modules_%d" % k
        p["frame_pos"][1] = round(y, 4)
        p["zone"]["pos"][1] = round(y, 4)
        p["zone"]["size"][1] = 2.45
        p["hands_over"] = ["pallet:%d" % k]
        p["per_bay"] = float(sum(1 for m in range(n) if frame[m] == ("a" if k == 0 else "b")))
        ports.append(p)
    L["ports"] = ports
    for w in L["work"]:
        if w["kind"] in ("module_take", "module_set"):
            w["arm"], w["tool"] = "module_arm", "pair_gripper"
    takes = [w for w in L["work"] if w["kind"] == "module_take"]
    sets = [w for w in L["work"] if w["kind"] == "module_set"]
    takes[0]["points"] = F.fmt(range(72))
    takes[0]["note"] = (
        "Close one frame's cups on the glass (2 s, the cell's): frame 1 on pallet 0, then frame 2, spread, on pallet 1."
    )
    sets[0]["points"] = F.fmt(range(n))
    sets[0]["note"] = (
        "Set a stop's two modules at once within the rivet noses' capture (3 s, the "
        "cell's); the arm then holds both until the four tack rivets are set "
        "(line.rivets_held), a wait in the plan; the stop's second module_set is the "
        "same visit (layout/layout_pair.h). C16 for the pair (the manager, task "
        "331): the two modules held in the gripper are one rigid carried load, the "
        "10 mm between them the product's design gap, not a clearance; against "
        "everything else the pair keeps 50 mm in free air and 15 mm in its working "
        "zone, which at a set is the rails under the pair and the modules either "
        "side of it (LayoutScene::AtWorkPoint)."
    )
    L["work"] = [w for w in L["work"] if w not in takes[1:] and w not in sets[1:]]
    for a in L["approaches"]:
        if a["kind"] == "module_take":
            a["retreat_frame"] = "world"
            a["retreat_dir"] = [0.7071067811865476, 0.0, 0.7071067811865476]
            a["note"] = (
                "Onto the glass along the tool's axis; the module is drawn out of the pack "
                "toward the cell (+X, both pallets beside platform a) and up at 45 degrees."
            )
    o = L["order"]
    o["note"] = (
        "Stop by stop, place 0's module (frame 1) then place 1's (frame 2), taken one after "
        "the other and set together; take_ahead and takes_early: the first take of a stop "
        "starts with the index to it."
    )
    L["line"]["held_after_swing"] = []


def c3(L):
    for a in L["arms"]:
        if a["name"].startswith("module_arm_"):
            x = a["base_pos"][0]
            y = a["base_pos"][1] + (C3_DY if x > 0 else -C3_DY)
            a["base_pos"] = [C3_X if x > 0 else -C3_X, round(y, 4), BASE_Z]
            a["does"] = a["does"].replace(
                "on a pedestal", "bolted to the skid on an adapter plate (no pedestal)"
            )
    items = []
    for it in L["items"]:
        if it["name"].startswith("pedestal_module_"):
            side = it["rack"]
            arm = next(a for a in L["arms"] if a["name"] == "module_arm_" + side)
            x, y = arm["base_pos"][0], arm["base_pos"][1]
            it = {
                "name": "adapter_module_arm_" + side,
                "does": "module_arm_%s's adapter plate, bolted over the skid's cross members (no pedestal)."
                % side,
                "travels_inside": True,
                "mass_kg": PLATE_KG,
                "rack": side,
                "boxes": [
                    F.box(
                        "plate",
                        (x - PLATE / 2, y - PLATE / 2, F.DECK),
                        (x + PLATE / 2, y + PLATE / 2, F.DECK + 0.04),
                    )
                ],
                "basis": "derived",
                "source": "Run 326: pedestal.py's top plate for a KR 210, 0.854 m square, 40 mm, 229 kg.",
            }
        items.append(it)
    L["items"] = items


# Platform a's two rivet supply units, out of the pallets' take paths (K: y 0.25, -0.20).
FEED_Y_A = (2.05, 2.55)
# The tack rivets by module place (line.rivets_held): both places tack holes 2/3, so that place
# 0 tacks on its outer rail and place 1 on the rail the places share, and each place finishes on
# the other: K's [[2, 3], [0, 1]] puts both places' finishes on the shared rail at once, where
# the two places' rivet arms meet (link 5 to link 5) and one waits 4.25 s a stop (README).
HELD = [[2, 3], [2, 3]]


def make(n, name, src, kind="c6"):
    if kind == "c6":
        K.FEED_Y = dict(K.FEED_Y, a=FEED_Y_A)
        K.HELD = HELD
    L = K.make(n, name, src)
    L["name"] = name
    L["line"]["index_settle_s"] = INDEX_SETTLE_S
    if kind == "c6":
        c6(L, n)
        where = "on line K's pedestal" if PEDESTAL else "bolted to skid a"
        L["title"] = (
            "Line L (task 331): one KR 210 %s sets both modules of a stop at once "
            "with a two-module gripper; line K's four KR 20 rivet arms" % where
        )
        L["summary"] = (
            (
                "Run 326's C5 (C6 with the arm on a pedestal: on the skid its links pass into the module it sets): "
                if PEDESTAL
                else "Run 326's C6: "
            )
            + "line K (task 319) with its two module arms on pedestals replaced by one "
            "KUKA KR 210 R2700-2 "
            + ("on K's 1.2 m pedestal" if PEDESTAL else "bolted to skid a on an adapter plate")
            + " between the module places, "
            "with a two-module gripper (two vacuum frames on a spreading axis, 90 kg, ours) that "
            "takes a stop's two modules from two pallets beside platform a and sets them together "
            "as one rigid load (layout/layout_pair.h); K's rivet station as it is (four KR 20 "
            "rivet arms, tack then finish). index_settle_s 1.15 (run 309). Made by "
            "docs/rover-cell-line-l/make_line_l.py."
        )
    else:
        c3(L)
        L["title"] = (
            "Line M (task 331): line K with both KR 210 module arms bolted to the skids, no pedestals"
        )
        L["summary"] = (
            "Run 326's C3 on line K (task 319): K's two KR 210 module arms off their pedestals, "
            "bolted to the skids on adapter plates (base 0.41 m); K's rivet station as it is (four "
            "KR 20 rivet arms). index_settle_s 1.15 (run 309). Made by "
            "docs/rover-cell-line-l/make_line_l.py --c3."
        )
    return L


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="")
    ap.add_argument("--c3", action="store_true")
    ap.add_argument("--dir", default=os.path.join("rover_cell", "layouts"))
    ap.add_argument(
        "--screen", default="", help="screens: Python assignments to this module's globals"
    )
    a = ap.parse_args(argv[1:])
    if a.screen:
        exec(a.screen, globals())
    name = a.name or ("rover_cell_line_m" if a.c3 else "rover_cell_line_l")
    with open(os.path.join("rover_cell", "layouts", "rover_cell_v16_legs.json")) as f:
        src = json.load(f)
    L = make(9, name, src, "c3" if a.c3 else "c6")
    path = os.path.join(a.dir, name + ".json")
    with open(path, "w") as f:
        json.dump(L, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
