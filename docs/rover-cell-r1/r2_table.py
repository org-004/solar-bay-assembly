#!/usr/bin/env python3
"""R2 / R7: per arm and kind of work, the reach rows' result and worst joint margin, and the
worst clearance and approach rows, from a check_layout CSV (run 163). Standard library only.

    bazel run --config=agent //layout:check_layout -- rover_cell_r1 > docs/rover-cell-r1/check_r1.csv
    python3 -I docs/rover-cell-r1/r2_table.py docs/rover-cell-r1/check_r1.csv
"""

import collections
import csv
import re
import sys


def load(path):
    rows = [r for r in csv.reader(l for l in open(path) if not l.startswith("#"))]
    return rows[1:]


def kind_of(item):
    m = re.match(r"(?:stage \d+: )?([a-z_]+) \d", item)
    return m.group(1) if m else None


def main(path):
    rows = load(path)
    fails = [r for r in rows if r[7] == "fail"]
    print("rows %d, failed %d" % (len(rows), len(fails)))
    reach = collections.defaultdict(lambda: [0, 0, 1e9, ""])
    clear = collections.defaultdict(lambda: [1e9, ""])
    appr = collections.defaultdict(lambda: [1e9, ""])
    for r in rows:
        k = kind_of(r[1])
        if not k or not r[2]:
            continue
        key = (r[2], k)
        if r[0] == "reach" and r[5] == "deg":
            e = reach[key]
            e[0] += 1
            e[1] += r[7] == "pass"
            if float(r[4]) < e[2]:
                e[2], e[3] = float(r[4]), r[1]
        if r[0] == "clearance" and r[5] == "m" and float(r[4]) < clear[key][0]:
            clear[key] = [float(r[4]), r[1] + ": " + r[8][:70]]
        if r[0] == "approach" and r[5] == "m" and float(r[4]) < appr[key][0]:
            appr[key] = [float(r[4]), r[1] + ": " + r[8][:70]]
    print(
        "\narm | kind | points reached | worst joint margin deg (limit 5) | at | least clearance m (0.015) | least on approach/retreat m (0.015)"
    )
    for key in sorted(reach):
        n, ok, jm, at = reach[key]
        c = clear.get(key, [float("nan"), ""])
        a = appr.get(key, [float("nan"), ""])
        print(
            "%s | %s | %d/%d | %.2f | %s | %.4f | %.4f"
            % (key[0], key[1], ok, n, jm, at, c[0], a[0])
        )
    print("\ntightest rows of each check (figure - limit):")
    for chk in ("reach", "clearance", "approach", "ways", "rover", "transport", "gap"):
        best = None
        for r in rows:
            if r[0] != chk or r[5] not in ("m", "deg"):
                continue
            try:
                m = float(r[4]) - float(r[6])
            except ValueError:
                continue
            if r[0] == "transport" and r[1].startswith("stow track"):
                continue
            if best is None or m < best[0]:
                best = (m, r)
        if best:
            r = best[1]
            print(
                "  %s: %s %s against %s (%s %s): %s"
                % (chk, r[4], r[5], r[6], r[1], r[2], r[8][:110])
            )


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "docs/rover-cell-r1/check_r1.csv")
