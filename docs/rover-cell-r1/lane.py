#!/usr/bin/env python3
"""R1: the lane the re-based rover cell needs under C16 (run 163). Standard library only.

    python3 -I docs/rover-cell-r1/lane.py

The checker's lane row (layout/layout_rover_rows.cc, RoverRows): platform a's long side stays
at -width_m/2; at the narrowest set-down platform b's is at width_lo_m - width_m/2; the rover
at x = 0 +/- position_error_across_m. So the least gap is width_m/2 - (width_m - width_lo_m)
- width/2 - error, and it must be at least the clearance.
"""
import json
import os

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ERROR_ACROSS = 0.10      # position_error_across_m (run 088 row 17, provisional; v4's)
SET_DOWN_TOL = 0.025     # width_m - width_lo_m: v4's and every rover layout's
C16_DRIVE = 0.05         # C16: 50 mm between anything while the rover drives
C16_WORK = 0.015         # C16: 15 mm only in a working zone


def body_width():
    with open(os.path.join(ROOT, "interfaces", "rover_envelope.json")) as f:
        return {x["name"]: x["value"] for x in json.load(f)["fields"]}["width"]


def least(width_m, clearance):
    """The narrowest lane (width_lo) and the nominal width for a clearance."""
    nom = body_width() + 2 * (ERROR_ACROSS + clearance + SET_DOWN_TOL)
    return nom - SET_DOWN_TOL, nom


def nominal_width():
    return round(least(None, C16_DRIVE)[1], 4)


if __name__ == "__main__":
    b = body_width()
    print("body width %.3f m (interfaces/rover_envelope.json)" % b)
    for name, c in (("run 140, 15 mm, tolerance split", C16_WORK),):
        print("%s: %.3f + 2 x (%.3f + %.4f + %.3f) = %.4f m" %
              (name, b, ERROR_ACROSS, SET_DOWN_TOL / 2, c, b + 2 * (ERROR_ACROSS + SET_DOWN_TOL / 2 + c)))
    print("C16, tolerance split both sides: %.3f + 2 x (%.3f + %.4f + %.3f) = %.4f m" %
          (b, ERROR_ACROSS, SET_DOWN_TOL / 2, C16_DRIVE, b + 2 * (ERROR_ACROSS + SET_DOWN_TOL / 2 + C16_DRIVE)))
    lo, nom = least(None, C16_DRIVE)
    print("C16, as the checker places it (rover at the nominal centre, platform a fixed, all 25 mm "
          "on b): nominal width_m = %.3f + 2 x (%.3f + %.3f + %.3f) = %.4f m (width_lo %.4f, "
          "width_hi %.4f)" % (b, ERROR_ACROSS, C16_DRIVE, SET_DOWN_TOL, nom, lo, nom + SET_DOWN_TOL))
    w = nominal_width()
    ga = w / 2 - b / 2 - ERROR_ACROSS
    gb = w / 2 - SET_DOWN_TOL - b / 2 - ERROR_ACROSS
    print("check: lane row at width_m %.3f: %.4f m to platform a, %.4f m to b at the narrowest, "
          "against %.3f" % (w, ga, gb, C16_DRIVE))
    print("platforms' long sides at x = -%.4f (a) and +%.4f (b), +%.4f at the narrowest" % (w / 2, w / 2, w / 2 - SET_DOWN_TOL))
