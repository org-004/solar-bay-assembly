#!/usr/bin/env python3
"""Line O (task 387, R4): the KR 210's worst physics torque ratio per joint (the committed records
rover_cell/physics/rover_cell_line_o{,_m8}.json), and C16's gap from each pallet's deck and its
forklift strip (3.0 m behind the stack, ours) to each keep-out (platforms a and b, the lanes),
by task 382's geometry (docs/rover-cell-pallet-presentation/pallets.py) on O's committed layout.

  python3 -I docs/rover-cell-line-o/margins.py          (from the repository's root)
"""

import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
_spec = importlib.util.spec_from_file_location(
    "pallets_382", os.path.join(REPO, "docs", "rover-cell-pallet-presentation", "pallets.py")
)
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)
_spec = importlib.util.spec_from_file_location(
    "record_385", os.path.join(REPO, "docs", "rover-cell-line-n", "record.py")
)
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)
NAMES = ("rover_cell_line_o", "rover_cell_line_o_m8")


def joints(name):
    with open(os.path.join(REPO, "rover_cell", "physics", name + ".json")) as f:
        rec = json.load(f)
    worst, seen = [(0.0, 0, "")] * 6, set()
    for s in R.steps(rec):
        key = (s["number"], s.get("arm", ""), s.get("what", ""))
        if s.get("arm") != "module_arm" or key in seen:
            continue
        seen.add(key)
        for j, v in enumerate(s["torque_ratio"][:6]):
            if v > worst[j][0]:
                worst[j] = (v, s["number"], s.get("what", ""))
    return worst


def main():
    print("## The KR 210's worst physics ratio per joint (bay 0)\n")
    print("| joint | " + " | ".join(NAMES) + " |")
    print("|---|---|---|")
    w = [joints(n) for n in NAMES]
    for j in range(6):
        print("| j%d | %s |" % (j + 1, " | ".join("%.4f (step %d, %s)" % x[j] for x in w)))
    with open(os.path.join(REPO, "rover_cell", "layouts", NAMES[0] + ".json")) as f:
        lay = json.load(f)
    print("\n## C16 gaps of each pallet (m, against 0.050)\n")
    print("| pallet | what | " + " | ".join(P.KEEP_OUT) + " | the other deck |")
    print("|---|---|" + "---|" * (len(P.KEEP_OUT) + 1))
    pal = lay["pallets"]
    for i, p in enumerate(pal):
        other = P.deck(pal[1 - i])
        for what, poly in (("deck", P.deck(p)), ("fork strip", P.behind(p))):
            gaps = [P.gap(poly, k) for k in P.KEEP_OUT.values()]
            print(
                "| %d (%g, %g, yaw %g) | %s | %s | %.3f |"
                % (
                    i,
                    p["pos"][0],
                    p["pos"][1],
                    p["yaw_deg"],
                    what,
                    " | ".join("%.3f" % g for g in gaps),
                    P.gap(poly, other),
                )
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
