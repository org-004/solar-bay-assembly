#!/usr/bin/env python3
"""Run 221's reading of a plan: bay 0's stage spans and when each module set ends, from the
stage's opening (docs/rover-cell-v39-time/planpath.py's windows), and the plan's figures.
cycle_s is the plan summary's (the PLAN.txt beside PLAN.json, `plan_layout --summary`), when
there is one. Standard library only; plans nothing:
    python3 -I docs/rover-cell-module-side/screen.py PLAN.json [PLAN.json ...]
"""

import json
import os
import re
import sys

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rover-cell-v39-time")
)
import planpath as pp  # noqa: E402


def summary(path):
    txt = os.path.splitext(path)[0] + ".txt"
    out = {}
    if os.path.exists(txt):
        for line in open(txt):
            m = re.match(r"(cycle_s|one_bay_s): ([\d.]+)", line)
            if m:
                out[m.group(1)] = float(m.group(2))
    return out


def main(argv):
    for path in argv[1:]:
        plan = pp.load(path)
        name = os.path.basename(path)
        if not plan.get("complete"):
            print("%s | incomplete" % name)
            continue
        wins = pp.stage_windows(plan, 0)
        sets = {}
        for s in plan["steps"]:
            m = re.match(r"set module (\d+)$", s["what"])
            if m and s.get("bay", 0) == 0:
                sets[int(m.group(1))] = (s["end"], s["arm"])
        cols = []
        for o, c in wins:
            ms = sorted((t - o, m, a) for m, (t, a) in sets.items() if o <= t <= c)
            cols.append(
                "%.1f [%s]"
                % (
                    c - o,
                    ", ".join(
                        "%d: %.1f%s" % (m, t, "" if a == "module_arm_a" else " (%s)" % a)
                        for t, m, a in ms
                    ),
                )
            )
        f = summary(path)
        print(
            "%s | one_bay %.2f | cycle_s %s | bay-0 stages: %s"
            % (
                name,
                pp.bay_events(plan, 0)[0]["bay_out"]["t1"],
                "%.2f" % f["cycle_s"] if "cycle_s" in f and plan.get("bays", 1) > 1 else "-",
                " / ".join(cols),
            )
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
