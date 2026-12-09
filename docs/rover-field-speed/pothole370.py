"""Task 370: what lets the laden rover keep 2.0 m/s over the potholes of real aisles.

python3 -I docs/rover-field-speed/pothole370.py           # prints every table (~1 h on 8 cores without a cache)
python3 -I docs/rover-field-speed/pothole370.py --check   # exit 0 only if README370.md holds every table it prints

Run from the repository's root in a clone that has task 365's commit (branch org/365-aisle-roughness, 7e751fd)
and run 352's (branch org/352-find-whether-the-laden, bae361f). Task 365's script (rough365.py) is taken from
git at 7e751fd and loads 352's model from git at bae361f itself; both run unchanged. Added here:
(1) an asymmetric strut damper (rebound and compression coefficients differ) on each of the four corners: the
    vertical (heave, pitch) and roll systems of 352/365 are integrated together by 365's Newmark scheme and each
    corner's damper force beyond the linear one is fed back to both as a force (explicit, one step lagged);
    with equal coefficients it is 365's model exactly (checked below);
(2) candidates (a) soil-inflation tyre, (b) rebound-soft damping, (c) softer spring / longer stroke, (d) their
    combinations, on 365's design profile and limits; (3) the sensed slow-down's mean speed over 1 km.
Basis marks as in the envelope: pub (source in README370.md), der (derived here or by the run named), ours.
"""
import importlib.util
import math
import os
import subprocess
import sys
import tempfile
from multiprocessing import Pool

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

ROOT = os.getcwd()
HERE = os.path.join(ROOT, "docs", "rover-field-speed")
C365 = "7e751fd"


def _load365():
    d = tempfile.mkdtemp(prefix="pothole370_")
    tar = subprocess.run(["git", "archive", C365, "docs/rover-field-speed/rough365.py"], cwd=ROOT, check=True,
                         capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", d], input=tar, check=True)
    spec = importlib.util.spec_from_file_location("rough365", os.path.join(d, "docs", "rover-field-speed", "rough365.py"))
    m = importlib.util.module_from_spec(spec)
    sys.modules["rough365"] = m                       # multiprocessing pickles by module name
    spec.loader.exec_module(m)
    return m


R = _load365()
S = R.S                     # 352's model as 365 set it up (2,418.3 kg, unsprung 67.8 kg a corner, tyres 150-1,000)
G = 9.81
DT = R.DT
NEWMARK365 = R.newmark

# ---------------------------------------------------------------- inputs
V2 = 2.0
STEP_V = R.STEP_V                       # 0.25 ... 2.0 m/s (352's speeds): the pothole at each
SEEDS = R.SEEDS                         # 365: 6 x 100 m of class D upper, worst reported; run at 2.0 m/s
DESIGN = (2.0, 0.3)                     # der (352, envelope): design point
LEAST = (2.5, 0.4)                      # der (352, envelope): least point
K_RATED = (300, 600, 1000)              # kN/m: 352's 300 (pub 128) and the makers' 600-1,000 at rated inflation (der, 365)
K_SOIL = (150,)                         # kN/m: soil inflation, deflection 0.28 of section height (decided, 367; pub 128)
RATIOS = (0.5, 1 / 3)                   # rebound / compression coefficient: the inverse of the 2:1-3:1 (rebound-stiff)
                                        # textbook range (pub, see README370.md); mean coefficient kept (ours)
SOFT = [(1.0, 0.2), (1.0, 0.3), (1.25, 0.2), (1.25, 0.3), (1.5, 0.2), (1.5, 0.3)]   # (c): 365's grid, ours
STROKE_HALF = R.STROKE_HALF             # 0.100 m (ours, 352): 200 mm stroke
STROKE_LONG = 0.150                     # ours: a 300 mm stroke, (c)'s longer strut
ACC_L = 0.75                            # l, HYDAC SBO210-0.75 (pub, 352's bill)
SECTION_H = (0.592 - 10 * 0.0254) / 2   # der from pub CAMSO: 6.50-10 OD 592 mm on a 10 in rim: 169 mm section height
RIM_HIT = 0.75                          # ours: rim contact taken at a deflection of 0.75 of the section height
MASS_CHECK = 0.4                        # ours: (b) a check valve and second orifice in each corner's valve block, 0.1 kg x 4
MASS_STROKE = 4 * 3.0                   # ours: (c) 300 mm stroke: cylinder 6 -> 9 kg a corner (352's 6.0 kg, ours, by length)
WORKERS = int(os.environ.get("POTHOLE370_WORKERS", "8"))


# ---------------------------------------------------------------- the asymmetric damper: both systems together
def coupled(Sv, Sr, u, ud, ur, urd, c_s, ratio):
    """365's newmark() for the vertical (Sv) and roll (Sr) systems in one loop, with each corner's damper
    force (c_reb when the strut extends, c_comp when it compresses; their mean = c_s) less the linear c_s
    term applied to both systems as an external force, lagged one step (dt 1 ms). Returns 365's outputs."""
    c_reb, c_comp = 2 * c_s * ratio / (1 + ratio), 2 * c_s / (1 + ratio)
    half = S.TRACK / 2
    out = []
    pre = []
    for Sys, uu, uud in ((Sv, u, ud), (Sr, ur, urd)):
        M, K, C, B = Sys["M"], Sys["K"], Sys["C"], Sys["B"]
        Keff = K + 2 / DT * C + 4 / DT**2 * M
        Ki = np.linalg.inv(Keff)
        A1 = Ki @ (4 / DT**2 * M + 2 / DT * C); A2 = Ki @ (4 / DT * M + C); A3 = Ki @ M
        FW = (Ki @ B @ np.vstack([uu, uud])).T
        Gs = np.array([Sys["body"][j] - Sys["contact"][j] for j in range(2)])      # strut extension = Gs @ q
        pre.append((A1, A2, A3, FW, Gs, Ki @ Gs.T))
    nt = u.shape[1]
    nv, nr = Sv["M"].shape[0], Sr["M"].shape[0]
    Q = [np.empty((nt, nv)), np.empty((nt, nr))]; Qd = [np.empty((nt, nv)), np.empty((nt, nr))]
    A = [np.empty((nt, nv)), np.empty((nt, nr))]
    q = [np.zeros(nv), np.zeros(nr)]; qd = [np.zeros(nv), np.zeros(nr)]; qdd = [np.zeros(nv), np.zeros(nr)]
    for s in range(2):
        Q[s][0] = 0; Qd[s][0] = 0; A[s][0] = 0
    c1, c2 = 2 / DT, 4 / DT**2
    Gv, Gr = pre[0][4], pre[1][4]
    KGv, KGr = pre[0][5], pre[1][5]
    for i in range(1, nt):
        sv = Gv @ qd[0]; sr = Gr @ qd[1] * half                      # axle heave rate, roll rate x half track
        sl, srr = sv + sr, sv - sr                                    # left (+), right (-) corners, + extension
        dl = ((c_reb if sl[0] > 0 else c_comp) - c_s) * sl[0], ((c_reb if sl[1] > 0 else c_comp) - c_s) * sl[1]
        dr = ((c_reb if srr[0] > 0 else c_comp) - c_s) * srr[0], ((c_reb if srr[1] > 0 else c_comp) - c_s) * srr[1]
        fv = -np.array([dl[0] + dr[0], dl[1] + dr[1]])
        fr = -np.array([dl[0] - dr[0], dl[1] - dr[1]]) * half
        for s, f, KG in ((0, fv, KGv), (1, fr, KGr)):
            A1, A2, A3, FW = pre[s][:4]
            qn = FW[i] + KG @ f + A1 @ q[s] + A2 @ qd[s] + A3 @ qdd[s]
            qdn = c1 * (qn - q[s]) - qd[s]
            qdd[s] = c2 * (qn - q[s]) - 4 / DT * qd[s] - qdd[s]
            q[s], qd[s] = qn, qdn
            Q[s][i] = qn; Qd[s][i] = qdn; A[s][i] = qdd[s]
    res = {}
    for s, (Sys, uu, uud) in enumerate(((Sv, u, ud), (Sr, ur, urd))):
        tyre = np.array([Sys["k_tax"] * (uu[j] - Q[s] @ Sys["contact"][j]) + Sys["c_tax"] * (uud[j] - Qd[s] @ Sys["contact"][j])
                         for j in range(2)])
        defl = np.array([Q[s] @ Sys["body"][j] - Q[s] @ Sys["contact"][j] for j in range(2)])
        res[Sys["kind"]] = (Q[s], Qd[s], A[s], tyre, defl)
    return res


def respond(rv_args, n, x, zl, zr, v, ratio):
    """365's respond() (every limit's figure), with the asymmetric damper when ratio != 1, and the signed
    corner travel (extension, compression) and the tyre's largest deflection added."""
    Sv = S.system((rv_args, n, "v")); Sr = S.system((rv_args, n, "r"))
    seen = {}
    if ratio == 1:
        def nm(Sys, u, ud):
            r = NEWMARK365(Sys, u, ud)
            seen[Sys["kind"]] = r[4]
            return r
    else:
        t = np.arange(0, (x[-1] - x[0] - 0.5) / v, DT)                 # as 365's respond()
        xs = [x[0] + 0.2 + v * t, x[0] + 0.2 - S.WB + v * t]
        zv = (zl + zr) / 2; zrr = (zl - zr) / S.TRACK
        u = np.array([np.interp(p, x, zv) for p in xs]); ur = np.array([np.interp(p, x, zrr) for p in xs])
        ud, urd = np.gradient(u, DT, axis=1), np.gradient(ur, DT, axis=1)
        rv = S.Rover(rv_args[0], rv_args[1], dict(rv_args[2]))
        cres = coupled(Sv, Sr, u, ud, ur, urd, rv.c_s, ratio)

        def nm(Sys, u_, ud_):
            r = cres[Sys["kind"]]
            seen[Sys["kind"]] = r[4]
            return r
    R.newmark = nm
    try:
        out = R.respond(rv_args, n, x, zl, zr, v)
    finally:
        R.newmark = NEWMARK365
    corners = [seen["v"][j] + sg * seen["r"][j] * S.TRACK / 2 for j in range(2) for sg in (1, -1)]
    out["ext"] = float(max(c.max() for c in corners))
    out["comp"] = float(-min(c.min() for c in corners))
    out["tyre_defl"] = out["wmax"] / rv_args[1]
    return out


# ---------------------------------------------------------------- jobs
def job(a):
    f, z, ratio, k, n, kind, seed, v, env = a
    x, zl, zr = R.paths(kind, seed, k, env)
    return a, respond((R.M_ROVER, k * 1e3, S.susp_args(f, z)), n, x, zl, zr, v, ratio)


DPOT = R.DESIGN_POT                     # ("pot", 0.100, False): 100 mm x 0.6 m under one track (365)


def config_jobs(f, z, ratio, k, n, env):
    j = [(f, z, ratio, k, n, R.D, s, V2, env) for s in range(SEEDS)]
    j += [(f, z, ratio, k, n, DPOT, 0, v, env) for v in STEP_V]
    return j


# candidates: (id, group, label, [(f, z)], ratio, tyres, mass kg, stroke half)
def candidates():
    c = [("0", "today", "suspension as is (365)", [DESIGN, LEAST], 1, K_RATED, 0.0, STROKE_HALF),
         ("a", "a", "tyre at soil inflation everywhere", [DESIGN, LEAST], 1, K_SOIL, 0.0, STROKE_HALF)]
    for r in RATIOS:
        c.append((f"b{r:.2f}", "b", f"rebound-soft damping, rebound/compression {fr(r)}", [DESIGN, LEAST], r, K_RATED,
                  MASS_CHECK, STROKE_HALF))
    c.append(("c", "c", "softer spring in the 0.75 l accumulator (300 mm stroke where 200 is short)", SOFT, 1, K_RATED,
              0.0, STROKE_HALF))
    for r in RATIOS:
        c.append((f"ab{r:.2f}", "d", f"(a)+(b): soil tyre, rebound/compression {fr(r)}", [DESIGN, LEAST], r, K_SOIL,
                  MASS_CHECK, STROKE_HALF))
    c.append(("ac", "d", "(a)+(c): soil tyre, softer spring", SOFT, 1, K_SOIL, 0.0, STROKE_HALF))
    r = RATIOS[-1]
    c.append((f"bc{r:.2f}", "d", f"(b)+(c): rebound/compression {fr(r)}, softer spring", SOFT, r, K_RATED, MASS_CHECK,
              STROKE_HALF))
    c.append((f"abc{r:.2f}", "d", f"(a)+(b)+(c): soil tyre, rebound/compression {fr(r)}, softer spring", SOFT, r, K_SOIL,
              MASS_CHECK, STROKE_HALF))
    return c


def fr(r):
    return "1:1" if r == 1 else f"1:{1 / r:.0f}"


def all_jobs():
    j = []
    for _, _, _, pts, ratio, ks, _, _ in candidates():
        for f, z in pts:
            for k in ks:
                for n in (9, 8):
                    for env in (False, True):
                        j += config_jobs(f, z, ratio, k, n, env)
    # checks of the added solver: ratio 1 through the coupled loop, and dt halved for an asymmetric case
    return sorted(set(j), key=lambda a: (a[5] != R.D, a[7]))          # long runs first


def compute(have=None, save=None):
    """Runs what the cache lacks; saves the cache every 200 runs (save: a function of the results)."""
    res = dict(have or {})
    todo = [j for j in all_jobs() if j not in res]
    if todo:
        with Pool(min(WORKERS, os.cpu_count() or 1)) as p:
            for i, (a, r) in enumerate(p.imap_unordered(job, todo, chunksize=1), 1):
                res[a] = r
                if i % 200 == 0 or i == len(todo):
                    print(f"pothole370: {i} / {len(todo)} runs", file=sys.stderr, flush=True)
                    if save:
                        save(res)
    return res


# ---------------------------------------------------------------- limits and aggregation
KEYS_MAX = ("sig", "grip_hi", "bolt", "wmax", "travel", "ext", "comp", "tyre_defl")
KEYS_MIN = ("grip_lo", "wmin", "side", "gmin")


def agg(rs):
    out = {k: max(r[k] for r in rs) for k in KEYS_MAX}
    out.update({k: min(r[k] for r in rs) for k in KEYS_MIN})
    return out


def design(res, f, z, ratio, k, bays, env, v=V2, random_too=True):
    """365's design profile up to speed v: class D upper (6 seeds, at 2.0 m/s) and the 100 mm pothole at every
    speed up to v, worst over the bays named."""
    rs = []
    for n in bays:
        if random_too:
            rs += [res[(f, z, ratio, k, n, R.D, s, V2, env)] for s in range(SEEDS)]
        rs += [res[(f, z, ratio, k, n, DPOT, 0, u, env)] for u in STEP_V if u <= v + 1e-9]
    return agg(rs)


def fails(r, stroke_half=STROKE_HALF):
    bad = [key for key, _, test in S.LIMITS if not test(r)]
    if r["travel"] > stroke_half + 1e-9:
        bad.append("stroke")
    if r["tyre_defl"] > RIM_HIT * SECTION_H:
        bad.append("rim")
    return bad


def hold_speed(res, f, z, ratio, k, bays, env, stroke_half=STROKE_HALF):
    """Highest speed (0.25 steps) at which it and every lower speed hold on the pothole, with class D upper at
    2.0 m/s holding (random ground checked at 2.0 m/s only: 365 found it holds there)."""
    rand = agg([res[(f, z, ratio, k, n, R.D, s, V2, env)] for n in bays for s in range(SEEDS)])
    best = 0.0
    for v in STEP_V:
        r = agg([res[(f, z, ratio, k, n, DPOT, 0, v, env)] for n in bays])
        if fails(r, stroke_half):
            break
        best = v
    if best >= V2 and fails(rand, stroke_half):
        best = None                       # pothole fine, random ground fails at 2.0: below 2.0 unknown
    return best


def gas_l(f):
    ms = (R.M_ROVER - 4 * R.MU_CORNER + S.bay(9).mass) / 4
    k_s = ms * (2 * math.pi * f) ** 2
    return S.N_GAS * ms * G * S.A_PL / k_s * 1e3


def susp_mass(f, ratio, travel):
    """Mass added to 362's rover (109.1 kg suspension already in it): (b)'s valving, (c)'s longer stroke if
    the 200 mm stroke is short; a larger accumulator if the gas at half stroke exceeds 0.75 l."""
    m = MASS_CHECK if ratio != 1 else 0.0
    stroke_half = STROKE_HALF if travel <= STROKE_HALF else STROKE_LONG
    if stroke_half > STROKE_HALF:
        m += MASS_STROKE
    acc_ok = gas_l(f) + S.A_PL * stroke_half * 1e3 <= ACC_L
    return m, stroke_half, acc_ok


# ---------------------------------------------------------------- tables
def md(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return "\n".join(out + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def pt_label(f, z):
    if (f, z) == DESIGN:
        return "design (2 Hz, 0.3)"
    if (f, z) == LEAST:
        return "least (2.5 Hz, 0.4)"
    return f"{f:g} Hz, {z:g}"


def evaluate(res):
    """Every (candidate, point, tyre, wheel model, bay) row, and per (candidate, point, wheel model) the
    verdict over its tyre set and both bays."""
    rows, verdicts = [], []
    for cid, grp, label, pts, ratio, ks, _, _ in candidates():
        for f, z in pts:
            for env in (False, True):
                worst_all = []
                for k in ks:
                    for n in (9, 8):
                        r = design(res, f, z, ratio, k, (n,), env)
                        m, sh, acc_ok = susp_mass(f, ratio, r["travel"])
                        bad = fails(r, sh)
                        hs = hold_speed(res, f, z, ratio, k, (n,), env, sh)
                        rows.append(dict(cid=cid, grp=grp, label=label, f=f, z=z, ratio=ratio, k=k, n=n, env=env, r=r,
                                         bad=bad, hold=hs, mass=m, stroke=sh, acc_ok=acc_ok))
                        worst_all.append(r)
                w = agg(worst_all)
                m, sh, acc_ok = susp_mass(f, ratio, w["travel"])
                bad = fails(w, sh)
                hs = hold_speed(res, f, z, ratio, ks[0], (9, 8), env, sh)
                hs = min([hold_speed(res, f, z, ratio, k, (9, 8), env, sh) or 0.0 for k in ks])
                verdicts.append(dict(cid=cid, grp=grp, label=label, f=f, z=z, ratio=ratio, ks=ks, env=env, r=w, bad=bad,
                                     hold=hs, mass=m, stroke=sh, acc_ok=acc_ok))
    return rows, verdicts


def wheel(env):
    return "enveloping" if env else "rigid"


def t_r1(rows):
    out = []
    for x in rows:
        r = x["r"]
        holds = not x["bad"]
        out.append((x["cid"], x["n"], pt_label(x["f"], x["z"]) + ("" if x["ratio"] == 1 else f", reb/comp {fr(x['ratio'])}"),
                    f"{x['k']} {wheel(x['env'])}", "**yes**" if holds else "no",
                    "-" if x["hold"] is None else f"{x['hold']:g}", f"{x['mass']:.1f}",
                    f"{r['sig'] / 1e6:.1f}", f"{r['wmin'] / 1e3:.2f}", f"{r['grip_hi'] / 1e3:.2f}", f"{r['side'] / 1e3:.1f}",
                    f"{r['bolt']:.0f}", f"{r['travel'] * 1e3:.0f} / {x['stroke'] * 2e3:.0f}", f"{r['tyre_defl'] * 1e3:.0f}",
                    ", ".join(x["bad"]) if x["bad"] else "-"))
    return md(("cand.", "bay", "point", "tyre kN/m, wheel", "holds at 2.0", "speed that holds m/s", "mass added kg",
               "tube MPa (174)", "wheel min kN (>= 0)", "grip kN (5.0)", "tip: side min kN (>= 0)", "bolt N (810)",
               "travel mm / stroke", "tyre defl. mm (127)", "binding limit(s)"), out)


def t_verdict(verdicts):
    out = []
    for x in verdicts:
        r = x["r"]
        out.append((x["cid"], x["label"], pt_label(x["f"], x["z"]), ", ".join(str(k) for k in x["ks"]), wheel(x["env"]),
                    "**yes**" if not x["bad"] else "no", f"{x['hold']:g}" if x["hold"] else "< 0.25", f"{x['mass']:.1f}",
                    f"{r['sig'] / 1e6:.0f} / {r['wmin'] / 1e3:.2f} / {r['travel'] * 1e3:.0f}",
                    ", ".join(x["bad"]) if x["bad"] else "-"))
    return md(("cand.", "candidate", "point", "tyres kN/m", "wheel", "2.0 m/s holds (both bays, every tyre)",
               "speed that holds m/s", "mass added kg", "tube MPa / wheel min kN / travel mm", "binding"), out)


# ---------------------------------------------------------------- R2: the sensed slow-down
SENSOR = dict(name="Livox Mid-360", mass=0.265, mount=0.5, power=6.5, prec=0.02, ang=0.15, rate=10.0,
              rng=40.0)                 # pub (Livox spec page) but mount (ours)
LAT_S = 0.5                             # ours: a 10 Hz frame 0.1 s + detection 0.1 s + drive response 0.3 s
H_SENSOR = 0.70                         # ours: at the body's top front (envelope: 0.70 m tall)
CROSS = 0.6 + 4.6 + 0.5                 # m slow: the pothole 0.6 + wheelbase 4.6 + 0.5 position margin (ours)
DENS = [("Uganda MoWT, unpaved roughness estimation: 'occasional' (1-3 per 50 m, either wheelpath)", 20, 60),
        ("same: 'moderate' (3-5 per 50 m)", 60, 100),
        ("same: 'frequent' (> 5 per 50 m; 'frequent shallow potholes' 5-10 per 50 m)", 100, 200),
        ("TM 5-626 worked example: 14 medium + 8 low in a 30 m sample unit, on the rover's 1.56 m of 7.7 m width", None, None)]
TM_EX = (14 + 8) / 30.0 * 1000 * (2 * (0.6 + 0.18)) / (231.0 / 30.0)        # der: per km of the rover's two tracks
ACCS = [(1.0, 1.0, "envelope accel_travel 1.0 m/s^2 both ways"), (0.3, 1.0, "start <= 0.3 m/s^2 (367, soft ground), brake 1.0")]


def mean_speed(n_km, v_hold, a_acc, a_brk, v_top=V2, L=1000.0):
    """Mean speed over L with n_km potholes a km evenly spaced (der): brake to v_hold, cross CROSS m, back up."""
    if n_km <= 0 or v_hold >= v_top:
        return v_top
    s = L / n_km
    run = s - CROSS
    d_full = (v_top**2 - v_hold**2) / 2 * (1 / a_acc + 1 / a_brk)
    if run >= d_full:
        t = CROSS / v_hold + (v_top - v_hold) / a_acc + (v_top - v_hold) / a_brk + (run - d_full) / v_top
    elif run > 0:
        vp = math.sqrt(v_hold**2 + 2 * run / (1 / a_acc + 1 / a_brk))
        t = CROSS / v_hold + (vp - v_hold) / a_acc + (vp - v_hold) / a_brk
    else:
        t = s / v_hold
    return s / t


def sight(v_hold, a_brk=1.0):
    """Detection distance needed (der): latency at 2.0 m/s + braking to v_hold + 0.5 m margin (ours)."""
    return LAT_S * V2 + (V2**2 - v_hold**2) / (2 * a_brk) + 0.5


def t_r2(hold_today, hold_best, best_label):
    dens = [20, 60, 100, 150, 200]
    rows = []
    for lab, vh in (("suspension as is (worst tyre, rigid)", hold_today[0]), ("suspension as is (worst tyre, enveloping)", hold_today[1]),
                    (f"R1's best: {best_label}", hold_best)):
        for a_acc, a_brk, alab in ACCS:
            rows.append([lab, f"{vh:g}" if vh else "< 0.25", alab]
                        + [f"{mean_speed(n, vh or 0.25, a_acc, a_brk):.2f}" for n in dens])
    tab = md(["slows to", "speed that holds m/s", "accel / brake"] + [f"{n}/km" for n in dens], rows)
    rng = sight(min(v for v in (hold_today[0] or 0.25, 0.25)))
    th = math.atan(H_SENSOR / rng)
    lines = [
        f"pothole densities: Uganda MoWT 20-60 / 60-100 / > 100 a km (occasional / moderate / frequent, either wheelpath, "
        f"pub); TM 5-626's worked sample unit gives {TM_EX:.0f} a km on the rover's tracks (der)",
        f"sensor: {SENSOR['name']} (pub: range {SENSOR['rng']:.0f} m at 10 % reflectivity, precision <= {SENSOR['prec'] * 100:.0f} cm "
        f"1 sigma, angular < {SENSOR['ang']} deg, {SENSOR['rate']:.0f} Hz, 360 x 59 deg, {SENSOR['mass'] * 1e3:.0f} g, "
        f"{SENSOR['power']} W); + {SENSOR['mount']} kg mount (ours)",
        f"sight needed to slow from 2.0 to 0.25 m/s at 1.0 m/s^2: {rng:.2f} m (der: {LAT_S} s latency at 2.0 + braking + 0.5 m); "
        f"at it from {H_SENSOR:.2f} m the ground is seen at {math.degrees(th):.1f} deg; height error from range "
        f"{SENSOR['prec'] * math.sin(th) * 1e3:.1f} mm and from angle {rng * math.radians(SENSOR['ang']) * math.cos(th) * 1e3:.0f} mm "
        f"(1 sigma, der): it resolves the 30-40 mm depth that 2.0 m/s holds on 300-1,000 kN/m tyres (365) at 3 sigma",
        "mean speed cannot reach 2.0 m/s by slowing alone: top speed is 2.0 (envelope speed_travel), so any pothole "
        "that needs a slow-down lowers the mean below it",
    ]
    return tab, "\n".join("- " + x for x in lines)


def t_tight(r, stroke_half, label):
    lim = [((S.SIG_ALLOW - r["sig"]) / S.SIG_ALLOW, f"tube {r['sig'] / 1e6:.1f} of 174 MPa"),
           (r["wmin"] / R.WHEEL_LOAD, f"wheel min {r['wmin'] / 1e3:.2f} kN (static {R.WHEEL_LOAD / 1e3:.2f}, lift-off at 0)"),
           ((S.GRIP_DOWN_MAX - r["grip_hi"]) / S.GRIP_DOWN_MAX, f"grip {r['grip_hi'] / 1e3:.2f} of 5.0 kN down"),
           ((r["grip_lo"] + S.GRIP_UP_MAX) / S.GRIP_UP_MAX, f"grip {r['grip_lo'] / 1e3:.2f} kN (up limit -4.4)"),
           ((S.BOLT_ALLOW - r["bolt"]) / S.BOLT_ALLOW, f"lockbolt {r['bolt']:.0f} of {S.BOLT_ALLOW:.0f} N"),
           (r["side"] / (2 * R.WHEEL_LOAD), f"tip: side min {r['side'] / 1e3:.2f} kN (static {2 * R.WHEEL_LOAD / 1e3:.2f})"),
           ((S.TYRE_PEAK_FACTOR * S.TYRE_RATED - r["wmax"]) / (S.TYRE_PEAK_FACTOR * S.TYRE_RATED),
            f"tyre peak {r['wmax'] / 1e3:.2f} of {S.TYRE_PEAK_FACTOR * S.TYRE_RATED / 1e3:.2f} kN"),
           ((stroke_half - r["travel"]) / stroke_half, f"travel {r['travel'] * 1e3:.1f} of {stroke_half * 1e3:.0f} mm half-stroke"),
           ((RIM_HIT * SECTION_H - r["tyre_defl"]) / (RIM_HIT * SECTION_H),
            f"tyre deflection {r['tyre_defl'] * 1e3:.0f} of {RIM_HIT * SECTION_H * 1e3:.0f} mm (rim, ours)")]
    lim.sort()
    return md((f"three tightest margins: {label}", "margin of its limit"), [(m[1], f"{100 * m[0]:+.0f} %") for m in lim[:3]])


CROSS_SLOPE = 0.05                      # the field's design cross slope (254's range, program)


def lean_mm(f, k_t):
    return susp_note(f, k_t, STROKE_HALF, raw=True)


def susp_note(f, k_t, stroke_half, raw=False):
    """The spring's gas and its roll: gas at static load + half the stroke against the 0.75 l accumulator (as 365);
    roll stiffness (strut and tyre in series, 4 corners) against gravity's overturning, and the lean on the
    design cross slope before the level control re-centres each strut (der)."""
    ms = (R.M_ROVER - 4 * R.MU_CORNER + S.bay(9).mass) / 4
    k_s = ms * (2 * math.pi * f) ** 2
    kt = k_t * 1e3
    gas = gas_l(f) + S.A_PL * stroke_half * 1e3
    k_roll = k_s * kt / (k_s + kt) * S.TRACK**2
    b = S.bay(9)
    mh = (R.M_ROVER - 4 * R.MU_CORNER) * S.H_ROVER_CG + b.mass * (S.H_AXIS + b.z_cg)
    th = mh * G * CROSS_SLOPE / (k_roll - mh * G)
    strut = th * kt / (k_s + kt) * S.TRACK / 2
    if raw:
        return strut
    return (f"{f:g} Hz, tyre {k_t} kN/m: spring {k_s / 1e3:.1f} kN/m a corner; gas {gas:.3f} l at static load + half stroke "
            f"({'inside' if gas <= ACC_L else 'over'} the 0.75 l HYDAC SBO210-0.75); roll stiffness {k_roll / 1e3:.1f} kN m/rad, "
            f"{k_roll / (mh * G):.2f} x gravity's overturning; lean on a {CROSS_SLOPE * 100:.0f} % cross slope "
            f"{math.degrees(th):.2f} deg, {strut * 1e3:.0f} mm of strut travel until levelled")


def choose(verdicts):
    """R3: the passing (candidate, point) of least mass, rigid wheel preferred over enveloping (365's convention),
    then the largest least margin to lift-off."""
    ok = [x for x in verdicts if not x["bad"]]
    if not ok:
        return None
    ok.sort(key=lambda x: (x["mass"], x["env"], -x["r"]["wmin"]))
    return ok[0]


def solver_checks():
    """(1) the coupled loop at ratio 1 against 365's own respond(); (2) dt halved for an asymmetric case."""
    global DT
    rv = (R.M_ROVER, 300e3, S.susp_args(*DESIGN))
    x, zl, zr = R.paths(DPOT, 0, 300, False)
    a = respond(rv, 9, x, zl, zr, 2.0, 1)
    t = np.arange(0, (x[-1] - x[0] - 0.5) / 2.0, DT)
    xs = [x[0] + 0.2 + 2.0 * t, x[0] + 0.2 - S.WB + 2.0 * t]
    zv = (zl + zr) / 2; zrr = (zl - zr) / S.TRACK
    u = np.array([np.interp(p, x, zv) for p in xs]); ur = np.array([np.interp(p, x, zrr) for p in xs])
    ud, urd = np.gradient(u, DT, axis=1), np.gradient(ur, DT, axis=1)
    Sv = S.system((rv, 9, "v")); Sr = S.system((rv, 9, "r"))
    c = coupled(Sv, Sr, u, ud, ur, urd, S.Rover(rv[0], rv[1], dict(rv[2])).c_s, 1.0)
    n365 = NEWMARK365(Sv, u, ud)
    d1 = float(np.abs(c["v"][0] - n365[0]).max())
    b1 = respond(rv, 9, x, zl, zr, 2.0, 1 / 3)
    old = DT
    try:
        DT = R.DT = old / 2
        b2 = respond(rv, 9, x, zl, zr, 2.0, 1 / 3)
    finally:
        DT = R.DT = old
    return (f"coupled loop at ratio 1 vs 365's newmark on the 100 mm pothole at 2.0 m/s: largest difference in any "
            f"coordinate {d1:.1e} (365's respond: tube {a['sig'] / 1e6:.1f} MPa, wheel min {a['wmin'] / 1e3:.2f} kN)",
            f"asymmetric 1:3, dt 1.0 -> 0.5 ms: tube {b1['sig'] / 1e6:.1f} -> {b2['sig'] / 1e6:.1f} MPa, wheel min "
            f"{b1['wmin'] / 1e3:.2f} -> {b2['wmin'] / 1e3:.2f} kN, travel {b1['travel'] * 1e3:.1f} -> {b2['travel'] * 1e3:.1f} mm")


def tables(res):
    rows, verdicts = evaluate(res)
    out = [("verdict", t_verdict(verdicts)), ("r1", t_r1(rows))]
    best = choose(verdicts)
    # R2: speed that holds today (design point, worst of 300-1,000) and for R1's best
    today = [x for x in verdicts if x["cid"] == "0" and (x["f"], x["z"]) == DESIGN]
    h_today = (min(x["hold"] or 0 for x in today if not x["env"]) or None, min(x["hold"] or 0 for x in today if x["env"]) or None)
    if best:
        blabel = f"{best['label']}, {pt_label(best['f'], best['z'])}, {wheel(best['env'])} wheel"
        hb = best["hold"]
    else:
        fallback = max(verdicts, key=lambda x: (x["hold"] or 0, -x["mass"]))
        blabel = f"{fallback['label']}, {pt_label(fallback['f'], fallback['z'])}, {wheel(fallback['env'])} wheel"
        hb = fallback["hold"]
    tab, notes = t_r2(h_today, hb, blabel)
    out += [("r2", tab), ("r2notes", notes)]
    # R3
    if best:
        r = best["r"]
        rigid = [x for x in verdicts if (x["cid"], x["f"], x["z"]) == (best["cid"], best["f"], best["z"]) and not x["env"]][0]
        lines = [f"R3: {blabel}: 2.0 m/s holds on 365's design profile for both bays and tyres "
                 f"{', '.join(str(k) for k in best['ks'])} kN/m; mass added {best['mass']:.1f} kg; "
                 f"tube {r['sig'] / 1e6:.1f} MPa, wheel min {r['wmin'] / 1e3:.2f} kN, travel {r['travel'] * 1e3:.1f} mm",
                 f"the same with a rigid wheel: " + ("holds" if not rigid["bad"] else
                                                     f"fails ({', '.join(rigid['bad'])}), speed that holds {rigid['hold'] or 0:g} m/s")]
        rigid_ok = [x for x in verdicts if not x["bad"] and not x["env"]]
        if rigid_ok:
            rb = min(rigid_ok, key=lambda x: (x["mass"], -x["r"]["wmin"]))
            lines.append(f"least-mass means that holds with a rigid wheel: {rb['label']}, {pt_label(rb['f'], rb['z'])}, "
                         f"{rb['mass']:.1f} kg")
        else:
            lines.append("no candidate holds 2.0 m/s with a rigid wheel (352's and 365's convention)")
        lines += [susp_note(best["f"], best["ks"][0], best["stroke"]), susp_note(DESIGN[0], 300, STROKE_HALF)]
        lean_ok = [x for x in verdicts if not x["bad"] and not x["env"]
                   and x["r"]["travel"] + lean_mm(x["f"], min(x["ks"])) <= x["stroke"]]
        if lean_ok:
            lb = min(lean_ok, key=lambda x: (x["mass"], -x["r"]["wmin"]))
            lt = lb["r"]["travel"] + lean_mm(lb["f"], min(lb["ks"]))
            lines.append(f"sensitivity, the lean on a {CROSS_SLOPE * 100:.0f} % cross slope added to the travel (no level control "
                         f"between): least mass that still holds with a rigid wheel: {lb['label']}, {pt_label(lb['f'], lb['z'])}, "
                         f"{lb['mass']:.1f} kg; travel {lt * 1e3:.1f} of {lb['stroke'] * 1e3:.0f} mm, wheel min "
                         f"{lb['r']['wmin'] / 1e3:.2f} kN, tube {lb['r']['sig'] / 1e6:.1f} MPa")
        else:
            lines.append("sensitivity: no rigid-wheel candidate holds with the cross slope's lean added to its travel")
        out.append(("r3", "\n".join("- " + x for x in lines)))
        out.append(("tight", t_tight(r, best["stroke"], blabel)))
        # R4: travel fields for a one-track pothole (100 mm, 0.6 m), against the stroke
        fr4 = []
        for env in (False, True):
            for k in best["ks"]:
                for n in (9, 8):
                    pot = agg([res[(best["f"], best["z"], best["ratio"], k, n, DPOT, 0, v, env)] for v in STEP_V])
                    rnd = agg([res[(best["f"], best["z"], best["ratio"], k, n, R.D, s, V2, env)] for s in range(SEEDS)])
                    fr4.append((wheel(env), k, n, f"{pot['ext'] * 1e3:.1f}", f"{pot['comp'] * 1e3:.1f}",
                                f"{rnd['ext'] * 1e3:.1f}", f"{rnd['comp'] * 1e3:.1f}",
                                f"{max(pot['travel'], rnd['travel']) * 1e3:.1f} / {best['stroke'] * 1e3:.0f}"))
        out.append(("r4", md(("wheel", "tyre kN/m", "bay", "pothole 100 mm one track, to 2.0 m/s: extension mm",
                              "compression mm", "class D upper at 2.0: extension mm", "compression mm",
                              "travel field mm / half-stroke"), fr4)))
    else:
        out.append(("r3", "- no candidate restores 2.0 m/s on the design profile"))
    out.append(("checks", "\n".join("- " + x for x in solver_checks())))
    return out


def main():
    cache = os.environ.get("POTHOLE370_CACHE")
    res = {}
    if cache and os.path.exists(cache):
        import pickle
        with open(cache, "rb") as fh:
            res = pickle.load(fh)
    def save(r):
        if cache:
            import pickle
            with open(cache + ".tmp", "wb") as fh:
                pickle.dump(r, fh)
            os.replace(cache + ".tmp", cache)
    res = compute(res, save)
    parts = tables(res)
    text = "\n\n".join(f"<!-- table:{k} -->\n{v}\n<!-- /table:{k} -->" for k, v in parts)
    print(text)
    if "--check" in sys.argv:
        with open(os.path.join(HERE, "README370.md")) as fh:
            doc = fh.read()
        bad = [k for k, v in parts if f"<!-- table:{k} -->\n{v}\n<!-- /table:{k} -->" not in doc]
        print("\ncheck:", "README370.md holds every table" if not bad else "DIFFER: " + ", ".join(bad))
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
