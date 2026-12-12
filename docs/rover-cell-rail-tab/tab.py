"""Task 489: the strap's slip moment, the moments a rail sees round the tube, and the tab's stop.

Stdlib only. `python3 -I docs/rover-cell-rail-tab/tab.py` prints the tables the README quotes.
Basis letters: P published, D derived here, E ours (an engineering reading).
"""

import math

# ---- geometry and parts (bay/bay_hardware.h unless said)
R_TUBE = 0.062  # P tube radius (124 OD)
T_STRAP = 0.0025  # E strap 40 x 2.5
R_BAND = R_TUBE + T_STRAP / 2  # D band at mid-thickness (bay/strap_clamp.h kBandRadius)
R_SADDLE = 0.0625  # E saddle arcs R62.5
PIN_X, PIN_Z = R_BAND, 0.124 - 0.080  # E pins at the webs' lower edge (strap_clamp.h kPinZ)
TOP_Z = 0.124  # E rail top above the axis (module flange plane)
HOLE_X = 0.395  # E rivet holes at the 790 span (287)
RAIL_M, RAIL_L = 5.19, 0.85  # E rail with strap (287; physics_tack.h rail_mass 5.191)
MOD_M, MOD_L, MOD_W = 32.4, 2.382, 1.134  # P module (Jinko; nine makers' size)
MOD_A = MOD_L * MOD_W
MOD_OFF = 0.0022  # D module across its rails at most (bay/sources.md, Tolerances: +/-2.20)

# ---- the strap's clamp (task 265, bay/strap_clamp.h)
TORQUE, K, D_BOLT = 17.6, 0.20, 0.008  # P 13 ft-lb [S7]; P Shigley table 8-15; M8
F_NOM = TORQUE / (K * D_BOLT)  # 11.0 kN
F_LOW = 0.9 * TORQUE / (K * D_BOLT)  # torque -10 % (bay/sources.md: 17.6 +/-10 %): 9.9 kN
MU = {
    0.20: "P EN 1090-2:2018 Table 18, class D (surfaces not treated): the floor",
    0.30: "P RCSC 2020 s. 5.4 / AISC FAQ 6.7: hot-dip galvanized faying surfaces, Class A",
    0.61: "E task 265's capstan figure (the physics scene's friction)",
}

# ---- the tab (287: on the 2.5 saddle plate; play from bay_hardware.h's 2 mm)
HOLE_D, TAB_T_PLAY, TAB_T_STRENGTH, WALL = 14.0, 2.0, 2.5, 3.0
FY_RAIL, FY_TUBE, GAMMA_M0 = 350.0, 290.0, 1.0  # P S350GD (EN 10346); P A500 grade B [S11]
KEEP = 0.34  # mm, rail_hold_keep (428): the station keeps this room to the stop


def wrap():
    """Each side's wrap from the bolt (bottom) to the leg's tangent point (strap_clamp.h)."""
    d = math.hypot(PIN_X, PIN_Z)
    beta = math.atan2(PIN_Z, PIN_X) - math.acos(R_BAND / d)
    return math.pi / 2 + beta  # from the bottom (-pi/2) up to beta


def slip(f, mu):
    """The moment about the tube at which the rail with its strap and saddle turns on the tube.

    Locked in by tightening (265): T(phi) = F exp(-mu phi) from the ears, T_p at each pin.
    (a) Gross slip with the band's length held: the band then carries T1 = T2 exp(mu pi) end to
        end with the same integral of tension, so the band's moment is mu r N_b (N_b the locked
        integral of T, its normal force), and the saddle takes T1 + T2 down: mu R (T1 + T2).
    (b) The pins' belt: the pins' tensions shift but keep their sum 2 T_p (the stiffer reading,
        the band near the ears not mobilised): band r 2 T_p tanh(mu pi / 2), saddle mu R 2 T_p.
    The lower of the two is the slip moment.
    """
    th = wrap()
    tp = f * math.exp(-mu * th)
    nb = 2 * f * (1 - math.exp(-mu * th)) / mu
    t1 = mu * nb / (1 - math.exp(-2 * mu * th))
    t2 = t1 * math.exp(-2 * mu * th)
    a = R_BAND * (t1 - t2) + mu * R_SADDLE * (t1 + t2)
    b = R_BAND * 2 * tp * math.tanh(mu * th) + mu * R_SADDLE * 2 * tp
    return min(a, b), a, b, tp


def tab(width):
    r = HOLE_D / 2
    across = math.sqrt(r * r - (TAB_T_PLAY / 2) ** 2) - width / 2
    shear = width * TAB_T_STRENGTH * FY_RAIL / math.sqrt(3) / GAMMA_M0  # 287 T1's form
    bearing = TAB_T_STRENGTH * WALL * 1.5 * FY_TUBE / GAMMA_M0  # 287 T2's form
    stop = min(shear, bearing)
    return across, shear, bearing, stop, stop * R_TUBE


def roll_by_impulse(j, t, ms, inertia, x=HOLE_X, dt=1e-7):
    """Roll reached by a triangular kick of impulse j over t at x against the slip moment ms."""
    w = th = tt = 0.0
    peak = 2 * j / t
    while True:
        f = peak * (1 - abs(2 * tt / t - 1)) if tt < t else 0.0
        m = f * x
        a = (m - ms) / inertia if (w > 0 or m > ms) else 0.0
        w = max(0.0, w + a * dt)
        th += w * dt
        tt += dt
        if tt > t and w <= 0:
            return math.degrees(th)


def loads():
    """Moments about the tube on one interior rail (half of each of two modules), N m."""
    g = 9.81
    q12 = 0.5 * 1.20 * 12.0**2
    v_site = 45.0 * 0.91
    q_site = 0.5 * 1.20 * v_site**2
    cp = 0.25 * MOD_L
    a = [
        (
            "A1",
            "capture side push on the flange, 25 N at the rail top",
            25 * TOP_Z,
            "443 / tack_capture_side (SCHUNK AGE-F, <= 25 N) x 124 mm",
        ),
        (
            "A2",
            "capture up push, 46 N at a hole",
            46 * HOLE_X,
            "443 R1 / tack_capture_up (<= 46 N) x 395 mm",
        ),
        (
            "A3",
            "rivet arm's seating push, 150 N at a hole",
            150 * HOLE_X,
            "tack_push_seat (50-150 N, ours) x 395 mm",
        ),
        (
            "A4",
            "rivet set's pull (8-16 kN)",
            0.0,
            "tack_set_peak: reacted inside the tool, nose on the head (US 7,313,851 B2)",
        ),
        (
            "A5",
            "module resting on one end of its rail",
            MOD_M * g * RAIL_L / 2,
            "kLargestAssemblyMoment's form at the 790 rail's 850: 32.4 x 9.81 x 0.425",
        ),
        (
            "A6",
            "gust 12 m/s on a placed module before its rivets",
            q12 * MOD_A * 0.85 * cp,
            "the count's wind (wind_gust cap 12; wind_cn_flat_up 0.85 at wind_cp_chord d/4, EN 1991-1-4 7.3(6))",
        ),
        (
            "A1-3+A6",
            "all at once (capture, seat push, gust)",
            25 * TOP_Z + 46 * HOLE_X + 150 * HOLE_X + q12 * MOD_A * 0.85 * cp,
            "sum",
        ),
    ]
    s = [
        (
            "S1",
            "-2,400 Pa uniform, module off centre 2.20",
            2400 * MOD_A * MOD_OFF,
            "283's rating x 2.701 m2 x the module's play across (bay/sources.md)",
        ),
        ("S2", "+5,400 Pa uniform, module off centre 2.20", 5400 * MOD_A * MOD_OFF, "as S1"),
        (
            "S3",
            "in-plane shear, 4 x 190 N at the module plane",
            4 * 190 * TOP_Z,
            "282's shear a fastener (upper bound), 287 T1",
        ),
        (
            "S4",
            "site design wind on the flat module",
            q_site * MOD_A * 0.85 * cp,
            "AS/NZS 1170.2 region A V500 45 m/s x Mz,cat 0.91 (TC2, z <= 3 m) = %.1f m/s, q %.0f Pa;"
            " the count's cn 0.85 at d/4" % (v_site, q_site),
        ),
        (
            "S5",
            "-2,400 Pa as one resultant at d/4",
            2400 * MOD_A * cp,
            "EN 1991-1-4 7.3(6) eccentricity on the whole rating (bound)",
        ),
        ("S6", "+5,400 Pa as one resultant at d/4", 5400 * MOD_A * cp, "as S5"),
    ]
    return a, s


def main():
    print(
        "Wrap each side %.4f rad (%.1f deg); preload nominal %.0f N, low %.0f N"
        % (wrap(), math.degrees(wrap()), F_NOM, F_LOW)
    )
    print(
        "\nSlip moment (N m): mu, preload -> gross slip (a), pins' belt (b), slip = min; pin tension"
    )
    table = {}
    for mu, src in MU.items():
        for f in (F_NOM, F_LOW):
            m, a, b, tp = slip(f, mu)
            table[(mu, f)] = m
            print(
                "  mu %.2f  F %5.0f  (a) %5.0f  (b) %5.0f  slip %5.0f  T_pin %5.0f   %s"
                % (mu, f, a, b, m, tp, src)
            )
    floor = table[(0.20, F_LOW)]
    design = table[(0.30, F_NOM)]
    print("  floor (mu 0.20, F low) %.0f; design (mu 0.30, F nominal) %.0f" % (floor, design))

    a, s = loads()
    print("\nLoads on an interior rail and the strap's slip margin (floor / design):")
    for rid, what, m, src in a + s:
        mf = "%.1f / %.1f" % (floor / m, design / m) if m > 0 else "inf"
        print("  %-8s %-48s %8.1f N m  margin %-13s  %s" % (rid, what, m, mf, src))

    print(
        "\nA7: the mandrel's break (tack_break_impulse 0-5 N s, tack_break_time 0.5-2 ms), up at a hole"
    )
    i_rail = RAIL_M * RAIL_L**2 / 12 + RAIL_M * 0.09**2
    i_mod = MOD_M * MOD_L**2 / 12 + MOD_M * 0.14**2
    print("  inertia about the tube: rail %.3f, module %.2f kg m2" % (i_rail, i_mod))
    for j, t in ((5.0, 0.0005), (2.5, 0.00125), (5.0, 0.002)):
        pk = 2 * j / t * HOLE_X
        print(
            "  J %.1f N s over %.2f ms: peak %6.0f N m (margin %.2f); roll reached, rail with its"
            " module %.4f deg (rail alone, a bound: %.3f)"
            % (
                j,
                t * 1e3,
                pk,
                floor / pk,
                roll_by_impulse(j, t, floor, i_rail + i_mod),
                roll_by_impulse(j, t, floor, i_rail),
            )
        )

    print(
        "\nThe tab (R2): width, play across, shear, wall bearing, stop force, stop moment, stop angle"
    )
    stops = {}
    for w in (12.0, 10.0):
        across, sh, br, st, ms = tab(w)
        stops[w] = (across, ms)
        print(
            "  %4.1f mm  +/-%.3f mm  shear %5.0f N  bearing %5.0f N  stop %5.0f N  %4.0f N m  "
            "centred %.2f deg, room %.2f-%.2f mm = %.2f-%.2f deg"
            % (
                w,
                across,
                sh,
                br,
                st,
                ms,
                math.degrees(across / (R_TUBE * 1e3)),
                KEEP,
                2 * across - KEEP,
                math.degrees(KEEP / 62),
                math.degrees((2 * across - KEEP) / 62),
            )
        )
    print("  0.5 deg relative roll is %.3f mm of room at r 62" % (math.radians(0.5) * 62))

    print(
        "  (A7 is a kick: the rail with its module turns less than the 0.31 deg the station keeps"
        " to either tab's stop, so neither tab is reached)"
    )
    print("\nWhere the strap slips (R2): moment beyond the slip, the tab's force, held?")
    for rid, what, m, src in s:
        for name, ms in (("floor", floor), ("design", design)):
            if m <= ms:
                continue
            need = (m - ms) / R_TUBE
            line = "  %-4s %-7s %6.0f N m over the slip: tab needs %6.0f N;" % (
                rid,
                name,
                m - ms,
                need,
            )
            for w in (12.0, 10.0):
                held = need <= tab(w)[3]
                line += "  %2.0f mm %s" % (w, "holds at its stop" if held else "overrun")
            print(line)
    print(
        "  a static moment between the slip and slip + stop is the only one the tab holds: "
        "%.0f-%.0f N m (floor), %.0f-%.0f (design); same at both widths"
        % (floor, floor + stops[12.0][1], design, design + stops[12.0][1])
    )
    for w in (12.0, 10.0):
        across, ms = stops[w]
        print(
            "  site wind for that band with the %2.0f mm tab: %.1f-%.1f m/s (S4's moment ~ v^2)"
            % (
                w,
                45 * 0.91 * math.sqrt(floor / s[3][2]),
                45 * 0.91 * math.sqrt((floor + ms) / s[3][2]),
            )
        )

    print(
        "  share of rails whose stop the slip reaches within 0.5 deg (room <= 0.541 mm on the"
        " loaded side; the tab's place in its hole normal, sigma the hole's round, 428's rows):"
    )
    for cls, sig in (("class 2", 1.0 / 3), ("class 1", 2.0 / 3)):
        line = "    %s (sigma %.3f mm):" % (cls, sig)
        for w in (12.0, 10.0):
            across = stops[w][0]
            z = (across - math.radians(0.5) * 62) / sig
            line += "  %2.0f mm %4.1f %%" % (w, 50 * math.erfc(z / math.sqrt(2)))
        print(line)


if __name__ == "__main__":
    main()
