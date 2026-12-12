#!/usr/bin/env python3
"""Line N's mass rows (task 385): N is line M's equipment, so every row of
rover_cell/mass/rows.csv that counts rover_cell_line_m counts rover_cell_line_n too, and no
other. Run it again after M's rows change (idempotent).

  python3 -I docs/rover-cell-line-n/rows_n.py [--check]     (from the repository's root)
"""

import csv
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = os.path.join(os.path.dirname(os.path.dirname(HERE)), "rover_cell", "mass", "rows.csv")
M, N = "rover_cell_line_m", "rover_cell_line_n"


def build(text):
    rd = csv.DictReader(io.StringIO(text))
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=rd.fieldnames, lineterminator="\n")
    w.writeheader()
    for r in rd:
        names = [n for n in r["layouts"].split() if n != N]
        if M in names:
            names.insert(names.index(M) + 1, N)
        r["layouts"] = " ".join(names)
        w.writerow(r)
    return buf.getvalue()


def main(argv):
    with open(ROWS, newline="") as f:
        text = f.read()
    new = build(text)
    if "--check" in argv:
        print("rows.csv matches" if new == text else "rows.csv lacks line N's rows")
        return 0 if new == text else 1
    with open(ROWS, "w", newline="") as f:
        f.write(new)
    print("wrote", ROWS)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
