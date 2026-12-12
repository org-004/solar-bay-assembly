#!/usr/bin/env python3
"""Writes run 208's module-order candidates of rover_cell_v8_ta (v35) and their 8-module twins.

Each candidate is rover_cell_v8_ta with only order.modules changed (layout data; no station
moved, the take_ahead rule kept) and is named rover_cell_v8_ta_o<order>, e.g.
rover_cell_v8_ta_o021453768; its twin <name>_m8 is made by rover_cell/bay_count/make_m8.py's
make_m8 (so stage 3 at 8 modules follows that tool's rule). Files go to OUT_DIR, not to
rover_cell/layouts/: none of them is registered. Plan them with plan_layout's runfiles and
LAYOUT_DIR=OUT_DIR (library planner.md). Standard library only, from the root:
    python3 -I docs/rover-cell-order/make_orders.py OUT_DIR 021453768 012345678 ...
"""

import json
import os
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "rover_cell", "bay_count"))
import make_m8  # noqa: E402


def main(argv):
    if len(argv) < 3:
        sys.stderr.write("usage: make_orders.py OUT_DIR ORDER...\n")
        return 2
    out = argv[1]
    with open(os.path.join(ROOT, "rover_cell", "layouts", "rover_cell_v8_ta.json")) as f:
        base = json.load(f)
    for code in argv[2:]:
        order = [int(c) for c in code]
        if sorted(order) != list(range(9)):
            sys.stderr.write("%s: not an order of modules 0-8\n" % code)
            return 2
        lay = json.loads(json.dumps(base))
        lay["name"] = "rover_cell_v8_ta_o" + code
        lay["order"]["modules"] = order
        twin = make_m8.make_m8(lay)
        for d in (lay, twin):
            with open(os.path.join(out, d["name"] + ".json"), "w") as f:
                json.dump(d, f, indent=2)
                f.write("\n")
        print(lay["name"], order, "m8:", twin["order"]["modules"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
