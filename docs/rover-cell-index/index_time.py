#!/usr/bin/env python3
"""How long the rover takes to index a laden bay and come still enough for the stations (task 309).

    python3 -I docs/rover-cell-index/index_time.py            # R1 table, R2 tolerance, R3 effect, R4
    python3 -I docs/rover-cell-index/index_time.py --params   # every parameter, value, basis
    python3 -I docs/rover-cell-index/index_time.py --check    # R5: brute-force RK4 against the modal answer
    python3 -I docs/rover-cell-index/index_time.py --sweep    # index time against each input, one at a time

Standard library only. Model (derived): the drive servoes the wheels, so the commanded profile
x_c(t) is the base; the rover chassis (m_r) rides on the tyres' fore-aft compliance (k_t) and the
bay (m_b) on the masts' along compliance (k_m): a 2-DOF base-excited chain fitted to the
library's modes (rover.md: along 3.05 Hz on tyres, 6.96 Hz with the rover held rigid). The tube
is axially rigid (EA 2.4e8 N), so every rail and module place moves along by the bay's motion.
Across: the 1.27 Hz across mode (roll on the tyres' vertical k and the masts) forced by the share
kappa of the along acceleration that a heading error puts across. The response to any profile
whose acceleration is piecewise constant (trapezoid, ZV/ZVD-shaped, S-curve as a fine staircase)
is computed exactly, segment by segment. "Still" = the sum of the modes' decaying envelopes
below the stations' tolerance at the bay; the index = drive start to still + one sensing (locate).
Basis words: pub (published), der (derived here or in a cited run), ours (assumed).
"""
import math
import sys

P = {}


def par(name, value, basis):
    assert basis.split()[0].rstrip(":,").split("/")[0] in ("pub", "der", "ours"), name
    P[name] = (value, basis)
    return value


# --- Geometry and the drive (library rover-speed.md, layouts.md, spec) ---------------------
par("stop_m", 2.288, "der: two module pitches of 1.144 (parts.md); line I's pitches_a_stop 2")
par("pitch_m", 1.144, "der: module 1.134 (pub) + 0.010 gap (ours)")
par("accel", 2.0, "der: run 099, a stop inside a 4 m safety-scanner field (rover-speed.md)")
par("speed", 3.0, "der: run 099, laden on the cell floor (rover-speed.md)")
par("sense_s", 0.30, "ours: one depth-camera locate (run 139's 0.3 s); pub range 0.15 s "
    "(Zivid 2+ R-series capture) to 0.87 s (Zivid's 3-acquisition example preset)")
# --- Masses (library rover.md, interfaces/rover_envelope.json) -------------------------------
par("m_rover", 1500.0, "ours (run 140, rover_envelope.json mass); the task's ~1,000 kg is run 099's "
    "design case, kept as a sweep")
par("m_bay9", 410.3, "der: parts.md, bay of 9")
par("m_bay8", 365.3, "der: rover_envelope.json, bay of 8")
# --- Along: modes and damping (library rover.md) ---------------------------------------------
par("f_along", (2.56, 3.05, 3.39), "der: run 160, along mode on pneumatic tyres at 300 kN/m "
    "over the published fore-aft/vertical ratios 0.5-1.5 (rover.md)")
par("f_along_hard", 3.82, "der: run 160, along mode at 500 kN/m (hard ground; the cell floor is "
    "concrete) - shown as a row, not used in the low/central/high")
par("f_mast_rigid", 6.96, "der: run 160, along with the rover held rigid = the bay on its masts")
par("zeta_along", (0.031, 0.05, 0.10), "pub: 0.031 loaded forklift mast (235; the least of the "
    "elements in the mode), 0.05 tyre on hard ground, 0.10 tyre central (128)")
par("zeta_mast", (0.005, 0.031, 0.05), "pub/ours: 0.005 bolted steel (EN 1991-1-4), 0.031 "
    "loaded forklift mast (pub, 235), 0.05 (ours) - rover.md's bracket")
# --- Across ------------------------------------------------------------------------------------
par("f_across", (1.23, 1.27, 1.31), "der: run 160, across mode over the tyre ratios (rover.md)")
par("zeta_across", (0.031, 0.05, 0.10), "pub: as zeta_along (the across mode is roll on the "
    "tyres' vertical k and the masts: tyre zeta 0.05 hard / 0.10 central, 128)")
par("kappa", (0.0175, 0.0087, 0.0), "ours: across share of the along acceleration = sin of a "
    "heading error between drive and body 1.0 / 0.5 / 0 deg (166's design error +-1.0 deg, pub)")
par("freq_scatter", 0.05, "ours: each case is the worst over its frequency +-5 % (load, tyre "
    "pressure) so that no row rests on a lucky phase of the stop")
# --- What the stations tolerate (library parts.md, layouts.md) -------------------------------
par("tol_along_m", 0.0005, "ours: a third of the rails' +-1.4 mm along by sensing (parts.md, "
    "pub/der: 2.8 mm band), leaving two thirds to the camera and the arm")
par("tol_across_m", 0.0003, "ours: a third of the rail tab's +-0.93 mm across in its hole "
    "(parts.md, der); modules' +-2.20 / +-3.65 mm are looser")
par("tol_track_along_m", 0.0014, "ours: stations that re-sense and correct up to touch (case "
    "c3): the whole +-1.4 mm along band, drift taken by the tapered tab/nose")
par("tol_track_across_m", 0.0009, "ours: c3 across, the tab's +-0.93 mm")
par("zeta_active", 0.30, "ours: the along mode damped by the wheel drive from an IMU on the "
    "mast head (drive-based active damping; the drive is the mode's own input)")
par("feet_s", (1.6, 1.1, 0.6), "der: run 160, feet 0.6-1.6 s to deploy (rover.md)")
# --- Line I (docs/rover-cell-line-i/README.md, committed plans d1eed85) -----------------------
par("index_today_s", 3.626, "der/ours: drive 2.139 (der) + index_settle_s 1.487 (ours, run 139)")
par("settle_today_s", 1.487, "ours: run 139's 3.0 s one-pitch guess less its drive")
par("steady_stop_s", 23.90, "der: line I's steady stop (bay 2 at 9, stop 4; README)")
par("indexes_a_bay", 5, "der: line I's six stages at 9 and at 8 = five indexes a bay")
par("smod_line_i", 14.853, "der: line I's mix, s a module (v50)")
par("replanned", ((2.139, 14.830), (3.289, 14.845), (3.626, 14.853), (5.419, 15.116),
                  (6.539, 15.397)), "der: line I (d1eed85) re-planned at 9 and 8 with "
    "index_settle_s 0 / 1.15 / 1.487 / 3.28 / 4.4 (planned_effect.py; 1.487 reproduces the "
    "committed plans to the microsecond): (index s, mix s a module)")

LMH = ("low", "central", "high")  # low = slow end of each range, high = fast end


def v(name, i=None):
    x = P[name][0]
    return x[i] if i is not None else x


# ---------------------------------------------------------------------------------------------
# Profiles: acceleration as steps [(t, dA)], so a(t) = sum dA for t_k <= t.
def drive_time(d, vmax, a):
    if d >= vmax * vmax / a:
        return d / vmax + vmax / a
    return 2.0 * math.sqrt(d / a)


def trapezoid(d, vmax, a):
    if d >= vmax * vmax / a:
        t1 = vmax / a
        t2 = d / vmax
        return [(0.0, a), (t1, -a), (t2, -a), (t2 + t1, a)]
    t = math.sqrt(d / a)
    return [(0.0, a), (t, -2 * a), (2 * t, a)]


def shaper_zv(f, z):
    K = math.exp(-z * math.pi / math.sqrt(1 - z * z))
    Td = 1.0 / (f * math.sqrt(1 - z * z))
    return [(1 / (1 + K), 0.0), (K / (1 + K), Td / 2)]


def shaper_zvd(f, z):
    K = math.exp(-z * math.pi / math.sqrt(1 - z * z))
    Td = 1.0 / (f * math.sqrt(1 - z * z))
    s = 1 + 2 * K + K * K
    return [(1 / s, 0.0), (2 * K / s, Td / 2), (K * K / s, Td)]


def shaper_box(T, n=24):
    """Moving average over T: an S-curve with jerk time T (staircase of n steps)."""
    return [(1.0 / n, T * (k + 0.5) / n) for k in range(n)]


def convolve(steps, shaper):
    out = [(t + tau, dA * w) for (t, dA) in steps for (w, tau) in shaper]
    return sorted(out)


def compose(*shapers):
    s = [(1.0, 0.0)]
    for sh in shapers:
        s = [(w1 * w2, t1 + t2) for (w1, t1) in s for (w2, t2) in sh]
    return s


def segments(steps):
    """Piecewise-constant a(t): [(t_start, t_end, a)], last segment ends at the drive's end."""
    pts = {}
    for t, dA in steps:
        pts[round(t, 12)] = pts.get(round(t, 12), 0.0) + dA
    ts = sorted(pts)
    segs, a = [], 0.0
    for i, t in enumerate(ts):
        a += pts[t]
        if i + 1 < len(ts):
            segs.append((t, ts[i + 1], a))
    return segs, ts[-1]


# ---------------------------------------------------------------------------------------------
# Exact SDOF response q'' + 2 z w q' + w^2 q = g * a(t) over piecewise-constant a(t).
def propagate(q, qd, w, z, u, h):
    s = z * w
    wd = w * math.sqrt(1 - z * z)
    p = u / (w * w)
    z0 = q - p
    e, c, sn = math.exp(-s * h), math.cos(wd * h), math.sin(wd * h)
    qn = p + e * (z0 * c + (qd + s * z0) / wd * sn)
    qdn = e * (qd * c - (s * qd + w * w * z0) / wd * sn)
    return qn, qdn


def envelope(q, qd, w, z):
    s = z * w
    wd = w * math.sqrt(1 - z * z)
    return math.sqrt(q * q + ((qd + s * q) / wd) ** 2)


def modes_2dof(m_r, m_b, k_t, k_m):
    """Mass-normalised modes of chassis (0) on tyres and bay (1) on masts."""
    a, b, c = m_r * m_b, -((k_t + k_m) * m_b + k_m * m_r), k_t * k_m
    out = []
    for lam in sorted(((-b - math.sqrt(b * b - 4 * a * c)) / (2 * a),
                       (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a))):
        # (k_t + k_m - lam m_r) x0 = k_m x1
        x0, x1 = k_m, (k_t + k_m - lam * m_r)
        n = math.sqrt(m_r * x0 * x0 + m_b * x1 * x1)
        phi = (x0 / n, x1 / n)
        gamma = phi[0] * m_r + phi[1] * m_b  # phi^T M r
        out.append((math.sqrt(lam), phi, gamma))
    return out


def fit_k_t(f1, m_r, m_b, k_m):
    lo, hi = 1e3, 1e9
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        if modes_2dof(m_r, m_b, mid, k_m)[0][0] / (2 * math.pi) < f1:
            lo = mid
        else:
            hi = mid
    return mid


def system(case_i, bay, f1=None, m_r=None, zeta1=None, active=False):
    """The along modes (w, zeta, phi_bay, gamma) and the across mode for one case."""
    m_r = m_r if m_r is not None else v("m_rover")
    m_b9 = v("m_bay9")
    m_b = v("m_bay9") if bay == 9 else v("m_bay8")
    k_m = m_b9 * (2 * math.pi * v("f_mast_rigid")) ** 2
    f1 = f1 if f1 is not None else v("f_along", case_i)
    k_t = fit_k_t(f1, m_r, m_b9, k_m)  # fitted on the bay of 9 (rover.md's modes)
    md = modes_2dof(m_r, m_b, k_t, k_m)
    z1 = zeta1 if zeta1 is not None else v("zeta_along", case_i)
    if active:
        z1 = v("zeta_active")
    along = [(md[0][0], z1, md[0][1][1], md[0][2]),
             (md[1][0], v("zeta_mast", case_i), md[1][1][1], md[1][2])]
    across = (2 * math.pi * v("f_across", case_i), v("zeta_across", case_i), 1.0,
              v("kappa", case_i))
    return along, across


def residual(steps, modes, gain=1.0):
    """Run the profile; return (t_end, [(w, z, E0)]) with E0 the envelope at the bay at t_end."""
    segs, t_end = segments(steps)
    out = []
    for (w, z, phi_b, gamma) in modes:
        q = qd = 0.0
        for (t0, t1, a) in segs:
            q, qd = propagate(q, qd, w, z, -gamma * gain * a, t1 - t0)
        out.append((w, z, abs(phi_b) * envelope(q, qd, w, z)))
    return t_end, out


def time_below(res, tol):
    """Seconds after t_end until the sum of decaying envelopes is below tol."""
    f = lambda t: sum(E * math.exp(-z * w * t) for (w, z, E) in res)
    if f(0.0) <= tol:
        return 0.0
    lo, hi = 0.0, 1.0
    while f(hi) > tol:
        hi *= 2
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if f(mid) > tol else (lo, mid)
    return hi


def index_case(method, bay, d, case_i, f_scale=1.0, tol=None, f1=None, m_r=None, zeta1=None):
    """Index time (s) of one method: drive start to still + one locate. Returns a dict."""
    a, vmax = v("accel"), v("speed")
    tol_al, tol_ac = (v("tol_along_m"), v("tol_across_m")) if tol is None else tol
    f1c = v("f_along", 1)
    z1c = v("zeta_along", 1)
    prof = trapezoid(d, vmax, a)
    active = False
    feet = 0.0
    if method == "a_trapezoid":
        sh = [(1.0, 0.0)]
    elif method == "b_scurve":
        sh = shaper_box(1.0 / f1c)
    elif method == "b_zv":
        sh = shaper_zv(f1c, z1c)
    elif method == "b_zvd":
        sh = shaper_zvd(f1c, z1c)
    elif method == "b_zvd_x":  # ZVD along x ZV across x S-curve over the mast mode
        sh = compose(shaper_zvd(f1c, z1c), shaper_zv(v("f_across", 1), v("zeta_across", 1)),
                     shaper_box(1.0 / 7.4, 8))
    elif method == "c_active":
        sh = [(1.0, 0.0)]
        active = True
    elif method == "c_active_zv":
        sh = compose(shaper_zv(v("f_across", 1), v("zeta_across", 1)), shaper_box(1.0 / 7.4, 8))
        active = True
    elif method == "c_feet":
        sh = [(1.0, 0.0)]
        feet = v("feet_s", case_i)
    elif method == "c_track":
        sh = compose(shaper_zvd(f1c, z1c), shaper_box(1.0 / 7.4, 8))
        tol_al, tol_ac = v("tol_track_along_m"), v("tol_track_across_m")
    else:
        raise ValueError(method)
    steps = convolve(prof, sh)
    along, across = system(case_i, bay, f1=f1, m_r=m_r, zeta1=zeta1, active=active)
    along = [(w * f_scale, z, p, g) for (w, z, p, g) in along]
    w_ac, z_ac, p_ac, kap = across
    t_end, res_al = residual(steps, along)
    _, res_ac = residual(steps, [(w_ac * f_scale, z_ac, p_ac, kap)])
    if feet:
        # Feet down `feet` s after the stop; then the rover is held: the bay rings on its masts
        # alone (mode 2 at the rigid-rover frequency) with what the tyre mode handed it.
        res_free = [(w, z, E * math.exp(-z * w * feet)) for (w, z, E) in res_al]
        e_at = sum(E for (_, _, E) in res_free)
        res_al = [(2 * math.pi * v("f_mast_rigid") * f_scale, v("zeta_mast", case_i), e_at)]
        w2 = 2 * math.pi * 2.09 * f_scale  # across, rover held rigid (rover.md, der)
        e_ac = sum(E * math.exp(-z * w * feet) for (w, z, E) in res_ac)
        res_ac = [(w2, z_ac, e_ac)]
    s_al = time_below(res_al, tol_al) + feet
    s_ac = time_below(res_ac, tol_ac) + feet
    if feet:  # feet only help after they are down
        s_al = max(s_al, feet)
        s_ac = max(s_ac, feet)
    settle = max(s_al, s_ac)
    return {"drive": t_end, "A_al": sum(E for (_, _, E) in residual(steps, along)[1]),
            "A_ac": sum(E for (_, _, E) in res_ac) if not feet else res_ac[0][2],
            "s_al": s_al, "s_ac": s_ac, "settle": settle,
            "index": t_end + settle + v("sense_s"), "binds": "along" if s_al >= s_ac else "across"}


def worst(method, bay, d, case_i, **kw):
    """The case at the worst of its frequency +-freq_scatter (11 points)."""
    sc = v("freq_scatter")
    rows = [index_case(method, bay, d, case_i, f_scale=1 - sc + 2 * sc * k / 10, **kw)
            for k in range(11)]
    return max(rows, key=lambda r: r["index"])


METHODS = [
    ("a_trapezoid", "(a) today's triangle/trapezoid at 2 m/s2, free decay", "der (ours: ranges)"),
    ("b_scurve", "(b) S-curve, jerk time 1/f_along = 0.328 s", "der"),
    ("b_zv", "(b) ZV shaper on the along mode (3.05 Hz, zeta 0.05)", "der"),
    ("b_zvd", "(b) ZVD shaper on the along mode", "der"),
    ("b_zvd_x", "(b) ZVD along x ZV across x S-curve 0.135 s (mast mode)", "der"),
    ("c_active", "(c) drive damps the along mode (zeta 0.30), triangle", "der + ours (zeta)"),
    ("c_active_zv", "(c) active along + ZV across + S-curve 0.135 s", "der + ours (zeta)"),
    ("c_feet", "(c) feet down after the stop (0.6-1.6 s), then free decay", "der (160) + ours"),
    ("c_track", "(c) shaped (ZVD+S) + stations re-sense to touch (tol +-1.4/0.9 mm)", "der + ours (tol)"),
]


def r1_table():
    rows = []
    for bay in (9, 8):
        for d in (v("stop_m"), v("pitch_m")):
            for (m, label, basis) in METHODS:
                r = [worst(m, bay, d, i) for i in (0, 1, 2)]
                rows.append((bay, d, m, label, basis, r))
    return rows


def print_r1(rows):
    print("## R1: index time by case (s, drive start to still + one locate %.2f s)\n" % v("sense_s"))
    print("low = slow end of every range (f_along 2.56 Hz, zeta 0.031, mast zeta 0.005, kappa 1 deg);")
    print("central = 3.05 Hz, 0.05, 0.031, 0.5 deg; high = 3.39 Hz, 0.10, 0.05, 0 deg; each the worst")
    print("over its frequency +-5 %%. 'still' = along <= %.1f mm and across <= %.1f mm at the bay.\n"
          % (v("tol_along_m") * 1e3, v("tol_across_m") * 1e3))
    print("| bay | m | case | drive s | residual at stop along / across mm (central) "
          "| index low | central | high | binds (central) | basis |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for (bay, d, m, label, basis, r) in rows:
        c = r[1]
        print("| %d | %.3f | %s | %.3f | %.1f / %.2f | %.2f | **%.2f** | %.2f | %s | %s |" % (
            bay, d, label, c["drive"], c["A_al"] * 1e3, c["A_ac"] * 1e3,
            r[0]["index"], c["index"], r[2]["index"], c["binds"], basis))
    print()


def planned(index):
    pts = v("replanned")
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if index <= x1 or (x1, y1) == pts[-1]:
            if index < pts[0][0]:
                (x0, y0), (x1, y1) = pts[0], pts[1]
            return y0 + (y1 - y0) * (index - x0) / (x1 - x0)


def r3(rows):
    print("## R3: effect on line I (steady stop %.2f s, index %.2f s, %d indexes a bay at 9 and at 8)\n"
          % (v("steady_stop_s"), v("index_today_s"), v("indexes_a_bay")))
    print("Arithmetic if every index were paid in full (the task's premise): d(s a module) =")
    print("d(index) x 5 x 2 bays / 17 modules = 0.588 x d(index) on the mix (the task's 5.4/9 = 0.60).")
    print("Planned: line I re-planned with each index (the column 'planned').\n")
    print("| case (2.288 m, central, bay of 9) | index s | d index s | steady stop s, paid in full "
          "| d s a module, paid in full | d s a module, planned | index_settle_s it implies |")
    print("|---|---|---|---|---|---|---|")
    k = 2 * v("indexes_a_bay") / 17.0
    for (bay, d, m, label, basis, r) in rows:
        if bay != 9 or abs(d - v("stop_m")) > 1e-9:
            continue
        c = r[1]
        di = c["index"] - v("index_today_s")
        print("| %s | %.2f (%.2f-%.2f) | %+.2f | %.2f | %+.2f | %+.3f (%+.3f to %+.3f) | %.2f |" % (
            label, c["index"], r[2]["index"], r[0]["index"], di, v("steady_stop_s") + di, k * di,
            planned(c["index"]) - planned(v("index_today_s")),
            planned(r[2]["index"]) - planned(v("index_today_s")),
            planned(r[0]["index"]) - planned(v("index_today_s")),
            c["index"] - drive_time(v("stop_m"), v("speed"), v("accel"))))
    print("\nplanned = line I's mix re-planned at five index values, interpolated linearly "
          "(extrapolated past 6.54 s on the last slope, 0.25 s a module per s of index).")
    print("Re-plans: " + ", ".join("index %.3f s -> %.3f s a module" % p for p in v("replanned")))
    print("The steady stop (index start to the next index start) stays 23.91 s at every value: "
          "arms take during the index (takes_early) and first reach the bay 5.0 s after today's "
          "index ends, so the stop absorbs the index; the mix moves only through the first and "
          "last stops of a bay and the 8s' bay changes.")
    print()


def r4():
    print("## R4: sensitivity of the central index (bay of 9, 2.288 m) to one input at a time\n")
    print("| input | low end | high end | index s at low / high, (a) | (b) ZVD x |")
    print("|---|---|---|---|---|")
    d = v("stop_m")
    base_a = worst("a_trapezoid", 9, d, 1)["index"]
    base_b = worst("b_zvd_x", 9, d, 1)["index"]
    print("| (central) | | | %.2f | %.2f |" % (base_a, base_b))
    tests = [
        ("zeta_along", 0.031, 0.10, dict(zeta1=0.031), dict(zeta1=0.10)),
        ("f_along Hz", 2.56, 3.39, dict(f1=2.56), dict(f1=3.39)),
        ("f_along hard floor", 3.82, 3.82, dict(f1=3.82), dict(f1=3.82)),
        ("m_rover kg", 1000, 1500, dict(m_r=1000.0), dict(m_r=1500.0)),
        ("tol along/across mm", "0.25/0.15", "1.0/0.6", dict(tol=(0.00025, 0.00015)),
         dict(tol=(0.001, 0.0006))),
    ]
    for (name, lo, hi, klo, khi) in tests:
        a_lo = worst("a_trapezoid", 9, d, 1, **klo)["index"]
        a_hi = worst("a_trapezoid", 9, d, 1, **khi)["index"]
        b_lo = worst("b_zvd_x", 9, d, 1, **klo)["index"]
        b_hi = worst("b_zvd_x", 9, d, 1, **khi)["index"]
        print("| %s | %s | %s | %.2f / %.2f | %.2f / %.2f |" % (name, lo, hi, a_lo, a_hi, b_lo, b_hi))
    # parameters that live in P by case: swap one at a time via a temporary override
    for (name, lo, hi) in (("zeta_mast", 0.005, 0.05), ("kappa", 0.0175, 0.0),
                           ("zeta_across", 0.031, 0.10)):
        saved = P[name]
        outs = []
        for val in (lo, hi):
            P[name] = ((val, val, val), saved[1])
            outs.append((worst("a_trapezoid", 9, d, 1)["index"], worst("b_zvd_x", 9, d, 1)["index"]))
        P[name] = saved
        print("| %s | %s | %s | %.2f / %.2f | %.2f / %.2f |" % (
            name, lo, hi, outs[0][0], outs[1][0], outs[0][1], outs[1][1]))
    print()


def check_rk4():
    """R5: integrate the physical 2-DOF + across SDOF by RK4 (no modes) for case (a), central."""
    bay, d = 9, v("stop_m")
    m_r, m_b = v("m_rover"), v("m_bay9")
    k_m = m_b * (2 * math.pi * v("f_mast_rigid")) ** 2
    k_t = fit_k_t(v("f_along", 1), m_r, m_b, k_m)
    md = modes_2dof(m_r, m_b, k_t, k_m)
    # Rayleigh-free: build C from modal damping, C = M Phi diag(2 z w) Phi^T M
    z = (v("zeta_along", 1), v("zeta_mast", 1))
    M = ((m_r, 0.0), (0.0, m_b))
    C = [[0.0, 0.0], [0.0, 0.0]]
    for (w, phi, _), zi in zip(md, z):
        Mp = (m_r * phi[0], m_b * phi[1])
        for i in range(2):
            for j in range(2):
                C[i][j] += 2 * zi * w * Mp[i] * Mp[j]
    K = ((k_t + k_m, -k_m), (-k_m, k_m))
    segs, t_end = segments(trapezoid(d, v("speed"), v("accel")))

    def acc(t):
        for (t0, t1, a) in segs:
            if t0 <= t < t1:
                return a
        return 0.0

    def f(t, s):
        y0, y1, v0, v1 = s
        a = acc(t)
        F0 = -m_r * a - (C[0][0] * v0 + C[0][1] * v1) - (K[0][0] * y0 + K[0][1] * y1)
        F1 = -m_b * a - (C[1][0] * v0 + C[1][1] * v1) - (K[1][0] * y0 + K[1][1] * y1)
        return (v0, v1, F0 / m_r, F1 / m_b)

    h, t, s = 1e-5, 0.0, (0.0, 0.0, 0.0, 0.0)
    last_out, peak_after = 0.0, 0.0
    tol = v("tol_along_m")
    while t < t_end + 12.0:
        k1 = f(t, s)
        k2 = f(t + h / 2, tuple(s[i] + h / 2 * k1[i] for i in range(4)))
        k3 = f(t + h / 2, tuple(s[i] + h / 2 * k2[i] for i in range(4)))
        k4 = f(t + h, tuple(s[i] + h * k3[i] for i in range(4)))
        s = tuple(s[i] + h / 6 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]) for i in range(4))
        t += h
        if t >= t_end:
            if abs(s[1]) > tol:
                last_out = t
            peak_after = max(peak_after, abs(s[1]))
    m = index_case("a_trapezoid", bay, d, 1)
    _, res = residual(trapezoid(d, v("speed"), v("accel")),
                      [(w, zi, phi[1], g) for (w, phi, g), zi in zip(md, z)])
    print("## R5: time-domain check, case (a), bay of 9, 2.288 m, central (along only)\n")
    print("| | peak along after the stop, mm | last time x_bay beyond +-%.1f mm, s after the stop |"
          % (tol * 1e3))
    print("|---|---|---|")
    print("| RK4 on the physical 2-DOF (h = 10 us) | %.2f | %.2f |" % (peak_after * 1e3,
                                                                       max(0.0, last_out - t_end)))
    print("| modal envelope (this model, exact segments) | %.2f (envelope) | %.2f (envelope) |" % (
        sum(E for (_, _, E) in res) * 1e3, time_below(res, tol)))
    print("\nModes at the central case: %s" % ", ".join(
        "%.2f Hz (bay share %.2f)" % (w / 2 / math.pi, phi[1] * g) for (w, phi, g) in md))
    print("(The envelope bounds the motion: its time is the later of the two by up to a half period.)")
    print("Case (a) through this check's single-frequency path: index %.2f s (row above: the worst "
          "of +-5 %%)." % m["index"])


def main(argv):
    if "--params" in argv:
        for k, (val, b) in P.items():
            print("%-20s %-28s %s" % (k, val, b))
        return 0
    if "--check" in argv:
        check_rk4()
        return 0
    rows = r1_table()
    print_r1(rows)
    print("## R2: 'still enough'\n")
    print("Along <= %.1f mm and across <= %.1f mm at the rail and module places (one third of the "
          "rails' +-1.4 mm along by sensing and the tab's +-0.93 mm across, parts.md; the rest is "
          "left to the camera and the arm). The tube is axially rigid, so along every place moves "
          "with the bay; across the end places see the across mode. An arm may first touch the "
          "bay when the motion is below that and one locate (%.2f s) has been taken.\n"
          % (v("tol_along_m") * 1e3, v("tol_across_m") * 1e3, v("sense_s")))
    r3(rows)
    if "--sweep" in argv:
        r4()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
