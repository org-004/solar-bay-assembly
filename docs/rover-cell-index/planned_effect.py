#!/usr/bin/env python3
"""Line I's planned figures from plans re-planned with another index_settle_s (task 309, R3).

    python3 -I docs/rover-cell-index/planned_effect.py rover_cell/plans [DIR ...]

Each DIR holds rover_cell_line_i.json and rover_cell_line_i_m8.json (plan_layout --out). Prints
the index, cycle_s at 9 and at 8 (first tube_in start to last bay_out end, / 3, as
layout/scorecard_mix.cc), the mix in s a module ((c9 + c8) / 17), the steady stop (bay 2's stop
4 at 9) and how long after the index's end the first arm reaches the bay (its first approach to
a set or bolt in that stop). Standard library only.
"""
import json
import os
import sys


def cycle(plan):
    ev = plan["events"]
    t0 = min(e["t0"] for e in ev if e["kind"] == "tube_in")
    t1 = max(e["t1"] for e in ev if e["kind"] == "bay_out")
    return (t1 - t0) / 3.0


def steady(plan):
    tr = [e for e in plan["events"] if e["kind"] == "transfer" and e["bay"] == 2]
    a, b = tr[2], tr[3]  # stop 4 of bay 2 = from the 3rd index's start to the 4th's
    index = a["t1"] - a["t0"]
    first = None
    for arm in plan["arms"]:
        segs = arm["segments"]
        for i, s in enumerate(segs):
            if s["kind"] == "move" and a["t0"] <= s["t1"] <= b["t0"] and \
                    ("_set" in s.get("to", "") or "bolt" in s.get("to", "")):
                first = s["t1"] if first is None else min(first, s["t1"])
    return index, b["t0"] - a["t0"], first - a["t1"]


def main(dirs):
    print("| plans | index s | cycle at 9 s | at 8 s | s a module | steady stop s | "
          "first touch after the index s |")
    print("|---|---|---|---|---|---|---|")
    for d in dirs:
        p9 = json.load(open(os.path.join(d, "rover_cell_line_i.json")))
        p8 = json.load(open(os.path.join(d, "rover_cell_line_i_m8.json")))
        c9, c8 = cycle(p9), cycle(p8)
        idx, stop, touch = steady(p9)
        print("| %s | %.3f | %.2f | %.2f | %.3f | %.2f | %.2f |" % (
            d, idx, c9, c8, (c9 + c8) / 17.0, stop, touch))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["rover_cell/plans"]))
