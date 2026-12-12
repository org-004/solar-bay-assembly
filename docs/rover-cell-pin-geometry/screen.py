#!/usr/bin/env python3
"""Run 216's screen of a plan: each bay's stage spans (tools/time/stages.py) and two counts of
early swages. "steps" is run 212's (docs/rover-cell-holes/screen.py): a swage step that starts
before its module's last pin ends. A step's start includes the arm's wait at its wait pose, so an
idle third arm that is listed early (pin_arm_c) is flagged although it moves to the hole only
after the pin; "work" counts a swage whose work segment (the process at the hole) starts before
the module's last pin ends, which is what bay/bay_hardware.h forbids. Plans nothing:
    python3 -B docs/rover-cell-pin-geometry/screen.py PLAN.json [PLAN.json ...]
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "time"))
sys.path.insert(0, os.path.join(HERE, "..", "rover-cell-holes"))
import stages  # noqa: E402
import screen as screen212  # noqa: E402


def work_early(plan):
    """Swages whose work segment starts before the module's last pin ends."""
    pins, swage_steps = {}, {}
    for s in plan["steps"]:
        m = re.match(r"(pin|swage) (\d+)/(\d+)$", s.get("what", ""))
        if not m:
            continue
        key = (s.get("bay", 0), int(m.group(2)))
        if m.group(1) == "pin":
            pins[key] = max(pins.get(key, 0.0), s["end"])
        else:
            swage_steps[s["number"]] = (key, s["what"], s["arm"])
    bad = []
    for arm in plan["arms"]:
        for g in arm["segments"]:
            if g["kind"] == "work" and g["step"] in swage_steps:
                key, what, who = swage_steps[g["step"]]
                if g["t0"] < pins.get(key, 0.0) - 1e-6:
                    bad.append(
                        "bay %d %s (%s) works at %.1f s, last pin %.1f s"
                        % (key[0], what, who, g["t0"], pins[key])
                    )
    return bad


def main(argv):
    for path in argv[1:]:
        plan = json.load(open(path))
        if not plan.get("complete"):
            print("%s | incomplete" % os.path.basename(path))
            continue
        bays = max(e.get("bay", 0) for e in plan["events"]) + 1
        spans = [
            "/".join("%.1f" % (t1 - t0) for t0, t1 in stages.windows(plan["events"], b))
            for b in range(bays)
        ]
        steps = screen212.early_swages(plan)
        work = work_early(plan)
        print(
            "%s | bay_planned_s %.2f | stage spans by bay %s | early swages: steps %d, work %d"
            % (
                os.path.basename(path),
                plan["bay_planned_s"],
                " ; ".join(spans),
                len(steps),
                len(work),
            )
        )
        for b in work[:6]:
            print("   ", b)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
