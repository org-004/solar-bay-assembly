#!/usr/bin/env python3
"""Counts where a plan's arms stand still inside a move: for each arm with a cornered move, its
moves, those with a corner, the stops inside them (a time-optimal move's path speed is 0 at a
knot that is not an end: Segment::path_speed), and the same for the moves made holding a part,
with their seconds (settle included) and the roundings taken (Segment::rounding).

  python3 -I docs/rover-cell-move-rounding/stops.py PLAN.json [PLAN.json ...]
"""

import json
import os
import sys
from collections import Counter


def stops(segment):
    speeds = segment.get("path_speed") or []
    zero = [i for i in range(1, len(speeds) - 1) if speeds[i] == 0.0]
    return len([i for k, i in enumerate(zero) if k == 0 or i != zero[k - 1] + 1])


def main(argv):
    for path in argv[1:]:
        with open(path) as f:
            plan = json.load(f)
        print("%s: one bay alone %.2f s" % (os.path.basename(path), plan["bay_planned_s"]))
        total = held_total = 0
        for arm in plan["arms"]:
            moves = [s for s in arm["segments"] if s["kind"] == "move"]
            cornered = [s for s in moves if len(s["path"]) > 2]
            if not cornered:
                continue
            held = [s for s in moves if s["held"]]
            inside = sum(stops(s) for s in moves)
            total += inside
            held_total += sum(stops(s) for s in held)
            roundings = Counter(s.get("rounding", 0) for s in cornered)
            print(
                "  %-13s %3d moves, %3d cornered, %3d stops inside"
                % (arm["name"], len(moves), len(cornered), inside)
                + (
                    "; holding a part %2d moves, %.2f s each, %2d stops"
                    % (
                        len(held),
                        sum(s["t1"] - s["t0"] for s in held) / len(held),
                        sum(stops(s) for s in held),
                    )
                    if held
                    else ""
                )
                + "; roundings "
                + ", ".join("%g: %d" % kv for kv in sorted(roundings.items()))
            )
        print("  stops inside moves: %d, holding a part %d" % (total, held_total))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
