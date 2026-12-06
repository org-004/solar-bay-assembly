#!/usr/bin/env python3
"""A bound on cycle_s if every move on the critical path took its TOPP time (task 241, R5).

    python3 -B bound.py PLAN.json TOPP_DIR [--list]

The critical path of each bay is walked back from its bay_out exactly as
tools/time/account.py walks it (its walk, copied: an arm's segments back in
time; at a wait on another arm, that arm's segment ending at or before the
wait's end; at a transfer or stage end, the latest work before it; to the
bay's tube_in). The bays of a committed plan tile (bay b's bay_out is bay
b+1's tube_in), so the plan's span is the sum of the bays' spans less the
shared events, and cycle_s = span / 3.

A re-time, not a re-plan: with the order and every wait kept, the plan's span
cannot fall by more than the sum, over the moves on each bay's critical path,
of (planned_s - TOPP s): the old critical path, shortened by its own moves'
gains, is still a path of the re-timed plan. So
    cycle_s after >= cycle_s - (that sum) / 3,
a lower bound on cycle_s (an upper bound on the gain). It is not a forecast:
run 218 found a re-time bound overstated the re-planned gain about tenfold.
TOPP times come from TOPP_DIR/topp_<plan>_<arm>_bay<b>.json (run.sh); a move
on the path without one counts no gain and is listed.
"""

import argparse
import collections
import json
import os
import re
import sys

EPS = 1e-6


def wait_on(reason):
    m = re.search(r"by (\w+)$", reason)
    if m:
        return m.group(1)
    m = re.match(r"for (\w+) to pass", reason)
    if m:
        return m.group(1) + " (passing)"
    if "move to stage" in reason:
        return "stage end"
    if "while the tube moves" in reason:
        return "transfer"
    if "come in and be clamped" in reason:
        return "tube in"
    if reason.startswith("bay out"):
        return "bay out"
    return reason


def critical_moves(p, bay):
    """[(arm, segment)] of the move segments on bay `bay`'s critical path."""
    events = [e for e in p["events"] if e.get("bay", 0) == bay]
    ev = {e["kind"]: e for e in events if e["kind"] != "transfer"}
    transfers = [e for e in events if e["kind"] == "transfer"]
    b0, b1 = ev["tube_in"]["t0"], ev["bay_out"]["t1"]
    arms = {a["name"]: [s for s in a["segments"] if s["t1"] > b0 + EPS and s["t0"] < b1 - EPS]
            for a in p["arms"]}

    def last_ending(arm, t):
        best = None
        for i, s in enumerate(arms[arm]):
            if s["t1"] <= t + EPS and (best is None or s["t1"] > arms[arm][best]["t1"] + EPS):
                best = i
        return best

    def latest_work_before(t):
        best, bt = None, -1.0
        for name, segs in arms.items():
            for i, s in enumerate(segs):
                if s["kind"] != "wait" and s["t1"] <= t + EPS and s["t1"] > bt + EPS:
                    best, bt = (name, i), s["t1"]
        return best

    out = []
    t = ev["bay_out"]["t0"]
    cur = latest_work_before(t)
    if cur is None or arms[cur[0]][cur[1]]["t1"] <= ev["release"]["t1"] + EPS:
        t = ev["release"]["t0"]
        cur = latest_work_before(t)
    guard = 0
    while cur is not None and guard < 100000:
        guard += 1
        arm, i = cur
        s = arms[arm][i]
        if s["kind"] != "wait":
            if s["kind"] == "move":
                out.append((arm, s))
            t = s["t0"]
            cur = (arm, i - 1) if i > 0 else None
            continue
        who = wait_on(s["reason"])
        if who in arms:
            j = last_ending(who, s["t1"])
            t = min(arms[who][j]["t1"], s["t1"])
            cur = (who, j)
            continue
        if who in ("stage end", "transfer"):
            tr = [e for e in transfers if e["t0"] <= s["t1"] + EPS and e["t1"] >= s["t1"] - EPS]
            tr = [e for e in transfers if abs(e["t1"] - s["t1"]) < 1e-3] or tr
            t = tr[0]["t0"]
            cur = latest_work_before(t)
            continue
        if who == "tube in":
            break
        t = s["t0"]
        cur = (arm, i - 1) if i > 0 else None
    return out[::-1], b1 - b0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("plan")
    ap.add_argument("topp_dir")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--need", action="store_true", help="print the arm and bay pairs on the paths")
    o = ap.parse_args()
    p = json.load(open(o.plan))
    name = p["layout"]
    bay_of = {s["number"]: s["bay"] for s in p["steps"]}
    span = max(e["t1"] for e in p["events"]) - min(e["t0"] for e in p["events"])
    cycle = span / p["bays"]
    # Each arm's moves of a bay in segment order, as topp_probe dump lists them.
    index = {}
    for a in p["arms"]:
        k = collections.Counter()
        for s in a["segments"]:
            if s["kind"] == "move" and s["path"]:
                b = bay_of[s["step"]]
                index[(a["name"], s["t0"])] = (b, k[b])
                k[b] += 1
    need = set()
    total_gain, rows = 0.0, []
    for bay in range(p["bays"]):
        moves, bay_span = critical_moves(p, bay)
        gain, missing, by_arm = 0.0, 0, collections.defaultdict(lambda: [0, 0.0, 0.0])
        for arm, s in moves:
            b, m = index[(arm, s["t0"])]
            need.add((arm, b))
            f = os.path.join(o.topp_dir, "topp_%s_%s_bay%d.json" % (name, arm, b))
            if not os.path.exists(f):
                missing += 1
                continue
            t = json.load(open(f))["moves"][m]
            g = s["planned_s"] - t["topp_s"]
            gain += g
            by_arm[arm][0] += 1
            by_arm[arm][1] += s["planned_s"]
            by_arm[arm][2] += g
            if o.list:
                print("bay %d %-13s step %4d planned %.3f topp %.3f gain %.3f" % (
                    bay, arm, s["step"], s["planned_s"], t["topp_s"], g))
        total_gain += gain
        rows.append((bay, bay_span, len(moves), gain, missing, dict(by_arm)))
    if o.need:
        for arm, b in sorted(need):
            print(arm, b)
        return 0
    print("%s: span %.2f s, cycle_s %.2f" % (name, span, cycle))
    for bay, bay_span, n, gain, missing, by_arm in rows:
        print("bay %d: span %.2f s, %d moves on the critical path, their TOPP gain %.2f s%s; %s" % (
            bay, bay_span, n, gain, " (%d without a TOPP time)" % missing if missing else "",
            ", ".join("%s %d moves %.2f -> gain %.2f" % (a, v[0], v[1], v[2])
                      for a, v in sorted(by_arm.items()))))
    print("bound: cycle_s >= %.2f - %.2f / %d = %.2f s (re-time of the critical path, a bound)" % (
        cycle, total_gain, p["bays"], cycle - total_gain / p["bays"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
