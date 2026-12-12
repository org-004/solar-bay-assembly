#!/usr/bin/env python3
"""R1: the lane the re-based rover cell needs under C16 (run 163). Standard library only.

    python3 -I docs/rover-cell-r1/lane.py
    python3 -I docs/rover-cell-r1/lane.py --heading   # run 166: the heading error counted

Run 166 adds the rover's heading error: the body (width W, length L) turned by h about its
centre spans W cos h + L sin h across, so each side gains (W cos h + L sin h - W) / 2 and
the lane is that span + 2 x (across error + clearance + set-down). nominal_width() stays
run 163's (no heading), so make_r1.py writes the same rover_cell_r1.json.

The checker's lane row (layout/layout_rover_rows.cc, RoverRows): platform a's long side stays
at -width_m/2; at the narrowest set-down platform b's is at width_lo_m - width_m/2; the rover
at x = 0 +/- position_error_across_m. So the least gap is width_m/2 - (width_m - width_lo_m)
- width/2 - error, and it must be at least the clearance.
"""

import json
import math
import os
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ERROR_ACROSS = 0.10  # position_error_across_m (run 088 row 17, provisional; v4's)
SET_DOWN_TOL = 0.025  # width_m - width_lo_m: v4's and every rover layout's
C16_DRIVE = 0.05  # C16: 50 mm between anything while the rover drives
C16_WORK = 0.015  # C16: 15 mm only in a working zone
DESIGN_ACROSS = 0.10  # run 166 R1: driving across error designed to (Lenain et al. 2018, +-10 cm)
DESIGN_HEADING_DEG = 1.0  # run 166 R1: driving heading error designed to (BlueBotics ANT +-1 deg)


def envelope():
    with open(os.path.join(ROOT, "interfaces", "rover_envelope.json")) as f:
        return {x["name"]: x["value"] for x in json.load(f)["fields"]}


def body_width():
    return envelope()["width"]


def body_span(heading_deg):
    """The body's extent across the lane, turned by heading_deg about its centre."""
    e, h = envelope(), math.radians(heading_deg)
    return e["width"] * math.cos(h) + e["length"] * math.sin(h)


def width_with_heading(across, heading_deg, clearance=C16_DRIVE):
    """Run 166: the nominal lane (platform b's set-down all on b, as the checker places it)."""
    return body_span(heading_deg) + 2 * (across + clearance + SET_DOWN_TOL)


def heading_table():
    e = envelope()
    print(
        "run 166: body %.3f x %.3f m turned about its centre; lane = W cos h + L sin h + "
        "2 x (across + %.3f + %.3f)" % (e["width"], e["length"], C16_DRIVE, SET_DOWN_TOL)
    )
    print(
        "across_m | heading_deg | corner gain per side m | lane m | slack in r1's 1.750 m (narrowest side) m"
    )
    for a, h in (
        (0.10, 0.0),
        (0.10, 1.0),
        (0.10, 2.0),
        (0.05, 0.5),
        (0.05, 1.0),
        (0.025, 0.5),
        (0.010, 0.25),
        (0.010, 0.5),
    ):
        gain = (body_span(h) - e["width"]) / 2
        w = width_with_heading(a, h)
        print("%.3f | %.2f | %.4f | %.4f | %+.4f" % (a, h, gain, w, (1.75 - w) / 2))
    w = width_with_heading(DESIGN_ACROSS, DESIGN_HEADING_DEG)
    print(
        "design (run 166, R1): across %.3f m, heading %.1f deg -> %.4f m, rounded up to %.3f m "
        "(+%.4f m on r1; each platform's lane edge out %.4f m)"
        % (
            DESIGN_ACROSS,
            DESIGN_HEADING_DEG,
            w,
            design_width(),
            design_width() - 1.75,
            (design_width() - 1.75) / 2,
        )
    )


def design_width():
    return math.ceil(round(width_with_heading(DESIGN_ACROSS, DESIGN_HEADING_DEG), 6) * 1000) / 1000


def least(width_m, clearance):
    """The narrowest lane (width_lo) and the nominal width for a clearance."""
    nom = body_width() + 2 * (ERROR_ACROSS + clearance + SET_DOWN_TOL)
    return nom - SET_DOWN_TOL, nom


def nominal_width():
    return round(least(None, C16_DRIVE)[1], 4)


if __name__ == "__main__":
    if "--heading" in sys.argv[1:]:
        heading_table()
        sys.exit(0)
    b = body_width()
    print("body width %.3f m (interfaces/rover_envelope.json)" % b)
    for name, c in (("run 140, 15 mm, tolerance split", C16_WORK),):
        print(
            "%s: %.3f + 2 x (%.3f + %.4f + %.3f) = %.4f m"
            % (
                name,
                b,
                ERROR_ACROSS,
                SET_DOWN_TOL / 2,
                c,
                b + 2 * (ERROR_ACROSS + SET_DOWN_TOL / 2 + c),
            )
        )
    print(
        "C16, tolerance split both sides: %.3f + 2 x (%.3f + %.4f + %.3f) = %.4f m"
        % (
            b,
            ERROR_ACROSS,
            SET_DOWN_TOL / 2,
            C16_DRIVE,
            b + 2 * (ERROR_ACROSS + SET_DOWN_TOL / 2 + C16_DRIVE),
        )
    )
    lo, nom = least(None, C16_DRIVE)
    print(
        "C16, as the checker places it (rover at the nominal centre, platform a fixed, all 25 mm "
        "on b): nominal width_m = %.3f + 2 x (%.3f + %.3f + %.3f) = %.4f m (width_lo %.4f, "
        "width_hi %.4f)" % (b, ERROR_ACROSS, C16_DRIVE, SET_DOWN_TOL, nom, lo, nom + SET_DOWN_TOL)
    )
    w = nominal_width()
    ga = w / 2 - b / 2 - ERROR_ACROSS
    gb = w / 2 - SET_DOWN_TOL - b / 2 - ERROR_ACROSS
    print(
        "check: lane row at width_m %.3f: %.4f m to platform a, %.4f m to b at the narrowest, "
        "against %.3f" % (w, ga, gb, C16_DRIVE)
    )
    print(
        "platforms' long sides at x = -%.4f (a) and +%.4f (b), +%.4f at the narrowest"
        % (w / 2, w / 2, w / 2 - SET_DOWN_TOL)
    )
