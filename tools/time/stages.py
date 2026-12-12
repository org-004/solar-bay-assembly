#!/usr/bin/env python3
"""Each stage of each bay of a staged plan: its span, and how long each pin
arm waits on module_arm_a in it (run 142).

    python3 -B tools/time/stages.py rover_cell/plans/<name>.json

A stage runs from the clamp's end (stage 1) or the transfer's end to the
next transfer's start (or the bay out's start). A pin arm's wait counts when
its reason ends "by module_arm_a"; its work ends at its last segment in the
stage that is not a wait. It plans nothing; it needs only python3.
"""

import json
import sys


def windows(events, bay):
    e = [x for x in events if x.get("bay", 0) == bay]
    clamp = [x for x in e if x["kind"] == "clamp"][0]
    moves = sorted([x for x in e if x["kind"] == "transfer"], key=lambda x: x["t0"])
    out = [x for x in e if x["kind"] == "bay_out"][0]
    ends = [t["t0"] for t in moves] + [out["t0"]]
    starts = [clamp["t1"]] + [t["t1"] for t in moves]
    return list(zip(starts, ends))


def main():
    plan = json.load(open(sys.argv[1]))
    events = plan["events"]
    bays = max(e.get("bay", 0) for e in events) + 1
    arms = {a["name"]: a for a in plan["arms"]}
    print(
        "| bay | stage | span s | pin_arm_a waits on module_arm_a | "
        "pin_arm_b waits on module_arm_a | pin_arm_a work ends | pin_arm_b work ends |"
    )
    print("|---|---|---:|---:|---:|---:|---:|")
    total = {}
    for b in range(bays):
        for k, (t0, t1) in enumerate(windows(events, b)):
            waits, ends = [], []
            for name in ("pin_arm_a", "pin_arm_b"):
                w, last = 0.0, t0
                for s in arms[name]["segments"]:
                    lo, hi = max(s["t0"], t0), min(s["t1"], t1)
                    if hi <= lo:
                        continue
                    if s["kind"] == "wait":
                        if s["reason"].endswith("by module_arm_a"):
                            w += hi - lo
                    else:
                        last = max(last, hi)
                total[(b, name)] = total.get((b, name), 0.0) + w
                waits.append("%.1f" % w)
                ends.append("%.1f" % (last - t0))
            print("| %d | %d | %.1f | %s |" % (b, k + 1, t1 - t0, " | ".join(waits + ends)))
    for b in range(bays):
        a, c = total[(b, "pin_arm_a")], total[(b, "pin_arm_b")]
        print(
            "bay %d: pin_arm_a %.1f s, pin_arm_b %.1f s, both %.1f s waiting on module_arm_a"
            % (b, a, c, a + c)
        )


if __name__ == "__main__":
    main()
