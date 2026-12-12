#!/usr/bin/env python3
"""Line O's mass rows (task 387). O is line N's equipment with lighter docks under its two module
pallets, so every row of rover_cell/mass/rows.csv that counts rover_cell_line_n counts
rover_cell_line_o too, except:

  * N's two docks (two Uline H-2508 stands a pallet, 4 x 113.4 kg, published): O has one
    fabricated steel dock a pallet (DOCK_KG each, derived from task 382's steel_table());
  * the skid and pedestal rows that docs/rover-cell-skids/skid.py --layout rover_cell_line_o
    --rows sizes differently on O's plans (task 387: the module arm's pedestal, 665 kg against
    N's 645).

Run it again after N's rows change (idempotent).

  python3 -I docs/rover-cell-line-o/rows_o.py [--check]     (from the repository's root)
"""

import csv
import importlib.util
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
ROWS = os.path.join(REPO, "rover_cell", "mass", "rows.csv")
_spec = importlib.util.spec_from_file_location(
    "rows_p", os.path.join(HERE, "..", "rover-cell-line-p", "rows_p.py")
)
ROWS_P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ROWS_P)  # Line P (task 409) takes rows of O's: it is built after O.
N, O = "rover_cell_line_n", "rover_cell_line_o"
NOT_O = (
    "module pallet dock (pallet 0, beside platform a): two Uline H-2508",
    "module pallet dock (pallet 1, beside platform a): two Uline H-2508",
)


def dock_kg():
    spec = importlib.util.spec_from_file_location(
        "pallets_382", os.path.join(REPO, "docs", "rover-cell-pallet-presentation", "pallets.py")
    )
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    kg, sigma, parts = m.steel_table()
    return round(kg, 1), sigma, parts


def dock_rows():
    kg, sigma, parts = dock_kg()
    members = "; ".join(
        "%d x %s %.2f m (%.2f kg/m)" % (n, what, length, kgm) for what, n, length, kgm in parts
    )
    source = (
        "task 382 steel_table() (docs/rover-cell-pallet-presentation/pallets.py): S355 "
        "RHS/SHS at 7,850 kg/m3, %s, six 150 x 150 x 5 feet 0.8 kg; long beams at %.0f MPa "
        "under the full 1.3 t pallet (1.2 m between legs)" % (members, sigma)
    )
    out = []
    for i, where in ((0, "beside platform a's -X side"), (1, "beyond platform a's -Y end")):
        out.append(
            {
                "layouts": O,
                "platform": "a",
                "category": "stands and magazines",
                "item": "module pallet dock (pallet %d, %s): fabricated steel dock, 2.45 x 1.15 m top "
                "at 0.752 m" % (i, where),
                "qty": "1",
                "unit_kg": "%.1f" % kg,
                "basis": "derived",
                "source": source,
                "url": "",
                "sizing": "one a pallet under the 36-module pallet (~1.3 t); the forklift sets the "
                "pallet on it and draws its forks out of the pallet's own pockets; stowed "
                "on deck (task 387, replacing two Uline H-2508 stands a pallet)",
            }
        )
    return out


def skid_rows(text):
    """O's skid and pedestal rows from docs/rover-cell-skids/skid.py --layout rover_cell_line_o
    --rows (its plans' base wrench in docs/rover-cell-rivet-crosstalk/data/) that differ from N's
    row of the same platform and item; N's rows hold for the rest."""
    import subprocess

    out = subprocess.run(
        [
            sys.executable,
            "-I",
            os.path.join(REPO, "docs", "rover-cell-skids", "skid.py"),
            "--layout",
            O,
            "--rows",
        ],
        capture_output=True,
        text=True,
        check=True,
        cwd=REPO,
    ).stdout
    fields = csv.DictReader(io.StringIO(text)).fieldnames
    n_rows = {
        (r["platform"], r["item"]): r
        for r in csv.DictReader(io.StringIO(text))
        if N in r["layouts"].split()
    }
    diff = []
    for r in csv.DictReader(io.StringIO(out), fieldnames=fields):
        n = n_rows.get((r["platform"], r["item"]))
        if n is None or any(n[k] != r[k] for k in fields if k != "layouts"):
            diff.append(dict(r, layouts=O))
    return diff


def build(text):
    skid = skid_rows(text)
    own = {(r["platform"], r["item"]) for r in skid}
    rd = csv.DictReader(io.StringIO(text))
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=rd.fieldnames, lineterminator="\n")
    w.writeheader()
    for r in rd:
        names = [n for n in r["layouts"].split() if n != O]
        if not names:
            continue  # an O-only row: written again below
        keep_n = N in names and not r["item"].startswith(NOT_O)
        if keep_n and (r["platform"], r["item"]) in own:
            keep_n = False
        if keep_n:
            names.insert(names.index(N) + 1, O)
        r["layouts"] = " ".join(names)
        w.writerow(r)
    for r in dock_rows() + skid:
        w.writerow(r)
    return buf.getvalue()


def main(argv):
    with open(ROWS, newline="") as f:
        text = f.read()
    new = ROWS_P.build(build(text))
    if "--check" in argv:
        print("rows.csv matches" if new == text else "rows.csv lacks line O's rows")
        return 0 if new == text else 1
    with open(ROWS, "w", newline="") as f:
        f.write(new)
    print("wrote", ROWS)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
