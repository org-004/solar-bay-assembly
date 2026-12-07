#!/usr/bin/env python3
"""Task 277: per stage of bay 0, when each plan's last step of the stage ends, when its last
module set ends, the tail after it, the four last-ending steps (what binds) and the pin arms'
waits over 2 s for another arm to pass or for pin_arm_d's step. Reads plan
files, complete or not (plan_layout writes what it placed when a schedule blocks).

  python3 -I docs/rover-cell-v1-planned/stages.py PLAN.json [PLAN.json ...]

Stages by the step numbers of the transfers (69 and 127 at both types on these layouts).
"""
import json
import sys

TRANSFERS = (69, 127)


def main(argv):
    for path in argv[1:]:
        p = json.load(open(path))
        st = [s for s in p["steps"] if s.get("bay", 0) == 0 and s.get("end") is not None]
        print("%s (complete: %s)" % (path, p.get("complete")))
        bounds = [(1, TRANSFERS[0]), (TRANSFERS[0], TRANSFERS[1]), (TRANSFERS[1], 10 ** 6)]
        for k, (lo, hi) in enumerate(bounds, 1):
            ss = [s for s in st if lo < s["number"] < hi and s["what"] not in ("release", "bay out")]
            if not ss:
                print("  stage %d: nothing placed" % k)
                continue
            end = max(s["end"] for s in ss)
            sets = [s["end"] for s in ss if s["what"].startswith("set module")]
            last = max(sets) if sets else float("nan")
            tops = sorted(ss, key=lambda s: -s["end"])[:4]
            print("  stage %d: ends %.2f, last set %.2f, tail %.2f; last: %s" % (
                k, end, last, end - last,
                "; ".join("%s %s %.1f-%.1f" % (s["arm"], s["what"], s["start"], s["end"]) for s in tops)))
        # The waits of the pin arms over 2 s for another arm to pass or for pin_arm_d's step.
        names = {s["number"]: s["what"] for s in p["steps"]}
        for a in p["arms"]:
            if not a["name"].startswith("pin_arm"):
                continue
            for g in a["segments"]:
                r = g.get("reason", "")
                if g["kind"] == "wait" and g["t1"] - g["t0"] > 2 and ("pass" in r or "pin_arm_d" in r):
                    print("  wait %s %.1f-%.1f (%.1f s) before %s: %s" % (
                        a["name"], g["t0"], g["t1"], g["t1"] - g["t0"], names.get(g["step"], ""),
                        r.split(":")[0]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
