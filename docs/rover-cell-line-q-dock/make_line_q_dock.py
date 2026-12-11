#!/usr/bin/env python3
"""Writes line Q docked (task 490) as a layout: rover_cell/layouts/<name>.json, a bay of 9. Its twin of 8
is made by rover_cell/bay_count/make_m8.py.

It is line Q with SAXM cups (task 484: rover_cell/layouts/rover_cell_line_q_saxm.json, read as committed)
with each module pallet on a dock whose top leans back 15 deg, the stack's tops away from the arm, with a
plate behind the stack: task 487's hold (docs/rover-cell-pallet-wind/README.md, option (a), LONGi's
"support at 75 deg"). The dock is the pallet's "dock" (layout/pallet_dock.h): the checker, the planner, the
verifier and physics take the modules at the tilt and keep the arms off the top and the plate; the fault
count holds the stack as the dock leans it (count_faults' default hold "layout"); its stowed form travels
on the pallet's platform (transport rows) and its kilograms are in rover_cell/mass/rows.csv. Nothing else
of Q with SAXM cups changes.

  python3 -I docs/rover-cell-line-q-dock/make_line_q_dock.py [--name NAME] [--lean DEG]   (from the root)
"""
import argparse
import copy
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
BASE = "rover_cell_line_q_saxm"

TOP_KG, JACK_KG, PLATE_KG = 49.0, 15.0, 60.0   # ours (task 487's sizing): RHS 80x40x3 top, jack, RHS 60x40x3 plate
# The stands' deck lowered from Q's 0.752 m (Uline H-2508: 10-35 in): leaned back, the front slots stand 0.31 m
# higher than the back ones; at 0.752 the KR 210's elbow comes within 14-19 mm of the canopy's roof on the
# front takes' retreats, at 0.44 the last take is past joint 2's margin when the platforms stand 25 mm closer.
BASE_M = 0.50
PLATE_M = 1.134                                 # as high as a module standing on its long edge
# Stowed: the top folded flat with the plate on it, 2.50 x 1.22 x 0.12 m, standing on its long edge along
# the platform's outer edge, inside the canopy's mast nests and clear of the ports' zones (ours; the stands travel as before).
STOWED = {"a": [-3.03, 1.05], "b": [3.03, 1.6]}


def make(name, lean, base=None):
    with open(os.path.join(ROOT, "rover_cell/layouts/%s.json" % BASE)) as f:
        L = copy.deepcopy(json.load(f))
    L["name"] = name
    L["title"] = ("Line Q docked (task 490): line Q with SAXM cups, each module pallet on a dock leaned back "
                  "%g deg against a plate behind the stack" % lean)
    L["summary"] = ("Line Q with SAXM cups (task 484) with task 487's hold of the opened pallet as layout data: "
                    "each module pallet stands on a dock whose top is hinged at its back edge and lifted at the front "
                    "and leaned back %g deg (LONGi's support at 75 deg), its stack's tops away from the arm, "
                    "with a %.3f m plate behind the stack's last module (layout/pallet_dock.h). Every take is "
                    "planned at the tilt; the fault count holds the stack as the dock leans it. The dock's top, "
                    "jack and plate (%.0f kg, ours) travel folded on the pallet's platform. Made by "
                    "docs/rover-cell-line-q-dock/make_line_q_dock.py. Q with SAXM cups: "
                    % (lean, PLATE_M, TOP_KG + JACK_KG + PLATE_KG)) + L["summary"]
    for p in L["pallets"]:
        if base is not None:
            p["base_height"] = base
        rack = "a" if p["pos"][0] < 0 else "b"
        x, y = STOWED[rack]
        p["how"] = (p["how"] + " Task 490: the dock's top leans back %g deg about its back edge, the stack's tops "
                    "away from the arm, onto a plate behind the last module; the take comes onto the glass at "
                    "the tilt." % lean)
        p["dock"] = {
            "lean_deg": lean,
            "plate_m": PLATE_M,
            "mass_kg": TOP_KG + JACK_KG + PLATE_KG,
            "rack": rack,
            "stowed": [{"name": "folded", "size": [0.12, 2.5, 1.22], "pos": [x, y, 0.37 + 0.61]}],
            "how": ("A tilting top hinged at its back edge on the pallet's two stands (set at %.2f m, Q's 0.752), "
                    "lifted at the front by a jack to %g deg "
                    "(LONGi's support at 75 deg), with a plate behind the stack as high as a module; stowed, "
                    "the plate folds onto the top and the two travel on their long edge along the platform's "
                    "outer edge; the stands travel as before." % (p["base_height"], lean)),
            "basis": "ours",
            "source": ("Task 487 (docs/rover-cell-pallet-wind/README.md, option (a)): 0 pallet faults at 15 and "
                       "12.5 deg under the count's gusts. Kilograms ours: top RHS 80x40x3 ~9 m, 49 kg; jack "
                       "15 kg; plate RHS 60x40x3 frame and slats ~60 kg. The plate carries the stack's lean, "
                       "36 x 32.4 kg x g x sin(lean), and a 12 m/s gust's 0.18 kN; LONGi asks a support of at "
                       "least 660 kg (6.5 kN): the plate is sized to that (ours)."),
        }
    for a in L["approaches"]:
        if a["kind"] == "module_take":
            # The retreat leaves the glass at 45 + lean deg to it, so that in the world it is Q's: toward the
            # cell and up at 45 deg (the tool's frame leans with the stack).
            r = math.radians(45.0 - lean)
            a["retreat_dir"] = [0.0, -math.sin(r), -math.cos(r)]
            a["note"] += (" On a dock (task 490) the tool's frame leans back with the stack by the dock's lean: the "
                          "approach is onto the glass as before and the retreat turns by the lean within the tool's "
                          "frame, so it is still toward the cell and up at 45 degrees in the world.")
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="rover_cell_line_q_dock")
    ap.add_argument("--lean", type=float, default=15.0)
    ap.add_argument("--base", type=float, default=BASE_M, help="the stands' deck height, m (Q's 0.752)")
    a = ap.parse_args()
    L = make(a.name, a.lean, a.base)
    path = os.path.join(ROOT, "rover_cell/layouts/%s.json" % a.name)
    with open(path, "w") as f:
        json.dump(L, f, indent=2)
        f.write("\n")
    print(path)


if __name__ == "__main__":
    main()
