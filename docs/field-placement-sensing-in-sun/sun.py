#!/usr/bin/env python3
"""Task 439: light at the field rover's joint looks, and the fixes (standard library only).

python3 -I sun.py --check   prints R2's light tables, the reference days' hours and R3's fix table.
Basis of each input is in the comment beside it: published (linked in README.md), derived, or ours.
"""
import math
import sys

# --- sensors: the light at which the maker SHOWS each working (klux); None = none published ---
SENSORS = [
    # id, name, shown klux, condition (short)
    ("G50", "LMI Gocator 2350 (joint)", None, "none published; 'highly sensitive to ambient light'"),
    ("G80", "LMI Gocator 2380 (far saddle)", None, "none published (same 2300 datasheet)"),
    ("K84", "Keyence LJ-X8400 (joint, alt.)", 10.0, "incandescent, white paper, on the head"),
    ("Z60", "Zivid 2+ M60 (P1 snapshot)", 3.0, "1.5-3 klux tested upper limit"),
    ("PRS", "Mech-Eye PRO S (replacement)", 80.0, "80,000+ lux at 1 m, field test"),
]

# --- site and rows ---
LAT = -35.06            # site of 415's weather record (ERA5 point -35.06, 147.42): published (site report)
DAYS = [("21 Dec (summer)", 355), ("20 Mar (equinox)", 79), ("21 Jun (winter)", 172)]

# --- daylight (clear sky) ---
E_DN0, K_EXT = 127.5, 0.21   # klux; direct normal = E_DN0 exp(-K_EXT m): ours (clear-sky form; 103 klux at m=1)
RHO = 0.20                   # ground albedo: ours (bare soil 0.15-0.30)
SKY_SEEN = 0.5               # share of sky the look sees beside the bays: ours
GROUND_SEEN = 0.5            # share of lit ground the look sees (bay and rover shadow the rest): ours

# --- geometry (spec's Context; ours where marked) ---
W, L = 2.382, 10.616         # bay width across and length along (parts.md): published (ours to the program)
LOOKS = {
    # name: (target along from the carried modules' edge, + beyond it, m; depth of carried module plane above it;
    #        depth of placed module plane above it; gap from carried edge to placed modules' edge)
    "P1 snapshot of the placed end (hand-over pose)": (0.26, 0.33, 0.15, 0.36),   # 0.26: hand-over (rover.md);
    # 0.33 = 0.15 module plane over the axis (ours) + 0.18 carried axis over seated (rover.md); gap 0.36 ours
    "P3-P8 profilers, joint 0.05 m under the carried edge": (-0.05, 0.15, 0.15, 0.10),  # gap 0.10 ours
    "P3-P8 profilers, joint 0.05 m beyond the carried edge": (0.05, 0.15, 0.15, 0.10),
}
GLINT_SPREAD = 10.0          # deg, spangled zinc's specular lobe half-width: ours
REFLECT = 0.61               # solar reflectance, new bare galvanised steel: published (LBNL table, secondary)


def air_mass(e):
    z = 90.0 - e
    return 1.0 / (math.cos(math.radians(z)) + 0.50572 * (96.07995 - z) ** -1.6364)  # Kasten-Young (NREL)


def daylight(e):
    """(direct normal, diffuse horizontal, global horizontal) klux for sun elevation e deg (clear sky)."""
    if e <= 0:
        return 0.0, 0.0, 0.0
    dn = E_DN0 * math.exp(-K_EXT * air_mass(e))
    dh = 0.8 + 15.5 * math.sqrt(math.sin(math.radians(e)))  # ours: clear-sky diffuse form
    return dn, dh, dn * math.sin(math.radians(e)) + dh


def shade_light(e):
    _, dh, gh = daylight(e)
    return SKY_SEEN * dh + RHO * GROUND_SEEN * gh


def in_rect(a, c, a0, a1):
    return a0 <= a <= a1 and abs(c) <= W / 2


def shaded(look, e, phi, both):
    """phi: sun azimuth from the along-row direction pointing over the carried bay (0), across (90),
    over the placed bay (180). both: count the placed bay's modules as well as the carried bay's."""
    x, dc, dp, gap = LOOKS[look]
    se, ce = math.sin(math.radians(e)), math.cos(math.radians(e))
    s_al, s_ac = ce * math.cos(math.radians(phi)), ce * math.sin(math.radians(phi))
    t = dc / se                                     # carried plane: along in [0, L] from its edge
    if in_rect(-x + t * s_al, t * s_ac, 0.0, L):
        return True
    if both:
        t = dp / se                                 # placed plane: along in [-gap-L, -gap]
        if in_rect(-x + t * s_al, t * s_ac, -gap - L, -gap):
            return True
    return False


def light(look, e, phi, both):
    """(in direct sun?, klux on the brightest face of the round target)."""
    if e <= 0:
        return False, 0.0
    base = shade_light(e)
    if shaded(look, e, phi, both):
        return False, base
    dn, _, _ = daylight(e)
    s_al = math.cos(math.radians(e)) * math.cos(math.radians(phi))
    return True, base + dn * math.sqrt(max(0.0, 1 - s_al ** 2))   # a tube always has a face square to the sun


def glint(e, phi):
    """Sun mirrored off the tube into a view square to the tube's axis: the along-row component of the sun's
    direction is kept by a cylinder, so it must be within the lobe of the view's (0)."""
    s_al = math.cos(math.radians(e)) * math.cos(math.radians(phi))
    return abs(math.degrees(math.asin(max(-1, min(1, s_al))))) <= GLINT_SPREAD


def sun(lat, n, hour):
    dec = 23.44 * math.sin(math.radians(360.0 / 365 * (284 + n)))      # Cooper
    w = 15.0 * (hour - 12.0)
    la, de, wr = map(math.radians, (lat, dec, w))
    se = math.sin(la) * math.sin(de) + math.cos(la) * math.cos(de) * math.cos(wr)
    e = math.degrees(math.asin(se))
    ca = (math.sin(de) - se * math.sin(la)) / (math.cos(math.radians(e)) * math.cos(la) + 1e-12)
    az = math.degrees(math.acos(max(-1, min(1, ca))))                   # from north
    return e, (az if w < 0 else 360 - az)


def rating_fail(klux, shown):
    return shown is None or klux > shown


def main():
    if "--check" not in sys.argv:
        print(__doc__)
        return
    print("R2a daylight, clear sky (ours/derived): elevation, direct normal, diffuse horiz., global horiz., in the bays' shade, klux")
    for e in (5, 10, 20, 30, 45, 60, 75, 90):
        dn, dh, gh = daylight(e)
        print(f"  {e:2d} deg  DN {dn:6.1f}  Dh {dh:5.1f}  Gh {gh:6.1f}  shade {shade_light(e):5.1f}")
    for both in (False, True):
        print(f"\nR2b light at each look, klux ('*' = in direct sun, 'g' = glint possible): "
              f"{'carried and placed bays' if both else 'carried bay only (spec geometry)'}")
        for look in LOOKS:
            print(f"  {look}")
            print("    elev " + "".join(f"{lab:>14}" for lab in ("along, over C", "across", "along, over P")))
            for e in range(10, 91, 10):
                cells = []
                for phi in (0, 90, 180):
                    d, k = light(look, e, phi, both)
                    cells.append(f"{k:7.1f}{'*' if d else ' '}{'g' if (d and glint(e, phi)) else ' '}")
                print(f"    {e:3d}  " + "".join(f"{c:>14}" for c in cells))
    print("\nR2c reference days at the site (lat %.2f, rows N-S; solar time; worst of the joint facing N or S;"
          " both bays' modules): hours with the look's light above each sensor's shown rating" % LAT)
    for name, n in DAYS:
        print(f"  {name}")
        for look in LOOKS:
            worst = []
            for h in range(4, 21):
                e, az = sun(LAT, n, h)
                if e <= 1:
                    continue
                ks = []
                for carried_az in (0.0, 180.0):             # carried bay to the north or to the south
                    ks.append(light(look, e, (az - carried_az) % 360, True))
                k = max(x[1] for x in ks)
                worst.append((h, e, k, any(x[0] for x in ks)))
            print(f"    {look}: " + ", ".join(f"{h:02d}h {e:4.1f}deg {k:5.1f}{'*' if d else ''}" for h, e, k, d in worst))
            for sid, sname, shown, _ in SENSORS:
                if look.startswith("P1") != (sid in ("Z60", "PRS")):
                    continue
                if shown is None:
                    print(f"      {sname:32s} shown      none: no published rating, every daylight hour unrated")
                    continue
                over = [h for h, _, k, _ in worst if rating_fail(k, shown)]
                print(f"      {sname:32s} shown {f'{shown:g} klux':>9}: "
                      f"{len(over)}/{len(worst)} daylight hours above ({', '.join(f'{h:02d}' for h in over) or '-'})")
    print("\nR3 fixes (published / ours as in README): time a look, mass, power, price, fits, seconds per bay, rover kg")
    base_s, gate_s, base_kg, gate_kg = 13.631, 15.0, 2445.1, 2600.0
    fixes = [
        # name, extra s (lo, hi), extra kg, power W, price, fits, works for
        ("F1 shrouds at the joint and far saddle (closed, <= 3 klux)", (0.0, 1.0), 30.0, "~0 (2 actuators, ours)", "$2-6k (ours)", "if open to the aisle in the entry", "K84 (10 klux), Z60 at its 3 klux limit; G50/G80 unknown"),
        ("F2 Mech-Eye PRO S for P1 (with F1)", (0.0, 0.30), 0.6, "not published (24 V DC)", "$10,350", "0.5-1.0 m standoff vs Zivid 0.3-1.1", "P1 to 80 klux: holds if F1 leaks"),
        ("F1 + F2 (adopted)", (0.0, 1.30), 30.6, "see rows", "~$12-16k a rover", "as F1, F2", "all looks"),
        ("F3 work at night or sun < 5 deg only", (0.0, 0.0), 0.0, "0", "lost daylight hours", "yes", "all (no sun), but not by day"),
    ]
    for name, (lo, hi), kg, w, price, fits, works in fixes:
        print(f"  {name}\n    +{lo:.2f}-{hi:.2f} s a bay -> {base_s + lo:.3f}-{base_s + hi:.3f} s (gate {gate_s}, "
              f"margin {gate_s - base_s - hi:.3f}); +{kg:.1f} kg -> {base_kg + kg:.1f} kg (gate {gate_kg:.0f}, "
              f"margin {gate_kg - base_kg - kg:.1f}); power {w}; price {price}; fits {fits}; works for {works}")


if __name__ == "__main__":
    main()
