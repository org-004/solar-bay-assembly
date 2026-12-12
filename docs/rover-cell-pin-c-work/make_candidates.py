#!/usr/bin/env python3
"""Candidate layouts for task 244: v41 (rover_cell_v13) with pin_arm_c given locate and pin
work, layout data only (the `points` of the hole rows, and borrowed_last off), each with its
8-module twin made by rover_cell/bay_count/make_m8.py. Writes into this directory:

    python3 -I docs/rover-cell-pin-c-work/make_candidates.py     (from the repository's root)

Why borrowed_last is off: pin_arm_c has no pose at any module's hole 0 (run 242, R5), so every
locate-pin it does is lent (the owner is the arm that locates hole 0). With borrowed_last a lent
pin goes after the owner's swages in the step list and the owner swages before it is in
(run 212's flaw, docs/rover-cell-holes/). Off, each module's steps are listed in the hole order
(h0, h2, h3, h1, then the swages) whichever arm works them, so every swage waits for the
module's last pin. On v41 itself the switch changes no arm's sequence (every lent step of v41 is
a swage of the module set after the arm's own); `v13_nb` plans it to show that.
"""

import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "rover_cell", "bay_count"))
import make_m8  # noqa: E402

P, F = make_m8.parse_points, make_m8.format_points
ARMS = ("pin_arm_a", "pin_arm_b", "pin_arm_c")

# name -> (what, {kind: set of holes moved to pin_arm_c}); locate and pin always together.
H3 = {7, 11, 19, 23, 27, 31, 35}  # hole 3 of every module pin_arm_c reaches
H1 = {5, 17, 25, 33}  # hole 1 of slots 1 and 3
CANDIDATES = {
    "v13_nb": ("v41 with borrowed_last off, no work moved (the control)", set(), set()),
    "v13_c3": (
        "pin_arm_c locates, pins and swages hole 3 of every module but 0 and 3 (holes 7, 11, 19, 23, 27, 31, 35)",
        H3,
        H3,
    ),
    "v13_c31": (
        "as c3, and pin_arm_c also locates, pins and swages hole 1 of slots 1 and 3 (holes 5, 17, 25, 33)",
        H3 | H1,
        H3 | H1,
    ),
    "v13_d1": (
        "pin_arm_c locates and pins the holes it already swages at the last module of "
        "each stage's pin chain: 1/3, 4/3, 8/1 and 8/3 (holes 7, 19, 33, 35)",
        {7, 19, 33, 35},
        set(),
    ),
    "v13_d2": (
        "pin_arm_c locates, pins and swages hole 3 of modules 2, 4, 5 and 8 (holes 11, 19, 23, 35)",
        {11, 19, 23, 35},
        {11, 23},
    ),
    "v13_e2": (
        "pin_arm_c locates and pins every stage-3 hole it swages but 7/3: 6/1, 6/3, 8/1, "
        "8/3 (holes 25, 27, 33, 35); stages 1 and 2 as v41",
        {25, 27, 33, 35},
        set(),
    ),
    "v13_f": (
        "pin_arm_c locates and pins 4/3, 8/1 and 8/3 (holes 19, 33, 35), which it already "
        "swages: d1's stage-3 split, and 4/3 so that the 8-module twin keeps a locate row",
        {19, 33, 35},
        set(),
    ),
    "v13_g": (
        "as f, and pin_arm_c locates, pins and swages holes 1 and 3 of slot 0 (0/1, 0/3, "
        "3/1, 3/3: holes 1, 3, 13, 15), off pin_arm_a's exclusive work",
        {1, 3, 13, 15, 19, 33, 35},
        {1, 3, 13, 15},
    ),
    "v13_g2": (
        "as f, and pin_arm_c locates and pins holes 1 and 3 of slot 0 (holes 1, 3, 13, 15); "
        "pin_arm_a keeps their swages",
        {1, 3, 13, 15, 19, 33, 35},
        set(),
    ),
    "v13_g3": (
        "as f, and pin_arm_c locates and pins 0/1 and 0/3 (holes 1, 3); pin_arm_a keeps their swages",
        {1, 3, 19, 33, 35},
        set(),
    ),
}

# R6's probes (no twin; checked with check_layout, never planned): pin_arm_a's exclusive holes
# (all of slot 0, hole 0 of slot 1) given to pin_arm_c, then only holes 1 and 3, then 0 and 2.
X = {0, 1, 2, 3, 4, 12, 13, 14, 15, 16, 24}
PROBES = {
    "v13_probe_r6": ("R6 probe: pin_arm_c given pin_arm_a's exclusive holes", X),
    "v13_probe_r6b": ("R6 probe: pin_arm_c given holes 1 and 3 of slot 0", {1, 3, 13, 15}),
    "v13_probe_r6c": (
        "R6 probe: pin_arm_c given holes 0 and 2 of slot 0 and hole 0 of slot 1",
        {0, 2, 4, 12, 14, 16, 24},
    ),
}


def candidate(base, name, what, lp, sw):
    L = copy.deepcopy(base)
    L["name"] = "rover_cell_" + name
    L["title"] = "%s, task 244: %s" % (base["name"], what)
    L["summary"] = (
        "%s unchanged but for which pin arm works which holes (task 244, "
        "docs/rover-cell-pin-c-work/): %s; borrowed_last off so that every swage "
        "waits for its module's last pin. %s's summary: %s"
        % (base["name"], what, base["name"], base["summary"])
    )
    L["borrowed_last"] = False
    for kind, moved in (("locate", lp), ("pin", lp), ("swage", sw)):
        rows = {w["arm"]: w for w in L["work"] if w["kind"] == kind and w["arm"] in ARMS}
        for arm, w in rows.items():
            pts = set(P(w["points"]))
            pts = pts | moved if arm == "pin_arm_c" else pts - moved
            w["points"] = F(pts)
        if "pin_arm_c" not in rows and moved:
            src = rows["pin_arm_a"]
            row = dict(
                src,
                arm="pin_arm_c",
                points=F(moved),
                note=src["note"] + " Task 244: pin_arm_c's holes.",
            )
            L["work"].insert(L["work"].index(src) + 1 + (kind == "locate"), row)
    # Every hole once per kind.
    for kind in ("locate", "pin", "swage"):
        got = sorted(p for w in L["work"] if w["kind"] == kind for p in P(w["points"]))
        assert got == list(range(36)), (name, kind, got)
    return L


def main():
    base = json.load(open(os.path.join(ROOT, "rover_cell", "layouts", "rover_cell_v13.json")))
    for name, (what, lp, sw) in list(CANDIDATES.items()) + [
        (n, (w, x, x)) for n, (w, x) in PROBES.items()
    ]:
        L = candidate(base, name, what, lp, sw)
        L8 = make_m8.make_m8(L) if name in CANDIDATES else None
        for x in (L, L8) if L8 else (L,):
            with open(os.path.join(HERE, x["name"] + ".json"), "w") as f:
                json.dump(x, f, indent=2, ensure_ascii=False)
                f.write("\n")
        if L8 is None:
            continue
        print(name, "order m8:", L8["order"]["modules"])
        for w in L["work"]:
            if w["kind"] in ("locate", "swage") and w["arm"] in ARMS:
                print("   %-7s %-10s %s" % (w["kind"], w["arm"], w["points"]))


if __name__ == "__main__":
    main()
