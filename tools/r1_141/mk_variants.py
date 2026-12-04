#!/usr/bin/env python3
"""Writes layouts/rover_cell_v4_m8.json and layouts/rover_cell_v4_m10.json
from layouts/rover_cell_v4.json (run 141): the chosen layout with a bay of
8 and of 10 modules ("bay_modules", src/layout.h). Not versions.

Everything but the bay's count and the lists that name its parts is v4's:
arms, tracks, stocks, pallets, the rover, the three stages and their
offsets. The part that changes is the last stage's:
  m8:  stage 3 rails 7-8, modules 6-7; module 8 and rail 9 are gone, so
       pin_arm_b's last module is 7 (holes 28-31) and the order drops 8.
  m10: stage 3 rails 7-10, modules 6-9; module 9 (holes 36-39) goes to
       pin_arm_a, which has one module (6) there against pin_arm_b's two
       (7, 8), and is set last.
  python3 -I tools/r1_141/mk_variants.py   (the committed files)
"""
import json


def variant(n):
    L = json.load(open("layouts/rover_cell_v4.json"))
    name = "rover_cell_v4_m%d" % n
    L["name"] = name
    L["title"] = ("rover_cell_v4 with a bay of %d modules (%d rails): the chosen layout's cell, "
                  "its last stage taking the bay's count (run 141; not a version)" % (n, n + 1))
    L["summary"] = (
        "rover_cell_v4 (run 130, the chosen layout of direction rover-cell) unchanged but for the "
        "bay: bay_modules %d, so %d rails, %d pins, a tube of %.3f m and the lists that name the "
        "bay's parts (the third stage's rails and modules, the order of module sets and the pin "
        "arms' points). Made by tools/r1_141/mk_variants.py to report what the owner's range of "
        "8 to 10 modules a bay does to the chosen cell: which check rows fail and the floor." %
        (n, n + 1, 4 * n, 0.160 + n * 1.144 + 0.060 + 0.100))
    # Keys are written in v4's order, the new field after "base".
    out = {}
    for k, v in L.items():
        out[k] = v
        if k == "base":
            out["bay_modules"] = n
    L = out
    st = L["staging"]["stages"][2]
    assert st["rails"] == "7-9" and st["modules"] == "6-8"
    st["rails"] = "7-%d" % n
    st["modules"] = "6-%d" % (n - 1)
    if n == 8:
        L["order"]["modules"] = [0, 1, 2, 3, 4, 5, 7, 6]
        pts = {("locate", "pin_arm_b"): "8-11,20-23,28-31",
               ("pin", "pin_arm_b"): "8-11,20-23,28-31",
               ("swage", "pin_arm_b"): "6-11,18-23,30-31"}
    else:
        L["order"]["modules"] = [0, 1, 2, 3, 4, 5, 7, 8, 6, 9]
        pts = {("locate", "pin_arm_a"): "0-7,12-19,24-27,36-39",
               ("pin", "pin_arm_a"): "0-7,12-19,24-27,36-39",
               ("swage", "pin_arm_a"): "0-5,12-17,24-29,36-39"}
    L["order"]["note"] = (
        "rover_cell_v4's order (run 032's reasoning) for a bay of %d modules (run 141): %s" %
        (n, "module 8 is gone, so the third stage sets 7 and then 6." if n == 8 else
         "module 9 is pin_arm_a's second module of the third stage and is set last, after 7, 8 and 6."))
    for w in L["work"]:
        key = (w["kind"], w["arm"])
        if key in pts:
            w["points"] = pts[key]
    with open("layouts/%s.json" % name, "w") as f:
        json.dump(L, f, indent=2, ensure_ascii=False)
        f.write("\n")


for count in (8, 10):
    variant(count)
