"""Task 362: run 360's drive and battery into interfaces/rover_envelope.json, and the checks at the
heavier rover (R3: run 352's suspension and run 327's start on 15 %, re-run at the converged mass).

python3 -I docs/rover-drive/envelope362.py           # prints every table (~5 min on 4 cores: 352's grid)
python3 -I docs/rover-drive/envelope362.py --quick   # skips 352's full grid (design and least points only)
python3 -I docs/rover-drive/envelope362.py --check   # exit 0 only if the envelope's drive_* and battery_*
                                                     # fields equal what this prints (with or without --quick)

Run from the repository's root, in a git clone that has the two run branches' commits (fetched):
run 360's script (org/360-drive-power, 7e5233b, docs/rover-drive/drive360.py) and run 352's
(org/352-find-whether-the-laden, bae361f, docs/rover-field-speed/speed352.py, numpy + scipy) are
taken from git with the envelope and files each read at its commit, and run unchanged but for the
masses R3 sets. Output kept in envelope362_output.txt. Basis marks as in the envelope: pub, der, ours.
"""

import importlib.util
import json
import math
import os
import subprocess
import sys
import tempfile

ROOT = os.getcwd()
G = 9.81
C360, C352 = "7e5233b", "bae361f"


def extract(commit, paths):
    d = tempfile.mkdtemp(prefix="env362_")
    tar = subprocess.run(
        ["git", "archive", commit] + paths, cwd=ROOT, check=True, capture_output=True
    ).stdout
    subprocess.run(["tar", "-x", "-C", d], input=tar, check=True)
    return d


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m  # multiprocessing pickles by module name
    spec.loader.exec_module(m)
    return m


def md(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return "\n".join(out + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


# ---------------------------------------------------------------- run 360 at its commit
D = load(
    os.path.join(
        extract(C360, ["interfaces/rover_envelope.json", "docs/rover-drive/drive360.py"]),
        "docs",
        "rover-drive",
        "drive360.py",
    ),
    "drive360",
)
M_ROVER, BILL, EN, OPTS, BEST = D.converge(D.V)
D.DRV2 = BILL
M_LADEN = M_ROVER + D.BAY9
K_MOD, KWH, P_IN = D.lto_for(EN["cycle"], EN["n"], D.LTO_C)
T_CH = D.IN_CELL_J - D.T_DOCK
SHORT = math.ceil(EN["n"]) * max(0.0, EN["cycle"] - P_IN * T_CH / 3600) + EN["cycle"]
USABLE = D.LTO_USE * KWH
BATT_KG = BEST[1]  # modules x 14 kg x 1.15 + 2 contact collectors x 6 kg
CELLS = K_MOD * 24  # pub (SCIB_MOD): a 2p12s module holds 24 cells

# ---------------------------------------------------------------- R2: the string at the contacts
# task 374: the full charge is Toshiba SCiB's published maximum, 2.7 V a cell (pub, found by run 365); 360's 2.8
# was ours. The mean 2.4 and the low 2.2 are ours, the nominal 2.3 pub; none of them rests on the full charge.
V_CELL_MAX, V_CELL_MEAN, V_CELL_LOW, V_CELL_NOM = 2.7, 2.4, 2.2, 2.3
CONTACT_V_LISTED, CONTACT_A = 60.0, D.CONTACT_A  # pub (ENDURO): UL 583 at 60 V DC; 600 A a set
SETS = 2


def string(series):
    par = CELLS // series
    cells = series * par
    kwh = cells * 20 * V_CELL_NOM / 1000  # 20 Ah cells (pub SCIB_MOD)
    p = min(P_IN, D.LTO_C * kwh)
    a_mean, a_max = p * 1000 / (series * V_CELL_MEAN), p * 1000 / (series * V_CELL_LOW)
    short = math.ceil(EN["n"]) * max(0.0, EN["cycle"] - p * T_CH / 3600) + EN["cycle"]
    kg = cells / 24 * D.LTO_KG * (1 + D.PACK_OVER) + math.ceil(a_max / CONTACT_A) * D.CONTACT_KG
    return dict(
        series=series,
        par=par,
        cells=cells,
        kwh=kwh,
        p=p,
        v_max=series * V_CELL_MAX,
        v_nom=series * V_CELL_NOM,
        v_low=series * 2.1,
        a_mean=a_mean,
        a_max=a_max,
        sets=math.ceil(a_max / CONTACT_A),
        short=short,
        usable=D.LTO_USE * kwh,
        kg=kg,
    )


STRINGS = [string(s) for s in (24, 21, 12)]


def ok(s):
    return (
        s["v_max"] <= CONTACT_V_LISTED
        and s["a_max"] <= SETS * CONTACT_A
        and s["short"] <= s["usable"]
        and s["kg"] <= BATT_KG + 0.05
    )


CHOSEN = next((s for s in STRINGS if ok(s)), STRINGS[0])

# the 48 V motors on the chosen string: base speed at the shift's lowest charge, and the gear that keeps 2.0 m/s
W_RPM = D.V / D.R_ROLL * 60 / (2 * math.pi)
RATIO_LOW = D.PMS_RPM * (CHOSEN["v_low"] / 48.0) / W_RPM
T_PEAK_LOW = BILL["t_wheel"] / RATIO_LOW / D.ETA_GEAR
T_CONT_LOW = BILL["t_climb"] / RATIO_LOW / D.ETA_GEAR

# ---------------------------------------------------------------- R3 (b): 327's start on 15 % at the laden mass
TH = math.atan(0.15)


def start327(m):
    w = m * G
    hold, n = w * math.sin(TH), w * math.cos(TH)
    start = hold + 0.08 * n + m * 1.0
    avail = {}
    b, d, defl, slip = 0.165, 0.58, 0.2, 0.2  # 327's Brixius inputs
    for name, ci in (("firm", 1500e3), ("medium", 700e3), ("soft", 300e3)):
        bn = ci * b * d / (n / 4) * (1 + 5 * defl) / (1 + 3 * b / d)
        gtr = 0.88 * (1 - math.exp(-0.1 * bn)) * (1 - math.exp(-7.5 * slip)) + 0.04
        need = (hold + (1 / bn + 0.04) * n + m * 1.0) / n
        avail[name] = (gtr, need)
    return dict(
        m=m, hold=hold, n=n, start=start, ratio=start / n, torque=start * D.R_ROLL / 4, avail=avail
    )


S_OLD, S_NEW = start327(2440.0), start327(M_LADEN)

# ---------------------------------------------------------------- the envelope's fields (R1, R2)
P140 = 2500.0 * D.V / D.ETA
FIELDS = {
    "drive_force_hold": S_NEW["hold"],
    "drive_force_start": S_NEW["start"],
    "drive_driven_wheel_load": S_NEW["n"],
    "drive_traction_ratio_start": S_NEW["ratio"],
    "drive_wheel_torque_peak": S_NEW["torque"],
    "drive_mass": BILL["mass"],
    "drive_added_mass_min": BILL["mass"] * (1 - 2500.0 / S_NEW["start"]),
    "drive_added_mass_max": BILL["mass"],
    "drive_power_peak": BILL["p_peak"],
    "drive_added_power_peak": BILL["p_peak"] - P140,
    "drive_power_continuous": BILL["p_cont"],
    "battery_added_mass": CHOSEN["kg"],
    "battery_cells_series": CHOSEN["series"],
    "battery_cells_parallel": CHOSEN["par"],
    "battery_energy_nominal": CHOSEN["kwh"] * 3.6e6,
    "battery_energy_usable": CHOSEN["usable"] * 3.6e6,
    "battery_charge_power": CHOSEN["p"] * 1000,
    "battery_charge_time": T_CH,
    "battery_energy_cycle": EN["cycle"] * 3.6e6,
    "battery_energy_shift": EN["shift"] * 3.6e6,
    "battery_shift_need": CHOSEN["short"] * 3.6e6,
    "battery_string_voltage_max": CHOSEN["v_max"],
    "battery_string_voltage_nominal": CHOSEN["v_nom"],
    "battery_contact_current_max": CHOSEN["a_max"],
    "battery_contact_current_rated": SETS * CONTACT_A,
}
ROUND = {
    "drive_traction_ratio_start": 3,
    "battery_charge_time": 1,
    "battery_string_voltage_max": 1,
    "battery_string_voltage_nominal": 1,
}


def rounded(k, v):
    if k in ROUND:
        return round(v, ROUND[k])
    if k.startswith("battery_energy") or k == "battery_shift_need":
        return round(v / 3.6e3) * 3.6e3  # to the Wh
    if k.endswith("_mass") or k.endswith("_mass_min") or k.endswith("_mass_max"):
        return round(v, 1)
    return float(round(v))


# ---------------------------------------------------------------- R3 (a): 352's suspension at the heavier rover
def suspension(full):
    d = extract(
        C352,
        ["interfaces/rover_envelope.json", "docs/rover-fleet-transport", "docs/rover-field-speed"],
    )
    S = load(os.path.join(d, "docs", "rover-field-speed", "speed352.py"), "speed352")
    S.Pool = _Pool(S.Pool)
    old = dict(m=S.M_ROVER_2MS, mu=S.MU_CORNER)
    # 360's drive at the wheel: gear + motor unsprung (25.5 + 12.3 kg a corner), inverter on the body (ours)
    new = dict(m=M_ROVER, mu=25.0 + (BILL["gear"] + D.PMS_KG) + 5.0)
    pts = {"design": (2.0, 0.3), "least": (2.5, 0.4)}
    rows, res = {}, {}
    for tag, case in (("before", old), ("after", new)):
        S.M_ROVER_2MS, S.MU_CORNER = case["m"], case["mu"]
        jobs = [
            (S.sprung(f, z), n, 0.05, v)
            for f, z in pts.values()
            for n in (9, 8)
            for v in S.SPEEDS
            if v <= S.V_TARGET
        ]
        if full and tag == "after":
            jobs += [
                (S.sprung(f, z), n, 0.05, v)
                for f in S.F_GRID
                for z in S.Z_GRID
                for n in (9, 8)
                for v in S.SPEEDS
                if v <= S.V_TARGET
            ]
        r = S.run_all(jobs)
        res[tag] = r
        for p, (f, z) in pts.items():
            rv = S.sprung(f, z)
            sp, nxt, bad = S.field_speed(
                r, rv, 0.05, speeds=[s for s in S.SPEEDS if s <= S.V_TARGET]
            )
            w = [S.worst(r, rv, 0.05, v) for v in S.SPEEDS if v <= S.V_TARGET]
            ro = S.Rover(*rv[:2], dict(rv[2]))
            ms = (case["m"] - 4 * case["mu"] + S.bay(9).mass) / 4
            rows[(tag, p)] = dict(
                m=case["m"],
                mu=case["mu"],
                f=f,
                z=z,
                speed=sp,
                sig=max(x["sig"] for x in w),
                travel=max(x["travel"] for x in w),
                grip=max(x["grip"] for x in w) / 1e3,
                wmin=min(x["wmin"] for x in w),
                bolt=max(x["bolt"] for x in w),
                k=ro.k_s,
                ms=ms,
                bar=ms * G / S.A_PL / 1e5,
                gas=S.N_GAS * ms * G * S.A_PL / ro.k_s * 1e3,
            )
        if full and tag == "after":
            rows["choose"] = S.choose(r)[:3]
    return S, rows


class _Pool:
    """352's run_all asks for 8 workers; give it what the machine has."""

    def __init__(self, pool):
        self.pool = pool

    def __call__(self, n):
        return self.pool(min(n, os.cpu_count() or 1))


def tables(full):
    out = []
    out.append(
        (
            "drive",
            md(
                ("drive (R1, run 360 at its converged mass)", "value", "basis"),
                [
                    (
                        "rover, everything counted / laden with the bay of 9",
                        f"{M_ROVER:,.1f} / {M_LADEN:,.1f} kg",
                        "der (360)",
                    ),
                    (
                        "continuous: climb 15 % laden at 2.0 m/s",
                        f"{BILL['p_cont']:,.0f} W; {BILL['f_climb']:,.0f} N",
                        "der (360)",
                    ),
                    (
                        "peak: start up 15 % laden at 1 m/s^2, to 2.0 m/s",
                        f"{BILL['p_peak']:,.0f} W; {BILL['f_start']:,.0f} N",
                        "der (360)",
                    ),
                    (
                        "drive mass: 4 x (gear + PMS 120 + inverter)",
                        f"4 x ({BILL['gear']:.1f} + {D.PMS_KG} + {D.INV_KG}) = {BILL['mass']:.1f} kg",
                        "der / pub / ours (360)",
                    ),
                    (
                        "added over run 140's 2,500 N drive (min, max)",
                        f"{FIELDS['drive_added_mass_min']:.1f}, {BILL['mass']:.1f} kg",
                        "ours (327's rule)",
                    ),
                    (
                        "replaces",
                        "327's drive 120 kg and 328/352's motors for 2 m/s +25 kg; 352's battery 152 kg (328: 100)",
                        "der (360)",
                    ),
                ],
            ),
        )
    )
    srows = []
    for s in STRINGS:
        srows.append(
            (
                f"{s['series']}s{s['par']}p ({s['cells']} cells)",
                f"{s['v_nom']:.1f} / {s['v_max']:.1f}",
                f"{s['a_mean']:,.0f} / {s['a_max']:,.0f} ({s['sets']} sets)",
                f"{s['short']:.2f} of {s['usable']:.2f}",
                f"{s['kg']:.1f}",
                "**chosen**" if s is CHOSEN else ("360's" if s["series"] == 24 else "fails"),
                "; ".join(
                    x
                    for x, bad in (
                        (f"{s['v_max']:.1f} V > 60 V listed", s["v_max"] > CONTACT_V_LISTED),
                        (
                            f"{s['a_max']:,.0f} A > {SETS * CONTACT_A:,.0f} A of 2 sets",
                            s["a_max"] > SETS * CONTACT_A,
                        ),
                        ("48 V motors' class: below it", s["v_nom"] < 40),
                    )
                    if bad
                )
                or "within",
            )
        )
    out.append(
        (
            "strings",
            md(
                (
                    "string (Toshiba SCiB 20 Ah cells)",
                    "V nominal / at full charge",
                    "A at the contacts mean / max",
                    "shift need of usable kWh",
                    "kg (with collectors)",
                    "",
                    "against the ratings",
                ),
                srows,
            ),
        )
    )
    out.append(
        (
            "battery",
            md(
                ("battery and charging (R2)", "value", "basis"),
                [
                    (
                        "chemistry, cells",
                        f"LTO, Toshiba SCiB 20 Ah, {CHOSEN['cells']} cells = {K_MOD} module-equivalents of 2p12s",
                        "pub (360: SCIB_MOD)",
                    ),
                    (
                        "string",
                        f"{CHOSEN['series']}s{CHOSEN['par']}p: {CHOSEN['v_nom']:.1f} V nominal, {CHOSEN['v_max']:.1f} V at "
                        f"{V_CELL_MAX} V a cell",
                        "der / pub (2.7 V: SCiB, 365; 360's 2.8 was ours)",
                    ),
                    (
                        "energy nominal / usable (85 %)",
                        f"{CHOSEN['kwh']:.2f} / {CHOSEN['usable']:.2f} kWh",
                        "pub (SCIB)",
                    ),
                    (
                        "mass",
                        f"{CHOSEN['kg']:.1f} kg (cells as modules' 14 kg / 24 cells x 1.15 pack + 2 collectors x 6 kg)",
                        "pub / ours (360)",
                    ),
                    (
                        "charge a visit",
                        f"{CHOSEN['p']:.1f} kW for {T_CH:.1f} s of the {D.IN_CELL_J} s visit (3 C)",
                        "der (360)",
                    ),
                    (
                        "energy a bay cycle / a 10 h shift",
                        f"{EN['cycle']:.3f} / {EN['shift']:.1f} kWh",
                        "der (360)",
                    ),
                    (
                        "shift need (shortfall summed + a cycle) / usable",
                        f"{CHOSEN['short']:.2f} / {CHOSEN['usable']:.2f} kWh",
                        "der (360)",
                    ),
                    (
                        "contact current mean / at the lowest charge (2.2 V a cell)",
                        f"{CHOSEN['a_mean']:,.0f} / {CHOSEN['a_max']:,.0f} A of {SETS} x 600 A",
                        "der / pub ENDURO",
                    ),
                    (
                        "48 V motors at the shift's lowest charge (2.1 V a cell)",
                        f"{CHOSEN['v_low']:.1f} V: gear {RATIO_LOW:.1f}:1 "
                        f"(360: {BILL['ratio']:.1f}) keeps 2.0 m/s; motor {T_CONT_LOW:.1f} / {T_PEAK_LOW:.1f} N m cont. / peak "
                        f"(S1 {D.PMS_T_S1}, peak {1.5 * D.PMS_T_S1:.2f})",
                        "der / pub PMS120",
                    ),
                ],
            ),
        )
    )
    out.append(
        (
            "start",
            md(
                (
                    "327's start on 15 % (R3)",
                    "before: 327, 2,440 kg laden",
                    f"after: {M_LADEN:,.1f} kg laden",
                    "limit",
                    "margin after",
                ),
                [
                    ("hold", f"{S_OLD['hold']:,.0f} N", f"{S_NEW['hold']:,.0f} N", "", ""),
                    (
                        "start at 1 m/s^2",
                        f"{S_OLD['start']:,.0f} N",
                        f"{S_NEW['start']:,.0f} N",
                        f"drive {BILL['f_start']:,.0f} N (360)",
                        f"{BILL['f_start'] - S_NEW['start']:+,.0f} N",
                    ),
                    (
                        "wheel torque, peak",
                        f"{S_OLD['torque']:,.0f} N m",
                        f"{S_NEW['torque']:,.0f} N m",
                        "gear sized at it (360)",
                        "0",
                    ),
                    (
                        "traction to start (of the weight on 4 driven wheels)",
                        f"{S_OLD['ratio']:.3f}",
                        f"{S_NEW['ratio']:.3f}",
                        f"firm {S_NEW['avail']['firm'][0]:.3f}",
                        f"x{S_NEW['avail']['firm'][0] / S_NEW['ratio']:.2f}",
                    ),
                    (
                        "medium soil (Brixius, its own rolling)",
                        f"{S_OLD['avail']['medium'][1]:.3f} of {S_OLD['avail']['medium'][0]:.3f}",
                        f"{S_NEW['avail']['medium'][1]:.3f} of {S_NEW['avail']['medium'][0]:.3f}",
                        "",
                        f"x{S_NEW['avail']['medium'][0] / S_NEW['avail']['medium'][1]:.2f}",
                    ),
                    (
                        "soft soil",
                        f"{S_OLD['avail']['soft'][1]:.3f} of {S_OLD['avail']['soft'][0]:.3f}",
                        f"{S_NEW['avail']['soft'][1]:.3f} of {S_NEW['avail']['soft'][0]:.3f}",
                        "",
                        "cannot start (327: out of scope)",
                    ),
                ],
            ),
        )
    )
    S, rows = suspension(full)
    rr = []
    for p in ("design", "least"):
        a, b = rows[("before", p)], rows[("after", p)]
        rr.append(
            (
                f"{p}: {a['f']:g} Hz, zeta {a['z']:g}",
                f"{a['m']:,.1f} / {a['mu']:.1f}",
                f"{b['m']:,.1f} / {b['mu']:.1f}",
                f"{a['sig']:.1f} -> **{b['sig']:.1f}**",
                f"{S.SIG_ALLOW / 1e6:.0f}",
                f"{S.SIG_ALLOW / 1e6 - b['sig']:+.1f}",
                f"{a['travel'] * 1e3:.1f} -> {b['travel'] * 1e3:.1f}",
                f"{a['k'] / 1e3:.1f} -> {b['k'] / 1e3:.1f}",
                f"{a['bar']:.1f} -> {b['bar']:.1f}",
                f"{a['gas']:.3f} -> {b['gas']:.3f}",
                f"{a['grip']:.2f} -> {b['grip']:.2f}",
                f"{a['bolt']:.0f} -> {b['bolt']:.0f}",
                f"{a['speed']:g} -> {b['speed']:g}",
            )
        )
    out.append(
        (
            "suspension",
            md(
                (
                    "point (frequency held: the spring is sized on the sprung load)",
                    "rover / unsprung kg a corner, before",
                    "after",
                    "tube MPa, 50 mm steps to 2.0 m/s",
                    "limit",
                    "margin after",
                    "travel mm",
                    "spring kN/m a corner",
                    "static bar (40 mm plunger)",
                    "gas l at it",
                    "grip kN (5.0 down)",
                    "lockbolt N (810)",
                    "field speed m/s",
                ),
                rr,
            ),
        )
    )
    if full:
        f, z, tr = rows["choose"]
        out.append(
            (
                "choose",
                f"- 352's choice re-run over its grid at {M_ROVER:,.1f} kg: least {f:g} Hz, zeta {z:g}, "
                f"travel {tr * 1e3:.0f} mm (352: 2.5 Hz, 0.4, 25 mm)",
            )
        )
    return out


def main():
    full = "--quick" not in sys.argv
    parts = tables(full)
    print("\n\n".join(f"<!-- table:{k} -->\n{v}\n<!-- /table:{k} -->" for k, v in parts))
    print("\nfields:")
    for k, v in FIELDS.items():
        print(f"  {k} = {rounded(k, v):g}")
    if "--check" in sys.argv:
        with open(os.path.join(ROOT, "interfaces", "rover_envelope.json")) as fh:
            env = {x["name"]: x["value"] for x in json.load(fh)["fields"]}
        bad = [
            f"{k} {env.get(k)} != {rounded(k, v):g}"
            for k, v in FIELDS.items()
            if env.get(k) is None or abs(env[k] - rounded(k, v)) > 1e-6 * max(1.0, abs(env[k]))
        ]
        print(
            "\ncheck:",
            "the envelope holds every figure" if not bad else "DIFFER: " + "; ".join(bad),
        )
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
