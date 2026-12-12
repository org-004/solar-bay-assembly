#!/usr/bin/env python3
"""Task 247: three probe layouts from v41 (`rover_cell_v13`) and its twin, never planned, only
checked: in `rover_cell_v13_reach_<x>` pin arm <x> is given every hole of the bay (locate, pin
and swage), from its present base and track, and the other pin arms none. `check_layout` then
judges every hole for that arm, and LAYOUT_CHECK_PROBE=<arm> prints its poses.

    python3 -I docs/rover-cell-pin-reach/make_probes.py   # writes /tmp/lay/rover_cell_v13_reach_{a,b,c}.json

Only the 9-module layout is probed: the 8-module twin puts modules 0-7 on the same slots at the
same tube offsets, and reach is kept by slot (234's pose map).
"""

import copy
import json
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
ARMS = ("pin_arm_a", "pin_arm_b", "pin_arm_c")
OUT = os.environ.get("PROBE_DIR", "/tmp/lay")


def probe(base, arm):
    L = copy.deepcopy(base)
    n = (
        max(
            int(x)
            for w in base["work"]
            if w["kind"] == "locate" and w["arm"] in ARMS
            for part in w["points"].split(",")
            for x in part.split("-")
        )
        + 1
    )
    L["name"] = "%s_reach_%s" % (base["name"], arm[-1])
    L["title"] = "%s, task 247 probe: %s given every hole (never planned)" % (base["name"], arm)
    work = []
    for w in L["work"]:
        if w["kind"] in ("locate", "pin", "swage") and w["arm"] in ARMS:
            if any(x["kind"] == w["kind"] and x["arm"] == arm for x in work):
                continue
            w = dict(w, arm=arm, points="0-%d" % (n - 1))
            if arm == "pin_arm_c" and w["kind"] != "swage":
                w["note"] = w.get("note", "") + " Task 247 probe."
        work.append(w)
    L["work"] = work
    return L


def main():
    os.makedirs(OUT, exist_ok=True)
    for name in ("rover_cell_v13",):
        base = json.load(open(os.path.join(ROOT, "rover_cell", "layouts", name + ".json")))
        for arm in ARMS:
            L = probe(base, arm)
            with open(os.path.join(OUT, L["name"] + ".json"), "w") as f:
                json.dump(L, f, indent=2, ensure_ascii=False)
                f.write("\n")
            print(
                L["name"],
                [
                    (w["kind"], w["arm"], w["points"])
                    for w in L["work"]
                    if w["arm"] in ARMS and w["kind"] in ("locate", "pin", "swage")
                ],
            )


if __name__ == "__main__":
    main()
