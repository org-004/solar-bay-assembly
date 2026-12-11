"""Task 522: how much a stowed tracker's motion in wind multiplies the moment on one rail's strap.

Stdlib only. `python3 -I docs/rover-cell-strap-dynamics/factor.py` prints R1's table of published
dynamic factors, each brought to the basis of 508's governing moment W6 (mean C_M 0.11 applied at
the 3 s gust's pressure, 712 N m a rail), the chosen factor and the landed M12 strap's B3 margin at
it and at the table's highest credible figure (hold.py's inputs, mu 0.20, torque -10 %), and a
short bound for a galloping tracker (R4). It exits 1 if B3 is under 1.0 at the chosen factor.
Basis letters: P published (source named), D derived here, E ours (an engineering reading).
"""
import importlib.util
import math
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "hold", os.path.join(_HERE, "..", "rover-cell-strap-hold", "hold.py"))
hold = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hold)

# ---------------------------------------------------------------- the strap and the moment (510, 508)
F_NOM = hold.preload(hold.T12, hold.D12)                       # D 35.0 kN (M12 at 84 N m, K 0.20)
HOLD_FLOOR = hold.slip((1 - hold.TORQUE_TOL) * F_NOM, 0.20, t_band=hold.BAND_T / 1e3)[0]  # D 1,465 N m
CM_W6 = hold.governing()[2]                                    # P Chen 2026 Fig. 7a, 0.11 (+/-0.005)
M_W6 = CM_W6 * hold.UNIT                                       # D 712 N m a rail at the 3 s gust's q
B3_FACTOR = 2.0                                                # hold.py's B3 (Pfahl 2018 s. 1.3)

# ---------------------------------------------------------------- bringing a figure to W6's basis
# Every tracker figure below is referenced to the 10-min mean wind's pressure at the tube's height.
# W6 applies its mean C_M at the 3 s gust's pressure (AS/NZS 1170.2's V = 45 x 0.91 = 41.0 m/s at
# z <= 3 m), so a peak referenced to the mean pressure is brought to W6's basis by dividing by
# G^2, G = V_3s / V_10min at the tube's height. Multiplying W6 by a mean-referenced factor would
# count the gust twice.
G_V = 3.7            # P peak factor of upwind velocity, AS/NZS 1170.2 cl. 6 (V_mean = V_des/(1+g_v I_h));
#                      Flay (18th AFMC, paper 393): max gust = mean + 3.7 sigma within a few %
HOURLY_TO_10MIN = 1.05  # P Durst (ASCE 7 commentary Fig. C26.5-1): V_600 / V_3600 = 1.05
I_CODE = 0.20        # P AS/NZS 1170.2 TC2 I_u at 5 m as drawn in Zaracho 2025 Fig. 3.2b (read +/-0.01)
I_ZARACHO = 0.28     # P Zaracho 2025 Fig. 3.2b, tunnel I_u at h = 2 m full scale (read +/-0.015)
G_FLOOR = 1.43       # P Durst: V_3s / V_600 at 10 m in open terrain (1.52 / 1.05 / 1.01); the least G
#                      at or below 10 m, so the largest factor any of these figures can be given


def gust(i_u):
    """D 3 s gust over the 10-min mean at the tube's height."""
    return (1 + G_V * i_u) / HOURLY_TO_10MIN


def on_w6(cm_peak_mean_q, g):
    """D a peak C_M on the mean pressure, as a multiple of W6 (mean C_M 0.11 on the gust's pressure)."""
    return cm_peak_mean_q / g ** 2 / CM_W6


# ---------------------------------------------------------------- R1: the published figures
# Chen et al. 2026 (Appl. Sci. 16:4843), first row R1, -10..+5 deg, sectional coefficients from 14
# sections of 6 taps a surface (a strip, about a rail's width): mean 0.0997 (largest section ~0.11)
# from Fig. 7a; RMS from Fig. 8a, read here: 0.040-0.048 at -10 deg, 0.050-0.060 at -5 deg,
# 0.045-0.055 at 0 / +5 deg (read +/-0.003). Peak = mean + g sigma, g 3.5 (E, 10 min) to 4.0 (E).
CHEN_MEAN, CHEN_RMS, CHEN_RMS_HI = 0.11, 0.060, 0.063
ZAR_RIGID_NORMAL, ZAR_RIGID_OBLIQUE, ZAR_READ = 0.37, 0.50, 0.02  # P Zaracho Fig. 4.2a (read)
ZAR_AERO = 0.40                                                    # P Zaracho Fig. 4.3b (read)
PFAHL_PEAK, PFAHL_G, PFAHL_DMF = 0.22, 1.6, 2.0                    # P Pfahl 2018 (hold.py W5, B3)

ROWS = []   # id, source, case, covers, published figure, (on W6: at its own flow, code, floor), note


def row(rid, src, case, covers, published, own, code, floor, note):
    ROWS.append(dict(id=rid, src=src, case=case, covers=covers, pub=published,
                     own=own, code=code, floor=floor, note=note))


def build():
    g_code, g_zar = gust(I_CODE), gust(I_ZARACHO)
    beta_hi = 2.41
    row("T1", "Chen et al. 2026, Appl. Sci. 16:4843, Fig. 20, Eq. 5",
        "8 rows, R1 corner zone Q1 (row ends); tilt -60..60 enveloped; 1:30 rigid model + FE time "
        "history, damping 3 %, f 1.2-2.2 Hz; ASCE cat. C; on the 10-min mean (w0 0.3 kPa)",
        "buffeting incl. resonance; no galloping (rigid loads)",
        "beta_z = (mean + G sigma)/mean of the twist: Q1 2.07-2.41, Q3 1.98-2.23, Q2 1.85-1.92",
        None, on_w6(beta_hi * CHEN_MEAN, g_code), on_w6(beta_hi * CHEN_MEAN, G_FLOOR),
        "the tunnel's I_u at h not stated: own-flow G unknown")
    row("T2", "Chen et al. 2026, Fig. 7a mean, Fig. 8a RMS (read here)",
        "first row R1, -10..+5 deg (W6's case), sectional strip, normal wind",
        "buffeting, rigid (no motion)",
        "local mean 0.11, RMS up to 0.060 (+/-0.003): peak (g 3.5) %.3f on mean q" %
        (CHEN_MEAN + 3.5 * CHEN_RMS),
        None, on_w6(CHEN_MEAN + 3.5 * CHEN_RMS, g_code), on_w6(CHEN_MEAN + 4.0 * CHEN_RMS_HI, G_FLOOR),
        "floor column at g 4.0 and RMS 0.063")
    row("T3", "Zaracho 2025, PhD thesis JCU, Fig. 4.2a (with Ginger)",
        "isolated row (first-row exposure), 1:20 rigid, 0 deg, theta 0-180, whole 14.4 m model, "
        "AS/NZS TC2 flow, I_u 0.28 at h 2 m; average of 5 runs' 10-min peaks",
        "buffeting, rigid (no motion)",
        "peak C_M on mean q: 0.30-0.37 at theta 0-30, 0.50 at theta 140 (read +/-0.02)",
        on_w6(ZAR_RIGID_OBLIQUE, g_zar), on_w6(ZAR_RIGID_OBLIQUE, g_code),
        on_w6(ZAR_RIGID_OBLIQUE, G_FLOOR), "theta 140; normal wind (0.37): %.2f / %.2f own / code"
        % (on_w6(ZAR_RIGID_NORMAL, g_zar), on_w6(ZAR_RIGID_NORMAL, g_code)))
    row("T4", "Zaracho 2025, Fig. 4.3b, aeroelastic model I-c (l/b 8)",
        "isolated row, 0 deg, theta 0-180, U_h 7.5 m/s model scale (below its U_cr), same flow",
        "buffeting with the model's own motion, below U_cr",
        "peak C_M 0.40 at theta 180, 0.15-0.30 elsewhere (read +/-0.02); mean ~0",
        on_w6(ZAR_AERO, g_zar), on_w6(ZAR_AERO, g_code), on_w6(ZAR_AERO, G_FLOOR),
        "motion does not raise the peak over the rigid model's at 0 deg")
    row("T5", "Pfahl 2018 Table 1/7 (Peterka & Derickson 1992) x s. 1.3 (Vasquez-Arango 2015)",
        "heliostat in stow (not a tracker): peak hinge moment x dynamic magnification",
        "buffeting incl. resonance; heliostat, general",
        "peak c_MHy 0.20-0.22 on mean q (G 1.6) x ~2 'on conventional structures'",
        on_w6(PFAHL_PEAK * PFAHL_DMF, PFAHL_G), on_w6(PFAHL_PEAK * PFAHL_DMF, g_code),
        on_w6(PFAHL_PEAK * PFAHL_DMF, G_FLOOR), "not tracker-specific; the source of hold.py's B3 '2'")
    row("T6", "Rohr, Bourke & Banks 2015, 14th ICWE (CPP, for NEXTracker)",
        "isolated / edge trackers stowed flat; CFD + section model; damping 3-15 %",
        "torsional galloping (instability)",
        "most unsheltered trackers stowed flat can gallop below 40 m/s (3 s gust at panel height); "
        "weakly sensitive to 3-15 % damping; avoid by stow policy, damping, stiffness",
        None, None, None, "no finite factor: above U_cr the motion grows")
    row("T7", "Enshaei, Chowdhury, Sauder & Banks 2023, ICWE16 (CPP)",
        "first row, 0 deg, dozens of multi-row aeroelastic tracker models, damping < 30 % critical",
        "low-tilt instability (cyclical torsional divergence)",
        "explosive at U_cr: 30 -> 60 deg peak-to-peak; U_cr = K sqrt(GJ/S)/(L sqrt(rho)), as a gust",
        None, None, None, "no finite factor; U_cr set by the tube's GJ and span")
    row("T8", "Souza et al. 2025, ISES SWC2025-0299 (Brametal HexaTracker, CPP tests)",
        "6-row aeroelastic, stow angles and damping varied",
        "instability (U_cr)",
        "lowest U_cr at 0 deg, still > 50 m/s; higher tilts > 70 m/s (the tunnel's limit)",
        None, None, None, "a maker's published U_cr above our 41.0 m/s")
    row("T9", "Martinez-Garcia et al. 2021, Eng. Struct. 243:112682 (via Zaracho 2025, Chen 2026)",
        "1P tracker aeroelastic, stability diagram U_cr vs tilt",
        "instability (SDOF flutter / galloping)",
        "critical tilts 20-30 deg and -20..-15 deg; DAF methods do not capture it",
        None, None, None, "figure not read here (paywalled)")
    row("T10", "Taylor & Browne 2020 JWEIA 197:104056 (via Zaracho 2025 s. 2)",
        "multi-row array, pressure integration + buffeting (HPIB)",
        "buffeting; self-excited forces at high speed",
        "mean C_M 0 deg 0.05 (hold.py W3); DAF figures not read (paywalled)",
        None, None, None, "'self-excited forces ... peak moments far exceeding' DAF methods")


def margin(factor):
    return HOLD_FLOOR / (M_W6 * factor)


# ---------------------------------------------------------------- R4: a short bound if it gallops
MODULE_KG = 291.60 / 9          # P library parts.md: 9 modules 291.60 kg
I_MODULE = MODULE_KG * hold.MOD_L ** 2 / 12   # D a 2.382 m chord plate about its middle (one rail's share)
AMP = math.radians(30.0)        # P Enshaei 2023: 60 deg peak to peak once unstable
F_GALLOP = (0.73, 1.0, 1.42)    # P Nextracker US 12,665,540 B2 first modes 0.73 (no damper) - 1.42 Hz;
#                                 Rohr 2015 'natural frequencies near 1 Hz'
CM_TWISTED = 0.15               # P hold.py B1: largest mean C_M within +/-30 deg (Zaracho 2025, 20 deg)


def main():
    build()
    g_code, g_zar = gust(I_CODE), gust(I_ZARACHO)
    print("Task 522: the dynamic factor on the rail's strap (landed O1b, M12 at %.0f N m)" % hold.T12)
    print("  hold floor (mu 0.20, torque -10 %%): %.0f N m; W6 = C_M %.3f at the 3 s gust's q %.0f Pa = %.1f N m"
          % (HOLD_FLOOR, CM_W6, hold.Q_SITE, M_W6))
    print("  B3 today: factor %.2f -> %.1f N m, margin %.3f; the factor the strap can take: %.3f"
          % (B3_FACTOR, B3_FACTOR * M_W6, margin(B3_FACTOR), HOLD_FLOOR / M_W6))
    print("  gust over 10-min mean at the tube, G = (1 + %.1f I_u) / %.2f: code I_u %.2f -> G %.3f (G^2 %.2f); "
          "Zaracho's tunnel I_u %.2f -> %.3f (%.2f); floor (Durst, 10 m) %.2f (%.2f)"
          % (G_V, HOURLY_TO_10MIN, I_CODE, g_code, g_code ** 2, I_ZARACHO, g_zar, g_zar ** 2,
             G_FLOOR, G_FLOOR ** 2))
    print("\nR1: published dynamic figures for single-axis trackers in or near stow, each on W6's basis")
    print("  (factor = peak moment a rail / 712 N m; 'own' at the source's own turbulence, 'code' at "
          "AS/NZS TC2's, 'floor' at the least gust factor)")
    fmt = lambda v: "   -  " if v is None else "%6.2f" % v
    print("  %-4s %6s %6s %6s  %s" % ("id", "own", "code", "floor", "source / case / covers / published / note"))
    for r in ROWS:
        print("  %-4s %s %s %s  %s" % (r["id"], fmt(r["own"]), fmt(r["code"]), fmt(r["floor"]), r["src"]))
        print("  %27s case: %s" % ("", r["case"]))
        print("  %27s covers: %s" % ("", r["covers"]))
        print("  %27s published: %s" % ("", r["pub"]))
        print("  %27s note: %s" % ("", r["note"]))

    tracker = [r for r in ROWS if r["id"] in ("T1", "T2", "T3", "T4")]
    chosen_row = max(tracker, key=lambda r: r["code"])
    chosen = chosen_row["code"]
    # highest credible: each tracker row at the upper end of its reading and the least gust factor
    # consistent with its own flow (Zaracho's flow is measured: the code's lower I_u, less 0.01, is
    # its least credible G; Chen's flow at h is not stated: the Durst floor)
    hi_rows = [
        ("T1", "Chen beta_z 2.41 at the floor G", on_w6(2.41 * CHEN_MEAN, G_FLOOR)),
        ("T2", "Chen local peak, g 4.0, RMS 0.063, floor G", on_w6(CHEN_MEAN + 4.0 * CHEN_RMS_HI, G_FLOOR)),
        ("T3", "Zaracho rigid 0.52 at I_u 0.19", on_w6(ZAR_RIGID_OBLIQUE + ZAR_READ, gust(I_CODE - 0.01))),
        ("T4", "Zaracho aeroelastic 0.42 at I_u 0.19", on_w6(ZAR_AERO + ZAR_READ, gust(I_CODE - 0.01))),
    ]
    hi = max(hi_rows, key=lambda r: r[2])
    print("\nR2: the chosen factor and B3 (hold %.0f N m floor against W6 x factor)" % HOLD_FLOOR)
    print("  chosen: %.2f = the largest tracker-specific buffeting figure at the code's turbulence (%s)"
          % (chosen, chosen_row["id"]))
    print("    -> moment %.0f N m, B3 margin %.2f: %s" % (chosen * M_W6, margin(chosen),
                                                       "HOLDS" if margin(chosen) >= 1 else "DOES NOT HOLD"))
    print("  highest credible figures (upper reading, least consistent gust factor):")
    for rid, what, v in hi_rows:
        print("    %-4s %-45s %.2f -> margin %.2f" % (rid, what, v, margin(v)))
    print("  highest credible: %.2f (%s) -> %.0f N m, B3 margin %.2f: %s"
          % (hi[2], hi[0], hi[2] * M_W6, margin(hi[2]), "HOLDS" if margin(hi[2]) >= 1 else "DOES NOT HOLD"))
    print("  the table's largest printed figure, Chen's beta_z 2.41, put on W6 as published (counts the gust "
          "twice; not credible): %.0f N m, margin %.2f" % (2.41 * M_W6, margin(2.41)))
    t3 = [r for r in ROWS if r["id"] == "T3"][0]["floor"]
    print("  bound, not credible: T3's peaks (measured in I_u 0.28) at the 10 m gust factor 1.43: %.2f, margin %.2f"
          % (t3, margin(t3)))
    print("  hold.py's B3 factor 2.00 sits %.2f x above the highest credible figure" % (2.0 / hi[2]))

    print("\nR4: if the tracker gallops (a short bound; the tracker's design, not the strap, must prevent it)")
    print("  module %.1f kg, inertia about the tube %.1f kg m2 (one rail's share), +/-%.0f deg"
          % (MODULE_KG, I_MODULE, math.degrees(AMP)))
    aero = CM_TWISTED * hold.UNIT
    for f in F_GALLOP:
        inert = I_MODULE * (2 * math.pi * f) ** 2 * AMP
        quad, lin = math.hypot(aero, inert), aero + inert
        print("  f %.2f Hz: inertia %4.0f N m + aero (C_M %.2f) %4.0f N m: in quadrature %4.0f (margin %.2f), "
              "summed %4.0f (margin %.2f)" % (f, inert, CM_TWISTED, aero, quad, HOLD_FLOOR / quad, lin,
                                              HOLD_FLOOR / lin))
    print("  (a galloping tracker at 41 m/s is a failed tracker: torque tube, drive and modules are its "
          "limits; Rohr 2015, Array 2020)")
    ok = margin(chosen) >= 1.0
    print("\nB3 at the chosen factor %.2f: margin %.2f (limit 1.00): %s" % (chosen, margin(chosen),
                                                                          "PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
