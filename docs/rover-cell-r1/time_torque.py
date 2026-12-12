#!/usr/bin/env python3
"""Where each arm's time goes in a committed plan, in seconds a bay (run 187).

    python3 -I docs/rover-cell-r1/time_torque.py rover_cell/plans/rover_cell_v6.json rover_cell/plans/rover_cell_v7.json

For each plan and arm: the seconds of its segments by kind over the plan's bays, divided by the
bays: move (planned moves, settle included), legs (approach and retreat), work (process time at
the work pose), wait (standing at a wait or retreat pose for another step or the bay). Their sum is
the plan's span over its bays for every arm. Then, for two plans, the second's change by arm and kind.
Standard library only.
"""

import json
import sys

KINDS = ("move", "legs", "work", "wait")


def account(path):
    p = json.load(open(path))
    bays = max(1, p.get("bays", 1))
    out = {}
    for a in p["arms"]:
        acc = dict.fromkeys(KINDS, 0.0)
        for s in a["segments"]:
            k = "legs" if s["kind"] in ("approach", "retreat") else s["kind"]
            acc[k] += s["t1"] - s["t0"]
        out[a["name"]] = {k: v / bays for k, v in acc.items()}
    return out


def main(argv):
    plans = [(f, account(f)) for f in argv[1:]]
    for f, acc in plans:
        print(f)
        print("  %-14s" % "arm" + "".join("%9s" % k for k in KINDS) + "%9s" % "sum")
        for arm, a in acc.items():
            print(
                "  %-14s" % arm + "".join("%9.2f" % a[k] for k in KINDS) + "%9.2f" % sum(a.values())
            )
    if len(plans) == 2:
        (f0, a0), (f1, a1) = plans
        print("change, s a bay (%s against %s)" % (f1, f0))
        for arm in a1:
            if arm in a0:
                print(
                    "  %-14s" % arm + "".join("%+9.2f" % (a1[arm][k] - a0[arm][k]) for k in KINDS)
                )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
