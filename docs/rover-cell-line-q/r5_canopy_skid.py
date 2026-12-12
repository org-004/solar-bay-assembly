#!/usr/bin/env python3
"""Line Q's skids, masts, spine and wind with task 430's moved masts and C1's 1.55 t a platform
(task 475, R5).

Task 430 moved C1's masts to a (-3.23, -0.40), (-3.23, 2.85) and b (3.23, -2.85), (3.23, 2.85)
and did not rerun skid.py (task 344) nor task 423's wind check. This reruns both on line Q:

  * Skids (docs/rover-cell-skids/skid.py, its own rules and handling cases): skid.py takes every
    row of rover_cell/mass/rows.csv that is not skid or pedestal as load spread over the skid. Here
    the canopy is put where it rides in transit instead: each mast with its base frame
    ((596.9 + 150.0) / 2 kg) at the mast, and the rest of its 1,550.3 kg in the 0.65 m band along
    the platform's outer edge (task 430's stowed model), as 8 equal loads along the skid.
  * Masts (canopy.py's wind_rows, EN 1991-1-4 coefficients, 1.5 on load against 150 MPa in the
    inner 200 mm stage): canopy.py shares the mast moment equally between a platform's two masts.
    With the masts at -0.40 and 2.85 under a roof over y -4.60 .. 3.90 the uplift is shared by the
    lever rule along y instead, its resultant at the roof's middle or shifted 0.2 of its length
    either way (EN 1991-1-4 Figure 7.16 taken along the cell too, ours), the worse mast taken.
  * Overturning (canopy.py's rule, x 1.5, about the platform's outer edge): with line Q's own
    platform masses from the rows (skid, arms, items and canopy) instead of line K's racks plus
    1,000 kg of skid.
  * Spine (not sized by 423; ours): the 0.25 m box truss as a cantilever past the outer mast
    under the uplift of its half roof (4.80 m wide) less the dead weight of the roof's arms,
    fabric, rollers and spine (canopy rows / roof length), and under the dead weight alone x 1.35.
    The truss's section is ours: four 6061-T6 chords, 50 x 4 mm tube, 0.25 m apart, W = 2 A h,
    against canopy.py's 140 MPa for the aluminium arms.

  python3 -I docs/rover-cell-line-q/r5_canopy_skid.py
"""

import csv
import importlib.util
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
NAME = "rover_cell_line_q"
MASTS = {"a": [(-3.23, -0.40), (-3.23, 2.85)], "b": [(3.23, -2.85), (3.23, 2.85)]}  # task 430
MAST_KG = (596.9 + 150.0) / 2.0  # rows.csv: two masts, and their base frames, a platform
BAND = 0.65  # task 430: the stowed band along the platform's outer edge
CHORD_A = math.pi * (0.050**2 - 0.042**2) / 4.0  # ours: 50 x 4 mm 6061-T6 tube
SPINE_H = 0.25  # canopy.py: 0.25 m box truss
GUSTS = (12.0, 20.0, 30.0)  # the site's stop (411), 423's strike rule, C1's rated gust


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)
    return mod


def rows():
    out = {"a": {"all": 0.0, "canopy": 0.0}, "b": {"all": 0.0, "canopy": 0.0}}
    with open(os.path.join(REPO, "rover_cell", "mass", "rows.csv")) as fh:
        for r in csv.DictReader(fh):
            if NAME in r["layouts"].split() and r["platform"] in out:
                kg = float(r["qty"]) * float(r["unit_kg"])
                out[r["platform"]]["all"] += kg
                if r["category"] == "canopy":
                    out[r["platform"]]["canopy"] += kg
    return out


def skids(skid, masses):
    layout = json.load(open(os.path.join(REPO, "rover_cell", "layouts", NAME + ".json")))
    plain = {k: skid.best_design(layout, NAME, k) for k in "ab"}
    base_items = skid.point_items

    def with_canopy(lay, rack):
        items = base_items(lay, rack)
        for i, (x, y) in enumerate(MASTS[rack]):
            items.append(
                {"name": "mast %d" % i, "x": abs(x) - skid.CENTRE_X, "y": y, "kg": MAST_KG}
            )
        rest = masses[rack]["canopy"] - 2 * MAST_KG
        x_band = skid.W_SKID / 2.0 - BAND / 2.0
        for i in range(8):
            y = -skid.L_SKID / 2.0 + (i + 0.5) * skid.L_SKID / 8.0
            items.append({"name": "canopy band %d" % i, "x": x_band, "y": y, "kg": rest / 8.0})
        return items

    skid.point_items = with_canopy
    placed = {k: skid.best_design(layout, NAME, k) for k in "ab"}
    skid.point_items = base_items
    out = []
    for k in "ab":
        for tag, d in (("spread (skid.py)", plain[k]), ("at its places", placed[k])):
            sh, stress, case, defl = d["runner"]
            out.append(
                (
                    k,
                    tag,
                    sh["name"],
                    stress / 1e6,
                    skid.ALLOW / 1e6,
                    case,
                    defl * 1000.0,
                    skid.L_SKID / skid.DEFL * 1000.0,
                    d["total"] + d["peds"],
                )
            )
    return out


def mast_share(design, masts):
    """The larger lever-rule share of the uplift on one mast (resultant at the roof's middle, or
    shifted 0.2 of the roof's length along y either way)."""
    y0, y1 = design["y"]
    (_, ya), (_, yb) = sorted(masts, key=lambda m: m[1])
    worst = 0.0
    for shift in (-0.2, 0.0, 0.2):
        yc = (y0 + y1) / 2.0 + shift * (y1 - y0)
        share_b = (yc - ya) / (yb - ya)
        worst = max(worst, abs(share_b), abs(1.0 - share_b))
    return worst


def wind(canopy, masses):
    d = canopy.DESIGNS["C1"]
    y0, y1 = d["y"]
    out = []
    for g in GUSTS:
        for k in "ab":
            w = canopy.wind_rows(d, g, k)
            share_423 = mast_share(d, canopy.DESIGNS["C1"]["masts"][k])
            share = mast_share(d, MASTS[k])
            # canopy.py: M_mast = (uplift e + F_side h) / 2; the uplift's part by the lever rule.
            e_mast = abs(-d["x"] / 2 - canopy.ECC * d["x"] - (-canopy.SPINE_X - 0.08))
            h = d["roof_z"] + d["frame"]
            m_mast = w["uplift"] * e_mast * share + w["F_side"] * h / 2.0
            w200 = (0.20**4 - 0.184**4) / (6 * 0.20)
            sigma = m_mast / w200 / 1000.0 * 1.5
            sigma_423 = w["sigma"] * 1.5
            # overturning with line Q's platform (rows: skid, arms, items, canopy)
            weight = masses[k]["all"] * 9.81 / 1000.0
            x_cg = -(canopy.PLAT_X[0] + canopy.PLAT_X[1]) / 2
            m_res = weight * (x_cg - (-canopy.PLAT_X[1]))
            ratio = w["M_ot"] * canopy.SF_OT / m_res
            # spine: cantilever past the outer mast
            masts = sorted(m[1] for m in MASTS[k])
            cant = max(masts[0] - y0, y1 - masts[1])
            masts423 = sorted(m[1] for m in canopy.DESIGNS["C1"]["masts"][k])
            cant423 = max(masts423[0] - y0, y1 - masts423[1])
            dead = (masses[k]["canopy"] - 2 * MAST_KG - 140.0) / (y1 - y0) * 9.81 / 1000.0  # kN/m
            up = w["q"] * abs(canopy.CF_UPLIFT) * d["x"]  # kN/m
            m_up = max(0.0, up - dead) * cant**2 / 2.0 * 1.5
            m_dead = dead * cant**2 / 2.0 * 1.35
            ws = 2.0 * CHORD_A * SPINE_H
            spine = max(m_up, m_dead) / ws / 1000.0
            out.append(
                (
                    g,
                    k,
                    share_423,
                    share,
                    sigma_423,
                    sigma,
                    canopy.MAST_ALLOW,
                    ratio,
                    cant423,
                    cant,
                    spine,
                    canopy.ARM_ALLOW,
                    w["sig_arm"] * 1.5,
                )
            )
    return out


def main():
    canopy = load(os.path.join(REPO, "docs", "rover-cell-canopy", "canopy.py"), "canopy")
    skid = load(os.path.join(REPO, "docs", "rover-cell-skids", "skid.py"), "skid")
    masses = rows()
    print("| Platform | rows kg (all / canopy) |")
    print("|---|---|")
    for k in "ab":
        print("| %s | %.1f / %.1f |" % (k, masses[k]["all"], masses[k]["canopy"]))
    print()
    print(
        "| Skid | canopy load | runner | worst stress MPa (x1.5) of allowable | case | deflection mm of L/300 | skid + pedestals kg |"
    )
    print("|---|---|---|---|---|---|---|")
    for k, tag, sh, s, allow, case, defl, lim, kg in skids(skid, masses):
        print(
            "| %s | %s | %s | %.0f of %.0f | %s | %.1f of %.1f | %.1f |"
            % (k, tag, sh, s, allow, case, defl, lim, kg)
        )
    print()
    print(
        "| Gust m/s | Platform | mast's uplift share, 423 / moved | mast stress MPa x1.5, 423 / moved (allow) |"
        " overturning x1.5 / restoring | spine cantilever m, 423 / moved | spine MPa (allow) | longest arm MPa x1.5 |"
    )
    print("|---|---|---|---|---|---|---|---|")
    for g, k, sh0, sh1, s0, s1, sa, ratio, c0, c1, sp, spa, arm in wind(canopy, masses):
        print(
            "| %.0f | %s | %.2f / %.2f | %.0f / %.0f (%.0f) | %.2f | %.2f / %.2f | %.0f (%.0f) | %.0f |"
            % (g, k, sh0, sh1, s0, s1, sa, ratio, c0, c1, sp, spa, arm)
        )


if __name__ == "__main__":
    main()
