#!/usr/bin/env python3
"""Writes line Q (task 430) as a layout: rover_cell/layouts/<name>.json, a bay of 9. Its twin of
8 is made by rover_cell/bay_count/make_m8.py.

Q is line P (task 409, v58: docs/rover-cell-line-p/make_line_p.py) with task 423's shade canopy
C1 (docs/rover-cell-canopy/, canopy.py) on its platforms as the layout's "canopy"
(layout/layout_parts.h, Canopy): deployed, the roof, the side and +Y skirts and the masts are
obstacles to every arm at C16's 50 mm, so the arms are planned under the roof; stowed, the masts'
nests and the band along each platform's outer edge travel on the platform and count in the
transport rows. Nothing else of P changes.

Resized to P: P's module station is K's, and P's arms sweep the same plan as K's (sweep.py on
P's committed plans: every arm's x and y extremes within 0.03 m of K's), so C1's footprint, hems,
roof height and mast places stand, but the masts move 0.02 m in (x +-3.23, not 3.25) so that
their 250 mm nests stay inside the platform's 2.438 m width (at 3.25 they stood 16.5 mm out).

  python3 -I docs/rover-cell-line-q/make_line_q.py [--name NAME] [--roof Z]   (from the root)
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "docs", "rover-cell-canopy"))
import canopy  # noqa: E402  (423's design and its mass rows)

DECK = canopy.DECK_Z                     # 0.370
PLAT_OUT = canopy.PLAT_X[1]              # 3.3585, a platform's outer edge
MAST_X = 3.23                            # ours: C1's 3.25 moved in to keep the nest on the platform
# Each platform's masts (x sign by platform, y): C1's places do not hold on P (below).
MASTS = {"a": [-0.40, 2.85], "b": [-2.85, 2.85]}
BAND_IN = 0.005                          # ours: the band 5 mm inside the platform's outer edge
MAST_BOX = 0.25                          # ours (423): the lower stage's 250 mm box, full height
SKIRT_T = 0.02                           # ours: a skirt in its zip guides, with its hem bar
PASSAGE_HALF = canopy.PASSAGE_HALF       # 1.34: the bay passage in the +Y skirt
SPLIT_X = 0.15                           # a's half reaches 0.15 m past the lane's middle (423's flap)


def r4(v):
    return round(v, 4)


def box(name, lo, hi):
    return {"name": name, "size": [r4(h - l) for l, h in zip(lo, hi)],
            "pos": [r4((l + h) / 2) for l, h in zip(lo, hi)]}


def canopy_part(rack, design, roof_z):
    s = -1.0 if rack == "a" else 1.0
    X, (y0, y1) = design["x"], design["y"]
    top = roof_z + design["frame"]
    inner, outer = (-X, SPLIT_X) if rack == "a" else (SPLIT_X, X)
    dep = [box("roof", (inner, y0, roof_z), (outer, y1, top))]
    side = s * X
    dep.append(box("skirt_side", (min(side, side - s * SKIRT_T), y0, design["hem"]["-x"]),
                   (max(side, side - s * SKIRT_T), y1, roof_z)))
    hem_y = design["hem"]["+y"]
    if hem_y < roof_z:  # the +Y end skirt, open over the bay passage
        lo_x, hi_x = (-X, -PASSAGE_HALF) if rack == "a" else (PASSAGE_HALF, X)
        dep.append(box("skirt_end", (lo_x, y1 - SKIRT_T, hem_y), (hi_x, y1, roof_z)))
    masts = [(s * MAST_X, y) for y in MASTS[rack]]
    h = MAST_BOX / 2
    for i, (mx, my) in enumerate(masts):
        dep.append(box("mast_%d" % i, (mx - h, my - h, DECK), (mx + h, my + h, roof_z)))
    nest = canopy.STOW["mast nest (2 or 3 stages, 250 mm outer box)"]
    band_top = max(canopy.STOW.values())
    stow = [box("nest_%d" % i, (mx - h, my - h, DECK), (mx + h, my + h, nest))
            for i, (mx, my) in enumerate(masts)]
    b0, b1 = sorted((s * (PLAT_OUT - 0.65), s * (PLAT_OUT - BAND_IN)))
    stow.append(box("band", (b0, -canopy.PLAT_Y + BAND_IN, nest), (b1, canopy.PLAT_Y - BAND_IN, band_top)))
    rows, kg, _, _ = canopy.mass_rows(dict(design, roof_z=roof_z))
    return {"name": "canopy_" + rack, "rack": rack, "mass_kg": round(kg, 1),
            "deployed": dep, "stowed": stow,
            "basis": "ours (task 423's design C1; per-row bases in rover_cell/mass/rows.csv)",
            "source": "docs/rover-cell-canopy/canopy.py mass_rows: " +
                      "; ".join("%s %.1f kg" % (n, m) for n, m in rows)}


def make(name, roof_z):
    src = json.load(open(os.path.join(ROOT, "rover_cell/layouts/rover_cell_line_p.json")))
    L = dict(src)
    L["name"] = name
    L["title"] = ("Line Q (task 430): line P under task 423's shade canopy C1, its roof underside "
                  "%.2f m, the arms planned under it" % roof_z)
    L["summary"] = ("Line P (task 409, v58) with task 423's skirted shade canopy C1 on its platforms: "
                    "half a roof (underside %.2f m, 0.20 m deep, 9.6 x 8.5 m over both stations), a "
                    "side skirt (hem 2.75 m), a +Y end skirt (hem 2.40 m, open over the bay passage) "
                    "and two telescoping masts a platform, %.1f kg a platform, stowed in a band along "
                    "each platform's outer edge whose top is 2.850 m. Deployed, the canopy is an "
                    "obstacle to every arm at C16's 50 mm, so the planner keeps every arm, tool and "
                    "held module under the roof. The cell is set down with its bay-exit end (-Y) "
                    "toward the pole (task 423's site rule). " % (
                        roof_z, canopy_part("a", canopy.DESIGNS["C1"], roof_z)["mass_kg"]) +
                    src["summary"])
    design = canopy.DESIGNS["C1"]
    L["canopy"] = {
        "design": "C1 of task 423 (docs/rover-cell-canopy/), roof underside %.2f m, masts at x "
                  "+-%.2f (C1's 3.25 moved in to stay on the platform); made by "
                  "docs/rover-cell-line-q/make_line_q.py" % (roof_z, MAST_X),
        "basis": "ours: task 423's design; deployed boxes: roof 0.20 m deep over x +-%.2f, y %.2f .. "
                 "%.2f; side skirts at x +-%.2f down to %.2f m; +Y skirt down to %.2f m but over |x| "
                 "<= %.2f; masts 0.25 m boxes from the deck to the roof; the arms' ceiling at the "
                 "roof's underside over the whole cell (task 423's monitored workspace limit); "
                 "stowed: nests to 2.55 m and the band to 2.85 m" % (design["x"], design["y"][0], design["y"][1], design["x"],
                                         design["hem"]["-x"], design["hem"]["+y"], PASSAGE_HALF),
        "ceiling_m": roof_z,
        "parts": [canopy_part("a", design, roof_z), canopy_part("b", design, roof_z)],
    }
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="rover_cell_line_q")
    ap.add_argument("--roof", type=float, default=canopy.DESIGNS["C1"]["roof_z"])
    a = ap.parse_args()
    L = make(a.name, a.roof)
    path = os.path.join(ROOT, "rover_cell/layouts/%s.json" % a.name)
    with open(path, "w") as f:
        json.dump(L, f, indent=2)
        f.write("\n")
    print("wrote", path)


if __name__ == "__main__":
    main()
