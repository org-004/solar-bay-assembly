#!/usr/bin/env python3
"""Writes the shaded line (task 493) as a layout: rover_cell/layouts/<name>.json, a bay of 9. Its twin of 8 is
made by rover_cell/bay_count/make_m8.py.

It is line Q with SAXM cups (task 484, v61: rover_cell/layouts/rover_cell_line_q_saxm.json, read as committed)
without its "canopy" (task 430's C1: masts, roof, skirts, 3,100 kg) and so without the arms' ceiling (the
canopy's ceiling_m 3.45): the owner, 2026-12-10, assumes the cell works in shade set up on site, which is not
part of the product. Nothing else of Q_saxm changes.

  python3 -I docs/rover-cell-shaded/make_line_shaded.py [--name NAME]   (from the root)
"""
import argparse
import copy
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
BASE = "rover_cell_line_q_saxm"


def make(name):
    with open(os.path.join(ROOT, "rover_cell/layouts/%s.json" % BASE)) as f:
        L = copy.deepcopy(json.load(f))
    if "canopy" not in L:
        raise SystemExit("%s carries no canopy" % BASE)
    del L["canopy"]
    L["name"] = name
    L["title"] = ("Shaded line (task 493): line Q with SAXM cups (v61) without its canopy or the arms' ceiling; "
                  "the cell works in shade set up on site")
    L["summary"] = ("Line Q with SAXM cups (task 484, v61) without task 430's canopy (masts, roof and skirts, "
                    "3,100 kg) and without the arms' 3.45 m ceiling it brought: the cell is assumed to work in "
                    "shade set up on site, which is not part of the product and is not drawn (the owner, "
                    "2026-12-10). Re-planned so the arms use the height they are given back. Nothing else of "
                    "Q_saxm changes. Made by docs/rover-cell-shaded/make_line_shaded.py.")
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="rover_cell_line_q_shaded")
    a = ap.parse_args()
    L = make(a.name)
    path = os.path.join(ROOT, "rover_cell/layouts/%s.json" % a.name)
    with open(path, "w") as f:
        json.dump(L, f, indent=2)
        f.write("\n")
    print("wrote", path)


if __name__ == "__main__":
    main()
