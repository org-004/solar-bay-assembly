#!/usr/bin/env python3
"""R2 (run 166): the drive-out least distances per station from drive_out_r1's CSV with
heading, nominal / worst over across and heading, against C16's 0.050 m. Standard library only.

    bazel run --config=agent //layout:drive_out_r1 -- rover_cell_r1 0.025 1.0 0.10 > docs/rover-cell-r1/drive_out_r1_h1.csv
    python3 -I docs/rover-cell-r1/drive_table.py docs/rover-cell-r1/drive_out_r1_h1.csv

What stands on platform b (platform b, the bolt arm) is also given at the narrowest set-down,
25 mm nearer (lane.py's SET_DOWN_TOL, all on b as the checker places it); the probe itself
keeps the platforms at their nominal place.
"""

import collections
import csv
import sys

C16 = 0.050
SET_DOWN = 0.025
ON_B = ("platform b", "bolt_arm")


def main(path):
    t = collections.defaultdict(dict)
    for r in csv.DictReader(open(path)):
        t[(r["group"], r["pose"])][(float(r["across_m"]), float(r.get("heading_deg", 0.0)))] = (
            float(r["least_m"]),
            r["pair"],
        )
    print(
        "group | pose | nominal m | across only, worst m | worst m (across, heading) | "
        "worst at narrowest set-down m | margin to 0.050 m | pair"
    )
    fails = 0
    for (g, pose), v in sorted(t.items()):
        nom = v[(0.0, 0.0)][0]
        across = min(x[0] for k, x in v.items() if k[1] == 0.0)
        k, (w, pair) = min(v.items(), key=lambda kv: kv[1][0])
        narrow = w - SET_DOWN if g in ON_B else w
        fails += narrow < C16
        print(
            "%s | %s | %.4f | %.4f | %.4f (%+.3f, %+.2f) | %.4f | %+.4f%s | %s"
            % (
                g,
                pose,
                nom,
                across,
                w,
                k[0],
                k[1],
                narrow,
                narrow - C16,
                "  FAILS" if narrow < C16 else "",
                pair,
            )
        )
    print("rows below 0.050 m: %d" % fails)


if __name__ == "__main__":
    main(sys.argv[1])
