#!/usr/bin/env python3
"""Writes line Q with SAXM cups (task 484) as a layout: rover_cell/layouts/<name>.json, a bay of 9. Its twin
of 8 is made by rover_cell/bay_count/make_m8.py.

It is line Q (task 430, v60: rover_cell/layouts/rover_cell_line_q.json, read as committed) with each module
arm's module_gripper holding the module on 16 Schmalz SAXM 100 ED-85 bell cups (10.01.19.00009, 412 N at
-0.6 bar) in place of 16 SAB 100 bellows cups (190 N): task 471's winner (docs/rover-cell-wet-grip/README.md,
R3 (b)). The cups are the gripper's own data (the tool's "cups", layout/layout_parts.h), which the fault
count reads in place of rover_cell/faults/captures.csv's cup rows. The gripper's "cups" box is the cups'
extent at their pitches (4 x 4 cups of 111.1 mm at 0.297 x 0.112 m: 1.003 x 0.448 m, inside the 1.2 x 0.6 m
plate's footprint). Nothing else of Q changes.

  python3 -I docs/rover-cell-line-q-saxm/make_line_q_saxm.py [--name NAME]   (from the root)
"""
import argparse
import copy
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
BASE = "rover_cell_line_q"

CUP_D = 0.1111          # Schmalz SAXM 100: 111.1 mm across (published)
ALONG, ACROSS = 4, 4
PITCH_ALONG = 0.297     # as Q's SAB 100 (captures.csv cup_pitch_long, ours)
PITCH_ACROSS = 0.112    # task 471: four of 111.1 mm side by side (ours)
CUPS = {
    "part": "Schmalz SAXM 100 ED-85 G1/4-IG, part 10.01.19.00009",
    "along": ALONG,
    "across": ACROSS,
    "pitch_along_m": PITCH_ALONG,
    "pitch_across_m": PITCH_ACROSS,
    "force_n": 412.0,
    "mass_kg": 0.0338,
    "basis": "published",
    "source": "Schmalz 10.01.19.00009 (https://www.schmalz.com/en/10.01.19.00009): bell cup SAXM 100, ED-85 "
              "elastomer, suction force 412 N at -0.6 bar (theoretical, smooth dry face, no safety factor), "
              "111.1 mm across, 39.4 mm high, 33.8 g; lateral force 230 N dry. Chosen by task 471 "
              "(docs/rover-cell-wet-grip/README.md, R3 (b), R4) over the SAB 100's 190 N. The pitches are "
              "ours: along as the SAB 100's 0.297 m, across 0.112 m (four side by side).",
}


def up_to_mm(x):
    return math.ceil(round(x * 1000.0, 6)) / 1000.0


def make(name):
    with open(os.path.join(ROOT, "rover_cell/layouts/%s.json" % BASE)) as f:
        L = json.load(f)
    L = copy.deepcopy(L)
    L["name"] = name
    L["title"] = ("Line Q with SAXM cups (task 484): line Q (v60) with each module gripper on 16 Schmalz "
                  "SAXM 100 bell cups (412 N) in place of the SAB 100 (190 N)")
    L["summary"] = ("Line Q (task 430, v60) with task 471's cups: each module arm's module_gripper holds the "
                    "module by its glass on 16 Schmalz SAXM 100 ED-85 bell cups (10.01.19.00009, 412 N at "
                    "-0.6 bar, 4 x 4 at 0.297 x 0.112 m) in place of 16 SAB 100 bellows cups (190 N), as the "
                    "tool's own data (its \"cups\"), so the fault count's grip reads them; the cups' box is "
                    "their extent, 1.003 x 0.448 m, inside the 1.2 x 0.6 m plate. Nothing else of Q changes. "
                    "Made by docs/rover-cell-line-q-saxm/make_line_q_saxm.py. Q: " + L["summary"])
    extent = [up_to_mm((ALONG - 1) * PITCH_ALONG + CUP_D), up_to_mm((ACROSS - 1) * PITCH_ACROSS + CUP_D)]
    n = 0
    for arm in L["arms"]:
        for tool in arm.get("tools", []):
            if tool["name"] != "module_gripper":
                continue
            n += 1
            tool["does"] = ("Holds a module by its glass on 16 Schmalz SAXM 100 bell cups (its \"cups\"; "
                            "module_arm's combined gripper less the rail clamp, same plate and mass).")
            for box in tool["boxes"]:
                if box["name"] == "cups":
                    box["size"] = [extent[0], extent[1], box["size"][2]]
            tool["cups"] = CUPS
            tool["source"] = ("Designed here: envelope and mass (Q's); its cups Schmalz SAXM 100 "
                              "(task 484, the cups' source).")
    if n != 2:
        raise SystemExit("expected two module grippers, found %d" % n)
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="rover_cell_line_q_saxm")
    a = ap.parse_args()
    L = make(a.name)
    path = os.path.join(ROOT, "rover_cell/layouts/%s.json" % a.name)
    with open(path, "w") as f:
        json.dump(L, f, indent=2)
        f.write("\n")
    print("wrote", path)


if __name__ == "__main__":
    main()
