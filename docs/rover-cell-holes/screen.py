#!/usr/bin/env python3
"""Run 212's screen of a plan: each bay's stage spans and whether any swage of a module starts
before the module's last pin has ended (bay/bay_hardware.h: the collars are swaged once all four
pins are in). The planner's rule (layout/layout_plan.cc, needs_of; swage_after_pins) has a swage
wait only for the module's last pin before it in the step list, and borrowed_last moves a lent
pin after the owner's swages, so a split that lends a pin can plan, verify and still swage early;
this flags it. It plans nothing; python3 only:
    python3 -B docs/rover-cell-holes/screen.py PLAN.json [PLAN.json ...]
"""

import json
import os
import re
import sys

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "time")
)
import stages  # noqa: E402


def early_swages(plan):
    pins, swages = {}, {}
    for s in plan["steps"]:
        m = re.match(r"(pin|swage) (\d+)/(\d+)$", s.get("what", ""))
        if not m:
            continue
        key = (s.get("bay", 0), int(m.group(2)))
        if m.group(1) == "pin":
            pins[key] = max(pins.get(key, 0.0), s["end"])
        else:
            swages.setdefault(key, []).append((s["start"], s["what"], s["arm"]))
    bad = []
    for key, lst in swages.items():
        for start, what, arm in lst:
            if start < pins.get(key, 0.0) - 1e-6:
                bad.append(
                    "bay %d %s (%s) at %.1f s, last pin of module %d ends %.1f s"
                    % (key[0], what, arm, start, key[1], pins[key])
                )
    return bad


def main(argv):
    for path in argv[1:]:
        plan = json.load(open(path))
        bays = max(e.get("bay", 0) for e in plan["events"]) + 1
        spans = [
            "/".join("%.1f" % (t1 - t0) for t0, t1 in stages.windows(plan["events"], b))
            for b in range(bays)
        ]
        bad = early_swages(plan)
        print(
            "%s | bay_planned_s %.2f | stage spans by bay %s | swages before the last pin: %d"
            % (os.path.basename(path), plan["bay_planned_s"], " ; ".join(spans), len(bad))
        )
        for b in bad[:6]:
            print("   ", b)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
