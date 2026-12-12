#!/usr/bin/env python3
"""Task 223: how much each arm's moves and legs slowed, v11 -> v12, in bay 0 of the committed plans.

    python3 -I docs/rover-cell-r1/run223/slowed.py      (from the root) > docs/rover-cell-r1/run223/slowed.txt

For each arm: the seconds of its moves and of its legs (approach and retreat) in bay 0, before
(rover_cell_v11[_m8]) and after (rover_cell_v12[_m8]), the number slowed (speed_scale < 1) and
the least scale. Standard library only.
"""

import json
import os

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))


def figures(name):
    with open(os.path.join(ROOT, "rover_cell", "plans", name + ".json")) as f:
        p = json.load(f)
    bay0 = {s["number"] for s in p["steps"] if s["bay"] == 0}
    out = {}
    for a in p["arms"]:
        r = out.setdefault(a["name"], {k: [0.0, 0, 0, 1.0] for k in ("move", "leg")})
        for s in a["segments"]:
            if s["step"] not in bay0 or s["kind"] not in ("move", "approach", "retreat"):
                continue
            k = "move" if s["kind"] == "move" else "leg"
            scale = s.get("speed_scale", 1.0)
            r[k][0] += s["t1"] - s["t0"]
            r[k][1] += 1
            r[k][2] += scale < 1.0
            r[k][3] = min(r[k][3], scale)
    return out


def main():
    for before, after in (
        ("rover_cell_v11", "rover_cell_v12"),
        ("rover_cell_v11_m8", "rover_cell_v12_m8"),
    ):
        b, a = figures(before), figures(after)
        print(
            "%s -> %s, bay 0: seconds before -> after (+delta), slowed of all, least scale"
            % (before, after)
        )
        print(
            "  %-13s %-5s %8s %8s %7s %9s %6s"
            % ("arm", "kind", "before", "after", "delta", "slowed", "least")
        )
        total = 0.0
        for arm in a:
            for k in ("move", "leg"):
                sb, sa = b[arm][k][0], a[arm][k][0]
                total += sa - sb
                print(
                    "  %-13s %-5s %8.2f %8.2f %+7.2f %4d/%-4d %6.2f"
                    % (arm, k, sb, sa, sa - sb, a[arm][k][2], a[arm][k][1], a[arm][k][3])
                )
        print("  moving seconds added in bay 0, all arms: %+.2f\n" % total)


if __name__ == "__main__":
    main()
