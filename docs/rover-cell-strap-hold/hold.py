"""Tasks 508 and 510: what holds a rail round the tube in service, and the strap that lands.

Stdlib only. `python3 -I docs/rover-cell-strap-hold/hold.py` prints every figure the README
quotes (R1 loads, R3 options, 508's R4 choice O1 and its costs, R7 tab thickness), then task
510's landed strap O1b (M12 8.8 at 84 N m, band 80 x 3.0): its hold at W6, B1, B2, B3, every
strength check 508 printed for O1, the station's tool and its reaction on the strap's ear. It
exits 1 if any of O1b's checks is under its limit, else 0.
Basis letters: P published (source named), D derived here, E ours (an engineering reading).
"""

import math

# ---------------------------------------------------------------- parts (489's tab.py, 287, 265)
R_TUBE = 0.062  # P tube radius (124 OD)
T_BAND = 0.0025  # E strap 40 x 2.5 (bay_hardware.h)
R_BAND = R_TUBE + T_BAND / 2  # D band at mid-thickness
R_SADDLE = 0.0625  # E saddle arcs R62.5 (287)
PIN_X, PIN_Z = R_BAND, 0.124 - 0.080  # E pins at the webs' lower edge (strap_clamp.h)
MOD_L, MOD_W = 2.382, 1.134  # P module chord (across the tube) and width (along it)
K_NUT = 0.20  # P Shigley table 8-15, zinc-plated (265)
TORQUE_TOL = 0.10  # P/E 17.6 N m +/-10 % (bay/sources.md); kept for every option
RHO = 1.20  # kg/m3, as 489
V_SITE = 45.0 * 0.91  # P AS/NZS 1170.2 region A V500 45 m/s x Mz,cat 0.91 (489's S4)
Q_SITE = 0.5 * RHO * V_SITE**2  # D 1,006 Pa, the 3 s gust's pressure
UNIT = Q_SITE * MOD_L**2 * MOD_W  # D N m on one interior rail per unit moment coefficient
SLIP_489 = {"floor": 459.0, "design": 639.0}  # D task 489 (checked below)
WALL_IN_USE = (2.2, 3.0)  # P NX manual's thinnest wall [S7]; the model's 3.0
FY_TUBE = 290.0  # P A500 grade B [S11]


def wrap(r_band=R_BAND):
    """Each side's wrap from the bolt (bottom) to the leg's tangent point (strap_clamp.h)."""
    d = math.hypot(PIN_X, PIN_Z)
    beta = math.atan2(PIN_Z, PIN_X) - math.acos(r_band / d)
    return math.pi / 2 + beta


def slip(f, mu_band, mu_saddle=None, t_band=T_BAND):
    """489's slip moment, with the band's and the saddle's friction apart.

    (a) gross slip with the band's length held; (b) the pins' belt. The lower is the slip
    moment; with mu_band == mu_saddle this is 489's tab.py exactly.
    """
    ms = mu_band if mu_saddle is None else mu_saddle
    R_BAND = R_TUBE + t_band / 2  # D the band's mid-thickness (510: 3.0 mm bands sit 0.25 mm out)
    th = wrap(R_BAND)
    tp = f * math.exp(-mu_band * th)
    nb = 2 * f * (1 - math.exp(-mu_band * th)) / mu_band
    t1 = mu_band * nb / (1 - math.exp(-2 * mu_band * th))
    t2 = t1 * math.exp(-2 * mu_band * th)
    a = R_BAND * (t1 - t2) + ms * R_SADDLE * (t1 + t2)
    b = R_BAND * 2 * tp * math.tanh(mu_band * th) + ms * R_SADDLE * 2 * tp
    return min(a, b), tp


def preload(torque, d):
    return torque / (K_NUT * d)


# ---------------------------------------------------------------- R1: the moment on one rail
# Moment about the tube on an interior rail = C_M x q x c^2 x w (half of each of its two modules),
# C_M the moment coefficient about the axis normalised by q, the chord c and the width w, as in
# Chen et al. 2026 (sectional C_M = sum Cp L x / C^2), Zaracho 2025, Pfahl 2018 (c_MHy = M/(q A h)).
# A two-zone net pressure (AS/NZS 1170.2:2021 B.6: windward half Cp,w, leeward half Cp,l) gives
# C_M = (Cp,w - Cp,l) / 8. Mean coefficients are applied at the 3 s gust's pressure (quasi-steady,
# as AS/NZS 1170.2 applies its own coefficients); peak coefficients referenced to the hourly mean
# are brought to the gust by the gust factor squared.
G_PETERKA = 1.6  # P gust factor R of Peterka & Derickson 1992 (Pfahl 2018, s. 1.3)

R1 = [
    # id, case, C_M (at the 3 s gust's q), kind, source / derivation
    (
        "W1",
        "stow 0 deg, first row, theta 0: AS/NZS B.6 B2 0.45 - A2 0.10",
        (0.45 - 0.10) / 8,
        "stow",
        "P AS/NZS 1170.2:2021 App. B.6 (as Zaracho 2025 Table 2.2); D C_M = dCp/8; Ka = Kl = 1",
    ),
    (
        "W2",
        "stow 0 deg, first row, theta 180: A2 -0.55 - B2 -0.20",
        (0.55 - 0.20) / 8,
        "stow",
        "P as W1 (Table 2.3); D as W1",
    ),
    (
        "W3",
        "stow 0 deg, mean C_M, Taylor & Browne 2020",
        0.05,
        "stow",
        "P JWEIA 197:104056 via Zaracho 2025 Table 4.1; quasi-steady at gust q",
    ),
    (
        "W4",
        "stow 0 deg, mean C_M, Zang et al. 2023",
        0.09,
        "stow",
        "P via Zaracho 2025 Table 4.1; quasi-steady at gust q",
    ),
    (
        "W5",
        "stow 0 deg, peak c_MHy 0.20-0.22 on mean q (heliostat)",
        0.22 / G_PETERKA**2,
        "stow",
        "P Pfahl 2018 Table 1 / Table 7 (Peterka & Derickson 1992); D / 1.6^2 to gust q",
    ),
    (
        "W6",
        "stow -10..+5 deg, first row, largest section's mean C_M",
        0.11,
        "stow",
        "P Chen et al. 2026 Appl. Sci. 16:4843 Fig. 7a (R1 mean 0.0997, max section ~0.11); quasi-steady at gust q",
    ),
    (
        "W7",
        "operating 20 deg at the stow trigger 16.7 m/s, C_M 0.15",
        0.15 * (16.7 / V_SITE) ** 2,
        "operating",
        "P Zaracho 2025 Table 4.1 (rigid 0.15, largest at 20 deg); P Sandia PVPMC 2024: "
        "sensor stow at 37.3 mph gust; D scaled by (16.7/41.0)^2",
    ),
    (
        "W8",
        "operating 30 deg at the stow trigger, AS/NZS B.6 A1 -1.60 - B1 -0.80",
        0.80 / 8 * (16.7 / V_SITE) ** 2,
        "operating",
        "P AS/NZS B.6 Table (theta 180, 30 deg); D as W7",
    ),
]
BOUNDS = [
    (
        "B1",
        "failed stow: 20 deg at design wind, C_M 0.15",
        0.15,
        "P Zaracho 2025 Table 4.1 (rigid model 0.15), quasi-steady at gust q",
    ),
    (
        "B2",
        "high-tilt stow 40-52 deg at design wind, C_M 0.14",
        0.14,
        "P Zaracho 2025 Table 4.1 at 40 deg (Taylor & Browne 0.14); 52 deg stow: Sandia PVPMC 2024",
    ),
    (
        "B3",
        "W6 with a dynamic magnification of 2",
        0.11 * 2.0,
        "P Pfahl 2018 s. 1.3: hinge moment's dynamic magnification ~2 on conventional structures "
        "(Vasquez-Arango 2015); Chen 2026 peak/mean 1.85-2.41",
    ),
    (
        "S4",
        "489's S4: cn 0.85 at d/4 on a flat module",
        0.85 * 0.25,
        "489 (replaced by W6 as governing)",
    ),
    ("S5", "489's S5: -2,400 Pa as one resultant at d/4", 2400 * 0.25 / Q_SITE, "489 (bound kept)"),
    ("S6", "489's S6: +5,400 Pa as one resultant at d/4", 5400 * 0.25 / Q_SITE, "489 (bound kept)"),
]


def governing():
    return max(R1, key=lambda r: r[2])


# ---------------------------------------------------------------- R3: options (existing hole only)
NEED = 1.5
# The rail station's room, from the committed plan of rover_cell_line_q_dock (v62) at 178c4425,
# bay 1: each of the 5 stops a bay, the stop's window less the nut arm's last work end and its
# 0.5 s retreat. Stop 1 shows 1.0 s on nut_arm_1 but a move of nut_arm_0 overhangs the index, so
# it is read as 0. A strap step longer by d adds sum(max(0, d - room)) a bay (E; a plan settles).
NUT_ROOM = (0.0, 5.4, 5.7, 6.2, 0.0)
MIX_S, GATE_S = 16.482, 18.0  # P versions.json v62 mix; the gate
PLATFORM_B_KG, PLATFORM_KG_GATE = 6412.1, 10700.0  # P 489's score_layout; gate
NUTRUNNER_MODEL_KG = 3.0  # P layout's nutrunner tool mass (ours, as rover_cell_v16_legs)
A6_LIMIT = 28.04  # P models/kr10_r1100_2.xml, joint 6 forcerange (N m)


def bay_seconds(d):
    return sum(max(0.0, d - r) for r in NUT_ROOM)


def m8_rundown():
    return 15 / 1.25 / (1000 / 60)  # D 15 mm free thread, M8 pitch 1.25, QST34-20CT 1000 r/min


OPTIONS = []


def option(oid, name, hold_floor, hold_design, kg_rail, tool_kg, d_s, tightenings, notes):
    OPTIONS.append(
        dict(
            id=oid,
            name=name,
            floor=hold_floor,
            design=hold_design,
            kg=kg_rail,
            tool_kg=tool_kg,
            d=d_s,
            tight=tightenings,
            notes=notes,
        )
    )


def build_options():
    th = wrap()
    # O0 today's strap
    f8, f8lo = preload(17.6, 0.008), 0.9 * preload(17.6, 0.008)
    option(
        "O0",
        "today: one M8 strap, 17.6 N m",
        slip(f8lo, 0.20)[0],
        slip(f8, 0.30)[0],
        0.0,
        1.74,
        0.0,
        1,
        ["265/489"],
    )

    # O1 M10 8.8 at 52 N m, band 60 x 3.0, pins d12 with web doublers
    t10 = 52.0
    f10, f10lo = preload(t10, 0.010), (1 - TORQUE_TOL) * preload(t10, 0.010)
    rd10 = 15 / 1.5 / (450 / 60)  # D M10 pitch 1.5 at QST42-70's 450 r/min [P Atlas Copco]
    d1 = rd10 - m8_rundown() + 0.1  # + 0.1 s for the higher final step (E)
    band_kg = 0.38 * (0.060 * 0.0030 - 0.040 * 0.0025) * 7850  # D band 0.38 m long (E)
    kg1 = band_kg + 0.025 + 0.02 + 4 * 0.030 * 0.030 * 0.0025 * 7850  # bolt, pins, doublers (E/D)
    option(
        "O1",
        "one M10 8.8 strap at 52 N m, band 60 x 3.0",
        slip(f10lo, 0.20)[0],
        slip(f10, 0.30)[0],
        kg1,
        4.66,
        d1,
        1,
        [
            "QST42-70 class nutrunner (14-70 N m, 450 r/min; angle head QST42-70CTV 4.66 kg) [P]",
            "reaction foot on the strap's ear (A6 %.1f N m in our model)" % A6_LIMIT,
        ],
    )

    # O1b M12 8.8 at 84 N m (what the failed-stow bound would need)
    f12, f12lo = preload(84.0, 0.012), (1 - TORQUE_TOL) * preload(84.0, 0.012)
    rd12 = 15 / 1.75 / (450 / 60)
    band12 = 0.38 * (0.080 * 0.0030 - 0.040 * 0.0025) * 7850
    option(
        "O1b",
        "one M12 8.8 strap at 84 N m, band 80 x 3.0",
        slip(f12lo, 0.20)[0],
        slip(f12, 0.30)[0],
        band12 + 0.05 + 0.03 + 4 * 0.035 * 0.035 * 0.003 * 7850,
        6.0,
        rd12 - m8_rundown() + 0.2,
        1,
        ["QST50-90 class (20-90 N m) [P range]; 6 kg (E)"],
    )

    # O2 two M8 straps a rail
    d2 = 6.0 + 0.334 + 0.319 + 0.5  # D second strap_bolt 6 s + v45's legs + a 0.5 s move (E)
    option(
        "O2",
        "two M8 straps a rail, 17.6 N m each",
        2 * slip(f8lo, 0.20)[0],
        2 * slip(f8, 0.30)[0],
        0.45,
        1.74,
        d2,
        2,
        ["a second strap, pins and bolt (0.45 kg) [287]"],
    )

    # O3 a biting (jagged) saddle, today's M8 strap: mu_saddle 0.50 as a stand-in
    option(
        "O3",
        "toothed saddle (US 10,845,092), M8 strap",
        slip(f8lo, 0.20, 0.50)[0],
        slip(f8, 0.30, 0.50)[0],
        0.0,
        1.74,
        0.0,
        1,
        ["mu_saddle 0.50: EN 1090-2 class A (blasted) as a stand-in; no published figure"],
    )

    # O4 two wedges driven into the hole's gaps either side of the tab after the strap
    def wedge(wall):
        return 6.0 * wall * 1.5 * FY_TUBE * R_TUBE  # 6 mm chord on the wall, 1.5 fy (287 T2's rule)

    option(
        "O4",
        "tab locked by two wedges in the hole (3.0 wall)",
        slip(f8lo, 0.20)[0] + wedge(3.0),
        slip(f8, 0.30)[0] + wedge(3.0),
        0.02,
        1.74 + 1.0,
        2 * (1.5 + 0.65),
        1,
        ["two wedge drives a rail, 1.5 s each + legs (E)"],
    )
    option(
        "O4t",
        "  the same on a 2.2 wall",
        slip(f8lo, 0.20)[0] + wedge(2.2),
        slip(f8, 0.30)[0] + wedge(2.2),
        0.02,
        2.74,
        2 * (1.5 + 0.65),
        1,
        [""],
    )
    return dict(f10=f10, f10lo=f10lo, t10=t10, f12=f12, th=th)


def strap_checks(f, band_w, band_t, bolt_hole, uplift=3242.0):
    """The chosen strap's own checks (287's S1-S3 form): gross, net at the bolt hole, tube hoop."""
    fmax = f * (1 + TORQUE_TOL) + uplift
    gross = band_w * band_t * 350.0
    net = (band_w - bolt_hole) * band_t * 0.9 * 420.0 / 1.25
    rows = [
        ("strap gross section (preload +10 % + a side's uplift)", fmax, gross),
        ("strap net section at the bolt hole", fmax, net),
    ]
    for wall in WALL_IN_USE:
        rows.append(
            (
                "tube wall's ring compression under the band, %.1f wall (T / (w t))" % wall,
                fmax / (band_w * wall),
                FY_TUBE,
            )
        )
    rows.append(
        (
            "pins' force each, mu -> 0 bound (needs d12 pins + 2.5 doublers)",
            fmax,
            14000.0 * 12 / 8 * 2,
        )
    )
    return rows


def tab_play(width, thick, hole=14.0):
    r = hole / 2
    across = math.sqrt(r * r - (thick / 2) ** 2) - width / 2
    along = math.sqrt(r * r - (width / 2) ** 2) - thick / 2
    return across, along


def main():
    print("Task 508: the strap's hold in service\n")
    th = wrap()
    chk = {
        "floor": slip(0.9 * preload(17.6, 0.008), 0.20)[0],
        "design": slip(preload(17.6, 0.008), 0.30)[0],
    }
    print(
        "Check against 489: slip floor %.0f N m (489: %.0f), design %.0f (489: %.0f); wrap %.1f deg"
        % (chk["floor"], SLIP_489["floor"], chk["design"], SLIP_489["design"], math.degrees(th))
    )
    print(
        "Site gust %.1f m/s, q %.0f Pa; q c^2 w = %.0f N m per unit C_M on an interior rail"
        % (V_SITE, Q_SITE, UNIT)
    )

    print("\nR1: moment about the tube on one interior rail (published coefficients)")
    print("  %-4s %-62s %6s %8s %13s  %s" % ("id", "case", "C_M", "N m", "today fl/des", "source"))
    for rid, what, cm, kind, src in R1:
        m = cm * UNIT
        print(
            "  %-4s %-62s %6.3f %8.1f %6.2f / %4.2f  %s"
            % (rid, what, cm, m, chk["floor"] / m, chk["design"] / m, src)
        )
    g = governing()
    mg = g[2] * UNIT
    print(
        "  GOVERNING: %s (%s), C_M %.3f -> %.1f N m; hold needed for %.1f: %.0f N m"
        % (g[0], g[1], g[2], mg, NEED, NEED * mg)
    )
    print(
        "  today's strap at the governing case: floor %.2f, design %.2f; passes outright only "
        "under %.0f N m (459 / 1.5): it does not"
        % (chk["floor"] / mg, chk["design"] / mg, chk["floor"] / NEED)
    )
    print(
        "  489's S4 (C_M 0.2125, %.0f N m) is %.2f x the governing case: replaced, kept as a bound"
        % (0.2125 * UNIT, 0.2125 / g[2])
    )
    print("\nR1 bounds (stated, not the governing case):")
    for rid, what, cm, src in BOUNDS:
        print("  %-4s %-50s C_M %6.3f %8.1f N m  %s" % (rid, what, cm, cm * UNIT, src))

    info = build_options()
    print(
        "\nR3: options using only the tube's existing hole (hold floor: mu 0.20, torque -10 %%; "
        "design: mu 0.30, nominal)".replace("%%", "%")
    )
    print(
        "  %-4s %-46s %7s %7s %7s %7s %8s %7s %6s %6s"
        % (
            "id",
            "option",
            "floor",
            "design",
            "m fl",
            "m des",
            "kg/rail",
            "kg/bay9",
            "d s",
            "s/mod8",
        )
    )
    for o in OPTIONS:
        dbay = bay_seconds(o["d"])
        print(
            "  %-4s %-46s %7.0f %7.0f %7.2f %7.2f %8.3f %7.2f %6.2f %6.3f   %s"
            % (
                o["id"],
                o["name"],
                o["floor"],
                o["design"],
                o["floor"] / mg,
                o["design"] / mg,
                o["kg"],
                10 * o["kg"],
                o["d"],
                dbay / 8,
                "; ".join(o["notes"]),
            )
        )
    mu_need = (
        NEED * mg / (2 * 0.9 * preload(17.6, 0.008) * math.exp(-0.2 * th))
        - R_BAND * math.tanh(0.2 * th)
    ) / R_SADDLE
    print(
        "  O3 would need mu_saddle %.2f to reach %.1f with the M8 strap (band mu 0.20)"
        % (mu_need, NEED)
    )
    f_need = NEED * mg / (slip(1000.0, 0.20)[0] / 1000.0) / (1 - TORQUE_TOL)
    print(
        "  a friction strap needs a nominal preload of %.1f kN (floor %.1f kN) for %.1f at the "
        "governing case" % (f_need / 1e3, f_need * 0.9 / 1e3, NEED)
    )

    print("\nR4: the choice, O1")
    o1 = next(o for o in OPTIONS if o["id"] == "O1")
    print(
        "  preload %.1f kN nominal, %.1f kN at -10 %% (M10 8.8 proof 33.7 kN: %.0f %%); "
        "hold floor %.0f N m -> margin %.2f, design %.0f -> %.2f"
        % (
            info["f10"] / 1e3,
            info["f10lo"] / 1e3,
            100 * info["f10"] / 33700,
            o1["floor"],
            o1["floor"] / mg,
            o1["design"],
            o1["design"] / mg,
        )
    )
    for rid, what, cm, src in BOUNDS:
        print(
            "  against %-3s (%6.0f N m): floor %.2f, design %.2f"
            % (rid, cm * UNIT, o1["floor"] / (cm * UNIT), o1["design"] / (cm * UNIT))
        )
    dbay = bay_seconds(o1["d"])
    print(
        "  seconds: strap step +%.2f s (rundown M10 %.2f s at 450 r/min vs M8 %.2f s at 1000, "
        "+0.1 final); +%.2f s a bay -> +%.3f s a module (bay of 8), +%.3f (bay of 9); "
        "mix %.3f + %.3f = %.3f of %.1f"
        % (
            o1["d"],
            15 / 1.5 / 7.5,
            m8_rundown(),
            dbay,
            dbay / 8,
            dbay / 9,
            MIX_S,
            dbay / 8,
            MIX_S + dbay / 8,
            GATE_S,
        )
    )
    dkg = 2 * (o1["tool_kg"] - NUTRUNNER_MODEL_KG)
    print(
        "  kg: +%.3f kg a rail, +%.2f kg a bay of 9 (438.3 -> %.1f); platform b +%.2f kg "
        "(two nutrunners 4.66 vs the model's 3.0): %.1f of %.0f"
        % (
            o1["kg"],
            10 * o1["kg"],
            438.3 + 10 * o1["kg"],
            dkg,
            PLATFORM_B_KG + dkg,
            PLATFORM_KG_GATE,
        )
    )
    print(
        "  reaction: %.0f N m on the tool; the KR 10's joint 6 is %.1f N m in our model (%.2f x): "
        "the socket must react on the strap's ear (today 17.6 N m, %.2f of it)"
        % (info["t10"], A6_LIMIT, info["t10"] / A6_LIMIT, 17.6 / A6_LIMIT)
    )
    for what, load, cap in strap_checks(info["f10"], 60.0, 3.0, 11.0):
        print("  %-72s %8.0f of %8.0f  margin %.2f" % (what, load, cap, cap / load))
    for name, n in (("O2", "O2"), ("O4", "O4")):
        o = next(x for x in OPTIONS if x["id"] == n)
        d = bay_seconds(o["d"])
        print(
            "  %s for comparison: +%.2f s a bay -> mix %.3f of %.1f"
            % (name, d, MIX_S + d / 8, GATE_S)
        )

    print("\nR7: the tab's thickness (10 mm wide, 14 mm hole)")
    for t in (2.0, 2.5):
        a, b = tab_play(10.0, t)
        a12, _ = tab_play(12.0, t)
        print(
            "  %.1f mm: play across +/-%.3f (12 mm tab +/-%.3f), along +/-%.3f; centred stop "
            "%.2f deg; class 1 least room %.3f mm, class 2 %.3f mm (489's widest excursions "
            "1.673 / 1.067 mm)" % (t, a, a12, b, math.degrees(a / 62.0), a - 1.673, a - 1.067)
        )

    print("\nTightest margins (508's choice O1), value against its limit:")
    rows = [("O1 hold at the governing case W6, floor (margin)", o1["floor"] / mg, NEED)]
    for what, load, cap in strap_checks(info["f10"], 60.0, 3.0, 11.0):
        rows.append((what + " (load, N or MPa)", load, cap))
    rows.append(
        ("O1 at failed stow B1, floor (a bound, not required)", o1["floor"] / (0.15 * UNIT), NEED)
    )
    rows.append(("mix seconds a module (bay of 8 add)", MIX_S + dbay / 8, GATE_S))

    def room(r):
        v, lim = r[1], r[2]
        return lim / v if r[0].endswith("(load, N or MPa)") or "seconds" in r[0] else v / lim

    for what, v, lim in sorted(rows, key=room)[:5]:
        print("  %8.2f of %8.2f (%.2f x)  %s" % (v, lim, room((what, v, lim)), what))
    return landed()


# ---------------------------------------------------------------- task 510: the strap that lands (O1b)
# The manager chose O1b over O1 (spec 510): one M12 8.8 bolt at 84 N m, band 80 x 3.0. Every check
# 508 printed for O1 is printed here for O1b, each with its limit; the script exits 1 if one fails.
T12, D12, HOLE12 = (
    84.0,
    0.012,
    13.0,
)  # E nominal torque; P M12; E clearance hole 13 (bay_hardware.h)
BAND_W, BAND_T = 80.0, 3.0  # E band, mm (S350GD as 287's rail)
PROOF_M12 = 580.0 * 84.3  # P ISO 898-1 8.8 proof stress x stress area 84.3 mm2: 48.9 kN
FU_SHEET, GAMMA_M2 = 420.0, 1.25  # P S350GD fu (EN 10346); EN 1993-1-3 gamma_M2
WEB_T, WEB_E1 = 2.5, 20.0  # P/E the rail's web (287) and its pins' end distance (287 S3, E)
PIN_D, DOUBLER_T = 14.0, 3.0  # E 510: d14 pins, 3.0 doublers, the doubler's e1 >= 3 d (E)
PIN_FUB, PIN_AS = 800.0, math.pi * 14.0**2 / 4  # P 8.8 pin (EN 1993-1-8 table 3.4, plain shank)
# The station's tool (Atlas Copco product pages, 2026-12): in-line fixtured QST50-90CT-T50-L187-H13
# (8435 4083 28): 20-90 N m, 650 r/min, 5.8 kg, 1/2 in square drive, 464 mm long, 50 mm travel.
QST50 = dict(
    name="Atlas Copco QST50-90CT-T50-L187-H13", lo=20.0, hi=90.0, rpm=650.0, kg=5.8, length_m=0.464
)
QST34_RPM = 1000.0  # P QST34-20CT (508, mechanisms-and-fastening.md)
FOOT_LEVER = 0.025  # E the reaction foot bears on the ear's lower edge 25 mm aside
FOOT_CONTACT = 10.0  # E mm of the ear's 3.0 mm edge under the foot
FOOT_SOCKET_KG = 1.0  # E the foot (steel, ~0.6 kg) and an M12 socket (~0.4 kg)


def strength_bearing(d, t, e1):
    """EN 1993-1-3 table 8.4 bearing of one ply: 2.5 alpha_b kt fu d t / gamma_M2, alpha_b = min(1, e1/3d)."""
    return 2.5 * min(1.0, e1 / (3.0 * d)) * FU_SHEET * d * t / GAMMA_M2


def o1b_kg_rail():
    """Mass a rail adds over today's M8 strap (D from the parts; E band length 0.38 m)."""
    band = 0.38 * (BAND_W * BAND_T - 40.0 * 2.5) * 1e-6 * 7850
    bolt = 0.050  # E M12 x 60 + nut + washer over M8 x 50
    pins = 2 * 0.15 * math.pi / 4 * (PIN_D**2 - 8.0**2) * 1e-6 * 7850 * 0.1 / 0.15  # D 100 mm pins
    doublers = 4 * (3 * PIN_D) ** 2 * DOUBLER_T * 1e-9 * 7850  # D 4 doublers 3d square
    return band + bolt + pins + doublers


def landed():
    g = governing()
    mg = g[2] * UNIT
    f = preload(T12, D12)
    f_lo = (1 - TORQUE_TOL) * f
    t_band = BAND_T / 1e3
    floor = slip(f_lo, 0.20, t_band=t_band)[0]
    design = slip(f, 0.30, t_band=t_band)[0]
    rows = []  # (what, value, limit, unit); value >= limit passes
    print(
        "\nTask 510: the landed strap O1b, one M12 8.8 bolt at %.0f N m, band %.0f x %.1f, d%.0f pins with "
        "%.1f doublers, tab 2.5 mm" % (T12, BAND_W, BAND_T, PIN_D, DOUBLER_T)
    )
    print(
        "  preload %.1f kN nominal (K %.2f), %.1f kN at -10 %%; hold floor (mu 0.20, -10 %%) %.0f N m, design "
        "(mu 0.30) %.0f N m" % (f / 1e3, K_NUT, f_lo / 1e3, floor, design)
    )
    print("  hold margins (floor), each against its limit:")
    rows.append(("hold at W6 (governing, %.0f N m), floor" % mg, floor / mg, NEED, "x"))
    for rid, what, cm, src in BOUNDS[:3]:
        rows.append(
            (
                "hold at %s (%s, %.0f N m), floor"
                % (rid, what.split(",")[0].split(":")[0], cm * UNIT),
                floor / (cm * UNIT),
                1.0,
                "x",
            )
        )
    for r in rows:
        print(
            "    %-62s %6.2f  limit %.2f  %s"
            % (r[0], r[1], r[2], "ok" if r[1] >= r[2] else "UNDER")
        )
    print(
        "    (at design, W6 %.2f, B1 %.2f, B2 %.2f, B3 %.2f)"
        % tuple(design / (c * UNIT) for c in (g[2], BOUNDS[0][2], BOUNDS[1][2], BOUNDS[2][2]))
    )
    print("  strength, at preload +10 % plus one side's uplift (287's S1-S3 form, 508's rows):")
    checks = strap_checks(f, BAND_W, BAND_T, HOLE12)
    fmax = checks[0][1]
    named = []
    for what, load, cap in checks:
        if what.startswith("pins'"):
            what = "pins' force each, 508's form (d%.0f + doublers, 14 kN x d/8 x 2)" % PIN_D
            cap = 14000.0 * PIN_D / 8 * 2
        named.append((what, load, cap))
    bear = strength_bearing(PIN_D, WEB_T, WEB_E1) + strength_bearing(PIN_D, DOUBLER_T, 3.0 * PIN_D)
    check8 = strength_bearing(8.0, WEB_T, WEB_E1)
    named.append(
        (
            "pins' bearing each, EN 1993-1-3 t8.4: web 2.5 at e1 20 + doubler %.1f at e1 3d"
            % DOUBLER_T,
            fmax,
            bear,
        )
    )
    named.append(
        (
            "pin's single shear, d%.0f 8.8 (0.6 fub A / 1.25)" % PIN_D,
            fmax,
            0.6 * PIN_FUB * PIN_AS / GAMMA_M2,
        )
    )
    named.append(
        (
            "M12 8.8 bolt at preload +10 %% against its proof load %.1f kN" % (PROOF_M12 / 1e3),
            f * (1 + TORQUE_TOL),
            PROOF_M12,
        )
    )
    lever = FOOT_LEVER
    foot = T12 * (1 + TORQUE_TOL) / lever  # the reaction at the top of the joint's tolerance
    named.append(
        (
            "ear under the reaction foot: %.1f kN on a %.1f x %.0f edge, against 1.5 fy"
            % (foot / 1e3, BAND_T, FOOT_CONTACT),
            foot / (BAND_T * FOOT_CONTACT),
            1.5 * 350.0,
        )
    )
    for what, load, cap in named:
        rows.append((what, cap / load, 1.0, "x"))
        print(
            "    %-86s %9.0f of %9.0f  margin %.2f  %s"
            % (what, load, cap, cap / load, "ok" if cap / load >= 1.0 else "UNDER")
        )
    print(
        "    (EN form reproduces 287's S3 for d8 in the 2.5 web at e1 20: %.0f N; d12 with 2.5 doublers "
        "would give %.0f N, %.2f: under, so d%.0f / %.1f)"
        % (
            check8,
            strength_bearing(12.0, WEB_T, WEB_E1) + strength_bearing(12.0, 2.5, 36.0),
            (strength_bearing(12.0, WEB_T, WEB_E1) + strength_bearing(12.0, 2.5, 36.0)) / fmax,
            PIN_D,
            DOUBLER_T,
        )
    )
    print(
        "  the station's tool: %s, %.0f-%.0f N m, %.0f r/min, %.1f kg, %.0f mm long [P Atlas Copco]"
        % (
            QST50["name"],
            QST50["lo"],
            QST50["hi"],
            QST50["rpm"],
            QST50["kg"],
            1e3 * QST50["length_m"],
        )
    )
    rows.append(
        ("84 N m nominal inside the tool's published range (top 90)", QST50["hi"] / T12, 1.0, "x")
    )
    print(
        "    %.0f N m nominal within %.0f-%.0f N m: margin %.2f to the top (the joint's +/-10 %% is the "
        "tolerance the tool's control holds, not a target)"
        % (T12, QST50["lo"], QST50["hi"], QST50["hi"] / T12)
    )
    rd12 = 15 / 1.75 / (QST50["rpm"] / 60)
    rd8 = 15 / 1.25 / (QST34_RPM / 60)
    d = rd12 - rd8 + 0.2
    print(
        "    rundown 15 mm of M12 (pitch 1.75) at %.0f r/min %.2f s against the M8's %.2f s at %.0f; +0.2 s "
        "for the higher final step (E): strap step +%.2f s, 6.0 -> %.1f s"
        % (QST50["rpm"], rd12, rd8, QST34_RPM, d, math.ceil((6.0 + d) * 10) / 10)
    )
    print(
        "    reaction: %.0f N m through the arm's wrist would be %.2f x the KR 10's joint 6 (%.1f N m); the "
        "socket's reaction foot bears on the strap's +X ear %.0f mm aside its bolt (%.1f kN), so the "
        "arm's joints carry none of it"
        % (T12 * 1.1, T12 * 1.1 / A6_LIMIT, A6_LIMIT, 1e3 * lever, foot / 1e3)
    )
    print(
        "    tool on the flange %.1f kg (%.1f tool [P] + %.1f foot and socket [E]) against the KR 10 "
        "R1100-2's rated 10 kg payload [P KUKA]"
        % (QST50["kg"] + FOOT_SOCKET_KG, QST50["kg"], FOOT_SOCKET_KG)
    )
    rows.append(
        (
            "tool on the KR 10's flange against its 10 kg payload",
            10.0 / (QST50["kg"] + FOOT_SOCKET_KG),
            1.0,
            "x",
        )
    )
    kg = o1b_kg_rail()
    print(
        "  product: +%.3f kg a rail over the M8 strap, +%.2f kg a bay of 9 (10 rails)"
        % (kg, 10 * kg)
    )
    under = [r for r in rows if r[1] < r[2]]
    print("\nO1b's tightest margins (value / limit):")
    for r in sorted(rows, key=lambda r: r[1] / r[2])[:3]:
        print("  %.3f (limit %.2f)  %s" % (r[1], r[2], r[0]))
    print(
        "O1b: %d checks, %d under their limits: %s"
        % (len(rows), len(under), "PASS" if not under else "FAIL")
    )
    return 0 if not under else 1


if __name__ == "__main__":
    raise SystemExit(main())
