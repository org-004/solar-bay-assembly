"""Task 365: the rover's field speed on published aisle roughness instead of run 352's assumed 50 mm step.

python3 -I docs/rover-field-speed/rough365.py           # prints every table (a few minutes on 8 cores)
python3 -I docs/rover-field-speed/rough365.py --check   # exit 0 only if README.md holds every table it prints

Run from the repository's root in a clone that has run 352's commit (branch org/352-find-whether-the-laden,
bae361f). Run 352's model (docs/rover-field-speed/speed352.py) is taken from git at that commit with the files
it reads there, as task 362's envelope362.py does, and run unchanged but for (a) the rover's masses at task
362 (2,418.3 kg, unsprung 67.8 kg a corner), (b) the tyre stiffnesses R2 adds (600 and 1,000 kN/m) and
(c) a road input other than a step: R1's profiles, fed through the same matrices (352's build()) by the same
Newmark scheme as 352's simulate(), here driven by any wheel-centre path rather than a step.
Basis marks as in the envelope: pub (source in README.md), der (derived here or by the run named), ours.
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
C352 = "bae361f"
G = 9.81


def extract(commit, paths):
    d = tempfile.mkdtemp(prefix="rough365_")
    tar = subprocess.run(["git", "archive", commit] + paths, cwd=ROOT, check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", d], input=tar, check=True)
    return d


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m                                 # multiprocessing pickles by module name
    spec.loader.exec_module(m)
    return m


S = load(os.path.join(extract(C352, ["interfaces/rover_envelope.json", "docs/rover-fleet-transport",
                                     "docs/rover-field-speed"]), "docs", "rover-field-speed", "speed352.py"), "speed352")

# ---------------------------------------------------------------- inputs
M_ROVER = 2418.3          # der (task 362: run 360's converged rover, everything counted, suspension included)
MU_CORNER = 67.8          # der (task 362: wheel 25 + 360's gear and motor 37.8 + slider 5, a corner)
S.M_ROVER_2MS, S.MU_CORNER = M_ROVER, MU_CORNER
S.TYRES[600] = 0.05       # ours: 128's hard-ground damping ratio (0.05 at 500) kept for the stiffer tyres
S.TYRES[1000] = 0.05
TYRE_K = (150, 300, 600, 1000)   # kN/m a wheel: 128's soft / 352's central (pub 128); R2's makers' range (der)
POINTS = {"design": (2.0, 0.3, 0.032), "least": (2.5, 0.4, 0.025)}   # f Hz, zeta, travel field m (envelope, 352)
STROKE_HALF = 0.100       # ours (352): the strut's 200 mm stroke, level control at mid stroke
WHEEL_LOAD = (M_ROVER + S.bay(9).mass) * G / 4      # der: laden static wheel load, about 7 kN

# R1: ISO 8608 classes, Gd(n0) at n0 = 0.1 cycle/m, 1e-6 m^3 (pub ISO 8608: class limits double-octaves)
ISO = {"A": (0, 32), "B": (32, 128), "C": (128, 512), "D": (512, 2048), "E": (2048, 8192), "F": (8192, 32768)}
N0, W_ISO = 0.1, 2.0
PROFILES = {                                   # name: Gd(n0) 1e-6 m^3, waviness w
    "D upper (design)": (2048.0, 2.0),         # der: R1's design profile, class D at its upper limit
    "E mean (unmaintained)": (4096.0, 2.0),    # der: class E's geometric mean, gravel-like surface (Reina 2020)
}
N_BAND = (0.01, 10.0)      # cycle/m: 100 m to 0.1 m wavelengths (the wheel filters shorter)
SEG_L, SEEDS = 100.0, 6    # ours: 6 independent 100 m aisles a case (600 m), left and right tracks independent
DX = 0.005                 # m, profile sampling
POTHOLE = (0.100, 0.60)    # der from pub TM 5-626: depth 100 mm (medium/high boundary), 0.6 m across
DT = 1e-3                  # s, as 352


# ---------------------------------------------------------------- road and wheel paths
def iso_profile(gd0, w, length, seed):
    """Left and right tracks of an ISO 8608 random profile (Gaussian, harmonic phases) with a 5 m cosine lead-in.
    ISO 8608 gives no coherence between tracks; the isotropic surface's (Robson 1979, for w = 2) is used:
    coherence (2 pi n B) K1(2 pi n B) at the track B (der): long waves shared, short waves independent."""
    from scipy.special import k1
    rng = np.random.default_rng(seed)
    n_pts = int(round(length / DX))
    n = np.fft.rfftfreq(n_pts, DX)
    dn = 1.0 / length
    band = (n >= N_BAND[0]) & (n <= N_BAND[1])
    amp = np.zeros_like(n)
    amp[band] = np.sqrt(2 * gd0 * 1e-6 * (n[band] / N0) ** (-w) * dn)
    zarg = 2 * np.pi * np.maximum(n, 1e-9) * S.TRACK
    coh = np.clip(zarg * k1(zarg), 0.0, 1.0)
    e1 = np.exp(1j * rng.uniform(0, 2 * np.pi, len(n)))
    e2 = np.exp(1j * rng.uniform(0, 2 * np.pi, len(n)))
    x = np.arange(n_pts) * DX
    ramp = np.where(x < 5.0, 0.5 - 0.5 * np.cos(np.pi * np.minimum(x, 5.0) / 5.0), 1.0)
    zl = np.fft.irfft(amp * n_pts / 2 * e1, n_pts) * ramp
    zr = np.fft.irfft(amp * n_pts / 2 * (coh * e1 + np.sqrt(1 - coh**2) * e2), n_pts) * ramp
    return x, zl, zr


def rigid_wheel(z):
    """Centre path of a rigid wheel of 352's radius over road z (sampled at DX): as 352's step_path for a step."""
    R = S.R_WHEEL
    k = int(R / DX)
    zp = np.pad(z, k, mode="edge")
    out = np.full_like(z, -np.inf)
    for i in range(-k, k + 1):
        s = i * DX
        out = np.maximum(out, zp[k + i:k + i + len(z)] + math.sqrt(max(R * R - s * s, 0.0)) - R)
    return out


def enveloped(zc, k_t):
    """R2's tyre enveloping (der, form as Pacejka's 'flat plank'/basic function): the rigid-wheel path averaged
    over the tyre's static contact length 2 sqrt(2 R d), d = static load / tyre stiffness."""
    d = WHEEL_LOAD / (k_t * 1e3)
    L = 2 * math.sqrt(2 * S.R_WHEEL * d - d * d)
    m = max(1, int(round(L / DX)))
    kern = np.ones(m) / m
    return np.convolve(np.pad(zc, m, mode="edge"), kern, mode="same")[m:-m], L


def contact_length(k_t):
    return enveloped(np.zeros(10), k_t)[1]


# ---------------------------------------------------------------- 352's matrices, any input
def newmark(Sys, u, ud):
    """352's simulate() integration (Newmark, average acceleration) for a given input u (2 x nt), ud."""
    M, K, C, B = Sys["M"], Sys["K"], Sys["C"], Sys["B"]
    dt = DT
    n = M.shape[0]
    Keff = K + 2 / dt * C + 4 / dt**2 * M
    Ki = np.linalg.inv(Keff)
    A1 = Ki @ (4 / dt**2 * M + 2 / dt * C); A2 = Ki @ (4 / dt * M + C); A3 = Ki @ M
    FW = (Ki @ B @ np.vstack([u, ud])).T
    q = np.zeros(n); qd = np.zeros(n); qdd = np.zeros(n)
    nt = u.shape[1]
    Q = np.empty((nt, n)); Qd = np.empty((nt, n)); A = np.empty((nt, n))
    Q[0] = q; Qd[0] = qd; A[0] = qdd
    c1, c2 = 2 / dt, 4 / dt**2
    for i in range(1, nt):
        qn = FW[i] + A1 @ q + A2 @ qd + A3 @ qdd
        qdn = c1 * (qn - q) - qd
        qdd = c2 * (qn - q) - 4 / dt * qd - qdd
        q, qd = qn, qdn
        Q[i] = q; Qd[i] = qd; A[i] = qdd
    tyre = np.array([Sys["k_tax"] * (u[j] - Q @ Sys["contact"][j]) + Sys["c_tax"] * (ud[j] - Qd @ Sys["contact"][j])
                     for j in range(2)])
    defl = np.array([Q @ Sys["body"][j] - Q @ Sys["contact"][j] for j in range(2)])
    return Q, Qd, A, tyre, defl


def respond(rv_args, n, x, zl, zr, v):
    """Every limit's figure for one rover, one bay, wheel-centre paths zl, zr (on grid x) at speed v.
    Vertical system takes the mean of the tracks (heave and pitch), roll system their difference / track;
    352's outputs (tube stress at the grips' span, grip load, lockbolt, wheel loads, sides, travel) combined
    at each instant, not maxima of separate cases as 352's step cases do."""
    b = S.bay(n)
    rv = S.Rover(rv_args[0], rv_args[1], dict(rv_args[2]))
    Sv = S.system((rv_args, n, "v")); Sr = S.system((rv_args, n, "r"))
    t = np.arange(0, (x[-1] - x[0] - 0.5) / v, DT)
    xs = [x[0] + 0.2 + v * t, x[0] + 0.2 - S.WB + v * t]           # front, rear axle (behind the start: level)
    zv = (zl + zr) / 2; zrr = (zl - zr) / S.TRACK
    u = np.array([np.interp(p, x, zv) for p in xs]); ur = np.array([np.interp(p, x, zrr) for p in xs])
    ud, urd = np.gradient(u, DT, axis=1), np.gradient(ur, DT, axis=1)
    Q, Qd, A, tyre, defl = newmark(Sv, u, ud)
    T = Sv["T"]
    gw = [2 * k for k in b.grip_n]
    bm = 2 * 0.02 / (2 * math.pi * b.first_mode())
    R, sig_b, g_rail = [], [], []
    for c in range(0, len(t), 20000):                            # in chunks: memory
        Qf = Q[c:c + 20000] @ T.T; Vf = Qd[c:c + 20000] @ T.T; Af = A[c:c + 20000] @ T.T
        R.append((Af @ b.Mb[:, gw] + bm * Vf @ b.Kb[:, gw] + Qf @ b.Kb[:, gw]) + b.grip_static[None, :])
        sig_b.append(np.abs(b.moment(Qf) + b.mom_static[None, :]).max(axis=1) / S.W_TUBE)
        g_rail.append((G + Af[:, [2 * k for k in b.rail_n]]) / G)
    R, sig_b, g_rail = np.vstack(R), np.concatenate(sig_b), np.vstack(g_rail)
    del Q, Qd, A
    Qr, _, Ar, tyre_r, defl_r = newmark(Sr, ur, urd)
    Qrf = Qr @ Sr["T"].T; Arf = Ar @ Sr["T"].T
    tau = (S.GJ * np.abs(np.diff(Qrf, axis=1)) / np.diff(b.Y)[None, :]).max(axis=1) / (2 * S.A_M * S.WALL)
    alpha = np.abs(Arf[:, b.rail_n]).max(axis=1)
    del Qr, Ar, Qrf, Arf
    sig = np.sqrt(sig_b**2 + 3 * tau**2)
    bolt = S.M_MOD * G / 4 * np.abs(g_rail).max(axis=1) + S.I_MOD_OWN * alpha / (2 * S.BOLT_ARM)
    W_r = rv.m * G; W_b = b.mass * G
    ax_static = [W_r / 2 + W_b * (0.5 + b.cg_off / S.WB), W_r / 2 + W_b * (0.5 - b.cg_off / S.WB)]
    wheels, travel, sides = [], [], [0, 0]
    for j in range(2):
        dM = tyre_r[j] / S.TRACK
        for s, sgn in enumerate((+1, -1)):
            w = ax_static[j] / 2 + tyre[j] / 2 + sgn * dM
            wheels.append(w); sides[s] = sides[s] + w
            travel.append(np.abs(defl[j] + sgn * defl_r[j] * S.TRACK / 2))
    wh = np.array(wheels)
    return dict(sig=float(sig.max()), grip_hi=float(R.max()), grip_lo=float(R.min()), bolt=float(bolt.max()),
                wmin=float(wh.min()), wmax=float(wh.max()), side=float(min(sides[0].min(), sides[1].min())),
                travel=float(np.max(travel)), gmin=float(g_rail.min()))


# ---------------------------------------------------------------- jobs
def rover(point, k, fz=None):
    f, z = fz or POINTS[point][:2]
    return (M_ROVER, k * 1e3, S.susp_args(f, z))


def paths(kind, seed, k, env):
    """Left and right wheel-centre paths for one case: 'D', 'E' (random, R1), ('pot', depth, both)."""
    if kind in PROFILES:
        gd0, w = PROFILES[kind]
        x, zl, zr = iso_profile(gd0, w, SEG_L, 1000 + seed)
        zl, zr = rigid_wheel(zl), rigid_wheel(zr)
    else:
        _, d, both = kind
        x = np.arange(-1.0, 2 * S.WB + 8.0, DX)
        z = np.where((x >= S.WB + 2.0) & (x <= S.WB + 2.0 + POTHOLE_L), -d, 0.0)
        zl = rigid_wheel(z)
        zr = zl if both else np.zeros_like(zl)
    if env:
        zl, zr = enveloped(zl, k)[0], enveloped(zr, k)[0]
    return x, zl, zr


def job(args):
    point, fz, k, n, kind, seed, v, env = args
    x, zl, zr = paths(kind, seed, k, env)
    return args, respond(rover(point, k, fz), n, x, zl, zr, v)


def step_job(args):
    point, k, n, h, v = args
    r = S.point((rover(point, k), n, h, v))[1]
    return args, dict(r, travel=max(r["ext"], r["comp"]))


def run(fn, jobs):
    jobs = sorted(set(jobs), key=lambda a: (a[-2], a[4] not in PROFILES) if fn is job else a[-1])  # long runs first
    with Pool(min(8, os.cpu_count() or 1)) as p:
        return dict(p.map(fn, jobs, chunksize=1))


D, E = "D", "E"
PROFILES = {D: PROFILES["D upper (design)"], E: PROFILES["E mean (unmaintained)"]}
POTHOLE_D, POTHOLE_L = POTHOLE
POTS = [("pot", d, False) for d in (0.050, 0.075, 0.100)] + [("pot", 0.100, True)]
POT_DEPTHS = [0.020, 0.030, 0.040, 0.050, 0.075, 0.100]       # one track, for the depth that holds
DESIGN_POT = ("pot", POTHOLE_D, False)
V2 = 2.0
STEP_V = [v for v in S.SPEEDS if v <= V2]
V_SWEEP = [0.5, 1.0, 1.5, 2.0]
F_GRID = [1.0, 1.25, 1.5, 2.0, 2.5]
Z_GRID = [0.15, 0.2, 0.3, 0.4]
K_R2 = (300, 600, 1000)          # R2's range: 352's 300 (pub 128) to the makers' loaded radius (der)


def jobs_design(point, fz, k, n, v_max, env=False, speeds_random=(V2,)):
    j = [(point, fz, k, n, D, s, v, env) for s in range(SEEDS) for v in speeds_random]
    j += [(point, fz, k, n, DESIGN_POT, 0, v, env) for v in STEP_V if v <= v_max]
    return j


def compute(have=None):
    jr, js = [], []
    for p in POINTS:
        for k in TYRE_K:
            for n in (9, 8):
                js += [(p, k, n, h, v) for h in (0.05, 0.10) for v in STEP_V]
                jr += jobs_design(p, None, k, n, V2, speeds_random=V_SWEEP)
                jr += jobs_design(p, None, k, n, V2, env=True, speeds_random=V_SWEEP)
                jr += [(p, None, k, n, E, s, V2, False) for s in range(SEEDS)]
                jr += [(p, None, k, n, pk, 0, v, False) for pk in POTS for v in STEP_V]
                jr += [(p, None, k, n, ("pot", d, False), 0, v, env) for d in POT_DEPTHS for v in STEP_V
                       for env in (False, True)]
    for f in F_GRID:
        for z in Z_GRID:
            for k in TYRE_K:
                for n in (9, 8):
                    jr += jobs_design("grid", (f, z), k, n, V2)
    res = dict(have or {})
    res.update(run(job, [j for j in jr if j not in res]))
    res.update(run(step_job, [j for j in js if j not in res]))
    return res


def agg(rs):
    out = {k: max(r[k] for r in rs) for k in ("sig", "grip_hi", "bolt", "wmax", "travel")}
    out.update({k: min(r[k] for r in rs) for k in ("grip_lo", "wmin", "side", "gmin")})
    return out


def get(res, p, k, kind, n=(9, 8), v_max=V2, fz=None, env=False, only_v=None):
    """Worst over the bays named, the seeds and every speed up to v_max (random: at only_v or v_max)."""
    rs = []
    for b in n:
        if kind in PROFILES:
            rs += [res[(p, fz, k, b, kind, s, only_v or v_max, env)] for s in range(SEEDS)]
        elif isinstance(kind, tuple):
            rs += [res[(p, fz, k, b, kind, 0, v, env)] for v in STEP_V if v <= v_max]
        else:
            rs += [res[(p, k, b, kind, v)] for v in STEP_V if v <= v_max]
    return agg(rs)


def design(res, p, k, n=(9, 8), v=V2, fz=None, env=False):
    return agg([get(res, p, k, D, n, v, fz, env, only_v=v), get(res, p, k, DESIGN_POT, n, v, fz, env)])


def fails(r, travel_field):
    bad = [key for key, _, test in S.LIMITS if not test(r)]
    if travel_field is not None and r["travel"] > travel_field + 1e-9:
        bad.append("travel field")
    if r["travel"] > STROKE_HALF:
        bad.append("stroke")
    return bad


def md(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return "\n".join(out + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def cell(r, field):
    bad = fails(r, field)
    return f"{r['sig'] / 1e6:.0f} / {r['travel'] * 1e3:.0f}" + (" ok" if not bad else " **" + ", ".join(bad) + "**")


def tables(res):
    out = []
    rows = []
    for name, (gd0, w) in PROFILES.items():
        nn = np.arange(N_BAND[0], N_BAND[1], 1e-4)
        rms = math.sqrt(np.sum(gd0 * 1e-6 * (nn / N0) ** (-w)) * 1e-4)
        rows.append((f"class {name} random, both tracks (isotropic coherence), {SEEDS} x {SEG_L:.0f} m",
                     f"{gd0:,.0f}", f"{w:g}", next(c for c, (lo, hi) in ISO.items() if lo < gd0 <= hi), f"{rms * 1e3:.1f}"))
    for _, d, both in POTS:
        x = np.arange(-1, 1, DX)
        drop = -rigid_wheel(np.where(np.abs(x) <= POTHOLE_L / 2, -d, 0.0)).min()
        rows.append((f"pothole {d * 1e3:.0f} mm deep, {POTHOLE_L:.1f} m long, " + ("both tracks (a transverse dip)" if both else "one track"),
                     "-", "-", "TM 5-626: " + ("medium" if d <= 0.1 else "high"), f"wheel drops {drop * 1e3:.0f} mm"))
    out.append(("profiles", md(("profile (R1)", "Gd(n0) 1e-6 m^3", "w", "class", "rms height mm (0.01-10 cycle/m)"), rows)))
    out.append(("tyres", md(("tyre a wheel kN/m", "basis", "static deflection mm at the laden wheel load", "contact length mm"),
                            [(k, "pub (128)" if k in (150, 300) else "der (R2: makers' loaded radius)",
                              f"{WHEEL_LOAD / k:.1f}", f"{contact_length(k) * 1e3:.0f}") for k in TYRE_K])))
    # R3: the design profile, each bay
    rows = []
    for p, (f, z, trf) in POINTS.items():
        for k in TYRE_K:
            for n in (9, 8):
                r = design(res, p, k, (n,))
                bad = fails(r, trf)
                rows.append((n, f"{p} ({f:g} Hz, {z:g})", k, f"{r['sig'] / 1e6:.1f}", f"{r['travel'] * 1e3:.1f} / {trf * 1e3:.0f}",
                             f"{r['grip_hi'] / 1e3:.2f}", f"{r['wmin'] / 1e3:.2f}", f"{r['bolt']:.0f}",
                             "holds" if not bad else "**no**: " + ", ".join(bad)))
    out.append(("r3", md(("bay", "suspension point", "tyre kN/m", "tube MPa (174)", "travel mm / field",
                          "grip kN (5.0)", "wheel min kN (lift-off < 0)", "lockbolt N (810)", "2.0 m/s"), rows)))
    # each ground alone: tube MPa / travel mm, worst bay, to 2.0 m/s
    grounds = [("352's 50 mm step", 0.05, None), ("class D upper", D, None), ("class E mean", E, None)]
    grounds += [(f"pothole {d * 1e3:.0f} mm" + (" both tracks" if both else ""), ("pot", d, both), None) for _, d, both in POTS]
    grounds += [("100 mm step", 0.10, None)]
    rows = []
    for p, (f, z, trf) in POINTS.items():
        for k in TYRE_K:
            rows.append([p, k] + [cell(get(res, p, k, g), trf) for _, g, _ in grounds])
    out.append(("grounds", md(["point", "tyre kN/m"] + [g for g, _, _ in grounds], rows)))
    # the speed that holds on the design profile, and enveloping
    rows = []
    for p, (f, z, trf) in POINTS.items():
        for k in TYRE_K:
            def hold(field, env=False):
                ok = [v for v in V_SWEEP if not fails(design(res, p, k, v=v, env=env), field)]
                return max([v for v in V_SWEEP if all(u in ok for u in V_SWEEP if u <= v)], default=None)
            h0, h1, h2 = hold(trf), hold(None), hold(None, True)
            nxt = next((v for v in V_SWEEP if h1 is None or v > h1), None)
            why = "-"
            if nxt:
                why = f"at {nxt:g}: " + "; ".join(
                    f"{g} {', '.join(fails(r, None))}" for g, r in
                    (("class D", get(res, p, k, D, only_v=nxt)), ("pothole", get(res, p, k, DESIGN_POT, v_max=nxt)))
                    if fails(r, None))
            r0, r1 = design(res, p, k), design(res, p, k, env=True)
            rows.append((p, k, f"{h0:g}" if h0 else "< 0.5", f"{h1:g}" if h1 else "< 0.5", why,
                         f"{h2:g}" if h2 else "< 0.5",
                         f"{r0['sig'] / 1e6:.1f} -> {r1['sig'] / 1e6:.1f}", f"{r0['wmin'] / 1e3:.2f} -> {r1['wmin'] / 1e3:.2f}",
                         f"{r0['travel'] * 1e3:.1f} -> {r1['travel'] * 1e3:.1f}"))
    out.append(("speed", md(("point", "tyre kN/m", "speed that holds, m/s (0.5-2.0), travel within its field",
                              "travel only within the stroke", "binds next (travel field aside)", "the same with the tyre's enveloping",
                              "tube MPa at 2.0: rigid wheel -> enveloping", "wheel min kN", "travel mm"), rows)))
    # the deepest pothole (one track, 0.6 m) that holds at 2.0 m/s, travel field aside
    rows = []
    for p, (f, z, trf) in POINTS.items():
        for k in TYRE_K:
            cells = []
            for env in (False, True):
                ok = [d for d in POT_DEPTHS if not fails(get(res, p, k, ("pot", d, False), env=env), None)]
                dd = max([d for d in POT_DEPTHS if all(u in ok for u in POT_DEPTHS if u <= d)], default=None)
                tr = get(res, p, k, ("pot", dd, False), env=env)["travel"] if dd else None
                cells.append(f"{dd * 1e3:.0f} mm (travel {tr * 1e3:.0f} mm)" if dd else "< 20 mm")
            rows.append([p, k] + cells)
    out.append(("depth", md(("point", "tyre kN/m", "deepest pothole that holds to 2.0 m/s, rigid wheel (of 20-100 mm)",
                             "with the tyre's enveloping"), rows)))
    # the least change to the suspension that restores 2.0 m/s
    rows, passing = [], []
    ms = (M_ROVER - 4 * MU_CORNER + S.bay(9).mass) / 4
    for f in F_GRID:
        r = [f"{f:g}"]
        for z in Z_GRID:
            rs = [design(res, "grid", k, fz=(f, z)) for k in K_R2]
            worst = agg(rs)
            bad = fails(worst, None)
            if not bad:
                passing.append((worst["travel"], -f, z, worst))
            r.append(f"{worst['sig'] / 1e6:.0f} MPa, {worst['travel'] * 1e3:.0f} mm, {worst['wmin'] / 1e3:.1f} kN"
                     + (" ok" if not bad else " **" + ", ".join(sorted(set(bad))) + "**"))
        rows.append(r)
    out.append(("grid", md(["f Hz \\ zeta (tyres 300-1,000)"] + [f"{z:g}" for z in Z_GRID], rows)))
    passing.sort(key=lambda a: (a[0], a[1]))
    if passing:
        tr, mf, z, w = passing[0]
        f = -mf
        k_s = ms * (2 * math.pi * f) ** 2
        gas = S.N_GAS * ms * G * S.A_PL / k_s * 1e3
        lines = [f"least change that restores 2.0 m/s on the design profile over tyres 300-1,000 kN/m: {f:g} Hz, zeta {z:g} "
                 f"(was 2.0 / 0.3 and least 2.5 / 0.4); travel {tr * 1e3:.1f} mm (fields 32 / 25), tube {w['sig'] / 1e6:.1f} MPa, "
                 f"wheel min {w['wmin'] / 1e3:.2f} kN, grip {w['grip_hi'] / 1e3:.2f} kN",
                 f"its spring {k_s / 1e3:.1f} kN/m a corner; gas {gas:.3f} l static + {S.A_PL * STROKE_HALF * 1e3:.3f} l over "
                 f"half the stroke, inside the 0.75 l HYDAC SBO210-0.75 (pub, 352's bill): suspension mass unchanged, 109.1 kg"
                 if gas + S.A_PL * STROKE_HALF * 1e3 <= 0.75 else f"gas {gas:.3f} l: a larger accumulator than 352's 0.75 l"]
    else:
        lines = ["no spring and damper in the grid restores 2.0 m/s on the design profile over tyres 300-1,000 kN/m"]
    out.append(("least", "\n".join("- " + x for x in lines)))
    # the three tightest margins on the design profile at the design point, R2's range, worst bay
    lim = []
    for p, (f, z, trf) in POINTS.items():
        for k in K_R2:
            r = design(res, p, k)
            lim += [((S.SIG_ALLOW - r["sig"]) / S.SIG_ALLOW, f"tube {r['sig'] / 1e6:.1f} of 174 MPa", p, k),
                    ((trf - r["travel"]) / trf, f"travel {r['travel'] * 1e3:.1f} of {trf * 1e3:.0f} mm (field)", p, k),
                    ((S.GRIP_DOWN_MAX - r["grip_hi"]) / S.GRIP_DOWN_MAX, f"grip {r['grip_hi'] / 1e3:.2f} of 5.0 kN", p, k),
                    (r["wmin"] / WHEEL_LOAD, f"wheel min {r['wmin'] / 1e3:.2f} kN (static {WHEEL_LOAD / 1e3:.2f})", p, k),
                    ((S.BOLT_ALLOW - r["bolt"]) / S.BOLT_ALLOW, f"lockbolt {r['bolt']:.0f} of {S.BOLT_ALLOW:.0f} N", p, k)]
    lim.sort(key=lambda m: m[0])
    top = [m for p in POINTS for m in [x for x in lim if x[2] == p][:3]]
    out.append(("tight", md(("three tightest margins a point, design profile at 2.0 m/s, worst bay, tyres 300-1,000",
                             "margin of its limit", "point", "tyre kN/m"), [(m[1], f"{100 * m[0]:+.0f} %", m[2], m[3]) for m in top])))
    return out


def main():
    cache = os.environ.get("ROUGH365_CACHE")          # a pickle of the runs: re-runs only what it lacks
    res = {}
    if cache and os.path.exists(cache):
        import pickle
        with open(cache, "rb") as fh:
            res = pickle.load(fh)
    res = compute(res)
    if cache:
        import pickle
        with open(cache, "wb") as fh:
            pickle.dump(res, fh)
    parts = tables(res)
    text = "\n\n".join(f"<!-- table:{k} -->\n{v}\n<!-- /table:{k} -->" for k, v in parts)
    print(text)
    if "--check" in sys.argv:
        with open(os.path.join(HERE, "README.md")) as fh:
            doc = fh.read()
        bad = [k for k, v in parts if f"<!-- table:{k} -->\n{v}\n<!-- /table:{k} -->" not in doc]
        print("\ncheck:", "README.md holds every table" if not bad else "DIFFER: " + ", ".join(bad))
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
