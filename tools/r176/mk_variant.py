#!/usr/bin/env python3
"""Run 176: rover_cell_v4_m8 with the rover gripping the 8-module bay at
hold_2/hold_6 instead of hold_3/hold_7 (rover_cell_v4_m8_h26). Only the grips,
the roll lock and the text that names them change; stations, arms, stops,
stage offsets and process times are rover_cell_v4_m8's.

Run from the repository's root: python3 tools/r176/mk_variant.py
"""
import json

SRC = "rover_cell/layouts/rover_cell_v4_m8.json"
DST = "rover_cell/layouts/rover_cell_v4_m8_h26.json"

with open(SRC) as f:
    d = json.load(f)

d["name"] = "rover_cell_v4_m8_h26"
d["title"] = ("rover_cell_v4_m8 with the rover gripping the bay at hold_2/hold_6 "
              "(run 176; not a version)")
d["summary"] = ("rover_cell_v4_m8 (run 141: rover_cell_v4 with bay_modules 8) unchanged but for "
                "the rover's grips: stretches 2 and 6 instead of 3 and 7, the roll lock at "
                "stretch 2. For the 8-module bay (9.472 m) run 174 recommends these grips "
                "(masts at -2.860/+1.716 m from the bay's centre) so that the rover enters a "
                "row from both directions. Made by tools/r176/mk_variant.py to check whether "
                "the chosen cell still builds the bay with the rover gripping there.")
r = d["rover"]
r["grips"] = [2, 6]
r["angle_pin_hold"] = 2
r["does"] = r["does"].replace("stretches 3 and 7", "stretches 2 and 6").replace(
    "roll locked at stretch 3", "roll locked at stretch 2")
for s in d["staging"]["stages"]:
    s["held_by"] = s["held_by"].replace("stretches 3 and 7", "stretches 2 and 6").replace(
        "stretch 3", "stretch 2")
d["staging"]["why"] = d["staging"]["why"].replace("stretches 3 and 7", "stretches 2 and 6")

with open(DST, "w") as f:
    json.dump(d, f, indent=2)
    f.write("\n")
print("wrote", DST)
