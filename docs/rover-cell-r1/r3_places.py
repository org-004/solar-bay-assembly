#!/usr/bin/env python3
"""R3 (run 166): the working rows (reach, clearance, approach) with the rover stopped at each
corner of its still error, across and heading, by check_layout's ROVER_PLACE (the rover and
the tube it holds moved and turned about the body's centre; the arms find the moved holes).
Prints, per place and kind of work, the least clearance and approach distance (against
0.015 m) and the least joint margin (against 5 deg), and the failed rows.

    python3 -I docs/rover-cell-r1/r3_places.py [layout] > docs/rover-cell-r1/r3_places_<layout>.out

Places: nominal; uncorrected still error (across +-0.10 m, heading +-1.0 deg, R1's design);
after the masts take the heading and across out (the tube within +-0.010 m, +-0.25 deg:
SICK LiDAR-LOC's typical accuracy). Each place takes about 20-40 s.
"""

import collections
import csv
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
PLACES = (
    [("nominal", 0.0, 0.0)]
    + [("uncorrected", a, h) for a in (0.10, 0.0, -0.10) for h in (1.0, -1.0)]
    + [("after masts", a, h) for a in (0.010, -0.010) for h in (0.25, -0.25)]
)


def kind_of(item):
    m = re.match(r"(?:stage \d+: )?([a-z_]+) \d", item)
    return m.group(1) if m else None


def run(layout, dx, yaw):
    env = dict(os.environ, ROVER_PLACE="%g,0,%g" % (dx, yaw))
    out = subprocess.run(
        [
            "bazel",
            "run",
            "--config=agent",
            "//layout:check_layout",
            "--",
            layout,
            "--checks",
            "reach,clearance,approach",
        ],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
    ).stdout
    return [r for r in csv.reader(l for l in out.splitlines() if not l.startswith("#"))][1:]


def main(layout):
    print(
        "place | across m | heading deg | kind | least clearance m | least approach m | "
        "least joint margin deg | failed rows"
    )
    for name, dx, yaw in PLACES:
        rows = run(layout, dx, yaw)
        if not rows:
            raise SystemExit("check_layout gave no rows at %g, %g" % (dx, yaw))
        by = collections.defaultdict(lambda: [1e9, 1e9, 1e9, 0])
        fails = []
        for r in rows:
            k = kind_of(r[1])
            if not k:
                continue
            e = by[k]
            v = float(r[4])
            if r[0] == "clearance" and r[5] == "m":
                e[0] = min(e[0], v)
            elif r[0] == "approach" and r[5] == "m":
                e[1] = min(e[1], v)
            elif r[0] == "reach" and r[5] == "deg":
                e[2] = min(e[2], v)
            if r[7] == "fail":
                e[3] += 1
                fails.append("%s %s: %s %s (%s)" % (r[0], r[1], r[4], r[5], r[8][:80]))
        for k in sorted(by):
            c, a, j, n = by[k]
            print(
                "%s | %+.3f | %+.2f | %s | %.4f | %.4f | %.2f | %d" % (name, dx, yaw, k, c, a, j, n)
            )
        for f in fails:
            print("  fail at %+.3f, %+.2f: %s" % (dx, yaw, f))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "rover_cell_r1")
