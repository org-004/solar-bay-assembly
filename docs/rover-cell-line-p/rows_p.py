#!/usr/bin/env python3
"""Line P's mass rows in rover_cell/mass/rows.csv (task 409).

P is line K's module station with line M's rivet station (docs/rover-cell-line-p/make_line_p.py),
so its rows are:

  * every row of line O's that is not O's module station: O's rail and nut stations, M's rivet
    station (KR 10 arms, twin battery heads, presenters, re-sized power), the cell's sensors,
    cabling and PLC, and module_arm_a with its controller, cables and camera (K's and O's row);
  * line K's rows for what P has and O does not: module_arm_b (KR 210, KR C5 dualcab, pendant,
    cables, camera) on platform b, the two one-module vacuum grippers (36 kg each) and K's pallet
    docks (two Uline H-2508 stands a pallet, published), one pallet beside each platform;
  * the skid and pedestal rows of docs/rover-cell-skids/skid.py --layout rover_cell_line_p --rows,
    sized on the rows above and on P's own plans' base wrench
    (docs/rover-cell-rivet-crosstalk/data/wrench_rover_cell_line_p{,_m8}.csv.gz).

Not P's: O's two-module gripper, O's fabricated docks (sized for O's placement), and O's and
K's skid and pedestal rows. Run it again after O's or K's rows change (idempotent).

  python3 -I docs/rover-cell-line-p/rows_p.py [--check]     (from the repository's root)
"""

import csv
import io
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
ROWS = os.path.join(REPO, "rover_cell", "mass", "rows.csv")
K, O, P = "rover_cell_line_k", "rover_cell_line_o", "rover_cell_line_p"

NOT_FROM_O = (
    ("tools", "two-module vacuum gripper"),
    ("stands and magazines", "module pallet dock"),
    ("skid", ""),
    ("pedestals", ""),
)
FROM_K = (
    ("", "module_arm_b"),
    ("tools", "module vacuum gripper"),
    ("stands and magazines", "module pallet dock"),
)


def match(r, rules):
    return any((not c or r["category"] == c) and t in r["item"] for c, t in rules)


def write(rows, fields):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow(r)
    return buf.getvalue()


def build(text):
    rd = csv.DictReader(io.StringIO(text))
    fields = rd.fieldnames
    rows = []
    for r in rd:
        names = [n for n in r["layouts"].split() if n != P]
        if not names:
            continue  # a P-only row: written again below
        sized = r["category"] in ("skid", "pedestals")  # skid.py's, below
        if (O in names and not match(r, NOT_FROM_O)) or (
            K in names and O not in names and not sized and match(r, FROM_K)
        ):
            names.append(P)
        r["layouts"] = " ".join(names)
        rows.append(r)
    out = write(rows, fields)
    # skid.py sizes P's skids and pedestals on the rows above; the file is put back as it was.
    with open(ROWS, newline="") as f:
        was = f.read()
    with open(ROWS, "w", newline="") as f:
        f.write(out)
    try:
        skid = subprocess.run(
            [
                sys.executable,
                "-I",
                os.path.join(REPO, "docs", "rover-cell-skids", "skid.py"),
                "--layout",
                P,
                "--rows",
            ],
            check=True,
            capture_output=True,
            text=True,
            cwd=REPO,
        ).stdout
    finally:
        with open(ROWS, "w", newline="") as f:
            f.write(was)
    extra = [dict(r, layouts=P) for r in csv.DictReader(io.StringIO(skid), fieldnames=fields)]
    return write(rows + extra, fields)


def main(argv):
    with open(ROWS, newline="") as f:
        text = f.read()
    new = build(text)
    if "--check" in argv:
        print("rows.csv matches" if new == text else "rows.csv lacks line P's rows")
        return 0 if new == text else 1
    with open(ROWS, "w", newline="") as f:
        f.write(new)
    print("wrote", ROWS)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
