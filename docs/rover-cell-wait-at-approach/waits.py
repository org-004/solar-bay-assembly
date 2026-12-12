#!/usr/bin/env python3
"""Where a plan's arms wait with a part in hand on the way to its set: before the carry (at the
take's retreat pose, the pallet or the stock) and at the set's approach pose
(line.wait_at_approach, layout/layout_hover.h), for each arm that carries; for each stop of two
modules, how long after the first module's seat the second is seated (a seat is the start of a
set's work segment); the cycle (the scorecard's: the three bays' span over 3) and the mix of a
pair of 9 and 8 ((cycle at 8 + cycle at 9) / 17).

Also, for task 444's R7: each wait before a carry by its cause (another arm in the way, "to pass";
an order of work, "for step ..."; the tube, "while the tube ..." or "for the tube ..."), and for
module_arm_a, the second module's arm, when its way down starts against the instant the first
module's arm lets go (the end of that arm's set work).

  python3 -I docs/rover-cell-wait-at-approach/waits.py [PLAN.json ...]   (from the root)

Without arguments: the committed plans of v57's cell and of the candidates, seed 1
(rover_cell/plans/) and seed 2 (docs/rover-cell-wait-at-approach/seed2/).
"""

import json
import os
import sys

BASE = "rover_cell_line_k_seat_rails_round"
NAMES = [BASE, BASE + "_m8", BASE + "_hover", BASE + "_hover_m8"]
DIRS = [
    ("seed 1", os.path.join("rover_cell", "plans")),
    ("seed 2", os.path.join("docs", "rover-cell-wait-at-approach", "seed2")),
]


def carries(segments):
    """Each carry of a part to its set: (wait before, wait at the approach pose, seat, carry
    start, held, the waits before as (seconds, reason), approach start, work end)."""
    out = []
    for i, s in enumerate(segments):
        if s["kind"] != "move" or not s["held"]:
            continue
        before = 0.0
        reasons = []
        j = i - 1
        while j >= 0 and segments[j]["kind"] == "wait" and segments[j]["held"] == s["held"]:
            before += segments[j]["t1"] - segments[j]["t0"]
            reasons.append((segments[j]["t1"] - segments[j]["t0"], segments[j]["reason"]))
            j -= 1
        above = 0.0
        j = i + 1
        while j < len(segments) and segments[j]["kind"] == "wait":
            above += segments[j]["t1"] - segments[j]["t0"]
            j += 1
        if (
            j + 1 >= len(segments)
            or segments[j]["kind"] != "approach"
            or segments[j + 1]["kind"] != "work"
        ):
            continue
        out.append(
            (
                before,
                above,
                segments[j + 1]["t0"],
                s["t0"],
                s["held"],
                reasons,
                segments[j]["t0"],
                segments[j + 1]["t1"],
            )
        )
    return out


def spread(values, unit="s"):
    if not values:
        return "none"
    return "%.2f %s (%.2f to %.2f)" % (sum(values) / len(values), unit, min(values), max(values))


def cause(reason):
    if " to pass" in reason:
        return "way"
    if reason.startswith("for step"):
        return "order"
    if "tube" in reason:
        return "tube"
    return "other"


def cycle(plan):
    ins = [e["t0"] for e in plan["events"] if e["kind"] == "tube_in"]
    outs = [e["t1"] for e in plan["events"] if e["kind"] == "bay_out"]
    return (
        (max(outs) - min(ins)) / plan["bays"]
        if isinstance(plan["bays"], int)
        else (max(outs) - min(ins)) / len(ins)
    )


def report(path):
    with open(path) as f:
        plan = json.load(f)
    c_s = cycle(plan)
    print("%s: cycle %.2f s (three bays back to back over 3)" % (path, c_s))
    seats = []
    for arm in plan["arms"]:
        c = carries(arm["segments"])
        if not c:
            continue
        waited = [x for x in c if x[0] > 1e-9]
        above = [x for x in c if x[1] > 1e-9]
        print(
            "  %-13s %2d carries of a %s; waits before the carry %2d, %s; at the approach pose %2d, %s"
            % (
                arm["name"],
                len(c),
                c[0][4],
                len(waited),
                spread([x[0] for x in waited]),
                len(above),
                spread([x[1] for x in above]),
            )
        )
        by = {}
        for x in c:
            for s, r in x[5]:
                by.setdefault(cause(r), []).append(s)
        print(
            "  %-13s   before the carry by cause: %s"
            % (
                "",
                "; ".join(
                    "%s %d, %.2f s in all" % (k, len(v), sum(v)) for k, v in sorted(by.items())
                )
                or "none",
            )
        )
        if c[0][4] == "module":
            seats += [(x[2], arm["name"], x) for x in c]
    # A stop: the seats between two moves of the tube (tube_in, transfer).
    cuts = sorted(
        e["t0"] for e in plan["events"] if e["kind"] in ("tube_in", "transfer", "bay_out")
    )
    seats.sort(key=lambda s: s[0])
    gaps, late = [], []
    for lo, hi in zip(cuts, cuts[1:] + [float("inf")]):
        stop = [s for s in seats if lo <= s[0] < hi]
        if len(stop) == 2 and stop[0][1] != stop[1][1]:
            gaps.append(stop[1][0] - stop[0][0])
            first, second = stop[0][2], stop[1][2]
            # The second arm's way down against the first arm's letting go.
            order = sum(s for s, r in second[5] if cause(r) == "order")
            late.append((second[6] - first[7], second[1] > 1e-9, order))
    print(
        "  stops of two modules %d: the second seated %s after the first"
        % (len(gaps), spread(gaps))
    )
    if late:
        hov = [d for d, a, _ in late if a]
        rest = [d for d, a, _ in late if not a]
        print(
            "  the second module's way down starts after the first is let go: having waited above "
            "%d, %s; not %d, %s" % (len(hov), spread(hov), len(rest), spread(rest))
        )
        ordered = [(d, o) for d, a, o in late if not a and o > 1e-9]
        if ordered:
            floor = min(hov) if hov else min(d for d, _, _ in late)
            print(
                "  of those not, after a wait for order before the carry %d (%.2f s in all); "
                "their way down later than the earliest above (%.2f s) by %s in all"
                % (
                    len(ordered),
                    sum(o for _, o in ordered),
                    floor,
                    "%.2f s" % sum(max(0.0, d - floor) for d, _ in ordered),
                )
            )
    return c_s


def main(argv):
    if len(argv) > 1:
        for path in argv[1:]:
            report(path)
        return 0
    for seed, d in DIRS:
        print("== %s (%s)" % (seed, d))
        cyc = {}
        for name in NAMES:
            path = os.path.join(d, name + ".json")
            if not os.path.exists(path):
                print("%s: missing" % path)
                continue
            cyc[name] = report(path)
        for name in (BASE, BASE + "_hover"):
            if name in cyc and name + "_m8" in cyc:
                print(
                    "  mix %s: %.3f s a module ((%.2f + %.2f) / 17)"
                    % (name, (cyc[name] + cyc[name + "_m8"]) / 17.0, cyc[name + "_m8"], cyc[name])
                )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
