#!/usr/bin/env python3
"""Line M's mass rows in rover_cell/mass/rows.csv (task 368), from line L's.

Every row of L's that M keeps gets M's name added to its layouts; the rows M drops are L's KR 20
rivet arms with their KR C5 controllers and cables, the four GAV HF guns, supply units and hose
packages, the compressor, receiver and air filters, the power enclosures and fittings (re-sized
below) and L's skid and pedestal rows. M's own rows are added: four KR 10 R1100-2 with KR C5
micro, twin battery heads (run 350's BAT2 items) with the float (run 349), the presenters and
batteries, and the power rows re-sized. Then the skid and pedestal rows of 344's rule are run on M
(docs/rover-cell-skids/skid.py --layout rover_cell_line_m --rows) and appended.

  python3 -I docs/rover-cell-line-m/rows.py          # rewrites rows.csv (idempotent)
  python3 -I docs/rover-cell-line-m/rows.py --check  # fails unless rows.csv is what it writes
"""

import csv
import importlib.util
import io
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
ROWS = os.path.join(REPO, "rover_cell", "mass", "rows.csv")
L, M, N = "rover_cell_line_l", "rover_cell_line_m", "rover_cell_line_n"
_spec = importlib.util.spec_from_file_location(
    "rows_n", os.path.join(HERE, "..", "rover-cell-line-n", "rows_n.py")
)
ROWS_N = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ROWS_N)
_spec = importlib.util.spec_from_file_location(
    "rows_o", os.path.join(HERE, "..", "rover-cell-line-o", "rows_o.py")
)
ROWS_O = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ROWS_O)  # Line O (task 387): N's rows but the docks and a pedestal.

# L's rows M does not keep: (category, start of the item's text).
DROP = [
    ("arms", "KUKA KR 20 R1810-2: rivet arms"),
    ("controllers", "KR C5 controller, rivet arms"),
    ("cabling", "arm-to-cabinet cables (motor, data), rivet arms"),
    ("tools", "rivet gun GAV HF"),
    ("feeders", "Gesipa GAV HF supply unit"),
    ("cabling", "rivet feed and hydraulic hose package"),
    ("power", "air compressor"),
    ("power", "air receiver"),
    ("power", "compressed air filters"),
    ("power", "power distribution enclosure"),
    ("power", "power distribution fittings"),
    ("tools", "XY float"),  # L's floats (task 381); M has its own in the twin mount
    ("skid", ""),
    ("pedestals", ""),
]

KUKA10 = "https://www.kuka.com/-/media/kuka-downloads/imported/6b77eecacfe542d3b736af377562ecaa/0000290003_en.pdf"
C5M = "KUKA data sheet DB KR C5 micro EN 01 0220: weight 9.8 kg; KR 10 R1100-2 takes KR C5 micro (KUKA KR AGILUS brochure)"
HUCK = "https://media.boellhoff.com/files/pdf13/huck-battery-tool-en.pdf"
SCHUNK = "https://schunk.com/us/en/p/000000000000324940"
RNA = "https://www.rnaautomation.com/wp-content/uploads/2016/04/Vibratory-Bowl-Feeders.pdf"
RIT = "https://www.rittal.com/lt-en/products/deep/1060000"
T350 = "run 350 (docs/rover-cell-rivet-feed/, option BAT2)"


def own_rows():
    """M's rows: (platform, category, item, qty, unit_kg, basis, source, url, sizing)."""
    out = []
    for p, arms in (("a", "rivet_arm_0a/1a"), ("b", "rivet_arm_0b/1b")):
        out += [
            (
                p,
                "arms",
                "KUKA KR 10 R1100-2: rivet arms (%s)" % arms,
                2,
                55.0,
                "published",
                "KUKA KR 10 R1100-2 data sheet 0000-290-003: weight approx. 55 kg",
                KUKA10,
                "one an arm; line M: two a platform (rover_cell_line_m.json); run 332",
            ),
            (
                p,
                "controllers",
                "KR C5 micro, rivet arms (%s)" % arms,
                2,
                9.8,
                "published",
                C5M,
                "https://www.kuka.com/en-de/products/robotics-systems/robot-controllers/kr-c5-micro",
                "one an arm (KR 10 R1100-2, KR AGILUS), as the nut arms (task 345)",
            ),
            (
                p,
                "cabling",
                "arm-to-cabinet cables (motor, data), rivet arms (%s)" % arms,
                2,
                8.0,
                "ours",
                "KUKA publishes no cable mass; ~10 m of motor and data cable a set (the nut arms' KR 10 row)",
                "",
                "one set an arm",
            ),
            (
                p,
                "tools",
                "Huck BV4500-118 battery rivet tool with 5 Ah battery, twin heads (%s)" % arms,
                4,
                2.5,
                "published",
                "Huck (Boellhoff) battery tool sheet: BV4500-118 2.5 kg with 5 Ah battery; " + T350,
                HUCK,
                "two an arm (tack and finish), loaded with loose rivets in the arm's wait",
            ),
            (
                p,
                "tools",
                "nose assembly 99-3305, twin heads (%s)" % arms,
                4,
                0.5,
                "ours",
                "Huck names nose 99-3305 for the 1/4 in Auto-Bulb; no mass published; " + T350,
                "",
                "one a tool",
            ),
            (
                p,
                "tools",
                "twin-tool mount (%s)" % arms,
                2,
                1.5,
                "ours",
                T350 + ": plate, clamps, the flange adapter",
                "",
                "one a head",
            ),
            (
                p,
                "tools",
                "XY float SCHUNK AGE-F-XY-063-1 in the twin mount (%s)" % arms,
                2,
                0.78,
                "published",
                "SCHUNK AGE-F-XY-063-1: +-4 mm, 0.78 kg, 47 mm; run 349's remedy for the KR 210's cross-talk",
                SCHUNK,
                "one a head, built into its mount (the head 8.28 kg at Lz 0.103 m by the layout's "
                "boxes, inside the KR 10's 9 kg curve)",
            ),
            (
                p,
                "feeders",
                "rivet presenter bowl drive RNA SRC-B 200-2 (rivet_presenter_%s)"
                % arms.replace("rivet_arm_", ""),
                2,
                11.0,
                "published",
                "RNA vibratory bowl feeders: SRC-B 200-2 drive 11.0 kg; " + T350,
                RNA,
                "one presenter an arm",
            ),
            (
                p,
                "feeders",
                "rivet presenter bowl 330 mm (%s)" % arms,
                2,
                2.6,
                "published",
                "RNA vibratory bowl feeders: 330 mm bowl for the SRC-B 200, 2.6 kg; " + T350,
                RNA,
                "one a presenter",
            ),
            (
                p,
                "feeders",
                "rivet presenter linear feeder and rail, controller, escapement and nest, bracket (%s)"
                % arms,
                2,
                17.0,
                "ours",
                T350
                + ": linear feeder 5.0, controller 2.0, escapement and nest 2.0, bracket 8.0 kg",
                "",
                "one a presenter",
            ),
            (
                p,
                "power",
                "spare 18 V 5 Ah battery, one a tool (%s)" % arms,
                4,
                0.7,
                "ours",
                T350,
                "",
                "one a tool, swapped by hand once a shift (>= 1,500 rivets a charge)",
            ),
            (
                p,
                "power",
                "battery charger, one a platform",
                1,
                0.6,
                "ours",
                T350,
                "https://cdn.shopify.com/s/files/1/0106/0555/9889/files/powerbird_pro.pdf",
                "one a platform",
            ),
            (
                p,
                "controllers",
                "rivet tool trigger interface to the robot controller (%s)" % arms,
                2,
                0.5,
                "ours",
                T350,
                "",
                "one a head",
            ),
            (
                p,
                "power",
                "power distribution enclosure, Rittal AX 1060.000 600 x 600 x 210 mm sheet steel IP66",
                1,
                22.0,
                "published",
                "Rittal AX 1060.000, net weight 22 kg",
                RIT,
                "one a platform, re-sized for line M (task 368): main switch and outgoing breakers for the "
                "platform's KR C5 controllers, PCs, two rivet presenters and a battery charger (230 V, < 2 A "
                "each); no GAV HF units and no compressor (11 kW less on b); site power, no transformer",
            ),
            (
                p,
                "power",
                "power distribution fittings: main switch, breakers, RCDs, terminals, glands",
                1,
                12.0,
                "ours",
                "about 1 kg a device for a main switch and ~10 outgoing circuits, rails and terminals (task 345)",
                "",
                "re-sized for line M (task 368): on a the two GAV HF circuits become two presenters and a "
                "charger (+1 small circuit), on b the compressor's motor circuit goes and a charger's comes: "
                "the same ~10 circuits, the AX 1060.000 above",
            ),
        ]
    return out


def drop(r):
    return any(r["category"] == c and r["item"].startswith(t) for c, t in DROP)


def write(rows, fields):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow(r)
    return buf.getvalue()


def build():
    with open(ROWS, newline="") as f:
        text = f.read()
    rd = csv.DictReader(io.StringIO(text))
    fields = rd.fieldnames
    rows = []
    for r in rd:
        names = [n for n in r["layouts"].split() if n not in (M, N)]
        if not names:
            continue  # M's own rows: written again below
        if L in names and not drop(r):
            names.append(M)
        r["layouts"] = " ".join(names)
        rows.append(r)
    for p, cat, item, qty, kg, basis, src, url, sizing in own_rows():
        rows.append(
            dict(
                layouts=M,
                platform=p,
                category=cat,
                item=item,
                qty=str(qty),
                unit_kg="%g" % kg,
                basis=basis,
                source=src,
                url=url,
                sizing=sizing,
            )
        )
    out = write(rows, fields)
    # 344's skids and pedestals for M, sized on the rows above.
    with open(ROWS, "w", newline="") as f:
        f.write(out)
    try:
        skid = subprocess.run(
            [
                sys.executable,
                "-I",
                os.path.join(REPO, "docs", "rover-cell-skids", "skid.py"),
                "--layout",
                M,
                "--rows",
            ],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
    finally:
        with open(ROWS, "w", newline="") as f:
            f.write(text)
    # Line N (task 385) is M's equipment: every M row counts N too (docs/rover-cell-line-n/rows_n.py).
    # Line P (task 409) takes O's rows but its module station: docs/rover-cell-line-p/rows_p.py.
    return ROWS_O.ROWS_P.build(ROWS_O.build(ROWS_N.build(out + skid)))


def main(argv):
    new = build()
    if "--check" in argv:
        old = open(ROWS, newline="").read()
        if old != new:
            print("rows.csv differs from what docs/rover-cell-line-m/rows.py writes")
            return 1
        print("rows.csv matches")
        return 0
    with open(ROWS, "w", newline="") as f:
        f.write(new)
    print("wrote", ROWS)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
