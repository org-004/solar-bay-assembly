"""Task 379: the Trelleborg 180/90-16 AF302 at 2.2 bar, run 370's strut as task 379's ride model leaves it, and the
drive re-sized for the 16 in wheel, into interfaces/rover_envelope.json.

python3 -I docs/rover-drive/envelope379.py           # prints every table and field (~3 s)
python3 -I docs/rover-drive/envelope379.py --check   # exit 0 only if the envelope holds every field printed:
                                                     # this task's, task 374's soils and task 362's drive_* and battery_*

Run from the repository's root in a clone that has run 360's (org/360-drive-power, 7e5233b), run 352's
(org/352-find-whether-the-laden, bae361f) and run 370's (org/370-rover-pothole-speed, 658d05e) commits fetched;
numpy and scipy. The ride is not simulated here: its figures are read from docs/rover-field-speed/README379.md, which
docs/rover-field-speed/pothole379.py prints and checks. The drive and battery are task 362's envelope362.py run with
run 360's rolling radius 0.28 m (ours, 6.50-10) set to the AF302's 0.349 m and the rover's core mass raised by task
374's 0.4 kg and this task's stroke, then re-converged (gear, battery, mass). Output in envelope379_output.txt.
Basis marks as in the envelope: pub, der, ours.
"""

import importlib.util
import json
import math
import os
import re
import sys
import types

ROOT = os.getcwd()
G = 9.81
HERE = os.path.join(ROOT, "docs", "rover-drive")


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


L = _load(
    os.path.join(HERE, "envelope374.py"), "envelope374"
)  # task 374: before (its E is 362 at r 0.28)
E0 = L.E
S = L.S  # 352's geometry
DOC = open(os.path.join(ROOT, "docs", "rover-field-speed", "README379.md")).read()
POT = open(os.path.join(ROOT, "docs", "rover-field-speed", "pothole379.py")).read()

# ---------------------------------------------------------------- the tyre (pub: Trelleborg Agricultural Technical
# Manual pp. 180-181 via run 377; der: run 377 and here)
TYRE = "Trelleborg 180/90-16 AF302"
OD, RIM_D = 0.728, 16 * 0.0254  # pub / pub (4.00E x 16 rim)
SECTION_H = (OD - RIM_D) / 2  # der: 160.8 mm
W_NEW, W_SERVICE = 0.175, 0.192  # pub: section width new, maximum in service
R_ROLL = (
    0.349  # der (task 379's figure from run 377's maker data; between loaded 0.332 and free 0.364)
)
P_DESIGN = 2.2e5  # Pa: the design pressure (run 377: 2.1-2.2 bar needed on the 15 % grade)
LOAD_DRIVE = 765.0  # kg: pub, driving rating at 2.2 bar, 10 km/h (720 at 2.0 bar)
K_DESIGN, K_CHECK = (
    215e3,
    235e3,
)  # der (run 377: 146-215 kN/m at 2.2 bar; 235 the stiff check, task 379)
PEAK_BOUND = (
    1288.0  # kg: ISO 7867-2 Table 1's 0 km/h bound, 230 % of the A8 rating (by analogy, run 377)
)
GRADE_KG_374 = 725.0  # kg: the downhill wheel on 15 % at 2,829.0 kg laden (der, run 377)
SPACE = 0.190  # m: the body's space for the tyre (run 352 R3: kingpin bearing <= 190 mm)
WHEEL_KG = 25.0  # ours, unchanged: tyre 12.0 (pub, <=) + rim 10.0 (pub, Sparex 4.5 x 16 6-hole,
# nearest listed) + 3.0 hub adaptor, bolts, valve (ours); the 6.50-10's was 25 (ours)
K_OIL = L.K_OIL
STROKE0 = L.STROKE_HALF

# ---------------------------------------------------------------- R2: what pothole379.py chose (README379.md)
m = re.search(
    r"- R2: ([\d.]+) Hz, zeta ([\d.]+), rebound : compression 1:3, half-stroke (\d+) mm \(\+(\d+) mm, stroke "
    r"(\d+) mm\), \+([\d.]+) kg a rover for the stroke",
    DOC,
)
assert m, "README379.md has no R2 choice: the fallback is not coded here"
F, Z, HALF_MM, ADD_MM, _, STROKE_KG = (
    float(m[1]),
    float(m[2]),
    int(m[3]),
    int(m[4]),
    m[5],
    float(m[6]),
)
RATIO = 1 / 3
TRAV = {}
for k in (215, 235):
    t = re.search(
        rf"at {k} kN/m \((?:design, 2.2 bar|check)\): travel ([\d.]+) of (\d+) mm, least wheel load ([\d.-]+) kN, "
        rf"peak tyre ([\d,]+) of 1,288 kg, tube ([\d.]+) of 174 MPa",
        DOC,
    )
    assert t, k
    TRAV[k] = dict(
        travel=float(t[1]) / 1e3,
        wmin=float(t[3]),
        peak=float(t[4].replace(",", "")),
        tube=float(t[5]),
    )
GAS = float(re.search(r"gas at static load \+ half stroke ([\d.]+) of the 0.75 l", DOC)[1])


def r2_table():
    """README379's r2 rows: (f, z, k) -> holds with the stroke at its travel, travel mm, wheel min."""
    out = {}
    blk = DOC.split("<!-- table:r2 -->")[1].split("<!-- /table:r2 -->")[0]
    for line in blk.strip().splitlines()[2:]:
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        fz = re.match(r"([\d.]+) Hz, ([\d.]+), 1:3", c[0])
        out[(float(fz[1]), float(fz[2]), int(c[1]))] = dict(
            holds=c[3] == "**yes**",
            holds100=c[2] == "**yes**",
            wmin=float(c[5]),
            travel=float(c[8].split("=")[1]) / 1e3,
        )
    return out


R2 = r2_table()
HALF = HALF_MM / 1e3
# The least (stiffest, then most damped) point of the search that holds at both tyres inside the chosen half-stroke.
LEAST_FZ = max(
    {
        (f, z)
        for f, z, _ in R2
        if all(
            R2[(f, z, k)]["holds"] and R2[(f, z, k)]["travel"] <= HALF + 1e-9 for k in (215, 235)
        )
    }
)
LEAST_T = max(R2[(*LEAST_FZ, k)]["travel"] for k in (215, 235))
TRAVEL = max(TRAV[k]["travel"] for k in (215, 235))

# ---------------------------------------------------------------- R4: 362's drive and battery at the 16 in wheel
DM = L.MASS_B + STROKE_KG  # 374's valving + this task's stroke on run 360's core


def drive_at(r_roll, dm, name):
    src = open(os.path.join(HERE, "envelope362.py")).read()
    tgt = "M_ROVER, BILL, EN, OPTS, BEST = D.converge(D.V)"
    assert src.count(tgt) == 1
    src = src.replace(
        tgt, f"D.R_ROLL = {r_roll!r}; D.M_CORE += {dm!r}; D.M_TODAY += {dm!r}\n" + tgt
    )
    mod = types.ModuleType(name)
    mod.__file__ = os.path.join(HERE, "envelope362.py")
    sys.modules[name] = mod
    exec(compile(src, mod.__file__, "exec"), mod.__dict__)
    return mod


N = drive_at(R_ROLL, DM, "envelope362_at_af302")
M_EMPTY, M_LADEN = N.M_ROVER, N.M_LADEN
MU = (
    WHEEL_KG + N.BILL["gear"] + N.D.PMS_KG + 5.0
)  # unsprung a corner: wheel + gear + motor + slider
# pothole379.py ran the AF302 at a fixed rover and unsprung mass; they must be this re-convergence's within 2 kg
M_RIDE = float(re.search(r"^M_AF302 = ([\d.]+)", POT, re.M)[1])
MU_RIDE = eval(re.search(r"^MU_AF302 = ([\d. +]+)", POT, re.M)[1])
assert abs(M_RIDE - M_EMPTY) < 2.0 and abs(MU_RIDE - MU) < 0.5, (M_RIDE, M_EMPTY, MU_RIDE, MU)
B0, B1 = E0.BILL, N.BILL
S0, S1 = E0.S_NEW, N.S_NEW

# ---------------------------------------------------------------- the tyre's figures
CORNER = M_LADEN * G / 4
DEFL = CORNER / K_DESIGN
DEFL_RATIO = DEFL / SECTION_H
GRADE_KG = (
    GRADE_KG_374 * M_LADEN / L.M_LADEN_AFTER
)  # der: the downhill wheel scales with the laden mass
LOCK_MIN, LOCK_MAX = 1 / (1 / K_DESIGN + 1 / K_OIL), 1 / (1 / K_CHECK + 1 / K_OIL)
HALF_W = S.TRACK / 2
BODY_HALF = 1.29 / 2
WB, LENGTH, LOCK = 4.60, 5.20, 0.6109

# ---------------------------------------------------------------- R6: the 728 mm wheel and the body
SW_OLD, R_OLD = 0.179, 0.295  # Camso 6.50-10 10PR (pub, 352)


def steer(r, w):
    return r * math.sin(LOCK) + w / 2 * math.cos(LOCK)


LEN_OVER = WB / 2 + OD / 2 - LENGTH / 2  # beyond each end of the body, straight
TOP_REST = (OD / 2 - DEFL) + OD / 2  # the wheel's top above ground, laden at rest
TOP_BUMP = TOP_REST + HALF  # at full compression


def trucks_in_file(over, gap=0.15):
    """328's F3 in file on a 53 ft deck, the bodies 0.15 m apart (ours, 328), each rover longer by its wheels."""
    deck = 53 * 0.3048
    n = 0
    while (n + 1) * LENGTH + n * gap + 2 * max(over, 0) <= deck + 1e-9:
        n += 1
    return n, deck - (n * LENGTH + (n - 1) * gap + 2 * max(over, 0)), gap - 2 * max(over, 0)


FIELDS = {
    "tyre_vertical_stiffness": K_DESIGN,
    "tyre_deflection_ratio": round(DEFL_RATIO, 3),
    "tyre_outside_diameter": OD,
    "tyre_rolling_radius": R_ROLL,
    "tyre_inflation_pressure": P_DESIGN,
    "tyre_rated_load_driving": LOAD_DRIVE,
    "suspension_frequency": F,
    "suspension_damping_ratio": Z,
    "suspension_rebound_ratio": round(RATIO, 3),
    "suspension_travel": round(TRAVEL, 4),
    "suspension_stroke_half": HALF,
    "suspension_least_frequency": LEAST_FZ[0],
    "suspension_least_damping_ratio": LEAST_FZ[1],
    "suspension_least_travel": round(LEAST_T, 4),
    "suspension_added_mass": round(L.SUSP_BEFORE + L.MASS_B + STROKE_KG, 1),
    "suspension_locked_stiffness_min": round(LOCK_MIN, -3),
    "suspension_locked_stiffness_max": round(LOCK_MAX, -3),
    "soil_cone_index_min": L.CI_MIN,
    "soil_cone_index_max": L.CI_MAX,
    "soil_cone_index_gentle_start": L.CI_GENTLE,
    "accel_start_soft_ground": L.A_GENTLE,
}


def md(header, rows):
    return E0.md(header, rows)


def tables():
    out = []
    out.append(
        (
            "tyre",
            md(
                ("the tyre at its design pressure (R3)", "before (374)", "after", "basis"),
                [
                    (
                        "tyre",
                        "6.50-10 at soil inflation (no maker's rating at it)",
                        f"**{TYRE}, {P_DESIGN / 1e5:.1f} bar**",
                        "pub (Trelleborg, via 377)",
                    ),
                    (
                        "vertical stiffness (design / check)",
                        "150 kN/m",
                        f"**{K_DESIGN / 1e3:.0f}** / {K_CHECK / 1e3:.0f} kN/m",
                        "der (377: secant 146-215 at 2.2 bar)",
                    ),
                    (
                        "static deflection laden, of section height",
                        "0.28 of 169 mm (47 mm)",
                        f"{DEFL * 1e3:.1f} mm of {SECTION_H * 1e3:.1f} mm = **{DEFL_RATIO:.3f}**",
                        "der",
                    ),
                    (
                        "outside diameter, rolling radius",
                        "592 mm, 0.28 m (ours)",
                        f"{OD * 1e3:.0f} mm, **{R_ROLL} m**",
                        "pub / der (377)",
                    ),
                    (
                        "section width new, max in service, against the body's space",
                        "179 mm (Camso), 5.5 mm a side inside 1.29 m",
                        f"{W_NEW * 1e3:.0f} mm ({(BODY_HALF - HALF_W - W_NEW / 2) * 1e3:+.1f} mm a side inside 1.29 m); "
                        f"{W_SERVICE * 1e3:.0f} mm ({(BODY_HALF - HALF_W - W_SERVICE / 2) * 1e3:+.1f} mm a side); space {SPACE * 1e3:.0f} mm "
                        f"({(SPACE - W_SERVICE) * 1e3:+.0f} mm in service)",
                        "pub / der (352 R3)",
                    ),
                    (
                        "rated driving load against the downhill wheel on 15 %",
                        "none published at soil inflation",
                        f"{LOAD_DRIVE:.0f} kg against {GRADE_KG:.0f} kg (377's 725 at {L.M_LADEN_AFTER:,.1f} kg, scaled): "
                        f"{(LOAD_DRIVE / GRADE_KG - 1) * 100:+.1f} %",
                        "pub / der",
                    ),
                    (
                        "peak tyre load on the design profile (215 / 235 kN/m)",
                        "-",
                        f"{TRAV[215]['peak']:,.0f} / {TRAV[235]['peak']:,.0f} kg against {PEAK_BOUND:,.0f}",
                        "der (pothole379) / pub by analogy",
                    ),
                    (
                        "wheel mass",
                        "25 kg (ours)",
                        f"{WHEEL_KG:.0f} kg: tyre <= 12.0 + rim 10.0 + 3.0",
                        "pub / ours",
                    ),
                ],
            ),
        )
    )
    out.append(
        (
            "suspension",
            md(
                ("the strut (R2)", "before (374)", "after", "basis"),
                [
                    (
                        "frequency, damping, rebound : compression",
                        "1.25 Hz, 0.2, 1 : 3",
                        f"**{F:g} Hz, {Z:g}, 1 : 3**",
                        "der (pothole379)",
                    ),
                    (
                        "half-stroke",
                        "100 mm",
                        f"**{HALF_MM} mm** (+{ADD_MM} mm; stroke {2 * HALF_MM} mm)",
                        "ours / der",
                    ),
                    (
                        "travel with the lean, worst of 215 / 235 kN/m, both bays",
                        "97.1 of 100 mm (150 kN/m)",
                        f"{TRAV[215]['travel'] * 1e3:.1f} / {TRAV[235]['travel'] * 1e3:.1f} of {HALF_MM} mm",
                        "der (pothole379)",
                    ),
                    (
                        "least wheel load / tube (215 / 235)",
                        "0.75 kN / 109 MPa (370)",
                        f"{TRAV[215]['wmin']:.2f} / {TRAV[235]['wmin']:.2f} kN; {TRAV[215]['tube']:.1f} / {TRAV[235]['tube']:.1f} of 174 MPa",
                        "der (pothole379)",
                    ),
                    (
                        "least point of the search",
                        "1.25 Hz, 0.3, 93 mm",
                        f"{LEAST_FZ[0]:g} Hz, {LEAST_FZ[1]:g}, {LEAST_T * 1e3:.1f} mm",
                        "der (pothole379 r2)",
                    ),
                    (
                        "gas at static load + half stroke",
                        "-",
                        f"{GAS:.3f} of 0.75 l",
                        "der / pub (HYDAC SBO210-0.75)",
                    ),
                    (
                        "added mass",
                        "109.5 kg",
                        f"**{L.SUSP_BEFORE + L.MASS_B + STROKE_KG:.1f} kg** (+{STROKE_KG:.2f} stroke)",
                        "ours (370's 12 kg / 50 mm)",
                    ),
                    (
                        "locked corner: oil column 9.0 MN/m in series with the tyre",
                        "148 kN/m",
                        f"**{LOCK_MIN / 1e3:.1f}-{LOCK_MAX / 1e3:.1f} kN/m** (215-235)",
                        "der (352's oil column)",
                    ),
                ],
            ),
        )
    )
    out.append(
        (
            "drive",
            md(
                (
                    "the drive (R4)",
                    "before (362/374, r 0.28 m)",
                    f"after (r {R_ROLL} m, re-converged)",
                    "change",
                ),
                [
                    (
                        "start up 15 % at 1 m/s^2 (drive_force_start)",
                        f"{S0['start']:,.1f} N (sized; needs {L.START_AT_AFTER['start']:,.1f})",
                        f"{S1['start']:,.1f} N",
                        f"{S1['start'] - S0['start']:+,.1f} N",
                    ),
                    (
                        "wheel torque peak",
                        f"{S0['torque']:,.1f} N m",
                        f"{S1['torque']:,.1f} N m",
                        f"{S1['torque'] - S0['torque']:+,.1f}",
                    ),
                    (
                        "wheel rpm at 2.0 m/s; gear ratio at 48 V",
                        f"{B0['wheel_rpm']:.2f}; {B0['ratio']:.1f}:1",
                        f"{B1['wheel_rpm']:.2f}; {B1['ratio']:.1f}:1",
                        "",
                    ),
                    (
                        "gear ratio at the 21-cell string's low charge",
                        f"{E0.RATIO_LOW:.1f}:1",
                        f"{N.RATIO_LOW:.1f}:1",
                        "",
                    ),
                    (
                        "motor torque cont. / peak (S1 18.5, 1.5x 27.75)",
                        f"{B0['t_m_cont']:.1f} / {B0['t_m_peak']:.1f} N m",
                        f"{B1['t_m_cont']:.1f} / {B1['t_m_peak']:.1f} N m",
                        "fits" if B1["ok"] else "DOES NOT FIT",
                    ),
                    (
                        "power peak / continuous",
                        f"{B0['p_peak']:,.0f} / {B0['p_cont']:,.0f} W",
                        f"{B1['p_peak']:,.0f} / {B1['p_cont']:,.0f} W",
                        f"{B1['p_peak'] - B0['p_peak']:+,.0f} / {B1['p_cont'] - B0['p_cont']:+,.0f} W",
                    ),
                    (
                        "wheel gear (Neugart scaled by torque) / drive mass",
                        f"{B0['gear']:.2f} / {B0['mass']:.1f} kg",
                        f"{B1['gear']:.2f} / {B1['mass']:.1f} kg",
                        f"{B1['mass'] - B0['mass']:+.1f} kg",
                    ),
                    (
                        "battery: mass, energy a cycle",
                        f"{E0.CHOSEN['kg']:.1f} kg, {E0.EN['cycle']:.3f} kWh",
                        f"{N.CHOSEN['kg']:.1f} kg, {N.EN['cycle']:.3f} kWh",
                        "",
                    ),
                    (
                        "unsprung a corner (wheel + gear + motor + slider)",
                        f"{L.MU:.1f} kg",
                        f"{MU:.1f} kg",
                        f"{MU - L.MU:+.1f} kg",
                    ),
                ],
            ),
        )
    )
    k0, n0, _ = E0.D.trucks(L.M_EMPTY_AFTER)
    k1, n1, _ = E0.D.trucks(M_EMPTY)
    out.append(
        (
            "masses",
            md(
                ("rover (R4)", "before (374)", "after (379)", "change"),
                [
                    (
                        "empty, everything counted",
                        f"{L.M_EMPTY_AFTER:,.1f} kg",
                        f"**{M_EMPTY:,.1f} kg**",
                        f"{M_EMPTY - L.M_EMPTY_AFTER:+.1f} kg",
                    ),
                    (
                        "laden with the bay of 9",
                        f"{L.M_LADEN_AFTER:,.1f} kg",
                        f"**{M_LADEN:,.1f} kg**",
                        f"{M_LADEN - L.M_LADEN_AFTER:+.1f} kg",
                    ),
                    (
                        "fleet of 10, empty",
                        f"{10 * L.M_EMPTY_AFTER:,.0f} kg",
                        f"{10 * M_EMPTY:,.0f} kg",
                        f"{10 * (M_EMPTY - L.M_EMPTY_AFTER):+.0f} kg",
                    ),
                    (
                        "53 ft trucks by payload and footprint (328's F3, body)",
                        f"{k0} a truck, {n0} trucks",
                        f"{k1} a truck, {n1} trucks",
                        "",
                    ),
                ],
            ),
        )
    )
    n_f, spare, tt = trucks_in_file(LEN_OVER)
    n_w = int((102 * 0.0254 + 0.01) / (1.29 + 0.01) + 1e-9)
    gap_ab = 102 * 0.0254 - 2 * max(1.29, 2 * HALF_W + W_SERVICE)
    out.append(
        (
            "body",
            md(
                (
                    "the 728 mm wheel and the body (R6, R4)",
                    "6.50-10 (590 mm)",
                    "AF302 (728 mm)",
                    "note",
                ),
                [
                    (
                        "steered +-35 deg: tyre's reach across from the kingpin",
                        f"{steer(R_OLD, SW_OLD) * 1e3:.0f} mm",
                        f"{steer(OD / 2, W_NEW) * 1e3:.0f} mm",
                        f"outer edge {(HALF_W + steer(OD / 2, W_NEW)) * 1e3:.0f} mm from the centre "
                        f"line (was {(HALF_W + steer(R_OLD, SW_OLD)) * 1e3:.0f}); the corners are open to the wheel (140), steering_lock unchanged",
                    ),
                    (
                        "swept width at full lock",
                        f"{2 * (HALF_W + steer(R_OLD, SW_OLD)):.3f} m",
                        f"{2 * (HALF_W + steer(OD / 2, W_NEW)):.3f} m",
                        "",
                    ),
                    (
                        "turning radius (wheelbase / 2) / tan lock",
                        f"{WB / 2 / math.tan(LOCK):.3f} m",
                        f"{WB / 2 / math.tan(LOCK):.3f} m",
                        "geometric: unchanged",
                    ),
                    (
                        "wheel beyond each end of the 5.20 m body, straight",
                        f"{(WB / 2 + R_OLD - LENGTH / 2) * 1e3:+.0f} mm",
                        f"{LEN_OVER * 1e3:+.0f} mm",
                        "the body's length is unchanged; the rover is longer by its tyres",
                    ),
                    (
                        "wheel top laden at rest / at full compression",
                        f"{(2 * R_OLD - 0.047):.3f} / {(2 * R_OLD - 0.047 + STROKE0):.3f} m",
                        f"{TOP_REST:.3f} / {TOP_BUMP:.3f} m",
                        "against the 0.70 m body top and the cradles' 0.85 m: arches rise above the body",
                    ),
                    (
                        "axle height laden",
                        f"{R_OLD - 0.047:.3f} m",
                        f"{OD / 2 - DEFL:.3f} m",
                        "ground_clearance (0.20, the body) unchanged",
                    ),
                    (
                        "53 ft deck in file, bodies 0.15 m apart",
                        "3, 254 mm spare",
                        f"{n_f}, {spare * 1e3:.0f} mm spare",
                        f"tyre to tyre {tt * 1e3:.0f} mm between rovers in file",
                    ),
                    (
                        "two abreast in 102 in at the tyres' max in service",
                        f"{n_w}",
                        f"{n_w}",
                        f"{gap_ab * 1e3:.1f} mm between rovers (10.8 with the body only)",
                    ),
                ],
            ),
        )
    )
    return out


def main():
    parts = tables()
    print("\n\n".join(f"<!-- table:{k} -->\n{v}\n<!-- /table:{k} -->" for k, v in parts))
    allf = dict(FIELDS)
    allf.update({k: N.rounded(k, v) for k, v in N.FIELDS.items()})
    print("\nfields:")
    for k, v in allf.items():
        print(f"  {k} = {v:g}")
    if "--check" in sys.argv:
        with open(os.path.join(ROOT, "interfaces", "rover_envelope.json")) as fh:
            env = {x["name"]: x["value"] for x in json.load(fh)["fields"]}
        bad = [
            f"{k} {env.get(k)} != {v:g}"
            for k, v in allf.items()
            if env.get(k) is None or abs(env[k] - v) > 1e-6 * max(1.0, abs(env[k]))
        ]
        print(
            "\ncheck:",
            "the envelope holds every figure" if not bad else "DIFFER: " + "; ".join(bad),
        )
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
