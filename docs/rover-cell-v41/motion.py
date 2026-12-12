#!/usr/bin/env python3
"""Bay 0's motion seconds per arm, moves and legs (approach + retreat), of plans (task 227, R7).

    python3 -I docs/rover-cell-v41/motion.py PLAN.json [PLAN.json ...]

A segment is in bay 0 when it starts before bay 0's bay_out. The first plan is the base: each
later plan prints its change against it.
"""

import json
import sys


def motion(path):
    p = json.load(open(path))
    end = next(e["t0"] for e in p["events"] if e["bay"] == 0 and e["kind"] == "bay_out")
    res = {}
    for a in p["arms"]:
        mv = lg = 0.0
        for s in a["segments"]:
            if s["t0"] >= end:
                continue
            d = s["t1"] - s["t0"]
            if s["kind"] == "move":
                mv += d
            elif s["kind"] in ("approach", "retreat"):
                lg += d
        res[a["name"]] = (mv, lg)
    return res


def main(argv):
    base = None
    for path in argv[1:]:
        r = motion(path)
        print(path)
        for arm, (mv, lg) in r.items():
            line = "  %-13s moves %8.2f s  legs %8.2f s" % (arm, mv, lg)
            if base and arm in base:
                line += "   change moves %+7.2f  legs %+7.2f" % (
                    mv - base[arm][0],
                    lg - base[arm][1],
                )
            print(line)
        base = base or r
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
