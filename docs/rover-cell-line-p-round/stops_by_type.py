#!/usr/bin/env python3
"""Stops inside moves by arm type (module, rail, nut, rivet), plans side by side (task 442).

A stop: a knot inside a move where the time-optimal path speed is 0 (the count of
docs/rover-cell-move-rounding/stops.py); holding: the moves made holding a part.

  python3 -I docs/rover-cell-line-p-round/stops_by_type.py PLAN.json [PLAN.json ...]
"""

import json
import os
import sys
from collections import defaultdict


def stops(segment):
    speeds = segment.get("path_speed") or []
    zero = [i for i in range(1, len(speeds) - 1) if speeds[i] == 0.0]
    return len([i for k, i in enumerate(zero) if k == 0 or i != zero[k - 1] + 1])


def main(argv):
    types = ("module", "rail", "nut", "rivet")
    print("%-34s %8s " % ("plan", "bay_s") + " ".join("%14s" % t for t in types) + " %14s" % "all")
    for path in argv[1:]:
        with open(path) as f:
            plan = json.load(f)
        n, h = defaultdict(int), defaultdict(int)
        for arm in plan["arms"]:
            kind = arm["name"].split("_")[0]
            for s in arm["segments"]:
                if s["kind"] != "move":
                    continue
                n[kind] += stops(s)
                if s["held"]:
                    h[kind] += stops(s)
        cells = ["%6d (%2d held)" % (n[t], h[t]) for t in types]
        print(
            "%-34s %8.2f " % (os.path.basename(path)[:-5], plan["bay_planned_s"])
            + " ".join(cells)
            + " %6d (%2d held)" % (sum(n.values()), sum(h.values()))
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
