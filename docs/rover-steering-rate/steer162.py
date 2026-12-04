"""Run 162: the steering torque of a 6.50-10 wheel on the rover, the published units that could turn it,
and the steering rate that is buildable.   python3 -I steer162.py   (stdlib only, < 1 s; output in steer162.txt)
Basis: pub (published, URL in the report), der (derived here), ours (assumed). SI units.

R1  torque per wheel: tyre bore torque (contact-patch friction, Prakash, Vignati & Sabbioni 2023, arXiv 2303.03018,
    eq. 8 with uniform pressure) / tyre share of the kingpin torque (Mateichyk et al. 2024, Appl. Sci. 14 10925:
    75-90 % on asphalt) x soil/floor ratio (Lee et al. 2010, J. Biosyst. Eng. 35(4) 231, Fig. 12, read at 40 deg).
    Rolling: the same paper's exponential decay over 5a/6 of rolled distance; at steering rate w and speed v the
    steady twist is (5a/6) w / v, so M_roll = min(M_static, K_t (5a/6) w / v).
R3  each unit against the design torque and each rate; power 4 wheels x T x w; mass from the datasheets.
R5  tip ratio with the steering units' mass added (run 161's tip model, imported from entry162.py).
"""
import math, importlib.util, os

g = 9.81
# ---------------- wheel load (envelope: interfaces/rover_envelope.json) ----------------
M_ROVER, M_PAY, TRACK, SHIFT = 1500.0, 450.0, 1.10, 0.245          # envelope (140/145)
F_NOM = (M_ROVER + M_PAY) * g / 4                                   # der: bay centred, wheels at the masts' Y
F_MAX = F_NOM + M_PAY * g * SHIFT / TRACK / 2                       # der: cradles side-shifted 0.245 m
# ---------------- the tyre: 6.50-10 10PR (BKT Power Trax HD, pub) ----------------
OD, SEC_W, SLR_RATED, F_RATED, P_MAX = 0.595, 0.193, 0.278, 1950 * g, 7.8e5   # pub BKT
R_T = OD / 2
K_DATASHEET = F_RATED / (R_T - SLR_RATED)                           # der: vertical k from the static loaded radius
K_128 = 300e3                                                       # pub/der 128 (central of 150/300/500)
TREAD_HALF = 0.75 * SEC_W / 2                                       # ours: contact width 75 % of section width

def m_rect(F, mu, a, b, n=120):
    """bore torque of a uniform-pressure a x b (half-lengths) patch: mu F <r>"""
    s = 0.0
    for i in range(n):
        x = -a + (i + 0.5) * 2 * a / n
        for j in range(n):
            y = -b + (j + 0.5) * 2 * b / n
            s += math.hypot(x, y)
    return mu * F * s / (n * n)

def patches(F):
    """(label, a, b, M/mu) for the three patch models"""
    out = []
    r = math.sqrt(F / (math.pi * P_MAX))                            # der: area F/p, circle
    out.append(("circle F/p at 7.8 bar", r, r, 2.0 / 3.0 * F * r))
    for k, lab in ((K_DATASHEET, "datasheet k %.0f kN/m" % (K_DATASHEET / 1e3)), (K_128, "128's k 300 kN/m")):
        d = F / k; a = math.sqrt(2 * R_T * d - d * d)
        out.append(("chord, " + lab, a, TREAD_HALF, m_rect(F, 1.0, a, TREAD_HALF)))
    return out

MU_FLOOR = (0.7, 0.8, 0.9)          # low pub (Prakash 2023 uses 0.7), central/high ours (dry concrete)
TYRE_SHARE = (0.90, 0.825, 0.75)    # pub Mateichyk 2024: tyre 75-90 % of the kingpin torque on asphalt
SOIL = (0.95, 1.10, 1.26)           # pub Lee 2010 Fig.12 at 40 deg: soft/hard soil over cement floor (read, +-0.05)
SOIL_DESIGN, SOIL_STRESS = 1.30, 2.0  # der (pub high, rounded up) / ours (loose gravel, unmeasured)
K_TORS = (3000.0, 10000.0)          # ours: tyre yaw stiffness N m/rad (3000 is Prakash's simulation value, 200 kg tyre)

def static_floor(F, which):
    """kingpin torque on a floor: which 0 low, 1 central, 2 high"""
    P = patches(F)
    mo = [p[3] for p in P]
    base = {0: min(mo), 1: P[1][3], 2: max(mo)}[which]
    return base * MU_FLOOR[which] / TYRE_SHARE[which], P

def rolling(Ms, a, w_deg, v, kt):
    return min(Ms, kt * (5 * a / 6) * math.radians(w_deg) / v)

# ---------------- R2: units (pub unless marked) ----------------
UNITS = [
 # name, T_peak, T_cont, rate_max deg/s, mass kg, power W, env, price, takes a 6.50-10 wheel
 dict(n="Cone Drive W7 slew drive (worm, 47:1)", T=3500.0, Tc=3500.0, w=15.0, m=29.0, P="motor not incl.",
      env="outdoor slew (solar trackers); IP n/p", price="n/p", wheel=True, basis="pub"),
 dict(n="AGV Motor HKT-WDS-210-1260-400 (1000 kg)", T=1.27 * 160, Tc=1.27 * 160, w=112.5, m=21.8, P="400 W",
      env="IP n/p; AGV floor", price="$2,300", wheel=False, basis="pub (T der: 1.27 N m x 160)"),
 dict(n="AGV Motor HKT-WDS-300-2200-670 (2000 kg)", T=2.22 * 226, Tc=2.22 * 226, w=76.3, m=115.0, P="670 W",
      env="IP n/p; AGV floor", price="$3,900", wheel=False, basis="pub (T der: 2.22 N m x 226)"),
 dict(n="Harmonic Drive SHA40A-120 + HA-800-24D", T=802.0, Tc=382.0, w=200.0, m=13.0, P="200 V driver",
      env="IP54, indoors, no dust (datasheet)", price="n/p", wheel=True, basis="pub"),
 dict(n="Harmonic Drive SHA40A-100 + HA-800-24D", T=738.0, Tc=327.0, w=240.0, m=13.0, P="200 V driver",
      env="IP54, indoors, no dust (datasheet)", price="n/p", wheel=True, basis="pub"),
 dict(n="Parker Helac L10-3.0 helical hydraulic, 180 deg", T=340.0, Tc=340.0, w=float("inf"), m=10.0,
      P="121 cm3 per 180 deg at 210 bar", env="sealed hydraulic, mobile equipment", price="n/p", wheel=True, basis="pub"),
 dict(n="Parker Helac L10-5.5 helical hydraulic, 180 deg", T=620.0, Tc=620.0, w=float("inf"), m=14.1,
      P="192 cm3 per 180 deg at 210 bar", env="sealed hydraulic, mobile equipment", price="n/p", wheel=True, basis="pub"),
 dict(n="ebm-papst ArgoDrive Heavy (500 kg)", T=None, Tc=None, w=180.0, m=None, P="n/p",
      env="indoor AGV floor", price="n/p", wheel=False, basis="pub"),
]
RATES = (30.0, 60.0, 90.0, 180.0)
EXTRA_SHA, EXTRA_HELAC = 4 * 2.0 + 4 * 3.0, 35.0   # ours: drivers + enclosures (SHA); power unit + accumulator (Helac)
ETA = 0.7                                          # ours: electrical/hydraulic to steering-shaft efficiency

def main():
    print("== wheel load (envelope) ==")
    print(f"  nominal (1500 + 450 kg)/4: {F_NOM:.0f} N; worst wheel with the cradles shifted 0.245 m across: {F_MAX:.0f} N")
    print(f"  6.50-10 10PR (BKT Power Trax HD, pub): OD {OD} m, section {SEC_W} m, SLR {SLR_RATED} m at {F_RATED/g:.0f} kg,"
          f" {P_MAX/1e5:.1f} bar -> datasheet vertical k {K_DATASHEET/1e3:.0f} kN/m (der)")
    a0, b0 = 0.0684, 0.0725
    print(f"  check: Prakash 2023 Table I (a {a0}, b {b0}, 200 kg, mu 0.7) gives 69.28 N m; uniform pressure here"
          f" {m_rect(200 * g, 0.7, a0, b0):.1f} N m")

    print("\n== R1: steering torque per wheel (kingpin through the contact centre) ==")
    print(f"{'load':>7s} {'patch model':34s} {'a m':>6s} {'b m':>6s} {'M/mu N m':>9s}")
    for F in (F_NOM, F_MAX):
        for lab, a, b, m in patches(F):
            print(f"{F:7.0f} {lab:34s} {a:6.3f} {b:6.3f} {m:9.1f}")
    rows = {}
    print(f"\n{'case':58s} {'low':>6s} {'centr':>6s} {'high':>6s}  basis")
    for F, fl in ((F_NOM, "4.78 kN"), (F_MAX, "5.27 kN")):
        fl_ = [static_floor(F, i)[0] for i in range(3)]
        so = [fl_[i] * SOIL[i] for i in range(3)]
        rows[F] = (fl_, so)
        print(f"{'standstill, floor, ' + fl:58s} {fl_[0]:6.0f} {fl_[1]:6.0f} {fl_[2]:6.0f}  der (patch x mu, pub share)")
        print(f"{'standstill, compacted soil, ' + fl:58s} {so[0]:6.0f} {so[1]:6.0f} {so[2]:6.0f}  der (x pub soil/floor 0.95-1.26)")
    a_c = patches(F_NOM)[1][1]
    print(f"  rolling (decay length 5a/6 = {5*a_c/6:.3f} m, a central; K_t 3,000-10,000 N m/rad ours): torque = min(standstill, K_t 5a/6 w/v)")
    print(f"{'rate deg/s':>10s} {'v m/s':>6s} {'dDelta/ds rad/m':>15s} {'floor N m (Kt 3k-10k)':>24s} {'soil N m (Kt 3k-10k)':>22s}")
    fl_c, so_c = rows[F_NOM][0][1], rows[F_NOM][1][1]
    for w in RATES:
        for v in (0.3, 0.5, 1.0):
            f = [rolling(fl_c, a_c, w, v, k) for k in K_TORS]; s = [rolling(so_c, a_c, w, v, k) for k in K_TORS]
            print(f"{w:10.0f} {v:6.1f} {math.radians(w)/v:15.2f} {f[0]:11.0f} - {f[1]:4.0f}{'':7s} {s[0]:9.0f} - {s[1]:4.0f}")
    T_DES = rows[F_MAX][0][2] * SOIL_DESIGN
    T_STRESS = rows[F_MAX][0][2] * SOIL_STRESS
    print(f"  design torque (worst wheel, high floor x soil {SOIL_DESIGN}): {T_DES:.0f} N m; stress (soil x {SOIL_STRESS}, ours): {T_STRESS:.0f} N m")
    print("  entry paths of runs 161/162 steer at v = w/k on their ramps: k = 0.68 rad/m at 30 deg/s (v 0.77), 3.14 rad/m at 180 deg/s (v 1.00)")
    for w, v in ((30.0, 0.77), (180.0, 1.0)):
        r = [rolling(T_DES, a_c, w, v, k) / T_DES for k in K_TORS]
        print(f"    {w:.0f} deg/s at {v} m/s: rolling torque / standstill = {r[0]:.2f} - {r[1]:.2f}")

    print("\n== R2: units ==")
    for u in UNITS:
        T = "n/p" if u["T"] is None else f"{u['T']:.0f}"
        w = "by pump flow" if u["w"] == float("inf") else f"{u['w']:.1f}"
        m = "n/p" if u["m"] is None else f"{u['m']:.1f}"
        print(f"  {u['n']:48s} T {T:>5s} N m (cont {u['Tc'] if u['Tc'] is None else round(u['Tc'])}), rate {w:>12s} deg/s, {m:>5s} kg,"
              f" {u['P']}; {u['env']}; {u['price']}; 6.50-10: {'yes' if u['wheel'] else 'no (own wheel)'}")

    print(f"\n== R3: rate x condition, design torque {T_DES:.0f} N m (stress {T_STRESS:.0f}) at the worst wheel ==")
    for w in RATES:
        for cond in ("standstill", "rolling"):
            # rolling torque at the entry's ramp speed (v = 1.0 m/s, or 0.77 at 30 deg/s), K_t high (conservative)
            v = 0.77 if w <= 30 else 1.0
            T = T_DES if cond == "standstill" else rolling(T_DES, a_c, w, v, K_TORS[1])
            ok = [u for u in UNITS if u["wheel"] and u["T"] is not None and u["T"] >= T and u["w"] >= w]
            okx = [u for u in UNITS if (not u["wheel"]) and u["T"] is not None and u["T"] >= T and u["w"] >= w]
            Pm = 4 * T * math.radians(w)
            names = "; ".join(u["n"].split(" (")[0].replace("Harmonic Drive ", "").replace("Parker Helac ", "Helac ")
                              for u in ok) or "none"
            print(f"  {w:5.0f} deg/s {cond:10s} T {T:5.0f} N m  P mech 4 wheels {Pm/1e3:5.2f} kW (supply {Pm/ETA/1e3:5.2f} kW)"
                  f"  reached by: {names}" + (f"  [own-wheel modules: {', '.join(u['n'].split(' (')[0] for u in okx)}]" if okx else ""))
    for w in RATES:
        Q = 4 * 192e-6 * w / 180.0
        p = 210e5 * T_DES / 620.0
        print(f"  Helac L10-5.5 x4 at {w:.0f} deg/s: flow {Q*6e4:5.1f} L/min at {p/1e5:5.0f} bar -> hydraulic {Q*p/1e3:5.2f} kW")
    print(f"  added mass: SHA40A x4 {4*13.0:.0f} kg + drivers/enclosures {EXTRA_SHA:.0f} (ours) = {4*13.0+EXTRA_SHA:.0f} kg;"
          f" Helac L10-5.5 x4 {4*14.1:.0f} kg + power unit {EXTRA_HELAC:.0f} (ours) = {4*14.1+EXTRA_HELAC:.0f} kg")
    E = 4 * T_DES * math.radians(35.0) * 4     # each wheel: 0 -> 35 -> -35 -> 0 = 4 x 35 deg
    print(f"  energy per entry (4 wheels, 140 deg of steer each at the design torque): {E/1e3:.1f} kJ")

    print("\n== R5: tip with the steering units added (run 161's model, entry162.py) ==")
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("e162", os.path.join(here, "entry162.py"))
    e = importlib.util.module_from_spec(spec); spec.loader.exec_module(e)
    base = list(e.TIP_MS)
    for add, z, lab in ((0.0, 0.0, "as 161 (steering inside the 1,500 kg)"), (72.0, 0.65, "+72 kg at 0.65 m (SHA40A set, on the axis)"),
                        (91.0, 0.45, "+91 kg at 0.45 m (Helac L10-5.5 set + power unit)")):
        e.TIP_MS = base + ([(add, 0.0, z, False)] if add else [])
        print(f"  {lab:48s} tip ratio at rest {e.tip_ratio(0):.3f}; at the entry's 0.304 m/s^2 {e.tip_ratio(0.304):.3f};"
              f" lateral accel for 1.33 {e.tip_alat_max():.3f} m/s^2")
    print(f"  wheel space: tyre top {OD:.3f} m vs body top 0.70 m -> {0.70-OD:.3f} m over the tyre inside the body;"
          f" between the tyres {TRACK - SEC_W:.3f} m free (track - section)")

if __name__ == "__main__":
    main()
