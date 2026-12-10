"""The Hauler's running gear (the owner, 2026-12-10): the rover on stock 12-16.5 NHS skid-steer tyres and their
9.75 x 16.5 eight-hole steel wheels. Does it keep 2.0 m/s on run 365's design profile, what does the drive become
for the larger wheel, what does the rover weigh, and which figures of interfaces/rover_envelope.json follow?

python3 -I docs/rover-hauler/hauler.py           # prints every table and field (~5 min on 6 cores;
                                                 # HAULER_CACHE=<file> keeps the ride's runs)
python3 -I docs/rover-hauler/hauler.py --check   # exit 0 only if README.md holds every table printed and
                                                 # interfaces/rover_envelope.json holds every field printed

Run from the repository's root in a clone that has run 370's (658d05e), run 365's (7e751fd), run 352's (bae361f)
and run 360's (7e5233b) commits fetched; numpy and scipy. Nothing is modelled anew here: the ride is run 370's model
through task 379's pothole379.py (unchanged) with this wheel's radius, section, unsprung mass and stiffness, and the
drive and battery are task 362's sizing through task 379's envelope379.drive_at at this wheel's rolling radius and
mass. Basis marks as in the envelope: pub, der, ours.
"""
import importlib.util
import json
import math
import os
import pickle
import sys
from multiprocessing import Pool

ROOT = os.getcwd()
HERE = os.path.join(ROOT, "docs", "rover-hauler")
G = 9.81
IN, LB, PSI = 0.0254, 0.45359237, 6894.757


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    argv, sys.argv = sys.argv, sys.argv[:1]
    try:
        spec.loader.exec_module(m)
    finally:
        sys.argv = argv
    return m


Q = _load(os.path.join(ROOT, "docs", "rover-field-speed", "pothole379.py"), "pothole379")   # the ride (370's model)
E = _load(os.path.join(ROOT, "docs", "rover-drive", "envelope379.py"), "envelope379")       # the drive (362's sizing)
L = E.L                                                                                      # task 374's figures

# ---------------------------------------------------------------- the tyre and the wheel (pub)
TYRE = "12-16.5 NHS skid-steer, 12 ply (Titan 130A8)"
OD = round(33.59 * IN, 3)               # pub (Titan's catalogue row, read 2026-12-10): 33.59 in = 0.853 m
WIDTH = round(11.80 * IN, 3)            # pub (Titan): overall width 11.80 in = 0.300 m, on the 9.75 in rim
SLR_RATED = 15.52 * IN                  # pub (Titan): static loaded radius at the rated load and 80 psi
R_ROLL = round(100.48 * IN / (2 * math.pi), 4)   # pub (Titan): rolling circumference 100.48 in -> 0.4062 m
RATED_KG = 4180 * LB                    # pub (Titan): 4,180 lb at 80 psi (130 A8)
TYRE_KG = 55 * LB                       # pub (Titan): 55 lb = 24.9 kg
RIM_D = 16.5 * IN
SECTION_H = (OD - RIM_D) / 2            # der: 216.9 mm
RIM_KG = 17.3                           # pub (Sparex 9.75 x 16.5 skid-loader rim, listing; Titan's own is listed 40 lb)
ADAPTOR_KG = 3.0                        # ours, as task 379: hub adaptor, bolts, valve
WHEEL_KG = TYRE_KG + RIM_KG + ADAPTOR_KG
WHEEL_KG_BEFORE = 25.0                  # ours (task 379; frame_added_mass counts 4 of them)
P_DESIGN = 30 * PSI                     # pub: the lowest pressure of Firestone's Table S (skid-steer service)
LOAD_30, LOAD_80 = 1615.0, 2865.0       # kg, pub (Firestone load and inflation Table S, 12-16.5 NHS, <= 5 mph / 10 km/h)
STATIONARY = 1.58                       # pub (Table S note 2): +58 % stationary
PEAK_BOUND = LOAD_30 * STATIONARY       # kg: the table's 0 km/h bound at 30 psi, as task 379 took ISO 7867-2's
# Stiffness: no maker publishes it. Secant at the rated point, load x g / (OD / 2 - loaded radius), scaled to 30 psi
# by the table's own load ratio (a load table holds the deflection, so the load limit follows the stiffness): der.
K_RATED = RATED_KG * G / (OD / 2 - SLR_RATED)
K_TITAN = K_RATED * LOAD_30 / LOAD_80
K_BKT = (1900.0 * G / (32.5 * IN / 2 - 14.8 * IN)) * LOAD_30 / LOAD_80    # BKT Skid Power SK's sheet figures (pub, via search)
K_SOFT, K_DESIGN, K_CHECK = 285, 325, 350    # kN/m: BKT's, Titan's (the design: the stiffer binds the stroke), a stiff check
for _k in (K_SOFT, K_DESIGN, K_CHECK):
    Q.S.TYRES.setdefault(_k, 0.10)      # ours: run 128's damping ratio at 300 kN/m kept above it

# ---------------------------------------------------------------- the rover it rides on
TRACK, WB = E.S.TRACK, E.WB
OD_BEFORE, LENGTH_BEFORE = 0.728, 5.20
RAISE = (OD - OD_BEFORE) / 2            # der: the axle and with it the body, masts and cradles stand this much higher
M_RIDE, MU_RIDE = 2569.5, 101.5         # kg: the rover and the unsprung corner the ride was run at (checked below)
Q.VARIANTS["hauler"] = dict(r_wheel=OD / 2, m=M_RIDE, mu=MU_RIDE, section=SECTION_H, peak_kg=PEAK_BOUND,
                            label="12-16.5 wheel (r 0.4265 m)")
F0, Z0, RATIO = 1.25, 0.25, 1 / 3       # the strut as it is (task 379)
POINTS = [(1.25, 0.25), (1.25, 0.3), (1.25, 0.35), (1.4, 0.3)]
KS = (K_SOFT, K_DESIGN, K_CHECK)
HALF0 = Q.STROKE_HALF
STEP_MM = 5                             # ours: the half-stroke is lengthened in whole 5 mm


def ride():
    cache = os.environ.get("HAULER_CACHE")
    res = pickle.load(open(cache, "rb")) if cache and os.path.exists(cache) else {}
    todo = list({j for f, z in POINTS for k in KS for j in Q.cfg_jobs("hauler", f, z, k)} - set(res))
    if todo:
        with Pool(min(int(os.environ.get("HAULER_WORKERS", "6")), os.cpu_count() or 1)) as p:
            for i, (a, r) in enumerate(p.imap_unordered(Q.job, todo, chunksize=1), 1):
                res[a] = r
                if i % 100 == 0 or i == len(todo):
                    print(f"hauler: {i} / {len(todo)} runs", file=sys.stderr, flush=True)
        if cache:
            pickle.dump(res, open(cache, "wb"))
    return {(f, z, k): Q.evaluate(res, "hauler", f, z, k) for f, z in POINTS for k in KS}


def holds(e, half):
    return not e["bad_long"] and e["total"] <= half + 1e-9


def main():
    ev = ride()
    # The choice: the valving kept, the half-stroke lengthened to the whole 5 mm that holds at every stiffness.
    worst = max(ev[(F0, Z0, k)]["total"] for k in KS)
    half = max(HALF0, math.ceil(worst * 1e3 / STEP_MM) * STEP_MM / 1e3)
    add_mm = round((half - HALF0) * 1e3)
    stroke_kg = add_mm * Q.KG_PER_MM_HALF
    assert all(holds(ev[(F0, Z0, k)], half) for k in KS)
    least = max((f, z) for f, z in POINTS if all(holds(ev[(f, z, k)], half) for k in KS))
    least_t = max(ev[(*least, k)]["total"] for k in KS)

    # The drive and battery at this wheel, re-converged with the heavier wheels and the longer stroke.
    dm = E.DM + 4 * (WHEEL_KG - WHEEL_KG_BEFORE) + stroke_kg
    N = E.drive_at(R_ROLL, dm, "envelope362_at_hauler")
    m_empty, m_laden = N.M_ROVER, N.M_LADEN
    mu = WHEEL_KG + N.BILL["gear"] + N.D.PMS_KG + 5.0
    assert abs(m_empty - M_RIDE) < 2.0 and abs(mu - MU_RIDE) < 0.5, (m_empty, mu)
    drive = {k: N.rounded(k, v) for k, v in N.FIELDS.items()}
    with open(os.path.join(ROOT, "interfaces", "rover_envelope.json")) as fh:
        env = {x["name"]: x["value"] for x in json.load(fh)["fields"]}

    corner = m_laden * G / 4
    defl = corner / (K_DESIGN * 1e3)
    Q.setv("hauler")
    gas = Q.P.gas_l(F0) + Q.S.A_PL * half * 1e3
    susp_mass = round(L.SUSP_BEFORE + L.MASS_B + stroke_kg, 1)
    frame = round(310.0 + 4 * (WHEEL_KG - WHEEL_KG_BEFORE), 1)
    counted = round(1500.0 + 91.0 + drive["drive_added_mass_max"] + 3.642 + susp_mass + drive["battery_added_mass"]
                    + frame + 12.5, 1)
    length = round(WB + OD, 3)
    width = round(TRACK + WIDTH, 2)
    fields = {
        "width": width, "length": length, "height": round(0.85 + RAISE, 4),
        "ground_clearance": round(0.20 + RAISE, 4),
        "tube_axis_height_min": round(0.912 + RAISE, 4), "tube_axis_height_max": round(2.262 + RAISE, 4),
        "pile_free_span": round(7.20 + (length - LENGTH_BEFORE), 3),
        "tyre_section_width_max": WIDTH, "tyre_vertical_stiffness": K_DESIGN * 1e3,
        "tyre_deflection_ratio": round(defl / SECTION_H, 3), "tyre_outside_diameter": OD,
        "tyre_rolling_radius": R_ROLL, "tyre_inflation_pressure": round(P_DESIGN, -3),
        "tyre_rated_load_driving": LOAD_30,
        "suspension_frequency": F0, "suspension_damping_ratio": Z0, "suspension_rebound_ratio": round(RATIO, 3),
        "suspension_travel": round(worst, 4), "suspension_stroke_half": half,
        "suspension_least_frequency": least[0], "suspension_least_damping_ratio": least[1],
        "suspension_least_travel": round(least_t, 4), "suspension_added_mass": susp_mass,
        "suspension_locked_stiffness_min": round(1 / (1 / (K_SOFT * 1e3) + 1 / L.K_OIL), -3),
        "suspension_locked_stiffness_max": round(1 / (1 / (K_CHECK * 1e3) + 1 / L.K_OIL), -3),
        "frame_added_mass": frame, "mass_counted": counted,
    }
    fields.update(drive)

    md = E.md
    out = []
    out.append(("tyre", md(("the tyre and wheel", "before (task 379)", "the Hauler", "basis"), [
        ("tyre", "Trelleborg 180/90-16 AF302, 2.2 bar", f"**{TYRE}, 30 psi ({P_DESIGN / 1e5:.2f} bar)**", "pub (Titan; Firestone Table S)"),
        ("outside diameter, overall width", "728 mm, 175 mm (192 in service)", f"**{OD * 1e3:.0f} mm, {WIDTH * 1e3:.0f} mm**", "pub (Titan)"),
        ("rolling radius", "0.349 m", f"**{R_ROLL} m** (rolling circumference 100.48 in)", "pub (Titan)"),
        ("load limit at the design pressure, <= 10 km/h", "765 kg (driving, 2.2 bar)",
         f"**{LOAD_30:,.0f} kg** at 30 psi, the table's lowest pressure; laden corner {corner / G:.0f} kg ({LOAD_30 / (corner / G):.2f} x)",
         "pub (Firestone Table S)"),
        ("vertical stiffness (soft / design / check)", "205 / 215 / 235 kN/m",
         f"{K_SOFT} / **{K_DESIGN}** / {K_CHECK} kN/m (secant at the rated point {K_RATED / 1e3:.0f} at 80 psi; x {LOAD_30 / LOAD_80:.3f}: "
         f"Titan {K_TITAN / 1e3:.0f}, BKT {K_BKT / 1e3:.0f})", "der (no maker publishes it)"),
        ("static deflection laden, of section height", "32.6 mm of 160.8 mm = 0.203",
         f"{defl * 1e3:.1f} mm of {SECTION_H * 1e3:.1f} mm = **{defl / SECTION_H:.3f}**", "der"),
        ("peak tyre load bound", "1,288 kg", f"{PEAK_BOUND:,.0f} kg (the table's stationary + 58 % at 30 psi)", "pub"),
        ("wheel and tyre mass", "25 kg (ours)", f"**{WHEEL_KG:.1f} kg**: tyre {TYRE_KG:.1f} + rim {RIM_KG:.1f} + {ADAPTOR_KG:.1f}", "pub / pub / ours"),
    ])))
    rows = []
    for f, z in POINTS:
        for k in KS:
            e, r = ev[(f, z, k)], ev[(f, z, k)]["r"]
            rows.append((f"{f:g} Hz, {z:g}, 1:3", k, "**yes**" if not e["bad"] else "no", "**yes**" if holds(e, half) else "no",
                         Q.fmt_hold(e["hold"]), f"{r['wmin'] / 1e3:.2f}", f"{r['wmax'] / G:,.0f}", f"{r['sig'] / 1e6:.1f}",
                         f"{r['travel'] * 1e3:.1f} + {e['lean'] * 1e3:.1f} = {e['total'] * 1e3:.1f}",
                         f"{r['tyre_defl'] * 1e3:.0f} / {Q.P.RIM_HIT * SECTION_H * 1e3:.0f}", ", ".join(e["bad"]) or "-"))
    out.append(("ride", md(("strut, both bays", "tyre kN/m", "holds 2.0 at 100 mm half-stroke", f"holds 2.0 at {half * 1e3:.0f} mm",
                            "speed that holds m/s (100 mm)", "least wheel load kN (>= 0)", f"peak tyre kg ({PEAK_BOUND:,.0f})",
                            "tube MPa (174)", "travel mm: dynamic + lean", "tyre defl. mm / rim (0.75 section)", "binding at 100 mm"), rows)))
    ch = [f"- the strut's valving kept ({F0:g} Hz, zeta {Z0:g}, rebound : compression 1:3); half-stroke {half * 1e3:.0f} mm "
          f"(+{add_mm} mm, stroke {2 * half * 1e3:.0f} mm), +{stroke_kg:.2f} kg a rover for the stroke"]
    for k, lab in ((K_SOFT, "soft"), (K_DESIGN, "design, 30 psi"), (K_CHECK, "check")):
        e, r = ev[(F0, Z0, k)], ev[(F0, Z0, k)]["r"]
        ch.append(f"- at {k} kN/m ({lab}): travel {e['total'] * 1e3:.1f} of {half * 1e3:.0f} mm, least wheel load {r['wmin'] / 1e3:.2f} kN, "
                  f"peak tyre {r['wmax'] / G:,.0f} of {PEAK_BOUND:,.0f} kg, tube {r['sig'] / 1e6:.1f} of 174 MPa")
    ch.append(f"- gas at static load + half stroke {gas:.3f} of the 0.75 l HYDAC SBO210-0.75 (pub, 352)")
    ch.append(f"- the least point of the search inside {half * 1e3:.0f} mm at every stiffness: {least[0]:g} Hz, {least[1]:g}, {least_t * 1e3:.1f} mm")
    out.append(("choice", "\n".join(ch)))
    B0, B1, S0, S1 = E.N.BILL, N.BILL, E.N.S_NEW, N.S_NEW
    out.append(("drive", md(("the drive", "before (379, r 0.349 m)", f"the Hauler (r {R_ROLL} m, re-converged)", "change"), [
        ("start up 15 % at 1 m/s^2", f"{S0['start']:,.1f} N", f"{S1['start']:,.1f} N", f"{S1['start'] - S0['start']:+,.1f} N"),
        ("wheel torque peak", f"{S0['torque']:,.1f} N m", f"{S1['torque']:,.1f} N m", f"{(S1['torque'] / S0['torque'] - 1) * 100:+.1f} %"),
        ("gear ratio at 48 V", f"{B0['ratio']:.1f}:1", f"{B1['ratio']:.1f}:1", ""),
        ("motor torque cont. / peak (S1 18.5, 1.5x 27.75)", f"{B0['t_m_cont']:.1f} / {B0['t_m_peak']:.1f} N m",
         f"{B1['t_m_cont']:.1f} / {B1['t_m_peak']:.1f} N m", "fits" if B1["ok"] else "DOES NOT FIT"),
        ("power peak / continuous", f"{B0['p_peak']:,.0f} / {B0['p_cont']:,.0f} W", f"{B1['p_peak']:,.0f} / {B1['p_cont']:,.0f} W",
         f"{B1['p_peak'] - B0['p_peak']:+,.0f} / {B1['p_cont'] - B0['p_cont']:+,.0f} W"),
        ("wheel gear / drive mass", f"{B0['gear']:.2f} / {B0['mass']:.1f} kg", f"{B1['gear']:.2f} / {B1['mass']:.1f} kg", f"{B1['mass'] - B0['mass']:+.1f} kg"),
        ("battery: mass, cells in parallel", f"{E.N.CHOSEN['kg']:.1f} kg, {E.N.FIELDS['battery_cells_parallel']:.0f}",
         f"{N.CHOSEN['kg']:.1f} kg, {N.FIELDS['battery_cells_parallel']:.0f}", f"{N.CHOSEN['kg'] - E.N.CHOSEN['kg']:+.1f} kg"),
        ("unsprung a corner (wheel + gear + motor + slider)", f"{E.MU:.1f} kg", f"{mu:.1f} kg", f"{mu - E.MU:+.1f} kg"),
    ])))
    before = 2457.5
    out.append(("masses", md(("rover", "before", "the Hauler", "change"), [
        ("everything counted (mass_counted), gate 2,600 kg", f"{before:,.1f} kg", f"**{counted:,.1f} kg** (margin {2600 - counted:+.1f} kg)", f"{counted - before:+.1f} kg"),
        ("of it: wheels and tyres", "100.0 kg", f"{4 * WHEEL_KG:.1f} kg", f"{4 * (WHEEL_KG - WHEEL_KG_BEFORE):+.1f} kg"),
        ("of it: drive", "193.5 kg", f"{drive['drive_added_mass_max']:.1f} kg", f"{drive['drive_added_mass_max'] - 193.5:+.1f} kg"),
        ("of it: battery", "237.4 kg", f"{drive['battery_added_mass']:.1f} kg", f"{drive['battery_added_mass'] - 237.4:+.1f} kg"),
        ("of it: suspension", "109.5 kg", f"{susp_mass:.1f} kg", f"{susp_mass - 109.5:+.1f} kg"),
        ("laden with the bay of 9 (410.3 kg)", f"{before + 410.3:,.1f} kg", f"{counted + 410.3:,.1f} kg", ""),
        ("downhill wheel on 15 %, of the tyre's limit", "732 of 765 kg",
         f"{732.0 * (counted + 410.3) / (before + 410.3):.0f} of {LOAD_30:,.0f} kg", "der (377's 725 kg scaled by the laden mass)"),
    ])))
    out.append(("size", md(("the rover's size", "before", "the Hauler", "note"), [
        ("width", "1.29 m (the body over its wheels)", f"**{width:.2f} m** over the tyres (track {TRACK:.2f} + {WIDTH:.3f}); the body stays 1.29 m", "run 140's 1.40 m again"),
        ("length", "5.20 m (the body)", f"**{length:.3f} m** tyre to tyre (wheelbase {WB:.2f} + {OD:.3f}); no bumper", "the owner, 2026-12-10"),
        ("axle, body, masts and cradles raised", "-", f"**+{RAISE * 1e3:.1f} mm** ((853 - 728) / 2)", "der"),
        ("ground clearance", "0.200 m", f"{0.20 + RAISE:.4f} m", ""),
        ("height at rest (cradles lowered)", "0.850 m", f"{0.85 + RAISE:.4f} m", ""),
        ("tube axis, lowest to highest", "0.912 to 2.262 m", f"{0.912 + RAISE:.4f} to {2.262 + RAISE:.4f} m (the masts' stroke 1.35 m kept)",
         "placing at the design's pile tops 1.21-1.47 m needs the cradle from 1.016 m (run 140's 0.906 at 1.1 m, + 0.11)"),
        ("pile-free span the entry needs", "7.20 m", f"{7.20 + (length - LENGTH_BEFORE):.3f} m (one pile a bay gives 10.616)", "ours: longer by the tyres, not re-swept"),
        ("wheel top laden at rest / at full compression", "0.695 / 0.795 m", f"{OD - defl:.3f} / {OD - defl + half:.3f} m",
         f"against the lowered cradles' {0.85 + RAISE:.4f} m"),
    ])))
    text = "\n\n".join(f"<!-- table:{k} -->\n{v}\n<!-- /table:{k} -->" for k, v in out)
    print(text)
    print("\nfields:")
    for k, v in fields.items():
        print(f"  {k} = {float(v)!r}")
    if "--check" in sys.argv:
        doc = open(os.path.join(HERE, "README.md")).read()
        bad = [f"README.md lacks table {k}" for k, v in out if f"<!-- table:{k} -->\n{v}\n<!-- /table:{k} -->" not in doc]
        bad += [f"{k} {env.get(k)} != {v:g}" for k, v in fields.items()
                if env.get(k) is None or abs(env[k] - v) > 1e-6 * max(1.0, abs(env[k]))]
        print("\ncheck:", "README.md holds every table and the envelope every field" if not bad else "DIFFER: " + "; ".join(bad))
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
