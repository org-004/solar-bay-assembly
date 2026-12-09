#!/usr/bin/env python3
"""Steel skids of the rover cell: the base stiffness the arms need, and the lightest skid (325, 344).

Run 325 sized the skid of each platform with a rule of ours: an arm's cross members tilt its base
at most 0.1 mrad under KUKA's emergency-stop tilting moment (and run 321's pedestal another
0.1 mrad). Run 344 replaces that rule by what the line needs (R1) and sizes the lightest skid and
pedestals for a layout's arms on it (R2):

  * R1: for each arm class, the tilt at its base that CHANGES during a stop (the dynamic part of
    its moment in normal operation, KUKA's published "normal" values less the static moment at
    that pose, which the calibration and the cell's sensing take out), through the pad, the skid's
    members and the pedestal in series, against the tightest tolerance the arm serves at its
    reach. Result: the steel's allowable tilt under KUKA's M(k max), per arm class.
  * R2: per skid, the runner offsets (anywhere the Landoll kicker rollers take them), each arm's
    pedestal and cross members (the lightest pair at R1's allowable and strong enough), the
    runners (the winch-off and roller cases), grating supports, the walkway grating and fittings.

  python3 -I docs/rover-cell-skids/skid.py                       # K, everything, markdown
  python3 -I docs/rover-cell-skids/skid.py --check docs/rover-cell-skids/README.md
  python3 -I docs/rover-cell-skids/skid.py --rule325             # 325's rule on the layout
  python3 -I docs/rover-cell-skids/skid.py --rows                # rows for rover_cell/mass/rows.csv
  python3 -I docs/rover-cell-skids/skid.py --pad 50              # the pad's modulus, MN/m3

Basis of each figure: published (a maker's or code's figure, with its source), derived
(computed here from published inputs by a stated rule), ours (an estimate with its reasoning).
"""
import argparse
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
LAYOUT_NAME = "rover_cell_line_k"
ROWS = os.path.join(REPO, "rover_cell", "mass", "rows.csv")

G = 9.81
E = 200e9            # steel, Pa
FY = 345e6           # ASTM A992 W shapes (AISC), Pa
ALLOW = 0.6 * FY     # runner allowable bending stress, ASD-style (325, ours: 0.6 Fy)
DYN = 1.5            # factor on the handling cases (325, ours: bumps at the tilt deck's tail, rollers)
GAMMA = 1.5          # factor on M(k max) for a mount's strength (321's pedestal rule, ours)
DEFL = 300           # L/300 under the unfactored load (325: skid specifications cite L/300)

# The skid (325): the 20 ft footprint, two W14 runners so the deck stays at 0.37 m (the arms'
# heights stand). Landoll 400 kicker rollers 15 in wide, spanning 53-83 in on a 102 in trailer
# (published): a runner's centre may stand 0.77-0.95 m from the skid's centre line (325).
L_SKID, W_SKID = 6.058, 2.438
RUNNER_RANGE = (0.77, 0.95)
HALF_LANE = 1.841 / 2.0    # lines J and K: the lane 1.841 m
CENTRE_X = HALF_LANE + W_SKID / 2.0
MAX_DEPTH = 14.0 * 0.0254  # m: W14 members at most, the grating's top at ~0.37 m
GRATING_SPAN = 1.2         # m, the most between grating supports (325, ours)
STEEL_GRATING = ("steel 19-W-4 1 x 3/16 in", 7.3 * 4.8824)   # 35.6 kg/m2 (Russel Metals, 325)
# Aluminium 19-4 swaged, 1-1/4 x 3/16 in bars: 3.20 lb/ft2 (Metals Depot 19AS4, published);
# derived check: 10.1 bars a foot x 0.234 in2 x 12 in x 0.0975 lb/in3 = 2.77 lb/ft2 + cross bars.
# At a 1.2 m span under 100 psf (4.79 kPa): one bar (1-3/16 in pitch, 6063-T6, E 69 GPa)
# deflects 4.5 mm (NAAMM's 1/4 in = 6.4 mm limit) at 33 MPa (allowable ~104): derived, below.
ALU_GRATING = ("aluminium 19-4 swaged 1-1/4 x 3/16 in", 3.20 * 4.8824)
GRATING = ALU_GRATING
K_PAD = 100e6  # N/m3, subgrade modulus of a compacted gravel pad (325, ours; 50-200 plausible)

# AISC Shapes Database v16.0: name, lb/ft, d in, Ix in4, Sx in3, bf in.
W = [
    ("W6x9", 9, 5.90, 16.4, 5.56, 3.94), ("W6x12", 12, 6.03, 22.1, 7.31, 4.00),
    ("W6x15", 15, 5.99, 29.1, 9.72, 5.99), ("W8x10", 10, 7.89, 30.8, 7.81, 3.94),
    ("W8x13", 13, 7.99, 39.6, 9.91, 4.00), ("W8x15", 15, 8.11, 48.0, 11.8, 4.01),
    ("W8x18", 18, 8.14, 61.9, 15.2, 5.25), ("W8x21", 21, 8.28, 75.3, 18.2, 5.27),
    ("W8x24", 24, 7.93, 82.7, 20.9, 6.50), ("W8x31", 31, 8.00, 110.0, 27.5, 8.00),
    ("W10x12", 12, 9.87, 53.8, 10.9, 3.96), ("W10x15", 15, 9.99, 68.9, 13.8, 4.00),
    ("W10x19", 19, 10.2, 96.3, 18.8, 4.02), ("W10x22", 22, 10.2, 118.0, 23.2, 5.75),
    ("W10x26", 26, 10.3, 144.0, 27.9, 5.77), ("W10x33", 33, 9.73, 171.0, 35.0, 7.96),
    ("W10x39", 39, 9.92, 209.0, 42.1, 7.99), ("W12x14", 14, 11.9, 88.6, 14.9, 3.97),
    ("W12x19", 19, 12.2, 130.0, 21.3, 4.01), ("W12x22", 22, 12.3, 156.0, 25.4, 4.03),
    ("W12x26", 26, 12.2, 204.0, 33.4, 6.49), ("W12x35", 35, 12.5, 285.0, 45.6, 6.56),
    ("W12x40", 40, 11.9, 307.0, 51.5, 8.01), ("W12x50", 50, 12.2, 391.0, 64.2, 8.08),
    ("W14x22", 22, 13.7, 199.0, 29.0, 5.00), ("W14x26", 26, 13.9, 245.0, 35.3, 5.03),
    ("W14x30", 30, 13.8, 291.0, 42.0, 6.73), ("W14x34", 34, 14.0, 340.0, 48.6, 6.75),
    ("W14x38", 38, 14.1, 385.0, 54.6, 6.77), ("W14x48", 48, 13.8, 484.0, 70.2, 8.03),
    ("W14x53", 53, 13.9, 541.0, 77.8, 8.06), ("W14x61", 61, 13.9, 640.0, 92.1, 10.0),
    ("W14x68", 68, 14.0, 722.0, 103.0, 10.0),
]


def shape(name):
    for n, lb, d, ix, sx, bf in W:
        if n == name:
            return {"name": n, "kg_m": lb * 1.48816, "d": d * 0.0254, "I": ix * 0.0254 ** 4,
                    "S": sx * 0.0254 ** 3, "bf": bf * 0.0254}
    raise KeyError(name)


SHAPES = sorted([shape(w[0]) for w in W], key=lambda s: s["kg_m"])

# --- R1: the arms' loads ------------------------------------------------------------------------
# KUKA, MA KR QUANTEC-2 K+P V6 (26.01.2024), 4.7.4, KR 210 R3300-2 K (published; run 321's
# stand-in for the floor KR 210 R2700-2, the heavier, longer sister: an upper bound):
# F(v) normal 21,100 / max 25,700 N; F(h) 8,200 / 19,900 N; M(k) 28,000 / 44,300 N m. "Max" is
# the EMERGENCY STOP case ("only rarely occur"); "normal" is what operation generates.
REF = dict(mass=1266.0, payload=210.0, reach=3.3, fv=(21100.0, 25700.0), fh=(8200.0, 19900.0),
           mk=(28000.0, 44300.0))
KUKA_URL = ("https://res.cloudinary.com/reshape-prod/image/upload/v1707151125/products/documents/"
            "sheoo7fuf9qfcj8otvid.pdf")
# Arms (KUKA data sheets via run 321): mass kg, payload kg, reach m, footprint m.
ARMS = {
    "kr210_r2700_2": dict(mass=1077.0, payload=275.0, reach=2.701, foot=0.754, plate=0.040),
    "kr20_r1810_2": dict(mass=255.0, payload=23.9, reach=1.813, foot=0.4305, plate=0.025),
    "kr10_r1100_2": dict(mass=55.0, payload=11.1, reach=1.101, foot=0.208, plate=0.020),
}


def static_moment(m, p, r):
    """Gravity moment of an arm stretched out, its mass at a quarter reach, and its load (321, ours)."""
    return (m * r / 4.0 + p * r) * G


def loads(model):
    """dict of fv, fh, mk (normal, max) and static moment. KR 210: KUKA's R3300-2 K (published),
    its static moment by 321's lever rule; KR 20 and KR 10 scaled by 321's rule (ours): the
    R3300-2 K's moments in ratio to its static moment, forces in ratio to its weight."""
    ms_ref = static_moment(REF["mass"], REF["payload"], REF["reach"])
    w_ref = (REF["mass"] + REF["payload"]) * G
    if model == "kr210_r2700_2":
        return dict(fv=REF["fv"], fh=REF["fh"], mk=REF["mk"], ms=ms_ref, w=w_ref)
    a = ARMS[model]
    ms = static_moment(a["mass"], a["payload"], a["reach"])
    w = (a["mass"] + a["payload"]) * G
    return dict(fv=tuple(f * w / w_ref for f in REF["fv"]), fh=tuple(f * w / w_ref for f in REF["fh"]),
                mk=tuple(m * ms / ms_ref for m in REF["mk"]), ms=ms, w=w)


# Arm classes: the tightest tolerance each serves, at the tool (parts.md and the layouts).
SHARE = 0.25  # of a tolerance, what the base's changing tilt may take (ours: the rest is the arm's
              # repeatability, the sensing, the parts' play)
CLASSES = [
    dict(key="module", prefix="module_arm", model="kr210_r2700_2", tol=2.20e-3,
         what="module on its rails across the tube, ±2.20 mm (hole play; parts.md, derived)"),
    dict(key="rail", prefix="rail_arm", model="kr20_r1810_2", tol=1.40e-3,
         what="rail along the tube, ±1.4 mm by sensing (parts.md, 2.8 mm window)"),
    dict(key="rivet", prefix="rivet_arm", model="kr20_r1810_2", tol=0.20e-3,
         what="rivet body 6.60 mm into a 7.0 mm slot, ±0.20 mm (parts.md, derived)"),
    dict(key="nut", prefix="nut_arm", model="kr10_r1100_2", tol=1.00e-3,
         what="socket onto the strap's M8 nut, ±1.0 mm (ours: a socket's chamfer)"),
]


def class_of(name):
    for c in CLASSES:
        if name.startswith(c["prefix"]):
            return c
    raise KeyError(name)


def pad_compliance(r_in, r_out, bf):
    """rad per N m: the whole skid rocking about its long axis on its two runners' flanges, shimmed
    their whole length (325's model; K_PAD ours)."""
    k_strip = K_PAD * bf * L_SKID
    d = r_in + r_out
    return 1.0 / (2 * k_strip * (d / 2) ** 2)


def allowable(cls, c_pad):
    """R1 for one arm class: the steel's (pedestal + members) allowable compliance and its tilt
    under M(k max), from the changing moment and the tolerance at reach."""
    ld = loads(cls["model"])
    reach = ARMS[cls["model"]]["reach"]
    dm = ld["mk"][0] - ld["ms"]               # the dynamic part, normal operation (derived)
    th_tool = SHARE * cls["tol"] / reach       # the tilt the base may change by
    c_total = th_tool / dm
    c_steel = c_total - c_pad
    return dict(dm=dm, th_tool=th_tool, c_total=c_total, c_pad=c_pad, c_steel=c_steel,
                th_pad=dm * c_pad, th_steel_max=c_steel * ld["mk"][1], reach=reach, ld=ld)


# --- pedestals (run 321's pedestal.py, docs/rover-cell-mass/ on org/321-find-what-the-whole-cell,
# 358765c: a square hollow section S355 from the deck to the base, a top plate the footprint
# + 0.10 m, a base plate the column + 0.30 m, four gussets), at a given allowable tilt -----------
E_PED, FY_PED, STEEL = 210e9, 355e6, 7850.0
DECK_Z = 0.37
SHS_B = [0.10, 0.12, 0.14, 0.15, 0.16, 0.18, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60]
SHS_T = [0.005, 0.006, 0.008, 0.010, 0.0125, 0.016, 0.020]


def pedestal(model, base_z, theta_max):
    """The lightest pedestal within theta_max under M(k max) (321's rule), or None."""
    ok = [p for p in pedestals(model, base_z) if p["theta"] <= theta_max]
    return min(ok, key=lambda p: p["kg"]) if ok else None


_PEDS = {}


def pedestals(model, base_z):
    """Every pedestal strong enough (321's sections and rule), lightest first, keeping only those
    stiffer than every lighter one."""
    key = (model, base_z)
    if key in _PEDS:
        return _PEDS[key]
    a = ARMS[model]
    ld = loads(model)
    fv, fh, mk = ld["fv"][1], ld["fh"][1], ld["mk"][1]
    tp = a["plate"]
    top = a["foot"] + 0.10
    h = max(base_z - DECK_Z - 2 * tp, 0.0)
    cands = []
    for b in SHS_B:
        if b > top:
            continue
        for t in SHS_T:
            if t > b / 10 or t < b / 35:
                continue
            i = (b ** 4 - (b - 2 * t) ** 4) / 12.0
            area = b * b - (b - 2 * t) ** 2
            sigma = GAMMA * (mk + fh * h) / (2 * i / b) + GAMMA * fv / area
            theta = (mk * h + fh * h * h / 2) / (E_PED * i)
            if sigma > FY_PED:
                continue
            cands.append(_pedestal_figures(ld, a, top, tp, h, b, t, sigma, theta, i, area))
    cands.sort(key=lambda p: (p["total"], p["theta"]))
    out = []
    for p in cands:
        if not out or p["theta"] < out[-1]["theta"]:
            out.append(p)
    _PEDS[key] = out
    return out


def _pedestal_figures(ld, a, top, tp, h, b, t, sigma, theta, i, area):
    mk = ld["mk"][1]
    m_col = STEEL * area * h
    base = max(b + 0.30, top)
    total = m_col + STEEL * top * top * tp + STEEL * base * base * tp + 4 * STEEL * 0.5 * 0.15 * 0.25 * tp
    # base translation under the normal horizontal force and the dynamic moment (cantilever)
    dm = ld["mk"][0] - ld["ms"]
    dh = ld["fh"][0] * h ** 3 / (3 * E_PED * i) + dm * h * h / (2 * E_PED * i)
    return dict(b=b, t=t, h=h, theta=theta, c=theta / mk, side=base, sigma=sigma, total=total,
                kg=5 * round(total / 5), dh=dh)


# --- beams on two supports with overhangs (Euler-Bernoulli, Hermite elements; 325) --------------

def beam(length, supports, loads_, ei, n=40):
    """Deflections at the given points. loads_: [(x, F down N)], supports: [x] pinned."""
    supports = [round(x, 6) for x in supports]
    loads_ = [(round(x, 6), fz) for x, fz in loads_]
    xs = sorted(set([round(i * length / n, 6) for i in range(n + 1)] + supports + [p for p, _ in loads_]))
    m = len(xs)
    k = [[0.0] * (2 * m) for _ in range(2 * m)]
    f = [0.0] * (2 * m)
    for e in range(m - 1):
        le = xs[e + 1] - xs[e]
        c = ei / le ** 3
        ke = [[12, 6 * le, -12, 6 * le], [6 * le, 4 * le * le, -6 * le, 2 * le * le],
              [-12, -6 * le, 12, -6 * le], [6 * le, 2 * le * le, -6 * le, 4 * le * le]]
        idx = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]
        for i in range(4):
            for j in range(4):
                k[idx[i]][idx[j]] += c * ke[i][j]
    for p, force in loads_:
        f[2 * xs.index(p)] -= force
    fixed = {2 * xs.index(s) for s in supports}
    free = [i for i in range(2 * m) if i not in fixed]
    a = [[k[i][j] for j in free] + [f[i]] for i in free]
    nf = len(free)
    for c in range(nf):  # banded Gaussian elimination (the matrix is banded: 4 wide)
        piv = max(range(c, min(nf, c + 4)), key=lambda r: abs(a[r][c]))
        a[c], a[piv] = a[piv], a[c]
        for r in range(c + 1, min(nf, c + 6)):
            q = a[r][c] / a[c][c]
            if q:
                for j in range(c, min(nf, c + 8)):
                    a[r][j] -= q * a[c][j]
                a[r][nf] -= q * a[c][nf]
    u = [0.0] * nf
    for r in range(nf - 1, -1, -1):
        u[r] = (a[r][nf] - sum(a[r][j] * u[j] for j in range(r + 1, min(nf, r + 8)))) / a[r][r]
    disp = [0.0] * (2 * m)
    for i, v in zip(free, u):
        disp[i] = v
    return {x: disp[2 * i] for i, x in enumerate(xs)}


def beam_moment(length, supports, loads_):
    """Largest |bending moment| (N m) of a statically determinate beam on two supports."""
    s0, s1 = sorted(supports)
    span = s1 - s0
    total = sum(fz for _, fz in loads_)
    r1 = sum(fz * (x - s0) for x, fz in loads_) / span
    r0 = total - r1
    pts = sorted(set([x for x, _ in loads_] + [s0, s1, 0.0, length]))
    worst = 0.0
    for p in pts:
        mo = sum(fz * (p - x) for x, fz in loads_ if x < p) - r0 * max(0.0, p - s0) - r1 * max(0.0, p - s1)
        worst = max(worst, abs(mo))
    return worst


# --- an arm's mount on two cross members ---------------------------------------------------------
_MOUNT = {}


def mount_unit(x_arm, side, r_in, r_out):
    """For a pedestal plate `side` at x_arm (from the skid's centre line, + away from the lane)
    bolted over a pair of cross members (bolt lines 0.10 m inside the plate, both ways) spanning
    the runners at -r_in and +r_out with overhangs to the edges: (rotation x EI per N m of moment,
    the worst member's bending moment per N m, vertical deflection x EI per N of vertical force),
    each about the worse horizontal axis (325's model, linear in 1/EI)."""
    key = (round(x_arm, 4), round(side, 4), round(r_in, 4), round(r_out, 4))
    if key in _MOUNT:
        return _MOUNT[key]
    s = side - 0.10
    sup = [W_SKID / 2 - r_in, W_SKID / 2 + r_out]
    xa = W_SKID / 2 + x_arm
    lo, hi = round(max(0.0, xa - s / 2), 6), round(min(W_SKID, xa + s / 2), 6)
    f = 1.0 / s       # unit moment about the members' axis: +F on one member, -F on the other
    d = beam(W_SKID, sup, [(lo, f / 2), (hi, f / 2)], 1.0)
    th_a = (d[lo] + d[hi]) / s
    m_a = beam_moment(W_SKID, sup, [(lo, f / 2), (hi, f / 2)])
    f2 = 1.0 / (hi - lo) / 2   # about the runners' axis: on each member a couple
    d2 = beam(W_SKID, sup, [(lo, -f2), (hi, f2)], 1.0)
    th_b = (d2[hi] - d2[lo]) / (hi - lo)
    m_b = beam_moment(W_SKID, sup, [(lo, -f2), (hi, f2)])
    # vertical: a unit force split over the four bolt points of the pair (two a member)
    d3 = beam(W_SKID, sup, [(lo, 0.25), (hi, 0.25)], 1.0)
    out = (max(abs(th_a), abs(th_b)), max(m_a, m_b), abs(d3[lo] + d3[hi]) / 2)
    _MOUNT[key] = out
    return out


def members_for(x_arm, side, mk_max, c_allow, r_in, r_out, max_depth=MAX_DEPTH):
    """The lightest (section, pairs) whose rotation per N m is within c_allow and whose stress at
    GAMMA x M(k max) is within Fy: one pair under the plate, or a grillage of 2-3 pairs 0.30 m
    apart sharing the moment equally (325, ours)."""
    rot, mom, _ = mount_unit(x_arm, side, r_in, r_out)
    best = None
    for pairs in (1, 2, 3):
        for sh in SHAPES:
            if sh["d"] > max_depth + 1e-9:
                continue
            if rot / (E * sh["I"]) / pairs <= c_allow and GAMMA * mk_max * mom / pairs / sh["S"] <= FY:
                if best is None or sh["kg_m"] * pairs < best[0]["kg_m"] * best[1]:
                    best = (sh, pairs)
                break
    return best


# --- the layout's arms and loads ------------------------------------------------------------------

def arms_on(layout, rack):
    out = []
    for a in layout["arms"]:
        if a.get("rack") != rack:
            continue
        x, y, z = a["base_pos"]
        cls = class_of(a["name"])
        if cls["model"] != a["model"]:  # e.g. line M's KR 10 rivet arms (task 368): its own loads and reach
            cls = dict(cls, model=a["model"])
        out.append({"name": a["name"], "model": a["model"], "x": abs(x) - CENTRE_X, "y": y,
                    "z": round(z, 2), "cls": cls})
    return out


def point_items(layout, rack):
    out = []
    for it in layout.get("items", []):
        if it.get("rack") == rack and it["name"].startswith("rivet_feed"):
            b = it["boxes"][0]["pos"]
            out.append({"name": it["name"], "x": abs(b[0]) - CENTRE_X, "y": b[1], "kg": 270.0})
    return out


def rows_load(name, rack):
    """The platform's rows less its skid and pedestals (rover_cell/mass/rows.csv), kg."""
    total = 0.0
    with open(ROWS) as fh:
        for r in csv.DictReader(fh):
            if name in r["layouts"].split() and r["platform"] == rack and \
                    r["category"] not in ("skid", "pedestals"):
                total += float(r["qty"]) * float(r["unit_kg"])
    return total


def runner_loads(points, uniform_kg, r_in, r_out, n=24):
    """Loads on each runner (lever rule between runners), N, at positions along it."""
    per = {"in": [], "out": []}
    for p in points:
        w = p["kg"] * G
        share_out = min(1.0, max(0.0, (p["x"] + r_in) / (r_in + r_out)))
        per["out"].append((p["y"] + L_SKID / 2, w * share_out))
        per["in"].append((p["y"] + L_SKID / 2, w * (1 - share_out)))
    for side in per:
        for i in range(n):
            per[side].append(((i + 0.5) * L_SKID / n, uniform_kg * G / 2 / n))
    return per


CASES = {"ends": [0.0, L_SKID], "rollers 3 m apart": [L_SKID / 2 - 1.5, L_SKID / 2 + 1.5],
         "one end, one third": [0.0, 2 * L_SKID / 3], "other end, one third": [L_SKID / 3, L_SKID]}


def runner_check(per, sh):
    """Worst stress (Pa) over 325's handling cases x DYN and the deflection on end supports (m)."""
    worst = (0.0, "")
    defl = 0.0
    for side, lds in per.items():
        lds = [(round(x, 6), f) for x, f in lds]
        own = [(round((i + 0.5) * L_SKID / 24, 6), sh["kg_m"] * G * L_SKID / 24) for i in range(24)]
        allp = lds + own
        for cname, sup in CASES.items():
            mo = beam_moment(L_SKID, sup, allp) * DYN
            if mo / sh["S"] > worst[0]:
                worst = (mo / sh["S"], cname)
        d = beam(L_SKID, [0.0, L_SKID], allp, E * sh["I"])
        defl = max(defl, max(abs(v) for v in d.values()))
    return worst, defl


# --- one skid -------------------------------------------------------------------------------------
FITTINGS = [  # 325 (ours unless said): kg each, count
    ("winch/tow padeyes, both ends of each runner (89 kN winch line, x2)", 15.0, 4),
    ("runner nose plates (sled ends, 30 deg)", 12.0, 4),
    ("levelling screw jacks: M42 screw, welded nut block, 300 mm foot", 20.0, 6),
    ("push-screw lugs for trimming (M36 screw against a stop)", 8.0, 4),
    ("transport tie-down rings", 3.0, 8),
    ("edge angle L3x3x1/4, both long sides", 7.29 * 6.058, 2),
]
WELD_ALLOW = 0.05  # stiffeners, cap plates, welds: 5 % of the members (325, ours)


def arm_mount(arm, r_in, r_out, c_pad, rule325):
    """The lightest pedestal + cross members for one arm: (pedestal, members, pairs, figures)."""
    cls = arm["cls"]
    ld = loads(arm["model"])
    mk_max = ld["mk"][1]
    best = None
    if rule325:  # 321's pedestal at 0.1 mrad, the members at 0.1 mrad, both under M(k max)
        cands = [(pedestal(arm["model"], arm["z"], 1e-4), 1e-4 / mk_max)]
    else:
        al = allowable(cls, c_pad)
        cands = []
        for p in pedestals(arm["model"], arm["z"]):
            # the tool's error: the changing tilt x reach + the pedestal's translation
            c_tool = (SHARE * cls["tol"] - p["dh"]) / al["reach"] / al["dm"]
            cands.append((p, c_tool - c_pad - p["c"]))
    for p, c_mem in cands:
        if c_mem <= 0:
            continue
        mb = members_for(arm["x"], p["side"], mk_max, c_mem, r_in, r_out)
        if mb is None:
            continue
        kg = p["total"] + 2 * mb[1] * W_SKID * mb[0]["kg_m"]
        if best is None or kg < best[0]:
            best = (kg, p, mb[0], mb[1])
    if best is None:
        return None
    _, p, sh, pairs = best
    rot, _, vert = mount_unit(arm["x"], p["side"], r_in, r_out)
    c_mem = rot / (E * sh["I"]) / pairs
    return dict(ped=p, sh=sh, pairs=pairs, c_mem=c_mem, vert=vert / (E * sh["I"]) / pairs)


def design(layout, name, rack, r_in, r_out, rule325=False, grating=None):
    grating = grating or GRATING
    arms = arms_on(layout, rack)
    items = point_items(layout, rack)
    bf = shape("W14x26")["bf"]
    c_pad = pad_compliance(r_in, r_out, bf)
    for a in arms:
        a["mount"] = arm_mount(a, r_in, r_out, c_pad, rule325)
        if a["mount"] is None:
            return None
        a["kg"] = ARMS[a["model"]]["mass"] + a["mount"]["ped"]["kg"]
    conc = sum(a["kg"] for a in arms) + sum(i["kg"] for i in items)
    load = rows_load(name, rack) + sum(a["mount"]["ped"]["kg"] for a in arms)
    uniform = load - conc
    per = runner_loads(arms + items, uniform, r_in, r_out)
    runner = None
    need = max(a["mount"]["sh"]["d"] for a in arms)  # 325: the runners at least as deep
    for sh in [s for s in SHAPES if s["name"].startswith("W14") and s["d"] >= need - 1e-9]:
        (stress, case), defl = runner_check(per, sh)
        if stress <= ALLOW and defl <= L_SKID / DEFL:
            runner = (sh, stress, case, defl)
            break
    rsh = runner[0]
    members = []
    for a in arms:
        m = a["mount"]
        s = m["ped"]["side"] - 0.10
        for j in range(m["pairs"]):
            for y in (a["y"] - s / 2 - 0.3 * j, a["y"] + s / 2 + 0.3 * j):
                members.append({"y": y, "sh": m["sh"], "why": a["name"]})
    for end in (-L_SKID / 2 + 0.1, L_SKID / 2 - 0.1):  # headers take the winch line
        members.append({"y": end, "sh": shape("W12x26"), "why": "end header"})
    members.sort(key=lambda m: m["y"])
    merged = []
    for m in members:
        if merged and abs(m["y"] - merged[-1]["y"]) < 0.10:
            if m["sh"]["kg_m"] > merged[-1]["sh"]["kg_m"]:
                merged[-1]["sh"] = m["sh"]
            merged[-1]["why"] += ", " + m["why"]
            continue
        merged.append(dict(m))
    light = next(s for s in SHAPES if s["d"] <= MAX_DEPTH)
    filled = []
    for m in merged:
        if filled:
            gap = m["y"] - filled[-1]["y"]
            k = math.ceil(gap / GRATING_SPAN - 1e-9) - 1
            for j in range(k):
                filled.append({"y": filled[-1]["y"] + gap / (k + 1), "sh": light, "why": "grating support"})
                gap = m["y"] - filled[-1]["y"]
        filled.append(m)
    rows = [("runners %s, 2 x 6.058 m" % rsh["name"], 2 * L_SKID * rsh["kg_m"], "runners")]
    by = {}
    for m in filled:
        kind = m["why"] if m["why"] in ("grating support", "end header") else "arm"
        key = (m["sh"]["name"], kind)
        by.setdefault(key, [0, 0.0, m["sh"]["kg_m"], []])
        by[key][0] += 1
        by[key][1] += W_SKID * m["sh"]["kg_m"]
        by[key][3].append(m["why"])
    for (sname, kind), (cnt, kg, kgm, why) in sorted(by.items(), key=lambda kv: (-kv[1][2], kv[0])):
        label = {"arm": "cross members under arms", "end header": "end headers",
                 "grating support": "grating supports"}[kind]
        rows.append(("%s %s, %d x 2.438 m" % (label, sname, cnt), kg, kind))
    frame = sum(kg for _, kg, _ in rows)
    rows.append(("stiffeners, cap plates, welds (5 % of members)", frame * WELD_ALLOW, "welds"))
    plates = sum(a["mount"]["ped"]["side"] ** 2 for a in arms)
    area = L_SKID * W_SKID - plates
    rows.append(("walkway grating %s, %.1f m2" % (grating[0], area), area * grating[1], "grating"))
    for fname, kg, cnt in FITTINGS:
        rows.append(("%s, %d" % (fname, cnt), kg * cnt, "fitting"))
    total = sum(kg for _, kg, _ in rows)
    peds = sum(a["mount"]["ped"]["kg"] for a in arms)
    return {"arms": arms, "items": items, "runner": runner, "rows": rows, "total": total,
            "peds": peds, "load": load, "uniform": uniform, "r_in": r_in, "r_out": r_out,
            "c_pad": c_pad, "area": area}


def best_design(layout, name, rack, rule325=False, grating=None):
    """The lightest skid + pedestals over the runner offsets the rollers take (2 cm steps);
    325's rule keeps its runners at +/-0.86 m."""
    if rule325:
        return design(layout, name, rack, 0.86, 0.86, True, grating)
    best = None
    steps = [round(RUNNER_RANGE[0] + 0.02 * i, 2) for i in range(10)]
    for r_in in steps:
        for r_out in steps:
            d = design(layout, name, rack, r_in, r_out, False, grating)
            if d is not None and (best is None or d["total"] + d["peds"] < best["total"] + best["peds"] - 1e-6):
                best = d
    return best


# --- reports ----------------------------------------------------------------------------------------

def md_r1(c_pad):
    out = ["<!-- r1 -->",
           "| Arm class | Model, reach m | Tightest tolerance it serves | Tilt it may change, mrad (%.0f %% at reach) | M(k) normal / static / changing, kN m | Pad alone, mrad | **Steel allowable, mrad under M(k max)** (M(k max) kN m) | 325+321's rule |" % (SHARE * 100),
           "|---|---|---|---|---|---|---|---|"]
    for cls in CLASSES:
        al = allowable(cls, c_pad)
        ld = al["ld"]
        steel = "%.3f" % (al["th_steel_max"] * 1e3) if al["c_steel"] > 0 else "none: the pad alone exceeds it"
        out.append("| %s | %s, %.3f | %s | %.4f | %.2f / %.2f / %.2f | %.4f | **%s** (%.2f) | 0.1 + 0.1 |" % (
            cls["key"], cls["model"], al["reach"], cls["what"], al["th_tool"] * 1e3,
            ld["mk"][0] / 1e3, ld["ms"] / 1e3, al["dm"] / 1e3, al["th_pad"] * 1e3, steel, ld["mk"][1] / 1e3))
    return out


def md_cross(c_pad):
    """Another arm's moment on the same skid rocks the whole skid on the pad: no member helps."""
    out = ["<!-- cross -->",
           "| Arm class | KR 210 on its skid swinging through M(k normal): skid tilt mrad | at the tool mm | its share (%.0f %%) mm | tolerance mm |" % (SHARE * 100),
           "|---|---|---|---|---|"]
    mk_n = REF["mk"][0]
    for cls in CLASSES[1:]:
        th = mk_n * c_pad
        reach = ARMS[cls["model"]]["reach"]
        out.append("| %s | %.3f | %.2f | %.2f | ±%.2f |" % (cls["key"], th * 1e3, th * reach * 1e3,
                                                         SHARE * cls["tol"] * 1e3, cls["tol"] * 1e3))
    return out


def md_skid(data, tag):
    a, b = data["a"], data["b"]
    out = ["<!-- runner%s -->" % tag,
           "| Skid | Load kg (rows, less skid; new pedestals) | Runners at (inner, outer) m | Runner | Worst stress MPa (x%.1f) | Case | Deflection mm (ends, L/%d = %.1f) | Pad rocking, mrad per 10 kN m |" % (DYN, DEFL, L_SKID / DEFL * 1000),
           "|---|---|---|---|---|---|---|---|"]
    for k, d in (("a", a), ("b", b)):
        sh, st, case, defl = d["runner"]
        out.append("| %s | %.1f | -%.2f, +%.2f | %s (%.1f kg/m) | %.0f of %.0f | %s | %.1f | %.4f |" % (
            k, d["load"], d["r_in"], d["r_out"], sh["name"], sh["kg_m"], st / 1e6, ALLOW / 1e6, case,
            defl * 1000, d["c_pad"] * 1e7))
    out += ["", "<!-- arms%s -->" % tag,
            "| Skid | Arm | Class | x m (+ away from lane) | Pedestal kg (column, plate m) | Members | Tilt under M(k max) mrad: pedestal + members | Changing tilt mrad: pad + steel | At the tool mm (share) | Base moves mm (horizontal, vertical) |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for k, d in (("a", a), ("b", b)):
        for arm in d["arms"]:
            m = arm["mount"]
            p = m["ped"]
            ld = loads(arm["model"])
            mkx = ld["mk"][1]
            dm = ld["mk"][0] - ld["ms"]
            th_ch = dm * (d["c_pad"] + p["c"] + m["c_mem"])
            reach = ARMS[arm["model"]]["reach"]
            dfv = ld["fv"][0] - ld["w"]
            vert = dfv * (m["vert"] + 1.0 / (K_PAD * 2 * shape("W14x26")["bf"] * L_SKID))
            out.append("| %s | %s | %s | %+.3f | %d (SHS %.0fx%.1f, %.2f) | %s%s | %.3f + %.3f | %.4f + %.4f | %.3f (%.3f) | %.3f, %.3f |" % (
                k, arm["name"], arm["cls"]["key"], arm["x"], p["kg"], p["b"] * 1000, p["t"] * 1000, p["side"],
                "%d pairs " % m["pairs"] if m["pairs"] > 1 else "", m["sh"]["name"],
                p["c"] * mkx * 1e3, m["c_mem"] * mkx * 1e3, dm * d["c_pad"] * 1e3,
                dm * (p["c"] + m["c_mem"]) * 1e3, th_ch * reach * 1e3 + p["dh"] * 1e3,
                SHARE * arm["cls"]["tol"] * 1e3, p["dh"] * 1e3, vert * 1e3))
    out += ["", "<!-- mass%s -->" % tag, "| Item | Skid a kg | Skid b kg |", "|---|---|---|"]
    names = []
    for r in a["rows"] + b["rows"]:
        if r[0] not in names:
            names.append(r[0])
    da = {r[0]: r[1] for r in a["rows"]}
    db = {r[0]: r[1] for r in b["rows"]}
    for n in names:
        out.append("| %s | %s | %s |" % (n, "%.1f" % da[n] if n in da else "-", "%.1f" % db[n] if n in db else "-"))
    out.append("| **skid total** | **%.1f** | **%.1f** |" % (a["total"], b["total"]))
    out.append("| pedestals | %.0f | %.0f |" % (a["peds"], b["peds"]))
    out.append("| **skid + pedestals** | **%.1f** | **%.1f** |" % (a["total"] + a["peds"], b["total"] + b["peds"]))
    return out


KINDS = (("runners", "runners"), ("cross members under arms", "arm"), ("end headers", "end header"),
         ("grating supports", "grating support"), ("stiffeners", "welds"), ("walkway grating", "grating"))


# K's skid and pedestal rows as scored before this run (rows.csv at f9056df, task 329: J's skid).
BEFORE = {"rover_cell_line_k": {
    "a": {"peds": 1430.0, "runners": 468.8, "arm": 1618.2, "end header": 188.7, "welds": 113.8,
          "grating": 442.9, "fitting": 372.3},
    "b": {"peds": 1130.0, "runners": 468.8, "arm": 1349.7, "end header": 188.7, "welds": 100.4,
          "grating": 452.7, "fitting": 372.3}}}


def rows_before(name):
    """The layout's skid rows by kind and its pedestals, per platform, before this run (BEFORE),
    else from rows.csv."""
    if name in BEFORE:
        return BEFORE[name]
    out = {k: {"peds": 0.0} for k in "ab"}
    with open(ROWS) as fh:
        for r in csv.DictReader(fh):
            if name not in r["layouts"].split():
                continue
            kg = float(r["qty"]) * float(r["unit_kg"])
            if r["category"] == "pedestals":
                out[r["platform"]]["peds"] += kg
            elif r["category"] == "skid":
                item = r["item"].split(": ", 1)[1]
                kind = next((kd for lead, kd in KINDS if item.startswith(lead)), "fitting")
                out[r["platform"]][kind] = out[r["platform"]].get(kind, 0.0) + kg
    return out


def md_saving(name, new):
    """By item: the new design against the scored rows (rows.csv's skid and pedestal rows)."""
    old = rows_before(name)
    out = ["<!-- saving -->", "| Item | Rows before, a / b kg | This skid, a / b kg | Change kg |", "|---|---|---|---|"]
    tot = [0.0, 0.0]
    for label, kind in KINDS + (("fittings and edge angles", "fitting"),):
        nb = [sum(kg for _, kg, kd in new[k]["rows"] if kd == kind) for k in "ab"]
        ob = [old[k].get(kind, 0.0) for k in "ab"]
        out.append("| %s | %.1f / %.1f | %.1f / %.1f | %+.1f |" % (label, ob[0], ob[1], nb[0], nb[1], sum(nb) - sum(ob)))
        tot[0] += sum(ob)
        tot[1] += sum(nb)
    po = [old[k]["peds"] for k in "ab"]
    pn = [new[k]["peds"] for k in "ab"]
    out.append("| pedestals | %.0f / %.0f | %.0f / %.0f | %+.0f |" % (po[0], po[1], pn[0], pn[1], sum(pn) - sum(po)))
    out.append("| **skids + pedestals** | **%.1f** | **%.1f** | **%+.1f** |" % (
        tot[0] + sum(po), tot[1] + sum(pn), tot[1] + sum(pn) - tot[0] - sum(po)))
    return out


TRAILER = 19610 / 2.20462  # Landoll 440-53' (published, 321)
TRACTOR = 8000.0           # ours (321)
ONE_TRUCK = 80000 / 2.20462 - TRAILER - TRACTOR


def md_road(platforms):
    out = ["<!-- road -->", "| Case | kg | gross lb | vs 80,000 lb | each loaded skid ≤ %.0f kg |" % (ONE_TRUCK / 2), "|---|---|---|---|---|"]
    for name, a, b in platforms:
        gross = (a + b + TRAILER + TRACTOR) * 2.20462
        out.append("| %s: a %.1f + b %.1f on one Landoll 440-53' | %.1f | %.0f | %+.0f | %s |" % (
            name, a, b, a + b, gross, gross - 80000, "yes" if max(a, b) <= ONE_TRUCK / 2 else "no"))
    return out


C6_326 = {"a": 7215.0, "b": 3744.0}  # run 326's C6, loaded skids on paper (stations.py, f104601)


def c6_paper(c_pad):
    """326's C6 (one KR 210 bolted to skid a on a 229 kg adapter plate at |x| 1.85 m, two pairs of
    W14x48 by 325's rule) with this run's two changes that apply without its plans: the
    aluminium grating on both skids (deck less ~2 m2 of plates, ours) and the KR 210's members at
    R1's allowable instead of 325's 0.1 mrad. Other arms' members are left as 326 has them."""
    x = 1.85 - CENTRE_X
    side = ARMS["kr210_r2700_2"]["foot"] + 0.10
    mk_max = loads("kr210_r2700_2")["mk"][1]
    cls = CLASSES[0]
    al = allowable(cls, c_pad)
    old = members_for(x, side, mk_max, 1e-4 / mk_max, 0.86, 0.86)
    new = members_for(x, side, mk_max, al["c_steel"], 0.86, 0.86)
    kg = lambda mb: 2 * mb[1] * W_SKID * mb[0]["kg_m"] * (1 + WELD_ALLOW)
    d_mount = kg(new) - kg(old)
    d_grating = (L_SKID * W_SKID - 2.0) * (ALU_GRATING[1] - STEEL_GRATING[1])
    return dict(old=old, new=new, d_mount=d_mount, d_grating=d_grating,
                a=C6_326["a"] + d_mount + d_grating, b=C6_326["b"] + d_grating)


def grating_check():
    """One aluminium bar of the grating at GRATING_SPAN under 100 psf: (deflection m, stress Pa)."""
    q = 100 * 47.88                       # Pa
    pitch, t, h = 1.1875 * 0.0254, 0.1875 * 0.0254, 1.25 * 0.0254
    w = q * pitch
    i = t * h ** 3 / 12
    defl = 5 * w * GRATING_SPAN ** 4 / (384 * 69e9 * i)
    stress = w * GRATING_SPAN ** 2 / 8 / (t * h * h / 6)
    return defl, stress


def emit_rows(name, data):
    """Rows for rover_cell/mass/rows.csv: the layout's skid and pedestal rows (task 344)."""
    src = "run 344, docs/rover-cell-skids/skid.py (main): R1's allowable, lightest over the runner offsets"
    aisc = "https://www.aisc.org/publications/steel-construction-manual-resources/16th-ed-steel-construction-manual/aisc-shapes-database-v16.0/"
    w = csv.writer(sys.stdout, lineterminator="\n")
    for k in "ab":
        d = data[k]
        for arm_group in _pedestal_groups(d["arms"]):
            arm, names, n = arm_group
            p = arm["mount"]["ped"]
            ld = loads(arm["model"])
            w.writerow([name, k, "pedestals", "pedestal, %s (%s), base at %.2f m" % (arm["cls"]["key"] + " arm" + ("s" if n > 1 else ""), "/".join(names), arm["z"]),
                        n, "%.1f" % p["kg"], "derived", "pedestal:%s@%.2f, %s" % (arm["model"], arm["z"], src), KUKA_URL,
                        "SHS %.0fx%.1f, plates %.0f mm; %.3f mrad under M(k max) %.1f kN m, within R1's steel allowable %.3f (skid.py)" % (
                            p["b"] * 1000, p["t"] * 1000, ARMS[arm["model"]]["plate"] * 1000, p["theta"] * 1e3,
                            ld["mk"][1] / 1e3, allowable(arm["cls"], d["c_pad"])["th_steel_max"] * 1e3)])
        for label, kg, kind in d["rows"]:
            basis = "ours" if kind in ("welds",) or (kind == "fitting" and "edge angle" not in label) else "derived"
            if kind == "fitting":
                fn = next(f for f in FITTINGS if label.startswith(f[0]))
                qty, unit = fn[2], fn[1]
                label = fn[0]
            else:
                qty, unit = 1, kg
            url = {"grating": "https://www.metalsdepot.com/aluminum-products/aluminum-bar-grating"}.get(
                kind, "" if basis == "ours" else aisc)
            sizing = {
                "runners": "runners at -%.2f/+%.2f m on the kicker rollers; winch-off and roller cases x1.5, L/300" % (d["r_in"], d["r_out"]),
                "arm": "pairs under each arm's pedestal at R1's allowable and 1.5 M(k max) within Fy",
                "end header": "the winch line and pushes (325)",
                "grating support": "no grating span over 1.2 m",
                "welds": "5 % of the members (ours)",
                "grating": "3.20 lb/ft2 (published); 1.2 m span under 100 psf 4.5 mm, 33 MPa (derived); the deck less pedestal plates",
            }.get(kind, "325's fitting")
            w.writerow([name, k, "skid", "steel skid %s: %s" % (k, label), qty, "%.2f" % unit if kind == "fitting" else "%.1f" % unit,
                        basis, src, url, sizing])


def _pedestal_groups(arms):
    groups = []
    for a in arms:
        for g in groups:
            if g[0]["model"] == a["model"] and g[0]["z"] == a["z"] and g[0]["cls"]["key"] == a["cls"]["key"] and \
                    g[0]["mount"]["ped"]["kg"] == a["mount"]["ped"]["kg"]:
                g[1].append(a["name"])
                g[2] += 1
                break
        else:
            groups.append([a, [a["name"]], 1])
    return groups


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--layout", default=LAYOUT_NAME, help="a layout name with rows in rows.csv")
    ap.add_argument("--check", default=None, help="README whose tables must match")
    ap.add_argument("--rule325", action="store_true", help="325's rule (0.1 + 0.1 mrad), steel grating")
    ap.add_argument("--rows", action="store_true", help="print the layout's skid and pedestal rows")
    ap.add_argument("--pad", type=float, default=None, help="the pad's subgrade modulus, MN/m3")
    ap.add_argument("--share", type=float, default=None, help="the base's share of a tolerance")
    a = ap.parse_args()
    global K_PAD, SHARE
    if a.pad is not None:
        K_PAD = a.pad * 1e6
    if a.share is not None:
        SHARE = a.share
    layout = json.load(open(os.path.join(REPO, "rover_cell", "layouts", a.layout + ".json")))
    old = {k: best_design(layout, a.layout, k, True, STEEL_GRATING) for k in "ab"}
    new = {k: best_design(layout, a.layout, k) for k in "ab"}
    if any(new[k] is None for k in "ab"):
        sys.exit("no skid meets R1's allowable (the pad alone exceeds an arm's)")
    if a.rows:
        emit_rows(a.layout, new)
        return
    c_pad = pad_compliance(0.86, 0.86, shape("W14x26")["bf"])
    out = md_r1(c_pad) + [""] + md_cross(c_pad) + [""] + md_skid(new, "") + [""]
    if a.rule325:
        out += md_skid(old, " 325") + [""]
    out += md_saving(a.layout, new)
    c6 = c6_paper(c_pad)
    before = {k: sum(v for kk, v in rows_before(a.layout)[k].items()) + rows_load(a.layout, k) for k in "ab"}
    after = {k: new[k]["total"] + new[k]["peds"] + rows_load(a.layout, k) for k in "ab"}
    out += ["", "<!-- c6 -->", "C6 on paper: the KR 210's members %d pairs %s -> %d pairs %s (%+.1f kg), grating %+.1f kg a skid." % (
        c6["old"][1], c6["old"][0]["name"], c6["new"][1], c6["new"][0]["name"], c6["d_mount"], c6["d_grating"])]
    out += [""] + md_road([("%s, rows before" % a.layout, before["a"], before["b"]),
                           ("%s, this skid" % a.layout, after["a"], after["b"]),
                           ("326's C6 (paper)", C6_326["a"], C6_326["b"]),
                           ("326's C6 with this skid's changes (paper)", c6["a"], c6["b"])])
    d, s = grating_check()
    out += ["", "<!-- grating -->", "Aluminium grating bar at %.1f m under 100 psf: %.1f mm, %.0f MPa." % (GRATING_SPAN, d * 1e3, s / 1e6)]
    text = "\n".join(out)
    summary = []
    for k in "ab":
        summary.append("skid %s %.1f kg (%s) + pedestals %.0f kg" % (
            k, new[k]["total"], ", ".join("%s %.1f" % (n.split(",")[0], kg) for n, kg, _ in new[k]["rows"]), new[k]["peds"]))
    for cls in CLASSES:
        al = allowable(cls, c_pad)
        summary.append("R1 %s arm (%s): may change %.4f mrad at the base (%.0f %% of %s); pad %.4f; steel allowable %.3f mrad under M(k max) %.1f kN m "
                       "[tolerance: published/derived parts.md; M(k) normal/max: published KUKA (KR 210 R3300-2 K), scaled for KR 20/KR 10 (ours, 321); static moment: 321's lever rule (ours); share and pad modulus: ours]" % (
                           cls["key"], cls["model"], al["th_tool"] * 1e3, SHARE * 100, cls["what"], al["th_pad"] * 1e3,
                           al["th_steel_max"] * 1e3, al["ld"]["mk"][1] / 1e3))
    if a.check:
        readme = open(a.check).read()
        missing = [blk for blk in text.split("\n\n") if blk.strip() and blk.strip() not in readme]
        print("\n".join(summary))
        if missing:
            print(text)
            sys.exit("README tables differ from skid.py: %d of %d blocks" % (len(missing), len(text.split("\n\n"))))
        print("README tables: match")
        return
    print(text)
    print()
    print("\n".join(summary))


if __name__ == "__main__":
    main()
