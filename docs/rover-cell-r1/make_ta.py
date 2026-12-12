#!/usr/bin/env python3
"""Writes run 192's variants of a layout (default rover_cell_v8, the chosen two-rover form) into rover_cell/layouts/.

  --take-ahead  order.modules_start "take_ahead" (layout/layout.h, WorkOrder): module_arm_a takes
                a module without waiting for any bolt and holds it where the take's retreat left
                it until the strap bolts of the module's two rails are driven; then it sets it.
  --swage-split run 188's split of the swages between the pin arms: points 6-7 and 19 to
                pin_arm_a, point 29 to pin_arm_b (layout data only).

The name is the base's with _ta, _sw or _ta_sw (rover_cell_v8_ta, ...). Standard library only:
    python3 -I docs/rover-cell-r1/make_ta.py [--base rover_cell_v8] --take-ahead [--swage-split]
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
LAYOUTS = os.path.join(ROOT, "rover_cell", "layouts")

# Run 188: the swages each pin arm drives with the split (v6_two, v8: a 0-5,12-17,24-29; b 6-11,18-23,30-35).
SWAGES = {"pin_arm_a": "0-7,12-17,19,24-28", "pin_arm_b": "8-11,18,20-23,29-35"}


def main(argv):
    take_ahead = "--take-ahead" in argv
    split = "--swage-split" in argv
    if not (take_ahead or split):
        sys.exit("usage: make_ta.py [--base NAME] [--take-ahead] [--swage-split]")
    base = argv[argv.index("--base") + 1] if "--base" in argv else "rover_cell_v8"
    with open(os.path.join(LAYOUTS, base + ".json")) as f:
        d = json.load(f)
    name = base + ("_ta" if take_ahead else "") + ("_sw" if split else "")
    d["name"] = name
    changes = []
    if take_ahead:
        changes.append("a module taken before its rails are bolted and set after them")
    if split:
        changes.append("run 188's swage split between the pin arms")
    d["title"] = "%s, %s (run 192)" % (base, " and ".join(changes))
    text = []
    if take_ahead:
        d["order"]["modules_start"] = "take_ahead"
        d["order"]["note"] = (
            "Run 192: modules_start take_ahead. module_arm_a takes each module as soon as it is free "
            "(no bolt gates the take) and holds it where the take's retreat left it, above its pallet, "
            "until the strap bolts of the module's two rails are driven; then it sets it. Run 188 found "
            "only the set needs the bolts. The order of modules is %s's: "
            % base
            + d["order"]["note"]
        )
        text.append(
            "modules_start take_ahead (the take not gated by bolts, the set after its two rails' bolts)"
        )
    if split:
        for w in d["work"]:
            if w["kind"] == "swage" and w["arm"] in SWAGES:
                w["points"] = SWAGES[w["arm"]]
                w["note"] += (
                    " Run 192 (run 188's split): swage points 6-7 and 19 by pin_arm_a, 29 by pin_arm_b."
                )
        text.append("run 188's swage split (points 6-7 and 19 to pin_arm_a, 29 to pin_arm_b)")
    d["summary"] = base + " with " + " and ".join(text) + "; nothing else changed. " + d["summary"]
    out = os.path.join(LAYOUTS, name + ".json")
    with open(out, "w") as f:
        json.dump(d, f, indent=2)
        f.write("\n")
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1:])
