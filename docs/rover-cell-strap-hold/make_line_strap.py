#!/usr/bin/env python3
"""Writes the chosen line with task 510's strap (O1b) as a layout: rover_cell/layouts/<name>.json, a bay of 9.
Its twin of 8 is made by rover_cell/bay_count/make_m8.py.

The base is the chosen version when task 510 landed: the shaded docked line (v65, task 476,
rover_cell/layouts/rover_cell_line_q_shaded_dock_seat_rails_hover.json, read as committed; v62 line Q docked
when the task began). What changes is only what the stronger strap changes at the rail station and in
the product:
  - each nut arm's nutrunner: an in-line fixtured Atlas Copco QST50-90CT-T50-L187-H13 (20-90 N m, 650 r/min,
    5.8 kg, 464 mm long; P, product page) with an M12 socket and a reaction foot that bears on the strap's +X
    ear (E: 1.0 kg together), drawn as its body, its 187 mm front spindle and the socket;
  - the strap step: 6.0 s (the cell's) + 0.27 s (hold.py: the M12's 15 mm rundown at 650 r/min against the
    M8's at 1,000, and 0.2 s for the higher final step) = 6.3 s;
  - the rail's mass and its strap's: + hold.py's O1b kilograms a rail (band 80 x 3.0, M12, d14 pins, doublers).
The bolt, band, tab and free radius themselves are the bay's (bay/bay_hardware.h) and are not layout data.

  python3 -I docs/rover-cell-strap-hold/make_line_strap.py [--name NAME] [--base LAYOUT]   (from the root)
"""

import argparse
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import hold  # noqa: E402  (stdlib only)

BASE = "rover_cell_line_q_shaded_dock_seat_rails_hover"
TOOL_KG = hold.QST50["kg"] + hold.FOOT_SOCKET_KG  # 6.8 kg on the flange
BODY_L = hold.QST50["length_m"] - 0.187  # P 464 mm long, 187 of it the front spindle (L187)
SOCKET_L = 0.040  # E an M12 (18 AF) socket beyond the square drive
SIDE = 0.021  # E square of the 24 mm socket's and 23 mm spindle's area
STRAP_S = 6.3  # D hold.py: 6.0 + 0.27, to a tenth up


def make(name, base):
    with open(os.path.join(ROOT, "rover_cell/layouts/%s.json" % base)) as f:
        L = copy.deepcopy(json.load(f))
    kg = round(hold.o1b_kg_rail(), 3)
    L["name"] = name
    L["title"] = "The M12 strap (task 510): %s with each rail's strap an M12 at 84 N m" % (
        "v65, the shaded docked line" if base == BASE else base
    )
    L["summary"] = (
        "Task 510 puts task 508's O1b strap into the chosen line: each rail's strap is one M12 8.8 bolt "
        "at 84 N m on an 80 x 3.0 band (hold 2.06 at the governing stow, 1.51 at a failed one; "
        "docs/rover-cell-strap-hold/), driven by a QST50-90 class nutrunner whose foot takes the "
        "reaction on the strap's ear; the rail is %.3f kg heavier. Made by "
        "docs/rover-cell-strap-hold/make_line_strap.py from %s: " % (kg, base)
    ) + L["summary"]
    tools = 0
    for a in L["arms"]:
        for t in a.get("tools", []):
            if t["name"] != "nutrunner":
                continue
            tools += 1
            t["does"] = (
                "An in-line fixtured nutrunner (QST50-90 class) with an M12 socket on the bolt's axis and a "
                "reaction foot beside the socket that bears on the strap's +X ear, so the tightening "
                "torque closes through the strap and not the arm's wrist (task 510)."
            )
            t["mass_kg"] = TOOL_KG
            t["length"] = round(BODY_L + 0.187 + SOCKET_L, 3)
            # The last box is the tool's end on the bolt (the checker lets it near the rail and the tube): the
            # socket and the spindle's front, over the bay's free length (kStrapBoltFreeLength, 0.100 m), as
            # the QST34's 0.105 m socket box was; the spindle's rest behind it.
            front = 0.105
            t["boxes"] = [
                {
                    "name": "body",
                    "size": [0.07, 0.07, round(BODY_L, 3)],
                    "pos": [0, 0, round(BODY_L / 2, 4)],
                },
                {
                    "name": "spindle",
                    "size": [SIDE, SIDE, round(0.187 + SOCKET_L - front, 3)],
                    "pos": [0, 0, round(BODY_L + (0.187 + SOCKET_L - front) / 2, 4)],
                },
                {
                    "name": "socket",
                    "size": [SIDE, SIDE, front],
                    "pos": [0, 0, round(BODY_L + 0.187 + SOCKET_L - front / 2, 4)],
                },
            ]
            t["basis"] = "published (tool) / ours (foot, socket, envelopes)"
            t["source"] = (
                "Atlas Copco QST50-90CT-T50-L187-H13 (8435 4083 28) product page: 20-90 N m, 650 r/min, "
                "5.8 kg, 464 mm long, 1/2 in drive, 50 mm travel; + 1.0 kg reaction foot and M12 socket "
                "(ours); body boxed at 70 mm as the QST34's was (bracket), the 23 mm spindle and the 24 mm "
                "socket as squares of equal area. The foot (below the ears' underside, the bay's lowest "
                "point) is not drawn: the planner turns the tool freely about the bolt (task 510)."
            )
    if tools != 2:
        raise SystemExit("expected two nutrunners, found %d" % tools)
    steps = 0
    for w in L["work"]:
        if w["kind"] == "strap_bolt":
            steps += 1
            w["process_s"] = STRAP_S
            w["note"] = (
                "Run down and torque an M12 to 84 N m (6.3 s: the cell's 6 s for the M8 + 0.27 s, "
                "docs/rover-cell-strap-hold/hold.py), the rail gripped by its setting arm; the socket's "
                "foot takes the reaction on the strap's ear. Basis: 6 s ours, +0.27 s derived from the published speed."
            )
            w["basis"] = "ours"  # 6 s ours; the +0.27 s derived from the published 650 r/min (note)
    if steps == 0:
        raise SystemExit("no strap_bolt work")
    r = L["line"]["rail"]
    r["mass_kg"] = round(r["mass_kg"] + kg, 3)
    r["strap_mass_kg"] = round(r["strap_mass_kg"] + kg, 3)
    r["strap_width_m"] = (
        hold.BAND_W / 1e3
    )  # the band drawn, 80 x 3.0 (layouts naming none draw the M8's)
    r["strap_thickness_m"] = hold.BAND_T / 1e3
    r["source"] += (
        " Task 510: the M12 strap (band 80 x 3.0, d14 pins, 3.0 doublers) adds %.3f kg a rail "
        "(docs/rover-cell-strap-hold/hold.py)." % kg
    )
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="rover_cell_line_q_strap")
    ap.add_argument("--base", default=BASE)
    a = ap.parse_args()
    L = make(a.name, a.base)
    path = os.path.join(ROOT, "rover_cell/layouts/%s.json" % a.name)
    with open(path, "w") as f:
        json.dump(L, f, indent=2)
        f.write("\n")
    print(path)


if __name__ == "__main__":
    main()
