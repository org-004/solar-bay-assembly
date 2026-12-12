#!/usr/bin/env python3
"""The 790 mm span module rail (task 287): its strength checks, grip, mass and line figures.

Stdlib only. `python3 -I rail.py` prints the tables the README quotes; `--svg PATH` writes the
drawing. Units: mm, N, MPa, kg. Tags: P published (source in README), D derived here, E estimate.
X across the tube (along the rail), Y along the tube, Z up from the tube's axis.
"""

import math
import sys

# ---------------------------------------------------------------- inputs (tag)
E_STEEL = 210000.0  # P EN 1993-1-1 3.2.6
NU = 0.3  # P EN 1993-1-1 3.2.6
RHO_STEEL = 7.85e-6  # P kg/mm^3, EN 1991-1-1 table A.4
FY, FU = 350.0, 420.0  # P S350GD+Z275, EN 10346 (EN 1993-1-3 table 3.1b): rail, saddle plate, strap
GAMMA_M0, GAMMA_M2 = 1.00, 1.25  # P EN 1993-1-3 2(3) recommended values
TUBE_R, TUBE_FY = 62.0, 290.0  # P tube 124 OD; A500 grade B yield (parts.md)
P_UP = 1621.0  # P/D uplift a fastener at -2,400 Pa test load (282; parts.md)
MOD_AREA = 2.382 * 1.134  # P m^2 (parts.md)
PA_DOWN = 2800.0  # P +2,800 Pa test load (= 1.5 x design), CS manual v3.3 (parts.md)
P_DOWN = PA_DOWN * MOD_AREA / 4.0  # D a fastener (clip) in downforce
SHEAR = 190.0  # D/E shear a fastener, upper bound (282)
X_790, X_400 = 395.0, 200.0  # P half spans
Y_HOLE = 24.0  # D hole rows 1,096 apart, rails 1,144: (1144 - 1096) / 2
STRAP_PRELOAD = 11.0e3  # D M8 preload, run 265 (parts.md)
STRAP_AT_PIN = 4.2e3  # D band tension at each strap pin after capstan loss, run 265
RIVET_TENS = (
    1600 * 4.448
)  # P ABP-4U8 400 stainless min tensile 1,600 lbf (Howmet Auto-Bulb brochure)
RIVET_HEAD = 0.512 * 25.4  # P head diameter B nom 0.512 in
RIVET_BODY = 0.260 * 25.4  # P body A max 0.260 in
GRIP = {"ABP-4U8-M4": (3.8, 5.8), "ABP-4U8-M6": (5.8, 7.8), "ABP-4U8-M7": (6.8, 8.8)}  # P brochure

# ---------------------------------------------------------------- the design (ours)
T = 2.5  # sheet, S350GD+Z275
TOP_W, DEPTH, FOOT = 100.0, 80.0, 10.0  # hat as today: top, overall depth, feet
Z_TOP = 124.0  # P/ours: rail top above the axis, unchanged (bay/bay_hardware.h)
Z_FOOT = Z_TOP - DEPTH  # 44
LENGTH = 850.0  # rail across the tube
R_SEAT = 62.5  # saddle plate inner radius (as today's saddle)
R_CUT = R_SEAT + T  # webs cut to the plate's outer radius
X_E = math.sqrt(R_CUT**2 - Z_FOOT**2)  # where the cut meets the feet: the box ends
PLATE_FLAT = 15.0  # saddle plate turned out under each foot
SLOT_X, SLOT_Y = 7.0, 9.0  # rail slots (4 at +/-395, 4 at +/-200; Y = +/-24)
X_PIN = 66.0  # strap pins on the webs, ours: tube r 62 + strap 2.5 + 1.5
PIN_D, PIN_E1 = 8.0, 20.0  # E strap pin diameter, end distance in the web
STRAP_W, STRAP_T, STRAP_HOLE = 40.0, 2.5, 9.0  # as today (bay_hardware.h)
TAB_W, TAB_H = 10.0, 6.0  # 10 wide since task 489 (12 before), on the saddle plate, thickness T
CLIP_T, CLIP_W, CLIP_LEG = 1.5, 25.0, 17.0  # clip, 1.4310 stainless, ours
FLANGE_T = 1.7  # P Jinko frame flange
RAIL_TODAY = dict(t=2.0, length=460.0, total=2.35)  # parts.md: rail + strap + pins + bolt 2.35 kg


def section(rects):
    """rects: (width, height, z_bottom). Returns area, centroid z, I about it."""
    a = sum(b * h for b, h, _ in rects)
    zc = sum(b * h * (z + h / 2) for b, h, z in rects) / a
    i = sum(b * h**3 / 12 + b * h * (z + h / 2 - zc) ** 2 for b, h, z in rects)
    return a, zc, i


def rho_internal(bp, t, fy):
    """EN 1993-1-5 4.4: internal element in uniform compression (k = 4)."""
    lam = (bp / t) / (28.4 * math.sqrt(235.0 / fy) * 2.0)
    return lam, (1.0 if lam <= 0.673 else min(1.0, (lam - 0.22) / lam**2))


def rails_rects(x, comp="none"):
    """Rail cross-section at |x| (Y-Z plane). comp: which flange is in compression, for the
    effective width at fy ('top' under uplift, 'bottom' under downforce)."""
    x = abs(x)
    bp = TOP_W - 2 * T
    lam, rho = rho_internal(bp, T, FY)
    top_w = (rho * bp + 2 * T) if comp == "top" else TOP_W
    rects = [(top_w, T, Z_TOP - T)]
    if x >= X_E:  # open hat with feet
        rects += [(2 * T, DEPTH - 2 * T, Z_FOOT + T), (2 * (FOOT + T), T, Z_FOOT)]
    else:  # closed box: webs to the cut, saddle plate below
        z_cut = math.sqrt(R_CUT**2 - x**2)
        z_in = math.sqrt(R_SEAT**2 - x**2)
        pw = (rho * bp + 2 * T) if comp == "bottom" else TOP_W
        rects += [(2 * T, Z_TOP - T - z_cut, z_cut), (pw, z_cut - z_in, z_in)]
    return rects


def moment_down(x):  # hogging, reaction taken at the axis (conservative): + = top in tension
    return 2 * P_DOWN * max(0.0, X_790 - abs(x))


def moment_up(x):  # sagging, held by the strap pins at +/-X_PIN: + = top in compression
    return 2 * P_UP * max(0.0, X_790 - max(abs(x), X_PIN))


def stresses(x, m, comp):
    a, zc, i = section(rails_rects(x, comp))
    zb = min(z for _, _, z in rails_rects(x, comp))
    return m * (Z_TOP - zc) / i, m * (zc - zb) / i, i


def deflection(mfun):
    """Moment-area: deflection at x = 395 relative to the centre (slope 0 by symmetry)."""
    n, d = 790, 0.0
    for k in range(n):
        x = (k + 0.5) * X_790 / n
        i = section(rails_rects(x))[2]
        d += mfun(x) / (E_STEEL * i) * (X_790 - x) * (X_790 / n)
    return d


def checks():
    rows = []  # (id, what, action, resistance, unit, margin, basis)

    def add(cid, what, act, res, unit, basis):
        rows.append((cid, what, act, res, unit, res / act, basis))

    # Bending, downforce (top tension, bottom compression)
    for cid, x, where in (
        ("B1", X_E, "open hat at the box's end, X = +/-%.1f" % X_E),
        ("B2", 0.0, "box over the saddle, X = 0"),
    ):
        st, sb, _ = stresses(x, moment_down(x), "bottom")
        s = max(st, sb)
        add(
            cid,
            "downforce bending, " + where,
            s,
            FY / GAMMA_M0,
            "MPa",
            "M = 2 x %.0f N x (395 - abs X) = %.0f N m; effective section at fy"
            % (P_DOWN, moment_down(x) / 1e3),
        )
    for cid, x, where in (
        ("B3", X_PIN, "open hat at the strap pins, X = +/-66"),
        ("B4", 0.0, "box over the saddle, X = 0"),
    ):
        st, sb, _ = stresses(x, moment_up(x), "top")
        s = max(st, sb)
        add(
            cid,
            "uplift bending, " + where,
            s,
            FY / GAMMA_M0,
            "MPa",
            "M = 2 x 1,621 N x (395 - 66) = %.0f N m; top effective at fy" % (moment_up(x) / 1e3),
        )
    # Net section at the 400 mm slots (downforce, slots cut the top)
    a, zc, i = section(rails_rects(X_400))
    i_net = i - 2 * SLOT_Y * T * (Z_TOP - T / 2 - zc) ** 2
    s = moment_down(X_400) * (Z_TOP - zc) / i_net
    add(
        "B5",
        "downforce bending, net top at the 400 slots",
        s,
        FY / GAMMA_M0,
        "MPa",
        "M = %.0f N m, two 9 mm slots out of the top" % (moment_down(X_400) / 1e3),
    )
    # Local buckling: elastic critical stress against the gross-section stress
    k_e = math.pi**2 * E_STEEL / (12 * (1 - NU**2))
    st_up = stresses(X_PIN, moment_up(X_PIN), "none")[0]
    add(
        "L1",
        "top flange buckling under uplift (k 4)",
        st_up,
        4 * k_e * (T / (TOP_W - 2 * T)) ** 2,
        "MPa",
        "internal element b/t = %.0f" % ((TOP_W - 2 * T) / T),
    )
    sb_dn = stresses(X_E, moment_down(X_E), "none")[1]
    add(
        "L2",
        "feet buckling under downforce (k 0.43)",
        sb_dn,
        0.43 * k_e * (T / FOOT) ** 2,
        "MPa",
        "outstand b/t = %.0f" % (FOOT / T),
    )
    sb_box = stresses(0.0, moment_down(0.0), "none")[1]
    add(
        "L3",
        "saddle plate buckling under downforce (k 4)",
        sb_box,
        4 * k_e * (T / (TOP_W - 2 * T)) ** 2,
        "MPa",
        "plate between the webs, b/t = %.0f" % ((TOP_W - 2 * T) / T),
    )
    web_d = DEPTH - 2 * T
    psi = -1.0
    add(
        "L4",
        "web buckling in bending (k 23.9)",
        max(st_up, sb_dn),
        23.9 * k_e * (T / web_d) ** 2,
        "MPa",
        "web d/t = %.0f, psi -1" % (web_d / T),
    )
    # Shear in the two webs
    tau = 2 * P_DOWN / (2 * web_d * T)
    add(
        "V1",
        "web shear, downforce",
        tau,
        FY / math.sqrt(3) / GAMMA_M0,
        "MPa",
        "V = %.0f N on two webs" % (2 * P_DOWN),
    )
    # Local plate bending of the top at a fastener (yield lines, strip fixed at the webs)
    a_web = TOP_W / 2 - T - Y_HOLE
    mp = FY * T**2 / 4
    end = LENGTH / 2 - X_790
    w_up = min(RIVET_HEAD + 2 * a_web, end + RIVET_HEAD / 2 + a_web)
    add(
        "P1",
        "top plate under a rivet head, uplift",
        P_UP,
        2 * mp * w_up / a_web / GAMMA_M0,
        "N",
        "yield lines: 2 m_p w / a, a %.1f, w %.1f, m_p %.0f N mm/mm" % (a_web, w_up, mp),
    )
    w_dn = min(CLIP_W + 2 * a_web, end + CLIP_W / 2 + a_web)
    add(
        "P2",
        "top plate under a clip, downforce",
        P_DOWN,
        2 * mp * w_dn / a_web / GAMMA_M0,
        "N",
        "as P1 with the clip's 25 mm, w %.1f" % w_dn,
    )
    # Strap, pins, separation, tab, rivet
    f_strap = STRAP_PRELOAD + 2 * P_UP
    add(
        "S1",
        "strap gross section (preload + a side's uplift)",
        f_strap,
        STRAP_W * STRAP_T * FY / GAMMA_M0,
        "N",
        "11.0 kN + 3,242 N on 40 x 2.5",
    )
    add(
        "S2",
        "strap net section at the bolt hole",
        f_strap,
        0.9 * FU * (STRAP_W - STRAP_HOLE) * STRAP_T / GAMMA_M2,
        "N",
        "0.9 fu A_net / gamma_M2",
    )
    kt = 1.0
    ab = min(1.0, PIN_E1 / (3 * PIN_D))
    add(
        "S3",
        "strap pin bearing in the rail web",
        STRAP_AT_PIN + 2 * P_UP,
        2.5 * ab * kt * FU * PIN_D * T / GAMMA_M2,
        "N",
        "EN 1993-1-3 table 8.4, d 8 (E), e1 20",
    )
    add(
        "S4",
        "rail stays seated: strap clamp against net uplift",
        4 * P_UP,
        2 * STRAP_AT_PIN,
        "N",
        "2 x 4.2 kN clamp (265) vs 4 x 1,621 N; no factor",
    )
    torque = 4 * SHEAR * Z_TOP
    f_tab = torque / TUBE_R
    add(
        "T1",
        "tab shear (rotation, no friction)",
        f_tab / (TAB_W * T),
        FY / math.sqrt(3) / GAMMA_M0,
        "MPa",
        "%.0f N m -> %.0f N at r 62" % (torque / 1e3, f_tab),
    )
    add(
        "T2",
        "tab bearing on the tube's hole edge",
        f_tab / (T * 3.0),
        1.5 * TUBE_FY / GAMMA_M0,
        "MPa",
        "on 2.5 x 3.0 wall; 1.5 fy (EN 1993-1-8 table 3.10)",
    )
    add("R1", "rivet tension", P_UP, RIVET_TENS / GAMMA_M2, "N", "ABP-4U8 min 1,600 lbf / gamma_M2")
    return rows


def grip_rows():
    stack = T + CLIP_T + FLANGE_T + CLIP_T
    # E tolerances: sheet EN 10143 +/-0.17 at 2.5, zinc Z275 0.04 both faces, clip +/-0.06, flange +/-0.10
    hi = stack + 0.17 + 0.04 + 2 * 0.06 + 0.10
    lo = stack - 0.17 - 2 * 0.06 - 0.10
    bare = T + FLANGE_T
    return stack, lo, hi, bare


def masses():
    def hat(t, length, r_cut, plate):
        dev = (TOP_W - t) + 2 * (DEPTH - t) + 2 * (FOOT - t / 2)
        x_e = math.sqrt(r_cut**2 - Z_FOOT**2)
        n, cut = 400, 0.0
        for k in range(n):  # web area below the cut, both webs
            x = -x_e + (k + 0.5) * 2 * x_e / n
            cut += (math.sqrt(r_cut**2 - x**2) - Z_FOOT) * 2 * x_e / n
        vol = dev * length * t - 2 * cut * t - 2 * FOOT * 2 * x_e * t
        if plate:
            ang = math.asin(x_e / r_cut)
            vol += TOP_W * (2 * ang * (R_SEAT + t / 2) + 2 * PLATE_FLAT) * t
        return vol * RHO_STEEL

    today = hat(RAIL_TODAY["t"], RAIL_TODAY["length"], 62.5, False)
    strap_etc = RAIL_TODAY["total"] - today
    slots = 8 * SLOT_X * SLOT_Y * T * RHO_STEEL
    new = hat(T, LENGTH, R_CUT, True) - slots
    dev_clip = 2 * CLIP_LEG + math.pi * (FLANGE_T / 2 + CLIP_T / 2)
    clip = (dev_clip * CLIP_W * CLIP_T - 2 * 7.0 * 9.0 * CLIP_T) * 7.9e-6
    return today, strap_etc, new, clip


def main():
    rows = checks()
    print("R2 strength at the test load (1.5 x design), resistance at fy / gamma_M0 (1.00) or for")
    print(
        "connections fu / gamma_M2 (1.25); inner rail, 790 mm span. Margin = resistance / action."
    )
    print("")
    print("| id | check | action | resistance | unit | margin | basis |")
    print("|---|---|---|---|---|---|---|")
    for cid, what, act, res, unit, m, basis in rows:
        print(
            "| %s | %s | %.0f | %.0f | %s | **%.2f** | %s |" % (cid, what, act, res, unit, m, basis)
        )
    tight = sorted(rows, key=lambda r: r[5])
    strength = [r for r in tight if r[0] != "S4"]
    print(
        "\nTightest: %s %.2f (the rail stays seated; not strength). Binding strength check: %s %.2f;"
        " next %s %.2f, %s %.2f."
        % (
            tight[0][0],
            tight[0][5],
            strength[0][0],
            strength[0][5],
            strength[1][0],
            strength[1][5],
            strength[2][0],
            strength[2][5],
        )
    )
    down_only = min(r[5] for r in rows if r[0] in ("B1", "B2", "B5", "P2", "L2", "L3", "V1"))
    print(
        "If +2,800 Pa were the design load (x1.5 = 4,200 Pa): least downforce margin %.2f."
        % (down_only / 1.5)
    )
    print("\nDeflection at X = 395 relative to the centre (gross section, rail alone):")
    print(
        "  downforce %.2f mm, uplift %.2f mm; L/150 of the 395 mm arm = %.2f mm"
        % (deflection(moment_down), deflection(moment_up), X_790 / 150)
    )
    a, zc, i = section(rails_rects(X_E))
    a0, zc0, i0 = section(rails_rects(0.0))
    print(
        "\nSections (gross): open hat A %.0f mm2, I %.0f mm4, centroid Z %.1f; box at X 0 A %.0f, I %.0f, Z %.1f"
        % (a, i, zc, a0, i0, zc0)
    )
    lam, rho = rho_internal(TOP_W - 2 * T, T, FY)
    print("Top at fy: lambda_p %.3f, rho %.3f; box ends at |X| = %.1f" % (lam, rho, X_E))
    stack, lo, hi, bare = grip_rows()
    print(
        "\nGrip: 790 stack %.1f (tolerances %.2f .. %.2f) in ABP-4U8-M6 5.8-7.8: margin %.2f to the top"
        % (stack, lo, hi, 7.8 - hi)
    )
    print(
        "      400 bare %.1f in ABP-4U8-M4 3.8-5.8; head %.1f over slot %.1f x %.1f: side overlap %.2f"
        % (
            bare,
            RIVET_HEAD,
            SLOT_X,
            SLOT_Y,
            RIVET_HEAD / 2 - SLOT_X / 2 - (SLOT_X - RIVET_BODY) / 2,
        )
    )
    print(
        "      play along the tube: rail slot +/-%.2f, frame slot +/-%.2f -> +/-%.2f a joint"
        % (
            (SLOT_Y - RIVET_BODY) / 2,
            (7.0 - RIVET_BODY) / 2,
            (SLOT_Y - RIVET_BODY) / 2 + (7.0 - RIVET_BODY) / 2,
        )
    )
    today, strap_etc, new, clip = masses()
    print(
        "\nMass: today's rail sheet %.2f kg (+ strap, pins, bolt %.2f = 2.35); new rail %.2f kg,"
        % (today, strap_etc, new)
    )
    print(
        "      with strap %.2f kg; clip %.1f g (%.0f g a module, %.2f kg a bay of 9)"
        % (new + strap_etc, clip * 1e3, 4 * clip * 1e3, 36 * clip)
    )
    grip_kg = 10.0
    print(
        "      KR 20: %.2f + %.1f kg gripper (E, 237) = %.2f of 20 kg (%.0f %%)"
        % (
            new + strap_etc,
            grip_kg,
            new + strap_etc + grip_kg,
            100 * (new + strap_etc + grip_kg) / 20,
        )
    )
    bay = 410.3 + 10 * (new + strap_etc - 2.35) + 36 * clip
    print("      bay of 9: 410.3 -> %.1f kg" % bay)
    r_new = math.hypot(LENGTH / 2, TOP_W / 2)
    r_old = math.hypot(RAIL_TODAY["length"] / 2, TOP_W / 2)
    print(
        "\nLine: rail sweep radius %.0f (today %.0f); two rail places 1,144 apart leave %.0f mm"
        % (r_new, r_old, 1144 - 2 * r_new)
    )
    beam_in = 0.17 + (X_790 - X_400) / 1e3
    print(
        "      rivet units at 790: beams to X = +/-%.3f m, mast face 0.120: gap %.3f m, C16 margin %.3f m (281 at 400: 0.000)"
        % (beam_in, beam_in - 0.12, beam_in - 0.12 - 0.05)
    )
    if "--svg" in sys.argv:
        write_svg(sys.argv[sys.argv.index("--svg") + 1])


def write_svg(path):
    o = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1000" font-family="sans-serif" font-size="12">',
        '<rect width="100%" height="100%" fill="white"/>',
    ]

    def line(x1, y1, x2, y2, c="black", w=1, dash=False):
        o.append(
            '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s"%s/>'
            % (x1, y1, x2, y2, c, w, ' stroke-dasharray="4,3"' if dash else "")
        )

    def rect(x, y, w, h, fill="none", c="black"):
        o.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s"/>'
            % (x, y, w, h, fill, c)
        )

    def text(x, y, s, anchor="start", size=12, weight="normal"):
        o.append(
            '<text x="%.1f" y="%.1f" text-anchor="%s" font-size="%d" font-weight="%s">%s</text>'
            % (x, y, anchor, size, weight, s)
        )

    def poly(pts, fill="none", c="black"):
        o.append(
            '<polyline points="%s" fill="%s" stroke="%s"/>'
            % (" ".join("%.1f,%.1f" % p for p in pts), fill, c)
        )

    # Elevation (X-Z), 1 px = 1 mm, centre at (600, 200); z up
    cx, cz, s = 600.0, 250.0, 1.0
    P = lambda x, z: (cx + x * s, cz - z * s)
    text(
        20,
        30,
        "Rail for the 790 mm span (task 287): elevation along the rail, 1 px = 1 mm",
        size=15,
        weight="bold",
    )
    o.append(
        '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#ddd" stroke="black"/>' % (cx, cz, TUBE_R * s)
    )
    text(cx, cz + 5, "tube 124", "middle")
    pts = [P(-LENGTH / 2, Z_FOOT), P(-X_E, Z_FOOT)]
    for k in range(41):
        x = -X_E + 2 * X_E * k / 40
        pts.append(P(x, math.sqrt(R_CUT**2 - x**2)))
    pts += [
        P(X_E, Z_FOOT),
        P(LENGTH / 2, Z_FOOT),
        P(LENGTH / 2, Z_TOP),
        P(-LENGTH / 2, Z_TOP),
        P(-LENGTH / 2, Z_FOOT),
    ]
    poly(pts, "#cfe0f7", "#204080")
    arc = [P(-X_E - PLATE_FLAT, Z_FOOT - T), P(-X_E, Z_FOOT - T)]
    for k in range(41):
        x = -X_E + 2 * X_E * k / 40
        arc.append(P(x, math.sqrt(R_SEAT**2 - x**2)))
    arc += [P(X_E, Z_FOOT - T), P(X_E + PLATE_FLAT, Z_FOOT - T)]
    poly(arc, "none", "#c00000")
    text(
        cx,
        cz + 95,
        "saddle plate 2.5 (red) R62.5 inside, |X| &lt;= 48 + 15 flat under the feet; tab 10 x 2.5 x 6 into the tube's hole",
        "middle",
    )
    rect(*P(-TAB_W / 2, R_SEAT - 0.5), TAB_W, TAB_H, "#c00000")
    for xs in (-X_790, -X_400, X_400, X_790):
        line(*P(xs, Z_TOP + 40), *P(xs, Z_FOOT - 30), "#b000b0", 1, True)
    text(*P(-X_790, Z_TOP + 48), "X = -395", "middle")
    text(*P(-X_400, Z_TOP + 48), "-200", "middle")
    text(*P(X_400, Z_TOP + 48), "+200", "middle")
    text(*P(X_790, Z_TOP + 48), "+395", "middle")
    line(*P(-LENGTH / 2, Z_TOP + 70), *P(LENGTH / 2, Z_TOP + 70))
    text(*P(0, Z_TOP + 75), "850 (today 460)", "middle")
    for sg in (-1, 1):
        o.append(
            '<circle cx="%.1f" cy="%.1f" r="4" fill="none" stroke="black"/>'
            % P(sg * X_PIN, Z_FOOT + 8)
        )
    text(
        *P(X_PIN + 10, Z_FOOT - 10),
        "strap pins at |X| 66 (strap 40 x 2.5 under the tube, M8 at Z -80, as today)",
    )
    text(
        *P(-LENGTH / 2, Z_TOP + 10),
        "top Z = 124 above the axis (unchanged); hat 80 deep; S350GD+Z275, t 2.5",
        "start",
    )

    # Plan of the top (X-Y), 1 px = 1 mm, centre (600, 470)
    px, py = 600.0, 470.0
    text(
        20,
        395,
        "Plan of the rail top (Y along the tube, up the page), 1 px = 1 mm",
        size=15,
        weight="bold",
    )
    rect(px - LENGTH / 2, py - TOP_W / 2, LENGTH, TOP_W, "#cfe0f7", "#204080")
    for xs in (-X_790, -X_400, X_400, X_790):
        for ys in (-Y_HOLE, Y_HOLE):
            rect(px + xs - SLOT_X / 2, py - ys - SLOT_Y / 2, SLOT_X, SLOT_Y, "white")
    line(px - LENGTH / 2 - 20, py, px + LENGTH / 2 + 20, py, "gray", 1, True)
    text(px - LENGTH / 2 - 25, py + 4, "rail centre", "end")
    for ys, lab in ((5, "module A frame (flange 28: Y 5..33)"), (-33, "module B frame")):
        rect(px - LENGTH / 2 - 10, py - ys - 28, LENGTH + 20, 28, "none", "#208020")
    text(
        px - LENGTH / 2,
        py - 60,
        "module A's frame flange, Y +5..+33 (green); holes at Y +24, 9 from its lip",
        "start",
    )
    text(
        px - LENGTH / 2,
        py + 72,
        "module B's frame flange, Y -33..-5; 8 slots 7.0 (X) x 9.0 (Y) at X +/-200, +/-395, Y +/-24",
        "start",
    )
    for xs in (-X_790, X_790):
        rect(px + xs - CLIP_W / 2, py - 33, CLIP_W, CLIP_LEG, "none", "#c06000")
        rect(px + xs - CLIP_W / 2, py + 33 - CLIP_LEG, CLIP_W, CLIP_LEG, "none", "#c06000")
    text(px + X_790 - 160, py - 80, "clips (orange) 25 x 17 on each lip at X +/-395", "start")
    rect(px - TAB_W / 2, py - T / 2, TAB_W, T, "#c00000", "#c00000")

    # Section at X = 395 through a joint (Y-Z), 1 px = 0.25 mm (scale 4), centre (600, 760)
    sx, sz, k = 600.0, 800.0, 4.0
    Q = lambda y, z: (sx + y * k, sz - (z - Z_TOP) * k)
    text(
        20,
        600,
        "Section at X = 395 through module A's joint (Y-Z, 4 px = 1 mm; only the top 30 mm of the hat drawn)",
        size=15,
        weight="bold",
    )
    rect(*Q(-TOP_W / 2, Z_TOP), TOP_W * k, T * k, "#cfe0f7", "#204080")
    for sg in (-1, 1):
        rect(*Q(sg * TOP_W / 2 - (T if sg > 0 else 0), Z_TOP), T * k, 30 * k, "#cfe0f7", "#204080")
    z1 = Z_TOP + CLIP_T
    rect(*Q(33 - CLIP_LEG, z1), CLIP_LEG * k, CLIP_T * k, "#f5c08a", "#c06000")
    rect(*Q(5, z1 + FLANGE_T), 28 * k, FLANGE_T * k, "#b8e0b8", "#208020")
    rect(*Q(33 - CLIP_LEG, z1 + FLANGE_T + CLIP_T), CLIP_LEG * k, CLIP_T * k, "#f5c08a", "#c06000")
    rect(*Q(33, z1 + FLANGE_T + CLIP_T), 1.6 * k, (2 * CLIP_T + FLANGE_T) * k, "#f5c08a", "#c06000")
    rect(*Q(3, z1 + FLANGE_T + 23), 2 * k, 23 * k, "#b8e0b8", "#208020")
    rect(
        *Q(Y_HOLE - RIVET_BODY / 2, Z_TOP + 7.2 + 4),
        RIVET_BODY * k,
        (7.2 + 4 + 3.3) * k,
        "#bbbbbb",
        "#555",
    )
    rect(*Q(Y_HOLE - RIVET_HEAD / 2, Z_TOP - T), RIVET_HEAD * k, 3.3 * k, "#999", "#333")
    o.append(
        '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#999" stroke="#333"/>'
        % (*Q(Y_HOLE, Z_TOP + 7.2 + 2), 8 * k, 2 * k)
    )
    labels = [
        ("rail top 2.5 (S350GD+Z275)", Z_TOP - 1),
        ("clip lower leg 1.5 (1.4310)", Z_TOP + 0.75),
        ("frame flange 1.7 (Al)", Z_TOP + 2.35),
        ("clip upper leg 1.5", Z_TOP + 4.0),
        ("bulb on the clip (diameter unpublished; 283 used 16)", Z_TOP + 9.5),
    ]
    for j, (lab, z) in enumerate(labels):
        a, b = Q(Y_HOLE + 12, z)
        ty = sz - 24 * (j + 1) + 60
        line(a, b, sx + 260, ty - 4, "gray")
        text(sx + 264, ty, lab)
    a, b = Q(Y_HOLE, Z_TOP - T - 12)
    text(a, b + 14, "ABP-4U8-M6 head 13.0 under the rail; stack 7.2 in grip 5.8-7.8", "middle")
    a, b = Q(-TOP_W / 2, Z_TOP + 12)
    text(a, b, "module B side (its joint mirrored at Y -24)", "start")
    a, b = Q(3, Z_TOP + 28)
    text(a, b, "frame wall; 23 mm free above the flange", "middle")
    o.append("</svg>")
    with open(path, "w") as fh:
        fh.write("\n".join(o) + "\n")


if __name__ == "__main__":
    main()
