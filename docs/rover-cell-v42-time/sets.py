#!/usr/bin/env python3
"""Task 257: what each module set of a bay waits for (s from its stage's opening): module_arm_a's
own take (the end of the step before the set), the bolts of the module's two rails
(modules_while_bolting), pin_arm_c's pin magazine in stage 1 (the plan's wait "for pin_arm_c to
take its pin magazine"), and the stage's opening. The set starts at the latest of them.

    python3 -I docs/rover-cell-v42-time/sets.py <plan.json> [--bay N]
"""

import json
import re
import sys


def main(argv):
    plan = json.load(open(argv[1]))
    bay = int(argv[argv.index("--bay") + 1]) if "--bay" in argv else 0
    steps = [s for s in plan["steps"] if s.get("bay", 0) == bay]
    ev = [e for e in plan["events"] if e.get("bay", 0) == bay]
    one = {e["kind"]: e for e in ev if e["kind"] != "transfer"}
    tr = sorted([e for e in ev if e["kind"] == "transfer"], key=lambda e: e["t0"])
    opens = [one["clamp"]["t1"]] + [t["t1"] for t in tr]
    by = {s["what"]: s for s in steps}
    print(
        "# %s, bay %d: what each module set waits for (s from its stage's opening)\n"
        % (plan["layout"], bay)
    )
    print(
        "| module | stage | set starts | set ends | its take ends | bolts of its rails end "
        "(rail: s) | pin_arm_c's magazine ends | binds (margin to the next, s) |"
    )
    print("|---|---:|---:|---:|---:|---:|---:|---|")
    sets = sorted(
        [s for s in steps if re.match(r"set module \d+$", s["what"])], key=lambda s: s["start"]
    )
    for s in sets:
        m = int(s["what"].split()[-1])
        k = max(i for i, o in enumerate(opens) if o <= s["start"] + 1e-6)
        o = opens[k]
        take = by["take module %d" % m]["end"]
        bolts = {r: by["bolt rail %d" % r]["end"] for r in (m, m + 1) if "bolt rail %d" % r in by}
        mag = [
            x["end"]
            for x in steps
            if x["arm"] == "pin_arm_c"
            and x["what"] == "take a pin magazine"
            and x["end"] <= s["start"] + 1e-6
            and k == 0
            and m == 0
        ]
        # the set's own start is after its approach move: read the wait that ends it
        seg = [
            g
            for a in plan["arms"]
            if a["name"] == "module_arm_a"
            for g in a["segments"]
            if g["kind"] == "wait" and g["t1"] <= s["end"] + 1e-6 and g["t1"] >= s["start"] - 1e-6
        ]
        cands = {"take": take, "opening": o}
        for r, t in bolts.items():
            cands["bolt rail %d" % r] = t
        if mag:
            cands["pin_arm_c's magazine (and park)"] = max(mag)
        # pin_arm_c parks after its magazine: the plan's own wait names it; use the wait's end
        for g in seg:
            if "pin_arm_c" in g["reason"]:
                cands["pin_arm_c's magazine (and park)"] = g["t1"]
        order = sorted(cands.items(), key=lambda x: -x[1])
        bind, nxt = order[0], order[1]
        print(
            "| %d | %d | %.2f | %.2f | %.2f | %s | %s | %s (%.2f) |"
            % (
                m,
                k + 1,
                s["start"] - o,
                s["end"] - o,
                take - o,
                ", ".join("%d: %.2f" % (r, t - o) for r, t in sorted(bolts.items())),
                "%.2f" % (cands["pin_arm_c's magazine (and park)"] - o)
                if "pin_arm_c's magazine (and park)" in cands
                else "",
                bind[0],
                bind[1] - nxt[1],
            )
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
