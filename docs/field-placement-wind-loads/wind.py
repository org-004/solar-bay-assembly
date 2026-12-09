#!/usr/bin/env python3
"""Wind on the carried bay from published coefficients (task 437). Standard library only.

    python3 -I docs/field-placement-wind-loads/wind.py          # print every table
    python3 -I docs/field-placement-wind-loads/wind.py --check  # print, then compare the headline
                                                                 # figures with README.md's; exit 0 if equal

Reruns 415's wind arithmetic (docs/field-placement-fault-causes/derive.py, branch
org/415-find-what-makes-placing-a, eb5730b) with the coefficient, gust and dynamic ranges of
README.md R1-R3. Every input is labelled: pub (README.md source table, with page or figure),
lib (the org's library), 415 (415's derive.py), ours (an assumption, reason in README.md).
"""
import math
import sys

G = 9.81
RHO = 1.20                       # kg/m3 (415)
Z0 = 0.03                        # m, open ground (415; site-weather 356)
BAY_L, BAY_W = 10.616, 2.382     # m (lib: parts.md)
BAY_A = BAY_L * BAY_W
BAY_M = 410.0                    # kg (lib)
W_BAY = BAY_M * G
EI = 4.18e5                      # N m2, tube 124 x 3.0 (lib: field.md)
OVERHANG = 3.02                  # m, grip to the bay's end (lib: rover.md)
GRIP_Y = (3.020, 7.596)          # m from the bay's end (lib: rover.md)
SIDE_DEPTH = 0.20                # m, the bay seen edge-on (415, ours)
CRADLE_Z_LIMIT = 3000.0          # N (lib: placement.md)
Z_TIGHTEST = 2996.0              # N, tightest Z6 peak over the ten sweeps (lib: program.md)
CAPTURE = 0.5                    # mm, bare joint (lib: field.md)
GUSTS = (8, 10, 12, 15)          # m/s, 3-s gust at 10 m (site record, 356)
HEIGHTS = (1.5, 1.8, 2.5)        # m

# ---- R2: gust model -------------------------------------------------------------------------
KP_EN = 3.5                      # pub: EN 1991-1-4 eq. (4.8): qp = (1 + 7 Iv) qm, i.e. peak factor 3.5
LT, ZT = 300.0, 200.0            # pub: EN 1991-1-4 Annex B eq. (B.1)
ZMIN_EN = 2.0                    # pub: EN 1991-1-4 Table 4.1, category II (z0 0.05); Iv and L held below it
IEC_A, IEC_B = 12.0, 0.12        # pub: IEC 61400-1 ed.3 Annex B eq. (B.4) coherence
SIGW_SIGU = 0.5                  # pub: IEC 61400-1 ed.3 Table B.1 (sigma_3 = 0.5 sigma_1)

# ---- R1: adopted coefficients (README.md R1) ------------------------------------------------
# Normal force on the peak gust's q at the bay's height (+ down, - up), net over the bay.
CN = {
    # posture: (down range, up range), each (low, high) magnitude
    "0 deg, wind across": ((0.20, 0.65), (0.50, 0.85)),
    "+/-5 deg, wind across": ((0.40, 0.85), (0.70, 0.95)),
    "0 deg, wind along": ((0.35, 0.65), (0.35, 0.65)),
    "0 deg, wind at 45 deg": ((0.20, 0.65), (0.50, 0.85)),
}
# Local normal force on the overhang at the bay's end (the joint end), wind along the bay
CN_END_ALONG_WINDWARD = (0.61, 0.92)   # pub: ASCE 7 Fig. 27.3-7 zones 0-h and h-2h, x G 0.85
CN_END_ALONG_LEEWARD = (0.26, 0.51)    # pub: same, zone > 2h, x G 0.85
CP_E_OVER_C = (0.10, 0.25)             # pub: ASCE 7 Fig. 27.3-4 halves; EN 1991-1-4 7.3(6) d/4; ESDU 70015
TUBE_MOMENT_FACTOR = 1.40              # pub: Chowdhury, Sauder, Banks 2022, Fig. 9 (torque tube, 0 deg)
CF_EDGE = 0.9                          # pub: EN 1991-1-4 Fig. 7.23, d/b >= 5 (rectangular section)
CFR = (0.01, 0.02)                     # pub: EN 1991-1-4 Table 7.10 (smooth / rough)
C_LALPHA_2D = 2 * math.pi              # pub: ESDU 70015 via Zaracho 2025 p. 14 (C_FN ~ 2 pi alpha, alpha < 10 deg)

# ---- R3: dynamics ---------------------------------------------------------------------------
MODES = {  # name: (Hz, damping ratio, basis)
    "across sway/roll (masts, tyres)": (1.27, 0.031, "lib: rover.md 1.27 Hz; zeta 0.031 loaded mast (235)"),
    "bounce": (3.94, 0.031, "lib: rover.md 3.94 Hz; zeta as above"),
    "bay bending, grips clamped": (6.40, 0.012, "lib: rover.md 6.40 Hz; zeta 0.012 lib lower bound"),
}
URED_STABLE = 4.0          # pub: Zaracho 2025 p. 127: U_h/(f0 b) <= 4 for reliable stability
URED_MEASURED = (3.1, 6.7)  # pub: Zaracho 2025 Tables 3.2 and 4.2 (5-20 deg tilt), U_cr/(f0 b)
ST_CHORD = 0.16            # pub: Chen and Fang 1996 via Zaracho 2025 p. 14 (5-90 deg; Re-sensitive below 5)

LOG10 = math.log(10 / Z0)


def iv(z, zmin=0.0):
    return 1.0 / math.log(max(z, zmin) / Z0)


def gust_ratio(z, zmin=0.0):
    """Peak gust at z over the peak gust at 10 m, both EN 1991-1-4 (4.8) peaks of a log-law mean."""
    mean = math.log(max(z, zmin) / Z0) / LOG10
    return mean * math.sqrt(1 + 2 * KP_EN * iv(z, zmin)) / math.sqrt(1 + 2 * KP_EN * iv(10))


def ratio_415(z):
    return math.log(z / Z0) / LOG10


def mean_at(v10g, z):
    return v10g / math.sqrt(1 + 2 * KP_EN * iv(10)) * math.log(z / Z0) / LOG10


def l_en(z):
    a = 0.67 + 0.05 * math.log(Z0)
    return LT * (max(z, ZMIN_EN) / ZT) ** a


def l_iec(z):
    return 8.1 * 0.7 * z          # Lu = 8.1 Lambda1, Lambda1 = 0.7 z below 60 m


def b2(b, h, L):
    return 1.0 / (1 + 0.9 * ((b + h) / L) ** 0.63)   # EN 1991-1-4 (B.3)


def cs_size(b, h, L, z):
    i = iv(z)
    return (1 + 2 * KP_EN * i * math.sqrt(b2(b, h, L))) / (1 + 2 * KP_EN * i)


def en_r(eta):
    return 1.0 if eta == 0 else 1 / eta - (1 - math.exp(-2 * eta)) / (2 * eta * eta)


def cscd(b, h, L, z, vm, n, zeta):
    """EN 1991-1-4 (6.2), (6.3), Annex B: returns (cs, cd, R2); cd is the dynamic factor of (6.3)."""
    i = iv(z)
    fl = n * L / vm
    sl = 6.8 * fl / (1 + 10.2 * fl) ** (5 / 3)
    r2 = math.pi ** 2 / (2 * 2 * math.pi * zeta) * sl * en_r(4.6 * h / L * fl) * en_r(4.6 * b / L * fl)
    bb = b2(b, h, L)
    nu = max(n * math.sqrt(r2 / (bb + r2)), 0.08)
    x = math.sqrt(2 * math.log(nu * 600))
    kp = max(x + 0.6 / x, 3.0)
    return (cs_size(b, h, L, z), (1 + 2 * kp * i * math.sqrt(bb + r2)) / (1 + 2 * KP_EN * i * math.sqrt(bb)), r2)


def tip_mm(w):
    return w * OVERHANG ** 4 / (8 * EI) * 1e3


def r2_tables(out):
    out.append("== R2: gust at the bay's height (EN 1991-1-4 4.4-4.5 and Annex B; IEC 61400-1 Annex B) ==")
    out.append(f"z0 {Z0} m. At 10 m: Iv {iv(10):.3f}, peak/mean {math.sqrt(1 + 7 * iv(10)):.3f}")
    out.append("  z m | Iv    | peak/mean | gust(z)/gust(10m) | 415 used | EN with zmin 2 m | L_EN m | L_IEC m")
    for z in HEIGHTS:
        out.append(f"  {z:3.1f} | {iv(z):.3f} | {math.sqrt(1 + 7 * iv(z)):.3f}     | {gust_ratio(z):.3f}             "
                   f"| {ratio_415(z):.3f}    | {gust_ratio(z, ZMIN_EN):.3f}            | {l_en(z):5.1f}  | {l_iec(z):5.1f}")
    z = 1.8
    out.append(f"  q at 1.8 m is ({gust_ratio(z):.3f}/{ratio_415(z):.3f})^2 = {(gust_ratio(z)/ratio_415(z))**2:.2f} x 415's")
    out.append("Site record (356) at the bay (1.8 m): 3-s gust at 10 m -> peak gust at 1.8 m, mean at 1.8 m")
    for v in GUSTS:
        out.append(f"  {v:>2} m/s -> peak {v * gust_ratio(1.8):5.2f} m/s (415: {v * ratio_415(1.8):5.2f}), "
                   f"mean {mean_at(v, 1.8):5.2f} m/s; sigma_u {iv(1.8) * mean_at(v, 1.8):.2f}, "
                   f"sigma_w {SIGW_SIGU * iv(1.8) * mean_at(v, 1.8):.2f} m/s")
    out.append("Coherence along the bay (IEC 61400-1 (B.4), Lc = 8.1 x 0.7 z), mean wind of a 12 m/s gust:")
    vm = mean_at(12, 1.8)
    lc = l_iec(1.8)
    for n in (0.05, 0.2, 0.5, 1.27):
        c = [math.exp(-IEC_A * math.sqrt((n * r / vm) ** 2 + (IEC_B * r / lc) ** 2)) for r in (2.382, 5.308, 10.616)]
        out.append(f"  {n:4.2f} Hz: coh at 2.38 / 5.31 / 10.62 m = {c[0]:.2f} / {c[1]:.2f} / {c[2]:.2f}")
    # net and antisymmetric (twist) shares of a u-driven line load, Kaimal (IEC) spectrum
    sym, anti, full = 0.0, 0.0, 0.0
    lu = l_iec(1.8)
    nn = 4000
    for k in range(1, nn + 1):
        n = 10 ** (-3 + 4.0 * k / nn)            # 0.001-10 Hz, log steps
        dn = n * math.log(10) * 4.0 / nn
        s = 4 * lu / vm / (1 + 6 * n * lu / vm) ** (5 / 3)
        h = BAY_L / 2
        m = 40
        jh = jx = 0.0                            # within one half, across halves
        for i in range(m):
            for j in range(m):
                y1 = (i + 0.5) * h / m
                y2 = (j + 0.5) * h / m
                jh += math.exp(-IEC_A * math.sqrt((n * abs(y1 - y2) / vm) ** 2 + (IEC_B * abs(y1 - y2) / lc) ** 2))
                d = h + y2 - y1
                jx += math.exp(-IEC_A * math.sqrt((n * d / vm) ** 2 + (IEC_B * d / lc) ** 2))
        jh /= m * m
        jx /= m * m
        sym += s * (2 * jh + 2 * jx) / 4 * dn
        anti += s * (2 * jh - 2 * jx) / 4 * dn
        full += s * dn
    out.append(f"  u-driven line load over 10.6 m: sigma(net)/sigma(coherent) {math.sqrt(sym / full):.2f}; "
               f"sigma(half A - half B)/2 over sigma(coherent) {math.sqrt(anti / full):.2f}")
    out.append(f"  size factor cs (EN (6.2)) on the whole bay: L_EN {cs_size(BAY_L, BAY_W, l_en(1.8), 1.8):.2f}, "
               f"L_IEC {cs_size(BAY_L, BAY_W, l_iec(1.8), 1.8):.2f}; on one overhang (3.02 x 2.38 m): "
               f"{cs_size(OVERHANG, BAY_W, l_en(1.8), 1.8):.2f} / {cs_size(OVERHANG, BAY_W, l_iec(1.8), 1.8):.2f}")
    return {"gust_ratio_1.8": gust_ratio(1.8)}


def r1_check(out):
    out.append("\n== R1: cross-checks of the adopted coefficients ==")
    # quasi-steady normal force from vertical gusts, finite span (Prandtl lifting line)
    for span, chord, name in ((BAY_L, BAY_W, "wind across"), (BAY_W, BAY_L, "wind along")):
        ar = span / chord
        cla = C_LALPHA_2D * ar / (ar + 2)
        i = iv(1.8)
        cn = cla * KP_EN * SIGW_SIGU * i / (1 + 7 * i)
        out.append(f"  quasi-steady, {name}: aspect {ar:.2f}, dCn/dalpha {cla:.2f}/rad, sigma_alpha "
                   f"{math.degrees(SIGW_SIGU * i):.1f} deg, peak Cn on peak q = {cn:.2f} (2-D slope: "
                   f"{C_LALPHA_2D * KP_EN * SIGW_SIGU * i / (1 + 7 * i):.2f})")
    # EN 1991-1-4 Table 7.6 with blockage under the bay (rover body, masts)
    phi_x = (5.20 * 0.70 + 2 * 0.20 * 0.90) / (BAY_L * 1.65)
    phi_y = (1.40 * 0.70 + 0.20 * 0.90) / (BAY_W * 1.65)
    for name, phi in (("across", phi_x), ("along", phi_y)):
        out.append(f"  blockage under the bay, wind {name}: phi {phi:.2f}; EN Table 7.6 cf min 0 deg "
                   f"{-0.5 - 0.8 * phi:+.2f}, 5 deg {-0.7 - 0.7 * phi:+.2f}; max +0.2 / +0.4")
    # ASCE 7 Fig. 27.3-4 (0 deg, 7.5 deg) and 27.3-7 (along), G = 0.85
    gg = 0.85
    asce0 = {"A clear": (1.2, 0.3), "B clear": (-1.1, -0.1), "A obstructed": (-0.5, -1.2), "B obstructed": (-1.1, -0.6)}
    asce75 = {"A clear": (-0.6, -1.0), "B clear": (-1.4, 0.0), "A obstructed": (-1.0, -1.5), "B obstructed": (-1.7, -0.8)}
    for k in asce0:
        w0, l0 = asce0[k]
        w5 = w0 + (asce75[k][0] - w0) * 5 / 7.5
        l5 = l0 + (asce75[k][1] - l0) * 5 / 7.5
        e0 = 0.25 * (w0 - l0) / (w0 + l0)
        out.append(f"  ASCE 7 0 deg {k:12s}: G Cn {gg * (w0 + l0) / 2:+.2f}, centre of pressure {e0:+.2f} c "
                   f"windward of the axis; at 5 deg (interpolated) G Cn {gg * (w5 + l5) / 2:+.2f}")
    zones = ((0, 1.8, 0.8, 1.2), (1.8, 3.6, 0.6, 0.9), (3.6, BAY_L, 0.3, 0.6))
    for col, name in ((2, "clear"), (3, "obstructed")):
        a = sum((z[1] - z[0]) * z[col] for z in zones)
        m = sum((z[1] - z[0]) * z[col] * (z[0] + z[1]) / 2 for z in zones)
        end = sum(max(0, min(z[1], OVERHANG) - z[0]) * z[col] for z in zones) / OVERHANG
        x = m / a
        share = (GRIP_Y[1] - x) / (GRIP_Y[1] - GRIP_Y[0])
        out.append(f"  ASCE 7 along ({name}): G Cn {gg * a / BAY_L:.2f} overall, windward end {gg * end:.2f}, "
                   f"leeward end {gg * zones[2][col]:.2f}; centre {x:.2f} m from the windward end -> windward cradle "
                   f"takes {share:.2f}")
    return {"phi_across": phi_x}


def r3_tables(out):
    out.append("\n== R3: dynamic response ==")
    out.append("Torsional galloping (Zaracho 2025): reduced speed U_h/(f0 b) at the bay, b = 2.382 m")
    f0 = MODES["across sway/roll (masts, tyres)"][0]
    for v in GUSTS + (17.5, 20.3):
        ur = mean_at(v, 1.8) / (f0 * BAY_W)
        out.append(f"  gust {v:>4} m/s: mean at 1.8 m {mean_at(v, 1.8):5.2f} m/s, U_red {ur:.2f} "
                   f"(stable criterion <= {URED_STABLE}, lowest measured onset {URED_MEASURED[0]})")
    v_onset = URED_MEASURED[0] * f0 * BAY_W
    v_crit = URED_STABLE * f0 * BAY_W
    to10 = lambda vm: vm / (math.log(1.8 / Z0) / LOG10) * math.sqrt(1 + 7 * iv(10))
    out.append(f"  U_red 4 at a {to10(v_crit):.1f} m/s gust (10 m); lowest measured onset 3.1 at {to10(v_onset):.1f} m/s; "
               f"rover rolls over at 17.5-20.3 (lib)")
    out.append(f"Vortex shedding (St on chord {ST_CHORD}): shedding at f0 = {f0} Hz needs a mean of "
               f"{f0 * BAY_W / ST_CHORD:.1f} m/s at 1.8 m ({to10(f0 * BAY_W / ST_CHORD):.1f} m/s gust); "
               f"bounce 3.94 Hz: {to10(3.94 * BAY_W / ST_CHORD):.1f} m/s gust")
    out.append("Buffeting, EN 1991-1-4 (6.3) and Annex B: dynamic factor cd on the quasi-static peak (L_EN / L_IEC)")
    amp = 0.0
    for name, (n, zeta, basis) in MODES.items():
        cells = []
        for v in (8, 12, 15):
            vm = mean_at(v, 1.8)
            for L in (l_en(1.8), l_iec(1.8)):
                cs, cd, r2 = cscd(BAY_L, BAY_W, L, 1.8, vm, n, zeta)
                amp = max(amp, cd)
                cells.append(f"{cd:.3f}")
        out.append(f"  {name:32s} {n:4.2f} Hz zeta {zeta}: gust 8: {cells[0]}/{cells[1]}, 12: {cells[2]}/{cells[3]}, "
                   f"15: {cells[4]}/{cells[5]}  ({basis})")
    out.append(f"  largest dynamic factor {amp:.3f} (applied below as x max(1, cd))")
    return {"amp": amp, "gallop_gust": to10(v_crit)}


def r4_tables(out, amp):
    out.append("\n== R4: 415's wind arithmetic with R1-R3's ranges (gust = 3-s gust at 10 m) ==")
    gr = gust_ratio(1.8)
    cs_net = (cs_size(BAY_L, BAY_W, l_iec(1.8), 1.8), cs_size(BAY_L, BAY_W, l_en(1.8), 1.8))
    cs_end = (cs_size(OVERHANG, BAY_W, l_iec(1.8), 1.8), cs_size(OVERHANG, BAY_W, l_en(1.8), 1.8))
    out.append(f"peak q at 1.8 m = 0.5 rho (gust x {gr:.3f})^2; size factor net {cs_net[0]:.2f}-{cs_net[1]:.2f}, "
               f"overhang {cs_end[0]:.2f}-{cs_end[1]:.2f}; dynamic x {amp:.3f}")
    static = W_BAY / 2
    res = {}

    def q(v, z=1.8):
        return 0.5 * RHO * (v * gust_ratio(z)) ** 2

    rows = []
    for name, (down, up) in CN.items():
        for v in (8, 10, 12):
            qq = q(v)
            dn = [qq * BAY_A * c * s * amp / 2 for c, s in zip(down, cs_net)]
            upf = [qq * BAY_A * c * s * amp / 2 for c, s in zip(up, cs_net)]
            if "along" in name:
                # windward cradle takes the larger share (ASCE 7 Fig. 27.3-7 zones): 0.67-0.75
                dn = [2 * d * sh for d, sh in zip(dn, (0.67, 0.75))]
                upf = [2 * d * sh for d, sh in zip(upf, (0.67, 0.75))]
                cn_end = CN_END_ALONG_WINDWARD
            else:
                cn_end = (max(down[0], up[0]), max(down[1], up[1]))   # the larger of the up and down peaks
            tip = [tip_mm(qq * c * s * amp * BAY_W) for c, s in zip(cn_end, cs_end)]
            roll = (0.0, 0.0) if "along" in name else (
                qq * BAY_A * max(up[0], down[0]) * cs_net[0] * amp * CP_E_OVER_C[0] * BAY_W,
                qq * BAY_A * max(up[1], down[1]) * cs_net[1] * amp * CP_E_OVER_C[1] * TUBE_MOMENT_FACTOR * BAY_W)
            if "45" in name:   # ours: envelope of wind across and wind along (windward end)
                ac = next(r for r in rows if r[0] == "0 deg, wind across" and r[1] == v)
                al = next(r for r in rows if r[0] == "0 deg, wind along" and r[1] == v)
                dn = [max(x, y) for x, y in zip(ac[2], al[2])]
                upf = [max(x, y) for x, y in zip(ac[3], al[3])]
                tip = [max(x, y) for x, y in zip(ac[4], al[4])]
                roll = ac[5]
            rows.append((name, v, dn, upf, tip, roll))
    out.append("  posture                 | gust | cradle + down N | cradle - up N  | end of overhang mm | roll N m")
    for name, v, dn, upf, tip, roll in rows:
        out.append(f"  {name:23s} | {v:>4} | {dn[0]:5.0f} - {dn[1]:5.0f}   | {upf[0]:5.0f} - {upf[1]:5.0f}  | "
                   f"{tip[0]:5.2f} - {tip[1]:5.2f}      | {roll[0]:4.0f} - {roll[1]:4.0f}")
        res[(name, v)] = (dn, upf, tip)
    out.append("  415 (Cn 0.3-1.0, q at 0.705 x gust, no size factor), 8/10/12 m/s: cradle 72-241 / 113-377 / 163-543 N; "
               "end 0.34-1.13 / 0.53-1.76 / 0.76-2.54 mm")
    # gusts at which the limits are lost
    out.append("\n  gust (10 m) at which a limit is lost     | 0 deg across | +/-5 deg across | 0 deg along, end upwind | "
               "0 deg along, end downwind | 415")

    def solve(per_q, target):
        # per_q: value at q = 1 Pa; find gust where per_q * q = target
        qq = target / per_q
        return math.sqrt(2 * qq / RHO) / gust_ratio(1.8)

    def cap_gusts(cn_end):
        return [solve(tip_mm(c * s * amp * BAY_W), CAPTURE) for c, s in zip(cn_end, cs_end)]

    def z_gusts(name, margin):
        down = CN[name][0]
        sh = (0.67, 0.75) if "along" in name else (0.5, 0.5)
        return [solve(BAY_A * c * s * amp * h, margin) for c, s, h in zip(down, cs_net, sh)]

    cap = {
        "0": cap_gusts((0.50, 0.85)),
        "5": cap_gusts((0.70, 0.95)),
        "aw": cap_gusts(CN_END_ALONG_WINDWARD),
        "al": cap_gusts(CN_END_ALONG_LEEWARD),
    }
    fmt = lambda g: f"{max(g):4.1f} - {min(g):4.1f}"
    out.append(f"  end moves +/-{CAPTURE} mm (bare joint)              | {fmt(cap['0'])}  | {fmt(cap['5'])}     | "
               f"{fmt(cap['aw'])}             | {fmt(cap['al'])}               | 9.7 - 5.3")
    m4 = {k: z_gusts(k, CRADLE_Z_LIMIT - Z_TIGHTEST) for k in ("0 deg, wind across", "+/-5 deg, wind across", "0 deg, wind along")}
    mh = {k: z_gusts(k, CRADLE_Z_LIMIT - static) for k in ("0 deg, wind across", "+/-5 deg, wind across", "0 deg, wind along")}
    out.append(f"  tightest cradle margin 4 N (Z6 2,996/3,000) | {fmt(m4['0 deg, wind across'])}  | "
               f"{fmt(m4['+/-5 deg, wind across'])}     | {fmt(m4['0 deg, wind along'])}             | (same)                    | not given")
    out.append(f"  static headroom {CRADLE_Z_LIMIT - static:.0f} N a cradle            | {fmt(mh['0 deg, wind across'])}  | "
               f"{fmt(mh['+/-5 deg, wind across'])}     | {fmt(mh['0 deg, wind along'])}             | (same)                    | 29.6 - 16.2")
    # across-mast drag
    out.append("\n  drag (q x area x coefficient), 12 m/s gust, per mast at the hand-over's 206/640/2,167 kN/m:")
    qq = q(12)
    for name, face, fric in (("wind across", BAY_L * SIDE_DEPTH, 2 * BAY_A), ("wind along", BAY_W * SIDE_DEPTH, 2 * BAY_A)):
        d = [qq * (CF_EDGE * face + c * fric) * amp for c in CFR]
        mm = [d[1] / 2 / k * 1e3 for k in (206e3, 640e3, 2167e3)]
        out.append(f"    {name}: {d[0]:4.0f}-{d[1]:4.0f} N (415, wind across: {0.5 * RHO * (12 * 0.705) ** 2 * BAY_L * SIDE_DEPTH * 2.0:.0f} N), "
                   f"mast moves up to {mm[0]:.2f}/{mm[1]:.2f}/{mm[2]:.2f} mm")
    # posture ranking
    out.append("\n  posture ranking at a 12 m/s gust (largest end motion at the joint end, largest cradle down-force):")
    hs = []
    for z in HEIGHTS:
        f = (gust_ratio(z) / gust_ratio(1.8)) ** 2
        fe = (gust_ratio(z, ZMIN_EN) / gust_ratio(1.8, ZMIN_EN)) ** 2
        hs.append(f"{z} m x{f:.2f} (EN with zmin: x{fe:.2f})")
    out.append("    height: loads scale " + ", ".join(hs))
    post = [
        ("flat 0 deg, wind along the bay, joint end downwind", res[("0 deg, wind along", 12)], cap["al"]),
        ("flat 0 deg, wind across", res[("0 deg, wind across", 12)], cap["0"]),
        ("flat 0 deg, wind along the bay, joint end upwind", res[("0 deg, wind along", 12)], cap["aw"]),
        ("tilted 5 deg, wind across", res[("+/-5 deg, wind across", 12)], cap["5"]),
    ]
    for name, (dn, upf, tip), cg in post:
        if "downwind" in name:
            tip = [tip_mm(q(12) * c * s * amp * BAY_W) for c, s in zip(CN_END_ALONG_LEEWARD, cs_end)]
            dn = [d * (1 - sh) / sh for d, sh in zip(dn, (0.67, 0.75))]   # the leeward cradle at the joint end
        out.append(f"    {name:52s}: joint-end cradle down {dn[0]:4.0f}-{dn[1]:4.0f} N, joint end {tip[0]:.2f}-{tip[1]:.2f} mm, "
                   f"capture lost at {max(cg):.1f}-{min(cg):.1f} m/s")
    out.append("    + mast and roll: the 1.27 Hz across mode stays below galloping onset to the roll-over gust in every posture (R3)")
    return {"cap0": cap["0"], "cap5": cap["5"], "capaw": cap["aw"], "capal": cap["al"], "m4": m4, "mh": mh, "res": res}


# Headline figures README.md quotes; --check fails if the arithmetic no longer gives them.
EXPECTED = {
    "gust ratio at 1.8 m": 0.781,
    "capture lost, 0 deg across (high-low)": (7.1, 5.3),
    "capture lost, 5 deg across": (6.0, 5.0),
    "capture lost, along, end upwind": (6.4, 5.1),
    "capture lost, along, end downwind": (9.8, 6.8),
    "cradle down 12 m/s, 0 deg across": (114, 404),
    "cradle up 12 m/s, 0 deg across": (286, 528),
    "end 12 m/s, 0 deg across": (1.43, 2.59),
    "largest dynamic factor": 1.059,
    "galloping U_red 4 at gust": 25.5,
}


def main():
    out = []
    a = r2_tables(out)
    r1_check(out)
    d = r3_tables(out)
    r = r4_tables(out, max(1.0, d["amp"]))
    print("\n".join(out))
    if "--check" not in sys.argv:
        return 0
    got = {
        "gust ratio at 1.8 m": round(a["gust_ratio_1.8"], 3),
        "capture lost, 0 deg across (high-low)": tuple(round(x, 1) for x in r["cap0"]),
        "capture lost, 5 deg across": tuple(round(x, 1) for x in r["cap5"]),
        "capture lost, along, end upwind": tuple(round(x, 1) for x in r["capaw"]),
        "capture lost, along, end downwind": tuple(round(x, 1) for x in r["capal"]),
        "cradle down 12 m/s, 0 deg across": tuple(round(x) for x in r["res"][("0 deg, wind across", 12)][0]),
        "cradle up 12 m/s, 0 deg across": tuple(round(x) for x in r["res"][("0 deg, wind across", 12)][1]),
        "end 12 m/s, 0 deg across": tuple(round(x, 2) for x in r["res"][("0 deg, wind across", 12)][2]),
        "largest dynamic factor": round(d["amp"], 3),
        "galloping U_red 4 at gust": round(d["gallop_gust"], 1),
    }
    bad = 0
    print("\n== --check: headline figures against README.md ==")
    for k, v in EXPECTED.items():
        ok = got[k] == v
        bad += not ok
        print(f"  {'ok  ' if ok else 'DIFF'} {k}: {got[k]}" + ("" if ok else f" (README: {v})"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
