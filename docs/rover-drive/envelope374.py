"""Task 374: run 370's suspension and soil tyre, run 367's design soils and run 365's charge voltage into
interfaces/rover_envelope.json (field placement's decisions, C15, journal 2026-12-08 and 2026-12-09).

python3 -I docs/rover-drive/envelope374.py           # prints every table and field (~10 s)
python3 -I docs/rover-drive/envelope374.py --check   # exit 0 only if the envelope holds every field printed:
                                                     # this task's and task 362's drive_* and battery_*

Run from the repository's root in a clone that has these commits fetched: run 370's (branch
org/370-rover-pothole-speed, 658d05e: README370.md, whose tables are the basis; no ride is simulated here),
run 352's (org/352-find-whether-the-laden, bae361f: speed352.py, for the rover's geometry) and run 360's
(org/360-drive-power, 7e5233b, which docs/rover-drive/envelope362.py loads; numpy + scipy). Task 362's
envelope362.py is loaded from the tree for its drive and battery fields (its V_CELL_MAX is 2.7 V since this
task). Output kept in envelope374_output.txt. Basis marks as in the envelope: pub, der, ours.
"""

import importlib.util
import json
import math
import os
import re
import subprocess
import sys

ROOT = os.getcwd()
G = 9.81
C370 = "658d05e"


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


E = _load(
    os.path.join(ROOT, "docs", "rover-drive", "envelope362.py"), "envelope362"
)  # 362's fields, 360's drive
D = E.D
S = E.load(
    os.path.join(
        E.extract(
            E.C352,
            [
                "interfaces/rover_envelope.json",
                "docs/rover-fleet-transport",
                "docs/rover-field-speed",
            ],
        ),
        "docs",
        "rover-field-speed",
        "speed352.py",
    ),
    "speed352",
)
README370 = subprocess.run(
    ["git", "show", f"{C370}:docs/rover-field-speed/README370.md"],
    cwd=ROOT,
    check=True,
    capture_output=True,
    text=True,
).stdout

# ---------------------------------------------------------------- inputs (decided, C15)
F, Z, RATIO = (
    1.25,
    0.2,
    1 / 3,
)  # der (370, verdict row abc0.33): 1.25 Hz, zeta 0.2, rebound : compression 1 : 3
K_TYRE, DEFL = 150e3, 0.28  # pub (run 128's soil point), decided on all ground (370, 367)
K_OIL = 9.0e6  # der (352): the locked strut's oil column
STROKE_HALF = 0.100  # ours (352): the 200 mm stroke's half
CROSS_SLOPE = 0.05  # the field's design cross slope (370)
MASS_B = 0.4  # ours (370): a check valve and a second orifice in each corner's block, 4 x 0.1
SUSP_BEFORE = 109.1  # pub and ours (352's bill)
CI_MIN, CI_MAX, CI_GENTLE, A_GENTLE = (
    0.5e6,
    1.5e6,
    0.7e6,
    0.3,
)  # der / pub (367): design soils and the start
MU = 25.0 + D.PMS_KG + E.BILL["gear"] + 5.0  # unsprung a corner, as 362 and 365 set it (67.8 kg)


def rows370(point):
    """README370's r1 rows of (a)+(b)+(c) at 1:3 on the soil tyre, rigid wheel, at a point, both bays."""
    out = []
    for line in README370.splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if (
            len(c) == 15
            and c[0] == "abc0.33"
            and c[2] == f"{point}, reb/comp 1:3"
            and c[3] == "150 rigid"
        ):
            out.append(
                dict(
                    bay=int(c[1]),
                    holds=c[4] == "**yes**",
                    speed=float(c[5]),
                    tube=float(c[7]),
                    wmin=float(c[8]),
                    grip=float(c[9]),
                    tip=float(c[10]),
                    bolt=float(c[11]),
                    travel=float(c[12].split("/")[0]) / 1e3,
                    defl=float(c[13]),
                )
            )
    assert len(out) == 2, point
    return out


SENS = re.search(
    r"sensitivity, the lean .*?(\d+(?:\.\d+)?) Hz, (\d(?:\.\d+)?), (\d\.\d) kg; travel ([\d.]+) of 100 mm, "
    r"wheel min ([\d.]+) kN, tube ([\d.]+) MPa",
    README370,
)
assert (
    SENS
    and float(SENS.group(1)) == F
    and float(SENS.group(2)) == Z
    and float(SENS.group(3)) == MASS_B
)


def lean(f):
    """370's lean_mm: the body's lean on the 5 % cross slope as strut travel before the level control re-centres it
    (roll stiffness of strut and tyre in series, 4 corners; 365's rover at 362's masses, the bay of 9)."""
    b = S.bay(9)
    ms = (E.M_ROVER - 4 * MU + b.mass) / 4
    k_s = ms * (2 * math.pi * f) ** 2
    k_roll = k_s * K_TYRE / (k_s + K_TYRE) * S.TRACK**2
    mh = (E.M_ROVER - 4 * MU) * S.H_ROVER_CG + b.mass * (S.H_AXIS + b.z_cg)
    th = mh * G * CROSS_SLOPE / (k_roll - mh * G)
    return th * K_TYRE / (k_s + K_TYRE) * S.TRACK / 2, th, k_s, k_roll / (mh * G), ms


GRID = [(f, z) for f in (1.0, 1.25, 1.5) for z in (0.2, 0.3)]  # 370's grid for (c), ours
POINTS = {}
for f, z in GRID:
    r = rows370(f"{f:g} Hz, {z:g}")
    tr = max(x["travel"] for x in r)
    POINTS[(f, z)] = dict(
        rows=r,
        holds=all(x["holds"] for x in r),
        travel=tr,
        lean=lean(f)[0],
        total=tr + lean(f)[0],
        wmin=min(x["wmin"] for x in r),
        tube=max(x["tube"] for x in r),
    )
DESIGN = POINTS[(F, Z)]
TRAVEL = float(SENS.group(4)) / 1e3  # 97.1 mm, 370's unrounded travel + lean
assert abs(DESIGN["total"] - TRAVEL) < 0.0006, (
    DESIGN["total"],
    TRAVEL,
)  # 370's mm-rounded table + lean agrees
# The least (stiffest) point on 370's grid that holds 2.0 m/s with the rigid wheel and the lean inside the stroke.
LEAST_FZ = max(
    (fz for fz, p in POINTS.items() if p["holds"] and p["total"] <= STROKE_HALF),
    key=lambda fz: (fz[0], fz[1]),
)
LEAST = POINTS[LEAST_FZ]
LOCKED = 1 / (1 / K_TYRE + 1 / K_OIL)

# ---------------------------------------------------------------- masses (R4)
M_EMPTY_BEFORE, M_LADEN_BEFORE = E.M_ROVER, E.M_LADEN
M_EMPTY_AFTER, M_LADEN_AFTER = E.M_ROVER + MASS_B, E.M_LADEN + MASS_B


def reconverged():
    """360's drive and battery converged with the 0.4 kg added: what a re-sizing would move (not applied)."""
    core, today = D.M_CORE, D.M_TODAY
    D.M_CORE, D.M_TODAY = core + MASS_B, today + MASS_B
    try:
        m, bill, en, _, best = D.converge(D.V)
    finally:
        D.M_CORE, D.M_TODAY = core, today
    return m, bill, en, best


M_RE, BILL_RE, EN_RE, BEST_RE = reconverged()
START_AT_AFTER = E.start327(M_LADEN_AFTER)

FIELDS = {
    "suspension_frequency": F,
    "suspension_damping_ratio": Z,
    "suspension_rebound_ratio": round(RATIO, 3),
    "suspension_travel": round(TRAVEL, 4),
    "suspension_least_frequency": LEAST_FZ[0],
    "suspension_least_damping_ratio": LEAST_FZ[1],
    "suspension_least_travel": round(LEAST["total"], 3),
    "suspension_added_mass": round(SUSP_BEFORE + MASS_B, 1),
    "suspension_locked_stiffness_min": round(LOCKED, -3),
    "suspension_locked_stiffness_max": round(LOCKED, -3),
    "tyre_vertical_stiffness": K_TYRE,
    "tyre_deflection_ratio": DEFL,
    "soil_cone_index_min": CI_MIN,
    "soil_cone_index_max": CI_MAX,
    "soil_cone_index_gentle_start": CI_GENTLE,
    "accel_start_soft_ground": A_GENTLE,
}


def md(header, rows):
    return E.md(header, rows)


def tables():
    out = []
    lean_d, th, k_s, roll_x, ms = lean(F)
    out.append(
        (
            "suspension",
            md(
                ("suspension (R1)", "before (355, 352)", "after (370's choice)", "basis"),
                [
                    (
                        "frequency, damping ratio",
                        "2.0 Hz, 0.3",
                        f"**{F:g} Hz, {Z:g}**",
                        "der (370, verdict abc0.33)",
                    ),
                    (
                        "damper rebound : compression (mean coefficient = the point's)",
                        "1 : 1 (linear)",
                        "**1 : 3**",
                        "der (370; inverse of the 2:1-3:1 textbook range, pub)",
                    ),
                    (
                        "spring a corner on the sprung load of the bay of 9",
                        "101.0 kN/m (2.0 Hz, 362)",
                        f"{k_s / 1e3:.1f} kN/m on {ms:.1f} kg",
                        "der",
                    ),
                    (
                        "travel used: 365's design profile to 2.0 m/s, rigid wheel, both bays",
                        "32 mm (352: 50 mm two-track step)",
                        f"{(TRAVEL - lean_d) * 1e3:.1f} mm (table: {DESIGN['travel'] * 1e3:.0f}) + lean {lean_d * 1e3:.1f} mm = "
                        f"**{TRAVEL * 1e3:.1f} of 100 mm**",
                        "der (370 r1 / r3 sensitivity)",
                    ),
                    (
                        "lean on the 5 % cross slope (no re-levelling), roll stiffness x overturning",
                        "0.58 deg, 4 mm; 5.95x",
                        f"{math.degrees(th):.2f} deg, {lean_d * 1e3:.1f} mm; {roll_x:.2f}x",
                        "der (370's lean_mm)",
                    ),
                    (
                        "least wheel load / tube stress at the point",
                        "-8.46 kN / 177 MPa (365: lifts from 1.0 m/s)",
                        f"{DESIGN['wmin']:.2f} kN / {DESIGN['tube']:.1f} of 174 MPa",
                        "der (370)",
                    ),
                    (
                        "added mass",
                        f"{SUSP_BEFORE} kg",
                        f"**{SUSP_BEFORE + MASS_B:.1f} kg** (+{MASS_B} check valves and orifices)",
                        "ours (370)",
                    ),
                    (
                        "locked corner: oil column 9.0 MN/m in series with the tyre",
                        "148-474 kN/m (tyres 150-500)",
                        f"**{LOCKED / 1e3:.1f} kN/m** (the one working tyre, 150)",
                        "der (352's oil column)",
                    ),
                ],
            ),
        )
    )
    lr = []
    for (f, z), p in POINTS.items():
        lr.append(
            (
                f"{f:g} Hz, {z:g}",
                "yes" if p["holds"] else "no",
                f"{min(x['speed'] for x in p['rows']):g}",
                f"{p['wmin']:.2f}",
                f"{p['tube']:.1f}",
                f"{p['travel'] * 1e3:.0f} + {p['lean'] * 1e3:.1f} = {p['total'] * 1e3:.1f}",
                "**chosen**" if (f, z) == (F, Z) else ("**least**" if (f, z) == LEAST_FZ else ""),
            )
        )
    out.append(
        (
            "least",
            md(
                (
                    "(a)+(b)+(c) at 1:3, soil tyre, rigid wheel (370's r1)",
                    "holds 2.0, both bays",
                    "speed that holds m/s",
                    "wheel min kN",
                    "tube MPa (174)",
                    "travel mm: dynamic + lean = of 100",
                    "",
                ),
                lr,
            ),
        )
    )
    out.append(
        (
            "tyre_soil",
            md(
                ("tyre and soils (R2)", "value", "basis"),
                [
                    (
                        "working tyre on all ground: vertical stiffness, deflection",
                        f"{K_TYRE / 1e3:.0f} kN/m, {DEFL} of section height",
                        "pub (run 128's soil point); decided (370, C15)",
                    ),
                    (
                        "design soils: cone index over 0-150 mm",
                        f"{CI_MIN / 1e6:g}-{CI_MAX / 1e6:g} MPa and firmer",
                        "der / pub (367)",
                    ),
                    (
                        "below 0.7 MPa: start at",
                        f"<= {A_GENTLE} m/s^2",
                        "der (367: 1.21x traction at 0.5 MPa)",
                    ),
                    (
                        "below 0.5 MPa: no work (a weather rule)",
                        "-",
                        "pub (USDA NTDP 2125-1815, via 367)",
                    ),
                ],
            ),
        )
    )
    c = E.CHOSEN
    out.append(
        (
            "battery",
            md(
                ("battery at the contacts (R3)", "before (362)", "after", "basis"),
                [
                    (
                        "cell's full charge",
                        "2.8 V (360, ours)",
                        f"**{E.V_CELL_MAX} V**",
                        "pub (Toshiba SCiB, 365)",
                    ),
                    ("string at full charge, 21 cells", "58.8 V", f"**{c['v_max']:.1f} V**", "der"),
                    (
                        "margin to the contacts' UL 583 listing, 60 V DC",
                        "1.2 V",
                        f"**{60 - c['v_max']:.1f} V**",
                        "pub (ENDURO)",
                    ),
                    (
                        "run 360's 24-cell string",
                        "67.2 V (over)",
                        f"{E.STRINGS[0]['v_max']:.1f} V (still over)",
                        "der",
                    ),
                    (
                        "energy nominal / usable",
                        "15.456 / 13.138 kWh",
                        f"{c['kwh']:.3f} / {c['usable']:.3f} kWh (unchanged: "
                        "rated at 2.3 V nominal and 85 % state of charge, pub)",
                        "pub (SCIB_MOD)",
                    ),
                    (
                        "contact current mean / at the lowest charge",
                        "920 / 1,004 A",
                        f"{c['a_mean']:,.0f} / {c['a_max']:,.0f} A (unchanged: at 2.4 / 2.2 V a cell, ours)",
                        "der",
                    ),
                ],
            ),
        )
    )
    out.append(
        (
            "masses",
            md(
                ("rover (R4)", "before (362)", "after (374)", "change"),
                [
                    (
                        "empty, everything counted",
                        f"{M_EMPTY_BEFORE:,.1f} kg",
                        f"{M_EMPTY_AFTER:,.1f} kg",
                        f"+{MASS_B} kg",
                    ),
                    (
                        "laden with the bay of 9",
                        f"{M_LADEN_BEFORE:,.1f} kg",
                        f"{M_LADEN_AFTER:,.1f} kg",
                        f"+{MASS_B} kg",
                    ),
                    (
                        "fleet of 10, empty",
                        f"{10 * M_EMPTY_BEFORE:,.0f} kg",
                        f"{10 * M_EMPTY_AFTER:,.0f} kg",
                        f"+{10 * MASS_B:.0f} kg",
                    ),
                    (
                        "the envelope's sum of added masses (suspension)",
                        f"{SUSP_BEFORE} kg",
                        f"{SUSP_BEFORE + MASS_B:.1f} kg",
                        "",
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
                    "the drive at the heavier rover (not re-sized)",
                    "sized (362)",
                    f"needed at {M_LADEN_AFTER:,.1f} kg laden",
                    "re-converged with +0.4 kg (not applied)",
                ),
                [
                    (
                        "start up 15 % at 1 m/s^2",
                        f"{E.FIELDS['drive_force_start']:,.0f} N",
                        f"{START_AT_AFTER['start']:,.1f} N "
                        f"({START_AT_AFTER['start'] - E.FIELDS['drive_force_start']:+.1f}, "
                        f"{(START_AT_AFTER['start'] / E.FIELDS['drive_force_start'] - 1) * 100:+.3f} %)",
                        f"{BILL_RE['f_start']:,.1f} N",
                    ),
                    (
                        "peak power",
                        f"{E.FIELDS['drive_power_peak']:,.0f} W",
                        "",
                        f"{BILL_RE['p_peak']:,.1f} W",
                    ),
                    (
                        "drive mass",
                        f"{E.FIELDS['drive_mass']:.1f} kg",
                        "",
                        f"{BILL_RE['mass']:.1f} kg",
                    ),
                    ("rover, everything counted", f"{E.M_ROVER:,.1f} kg", "", f"{M_RE:,.1f} kg"),
                    (
                        "battery: energy a cycle",
                        f"{E.EN['cycle']:.3f} kWh",
                        "",
                        f"{EN_RE['cycle']:.3f} kWh",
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
    allf.update({k: E.rounded(k, v) for k, v in E.FIELDS.items()})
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
