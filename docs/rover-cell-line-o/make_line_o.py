#!/usr/bin/env python3
"""Writes line O (task 387) as a layout: rover_cell/layouts/<name>.json, a bay of 9. Its twin of
8 is made by rover_cell/bay_count/make_m8.py.

O is line N (docs/rover-cell-line-n/make_line_n.py, task 385, v55) with its two module pallets
placed where task 382 found the KR 210 swings less (docs/rover-cell-pallet-presentation/):

  * pallet 0 (frame 1) at (-4.55, -2.05), yaw 90: beside platform a's -X side, 0.62 m toward -Y
    of the module arm (N: (-4.05, -0.212));
  * pallet 1 (frame 2) at (-2.70, -3.85), yaw 180: beyond platform a's -Y end, the glass toward
    +Y (N: (-4.05, -2.712), yaw 90);
  * each pallet's port moved with its deck (the zone the deck and 0.31 m behind it), as 382's
    probe_layout() does;
  * the module arm's wait pose moved over the new pallet 0, [62, -65, 155, -31, -67, 283]
    (N: [150, -65, 155, 62, -76, 246], over N's pallet 0);
  * the take's retreat given in the pallet's own frame ("pallet", layout/layout_line.h): out of
    the stack and up at 45 degrees, the same leg as N's for a pallet at yaw 90.

The take height stays N's 0.752 m (the docks change, not the height: rows.csv). --bed sets both
pallets on the levelled bed (deck 0.14 m, ours) with a steeper retreat (--retreat-deg, 382: 60).

  python3 -I docs/rover-cell-line-o/make_line_o.py [--name NAME] [--bed] [--retreat-deg D]
      [--wait A1,A2,A3,A4,A5,A6] [--limit X] [--off-axis Y] [--dir DIR]          (from the repository's root)
"""

import argparse
import importlib.util
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", rel))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


LN = _load("make_line_n", os.path.join("rover-cell-line-n", "make_line_n.py"))

PLACED = [
    {"pos": [-4.55, -2.05, 0.0], "yaw_deg": 90.0},  # pallet 0: -X side, 0.62 m toward -Y of the arm
    {"pos": [-2.70, -3.85, 0.0], "yaw_deg": 180.0},  # pallet 1: beyond platform a's -Y end
]
WAIT = [62, -65, 155, -31, -67, 283]  # module_arm's wait over the new pallet 0 (382, ours)
PLATFORM_A = (-3.3585, -0.9205, -3.029, 3.029)  # x0, x1, y0, y1 (ports' frames)
MODULE_L = 2.382
DECK_MARGIN = 0.02  # layout/layout_model.cc kPalletDeckMargin
BED_DECK_M = 0.14  # a maker's module pallet's own deck on the ground (382, ours)

HOW = [
    "Task 387 (382's placement): the maker's pallet of 36 modules on a dock beside platform a's -X "
    "side, 0.62 m toward -Y of the module arm, standing on their long edge, the stack along X, "
    "the glass of each toward the cell; module_arm takes the nearest one with frame 1 of its "
    "gripper. The forklift sets it from -X.",
    "Task 387 (382's placement): the maker's pallet of 36 modules on a dock beyond platform a's "
    "-Y end, standing on their long edge, the stack along Y, the glass of each toward +Y (the "
    "module arm); module_arm takes the nearest one with frame 2 of its gripper. The forklift sets "
    "it from -Y.",
]


def deck(p):
    c, yaw = p["pos"], math.radians(p["yaw_deg"])
    hx = MODULE_L / 2 + DECK_MARGIN
    hy = p["modules"] * p["pitch"] / 2 + DECK_MARGIN
    out = []
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        lx, ly = sx * hx, sy * hy
        out.append(
            (
                c[0] + math.cos(yaw) * lx - math.sin(yaw) * ly,
                c[1] + math.sin(yaw) * lx + math.cos(yaw) * ly,
            )
        )
    return out


# The KR 210's timing (layout/torque_limits.h). N ran 0.86 holding one module off the axis and 0.88
# otherwise; on O physics reads the closed pair's set +0.122 over inverse dynamics (step 120 of the
# bay of 9 clipped at 0.88), so O runs 0.86 throughout (off_axis 0: no off_axis_torque_limit).
LIMIT = 0.86
OFF_AXIS = 0.0


def make(n, name, src, bed=False, retreat_deg=None, wait=WAIT, limit=LIMIT, off_axis=OFF_AXIS):
    L = LN.make(n, name, src, limit, off_axis)
    for i, (p, s) in enumerate(zip(L["pallets"], PLACED)):
        p["pos"], p["yaw_deg"] = list(s["pos"]), s["yaw_deg"]
        p["how"] = HOW[i]
        if bed:
            p["base_height"] = BED_DECK_M
            p["how"] = p["how"].replace("on a dock", "set on the levelled bed (no dock)")
        port = [x for x in L["ports"] if x["name"] == "modules_%d" % i][0]
        xs = [c[0] for c in deck(p)]
        ys = [c[1] for c in deck(p)]
        if abs(p["yaw_deg"] - 90.0) < 1e-9:  # beside the -X side: the deck and 0.31 m behind
            x0, x1 = min(xs) - 0.31, max(xs) + 0.02
            port["frame_pos"] = [PLATFORM_A[0], p["pos"][1], 0.37]
            port["frame_yaw_deg"] = 180.0
            port["zone"] = {
                "size": [round(x1 - x0, 4), 2.45, 2.4],
                "pos": [round((x0 + x1) / 2, 4), p["pos"][1], 1.2],
            }
        else:  # beyond the -Y end: the deck and 0.31 m behind
            y0, y1 = min(ys) - 0.31, max(ys) + 0.02
            port["frame_pos"] = [p["pos"][0], PLATFORM_A[2], 0.37]
            port["frame_yaw_deg"] = -90.0
            port["zone"] = {
                "size": [2.45, round(y1 - y0, 4), 2.4],
                "pos": [p["pos"][0], round((y0 + y1) / 2, 4), 1.2],
            }
    arm = [a for a in L["arms"] if a["name"] == "module_arm"][0]
    arm["wait_joints_deg"] = list(wait)
    take = [a for a in L["approaches"] if a["kind"] == "module_take"][0]
    up = math.radians(retreat_deg if retreat_deg is not None else (60.0 if bed else 45.0))
    take["retreat_frame"] = "pallet"
    take["retreat_dir"] = [0.0, -math.cos(up), math.sin(up)]
    take["note"] = (
        "Onto the glass along the tool's axis; the module is drawn out of the pack "
        "toward the glass (the pallet's -y, layout/layout_line.h) and up at %g "
        "degrees, in each pallet's own frame (task 387)." % round(math.degrees(up), 3)
    )
    where = (
        (
            "both set on the levelled bed (no docks), the take's retreat %g degrees up"
            % round(math.degrees(up), 3)
        )
        if bed
        else "each on a fabricated steel dock"
    )
    L["title"] = (
        "Line O (task 387): line N with its module pallets placed where the KR 210 swings less"
        + (", on the bed" if bed else ", on lighter docks")
    )
    timed = (
        (
            "%.2f of its motors' torque holding one module off the flange's axis and %.2f otherwise"
            % (off_axis, limit)
        )
        if off_axis > 0.0
        else ("%.2f of its motors' torque throughout" % limit)
    )
    L["summary"] = (
        "Line N (task 385, v55: line M with its KR 210 timed at 0.86 holding one module off the "
        "flange's axis, 0.88 otherwise) with its two module pallets placed as task 382 found: "
        "pallet 0 at (-4.55, -2.05) yaw 90 beside platform a's -X side, pallet 1 at (-2.70, "
        "-3.85) yaw 180 beyond its -Y end, %s; the module arm's wait pose over the new pallet "
        "0 and the take's retreat in each pallet's own frame; the KR 210 timed at %s (physics on "
        "O's plans). Made by docs/rover-cell-line-o/make_line_o.py." % (where, timed)
    )
    return L


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="rover_cell_line_o")
    ap.add_argument("--dir", default=os.path.join("rover_cell", "layouts"))
    ap.add_argument("--bed", action="store_true")
    ap.add_argument("--retreat-deg", type=float, default=None)
    ap.add_argument("--wait", default=None, help="module_arm's wait pose, six degrees")
    ap.add_argument("--limit", type=float, default=LIMIT)
    ap.add_argument("--off-axis", type=float, default=OFF_AXIS)
    a = ap.parse_args(argv[1:])
    wait = [float(x) for x in a.wait.split(",")] if a.wait else WAIT
    with open(os.path.join("rover_cell", "layouts", "rover_cell_v16_legs.json")) as f:
        src = json.load(f)
    L = make(9, a.name, src, a.bed, a.retreat_deg, wait, a.limit, a.off_axis)
    path = os.path.join(a.dir, a.name + ".json")
    with open(path, "w") as f:
        json.dump(L, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
