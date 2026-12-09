"""Task 360: the drive power and the energy supply the rover needs to work at 2 m/s.

python3 -I docs/rover-drive/drive360.py           # prints every table (stdlib, a few seconds; from the repository's root)
python3 -I docs/rover-drive/drive360.py --write   # and writes them into docs/rover-drive/drive360.md
python3 -I docs/rover-drive/drive360.py --check   # checks drive360.md holds exactly what the script prints; exit 0 if so

A paper study: it reads interfaces/rover_envelope.json and changes nothing shared. Every input is
marked pub (published, SOURCES), der (derived here or by the run named) or ours (assumed here).
R1 drive power by speed, grade and load, and the speed today's 9,276 W drive holds; the fleet's reach
on the design case's grades. R2 energy a bay cycle and a shift at the fleet's 2 m/s reach. R3 ways to
supply it. R4 the rover's and the fleet's mass, trucks. R5 the same at 1.5 m/s.
"""
import json
import math
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MD = os.path.join(ROOT, "docs", "rover-drive", "drive360.md")
G = 9.81

SOURCES = {
    "WONG": "J. Y. Wong, Theory of Ground Vehicles (rolling-resistance table): 0.08 car-size pneumatic tyres on "
            "medium-hard soil, 0.015 on concrete, 0.30 on sand (the envelope's drive_rolling_resistance, run 327)",
    "BRIX": "Brixius (1987, ASAE 87-1622): rolling 1/Bn + 0.04 for the 6.50-10 tyre (run 327: 0.078 firm, 0.122 medium)",
    "PMS120": "https://www.e-kart.fr/images/stories/technique/perm/pms-120-l-specs.pdf (Heinzmann PMS 120 disc motor, "
              "48 V: S1 5.8 kW / 18.5 N m at 3,000 rpm, 20.4 N m at 1,500; 1.5x rated torque for ~15 s; ~12.3 kg)",
    "NEUGART": "run 327: Neugart NGV110 AGV wheel gear, ~16 kg at T2max 416 N m, scaled by torque (22 kg at 552 N m)",
    "ROLLS": "https://www.solar-electric.com/lib/wind-sun/rolls-S48-100LFP_ESS_data_sheet.pdf (S48-100LFP: 51.2 V "
             "100 Ah LFP, 5.12 kWh, 50.5 kg; run 352)",
    "W48": "https://cdn.shopify.com/s/files/1/0672/0815/1353/files/W48100B-IP65_DATASHEET.pdf (51.2 V 100 Ah LFP, "
           "46 kg; standard charge 20 A = 0.2 C; max continuous discharge 100 A)",
    "SCIB_MOD": "https://www.scribd.com/document/579611273/Module-Brochure (Toshiba SCiB module 2p12s: 24 x 20 Ah "
                "LTO cells, 27.6 V 40 Ah = 1.10 kWh, 14 kg, max charge 120 A (3 C); a copy of the maker's brochure)",
    "SCIB": "https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/SCiB_5F00_Brochure_5F00_"
            "Toshiba.pdf (Toshiba SCiB: full recharge in < 10 min (10 C); up to 85 % usable SOC; 6,000 rapid cycles)",
    "SCIB_HP": "https://news.toshiba.com/press-releases/press-release-details/2022/Toshiba-Launches-20Ah-HP-SCiBTM-"
               "Rechargeable-Lithium-ion-Battery-Cell-That-Delivers-Both-High-Energy-and-High-Power/default.aspx "
               "(20Ah-HP cell: 2.3 V, 1,900 W input for 10 s, 545 g)",
    "ENDURO": "https://www.conductix.ch/en/enduro-charging-contact-series (Conductix-Wampfler Enduro+ AGV charging "
              "contacts: 100-600 A at 100 % duty, 60 V DC (UL 583; designed to 150 V DC), +-15 mm x/y misalignment)",
    "NIO": "https://evkx.net/en/technology/charging/batteryswap/ (NIO Power Swap Station 4.0: automated swap in 144 s, "
           "maker's figure; the fastest published automated swap found)",
}

with open(os.path.join(ROOT, "interfaces", "rover_envelope.json")) as f:
    ENV = {x["name"]: x["value"] for x in json.load(f)["fields"]}

# ---------------------------------------------------------------- inputs
CRR = ENV["drive_rolling_resistance"]        # 0.08 pub (Wong) / ours (soil), run 327
CRR_MED = 0.122                              # pub (Brixius, medium soil CI 0.7 MPa; run 327)
ETA = 0.85                                   # ours (327): motor, inverter and gear
ETA_GEAR = 0.95                              # ours: the planetary wheel gear's share of the 0.85
P_TODAY = ENV["drive_power_peak"]            # 9,276 W, der (327) at 1.0 m/s
F_TODAY = ENV["drive_force_start"]           # 7,884 N, der (327): 552 N m a wheel
A = ENV["accel_travel"]                      # 1.0 m/s^2 der (099)
V = ENV["speed_travel"]                      # 2.0 m/s der (352, task 355)
R_ROLL = 0.28                                # ours (327): 6.50-10 rolling radius
BAY9 = 8.968 * 10.616 + 10 * 2.35 + 9 * 32.4  # 410.3 kg der (parts.md; run 352's bay(9))
# The rover, everything counted (der: run 328's 2,124.6 kg with 327's 120 kg drive and a 100 kg battery
# (ours), + run 352's suspension 109.1 (the envelope) + 328's 25 kg motors for 2 m/s (ours) + 352's
# battery at 328's duty (+52): 2,310.7 kg (352).
M_328 = (ENV["mass"] + 60 + 130 + 100 + ENV["steering_added_mass_max"] + 20 + ENV["drive_mass"]
         + ENV["sensors_mass"] + 100.0)
M_TODAY = M_328 + ENV["suspension_added_mass"] + 25.0 + 52.0   # 2,310.7 (352: battery +52 on 328's 100)
M_CORE = M_328 - 100.0 - ENV["drive_mass"] + ENV["suspension_added_mass"]       # without drive and battery
GRADES = (0.0, 0.05, 0.10, 0.15)

# The fleet's reach (run 328, library rover-speed.md): a rover's round trip
# t_cell + 2 drive(d) + placing 12.37 + exit 6.276 <= n x 136.17 s.
CYCLE_J, IN_CELL_J, PLACE, EXIT = 136.17, 147.40, 12.370, 12.370 - 6.094   # pub (spec J) / der (328)
N_FLEET = 10
SHIFT_S = 10 * 3600.0                        # ours (328, 352): a 10 h shift
HOTEL_W = ENV["sensors_power"] + 150 + 200 + ENV["suspension_power_driving"]  # pub 71.3 + ours 150, 200 (328) + 80 (352)
LEVEL_WH = 1.1                               # der (352): level control a bay
ENTRY_M = 2 * 7.20                           # ours: entry and exit, each the 7.20 m pile-free park (140)
# Design case grade mix (ours; library field.md: up to 15 % along the row, 5 % across): the path from the
# cell to a bay is half along a row's aisle at 15 % and half along a corridor across the rows at 5 %
# (Manhattan, as 328's square site); half the bays lie uphill of the cell, half downhill.
MIX = ((0.5, 0.05), (0.5, 0.15))


def resist(m, g, crr=CRR):
    th = math.atan(g)
    return m * G * (math.sin(th) + crr * math.cos(th))


def drive_s(d, v, a=A):
    if d <= 0:
        return 0.0
    return d / v + v / a if d >= v * v / a else 2 * math.sqrt(d / a)


def round_trip_flat(d, v):
    return IN_CELL_J + 2 * drive_s(d, v) + PLACE + EXIT


def reach_flat(v, n=N_FLEET, extra=0.0):
    lo, hi = 0.0, 1e5
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if round_trip_flat(mid, v) + extra <= n * CYCLE_J else (lo, mid)
    return lo


# ---------------------------------------------------------------- a leg, integrated in time
def leg(m, segs, p_el, f_max, v_cap, dt=0.01):
    """Drive a leg from rest to rest over segs [(length, signed grade)]. Force available
    min(f_max, p_el * ETA / v); accelerate at most A, brake at A to stop; speed capped at v_cap
    (downhill held by the brakes). Returns (s, electrical J, braking J at the wheels)."""
    total = sum(s for s, _ in segs)
    x = v = t = e = brake = 0.0
    k, edge = 0, segs[0][0]
    while x < total - 1e-6:
        while x >= edge and k < len(segs) - 1:
            k += 1
            edge += segs[k][0]
        r = resist(m, segs[k][1]) if segs[k][1] >= 0 else m * G * (
            -math.sin(math.atan(-segs[k][1])) + CRR * math.cos(math.atan(-segs[k][1])))
        if total - x <= v * v / (2 * A) + 1e-9:          # stop at A
            acc = -A
        else:
            f_av = min(f_max, p_el * ETA / max(v, 1e-3))
            acc = min(A, (f_av - r) / m)
            if v >= v_cap - 1e-9 and acc > 0:
                acc = 0.0
            if v + acc * dt > v_cap:
                acc = (v_cap - v) / dt
        f = m * acc + r
        vn = max(v + acc * dt, 0.0)
        vm = (v + vn) / 2
        if vn == 0.0 and vm == 0.0:                     # cannot move: stalled on the grade
            return float("inf"), e, brake
        if f > 0:
            e += f * vm * dt / ETA
        else:
            brake += -f * vm * dt
        x += vm * dt
        v = vn
        t += dt
    return t, e, brake


def cycle(m_e, d, p_el, f_max, v_cap, mix=MIX):
    """Out laden, back empty, over the grade mix, mean of a bay uphill and a bay downhill of the cell.
    Returns dict: mean and uphill-bay drive seconds, drive J, braking J."""
    m_l = m_e + BAY9
    out = [(d * w, g) for w, g in mix]                    # corridor, then aisle
    back = [(d * w, g) for w, g in reversed(mix)]
    res = []
    for sgn in (1, -1):                                   # bay uphill, bay downhill
        t1, e1, b1 = leg(m_l, [(s, sgn * g) for s, g in out], p_el, f_max, v_cap)
        t2, e2, b2 = leg(m_e, [(s, -sgn * g) for s, g in back], p_el, f_max, v_cap)
        res.append((t1 + t2, e1 + e2, b1 + b2))
    return {"t": (res[0][0] + res[1][0]) / 2, "t_up": res[0][0], "e": (res[0][1] + res[1][1]) / 2,
            "brake": (res[0][2] + res[1][2]) / 2, "e_up": res[0][1]}


def reach_mix(m_e, p_el, f_max, v_cap, key="t", mix=MIX, extra=0.0):
    """Farthest d n rovers serve on the mix: drive time is linear in d past the starts (checked)."""
    budget = N_FLEET * CYCLE_J - IN_CELL_J - PLACE - EXIT - extra
    d1, d2 = 600.0, 1200.0
    t1, t2 = cycle(m_e, d1, p_el, f_max, v_cap, mix)[key], cycle(m_e, d2, p_el, f_max, v_cap, mix)[key]
    d = d1 + (budget - t1) * (d2 - d1) / (t2 - t1)
    err = cycle(m_e, d, p_el, f_max, v_cap, mix)[key] - budget
    assert abs(err) < 0.5, err
    return d


def md(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


# ---------------------------------------------------------------- R1: drive power by grade and load
def drive_for(m_e, v):
    """The drive that keeps v laden up 15 % and starts there at A: continuous and peak (electrical), force."""
    m_l = m_e + BAY9
    f_climb = resist(m_l, 0.15)
    f_start = f_climb + m_l * A
    return {"p_cont": f_climb * v / ETA, "p_peak": f_start * v / ETA, "f_start": f_start, "f_climb": f_climb,
            "t_wheel": f_start * R_ROLL / 4, "t_climb": f_climb * R_ROLL / 4}


def t_r1(m_e):
    rows = []
    for lab, m in (("laden", m_e + BAY9), ("empty", m_e)):
        for g in GRADES:
            f = resist(m, g)
            vh = min(P_TODAY * ETA / f, 9.99) if f <= F_TODAY else 0.0
            a2 = min(A, (min(F_TODAY, P_TODAY * ETA / V) - f) / m)
            rows.append([lab, f"{m:,.0f}", f"{g:.0%}", f"{f:,.0f}", f"{f * V / ETA / 1000:.1f}",
                         f"{(f + m * A) * V / ETA / 1000:.1f}", f"{resist(m, g, CRR_MED) * V / ETA / 1000:.1f}",
                         f"**{min(vh, V):.2f}**" + (f" ({vh:.2f} uncapped)" if vh > V else ""),
                         f"{a2:+.2f}" if a2 < A else "1.00"])
    return md(("load", "kg", "grade", "rolling + grade N (crr 0.08)", "kW at 2.0 m/s steady",
               "kW at 2.0 m/s, accelerating 1 m/s^2", "kW at 2.0 steady, crr 0.122 (Brixius medium)",
               "speed held at 9,276 W, m/s", "accel. left at 2.0 m/s, m/s^2"), rows)


def t_r1_reach(m_e, drive):
    """Does a rover that slows on grades still serve the fleet's 2 m/s reach?"""
    d0 = reach_flat(V)
    rows = []
    cases = [("today's drive: 9,276 W, 7,884 N", P_TODAY, F_TODAY),
             (f"R1's drive: {drive['p_peak'] / 1000:.1f} kW peak, {drive['f_start']:,.0f} N", drive["p_peak"],
              drive["f_start"])]
    out = {}
    for lab, p, fm in cases:
        for mlab, mix in (("design mix (5 % / 15 %)", MIX), ("all at 15 % (bound)", ((1.0, 0.15),)),
                          ("flat", ((1.0, 0.0),))):
            c = cycle(m_e, d0, p, fm, V, mix)
            rt = IN_CELL_J + c["t"] + PLACE + EXIT
            rt_up = IN_CELL_J + c["t_up"] + PLACE + EXIT
            r = reach_mix(m_e, p, fm, V, "t", mix)
            n = math.ceil(rt / CYCLE_J - 1e-9)
            n_up = math.ceil(rt_up / CYCLE_J - 1e-9)
            out[(lab[:5], mlab[:4])] = (rt, r, n)
            rows.append([lab, mlab, f"{rt:,.1f}", f"{rt_up:,.1f}", f"{N_FLEET * CYCLE_J:,.1f}",
                         f"**{'yes' if rt <= N_FLEET * CYCLE_J + 0.05 else 'no'}**", f"{r:,.0f}", f"{n} ({n_up})"])
    return md(("drive", "grades", f"round trip at {d0:,.0f} m, mean s", "bay uphill s", "10 rovers allow s",
               "10 serve the 2 m/s reach", "reach of 10 m", "rovers for that reach (all bays uphill)"),
              rows), out


# ---------------------------------------------------------------- the drive's bill (R1 -> R4)
PMS_S1_KW, PMS_RPM, PMS_T_S1, PMS_KG = 5.8, 3000.0, 18.5, 12.3   # pub (PMS120)
INV_KG = 4.0                                 # ours: a 48 V, ~250 A motor controller a wheel
OLD_MOTOR_KG = 8.0                           # ours (327): 2 kW motor and inverter a wheel
GEAR_KG_PER_NM = 22.0 / 552.0                # der (327, Neugart scaled)


def drive_bill(m_e, v):
    d = drive_for(m_e, v)
    w_rpm = v / R_ROLL * 60 / (2 * math.pi)
    ratio = PMS_RPM / w_rpm
    t_m_cont = d["t_climb"] / ratio / ETA_GEAR
    t_m_peak = d["t_wheel"] / ratio / ETA_GEAR
    shaft_kw = d["f_climb"] * v / ETA_GEAR / 4 / 1000
    gear = GEAR_KG_PER_NM * max(552.0, d["t_wheel"])
    mass = 4 * (gear + PMS_KG + INV_KG)
    ok = shaft_kw <= PMS_S1_KW and t_m_cont <= PMS_T_S1 and t_m_peak <= 1.5 * PMS_T_S1
    return dict(d, ratio=ratio, wheel_rpm=w_rpm, t_m_cont=t_m_cont, t_m_peak=t_m_peak, shaft_kw=shaft_kw,
                gear=gear, mass=mass, ok=ok)


# ---------------------------------------------------------------- R2: energy a cycle and a shift
def energy(m_e, v, drive, d=None):
    d = reach_flat(v) if d is None else d
    c = cycle(m_e, d, drive["p_peak"], drive["f_start"], v)
    t_cyc = N_FLEET * CYCLE_J                        # at the reach a rover's round trip is the fleet's interval
    e_place = (resist(m_e + BAY9, 0) + resist(m_e, 0)) / 2 * ENTRY_M / ETA
    parts = {
        "drive out laden and back empty": c["e"] / 3.6e6,
        "entry and exit at the row (2 x 7.2 m)": e_place / 3.6e6,
        "hotel: sensors 71, controls 150, masts/steering 200, suspension valves 80 W": HOTEL_W * t_cyc / 3.6e6,
        "level control (352)": LEVEL_WH / 1000,
    }
    e_cyc = sum(parts.values())
    n = SHIFT_S / t_cyc
    return {"d": d, "parts": parts, "cycle": e_cyc, "n": n, "shift": e_cyc * n, "t_cyc": t_cyc,
            "brake": c["brake"] / 3.6e6, "regen": 0.5 * c["brake"] * ETA / 3.6e6, "t_drive": c["t"]}


def t_r2(en, v):
    rows = [[k, f"{x:.3f}", "der" if "drive" in k or "entry" in k else ("pub/ours" if "hotel" in k else "der (352)")]
            for k, x in en["parts"].items()]
    rows.append([f"**a bay cycle ({en['t_cyc']:,.1f} s, {en['d']:,.0f} m out at {v:g} m/s, design grade mix)**",
                 f"**{en['cycle']:.3f}**", "der"])
    rows.append([f"**a 10 h shift ({en['n']:.2f} cycles)**", f"**{en['shift']:.1f}**", "der (shift ours)"])
    rows.append(["braking on descents (wheels; not counted above)", f"{en['brake']:.3f}", "der"])
    rows.append(["of which back with regen at half, through 0.85 (ours; sensitivity)", f"-{en['regen']:.3f}", "ours"])
    return md(("energy at the battery", "kWh", "basis"), rows)


# ---------------------------------------------------------------- R3: ways to supply it
LFP_KWH, LFP_KG, LFP_USE = 5.12, 50.5, 0.80      # pub (ROLLS) / ours (352: 80 % usable)
LTO_KWH, LTO_KG, LTO_C, LTO_USE = 27.6 * 40 / 1000, 14.0, 3.0, 0.85   # pub (SCIB_MOD, SCIB)
LTO_C_CELL = 10.0                                # pub (SCIB): 10 C full recharge
PACK_OVER = 0.15                                 # ours: enclosure, BMS, cabling on bare LTO modules
CONTACT_A, CONTACT_V, CONTACT_KG = 600.0, 57.6, 6.0   # pub (ENDURO) / ours: charge voltage, collector a set
T_DOCK = 10.0                                    # ours: contacts made and current up, then down, in the visit
SWAP_S = 144.0                                   # pub (NIO)
SWAP_EVERY = 4                                   # ours: a swap every 4th visit
SWAP_FRAME_KG = 20.0                             # ours: latches, guides, a connector


def lto_for(e_cyc, n_cyc, c_rate):
    """Least LTO modules that run a shift charging at the cell each visit at c_rate."""
    t_ch = IN_CELL_J - T_DOCK
    for k in range(1, 200):
        kwh = k * LTO_KWH
        p_in = min(e_cyc * 3600 / t_ch, c_rate * kwh)            # kW the battery takes
        deficit = max(0.0, e_cyc - p_in * t_ch / 3600)
        if math.ceil(n_cyc) * deficit + e_cyc <= LTO_USE * kwh:   # a cycle's reserve, the shortfall summed
            return k, kwh, p_in
    raise ValueError


def supply(en):
    e, n = en["cycle"], en["n"]
    opts = []
    # A: a battery for the whole shift (LFP packs, charged between shifts)
    k = math.ceil(e * n / LFP_USE / LFP_KWH)
    opts.append(("A. LFP battery for the whole shift, charged between shifts", k * LFP_KG,
                 f"{k} x 5.12 kWh = {k * LFP_KWH:.1f} kWh", 0.0, "1 (packs only; a 0.2 C charger a rover)",
                 "pub ROLLS / W48 (0.2 C charge: 5 h between shifts)"))
    # B: charge at the cell each visit (LTO at 3 C module rating; 10 C cell claim as sensitivity)
    for c, tag in ((LTO_C, "module 3 C"), (LTO_C_CELL, "cell 10 C")):
        k, kwh, p_in = lto_for(e, n, c)
        amps = p_in * 1000 / CONTACT_V
        sets = math.ceil(amps / CONTACT_A)
        m = k * LTO_KG * (1 + PACK_OVER) + sets * CONTACT_KG
        opts.append((f"B. charge at the cell each visit: LTO, {tag}", m,
                     f"{k} x 1.10 kWh = {kwh:.1f} kWh; takes {p_in:.0f} kW for {IN_CELL_J - T_DOCK:.0f} s "
                     f"({amps:,.0f} A: {sets} x 600 A contact sets)", 0.0,
                     "3 (LTO at ~3x LFP a kWh; two ~50 kW chargers at the cell, as two rovers overlap there; contacts)",
                     "pub SCIB_MOD" if c == LTO_C else "pub SCIB (10 C, cell figure)"))
    # C: battery swap every SWAP_EVERY visits (LFP packs; the swap needs the rover still and free of the cell)
    k = math.ceil(SWAP_EVERY * e / LFP_USE / LFP_KWH)
    opts.append((f"C. swap an LFP pack every {SWAP_EVERY} visits", k * LFP_KG + SWAP_FRAME_KG,
                 f"{k} x 5.12 kWh = {k * LFP_KWH:.1f} kWh", SWAP_S / SWAP_EVERY,
                 "4 (a swap station, a pool of packs charging, a robot)", "pub NIO (144 s) / ROLLS"))
    return opts


def t_r3(opts, m_e_nobatt):
    rows = []
    for name, m, what, dt, cost, basis in opts:
        r = reach_mix(m_e_nobatt + m, DRV2["p_peak"], DRV2["f_start"], V, "t", MIX, extra=dt) if dt else None
        rows.append([name, f"**{m:,.0f}**", what, f"{dt:.0f}" + (f" (reach of 10: {r:,.0f} m)" if r else ""),
                     cost, basis])
    return md(("way", "added kg a rover", "what", "s added a cycle", "cost order (1 least, ours)", "basis"), rows)


# ---------------------------------------------------------------- R4: masses and trucks
FT, IN, LB = 0.3048, 0.0254, 0.45359237
PAY_53 = 46000 * LB                                    # pub (328: 53 ft flatbed payload)


def trucks(m, width=ENV["width"], length=ENV["length"]):
    """Run 328's F3: drive-on a 53 ft flatbed, single tier, in file and abreast."""
    n_long = int((53 * FT + 0.15) / (length + 0.15) + 1e-9)
    n_w = int((102 * IN + 0.01) / (width + 0.01) + 1e-9)
    pos = n_long * n_w
    k = min(pos, int(PAY_53 // m))
    return k, math.ceil(N_FLEET / k), pos


# ---------------------------------------------------------------- the whole study at a speed
def converge(v):
    """Rover mass with R1's drive and R3's lightest no-time-added supply, iterated (the drive and battery
    depend on the mass they move)."""
    m_e = M_TODAY
    for _ in range(30):
        bill = drive_bill(m_e, v)
        en = energy(m_e, v, bill)
        opts = supply(en)
        best = min((o for o in opts if o[3] == 0.0 and "10 C" not in o[0]), key=lambda o: o[1])
        m_new = M_CORE + bill["mass"] + best[1]
        if abs(m_new - m_e) < 0.01:
            break
        m_e = m_new
    return m_e, bill, en, opts, best


def main():
    global DRV2
    out = []
    m2, bill2, en2, opts2, best2 = converge(V)
    DRV2 = bill2
    r1_drive = drive_bill(M_TODAY, V)
    out.append(("inputs", md(("input", "value", "basis"), [
        ("rover today, everything counted (352)", f"{M_TODAY:,.1f} kg; laden {M_TODAY + BAY9:,.1f}", "der (328, 352)"),
        ("of which drive (327) / battery (352)", f"{ENV['drive_mass']:.0f} / 152 kg; motors for 2 m/s +25", "ours / pub / ours"),
        ("rover without drive and battery, suspension in", f"{M_CORE:,.1f} kg", "der"),
        ("bay of 9", f"{BAY9:.1f} kg", "der (parts.md)"),
        ("rolling resistance", f"{CRR} (Wong, medium-hard soil); {CRR_MED} Brixius medium as a check", "pub WONG, BRIX"),
        ("motor + inverter + gear efficiency", f"{ETA}", "ours (327)"),
        ("today's drive", f"{P_TODAY:,.0f} W peak (electrical), {F_TODAY:,.0f} N start", "der (327) at 1.0 m/s"),
        ("acceleration, speed", f"{A} m/s^2, {V} m/s", "der (099; 352)"),
        ("fleet reach", f"10 rovers, {CYCLE_J} s a bay, {IN_CELL_J} s in the cell, place {PLACE} + exit {EXIT:.3f} s", "pub / der (328)"),
        ("design grade mix", "half the path at 15 % (aisle, along the rows), half at 5 % (corridor, across); half the bays uphill", "ours (field.md's limits)"),
        ("shift", "10 h", "ours (328, 352)"),
    ])))
    out.append(("r1", t_r1(M_TODAY)))
    tab, rr = t_r1_reach(M_TODAY, r1_drive)
    out.append(("r1_reach", tab))
    b = bill2
    out.append(("drive", md(("R1's drive at R4's mass", "value", "basis"), [
        ("laden mass, 15 %, 2.0 m/s", f"{m2 + BAY9:,.1f} kg", "der"),
        ("continuous (climb 15 % laden at 2.0 m/s)", f"**{b['p_cont'] / 1000:.1f} kW** electrical; {b['f_climb']:,.0f} N, {b['t_climb']:.0f} N m a wheel", "der"),
        ("peak (start up 15 % laden at 1 m/s^2 to 2.0 m/s)", f"**{b['p_peak'] / 1000:.1f} kW** electrical; {b['f_start']:,.0f} N, {b['t_wheel']:.0f} N m a wheel", "der"),
        ("against today's", f"{P_TODAY / 1000:.1f} kW, {F_TODAY:,.0f} N: x{b['p_peak'] / P_TODAY:.2f} power, x{b['f_start'] / F_TODAY:.2f} force", "der"),
        ("motor a wheel: Heinzmann PMS 120, 48 V", f"S1 {PMS_S1_KW} kW at {PMS_RPM:.0f} rpm vs {b['shaft_kw']:.2f} kW needed; {b['t_m_cont']:.1f} N m cont. (S1 {PMS_T_S1}), {b['t_m_peak']:.1f} N m peak (1.5x = {1.5 * PMS_T_S1:.2f}); {'fits' if b['ok'] else 'DOES NOT FIT'}", "pub PMS120"),
        ("gear ratio", f"{b['ratio']:.1f}:1 ({b['wheel_rpm']:.1f} wheel rpm at 2.0 m/s)", "der"),
        ("drive mass", f"4 x (gear {b['gear']:.1f} + motor {PMS_KG} + inverter {INV_KG}) = **{b['mass']:.1f} kg** (327: 120; 328/352 +25 for 2 m/s)", "der / pub / ours"),
        ("traction start / climb", f"{b['f_start'] / ((m2 + BAY9) * G * math.cos(math.atan(0.15))):.3f} / {b['f_climb'] / ((m2 + BAY9) * G * math.cos(math.atan(0.15))):.3f} of wheel load (Brixius firm 0.674, medium 0.522 at 20 % slip)", "der / pub BRIX (327)"),
    ])))
    out.append(("r2", t_r2(en2, V)))
    out.append(("r3", t_r3(opts2, m2 - best2[1])))
    k_t, n_t, pos = trucks(m2)
    k_0, n_0, _ = trucks(M_TODAY)
    out.append(("r4", md(("item", "kg a rover", "10 rovers kg", "F3 drive-on 53 ft flatbed (1.29 m body)"), [
        ("today (352: 152 kg battery at 328's duty, +25 motors)", f"{M_TODAY:,.1f}", f"{10 * M_TODAY:,.0f}", f"{k_0} a load, {n_0} trucks"),
        ("rover without drive and battery", f"{M_CORE:,.1f}", "", ""),
        ("+ R1's drive", f"+{bill2['mass']:.1f}", "", ""),
        (f"+ R3: {best2[0]}", f"+{best2[1]:.1f}", "", ""),
        ("**at 2.0 m/s with R1's drive and R3's choice**", f"**{m2:,.1f}** ({m2 - M_TODAY:+.1f})", f"**{10 * m2:,.0f}**",
         f"**{k_t} a load ({pos} places, {PAY_53:,.0f} kg payload), {n_t} trucks**"),
        ("whole-shift LFP instead (A)", f"{M_CORE + bill2['mass'] + opts2[0][1]:,.1f}", f"{10 * (M_CORE + bill2['mass'] + opts2[0][1]):,.0f}",
         "%d a load, %d trucks" % trucks(M_CORE + bill2['mass'] + opts2[0][1])[:2]),
        ("mass at which 10 no longer fit 2 trucks", f"{PAY_53 / 5:,.0f}", "", "5 a truck at 20,865 kg payload"),
    ])))
    k, kwh, p_in = lto_for(en2["cycle"], en2["n"], LTO_C)
    short = math.ceil(en2["n"]) * max(0.0, en2["cycle"] - p_in * (IN_CELL_J - T_DOCK) / 3600) + en2["cycle"]
    k_c = math.ceil(SWAP_EVERY * en2["cycle"] / LFP_USE / LFP_KWH)
    out.append(("margins", md(("margin", "value", "limit", "basis"), [
        ("B: LTO string's charge voltage (24 cells x 2.8 V)", f"{24 * 2.8:.1f} V", f"{60:.0f} V DC UL listing (designed to 150)", "ours / pub ENDURO"),
        ("B: shortfall over a shift + a cycle's reserve", f"{short:.1f} kWh", f"{LTO_USE * kwh:.1f} kWh usable ({k} modules at 85 %)", "der"),
        ("B: charge current", f"{p_in * 1000 / CONTACT_V:,.0f} A", f"{math.ceil(p_in * 1000 / CONTACT_V / CONTACT_A) * CONTACT_A:,.0f} A (contact sets x 600)", "der / pub ENDURO"),
        ("C: LFP packs' continuous discharge at 1 C", f"{k_c * LFP_KWH:.1f} kW", f"R1's peak {bill2['p_peak'] / 1000:.1f} kW, climb {bill2['p_cont'] / 1000:.1f} kW", "pub W48 / der"),
        ("trucks: rover mass", f"{m2:,.1f} kg", f"{PAY_53 / 5:,.0f} kg (5 a truck)", "der (328)"),
    ])))
    # R5: 1.5 m/s
    v5 = 1.5
    m5, bill5, en5, opts5, best5 = converge(v5)
    rows = []
    for lab, v, m, bl, en, best in (("2.0 m/s", V, m2, bill2, en2, best2), ("1.5 m/s", v5, m5, bill5, en5, best5)):
        rows.append([lab, f"{en['d']:,.0f}", f"{bl['p_cont'] / 1000:.1f} / {bl['p_peak'] / 1000:.1f}", f"{bl['mass']:.1f}",
                     f"{en['cycle']:.3f} / {en['shift']:.1f}", f"{best[1]:.0f} (LTO {best[2].split(';')[0]})",
                     f"{opts5[0][1] if v == v5 else opts2[0][1]:.0f}", f"**{m:,.1f}**", f"{10 * m:,.0f}", "%d" % trucks(m)[1]])
    out.append(("r5", md(("speed", "reach of 10, flat m", "drive kW cont. / peak", "drive kg", "kWh a cycle / shift",
                          "B: charge each visit, kg", "A: whole shift LFP, kg", "rover kg", "10 rovers kg", "trucks"), rows)))
    out.append(("summary", "\n".join([
        f"- today's 9,276 W drive holds 2.0 m/s laden up to 5 %; on 10 / 15 % it holds "
        f"{min(P_TODAY * ETA / resist(M_TODAY + BAY9, 0.10), V):.2f} / {min(P_TODAY * ETA / resist(M_TODAY + BAY9, 0.15), V):.2f} m/s laden",
        f"- on the design grade mix the 9,276 W rover's round trip at the 2 m/s reach is {rr[('today', 'desi')][0]:,.1f} s "
        f"against {N_FLEET * CYCLE_J:,.1f}: 10 rovers {'still serve' if rr[('today', 'desi')][0] <= N_FLEET * CYCLE_J + 0.05 else 'no longer serve'} "
        f"{reach_flat(V):,.0f} m (reach {rr[('today', 'desi')][1]:,.0f} m; {rr[('today', 'desi')][2]} rovers needed)",
        f"- R1's drive: {bill2['p_cont'] / 1000:.1f} kW continuous, {bill2['p_peak'] / 1000:.1f} kW peak, {bill2['mass']:.1f} kg",
        f"- energy at the 2 m/s reach: {en2['cycle']:.2f} kWh a bay cycle, {en2['shift']:.1f} kWh a 10 h shift",
        f"- lightest supply adding no time: {best2[0]}: {best2[1]:.0f} kg (whole-shift LFP {opts2[0][1]:.0f} kg)",
        f"- rover {m2:,.1f} kg ({m2 - M_TODAY:+.1f} on {M_TODAY:,.1f}); 10 rovers {10 * m2:,.0f} kg; {n_t} drive-on trucks",
    ])))
    return out


def render(parts):
    return "\n\n".join(f"<!-- table:{k} -->\n{v}\n<!-- /table:{k} -->" for k, v in parts)


if __name__ == "__main__":
    parts = main()
    print(render(parts))
    print("\nSources:\n" + "\n".join(f"- {k}: {v}" for k, v in SOURCES.items()))
    if "--write" in sys.argv:
        with open(MD) as f:
            doc = f.read()
        for k, v in parts:
            doc = re.sub(rf"<!-- table:{k} -->.*?<!-- /table:{k} -->",
                         lambda _m: f"<!-- table:{k} -->\n{v}\n<!-- /table:{k} -->", doc, flags=re.S)
        with open(MD, "w") as f:
            f.write(doc)
    if "--check" in sys.argv:
        with open(MD) as f:
            doc = f.read()
        bad = [k for k, v in parts if f"<!-- table:{k} -->\n{v}\n<!-- /table:{k} -->" not in doc]
        # every number in the prose (outside tables, code and sources) must be one the script prints,
        # or a run / task number
        text = render(parts) + "\n" + "\n".join(SOURCES.values())
        prose = re.sub(r"<!-- table:(\w+) -->.*?<!-- /table:\1 -->", "", doc, flags=re.S).split("## Sources")[0]
        prose = re.sub(r"```.*?```", "", prose, flags=re.S)
        runs = {"099", "128", "140", "309", "327", "328", "352", "355", "360"}
        bad += ["prose " + n for n in sorted(set(re.findall(r"\d[\d,]*(?:\.\d+)?", prose)))
                if n not in text and n not in runs]
        print("\ncheck:", "drive360.md holds every figure" if not bad else "DIFFER: " + ", ".join(bad))
        sys.exit(1 if bad else 0)
