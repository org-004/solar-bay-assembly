"""Run 162: run 161's entry script (docs/rover-entry-time/entry161.py on org/161-the-entry-s-time-how-fast)
re-run at the steering rate run 162 found buildable from published parts: 180 deg/s (steer162.py, report).
Changes from 161: STEER_RATE 30 -> 180; the lever table's rate rows are 15/30/60/90/240 deg/s and a row
without pre-steer at rest (P["presteer"]); nothing else.
python3 -I entry162.py      (stdlib only; prints every table; output162.txt is its output)

Run 161's docstring:
Units SI. Basis of inputs: pub (URL in report) / der (derived, run named) / ours (assumed).

Frame: row line along Y at X = 0, aisle on +X. The rover ends at (0, 0) heading +Y, toward the placed
bay. psi = heading measured from +Y, positive turning toward -X (left). Heights h are of the carried
tube's axis over its seated axis (pile at nominal height).
Model: counter-phase four-wheel steer, centre moves along the body axis, curvature 2 tan(delta)/WB.
Path family: delta(s) piecewise linear (clothoid-like ramps at dDelta/ds = k), a stationary
pre-steer at the start, symmetric S (ramp, arc, reversal, arc, ramp), straight, stop.
Speed: time-optimal (forward/backward pass) under v_max, a_max, steering rate (v <= w/k on ramps),
lateral acceleration (tip). Sway: single-DOF modes, base-excited, exact discretisation.
C16: plan or vertical clearance (the larger) after path error, pile tolerance and sway, >= 50 mm.
"""
import math

g = 9.81
# ---------------- inputs (basis in the report's input table) ----------------
WB, TRACK = 4.60, 1.10                 # der 140
BODY_L, SWEEP_W = 5.20, 1.60           # der 140 (body, tyres at lock)
LOCK_DEG = 35.0                        # ours 140
D_140 = 1.027                          # der 140: start offset, body beside the pile band (C_PLAN 0.15)
PILE_HALF, PILE_TOL_XY, PATH_ERR, C16 = 0.075, 0.05, 0.10, 0.05
D_START = SWEEP_W / 2 + PILE_HALF + PILE_TOL_XY + PATH_ERR + C16   # der: start offset that keeps C16 to the piles (1.075)
SECTION, HALF_W = 10.616, 1.191        # der 140 / parts.md
RAIL_Y = [0.160 + 1.144 * k for k in range(10)]
R_TUBE, STRAP_B, MOD_UNDER, MOD_TOP, NECK_R, NECK_L = 0.062, -0.095, 0.124, 0.154, 0.059, 0.100
SADDLE_TOP = -R_TUBE + 0.10            # der 140 (0.038 over the seated axis)
SADDLE_HALF = 0.125                    # ours: saddle + pile plan envelope half-size
PILE_HALF = 0.075                      # der 140
PILE_TOL_XY, PILE_TOL_Z = 0.05, 0.02   # der 140
PATH_ERR = 0.10                        # ours 140: rover path / stopping error
C16 = 0.05                             # owner, constraints.md
H_ENTRY = 0.319                        # der 140: entry raise over the seated axis
H_HANDOVER = R_TUBE + SADDLE_TOP + PILE_TOL_Z + C16 + 0.010   # tube bottom 50 mm over saddle B (+10 mm sway allowance)
G_END = NECK_L + C16 + PATH_ERR + 0.010   # plain end 0.26 m behind the placed shoulder (neck tip + 50 + 100 + 10 sway)
GCR_PITCH = 2.382 / 0.40               # next rows at GCR 0.40 (140's design case)
H_ROLL = 1.5                           # ours: bay axis over the roll centre (pile 1.1 m entry, lower = more roll)
R_ACC = 0.001                          # ours: residual sway the next phase accepts (1 mm at the bay)
MAST_V, MAST_A = 0.20, 1.0             # der 158
V_FIELD, A_FIELD = 1.0, 1.0            # der 099
STEER_RATE = 180.0                     # der 162: buildable from published parts (161: 30, ours)
TYRES = {150: (0.96, 2.20, 0.14), 300: (1.27, 3.05, 0.10), 500: (1.50, 3.82, 0.05)}  # across, along Hz (der 158/160); zeta (pub 128)
BOUNCE_300, F_BEND, Z_BEND = 3.94, 6.40, 0.02   # der 160 / der 099 / ours
H_EXIT_LOWER = 0.033                   # der 140: release height minus exit height

# ---------------- tip (run 100's criterion, split form, as run 140) ----------------
SLOPE = math.degrees(math.atan(0.15)); A_X = A_Z = 2.0
M_ROVER, H_ROVER, M_GRIP = 1500.0, 0.45, 450.0
BAY_CG = (291.6 * (0.124 + 0.015) + 23.5 * 0.08) / 410.3
def stab_split(ms, e, beta, dyn, a_all=0.0):
    b = math.radians(beta); rest = over = 0.0
    for m, y, z, pay in ms:
        gz = g * math.cos(b) + (A_Z if (dyn and pay) else 0.0)
        gy = g * math.sin(b) + (A_X if (dyn and pay) else 0.0) + a_all
        lev = e - y
        if lev >= 0: rest += m * gz * lev
        else: over += m * gz * (-lev)
        over += m * gy * z
    return rest / over
def roll_angle(ms, beta, dyn, k, T, a_all=0.0):
    phi = 0.0
    for _ in range(8):
        bb = math.radians(beta + phi)
        mom = sum(m * (y * (g * math.cos(bb) + (A_Z if dyn and p else 0)) + z * (g * math.sin(bb) + (A_X if dyn and p else 0) + a_all)) for m, y, z, p in ms)
        kz = k * T * T - sum(m * g * z for m, y, z, p in ms)
        phi = math.degrees(mom / kz)
    return phi
TIP_MS = [(M_ROVER, 0.0, H_ROVER + 0.05, False), (M_GRIP, 0.245, 1.888 + MOD_TOP + PILE_TOL_Z + C16 - STRAP_B + BAY_CG, True)]
def tip_ratio(a_lat, k=100e3):
    return stab_split(TIP_MS, TRACK / 2, SLOPE + roll_angle(TIP_MS, SLOPE, True, k, TRACK, a_lat), True, a_lat)
def tip_alat_max(lim=1.33):
    lo, hi = 0.0, 10.0
    for _ in range(60):
        m = (lo + hi) / 2
        if tip_ratio(m) >= lim: lo = m
        else: hi = m
    return lo
A_LAT_TIP = tip_alat_max()

# ---------------- path ----------------
def kappa(d): return 2.0 * math.tan(d) / WB

def ramp_tf(d0, d1, k, n=60):
    """local transform (forward, left, dpsi) of a ramp delta d0 -> d1 at |d delta/ds| = k"""
    L = abs(d1 - d0) / k; f = l = p = 0.0
    if L == 0: return 0.0, 0.0, 0.0
    ds = L / n
    for i in range(n):
        d = d0 + (d1 - d0) * (i + 0.5) / n
        kp = kappa(d)
        pm = p + kp * ds / 2
        f += math.cos(pm) * ds; l += math.sin(pm) * ds; p += kp * ds
    return f, l, p
def arc_tf(kp, L):
    if abs(kp) < 1e-12: return L, 0.0, 0.0
    return math.sin(kp * L) / kp, (1 - math.cos(kp * L)) / kp, kp * L
def compose(state, tf):
    x, y, p = state; f, l, dp = tf
    return (x - f * math.sin(p) - l * math.cos(p), y + f * math.cos(p) - l * math.sin(p), p + dp)

def design_S(dp, d0, k):
    """solve the first hold s1 so the S moves D_START left and ends in line; returns pieces or None"""
    kp = kappa(dp)
    r1 = ramp_tf(d0, dp, k); rm1 = ramp_tf(dp, 0.0, k); rm2 = ramp_tf(0.0, -dp, k); r3 = ramp_tf(-dp, 0.0, k)
    # heading: r1 + kp s1 + rm1 = -(rm2 + (-kp) s2 + r3)  ->  s2 = s1 + (r1 + rm1 + rm2 + r3)/kp
    dpsi = r1[2] + rm1[2] + rm2[2] + r3[2]
    def run(s1):
        s2 = s1 + dpsi / kp
        st = (D_START, 0.0, 0.0)
        for tf in (r1, arc_tf(kp, s1), rm1, rm2, arc_tf(-kp, s2), r3):
            st = compose(st, tf)
        return st, s2
    lo = max(0.0, -dpsi / kp)
    st, _ = run(lo)
    if st[0] < 0: return None             # overshoots D even with no hold
    hi = lo + 20.0
    for _ in range(50):
        m = (lo + hi) / 2
        if run(m)[0][0] > 0: lo = m
        else: hi = m
    s1 = (lo + hi) / 2; s2 = s1 + dpsi / kp
    return [("ramp", d0, dp, k), ("arc", dp, s1), ("ramp", dp, -dp, k), ("arc", -dp, s2), ("ramp", -dp, 0.0, k)]

def sample(pieces, l_str, ds=0.01):
    """samples (s, x, y, psi, delta, kappa, vlim_term, seg) from the start; last pose shifted to (0,0)"""
    out = []; x, y, p, s = D_START, 0.0, 0.0, 0.0
    segs = []
    pcs = pieces + [("arc", 0.0, l_str)]
    names = ["ramp-in", "arc 1", "reversal", "arc 2", "ramp-out", "straight"] if len(pieces) == 5 else None
    for j, pc in enumerate(pcs):
        if pc[0] == "ramp":
            _, d0, d1, k = pc; L = abs(d1 - d0) / k
        else:
            _, d0, L = pc; d1 = d0; k = 0.0
        n = max(1, int(math.ceil(L / ds)))
        h = L / n
        nm = names[j] if names else pc[0]
        for i in range(n):
            dm = d0 + (d1 - d0) * (i + 0.5) / n
            kp = kappa(dm)
            out.append((s, x, y, p, dm, kp, k, nm))
            pm = p + kp * h / 2
            x -= h * math.sin(pm); y += h * math.cos(pm); p += kp * h; s += h
    out.append((s, x, y, p, 0.0, 0.0, 0.0, names[-1] if names else "straight"))
    xe, ye = x, y
    return [(a, b - xe, c - ye, d, e, f, k, nm) for a, b, c, d, e, f, k, nm in out]

def time_param(smp, P, v0=0.0, stops=()):
    """forward/backward pass. stops: indices where v must be 0. returns t, v, term per sample"""
    w = math.radians(P["steer"])
    n = len(smp); vl = []; term = []
    for i, (s, x, y, p, d, kp, k, nm) in enumerate(smp):
        c = [(P["vmax"], "field speed")]
        if k > 0: c.append((w / k, "steering rate"))
        if abs(kp) > 1e-9: c.append((math.sqrt(P["alat"] / abs(kp)), "tip (lateral accel.)"))
        v, t = min(c); vl.append(v); term.append(t)
    vl = [vl[0]] + [min(vl[i], vl[i - 1]) for i in range(1, n)]     # a limit holds over its whole interval
    term = [term[0]] + [term[i] if vl[i] == vl[i] and term[i] == term[i] and min(vl[i], vl[i-1]) == vl[i] else term[i - 1] for i in range(1, n)]
    for i in stops: vl[i] = 0.0
    vl[0] = min(vl[0], v0); vl[-1] = 0.0
    a = P["amax"]; v = vl[:]
    for i in range(1, n):
        ds = smp[i][0] - smp[i - 1][0]
        v[i] = min(v[i], math.sqrt(v[i - 1] ** 2 + 2 * a * ds))
    for i in range(n - 2, -1, -1):
        ds = smp[i + 1][0] - smp[i][0]
        v[i] = min(v[i], math.sqrt(v[i + 1] ** 2 + 2 * a * ds))
    t = [0.0]
    for i in range(1, n):
        ds = smp[i][0] - smp[i - 1][0]
        t.append(t[-1] + (2 * ds / (v[i] + v[i - 1]) if v[i] + v[i - 1] > 1e-9 else 0.0))
    bind = [term[i] if v[i] >= vl[i] - 1e-6 else "acceleration" for i in range(n)]
    return t, v, bind

# ---------------- motion on a time grid ----------------
DT = 0.01
def mast_profile(h0, h1, vm, am):
    """trapezoid: returns duration and h(tau), hdd(tau)"""
    D = abs(h1 - h0); sg = -1.0 if h1 < h0 else 1.0
    if D == 0: return 0.0, (lambda t: h0), (lambda t: 0.0)
    ta = vm / am
    if am * ta * ta >= D: ta = math.sqrt(D / am); tc = 0.0; vp = am * ta
    else: tc = (D - am * ta * ta) / vm; vp = vm
    T = 2 * ta + tc
    def h(t):
        if t <= 0: return h0
        if t >= T: return h1
        if t < ta: d = 0.5 * am * t * t
        elif t < ta + tc: d = 0.5 * am * ta * ta + vp * (t - ta)
        else: r = T - t; d = D - 0.5 * am * r * r
        return h0 + sg * d
    def hdd(t):
        if t <= 0 or t >= T: return 0.0
        if t < ta: return sg * am
        if t < ta + tc: return 0.0
        return -sg * am
    return T, h, hdd

class Mode:
    def __init__(s, f, z):
        s.w = 2 * math.pi * f; s.z = z; wd = s.w * math.sqrt(1 - z * z); s.wd = wd
        e = math.exp(-z * s.w * DT); c, sn = math.cos(wd * DT), math.sin(wd * DT)
        zw = z * s.w
        # homogeneous transition for x'' + 2 z w x' + w^2 x = 0
        s.a11 = e * (c + zw / wd * sn); s.a12 = e * sn / wd
        s.a21 = -e * s.w * s.w / wd * sn; s.a22 = e * (c - zw / wd * sn)
        # particular for constant forcing u (x'' + ... = u): x_p = u/w^2
        s.b1 = (1 - s.a11) / (s.w * s.w); s.b2 = -s.a21 / (s.w * s.w)
    def run(s, u):
        x = v = 0.0; xs = []
        for ui in u:
            xs.append(x)
            x, v = s.a11 * x + s.a12 * v + s.b1 * ui, s.a21 * x + s.a22 * v + s.b2 * ui
        return xs, (x, v)
    def env(s, st):
        x, v = st
        return math.hypot(x, (v + s.z * s.w * x) / s.wd)
    def wait(s, st):
        A = s.env(st)
        return 0.0 if A <= R_ACC else math.log(A / R_ACC) / (s.z * s.w)

def interp_path(smp, tt, t_s):
    """pose and kinematics at time t_s along the time-parameterised samples"""
    import bisect
    i = bisect.bisect_right(tt, t_s) - 1
    i = max(0, min(i, len(smp) - 2))
    t0, t1 = tt[i], tt[i + 1]
    f = 0.0 if t1 <= t0 else min(1.0, max(0.0, (t_s - t0) / (t1 - t0)))
    a, b = smp[i], smp[i + 1]
    return (a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2]), a[3] + f * (b[3] - a[3]), a[5])

# ---------------- geometry for C16 ----------------
def rect(cx, cy, psi, xl, xh, yl, yh):
    c, s = math.cos(psi), math.sin(psi)
    return [(cx + px * c - py * s, cy + px * s + py * c) for px, py in ((xl, yl), (xh, yl), (xh, yh), (xl, yh))]
def axrect(xl, xh, yl, yh): return [(xl, yl), (xh, yl), (xh, yh), (xl, yh)]
def _seg_pt(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)
def _overlap(P, Q):
    for poly in (P, Q):
        n = len(poly)
        for i in range(n):
            ex, ey = poly[(i + 1) % n][0] - poly[i][0], poly[(i + 1) % n][1] - poly[i][1]
            nx, ny = -ey, ex
            a = [nx * x + ny * y for x, y in P]; b = [nx * x + ny * y for x, y in Q]
            if max(a) < min(b) or max(b) < min(a): return False
    return True
def pdist(P, Q):
    gx = max(min(x for x, _ in Q) - max(x for x, _ in P), min(x for x, _ in P) - max(x for x, _ in Q))
    gy = max(min(y for _, y in Q) - max(y for _, y in P), min(y for _, y in P) - max(y for _, y in Q))
    gb = math.hypot(max(gx, 0.0), max(gy, 0.0))
    if gb > 0.5: return gb                      # lower bound, far from binding
    if _overlap(P, Q): return -1.0
    d = 1e9
    for A, B in ((P, Q), (Q, P)):
        for p in A:
            for i in range(len(B)):
                d = min(d, _seg_pt(p, B[i], B[(i + 1) % len(B)]))
    return d

PILE_B_BACK = 0.5                       # ours (field model): pile B 0.5 m before the carried bay's far joint
def world(g_end):
    ysh = 5.308 + g_end                     # placed bay's shoulder (its tube end)
    yb = ysh - SECTION + PILE_B_BACK
    return dict(
        placed=(axrect(-HALF_W, HALF_W, ysh, ysh + SECTION), MOD_TOP),
        neck=(axrect(-NECK_R, NECK_R, ysh - NECK_L, ysh), NECK_R),
        pileA=axrect(-PILE_HALF, PILE_HALF, ysh + 0.5 - PILE_HALF, ysh + 0.5 + PILE_HALF),
        pileB=axrect(-PILE_HALF, PILE_HALF, yb - PILE_HALF, yb + PILE_HALF),
        saddleB=(axrect(-SADDLE_HALF, SADDLE_HALF, yb - SADDLE_HALF, yb + SADDLE_HALF), SADDLE_TOP))

def clearances(x, y, p, h, sh, sv_c, sv_e, W):
    """C16 clearance (m) per pair at one pose; sh horizontal sway, sv_c / sv_e vertical sway at the
    tube centreline / at the bay's edge. returns dict name -> clearance"""
    psi = p  # body x local = left? local frame: lateral x, forward y; heading psi rotates +Y toward -X
    r = {}
    body = rect(x, y, psi, -SWEEP_W / 2, SWEEP_W / 2, -BODY_L / 2, BODY_L / 2)
    for nm in (("pileA", "pileB") if PILES else ()):
        d = pdist(body, W[nm]); r["body-" + nm] = (d if d >= 0 else -1.0) - PATH_ERR - PILE_TOL_XY
    bay = rect(x, y, psi, -HALF_W, HALF_W, -5.308, 5.308)
    tube = rect(x, y, psi, -R_TUBE, R_TUBE, -5.308 - NECK_L, 5.308)
    ears = [rect(x, y, psi, -0.08, 0.08, 5.308 - ry - 0.05, 5.308 - ry + 0.05) for ry in RAIL_Y]
    for nm in ("placed", "neck"):
        poly, top = W[nm]
        for cn, cp, bot, sv in (("bay", [bay], MOD_UNDER, sv_e), ("tube", [tube], -R_TUBE, sv_c), ("ears", ears, STRAP_B, sv_c)):
            dpl = min(pdist(q, poly) for q in cp)
            plan = (dpl - PATH_ERR - sh) if dpl >= 0 else -1.0
            vert = (h + bot) - (top + PILE_TOL_Z) - sv
            r[cn + "-" + nm] = max(plan, vert)
    poly, top = W["saddleB"]
    for cn, cp, bot in (("tube", [tube], -R_TUBE), ("ears", ears, STRAP_B)):
        dpl = min(pdist(q, poly) for q in cp)
        plan = (dpl - PATH_ERR - PILE_TOL_XY - sh) if dpl >= 0 else -1.0
        vert = (h + bot) - (top + PILE_TOL_Z) - sv_c
        r[cn + "-saddleB"] = max(plan, vert)
    xs = [q[0] for q in bay]
    edge = GCR_PITCH - HALF_W
    r["bay-next row"] = min(edge - max(xs), edge + min(xs)) - PATH_ERR - sh
    return r

# ---------------- one entry: path + speed + masts + sway + C16 ----------------
def simulate(smp, P, mode, lower_start=None, dwell0=0.0, stops=(), v0=0.0, h0=H_ENTRY, h1=H_HANDOVER,
             g_end=G_END, check=True, shape=False, dwell_at=()):
    """mode 'serial': lower after the stop; 'overlap': lower from lower_start (s after the clock start).
    dwell_at: list of (sample index, seconds) stationary steering waits inside the path."""
    tt, vv, bind = time_param(smp, P, v0, stops)
    # insert stationary dwells (steering at rest): shift times after each dwell index
    tt = tt[:]
    shift = [0.0] * len(tt)
    for idx, sec in dwell_at:
        for i in range(idx, len(tt)): shift[i] += sec
    tt = [dwell0 + tt[i] + shift[i] for i in range(len(tt))]
    dwin = [0.0] * len(tt)
    for idx, sec in dwell_at: dwin[idx] += sec
    t_drive = tt[-1]
    f_ac, f_al, z_t = P["tyre"]
    T_l, hf, hdd = mast_profile(h0, h1, P["mast_v"], MAST_A)
    if mode == "serial": t_l0 = t_drive
    else: t_l0 = lower_start
    t_move = max(t_drive, t_l0 + T_l)
    N = int(t_move / DT) + 2
    ts = [i * DT for i in range(N)]
    # longitudinal position s(t), with optional ZV shaping on the along mode
    import bisect
    sarr = [r[0] for r in smp]
    def s_at(t):
        if t <= tt[0]: return 0.0
        if t >= tt[-1]: return sarr[-1]
        i = bisect.bisect_right(tt, t) - 1
        t0, t1 = tt[i], tt[i + 1]
        if t1 <= t0: return sarr[i + 1]
        # constant accel between samples
        v0_, v1_ = vv[i], vv[i + 1]; dtt = t1 - t0 - dwin[i]; tau = t - t0 - dwin[i]
        if tau <= 0: return sarr[i]
        if dtt <= 0: return sarr[i + 1]
        a = (v1_ - v0_) / dtt
        return sarr[i] + v0_ * tau + 0.5 * a * tau * tau
    sa = [s_at(t) for t in ts]
    if shape:
        Tz = 0.5 / f_al; K = math.exp(-z_t * math.pi / math.sqrt(1 - z_t ** 2)); A1, A2 = 1 / (1 + K), K / (1 + K)
        nsh = int(round(Tz / DT)); extra = nsh + 1
        ts = [i * DT for i in range(N + extra)]; sa = sa + [sa[-1]] * extra
        sa = [A1 * sa[i] + A2 * (sa[i - nsh] if i >= nsh else 0.0) for i in range(len(sa))]
        N = len(ts); t_move += nsh * DT
        if mode == "serial": t_l0 = t_l0 + nsh * DT
    # kinematics
    vs = [0.0] + [(sa[i] - sa[i - 1]) / DT for i in range(1, N)]
    al = [0.0] + [(vs[i] - vs[i - 1]) / DT for i in range(1, N)]
    kap = []; idx = 0
    for sv_ in sa:
        while idx < len(sarr) - 2 and sarr[idx + 1] <= sv_: idx += 1
        kap.append(smp[idx][5])
    alat = [vs[i] ** 2 * kap[i] for i in range(N)]
    hh = [hf(t - t_l0) for t in ts]; hz = [hdd(t - t_l0) for t in ts]
    # steering rate actually used
    sr = 0.0; idx = 0
    for i in range(N):
        while idx < len(sarr) - 2 and sarr[idx + 1] <= sa[i]: idx += 1
        sr = max(sr, smp[idx][6] * vs[i])
    m_ac, m_al = Mode(f_ac, z_t), Mode(f_al, z_t)
    m_bo, m_be = Mode(P["bounce"], z_t), Mode(F_BEND, Z_BEND)
    u_ac, e_ac = m_ac.run([-a for a in alat])
    u_al, e_al = m_al.run([-a for a in al])
    u_bo, e_bo = m_bo.run([-a for a in hz])
    u_be, e_be = m_be.run([-a for a in hz])
    waits = {"across %.2f Hz" % f_ac: m_ac.wait(e_ac), "along %.2f Hz" % f_al: m_al.wait(e_al),
             "bounce %.2f Hz" % P["bounce"]: m_bo.wait(e_bo), "bay bending 6.40 Hz": m_be.wait(e_be)}
    wk = max(waits, key=waits.get); t_settle = waits[wk]
    res = dict(t_drive=t_drive, t_move=t_move, T_lower=T_l, t_l0=t_l0, t_settle=t_settle, settle_mode=wk,
               total=t_move + t_settle, alat_max=max(abs(a) for a in alat), steer_used=math.degrees(sr),
               sway_ac=max(abs(u) for u in u_ac), sway_al=max(abs(u) for u in u_al),
               sway_v=max(abs(u_bo[i]) + abs(u_be[i]) for i in range(N)),
               vmax=max(vs), tt=tt, vv=vv, bind=bind, smp=smp)
    res["tip_min"] = tip_ratio(res["alat_max"])
    if check:
        W = world(g_end); worst = (9.0, "", 0.0); per = {}
        step = 4
        for i in list(range(0, N, step)) + [N - 1]:
            s_ = sa[i]
            j = min(bisect.bisect_right(sarr, s_) - 1, len(smp) - 2); j = max(j, 0)
            a, b = smp[j], smp[j + 1]
            f = 0.0 if b[0] <= a[0] else (s_ - a[0]) / (b[0] - a[0])
            x = a[1] + f * (b[1] - a[1]); y = a[2] + f * (b[2] - a[2]); p = a[3] + f * (b[3] - a[3])
            sh = abs(u_ac[i]) + abs(u_al[i]); svc = abs(u_bo[i]) + abs(u_be[i]) + abs(u_ac[i]) * 0.08 / H_ROLL
            sve = abs(u_bo[i]) + abs(u_be[i]) + abs(u_ac[i]) * HALF_W / H_ROLL
            for k_, c in clearances(x, y, p, hh[i], sh, svc, sve, W).items():
                if c < per.get(k_, (9.0,))[0]: per[k_] = (c, ts[i])
                if c < worst[0]: worst = (c, k_, ts[i])
        res["c16"] = worst; res["c16_per"] = per
    return res

# ---------------- the optimiser ----------------
def base_params(**kw):
    P = dict(vmax=V_FIELD, amax=A_FIELD, steer=STEER_RATE, lock=LOCK_DEG, mast_v=MAST_V, tyre=TYRES[300],
             bounce=BOUNCE_300, alat=A_LAT_TIP, v0=0.0, presteer=True)
    P.update(kw); return P

def candidates(P, l_strs=(0.0, 0.3)):
    w = math.radians(P["steer"]); out = []
    lock = math.radians(P["lock"])
    dps = [lock * f for f in (0.45, 0.55, 0.65, 0.75, 0.85, 1.0)]
    vrs = [0.15, 0.25, 0.35, 0.5, 0.7, 1.0, 1.4, 2.0]
    for dp in dps:
        for vr in vrs:
            if vr > P["vmax"] * 1.001 and vr != vrs[0]: continue
            k = w / vr
            for fr in ((0.0, 0.5, 1.0) if P["v0"] == 0 and P["presteer"] else (0.0,)):
                pcs = design_S(dp, dp * fr, k)
                if pcs is None: continue
                for ls in l_strs:
                    out.append((dp, fr, vr, ls, pcs))
    return out

PILES = True
def body_pile_ok(smp, g_end=G_END):
    if not PILES: return True
    W = world(g_end)
    for i in range(0, len(smp), 3):
        _, x, y, p = smp[i][:4]
        body = rect(x, y, p, -SWEEP_W / 2, SWEEP_W / 2, -BODY_L / 2, BODY_L / 2)
        for nm in ("pileA", "pileB"):
            d = pdist(body, W[nm])
            if d < 0 or d - PATH_ERR - PILE_TOL_XY < C16 - 1e-4: return False
    return True

def quick_time(smp, P, dwell0):
    tt, vv, _ = time_param(smp, P, P["v0"]); return tt[-1] + dwell0

def optimise(P, mode, n_full=10, check=True, refine=True):
    w = math.radians(P["steer"])
    def evaluate(cands):
        q = []
        for dp, fr, vr, ls, pcs in cands:
            smp = sample(pcs, ls, ds=0.02)
            if not body_pile_ok(smp): continue
            q.append((quick_time(smp, P, dp * fr / w), dp, fr, vr, ls, pcs))
        q.sort(key=lambda r: r[0])
        best = None; pool = []
        for qt, dp, fr, vr, ls, pcs in q[:n_full]:
            smp = sample(pcs, ls)
            for shape in (False, True):
                if mode == "serial":
                    r = simulate(smp, P, "serial", dwell0=dp * fr / w, v0=P["v0"], check=False, shape=shape)
                    opts = [r]
                else:
                    r0 = simulate(smp, P, "serial", dwell0=dp * fr / w, v0=P["v0"], check=False, shape=shape)
                    td, Tl = r0["t_drive"], r0["T_lower"]
                    opts = []
                    for frac in (0.0, 0.5, 1.0):
                        ls0 = max(0.0, td - Tl) * frac
                        opts.append(simulate(smp, P, "overlap", lower_start=ls0, dwell0=dp * fr / w, v0=P["v0"], check=False, shape=shape))
                for r in opts:
                    if r["steer_used"] > P["steer"] * 1.03: continue
                    if r["tip_min"] < 1.33: continue
                    r.update(dp=dp, fr=fr, vr=vr, ls=ls, shape=shape, smp_=smp)
                    pool.append(r)
        pool.sort(key=lambda r: r["total"])
        why = "no path of the family keeps the body 50 mm from piles A/B" if not q else "steering rate or tip" if not pool else None
        for r in pool:
            if not check: return r
            rc = simulate(r["smp_"], P, mode, lower_start=r["t_l0"] if mode != "serial" else None, dwell0=r["dp"] * r["fr"] / w,
                          v0=P["v0"], check=True, shape=r["shape"])
            if mode != "serial" and r["shape"]: pass
            if rc["c16"][0] >= C16 - 1e-4:
                rc.update(dp=r["dp"], fr=r["fr"], vr=r["vr"], ls=r["ls"], shape=r["shape"]); return rc
            if why is None: why = "C16: %s %.0f mm" % (rc["c16"][1], 1e3 * rc["c16"][0])
        return {"fail": why}
    best = evaluate(candidates(P))
    if "fail" in best: return best
    if refine:
        lock = math.radians(P["lock"]); cands = []
        for ddp in (-0.06, -0.03, 0.0, 0.03, 0.06):
            dp = min(lock, max(0.1, best["dp"] + ddp))
            for fvr in (0.8, 0.9, 1.0, 1.1, 1.25):
                vr = best["vr"] * fvr; k = w / vr
                for fr in sorted(set([0.0, best["fr"], min(1.0, best["fr"] + 0.25), max(0.0, best["fr"] - 0.25)])) if P["v0"] == 0 and P["presteer"] else (0.0,):
                    pcs = design_S(dp, dp * fr, k)
                    if pcs is None: continue
                    for ls in (best["ls"],):
                        cands.append((dp, fr, vr, ls, pcs))
        b2 = evaluate(cands)
        if "fail" not in b2 and b2["total"] < best["total"]: best = b2
    return best

# ---------------- 140's entry, timed the same way ----------------
def ref140(P, literal=True, instant=False):
    global D_START
    Dsave = D_START
    if literal: D_START = D_140
    R = (WB / 2) / math.tan(math.radians(LOCK_DEG)); kp = 1 / R
    lo, hi = 0.0, math.pi / 2
    for _ in range(80):
        th = (lo + hi) / 2
        if 2 * R * (1 - math.cos(th)) < D_START: lo = th
        else: hi = th
    L = R * th
    dlock = math.radians(LOCK_DEG)
    home = 0.40 if literal else 0.40 - G_END
    pcs = [("arc", dlock, L), ("arc", -dlock, L)]
    smp = sample(pcs, 0.0, ds=0.005)
    mid = min(range(len(smp)), key=lambda i: abs(smp[i][0] - L))
    Pq = dict(P); Pq["vmax"] = 0.5
    w = math.radians(P["steer"])
    dw = 0.0 if instant else 1.0 / w
    r_s = simulate(smp, Pq, "serial", dwell0=dlock * dw, stops=(mid,), dwell_at=((mid, 2 * dlock * dw),),
                   h0=H_ENTRY, h1=H_ENTRY, check=False)
    t_S = r_s["t_drive"] + dlock * dw          # + steer back to straight at rest
    h_end = 0.0 if literal else H_HANDOVER
    T_l, _, _ = mast_profile(H_ENTRY, h_end, P["mast_v"], MAST_A)
    t_home = home / 0.5 + 0.5 / P["amax"] if home >= 0.25 / P["amax"] else 2 * math.sqrt(home / P["amax"])
    D_START = Dsave
    return dict(t_S=t_S, t_lower=T_l, t_home=t_home, total=t_S + T_l + t_home, theta=math.degrees(th), path=2 * L,
                steer_wait=0.0 if instant else 4 * dlock / w, alat=0.25 / R)

def segs(r):
    """time and binding term per path segment (from the time-parameterised samples)"""
    smp, tt, bind = r["smp"], r["tt"], r["bind"]
    out = {}; order = []
    for i in range(len(smp) - 1):
        nm = smp[i][7]; dt = tt[i + 1] - tt[i]
        if nm not in out: out[nm] = {}; order.append(nm)
        out[nm][bind[i]] = out[nm].get(bind[i], 0.0) + dt
    return [(nm, sum(out[nm].values()), max(out[nm], key=out[nm].get)) for nm in order]

def show(lab, r, P):
    w = math.radians(P["steer"])
    print(f"\n{lab}: TOTAL {r['total']:.2f} s  (drive {r['t_drive']:.2f}, motion end {r['t_move']:.2f}, settle {r['t_settle']:.2f} on {r['settle_mode']})")
    print(f"  path: peak steer {math.degrees(r['dp']):.1f} deg (R {WB/2/math.tan(r['dp']):.2f} m), pre-steer at rest {100*r['fr']:.0f} %,"
          f" ramp speed w/k {r['vr']:.2f} m/s, end straight {r['ls']:.2f} m, ZV shaping on along mode: {r['shape']}; path {r['smp'][-1][0]:.2f} m")
    print(f"  {'segment':22s} {'time s':>7s}  binding term")
    if r["fr"] > 0: print(f"  {'pre-steer at rest':22s} {r['dp']*r['fr']/w:7.2f}  steering rate {P['steer']:.0f} deg/s")
    for nm, t, b in segs(r):
        print(f"  {nm:22s} {t:7.2f}  {b}")
    if r["shape"]: print(f"  {'ZV delay (along)':22s} {0.5/P['tyre'][1]:7.2f}  along mode period / 2")
    lo_end = r["t_l0"] + r["T_lower"]
    ovl = max(0.0, min(r["t_drive"], lo_end) - r["t_l0"])
    print(f"  {'lower %.3f m' % (H_ENTRY - H_HANDOVER):22s} {r['T_lower']:7.2f}  mast {P['mast_v']:.2f} m/s, {MAST_A} m/s^2; starts {r['t_l0']:.2f} s, {ovl:.2f} s of it while driving")
    print(f"  {'settle':22s} {r['t_settle']:7.2f}  {r['settle_mode']} to {R_ACC*1e3:.0f} mm (zeta {P['tyre'][2]}, bending 0.02)")
    print(f"  peaks: v {r['vmax']:.2f} m/s, lateral accel {r['alat_max']:.3f} m/s^2 (tip limit {P['alat']:.2f}), steering rate used {r['steer_used']:.1f} deg/s;"
          f" sway across {1e3*r['sway_ac']:.1f} mm, along {1e3*r['sway_al']:.1f} mm, vertical {1e3*r['sway_v']:.1f} mm; tip ratio min {r['tip_min']:.2f} (>= 1.33)")
    if "c16" in r:
        c, k_, t = r["c16"]
        print(f"  C16 least clearance incl. sway, path error, pile tolerance: {1e3*c:.1f} mm ({k_}, t {t:.2f} s); >= 50: {c >= C16 - 1e-4}")
        tight = sorted(r["c16_per"].items(), key=lambda kv: kv[1][0])[:4]
        print("   next tightest: " + "; ".join(f"{k} {1e3*v[0]:.0f} mm" for k, v in tight[1:]))

if __name__ == "__main__":
    P0 = base_params()
    print("== inputs ==")
    print(f"lock {LOCK_DEG} deg -> R {WB/2/math.tan(math.radians(LOCK_DEG)):.3f} m; steering rate {STEER_RATE} deg/s (ours); field {V_FIELD} m/s, {A_FIELD} m/s^2 (der 099)")
    print(f"tip: split form, 15 % cross slope, 2 m/s^2 on the bay, tyres 100 kN/m, pile 1.8, side-shift 0.245: ratio {tip_ratio(0):.2f} at rest;"
          f" lateral accel for 1.33: {A_LAT_TIP:.2f} m/s^2")
    print(f"start offset D {D_START:.3f} m; hand-over: plain end {G_END:.2f} m behind the placed shoulder ({G_END-NECK_L:.2f} m from the neck tip),"
          f" tube axis {H_HANDOVER:.3f} m over seated (tube bottom 50 mm + 20 tol + 10 sway over saddle B); lowering {H_ENTRY-H_HANDOVER:.3f} m")

    print(f"start offset: 140's {D_140} m keeps 150 mm to the pile band; with C16 on top of 140's 50 mm pile and 100 mm path budget it is {D_START:.3f} m")
    print("\n== reference: run 140's entry (two pure arcs at lock, 0.5 m/s, stop to steer at each curvature jump; serial) ==")
    for lit, lab in ((True, "140 as stated (D 1.027): S, lower 0.319, drive 0.40 home to seated"),
                     (False, "140's order, D %.3f, to this run's hand-over: S" % D_START + ", lower %.3f, drive %.2f" % (H_ENTRY - H_HANDOVER, 0.40 - G_END))):
        for inst in (True, False):
            r = ref140(P0, lit, inst)
            print(f"  {lab}; steering {'instant' if inst else '%.0f deg/s' % STEER_RATE}: S {r['t_S']:.2f} s (th {r['theta']:.1f} deg x2,"
                  f" path {r['path']:.2f} m, steering at rest {r['steer_wait']:.2f} s) + lower {r['t_lower']:.2f} + home {r['t_home']:.2f} = {r['total']:.2f} s")
    print("  (140 as stated ends with the tube at engagement height in saddle B's trough and over the neck: C16 is broken there by design;"
          " that last %.2f m and %.3f m belong to the slide/seat, task 146)" % (G_END, H_HANDOVER))
    REF = ref140(P0, False, False)["total"]

    print("\n== R1: least-time entry, serial (lower after the stop), 300 kN/m ==")
    R1 = optimise(P0, "serial"); show("R1", R1, P0)
    print("\n== R2: least-time entry, lowering overlapped with the driving where C16 holds ==")
    R2 = optimise(P0, "overlap"); show("R2", R2, P0)
    print(f"\nsummary: reference (140's order, this hand-over, {STEER_RATE:.0f} deg/s) {REF:.2f} s; R1 {R1['total']:.2f} s; R2 {R2['total']:.2f} s")

    print("\n== R3: levers (each alone, from R1 / R2 at 300 kN/m) ==")
    print(f"{'lever':44s} {'R1 s':>6s} {'saved':>6s} {'R2 s':>6s} {'saved':>6s}  note")
    rows = [("field speed 2.0 m/s, 1.0 m/s^2 (smoother site)", dict(vmax=2.0)),
            ("field speed 2.0 m/s, 2.0 m/s^2", dict(vmax=2.0, amax=2.0)),
            ("steering rate 15 deg/s", dict(steer=15.0)),
            ("steering rate 30 deg/s (161's, ours)", dict(steer=30.0)),
            ("steering rate 60 deg/s", dict(steer=60.0)),
            ("steering rate 90 deg/s", dict(steer=90.0)),
            ("steering rate 240 deg/s (SHA40A-100 max)", dict(steer=240.0)),
            ("no pre-steer at rest (steer only rolling)", dict(presteer=False)),
            ("steering lock 25 deg (R 4.93)", dict(lock=25.0)),
            ("steering lock 45 deg (R 2.30)", dict(lock=45.0)),
            ("mast speed 0.10 m/s", dict(mast_v=0.10)),
            ("mast speed 0.40 m/s", dict(mast_v=0.40)),
            ("tyres 150 kN/m (0.96/2.20 Hz, zeta 0.14)", dict(tyre=TYRES[150], bounce=BOUNCE_300 * math.sqrt(0.5))),
            ("tyres 500 kN/m (1.50/3.82 Hz, zeta 0.05)", dict(tyre=TYRES[500], bounce=BOUNCE_300 * math.sqrt(500 / 300))),
            ("S entered moving (clock from the S's start)", dict(v0=9.0)),
            ]
    relax = lambda kw: all((k_ == "vmax" and v > V_FIELD) or (k_ == "amax" and v > A_FIELD) or (k_ == "steer" and v > STEER_RATE)
                           or (k_ == "mast_v" and v > MAST_V) or (k_ == "v0") or (k_ == "lock" and v > LOCK_DEG) for k_, v in kw.items())
    for lab, kw in rows:
        P = base_params(**kw)
        a = optimise(P, "serial", n_full=8); b = optimise(P, "overlap", n_full=8)
        if relax(kw):   # the baseline's entry is still allowed: keep the better of the two
            if "fail" in a or a["total"] > R1["total"]: a = R1
            if "fail" in b or b["total"] > R2["total"]: b = R2
        fa = f"{a['total']:6.2f} {R1['total']-a['total']:+6.2f}" if "fail" not in a else "  none       "
        fb = f"{b['total']:6.2f} {R2['total']-b['total']:+6.2f}" if "fail" not in b else "  none       "
        note = ""
        if "fail" in b: note = "infeasible: " + b["fail"]
        else: note = f"R2 path: steer {math.degrees(b['dp']):.0f} deg, ramp v {b['vr']:.2f}, settle {b['t_settle']:.2f} ({b['settle_mode']}), C16 {1e3*b['c16'][0]:.0f} mm, tip {b['tip_min']:.2f}"
        print(f"{lab:44s} {fa} {fb}  {note}")
    # path shape: arc-straight-arc at lock with stops (140's family) vs the clothoid family
    print("\npath shape (140's family: arcs at lock, straight s between, stops to steer, 0.5 m/s -> at the field limits):")
    for s_ in (0.0, 0.5, 1.0):
        R = WB / 2 / math.tan(math.radians(LOCK_DEG)); lo, hi = 0.0, math.pi / 2
        for _ in range(80):
            th = (lo + hi) / 2
            if 2 * R * (1 - math.cos(th)) + s_ * math.sin(th) < D_START: lo = th
            else: hi = th
        L = R * th; dl = math.radians(LOCK_DEG)
        pcs = [("arc", dl, L), ("arc", 0.0, s_), ("arc", -dl, L)]
        smp = sample(pcs, 0.40 - G_END, ds=0.005)
        stops = [min(range(len(smp)), key=lambda i: abs(smp[i][0] - L))]
        if s_ > 0: stops = [min(range(len(smp)), key=lambda i: abs(smp[i][0] - L)), min(range(len(smp)), key=lambda i: abs(smp[i][0] - L - s_))]
        dw = [(stops[0], dl / math.radians(STEER_RATE) * (2 if s_ == 0 else 1))] + ([(stops[1], dl / math.radians(STEER_RATE))] if s_ > 0 else [])
        stops = stops + [min(range(len(smp)), key=lambda i: abs(smp[i][0] - 2 * L - s_))]
        dw.append((stops[-1], dl / math.radians(STEER_RATE)))
        r = simulate(smp, P0, "serial", dwell0=dl / math.radians(STEER_RATE), stops=stops, dwell_at=dw, check=False)
        print(f"  arcs at lock + straight {s_:.1f} m, field limits, stops to steer: drive {r['t_drive']:.2f} s, total serial {r['total']:.2f} s ({r['total']-R1['total']:+.2f} vs R1)")

    print("\n== sensitivities of R1 / R2 to this run's own assumptions (ours) ==")
    def sens(lab):
        a = optimise(P0, "serial", n_full=8); b = optimise(P0, "overlap", n_full=8)
        ta = a.get("total", float("nan")); tb = b.get("total", float("nan"))
        print(f"  {lab:58s} R1 {ta:5.2f} ({ta-R1['total']:+.2f})  R2 {tb:5.2f} ({tb-R2['total']:+.2f})"
              + (f"  path steer {math.degrees(b['dp']):.0f} deg, ramp v {b['vr']:.2f}, settle {b['t_settle']:.2f} {b['settle_mode']}" if "dp" in b else ""))
    R_ACC = 0.0005; sens("residual accepted 0.5 mm (1 mm)")
    R_ACC = 0.002; sens("residual accepted 2 mm (1 mm)")
    R_ACC = 0.001; Z_BEND = 0.05; sens("bay bending damping 0.05 (0.02)")
    Z_BEND = 0.02; PILES = False; sens("piles A/B removed (does the pile gap bind the path?)")
    PILES = True
    # pile B's saddle must sit on bare tube between rail 8 and rail 9's straps (100: not under straps):
    lo_b = SECTION - (RAIL_Y[9] - 0.05 - SADDLE_HALF)
    PILE_B_BACK = lo_b; sens("pile plan: pile B %.2f m before its joint (0.5; nearest bare tube), lever" % lo_b)
    PILE_B_BACK = 0.5

    print("\n== R5: exit (unladen, reverse along the R2 path from seated; lower 0.033 m overlapped; ends stopped in the aisle) ==")
    pcs = design_S(R2["dp"], 0.0, math.radians(STEER_RATE) / R2["vr"])
    fwd = sample(pcs, R2["ls"] + G_END)
    tt, vv, _ = time_param(fwd, P0)
    print(f"  exit drive {tt[-1]:.2f} s over {fwd[-1][0]:.2f} m (same path reversed, no pre-steer, no settle); lowering 0.033 m"
          f" {mast_profile(0, H_EXIT_LOWER, MAST_V, MAST_A)[0]:.2f} s inside it")
    print(f"  entry R2 + exit: {R2['total'] + tt[-1]:.2f} s of rover time per bay outside the placement phases")
