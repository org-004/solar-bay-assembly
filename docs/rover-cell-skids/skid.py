#!/usr/bin/env python3
"""Steel skid for each of line J's platforms, and the steel cost of an arm's mounting (task 325).

Prints, from line J's layout and run 321's loads (figures below, each with its basis):
  * the runner section for the winch-off and roller load cases and its check;
  * the cross members each arm needs for its stiffness target, and the skid's members;
  * the steel mass of skids a and b, item by item, against run 321's 3,890 kg a platform;
  * the mounting-cost table (R5): extra steel for an arm over a runner, mid-width, at an end;
  * trucks against mass (R6).

  python3 -I docs/rover-cell-skids/skid.py            # everything, markdown
  python3 -I docs/rover-cell-skids/skid.py --check docs/rover-cell-skids/README.md
"""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
LAYOUT = os.path.join(REPO, "rover_cell", "layouts", "rover_cell_line_j.json")

G = 9.81
E = 200e9            # steel, Pa
FY = 345e6           # ASTM A992 W shapes (AISC), Pa
ALLOW = 0.6 * FY     # allowable bending stress, ASD-style (ours: 0.6 Fy)
DYN = 1.5            # factor on the handling cases (ours: bumps at the tilt deck's tail and rollers)
DEFL = 300           # L/300 under the unfactored load (skid specifications cite L/300)
THETA = 1.0e-4       # rad: the skid's share of an arm base's rotation under Mk max (ours);
                     # run 321's pedestal takes another 0.1 mrad (pedestal.py)

# The skid: the 20 ft footprint of today's platform (parts.md), runners on the Landoll kicker
# rollers (rollers 53-83 in apart on a 102 in trailer: runner centres +/-0.86 m).
L_SKID, W_SKID = 6.058, 2.438
RUNNER_OFF = 0.86          # m from the skid's centre line, each side
HALF_LANE = 1.841 / 2.0    # line J's lane: platform b's inner side at x = +0.9205
CENTRE_X = HALF_LANE + W_SKID / 2.0
MAX_DEPTH = 14.0 * 0.0254  # m: W14 members at most, so the grating's top is at ~0.37 m
GRATING_SPAN = 1.2         # m, the most between grating supports (ours, 1 x 3/16 in bars)
GRATING_KG_M2 = 7.3 * 4.8824  # 19-W-4, 1 x 3/16 in: 7.3 lb/ft2 (Russel Metals table) = 35.6 kg/m2

# AISC Shapes Database v16.0: name, lb/ft, d in, Ix in4, Sx in3.
W = [
    ("W6x9", 9, 5.90, 16.4, 5.56), ("W6x12", 12, 6.03, 22.1, 7.31), ("W6x15", 15, 5.99, 29.1, 9.72),
    ("W8x10", 10, 7.89, 30.8, 7.81), ("W8x13", 13, 7.99, 39.6, 9.91), ("W8x15", 15, 8.11, 48.0, 11.8),
    ("W8x18", 18, 8.14, 61.9, 15.2), ("W8x21", 21, 8.28, 75.3, 18.2), ("W8x24", 24, 7.93, 82.7, 20.9),
    ("W8x31", 31, 8.00, 110.0, 27.5), ("W10x12", 12, 9.87, 53.8, 10.9), ("W10x15", 15, 9.99, 68.9, 13.8),
    ("W10x19", 19, 10.2, 96.3, 18.8), ("W10x22", 22, 10.2, 118.0, 23.2), ("W10x26", 26, 10.3, 144.0, 27.9),
    ("W10x33", 33, 9.73, 171.0, 35.0), ("W10x39", 39, 9.92, 209.0, 42.1), ("W12x14", 14, 11.9, 88.6, 14.9),
    ("W12x19", 19, 12.2, 130.0, 21.3), ("W12x22", 22, 12.3, 156.0, 25.4), ("W12x26", 26, 12.2, 204.0, 33.4),
    ("W12x35", 35, 12.5, 285.0, 45.6), ("W12x40", 40, 11.9, 307.0, 51.5), ("W12x50", 50, 12.2, 391.0, 64.2),
    ("W14x22", 22, 13.7, 199.0, 29.0), ("W14x26", 26, 13.9, 245.0, 35.3), ("W14x30", 30, 13.8, 291.0, 42.0),
    ("W14x34", 34, 14.0, 340.0, 48.6), ("W14x38", 38, 14.1, 385.0, 54.6), ("W14x48", 48, 13.8, 484.0, 70.2),
    ("W14x53", 53, 13.9, 541.0, 77.8), ("W14x61", 61, 13.9, 640.0, 92.1), ("W14x68", 68, 14.0, 722.0, 103.0),
]


def shape(name):
    for n, lb, d, ix, sx in W:
        if n == name:
            return {"name": n, "kg_m": lb * 1.48816, "d": d * 0.0254, "I": ix * 0.0254 ** 4,
                    "S": sx * 0.0254 ** 3}
    raise KeyError(name)


SHAPES = [shape(w[0]) for w in W]

# Run 321 (docs/rover-cell-mass on org/321-find-what-the-whole-cell, 358765c): KUKA foundation
# loads (KR 210 published for the R3300-2 K; KR 20 and KR 10 scaled, ours) and pedestal.py's
# pedestals: mass, column side (base plate = column + 0.30 m).
ARM = {  # model: mass kg (KUKA data sheets), Fv N, Fh N, Mk N m
    "kr210_r2700_2": (1077.0, 25700.0, 19900.0, 44300.0),
    "kr20_r1810_2": (255.0, 4856.0, 3760.0, 4052.0),
    "kr10_r1100_2": (55.0, 1151.0, 891.0, 698.0),
}
PEDESTAL = {  # (model, base z): (kg, column side m)
    ("kr210_r2700_2", 1.20): (730.0, 0.55), ("kr20_r1810_2", 1.10): (225.0, 0.35),
    ("kr10_r1100_2", 0.85): (75.0, 0.18), ("kr20_r1810_2", 0.45): (125.0, 0.14),
    ("kr20_r1810_2", 0.65): (145.0, 0.25),
}
# Run 321's loads on each platform less platform, skids and sub-frame (its "load" column), with
# the 1,950 kg generator off platform b (objectives.md: the cell runs on site power).
LOAD_321 = {"a": 7212.5, "b": 8595.1 - 1950.0}
PLATFORM_321 = 2890.0 + 750.0 + 250.0  # flat rack + W10x33 skids + sub-frame, a platform
TOTAL_321 = {"a": 11102.5, "b": 12485.1 - 1950.0}

# Fixed parts of a skid (ours unless said): kg each, count.
FITTINGS = [
    ("winch/tow padeyes, both ends of each runner (89 kN winch line, x2)", 15.0, 4),
    ("runner nose plates (sled ends, 30 deg)", 12.0, 4),
    ("levelling screw jacks: M42 screw, welded nut block, 300 mm foot", 20.0, 6),
    ("push-screw lugs for trimming (M36 screw against a stop)", 8.0, 4),
    ("transport tie-down rings", 3.0, 8),
    ("edge angle L3x3x1/4, both long sides", 7.29 * 6.058, 2),
]
WELD_ALLOW = 0.05  # stiffeners, cap plates, welds: 5 % of the members (ours)


# --- a beam on two supports with overhangs (Euler-Bernoulli, Hermite elements) ----------------

def beam(length, supports, loads, ei, n=60):
    """Deflections at the given points. loads: [(x, F down N)], supports: [x] pinned."""
    supports = [round(x, 6) for x in supports]
    loads = [(round(x, 6), fz) for x, fz in loads]
    xs = sorted(set([round(i * length / n, 6) for i in range(n + 1)] + supports + [p for p, _ in loads]))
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
    for p, force in loads:
        f[2 * xs.index(p)] -= force
    fixed = {2 * xs.index(s) for s in supports}
    free = [i for i in range(2 * m) if i not in fixed]
    a = [[k[i][j] for j in free] + [f[i]] for i in free]
    nf = len(free)
    for c in range(nf):  # Gaussian elimination
        piv = max(range(c, nf), key=lambda r: abs(a[r][c]))
        a[c], a[piv] = a[piv], a[c]
        for r in range(c + 1, nf):
            q = a[r][c] / a[c][c]
            if q:
                for j in range(c, nf + 1):
                    a[r][j] -= q * a[c][j]
    u = [0.0] * nf
    for r in range(nf - 1, -1, -1):
        u[r] = (a[r][nf] - sum(a[r][j] * u[j] for j in range(r + 1, nf))) / a[r][r]
    disp = [0.0] * (2 * m)
    for i, v in zip(free, u):
        disp[i] = v
    return {x: disp[2 * i] for i, x in enumerate(xs)}


def beam_moment(length, supports, loads):
    """Largest |bending moment| (N m) of a statically determinate beam on two supports."""
    s0, s1 = sorted(supports)
    span = s1 - s0
    total = sum(fz for _, fz in loads)
    r1 = sum(fz * (x - s0) for x, fz in loads) / span
    r0 = total - r1
    pts = sorted(set([x for x, _ in loads] + [s0, s1, 0.0, length]))
    worst = 0.0
    for p in pts:
        mo = sum(fz * (p - x) for x, fz in loads if x < p) - r0 * max(0.0, p - s0) - r1 * max(0.0, p - s1)
        worst = max(worst, abs(mo))
    return worst


# --- the arm mounts ----------------------------------------------------------------------------

def mount_rotation(member, x_arm, side, mk):
    """Base rotation (rad) of a pedestal of plate `side` at x_arm (from the skid's centre line)
    bolted over two cross members `member` spaced side - 0.10 m apart, under Mk about either
    horizontal axis; the members span the runners at +/-RUNNER_OFF with overhangs to the edges."""
    s = side - 0.10                      # bolt lines' spacing, both ways
    ei = E * member["I"]
    sup = [W_SKID / 2 - RUNNER_OFF, W_SKID / 2 + RUNNER_OFF]
    xa = W_SKID / 2 + x_arm
    lo, hi = round(max(0.0, xa - s / 2), 6), round(min(W_SKID, xa + s / 2), 6)
    # Mk about the members' axis: +F on one member, -F on the other, half at each bolt line.
    f = mk / s
    d = beam(W_SKID, sup, [(lo, f / 2), (hi, f / 2)], ei)
    th_a = 2 * (d[lo] + d[hi]) / 2 / s
    # Mk about the runners' axis: on each member a couple at the two bolt lines.
    f2 = mk / (hi - lo) / 2
    d2 = beam(W_SKID, sup, [(lo, -f2), (hi, f2)], ei)
    th_b = (d2[hi] - d2[lo]) / (hi - lo)
    return max(abs(th_a), abs(th_b))


def member_for(x_arm, side, mk, max_depth):
    """The lightest (section, pairs): one pair under the plate, or a grillage of 2-3 pairs
    0.30 m apart sharing the moment equally (ours), within the runner's depth."""
    best = None
    for pairs in (1, 2, 3):
        for sh in sorted(SHAPES, key=lambda s: s["kg_m"]):
            if sh["d"] <= max_depth + 1e-9 and mount_rotation(sh, x_arm, side, mk) / pairs <= THETA:
                if best is None or sh["kg_m"] * pairs < best[0]["kg_m"] * best[1]:
                    best = (sh, pairs)
                break
    return best


def lightest(max_depth, need_i=0.0):
    for sh in sorted(SHAPES, key=lambda s: s["kg_m"]):
        if sh["d"] <= max_depth + 1e-9 and sh["I"] >= need_i:
            return sh
    return None


# --- the skid ----------------------------------------------------------------------------------

def arms_on(layout, rack):
    out = []
    for a in layout["arms"]:
        if a.get("rack") != rack:
            continue
        x, y, z = a["base_pos"]
        key = (a["model"], round(z, 2))
        ped_kg, col = PEDESTAL[key]
        # x from the skid's centre line, + away from the lane
        xr = (abs(x) - CENTRE_X)
        out.append({"name": a["name"], "model": a["model"], "x": xr, "y": y, "z": z,
                    "kg": ARM[a["model"]][0] + ped_kg, "ped": ped_kg, "side": col + 0.30,
                    "mk": ARM[a["model"]][3]})
    return out


def point_items(layout, rack):
    out = []
    for it in layout.get("items", []):
        if it.get("rack") == rack and it["name"].startswith("rivet_feed"):
            b = it["boxes"][0]["pos"]
            out.append({"name": it["name"], "x": abs(b[0]) - CENTRE_X, "y": b[1], "kg": 270.0})
    return out


def runner_loads(points, uniform_kg, n=24):
    """Loads on the heavier runner (lever rule between runners), N, at positions along it."""
    per = {"in": [], "out": []}
    for p in points:
        w = p["kg"] * G
        share_out = (p["x"] + RUNNER_OFF) / (2 * RUNNER_OFF)
        per["out"].append((p["y"] + L_SKID / 2, w * share_out))
        per["in"].append((p["y"] + L_SKID / 2, w * (1 - share_out)))
    for side in per:
        for i in range(n):
            per[side].append(((i + 0.5) * L_SKID / n, uniform_kg * G / 2 / n))
    return per


def runner_check(per, sh):
    """Worst stress (Pa) over the handling cases and the deflection on end supports (m)."""
    cases = {"ends": [0.0, L_SKID], "rollers 3 m apart": [L_SKID / 2 - 1.5, L_SKID / 2 + 1.5],
             "one end, one third": [0.0, 2 * L_SKID / 3], "other end, one third": [L_SKID / 3, L_SKID]}
    worst = (0.0, "")
    defl = 0.0
    for side, loads in per.items():
        loads = [(round(x, 6), f) for x, f in loads]
        own = [(round((i + 0.5) * L_SKID / 24, 6), sh["kg_m"] * G * L_SKID / 24) for i in range(24)]
        allp = loads + own
        for cname, sup in cases.items():
            mo = beam_moment(L_SKID, sup, allp) * DYN
            if mo / sh["S"] > worst[0]:
                worst = (mo / sh["S"], cname)
        d = beam(L_SKID, [0.0, L_SKID], allp, E * sh["I"])
        defl = max(defl, max(abs(v) for v in d.values()))
    return worst, defl


def design(layout, rack):
    arms = arms_on(layout, rack)
    items = point_items(layout, rack)
    conc = sum(a["kg"] for a in arms) + sum(i["kg"] for i in items)
    uniform = LOAD_321[rack] - conc
    per = runner_loads(arms + items, uniform)
    runner = None
    for sh in sorted([s for s in SHAPES if s["name"].startswith("W14")], key=lambda s: s["kg_m"]):
        (stress, case), defl = runner_check(per, sh)
        if stress <= ALLOW and defl <= L_SKID / DEFL:
            runner = (sh, stress, case, defl)
            break
    # Cross members: a pair (or a grillage) under each arm, sized to THETA, no deeper than a
    # W14 (the deck at 0.37 m); merged when within 0.10 m. The runners are at least as deep.
    depth = MAX_DEPTH
    need = max(member_for(a["x"], a["side"], a["mk"], depth)[0]["d"] for a in arms)
    for sh in sorted([s for s in SHAPES if s["name"].startswith("W14") and s["d"] >= need - 1e-9],
                     key=lambda s: s["kg_m"]):
        (stress, case), defl = runner_check(per, sh)
        if stress <= ALLOW and defl <= L_SKID / DEFL:
            runner = (sh, stress, case, defl)
            break
    rsh = runner[0]
    members = []
    for a in arms:
        sh, pairs = member_for(a["x"], a["side"], a["mk"], depth)
        s = a["side"] - 0.10
        for j in range(pairs):
            for y in (a["y"] - s / 2 - 0.3 * j, a["y"] + s / 2 + 0.3 * j):
                members.append({"y": y, "sh": sh, "why": a["name"]})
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
    # Grating supports so that no gap exceeds GRATING_SPAN.
    light = lightest(depth)
    filled = []
    for m in merged:
        if filled:
            gap = m["y"] - filled[-1]["y"]
            k = math.ceil(gap / GRATING_SPAN) - 1
            for j in range(k):
                filled.append({"y": filled[-1]["y"] + gap / (k + 1) * 1, "sh": light,
                               "why": "grating support"})
                gap = m["y"] - filled[-1]["y"]
        filled.append(m)
    rows = []
    rows.append(("runners " + rsh["name"] + ", 2 x 6.058 m", 2 * L_SKID * rsh["kg_m"]))
    by = {}
    for m in filled:
        key = (m["sh"]["name"], "arm" if m["why"] not in ("grating support", "end header") else m["why"])
        by.setdefault(key, [0, 0.0])
        by[key][0] += 1
        by[key][1] += W_SKID * m["sh"]["kg_m"]
    for (name, why), (cnt, kg) in sorted(by.items()):
        label = {"arm": "cross members under arms", "end header": "end headers",
                 "grating support": "grating supports"}[why]
        rows.append(("%s %s, %d x 2.438 m" % (label, name, cnt), kg))
    frame = sum(kg for _, kg in rows)
    rows.append(("stiffeners, cap plates, welds (5 % of members)", frame * WELD_ALLOW))
    plates = sum(a["side"] ** 2 for a in arms)
    area = L_SKID * W_SKID - plates
    rows.append(("walkway grating 19-W-4 1 x 3/16 in, %.1f m2" % area, area * GRATING_KG_M2))
    for name, kg, cnt in FITTINGS:
        rows.append(("%s, %d" % (name, cnt), kg * cnt))
    total = sum(kg for _, kg in rows)
    return {"arms": arms, "items": items, "runner": runner, "members": filled, "rows": rows,
            "total": total, "uniform": uniform, "depth": depth}


# --- the mounting-cost table (R5) ---------------------------------------------------------------

def mount_cost(model, z, where, depth, light):
    ped_kg, col = PEDESTAL[(model, z)]
    side = col + 0.30
    mk = ARM[model][3]
    x = {"over a runner": -RUNNER_OFF, "beside a runner": -RUNNER_OFF + (side - 0.10) / 2,
         "mid-width": 0.0, "at an end": 0.0}[where]
    sh, pairs = member_for(x, side, mk, depth)
    # Extra steel: the arm's members less the grating supports they displace (one per
    # GRATING_SPAN of the length they cover); at an end the header (W12x26) is one of them,
    # upsized if it must be.
    n = 2 * pairs
    covered = side - 0.10 + 0.6 * (pairs - 1)
    displaced = min(n, 1 + int(covered / GRATING_SPAN))
    if where == "at an end":
        hdr = shape("W12x26")
        extra = W_SKID * ((n - 1) * sh["kg_m"] - (displaced - 1) * light["kg_m"]) + \
            W_SKID * max(0.0, sh["kg_m"] - hdr["kg_m"])
    else:
        extra = W_SKID * (n * sh["kg_m"] - displaced * light["kg_m"])
    extra *= 1 + WELD_ALLOW
    return sh, pairs, extra, ped_kg, mount_rotation(sh, x, side, mk) / pairs


BF = {"W14x22": 5.00, "W14x26": 5.03, "W14x30": 6.73, "W14x34": 6.75, "W14x38": 6.77,
      "W14x48": 8.03, "W14x53": 8.06, "W14x61": 10.0, "W14x68": 10.0}  # flange width, in (AISC)
K_PAD = 100e6  # N/m3, subgrade modulus of a compacted gravel pad (ours; 50-200 plausible)


def pad_rocking(runner, mk):
    """Rotation (rad) of the whole skid rocking about its long axis on the pad under Mk:
    on both runners' flanges bearing their whole length, and on six 0.3 m jack feet only."""
    bf = BF[runner["name"]] * 0.0254
    k_runner = K_PAD * bf * L_SKID
    on_runners = mk / (2 * k_runner * RUNNER_OFF ** 2)
    on_jacks = mk / (6 * K_PAD * 0.09 * RUNNER_OFF ** 2)
    return on_runners, on_jacks


def md(out, data):
    a, b = data["a"], data["b"]
    depth = a["depth"]
    light = lightest(depth)
    out.append("<!-- runner -->")
    depth = MAX_DEPTH
    out.append("| Skid | Load kg (321, no generator) | of it on arms, pedestals, feeders | Runner | Worst stress MPa (x%.1f) | Case | Deflection mm (ends, L/%d = %.1f) |" % (DYN, DEFL, L_SKID / DEFL * 1000))
    out.append("|---|---|---|---|---|---|---|")
    for k, d in (("a", a), ("b", b)):
        sh, st, case, defl = d["runner"]
        out.append("| %s | %.1f | %.1f | %s (%.1f kg/m, d %.0f mm) | %.0f of %.0f | %s | %.1f |" % (
            k, LOAD_321[k], LOAD_321[k] - d["uniform"], sh["name"], sh["kg_m"], sh["d"] * 1000,
            st / 1e6, ALLOW / 1e6, case, defl * 1000))
    out.append("")
    out.append("<!-- arms -->")
    out.append("| Skid | Arm | Model | x from centre line m (+ away from lane) | y m | Pedestal plate m | Mk kN m | Members (a pair unless said) | Rotation mrad |")
    out.append("|---|---|---|---|---|---|---|---|---|")
    for k, d in (("a", a), ("b", b)):
        for arm in d["arms"]:
            sh, pairs = member_for(arm["x"], arm["side"], arm["mk"], depth)
            out.append("| %s | %s | %s | %+.3f | %+.3f | %.2f | %.2f | %s%s | %.3f |" % (
                k, arm["name"], arm["model"], arm["x"], arm["y"], arm["side"], arm["mk"] / 1000,
                "%d pairs " % pairs if pairs > 1 else "", sh["name"],
                mount_rotation(sh, arm["x"], arm["side"], arm["mk"]) / pairs * 1000))
    out.append("")
    out.append("<!-- mass -->")
    out.append("| Item | Skid a kg | Skid b kg |")
    out.append("|---|---|---|")
    names = []
    for r in a["rows"] + b["rows"]:
        if r[0] not in names:
            names.append(r[0])
    da, db = dict(a["rows"]), dict(b["rows"])
    for n in names:
        out.append("| %s | %s | %s |" % (n, "%.1f" % da[n] if n in da else "-", "%.1f" % db[n] if n in db else "-"))
    out.append("| **skid total** | **%.1f** | **%.1f** |" % (a["total"], b["total"]))
    out.append("| run 321: flat rack 2,890 + W10x33 skids 750 + sub-frame 250 | %.1f | %.1f |" % (PLATFORM_321, PLATFORM_321))
    out.append("| **change a skid** | **%+.1f** | **%+.1f** |" % (a["total"] - PLATFORM_321, b["total"] - PLATFORM_321))
    out.append("")
    out.append("<!-- cost -->")
    out.append("| Arm (base z) | Mk kN m | Pedestal kg (321) | Over a runner: members, extra kg | Beside a runner (bolt line on it) | Mid-width | At an end (mid-width) |")
    out.append("|---|---|---|---|---|---|---|")
    for model, z in [("kr210_r2700_2", 1.20), ("kr20_r1810_2", 1.10), ("kr20_r1810_2", 0.65),
                     ("kr20_r1810_2", 0.45), ("kr10_r1100_2", 0.85)]:
        cells = []
        ped = None
        for where in ("over a runner", "beside a runner", "mid-width", "at an end"):
            sh, pairs, extra, ped, rot = mount_cost(model, z, where, depth, light)
            cells.append("%s%s, %.0f" % ("%d pairs " % pairs if pairs > 1 else "", sh["name"], extra))
        out.append("| %s (%.2f) | %.2f | %.0f | %s |" % (model, z, ARM[model][3] / 1000, ped, " | ".join(cells)))
    out.append("")
    out.append("<!-- pad -->")
    out.append("| Arm | Mk kN m | Skid on its runners' flanges, mrad | Skid on six jack feet only, mrad |")
    out.append("|---|---|---|---|")
    for model in ("kr210_r2700_2", "kr20_r1810_2", "kr10_r1100_2"):
        r, j = pad_rocking(a["runner"][0], ARM[model][3])
        out.append("| %s | %.2f | %.3f | %.3f |" % (model, ARM[model][3] / 1000, r * 1000, j * 1000))
    out.append("")
    out.append("<!-- road -->")
    out.append("| Case | kg | lb | vs 80,000 lb |")
    out.append("|---|---|---|---|")
    trailer = 19610 / 2.20462  # Landoll 440-53' (published, 321)
    tractor = 8000.0           # ours (321)
    for name, kg in [("skid a + its load", LOAD_321["a"] + a["total"]),
                     ("skid b + its load", LOAD_321["b"] + b["total"]),
                     ("both skids", LOAD_321["a"] + LOAD_321["b"] + a["total"] + b["total"])]:
        gross = kg + trailer + tractor
        out.append("| %s on a Landoll 440-53' | %.0f (gross %.0f) | %.0f | %+.0f |" % (
            name, kg, gross, gross * 2.20462, gross * 2.20462 - 80000))
    one = 80000 / 2.20462 - trailer - tractor
    out.append("| one truck for both: the pair at most | %.0f (%.0f a skid with its load) | | |" % (one, one / 2))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--layout", default=LAYOUT)
    ap.add_argument("--check", default=None, help="README whose tables must match")
    ap.add_argument("--theta", type=float, default=None, help="skid share of base rotation, mrad")
    a = ap.parse_args()
    layout = json.load(open(a.layout))
    if a.theta is not None:
        global THETA
        THETA = a.theta / 1000.0
    data = {k: design(layout, k) for k in ("a", "b")}
    out = md([], data)
    text = "\n".join(out)
    if a.check:
        readme = open(a.check).read()
        missing = [blk for blk in text.split("\n\n") if blk.strip() and blk.strip() not in readme]
        if missing:
            print(text)
            sys.exit("README tables differ from skid.py: %d of %d blocks" % (len(missing), len(text.split("\n\n"))))
        print("skid a %.1f kg, skid b %.1f kg; README tables: match" % (data["a"]["total"], data["b"]["total"]))
        return
    print(text)


if __name__ == "__main__":
    main()
