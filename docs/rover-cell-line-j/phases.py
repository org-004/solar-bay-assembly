#!/usr/bin/env python3
"""The module's rivet phase and a stop's breakdown from committed line plans (task 304).

  python3 -I docs/rover-cell-line-j/phases.py PLAN.json [--set-s 3.0] [--stop BAY STAGE]

Rivet phase of a module: from the module set down (its set's own work, set_s, has ended)
to the module arm's release (the start of its retreat). With rivet units (lines F-I) the
set's work segment carries the rivets and the heads' drop, so the phase is the work less
set_s; with rivet arms (line J, line.rivet_arms) it is the hold, the wait at the work pose
after the set's work. Printed per module of each bay and as the mean over the plan.

--stop BAY STAGE: the stop from the end of the index into it to the end of the index out of
it (the last stop: to its last arm's end): each arm's moving and working seconds (move,
approach, work, retreat), holding (a wait at its work pose holding a part: the held rail
or module) and idle, and the step that ends latest.
"""

import argparse
import json
import sys


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--set-s", type=float, default=3.0)
    ap.add_argument("--stop", nargs=2, type=int)
    a = ap.parse_args(argv[1:])
    p = json.load(open(a.plan))
    steps = {s["number"]: s for s in p["steps"]}
    phases = []
    for arm in p["arms"]:
        segs = arm["segments"]
        for i, g in enumerate(segs):
            st = steps.get(g["step"], {})
            if g["kind"] != "work" or not st.get("what", "").startswith("set module "):
                continue
            if (
                i + 1 < len(segs)
                and segs[i + 1]["kind"] == "wait"
                and segs[i + 1]["step"] == g["step"]
            ):
                phase = segs[i + 1]["t1"] - g["t1"]
            else:
                phase = g["t1"] - g["t0"] - a.set_s
            phases.append((st.get("bay", 0), int(st["what"].split()[2]), arm["name"], phase))
    phases.sort()
    for b, m, arm, ph in phases:
        print("bay %d module %d (%s): rivet phase %.3f s" % (b, m, arm, ph))
    if phases:
        print(
            "mean over %d modules: %.3f s; least %.3f, most %.3f"
            % (
                len(phases),
                sum(x[3] for x in phases) / len(phases),
                min(x[3] for x in phases),
                max(x[3] for x in phases),
            )
        )
    if not a.stop:
        return 0
    bay, stage = a.stop
    tr = [e for e in p["events"] if e["kind"] == "transfer" and e.get("bay", 0) == bay]
    into = next(e for e in tr if e["to_stage"] == stage)
    out = next((e for e in tr if e["from_stage"] == stage), None)
    t0, t1 = into["t1"], (out["t1"] if out else None)
    if t1 is None:
        t1 = max(
            g["t1"]
            for arm in p["arms"]
            for g in arm["segments"]
            if steps.get(g["step"], {}).get("bay", 0) == bay
        )
    print(
        "stop: bay %d stage %d, %.2f-%.2f s, %.2f s (index into it %.2f s)"
        % (bay, stage, t0, t1, t1 - t0, into["t1"] - into["t0"])
    )
    for arm in p["arms"]:
        busy = hold = 0.0
        last = None
        for g in arm["segments"]:
            lo, hi = max(g["t0"], t0), min(g["t1"], t1)
            if hi <= lo:
                continue
            if g["kind"] in ("move", "approach", "work", "retreat"):
                busy += hi - lo
                last = (g["t1"], steps.get(g["step"], {}).get("what", ""), g["kind"])
            elif (
                g["kind"] == "wait"
                and g.get("path")
                and g.get("held", "") == ""
                and any(
                    h["kind"] == "work" and h["step"] == g["step"] and abs(h["t1"] - g["t0"]) < 1e-9
                    for h in arm["segments"]
                )
            ):
                hold += hi - lo
        print(
            "  %-14s moving/working %6.2f  holding %6.2f  idle %6.2f  %s"
            % (
                arm["name"],
                busy,
                hold,
                t1 - t0 - busy - hold,
                "last: %s %s ends %.2f" % (last[1], last[2], last[0]) if last else "",
            )
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
