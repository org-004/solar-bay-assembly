#!/usr/bin/env python3
"""Where a plan's arms wait with a part in hand on the way to its set: before the carry (at the
take's retreat pose, the pallet or the stock) and at the set's approach pose
(line.wait_at_approach, layout/layout_hover.h), for each arm that carries; and for each stop of
two modules, how long after the first module's seat the second is seated (a seat is the start of
a set's work segment).

  python3 -I docs/rover-cell-wait-at-approach/waits.py PLAN.json [PLAN.json ...]
"""
import json
import os
import sys


def carries(segments):
    """Each carry of a part to its set: (wait before, wait at the approach pose, seat, carry start)."""
    out = []
    for i, s in enumerate(segments):
        if s["kind"] != "move" or not s["held"]:
            continue
        before = 0.0
        j = i - 1
        while j >= 0 and segments[j]["kind"] == "wait" and segments[j]["held"] == s["held"]:
            before += segments[j]["t1"] - segments[j]["t0"]
            j -= 1
        above = 0.0
        j = i + 1
        while j < len(segments) and segments[j]["kind"] == "wait":
            above += segments[j]["t1"] - segments[j]["t0"]
            j += 1
        if j + 1 >= len(segments) or segments[j]["kind"] != "approach" or segments[j + 1]["kind"] != "work":
            continue
        out.append((before, above, segments[j + 1]["t0"], s["t0"], s["held"]))
    return out


def spread(values):
    return "%.2f s (%.2f to %.2f)" % (sum(values) / len(values), min(values), max(values)) if values else "none"


def main(argv):
    for path in argv[1:]:
        with open(path) as f:
            plan = json.load(f)
        print("%s: one bay alone %.2f s" % (os.path.basename(path), plan["bay_planned_s"]))
        seats = []
        for arm in plan["arms"]:
            c = carries(arm["segments"])
            if not c:
                continue
            waited = [x for x in c if x[0] > 1e-9]
            above = [x for x in c if x[1] > 1e-9]
            print("  %-13s %2d carries of a %s; waits before the carry %2d, %s; at the approach pose %2d, %s"
                  % (arm["name"], len(c), c[0][4], len(waited), spread([x[0] for x in waited]),
                     len(above), spread([x[1] for x in above])))
            if c[0][4] == "module":
                seats += [(x[2], arm["name"]) for x in c]
        # A stop: the seats between two moves of the tube (tube_in, transfer).
        cuts = sorted(e["t0"] for e in plan["events"] if e["kind"] in ("tube_in", "transfer", "bay_out"))
        seats.sort()
        gaps = []
        for lo, hi in zip(cuts, cuts[1:] + [float("inf")]):
            stop = [s for s in seats if lo <= s[0] < hi]
            if len(stop) == 2 and stop[0][1] != stop[1][1]:
                gaps.append(stop[1][0] - stop[0][0])
        print("  stops of two modules %d: the second seated %s after the first" % (len(gaps), spread(gaps)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
