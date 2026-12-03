#!/usr/bin/env python3
"""Run 099: what limits the rover's laden speed with a finished bay on it.

R1 drive, R2 stability, R3 the bay's modes and step response, R4 wind.
Figures from solar-bay-assembly src/bay_hardware.h (9748c3b). Ours = assumed here.
Usage: python3 -I laden_speed.py
"""
import numpy as np
import scipy.linalg as sla

g = 9.81
# ---------------------------------------------------------------- the bay
L = 10.616; TUBE_Q = 8.968; E = 200e9; G = 77e9
D_O, WALL = 0.124, 0.003
I_TUBE = np.pi / 64 * (D_O**4 - (D_O - 2 * WALL)**4)
W_TUBE = I_TUBE / (D_O / 2)
R_M = (D_O - WALL) / 2
J_TUBE = 2 * np.pi * R_M**3 * WALL
A_M = np.pi * R_M**2
EI, GJ = E * I_TUBE, G * J_TUBE
RAILS = [0.160 + 1.144 * k for k in range(10)]
M_RAIL, M_MOD = 2.35, 32.4
MOD_W = 2.382                       # module across the tube
Z_MOD = 0.124 + 0.015               # module mid-plane above the axis
I_MOD_OWN = M_MOD * MOD_W**2 / 12   # about its own centre line (bolt couple)
I_MOD_AX = I_MOD_OWN + M_MOD * Z_MOD**2
BOLT_ARM = 0.400                    # the 400 mm bolt span across the tube
M_BAY = TUBE_Q * L + 10 * M_RAIL + 9 * M_MOD
Z_BAY = (10 * M_RAIL * 0.06 + 9 * M_MOD * Z_MOD) / M_BAY   # CoG above axis
GRIPS = (3.02, 7.60)
SIG_ALLOW = 0.6 * 290e6             # ours: 0.6 Fy of A500 B
SIG_YIELD = 290e6
# module fastening: 1,800 Pa test on the four 400-span slots (published, a test)
MOD_AREA = 2.382 * 1.134
BOLT_TEST = 1800 * MOD_AREA / 4     # N per bolt at the test load
BOLT_ALLOW = BOLT_TEST / 1.5        # ours: IEC 61215 test/design factor 1.5

# ---------------------------------------------------------------- the rover (ours unless 088)
M_ROVER = 1000.0                    # 088: at most 1,000 kg
WHEELBASE = 3.8                     # ours, inside 088's 4.8 m length
TRACK = 1.0                         # ours, tyre centres of a 1.2 m wide rover (088)
R_WHEEL = 0.30                      # ours, ~24 in tyre
H_AXIS = 1.10                       # 088: tube axis above ground
H_ROVER_CG = 0.50                   # ours


def mesh():
    pts = sorted(set([0.0, L] + RAILS + list(GRIPS) +
                     list(np.round(np.linspace(0, L, 107), 4))))
    out = [pts[0]]
    for p in pts[1:]:
        if p - out[-1] > 0.02:
            out.append(p)
        elif p in RAILS or p in GRIPS:
            out[-1] = p
    return np.array(out)


Y = mesh(); N = len(Y)
node = lambda y: int(np.argmin(abs(Y - y)))
RAIL_N = [node(y) for y in RAILS]; GRIP_N = [node(y) for y in GRIPS]
YC = sum(GRIPS) / 2


def bending_mk():
    K = np.zeros((2 * N, 2 * N)); M = np.zeros_like(K)
    for e in range(N - 1):
        l = Y[e + 1] - Y[e]
        k = EI / l**3 * np.array([[12, 6*l, -12, 6*l], [6*l, 4*l*l, -6*l, 2*l*l],
                                  [-12, -6*l, 12, -6*l], [6*l, 2*l*l, -6*l, 4*l*l]])
        m = TUBE_Q * l / 420 * np.array([[156, 22*l, 54, -13*l], [22*l, 4*l*l, 13*l, -3*l*l],
                                         [54, 13*l, 156, -22*l], [-13*l, -3*l*l, -22*l, 4*l*l]])
        ix = [2*e, 2*e+1, 2*e+2, 2*e+3]
        K[np.ix_(ix, ix)] += k; M[np.ix_(ix, ix)] += m
    for i, n in enumerate(RAIL_N):
        mods = (1 if i in (0, 9) else 2)
        M[2*n, 2*n] += M_RAIL + mods * M_MOD / 2
    return M, K


def torsion_mk():
    K = np.zeros((N, N)); M = np.zeros_like(K)
    for e in range(N - 1):
        l = Y[e + 1] - Y[e]
        K[np.ix_([e, e+1], [e, e+1])] += GJ / l * np.array([[1, -1], [-1, 1]])
        M[np.ix_([e, e+1], [e, e+1])] += TUBE_Q * R_M**2 * l / 6 * np.array([[2, 1], [1, 2]])
    for i, n in enumerate(RAIL_N):
        mods = (1 if i in (0, 9) else 2)
        M[n, n] += M_RAIL * (0.46**2 / 12 + 0.06**2) + mods * I_MOD_AX / 2
    return M, K


def assemble(kind, k_axle, zeta_axle, clamp=True):
    """Bay beam tied to a rigid chassis at the grips, chassis on tyre springs.
    kind 'v': DOFs w,theta per node + chassis z, phi.  kind 't': roll per node + chassis psi.
    Returns M, K, C, input vectors per axle, T (full beam dofs from reduced)."""
    if kind == 'v':
        Mb, Kb = bending_mk(); nb = 2 * N
        tied = {2*n: (1.0, Y[n] - YC) for n in GRIP_N}
        if clamp:
            tied.update({2*n + 1: (0.0, 1.0) for n in GRIP_N})
        free = [i for i in range(nb) if i not in tied]
        T = np.zeros((nb, len(free) + 2))
        for j, i in enumerate(free):
            T[i, j] = 1
        for i, (a, b) in tied.items():
            T[i, -2] = a; T[i, -1] = b
        Mc = np.diag([M_ROVER, M_ROVER * (4.8**2 + 0.8**2) / 12])
        axles = [np.r_[np.zeros(len(free)), 1.0, +WHEELBASE / 2],
                 np.r_[np.zeros(len(free)), 1.0, -WHEELBASE / 2]]
        kax = [k_axle, k_axle]
    else:
        Mb, Kb = torsion_mk(); nb = N
        free = [i for i in range(nb) if i not in GRIP_N]
        T = np.zeros((nb, len(free) + 1))
        for j, i in enumerate(free):
            T[i, j] = 1
        for i in GRIP_N:
            T[i, -1] = 1
        Mc = np.diag([M_ROVER * (1.2**2 + 0.8**2) / 12])
        axles = [np.r_[np.zeros(len(free)), 1.0], np.r_[np.zeros(len(free)), 1.0]]
        kax = [k_axle * TRACK**2 / 4] * 2   # roll stiffness of one axle (k_axle = 2 wheels)
    nr = T.shape[1]
    M = T.T @ Mb @ T; M[-len(Mc):, -len(Mc):] += Mc
    Ks = T.T @ Kb @ T
    K = Ks.copy()
    for a, k in zip(axles, kax):
        K += k * np.outer(a, a)
    # provisional damping; make() replaces C: 2% stiffness-proportional at the bay mode + tyre dampers
    w, _ = sla.eigh(K, M)
    f = np.sqrt(np.maximum(w, 0)) / 2 / np.pi
    fbay = first_bay_mode(Ks, M, len(Mc))
    beta = 2 * 0.02 / (2 * np.pi * fbay)
    C = beta * Ks
    for a, k in zip(axles, kax):
        meff = (M_ROVER + M_BAY) / 2 if kind == 'v' else 1.0
        c = 2 * zeta_axle * np.sqrt(k * meff) if kind == 'v' else None
        if kind == 't':
            Ieff = (Mc[0, 0] + sum(Mb[i, i] for i in range(N))) / 2
            c = 2 * zeta_axle * np.sqrt(k * Ieff)
        C += c * np.outer(a, a)
    return dict(M=M, K=K, C=C, axles=axles, kax=kax, T=T, nb=nb, f=f, fbay=fbay,
                cax=[C[-1, -1] * 0] * 2, zeta=zeta_axle)


def first_bay_mode(Ks, M, nc):
    """First mode of the bay with the chassis held fixed (grips rigid)."""
    keep = slice(0, Ks.shape[0] - nc)
    w = sla.eigh(Ks[keep, keep], M[keep, keep], eigvals_only=True)
    return np.sqrt(w[0]) / 2 / np.pi


def step_path(x, h):
    """Centre height of a rigid wheel of radius R crossing a step of height h at x=0."""
    s = np.sqrt(2 * R_WHEEL * h - h * h)
    z = np.where(x < -s, 0.0, np.sqrt(np.maximum(R_WHEEL**2 - x**2, 0)) - (R_WHEEL - h))
    return np.where(x >= 0, h, z)


def simulate(sys, h, v, dt=1e-3, scale=1.0):
    """Newmark (average acceleration) response to a step under the front axle, then the rear."""
    M, K, C = sys['M'], sys['K'], sys['C']
    t_end = (WHEELBASE + 0.3) / v + 1.5
    t = np.arange(0, t_end, dt)
    x0 = -0.3
    xs = [x0 + v * t, x0 + v * t - WHEELBASE]
    u = [scale * step_path(x, h) for x in xs]
    ud = [np.gradient(ui, dt) for ui in u]
    F = lambda i: sum(sys['kax'][j] * u[j][i] * sys['axles'][j] + sys['c_ax'][j] * ud[j][i] * sys['axles'][j]
                      for j in range(2))
    n = M.shape[0]
    q = np.zeros(n); qd = np.zeros(n)
    qdd = np.linalg.solve(M, F(0) - C @ qd - K @ q)
    Keff = K + 2 / dt * C + 4 / dt**2 * M
    lu = sla.lu_factor(Keff)
    Q = np.empty((len(t), n)); A = np.empty((len(t), n)); Q[0] = q; A[0] = qdd
    for i in range(1, len(t)):
        rhs = F(i) + M @ (4 / dt**2 * q + 4 / dt * qd + qdd) + C @ (2 / dt * q + qd)
        qn = sla.lu_solve(lu, rhs)
        qdn = 2 / dt * (qn - q) - qd
        qddn = 4 / dt**2 * (qn - q) - 4 / dt * qd - qdd
        q, qd, qdd = qn, qdn, qddn
        Q[i] = q; A[i] = qdd
    tyre = [sys['kax'][j] * (u[j] - Q @ sys['axles'][j]) for j in range(2)]
    return t, Q, A, tyre


def make(kind, k_axle, zeta):
    s = assemble(kind, k_axle, zeta)
    Ms = s['M']
    if kind == 'v':
        meff = [(M_ROVER + M_BAY) / 2] * 2
    else:
        Mb, _ = torsion_mk()
        meff = [(M_ROVER * (1.2**2 + 0.8**2) / 12 + Mb.trace()) / 2] * 2
    s['c_ax'] = [2 * zeta * np.sqrt(k * m) for k, m in zip(s['kax'], meff)]
    Ks = s['T'].T @ (bending_mk()[1] if kind == 'v' else torsion_mk()[1]) @ s['T']
    beta = 2 * 0.02 / (2 * np.pi * s['fbay'])
    s['C'] = beta * Ks + sum(c * np.outer(a, a) for c, a in zip(s['c_ax'], s['axles']))
    return s


def bending_moment(Qfull):
    """Moment at each element's ends from the beam's dofs (rows = time)."""
    Mom = np.zeros((Qfull.shape[0], N))
    for e in range(N - 1):
        l = Y[e + 1] - Y[e]
        w1, t1, w2, t2 = (Qfull[:, 2*e + k] for k in range(4))
        # curvature at the two ends of the Hermite element
        k1 = (-6 * w1 - 4 * l * t1 + 6 * w2 - 2 * l * t2) / l**2
        k2 = (6 * w1 + 2 * l * t1 - 6 * w2 + 4 * l * t2) / l**2
        Mom[:, e] = np.where(abs(EI * k1) > abs(Mom[:, e]), EI * k1, Mom[:, e])
        Mom[:, e + 1] = EI * k2
    return Mom


def static_moment():
    """Moment from gravity on the gripped bay (statically determinate overhangs)."""
    Mb, _ = bending_mk()
    w = np.diag(Mb)[0::2].copy()   # lumped rail masses + consistent tube mass diagonal
    # distributed tube load plus rail point loads; integrate from each free end to the grips
    mom = np.zeros(N)
    pts = [(y, (M_RAIL + (1 if i in (0, 9) else 2) * M_MOD / 2) * g) for i, y in enumerate(RAILS)]
    for n, y in enumerate(Y):
        if y <= GRIPS[0]:
            mom[n] = -(TUBE_Q * g * y**2 / 2 + sum(P * (y - yp) for yp, P in pts if yp < y))
        elif y >= GRIPS[1]:
            r = L - y
            mom[n] = -(TUBE_Q * g * r**2 / 2 + sum(P * (yp - y) for yp, P in pts if yp > y))
        else:
            mom[n] = np.nan
    return mom


def run_vertical(s, h, v):
    t, Q, A, tyre = simulate(s, h, v)
    Qf = Q @ s['T'].T; Af = A @ s['T'].T
    Mom = bending_moment(Qf)
    Ms = static_moment()
    over = ~np.isnan(Ms)
    Ms_f = np.nan_to_num(Ms)
    sig = np.abs(Mom + Ms_f[None, :]) / W_TUBE
    sig_max = sig.max()
    a_rail = Af[:, [2*n for n in RAIL_N]]            # upward acceleration of each rail
    g_rail = (g + a_rail) / g                         # rail's total g (1 = at rest)
    tyre_min = min(tr.min() for tr in tyre)
    return dict(sig=sig_max, g_max=g_rail.max(), g_min=g_rail.min(), tyre_dyn_min=tyre_min,
                a_ch=np.abs(A[:, -2]).max())


def run_torsion(s, h_side, v):
    """Roll input of a one-sided step: road roll angle h_side/TRACK at each axle in turn."""
    t, Q, A, tyre = simulate(s, h_side, v, scale=1.0 / TRACK)
    Qf = Q @ s['T'].T; Af = A @ s['T'].T
    torque = GJ * np.abs(np.diff(Qf, axis=1)) / np.diff(Y)[None, :]
    tau = torque.max() / (2 * A_M * WALL)
    alpha = np.abs(Af[:, RAIL_N]).max()
    return dict(tau=tau, torque=torque.max(), alpha=alpha)


def bolt_load(g_lo, g_hi, alpha):
    """Largest load on one lockbolt: module weight share plus roll couple (module rigid)."""
    vert = M_MOD * g / 4 * max(abs(g_lo), abs(g_hi))
    return vert + I_MOD_OWN * alpha / (2 * BOLT_ARM)


# ---------------------------------------------------------------- R1 drive
def r1():
    print("\n== R1 drive: wheel force, power and torque (m = rover + bay) ==")
    m = M_ROVER + M_BAY
    th = np.arctan(0.15)
    cases = {'floor, Crr 0.015': (0.015, 0.0), 'soft ground 15% up, Crr 0.10': (0.10, th),
             'soft ground 15% up, Crr 0.15': (0.15, th), 'soft ground 15% up, Crr 0.20': (0.20, th)}
    eta = 0.85; P_cont, P_peak = 8000.0, 16000.0
    for name, (crr, th_) in cases.items():
        F = m * g * (crr * np.cos(th_) + np.sin(th_))
        row = [f"{v} m/s: P_wheel {F*v/1e3:5.2f} kW, P_batt {F*v/eta/1e3:5.2f} kW" for v in (1, 2, 3)]
        mu = F / (m * g * np.cos(th_))
        print(f"{name:32s} F {F:6.0f} N, torque/wheel(4, R {R_WHEEL}) {F*R_WHEEL/4:5.0f} N m, "
              f"mu needed {mu:.3f}; " + "; ".join(row) +
              f"; drive runs out at {P_cont*eta/F:5.2f} m/s cont, {P_peak*eta/F:5.2f} m/s peak")
    F = m * (1.0 + 0.015 * g)
    print(f"floor, accelerating 1 m/s^2: F {F:.0f} N; at 3 m/s {F*3/1e3:.1f} kW wheel")


# ---------------------------------------------------------------- R2 stability
def cg_height(m_r, h_axis):
    return (m_r * H_ROVER_CG + M_BAY * (h_axis + Z_BAY)) / (m_r + M_BAY)


def r2():
    print("\n== R2 stability ==")
    print("m_r   H_axis  track  h_cg   tip(deg)  a_lat flat(g)  a_lat 15% cross(g)  v_turn r=5m SF2 flat / cross")
    for m_r in (600, 1000):
        for H in (0.8, 1.1, 1.5):
            for T in (1.0, 1.2, 1.6, 2.0):
                h = cg_height(m_r, H)
                tip = np.arctan(T / 2 / h)
                cross = np.arctan(0.15)
                a_flat = np.tan(tip); a_cross = np.tan(tip - cross)
                vf = np.sqrt(a_flat / 2 * g * 5); vc = np.sqrt(a_cross / 2 * g * 5)
                print(f"{m_r:5d} {H:5.2f} {T:6.2f} {h:6.3f} {np.degrees(tip):8.1f} {a_flat:12.2f} "
                      f"{a_cross:16.2f} {vf:14.2f} / {vc:.2f}")
    h = cg_height(M_ROVER, H_AXIS)
    print(f"design case: h_cg {h:.3f} m; longitudinal tip accel (wheelbase {WHEELBASE}) "
          f"{WHEELBASE/2/h:.2f} g")
    th = np.arctan(0.15)
    for name, mu, slope in (('floor mu 0.6 (dry concrete, ours)', 0.6, 0.0),
                            ('field mu 0.4 (soil, ours) flat', 0.4, 0.0),
                            ('field mu 0.4 downhill 15%', 0.4, th)):
        a = g * (mu * np.cos(slope) - np.sin(slope))
        a_use = a / 2   # ours: plan to half of the traction limit
        d = [(v, v * 0.3 + v * v / (2 * a_use)) for v in (0.5, 1, 2, 3)]
        # speed whose stop (0.3 s latency + v^2/2a) fits 4 m protective field minus 0.3 m margin
        aa = 1 / (2 * a_use); bb = 0.3; cc = -(4.0 - 0.3)
        vfit = (-bb + np.sqrt(bb * bb - 4 * aa * cc)) / (2 * aa)
        print(f"{name:34s} a_max {a:4.2f} m/s^2, planned {a_use:4.2f}; stop (0.3 s + v^2/2a): " +
              ", ".join(f"{v} m/s {dd:4.2f} m" for v, dd in d) + f"; stop within 3.7 m at {vfit:.2f} m/s")


# ---------------------------------------------------------------- R4 wind
def r4():
    print("\n== R4 wind on the bay carried flat ==")
    A = L * 2.382; rho = 1.225
    W_tot = (M_ROVER + M_BAY) * g
    for V in (10, 15, 20, 25):
        for v in (0.5, 2, 3):
            q = 0.5 * rho * (V + v)**2
            for cn in (0.5, 1.0):
                F = q * A * cn
                print(f"gust {V} + rover {v} m/s, CN {cn}: q {q:6.0f} Pa, normal force {F/1e3:5.2f} kN "
                      f"({F/(M_BAY*g):4.2f} x bay weight); pressure on modules {q*cn:5.0f} Pa vs test 1800")
    # crosswind roll-over: uplift CN 1.0 at quarter chord (0.60 m windward of axis) + edge drag
    for T in (1.0, 1.2, 1.6):
        for V in np.arange(5, 40, 0.25):
            q = 0.5 * rho * V * V
            F = q * A * 1.0; Dg = q * L * 0.249 * 1.5 + q * 4.8 * 0.8 * 1.2
            mom = F * (0.60 + T / 2) + Dg * (H_AXIS)
            if mom >= W_tot * T / 2:
                print(f"crosswind roll-over (CN 1.0, track {T}): gust {V:.2f} m/s")
                break
    print(f"rover's own air at 3 m/s: q {0.5*rho*9:.1f} Pa -> {0.5*rho*9*A/1e3:.2f} kN at CN 1")


# ---------------------------------------------------------------- R3 bay
def r3():
    print("\n== R3 the bay's modes and its response to a step ==")
    print(f"tube I {I_TUBE:.4e} m^4, W {W_TUBE:.4e} m^3, EI {EI:.3e}, GJ {GJ:.3e}; bay {M_BAY:.1f} kg, "
          f"CoG {Z_BAY*1000:.0f} mm above axis")
    Ms = static_moment()
    print(f"static: peak moment {np.nanmax(abs(Ms)):.0f} N m, stress {np.nanmax(abs(Ms))/W_TUBE/1e6:.1f} MPa")
    # bare-tube check against run 092 (13.2 Hz at hold_3)
    lc = 3.02
    print(f"cantilever formula, bare tube 3.02 m: {1.875**2/2/np.pi*np.sqrt(EI/(TUBE_Q*lc**4)):.2f} Hz; "
          f"bay smeared ({M_BAY/L:.1f} kg/m): {1.875**2/2/np.pi*np.sqrt(EI/(M_BAY/L*lc**4)):.2f} Hz")
    for clamp in (True, False):
        Mb, Kb = bending_mk()
        tied = [2*n for n in GRIP_N] + ([2*n+1 for n in GRIP_N] if clamp else [])
        keep = [i for i in range(2*N) if i not in tied]
        w = sla.eigh(Kb[np.ix_(keep, keep)], Mb[np.ix_(keep, keep)], eigvals_only=True)[:4]
        print(f"bending, grips {'clamped' if clamp else 'pinned '} rigid: " +
              ", ".join(f"{np.sqrt(x)/2/np.pi:.2f}" for x in w) + " Hz")
    Mt, Kt = torsion_mk()
    keep = [i for i in range(N) if i not in GRIP_N]
    w = sla.eigh(Kt[np.ix_(keep, keep)], Mt[np.ix_(keep, keep)], eigvals_only=True)[:3]
    print("torsion, grips clamped rigid: " + ", ".join(f"{np.sqrt(x)/2/np.pi:.2f}" for x in w) + " Hz")
    # bare tube with the same code (no rails/modules) for 092's 13.2 Hz
    print(f"bolt limit: test {BOLT_TEST:.0f} N/bolt (1,800 Pa), allowed {BOLT_ALLOW:.0f} N; "
          f"module 1 g {M_MOD*g/4:.0f} N/bolt; uniform-g equivalent of test {1800/(M_MOD*g/MOD_AREA):.1f} g")

    rover_cases = {
        'pneumatic 100 kN/m/wheel, zeta 0.05': (2 * 100e3, 0.05),
        'solid tyre 1 MN/m/wheel, zeta 0.03': (2 * 1e6, 0.03),
        'suspension 1.5 Hz, zeta 0.3': (None, 0.30),
    }
    speeds = [0.25, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0]
    steps = [0.005, 0.010, 0.020, 0.025, 0.050, 0.100]
    results = {}
    for name, (k_axle, zeta) in rover_cases.items():
        if k_axle is None:
            k_axle = (M_ROVER + M_BAY) / 2 * (2 * np.pi * 1.5)**2
        sv = make('v', k_axle, zeta); st = make('t', k_axle, zeta)
        print(f"\n-- {name}: axle k {k_axle/1e3:.0f} kN/m; bay mode on this rover "
              f"{sv['fbay']:.2f} Hz; coupled lowest " + ", ".join(f"{x:.2f}" for x in sv['f'][:4]) + " Hz")
        print("h(mm) v(m/s): sigma_vm(MPa) [g_min..g_max at rails] tau(MPa) alpha(rad/s2) bolt(N) tyre_min(N)")
        for h in steps:
            line = []
            for v in speeds:
                rv = run_vertical(sv, h, v)        # both wheels of an axle: heave + pitch
                rt = run_torsion(st, h, v)         # one side: roll part (h on one side)
                # one-sided step = half of the both-sided + roll with h on one side
                rv1 = run_vertical(sv, h / 2, v)
                sig_vm = max(rv['sig'], np.sqrt(rv1['sig']**2 + 3 * rt['tau']**2))
                bolt = max(bolt_load(rv['g_min'], rv['g_max'], 0),
                           bolt_load(rv1['g_min'], rv1['g_max'], rt['alpha']))
                results[(name, h, v)] = (sig_vm, bolt, rv, rt)
                line.append(f"{v}: {sig_vm/1e6:5.0f} [{rv['g_min']:+.2f}..{rv['g_max']:+.2f}] "
                            f"{rt['tau']/1e6:4.1f} {rt['alpha']:5.1f} {bolt:5.0f} {rv['tyre_dyn_min']:7.0f}")
            print(f"{h*1000:5.0f} | " + " | ".join(line))
    print("\n-- speed limits (highest swept speed with every lower speed within the limit) --")
    for name in rover_cases:
        for h in steps:
            lim = {}
            for key, test in (('stress<=0.6Fy', lambda r: r[0] <= SIG_ALLOW),
                              ('stress<=Fy', lambda r: r[0] <= SIG_YIELD),
                              ('bolt<=test/1.5', lambda r: r[1] <= BOLT_ALLOW),
                              ('rails stay >=0 g', lambda r: r[2]['g_min'] >= 0.0),
                              ('wheels stay down', lambda r: r[2]['tyre_dyn_min'] > -(M_ROVER + M_BAY) * g / 2)):
                ok = 0.0
                for v in speeds:
                    if test(results[(name, h, v)]):
                        ok = v
                    else:
                        break
                lim[key] = ok
            print(f"{name:38s} h {h*1000:4.0f} mm: " + ", ".join(f"{k} {'>=' if v == speeds[-1] else ''}{v}"
                                                               for k, v in lim.items()))


if __name__ == '__main__':
    r1(); r2(); r4(); r3()
