#!/usr/bin/env python3
"""Run 352: the laden rover's field speed today, the suspension that gives 2 m/s, and the 1.29 m body.

R1 run 099's laden-speed derivation (branch org/099-what-limits-the-rover-s, docs/laden-speed/) for
today's rover: 2D beam FE of the carried bay (8 and 9 modules) clamped at its grips to a rigid body,
the body on four corners (tyre only, or tyre + unsprung mass + spring/damper), steps of 25/50/100 mm
taken by both wheels of an axle (heave/pitch) and by one side (half heave + roll), speeds swept.
R2 the suspension's bill, lock-out and fleet mass. R3 the body's cross-section at 1.29 m and trucks
(run 328's fleet328.py). R4 breakover. R5 the battery.

Usage: python3 -I docs/rover-field-speed/speed352.py            # every table (about 3 min, 8 cores)
       python3 -I docs/rover-field-speed/speed352.py --check    # and checks README.md holds them
Basis of each input: pub (published, URL in SOURCES), der (derived here or by the run named), ours.
"""
import importlib.util
import json
import math
import os
import sys
from multiprocessing import Pool

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
import scipy.linalg as sla

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
G = 9.81

SOURCES = {
    "CAMSO": "https://camso.co/content/files/2003_MH_DataSheet_IND_A4_EN_V3.pdf (6.50-10 10PR: 590 mm, "
             "section 179 mm, 1,950 kg load wheel / 1,500 kg steer wheel at 25 km/h; 14PR 2,340 / 1,800 kg)",
    "BKT": "https://www.bkt-tires.com/us/us/power-trax-hd-fl~cd~6.50-10~2871~us.pdf (Power Trax HD 6.50-10: "
           "595 mm, section 193 mm)",
    "HYDAC_ACC": "https://catalog.hydac.com/item/diaphragm-accumulators/type-sbo-diaphragm-accumulators/3110528 "
                 "(SBO210-0.75: 0.75 l, 210 bar, 2.8 kg)",
    "HYDAC_SUSP": "https://hydac.com/en/hydropneumatic-suspension-systems-increasing-your-machines-driving-performance "
                  "(axle and cab hydropneumatic suspension: cylinder + accumulator + level control, lockable)",
    "HF_SV08": "https://www.hydraforce.com/products/valves/solenoid-onoff-controls/sv08-20 (SV08-20 2-way poppet, "
               "0.10 kg cartridge); response 40 ms on / 46 ms off: https://www.hydraforce.com/products/"
               "cartridge-valves/solenoid-valves/svcv08-20/",
    "HF_SUSP": "https://www.hydraforce.com/globalassets/8.-brochures/bul_suspension_09-2015.pdf (suspension "
               "lock-out and level control circuits with poppet valves and stroke sensors)",
    "ARGO": "https://www.argo-hytos.com/fileadmin/user_upload/Datasheet_MHPS_MSC_ha4082_EN.pdf (suspension "
            "valve blocks 1.67-6.52 kg)",
    "HANSA": "https://shop.hansa-flex.com/en_GB/p/HKK24V0-8-18025 (HKK 24 V 0.8 kW compact power pack, 180 bar, "
             "2 l/min, 5 l tank, 12.9 kg)",
    "HORST": "https://horstmangroup.com/_Resources/Persistent/e/5/5/b/e55b06b5eed43f1003f527db5b64de60b845995d/"
             "2024_Hydrostrut.pdf (Hydrostrut: hydropneumatic strut, variable damping to full hydraulic lock-out)",
    "ROLLS": "https://www.solar-electric.com/lib/wind-sun/rolls-S48-100LFP_ESS_data_sheet.pdf (S48-100LFP: "
             "51.2 V 100 Ah LFP, 5.12 kWh, 50.5 kg)",
    "W48": "https://cdn.shopify.com/s/files/1/0672/0815/1353/files/W48100B-IP65_DATASHEET.pdf (51.2 V 100 Ah "
           "LFP, 46 kg, 673 x 473 x 172 mm)",
}


# ---------------------------------------------------------------- inputs from interfaces/ and run 328
def envelope():
    with open(os.path.join(ROOT, "interfaces", "rover_envelope.json")) as f:
        d = json.load(f)
    return {x["name"]: x["value"] for x in d["fields"]}, d["bays"]


ENV, ENV_BAYS = envelope()
TRACK, WB, CLEAR = ENV["track"], ENV["wheelbase"], ENV["ground_clearance"]     # 1.10, 4.60, 0.20 der (140)
BODY_L, BODY_W, BODY_H = ENV["length"], ENV["width"], 0.70                    # 140 (0.70 tall: 140)
H_STOW = ENV["height"]                                                         # 0.85, cradles down


def load_fleet328():
    p = os.path.join(ROOT, "docs", "rover-fleet-transport", "fleet328.py")
    spec = importlib.util.spec_from_file_location("fleet328", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


F328 = load_fleet328()
M_ROVER_TODAY = F328.M_TODAY            # 2,124.6 kg everything counted (der, run 328)
M_MOTORS_2MS = 25.0                     # ours (run 328): motors for 2 m/s up 15 %

# ---------------------------------------------------------------- the tyre (6.50-10, pub)
R_WHEEL = 0.295                         # pub CAMSO: 590 mm across
TYRE_SEC = {"328 (6.5 in size code)": 0.165, "Camso 10PR": 0.179, "BKT Power Trax HD": 0.193}
TYRE_RATED = 1500.0 * G                 # pub CAMSO: steer-wheel rating at 25 km/h (every wheel steers)
TYRE_PEAK_FACTOR = 2.0                  # ours: a transient peak allowed to twice the rated load
TYRES = {150: 0.14, 300: 0.10, 500: 0.05}   # pub (run 128): k kN/m a wheel -> zeta, at 727.6 kg a wheel
TYRES[100] = 0.05                        # ours (run 099's tyre, before 128 published 150-500)
TYRE_REF_M = 727.6

# ---------------------------------------------------------------- the bay (as run 099, parts.md)
TUBE_Q = 8.968; E = 200e9; Gs = 77e9
D_O, WALL = 0.124, 0.003
I_TUBE = math.pi / 64 * (D_O**4 - (D_O - 2 * WALL)**4)
W_TUBE = I_TUBE / (D_O / 2)
R_M = (D_O - WALL) / 2
J_TUBE = 2 * math.pi * R_M**3 * WALL
A_M = math.pi * R_M**2
EI, GJ = E * I_TUBE, Gs * J_TUBE
M_RAIL, M_MOD = 2.35, 32.4
MOD_W = 2.382
Z_MOD = 0.124 + 0.015
I_MOD_OWN = M_MOD * MOD_W**2 / 12
I_MOD_AX = I_MOD_OWN + M_MOD * Z_MOD**2
BOLT_ARM = 0.400
SIG_ALLOW = 0.6 * 290e6                 # ours (099): 0.6 Fy of A500 B
BOLT_ALLOW = 1800 * 2.382 * 1.134 / 4 / 1.5   # 099: 1,800 Pa test / 1.5 = 810 N a lockbolt
H_AXIS = 1.10                           # ours (099/088): tube axis above ground while driving
H_ROVER_CG = 0.50                       # ours (099)
ROLL_H = 0.0                            # ours: roll centre at the ground

# limits at the grips (pub/der, library rover.md and the envelope)
GRIP_DOWN_MAX = 5000.0                  # der (179): LinkLift LL30 10 kN reeved 2:1 -> 5 kN a mast
GRIP_UP_MAX = ENV["grip_force"]         # der (140): the cradle's clamp holds >= 4.4 kN


class Bay:
    def __init__(self, n):
        b = [x for x in ENV_BAYS if x["modules"] == n][0]
        hold = lambda k: 1.144 * k - 0.412                     # der (174/176): hold k from the plain end
        self.n = n
        self.L = 1.144 * n + 0.32                              # 10.616 (9), 9.472 (8)
        self.grips = (hold(b["grips"][0]), hold(b["grips"][1]))
        self.rails = [0.160 + 1.144 * k for k in range(n + 1)]
        self.mass = TUBE_Q * self.L + (n + 1) * M_RAIL + n * M_MOD
        self.z_cg = ((n + 1) * M_RAIL * 0.06 + n * M_MOD * Z_MOD) / self.mass
        pts = sorted(set([0.0, self.L] + self.rails + list(self.grips) +
                         list(np.round(np.linspace(0, self.L, int(self.L / 0.2) + 1), 4))))
        out = [pts[0]]
        keep = set(self.rails) | set(self.grips) | {self.L}
        for p in pts[1:]:
            if p - out[-1] > 0.05:
                out.append(p)
            elif p in keep:
                out[-1] = p
        self.Y = np.array(out)
        self.N = len(self.Y)
        nd = lambda y: int(np.argmin(abs(self.Y - y)))
        self.rail_n = [nd(y) for y in self.rails]
        self.grip_n = [nd(y) for y in self.grips]
        self.yc = sum(self.grips) / 2                           # the masts' midpoint = wheelbase centre
        self.cg_off = b_cg = sum(m * y for m, y in self._masses()) / self.mass - self.yc
        self.Mb, self.Kb = self.bending()
        self.Mt, self.Kt = self.torsion()
        self.static()

    def _masses(self):
        yield TUBE_Q * self.L, self.L / 2
        for i, y in enumerate(self.rails):
            yield M_RAIL + (1 if i in (0, self.n) else 2) * M_MOD / 2, y

    def bending(self):
        N, Y = self.N, self.Y
        K = np.zeros((2 * N, 2 * N)); M = np.zeros_like(K)
        for e in range(N - 1):
            l = Y[e + 1] - Y[e]
            k = EI / l**3 * np.array([[12, 6*l, -12, 6*l], [6*l, 4*l*l, -6*l, 2*l*l],
                                      [-12, -6*l, 12, -6*l], [6*l, 2*l*l, -6*l, 4*l*l]])
            m = TUBE_Q * l / 420 * np.array([[156, 22*l, 54, -13*l], [22*l, 4*l*l, 13*l, -3*l*l],
                                             [54, 13*l, 156, -22*l], [-13*l, -3*l*l, -22*l, 4*l*l]])
            ix = [2*e, 2*e+1, 2*e+2, 2*e+3]
            K[np.ix_(ix, ix)] += k; M[np.ix_(ix, ix)] += m
        for i, nn in enumerate(self.rail_n):
            M[2*nn, 2*nn] += M_RAIL + (1 if i in (0, self.n) else 2) * M_MOD / 2
        return M, K

    def torsion(self):
        N, Y = self.N, self.Y
        K = np.zeros((N, N)); M = np.zeros_like(K)
        for e in range(N - 1):
            l = Y[e + 1] - Y[e]
            K[np.ix_([e, e+1], [e, e+1])] += GJ / l * np.array([[1, -1], [-1, 1]])
            M[np.ix_([e, e+1], [e, e+1])] += TUBE_Q * R_M**2 * l / 6 * np.array([[2, 1], [1, 2]])
        for i, nn in enumerate(self.rail_n):
            M[nn, nn] += M_RAIL * (0.46**2 / 12 + 0.06**2) + (1 if i in (0, self.n) else 2) * I_MOD_AX / 2
        return M, K

    def tied_v(self):
        return [2*n for n in self.grip_n] + [2*n + 1 for n in self.grip_n]

    def static(self):
        """Gravity on the bay clamped at its grips: grip reactions and the moment along it."""
        nb = 2 * self.N
        r = np.zeros(nb); r[0::2] = 1.0
        F = -G * self.Mb @ r
        t = self.tied_v(); f = [i for i in range(nb) if i not in t]
        q = np.zeros(nb)
        q[f] = np.linalg.solve(self.Kb[np.ix_(f, f)], F[f])
        R = self.Kb @ q - F
        self.grip_static = R[[2*n for n in self.grip_n]]       # up on the bay, N
        self.mom_static = self.moment(q[None, :])[0]

    def moment(self, Qf):
        Y = self.Y
        Mom = np.zeros((Qf.shape[0], self.N))
        for e in range(self.N - 1):
            l = Y[e + 1] - Y[e]
            w1, t1, w2, t2 = (Qf[:, 2*e + k] for k in range(4))
            k1 = (-6 * w1 - 4 * l * t1 + 6 * w2 - 2 * l * t2) / l**2
            k2 = (6 * w1 + 2 * l * t1 - 6 * w2 + 4 * l * t2) / l**2
            Mom[:, e] = np.where(abs(EI * k1) > abs(Mom[:, e]), EI * k1, Mom[:, e])
            Mom[:, e + 1] = EI * k2
        return Mom

    def first_mode(self):
        t = self.tied_v(); f = [i for i in range(2 * self.N) if i not in t]
        w = sla.eigh(self.Kb[np.ix_(f, f)], self.Mb[np.ix_(f, f)], eigvals_only=True)
        return math.sqrt(w[0]) / 2 / math.pi


BAYS = {}


def bay(n):
    if n not in BAYS:
        BAYS[n] = Bay(n)
    return BAYS[n]


# ---------------------------------------------------------------- the rover on its corners
class Rover:
    """m: rover mass everything counted; k_t tyre a wheel; susp None (tyres only) or
    dict(f Hz, zeta, mu unsprung kg a corner). The spring is sized on the 9-module bay's sprung load."""

    def __init__(self, m, k_t=300e3, susp=None):
        self.m, self.k_t, self.susp = m, k_t, susp
        self.z_t = TYRES[int(round(k_t / 1e3))]
        self.c_t = 2 * self.z_t * math.sqrt(k_t * TYRE_REF_M)       # tyre damper a wheel (pub 128)
        if susp:
            mu = susp["mu"]
            ms = (m - 4 * mu + bay(9).mass) / 4                      # sprung load a corner, 9 modules
            self.k_s = ms * (2 * math.pi * susp["f"])**2
            self.c_s = 2 * susp["zeta"] * math.sqrt(self.k_s * ms)
            self.mu = mu
        else:
            self.mu = 0.0

    def label(self):
        if not self.susp:
            return f"unsprung, tyres {self.k_t/1e3:.0f} kN/m"
        return f"suspension {self.susp['f']:.2f} Hz, zeta {self.susp['zeta']:.2f}"


def build(rv, b, kind):
    """Assemble M, K, C, the input matrix and output maps for one rover, one bay, 'v' or 'r'."""
    sprung = rv.susp is not None
    mc = rv.m - 4 * rv.mu
    if kind == "v":
        Mb, Kb = b.Mb, b.Kb; nb = 2 * b.N
        tied = {2*n: (1.0, b.Y[n] - b.yc) for n in b.grip_n}
        tied.update({2*n + 1: (0.0, 1.0) for n in b.grip_n})
        Mc = np.diag([mc, mc * (BODY_L**2 + BODY_H**2) / 12])
        pts = [np.array([1.0, +WB / 2]), np.array([1.0, -WB / 2])]          # front, rear axle
        k_tax = 2 * rv.k_t; c_tax = 2 * rv.c_t
        k_sax = 2 * rv.k_s if sprung else 0; c_sax = 2 * rv.c_s if sprung else 0
        m_ax = 2 * rv.mu
        grav = 0.0
    else:
        Mb, Kb = b.Mt, b.Kt; nb = b.N
        tied = {n: (1.0,) for n in b.grip_n}
        h_bay = H_AXIS + b.z_cg - ROLL_H
        Mc = np.diag([mc * (BODY_W**2 + BODY_H**2) / 12 + mc * (H_ROVER_CG - ROLL_H)**2 + b.mass * h_bay**2])
        pts = [np.array([1.0]), np.array([1.0])]
        q2 = TRACK**2 / 4
        k_tax = 2 * rv.k_t * q2; c_tax = 2 * rv.c_t * q2
        k_sax = 2 * rv.k_s * q2 if sprung else 0; c_sax = 2 * rv.c_s * q2 if sprung else 0
        m_ax = 2 * rv.mu * q2
        grav = (mc * (H_ROVER_CG - ROLL_H) + b.mass * h_bay) * G
    free = [i for i in range(nb) if i not in tied]
    nc = Mc.shape[0]; na = 2 if sprung else 0
    n = len(free) + nc + na
    T = np.zeros((nb, n))
    for j, i in enumerate(free):
        T[i, j] = 1
    for i, coef in tied.items():
        T[i, len(free):len(free) + nc] = coef
    M = np.zeros((n, n)); K = np.zeros((n, n)); C = np.zeros((n, n))
    M[:len(free) + nc, :len(free) + nc] = T[:, :len(free) + nc].T @ Mb @ T[:, :len(free) + nc]
    M[len(free):len(free) + nc, len(free):len(free) + nc] += Mc
    Ks = T.T @ Kb @ T
    # bay damping 2 % of critical at its first mode (099)
    beta = 2 * 0.02 / (2 * math.pi * b.first_mode()) if kind == "v" else 2 * 0.02 / (2 * math.pi * 13.0)
    K += Ks; C += beta * Ks
    K[len(free), len(free)] -= grav                                        # roll: gravity overturns
    body = []
    contact = []
    for j in range(2):
        a = np.zeros(n); a[len(free):len(free) + nc] = pts[j]
        body.append(a)
        if sprung:
            e = np.zeros(n); e[len(free) + nc + j] = 1.0
            M[len(free) + nc + j, len(free) + nc + j] = m_ax
            d = e - a
            K += k_sax * np.outer(d, d); C += c_sax * np.outer(d, d)
            contact.append(e)
        else:
            contact.append(a)
        K += k_tax * np.outer(contact[j], contact[j]); C += c_tax * np.outer(contact[j], contact[j])
    B = np.column_stack([k_tax * contact[0], k_tax * contact[1], c_tax * contact[0], c_tax * contact[1]])
    return dict(M=M, K=K, C=C, B=B, T=T, body=body, contact=contact, k_tax=k_tax, c_tax=c_tax,
                nb=nb, kind=kind, sprung=sprung)


def step_path(x, h):
    """Centre height of a rigid wheel of radius R crossing a step of height h at x = 0 (099)."""
    s = math.sqrt(2 * R_WHEEL * h - h * h)
    z = np.where(x < -s, 0.0, np.sqrt(np.maximum(R_WHEEL**2 - x**2, 0)) - (R_WHEEL - h))
    return np.where(x >= 0, h, z)


def simulate(S, h, v, dt=1e-3):
    """Newmark average acceleration; front axle meets the step, then the rear."""
    M, K, C, B = S["M"], S["K"], S["C"], S["B"]
    t = np.arange(0, (WB + 0.4) / v + 1.5, dt)
    xs = [-0.3 + v * t, -0.3 + v * t - WB]
    u = np.array([step_path(x, h) for x in xs])
    ud = np.gradient(u, dt, axis=1)
    W = np.vstack([u, ud])                                       # 4 x nt
    n = M.shape[0]
    Keff = K + 2 / dt * C + 4 / dt**2 * M
    Ki = np.linalg.inv(Keff)
    A1 = Ki @ (4 / dt**2 * M + 2 / dt * C); A2 = Ki @ (4 / dt * M + C); A3 = Ki @ M
    KB = Ki @ B
    FW = (KB @ W).T                                              # nt x n
    q = np.zeros(n); qd = np.zeros(n); qdd = np.zeros(n)
    nt = len(t)
    Q = np.empty((nt, n)); Qd = np.empty((nt, n)); A = np.empty((nt, n))
    Q[0] = q; Qd[0] = qd; A[0] = qdd
    c1, c2 = 2 / dt, 4 / dt**2
    for i in range(1, nt):
        qn = FW[i] + A1 @ q + A2 @ qd + A3 @ qdd
        qdn = c1 * (qn - q) - qd
        qdd = c2 * (qn - q) - 4 / dt * qd - qdd
        q, qd = qn, qdn
        Q[i] = q; Qd[i] = qd; A[i] = qdd
    tyre = np.array([S["k_tax"] * (u[j] - Q @ S["contact"][j]) + S["c_tax"] * (ud[j] - Qd @ S["contact"][j])
                     for j in range(2)])                          # dynamic force (moment) an axle
    if S["sprung"]:
        defl = np.array([Q @ S["body"][j] - Q @ S["contact"][j] for j in range(2)])   # + extension
    else:
        defl = np.zeros_like(tyre)
    return dict(t=t, Q=Q, Qd=Qd, A=A, tyre=tyre, defl=defl)


SYS = {}


def system(key):
    if key not in SYS:
        rv_args, n, kind = key
        m, k_t, susp = rv_args
        SYS[key] = build(Rover(m, k_t, dict(susp) if susp else None), bay(n), kind)
    return SYS[key]


def point(args):
    """One rover, one bay, one step height h, one speed v: every limit's figure. A step under both
    wheels of an axle (heave and pitch) and under one side (half the heave and pitch + roll at h)."""
    rv_args, n, h, v = args
    b = bay(n)
    rv = Rover(rv_args[0], rv_args[1], dict(rv_args[2]) if rv_args[2] else None)
    Sv = system((rv_args, n, "v")); Sr = system((rv_args, n, "r"))
    W_r = rv.m * G; W_b = b.mass * G
    ax_static = [W_r / 2 + W_b * (0.5 + b.cg_off / WB), W_r / 2 + W_b * (0.5 - b.cg_off / WB)]
    bm = 2 * 0.02 / (2 * math.pi * b.first_mode())
    gw = [2*k for k in b.grip_n]
    vals = {k: [] for k in ("sig", "bolt", "gmin", "gmax", "grip_hi", "grip_lo", "wmin", "wmax", "side",
                            "ext", "comp")}
    for mode in ("both", "one"):
        rv_ = simulate(Sv, h if mode == "both" else h / 2, v)
        T = Sv["T"]
        Qf = rv_["Q"] @ T.T; Vf = rv_["Qd"] @ T.T; Af = rv_["A"] @ T.T
        R = (Af @ b.Mb[:, gw] + bm * Vf @ b.Kb[:, gw] + Qf @ b.Kb[:, gw]) + b.grip_static[None, :]
        sig_b = np.abs(b.moment(Qf) + b.mom_static[None, :]).max() / W_TUBE
        g_rail = (G + Af[:, [2*k for k in b.rail_n]]) / G
        bolt_v = M_MOD * G / 4 * max(abs(g_rail.min()), abs(g_rail.max()))
        vals["grip_hi"].append(R.max()); vals["grip_lo"].append(R.min())
        vals["gmin"].append(g_rail.min()); vals["gmax"].append(g_rail.max())
        if mode == "both":
            vals["sig"].append(sig_b); vals["bolt"].append(bolt_v)
            side = 0
            for j in range(2):
                w = ax_static[j] / 2 + rv_["tyre"][j] / 2
                vals["wmin"].append(w.min()); vals["wmax"].append(w.max())
                side = side + w
                vals["ext"].append(rv_["defl"][j].max()); vals["comp"].append(-rv_["defl"][j].min())
            vals["side"].append(side.min())
        else:
            rr = simulate(Sr, h, v)                    # roll input h / TRACK: scale the unit result
            for k in ("Q", "A", "tyre", "defl"):
                rr[k] = rr[k] / TRACK
            Qrf = rr["Q"] @ Sr["T"].T; Arf = rr["A"] @ Sr["T"].T
            tau = (GJ * np.abs(np.diff(Qrf, axis=1)) / np.diff(b.Y)[None, :]).max() / (2 * A_M * WALL)
            alpha = np.abs(Arf[:, b.rail_n]).max()
            vals["sig"].append(math.sqrt(sig_b**2 + 3 * tau**2))
            vals["bolt"].append(bolt_v + I_MOD_OWN * alpha / (2 * BOLT_ARM))
            sides = [0, 0]
            for j in range(2):
                dM = rr["tyre"][j] / TRACK             # wheel force from the axle's roll moment
                for s, sgn in enumerate((+1, -1)):
                    w = ax_static[j] / 2 + rv_["tyre"][j] / 2 + sgn * dM
                    vals["wmin"].append(w.min()); vals["wmax"].append(w.max())
                    sides[s] = sides[s] + w
                    d = rv_["defl"][j] + sgn * rr["defl"][j] * TRACK / 2
                    vals["ext"].append(d.max()); vals["comp"].append(-d.min())
            vals["side"].append(min(sides[0].min(), sides[1].min()))
    agg = dict(sig=max, bolt=max, gmin=min, gmax=max, grip_hi=max, grip_lo=min, wmin=min, wmax=max,
               side=min, ext=max, comp=max)
    return args, {k: float(f(vals[k])) for k, f in agg.items()}



# ---------------------------------------------------------------- R2: the suspension's bill (per corner + central)
# Form: a hydropneumatic strut on each steered corner (plunger cylinder in a sliding-pillar guide on the
# kingpin axis, a diaphragm accumulator as the gas spring, an orifice/valve block as the damper), a
# normally-closed 2-way poppet between cylinder and accumulator that locks the strut (oil column) for
# placing, stroke sensors and a small DC power pack for level control. Published units where found.
BORE = 0.040                       # ours: plunger 40 mm
A_PL = math.pi * BORE**2 / 4
BETA_OIL = 1.0e9                   # ours: effective bulk modulus, oil in a steel cylinder and short hose
V_LOCKED = A_PL * 0.10 + 0.05e-3   # ours: oil under the plunger at mid stroke + 0.05 l to the valve
N_GAS = 1.4                        # ours: adiabatic gas spring in ride
LOCK_S = 0.046                     # pub HF_SV08: 46 ms to close (de-energised, normally closed)
COIL_W = 20.0                      # ours: a cartridge valve coil, held open while driving
SUSP_CORNER = [
    (6.0, "ours", "plunger cylinder 40 mm, stroke 200 mm, steel"),
    (10.0, "ours", "sliding-pillar guide on the kingpin axis (carries side and drive loads; 5 kg of it unsprung)"),
    (2.8, "pub", "diaphragm accumulator HYDAC SBO210-0.75 (HYDAC_ACC)"),
    (0.10, "pub", "lock valve HydraForce SV08-20, 2-way poppet, N.C. (HF_SV08)"),
    (1.67, "pub", "valve block with damping orifices (ARGO, smallest)"),
    (0.3, "ours", "stroke sensor"),
    (1.5, "ours", "hoses and fittings"),
]
SUSP_CENTRAL = [
    (12.9, "pub", "level-control power pack 24 V 0.8 kW, 5 l tank (HANSA)"),
    (4.5, "ours", "oil 5 l"),
    (1.67, "pub", "level-control valve block (ARGO)"),
    (0.5, "ours", "controller"),
]
M_SUSP = 4 * sum(m for m, _, _ in SUSP_CORNER) + sum(m for m, _, _ in SUSP_CENTRAL)
MU_CORNER = 25.0 + 30.0 + 5.0      # ours: wheel (scene's 100/4) + wheel drive (327's 120/4) + guide's slider
M_ROVER_2MS = M_ROVER_TODAY + M_SUSP + M_MOTORS_2MS

SPEEDS = [0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 4.0, 5.0]
STEPS = [0.025, 0.050, 0.100]
F_GRID = [1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0]
Z_GRID = [0.15, 0.2, 0.3, 0.4, 0.5]
V_TARGET = 2.0
LIMITS = [
    ("grip", "bay load at the grips (<= 5.0 kN down a mast, >= -4.4 kN up)",
     lambda r: r["grip_hi"] <= GRIP_DOWN_MAX and r["grip_lo"] >= -GRIP_UP_MAX),
    ("tube", "tube stress <= 0.6 Fy (174 MPa)", lambda r: r["sig"] <= SIG_ALLOW),
    ("bolts", "module lockbolt <= 810 N", lambda r: r["bolt"] <= BOLT_ALLOW),
    ("lift-off", "tyre load >= 0 (a wheel lifts)", lambda r: r["wmin"] >= 0.0),
    ("tyre peak", "tyre load <= 2 x 1,500 kg rated", lambda r: r["wmax"] <= TYRE_PEAK_FACTOR * TYRE_RATED),
    ("tip", "one side's two wheels >= 0 (tip)", lambda r: r["side"] >= 0.0),
]


def susp_args(f, z):
    return (("f", f), ("zeta", z), ("mu", MU_CORNER))


def unsprung(k):
    return (M_ROVER_TODAY, k * 1e3, None)


def sprung(f, z, m=None):
    return (m or M_ROVER_2MS, 300e3, susp_args(f, z))


def run_all(jobs):
    jobs = sorted(set(jobs), key=lambda a: a[3])            # slow speeds first: better packing
    with Pool(min(8, os.cpu_count() or 1)) as p:
        return dict(p.map(point, jobs, chunksize=2))


def field_speed(res, rv, h, bays=(9, 8), speeds=SPEEDS):
    """Highest swept speed with every lower speed within every limit, both bays; and what binds."""
    ok = 0.0
    for v in speeds:
        bad = [(key, n) for n in bays for key, _, test in LIMITS if not test(res[(rv, n, h, v)])]
        if bad:
            return ok, v, bad
        ok = v
    return ok, None, []


def binds_text(nxt, bad):
    if nxt is None:
        return "none to 5 m/s"
    keys = {}
    for k, n in bad:
        keys.setdefault(k, []).append(str(n))
    return f"at {nxt:g}: " + ", ".join(f"{k} ({'/'.join(v)})" for k, v in keys.items())


def md(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def worst(res, rv, h, v):
    a, b = res[(rv, 9, h, v)], res[(rv, 8, h, v)]
    return dict(grip=max(a["grip_hi"], b["grip_hi"]), sig=max(a["sig"], b["sig"]) / 1e6,
                wmin=min(a["wmin"], b["wmin"]), wmax=max(a["wmax"], b["wmax"]), side=min(a["side"], b["side"]),
                gmin=min(a["gmin"], b["gmin"]), bolt=max(a["bolt"], b["bolt"]),
                travel=max(a["ext"], a["comp"], b["ext"], b["comp"]))


def choose(res):
    """The least suspension giving 2.0 m/s on 50 mm steps laden, both bays: among (f, zeta) that pass every
    limit at every speed to 2.0 m/s, the least travel; ties to the stiffer spring."""
    passing = []
    for f in F_GRID:
        for z in Z_GRID:
            rv = sprung(f, z)
            sp, _, _ = field_speed(res, rv, 0.05, speeds=[s for s in SPEEDS if s <= V_TARGET])
            if sp >= V_TARGET:
                tr = max(worst(res, rv, 0.05, v)["travel"] for v in SPEEDS if v <= V_TARGET)
                passing.append((tr, -f, z))
    passing.sort()
    tr, mf, z = passing[0]
    return -mf, z, tr, passing


def t_grid(res):
    rows = []
    for f in F_GRID:
        r = [f"{f:g}"]
        for z in Z_GRID:
            rv = sprung(f, z)
            sp, nxt, bad = field_speed(res, rv, 0.05, speeds=[s for s in SPEEDS if s <= V_TARGET])
            tr = max(worst(res, rv, 0.05, v)["travel"] for v in SPEEDS if v <= V_TARGET)
            sg = max(worst(res, rv, 0.05, v)["sig"] for v in SPEEDS if v <= V_TARGET)
            r.append(f"{sp:g}" + ("" if sp >= V_TARGET else f" ({binds_text(nxt, bad)[len(f'at {nxt:g}: '):]})")
                     + f"; {tr*1000:.0f} mm; {sg:.0f} MPa")
        rows.append(r)
    return md(["f Hz \\ zeta"] + [f"{z:g}" for z in Z_GRID], rows)


def t_speed(res, cases):
    rows = []
    for name, rv in cases:
        for h in STEPS:
            sp, nxt, bad = field_speed(res, rv, h)
            w = worst(res, rv, h, max(sp, 0.25))
            rows.append([name, f"{h*1000:.0f}", f"**{sp:g}**" if sp else "< 0.25", binds_text(nxt, bad),
                         f"{w['grip']/1e3:.2f}", f"{w['sig']:.0f}", f"{w['bolt']:.0f}", f"{w['wmin']/1e3:.2f}",
                         f"{w['wmax']/1e3:.1f}", f"{w['side']/1e3:.1f}", f"{w['gmin']:+.2f}",
                         f"{w['travel']*1000:.0f}" if rv[2] else "-"])
    return md(["rover", "step mm", "field speed m/s", "binds next (bay)", "grip max kN", "tube MPa", "bolt N",
               "wheel min kN", "wheel max kN", "side min kN", "rails g min", "travel mm"], rows)


def t_inputs():
    b9, b8 = bay(9), bay(8)
    rows = [
        ("rover mass, unsprung case", f"{M_ROVER_TODAY:,.1f} kg", "der (328: everything counted)"),
        ("rover mass, sprung case", f"{M_ROVER_2MS:,.1f} kg", f"der (328's + R2's suspension {M_SUSP:.1f} + motors 25 ours)"),
        ("unsprung mass a corner (sprung case)", f"{MU_CORNER:.0f} kg", "ours (wheel 25 + wheel drive 30 + slider 5)"),
        ("track / wheelbase", f"{TRACK:.2f} / {WB:.2f} m", "der (140, envelope)"),
        ("body for inertia", f"{BODY_L:.2f} x {BODY_W:.2f} x {BODY_H:.2f} m, CoG {H_ROVER_CG:.2f} m", "der (140) / ours (099)"),
        ("bay of 9: mass, grips, CoG off the masts' midpoint", f"{b9.mass:.1f} kg, {b9.grips[0]:.3f}/{b9.grips[1]:.3f} m, {b9.cg_off:+.3f} m", "der (envelope, parts.md)"),
        ("bay of 8", f"{b8.mass:.1f} kg, {b8.grips[0]:.3f}/{b8.grips[1]:.3f} m, {b8.cg_off:+.3f} m", "der (envelope, 174/176)"),
        ("bay's first bending mode, grips rigid (9 / 8)", f"{b9.first_mode():.2f} / {b8.first_mode():.2f} Hz", "der (099: 6.40 Hz for 9)"),
        ("static grip loads (9 / 8)", f"{b9.grip_static[0]:.0f}, {b9.grip_static[1]:.0f} / {b8.grip_static[0]:.0f}, {b8.grip_static[1]:.0f} N", "der"),
        ("tube axis while driving", f"{H_AXIS:.2f} m", "ours (099, 088)"),
        ("tyre vertical k a wheel, zeta", "300 kN/m, 0.10 (150, 0.14 / 500, 0.05)", "pub (128)"),
        ("tyre 6.50-10: diameter, rating", f"{2*R_WHEEL*1000:.0f} mm, 1,500 kg steer / 1,950 load at 25 km/h", "pub (CAMSO)"),
        ("tyre transient peak allowed", f"{TYRE_PEAK_FACTOR:g} x rated = {TYRE_PEAK_FACTOR*TYRE_RATED/1e3:.1f} kN", "ours"),
        ("mast capacity (bay load at a grip)", f"{GRIP_DOWN_MAX/1e3:.1f} kN down, clamp {GRIP_UP_MAX/1e3:.1f} kN up", "der (179: LL30 10 kN reeved 2:1; 140 grip_force)"),
        ("tube stress allowed, lockbolt allowed", f"{SIG_ALLOW/1e6:.0f} MPa, {BOLT_ALLOW:.0f} N", "ours / pub (099)"),
        ("step profile", "rigid wheel of 0.295 m over a square step; one side = half heave/pitch + roll", "ours (099)"),
        ("roll centre, roll inertia", "at the ground; bay's mass at its height counted", "ours (099 omitted the bay's height)"),
        ("damping of the bay", "2 % at its first mode", "ours (099)"),
    ]
    return md(("input", "value", "basis"), rows)


def t_susp_bill(f, z, tr):
    rv = Rover(M_ROVER_2MS, 300e3, dict(susp_args(f, z)))
    ms = (M_ROVER_2MS - 4 * MU_CORNER + bay(9).mass) / 4
    F = ms * G
    p = F / A_PL
    Vg = N_GAS * F * A_PL / rv.k_s
    k_lock = BETA_OIL * A_PL**2 / V_LOCKED
    rows = [(f"{m:.2f}", b, w) for m, b, w in SUSP_CORNER]
    rows.append((f"**{sum(m for m, _, _ in SUSP_CORNER):.2f}**", "", "**a corner** (x 4)"))
    rows += [(f"{m:.2f}", b, w) for m, b, w in SUSP_CENTRAL]
    rows.append((f"**{M_SUSP:.1f}**", "", f"**suspension, whole rover** (328 assumed 150, ours)"))
    bill = md(("kg", "basis", "item"), rows)
    lock = [k_lock * kt / (k_lock + kt) / 1e3 for kt in (150e3, 300e3, 500e3)]
    notes = [
        f"spring a corner: {rv.k_s/1e3:.1f} kN/m on {ms:.0f} kg sprung (9-module bay), damper {rv.c_s/1e3:.2f} kN s/m; "
        f"static pressure {p/1e5:.0f} bar on the {BORE*1000:.0f} mm plunger, gas {Vg*1e3:.2f} l at it (n {N_GAS}); "
        f"gas sag n g / w^2 = {N_GAS*G/(2*math.pi*f)**2*1000:.0f} mm against travel {tr*1000:.0f} mm",
        f"travel needed: {tr*1000:.0f} mm (largest compression or extension, 50 mm steps to 2 m/s, both bays); "
        f"stroke 200 mm leaves room for 100 mm steps and level control",
        f"locked (valve shut): oil column {k_lock/1e6:.1f} MN/m in series with the tyre: "
        f"{lock[0]:.0f} / {lock[1]:.0f} / {lock[2]:.0f} kN/m a wheel at tyre 150 / 300 / 500 "
        f"(the scene's 150-500 range, {100*(1-lock[0]/150):.1f}-{100*(1-lock[2]/500):.1f} % softer than the tyre alone)",
        f"time to lock: {LOCK_S*1000:.0f} ms (valve, pub); commanded in the last 0.1 s of the stop in the aisle, "
        f"so it is shut when the clock of placed_s starts: 0 s counted. Unlock after release: outside the clock",
        f"power: {4*COIL_W:.0f} W of coils while driving (ours, valves held open; fail-safe locked), level control "
        f"0.8 kW for ~5 s a bay (ours, {0.8*5/3.6:.1f} Wh); no active damping",
        f"fleet mass: + {M_SUSP:.1f} kg a rover for the suspension, + 25 motors (328): {M_ROVER_2MS:,.1f} kg a rover, "
        f"{10*M_ROVER_2MS:,.0f} kg for 10 before R5's battery (328: 2,299.6 / 22,996)",
    ]
    return bill, "\n".join("- " + n for n in notes)


# ---------------------------------------------------------------- R3: the body at 1.29 m
def t_layout():
    half = F328.two_abreast_threshold() / 2
    half_today = BODY_W / 2
    x_kp = TRACK / 2
    rows = []

    def row(item, inner, outer, basis, note=""):
        fits = lambda h: "yes" if outer <= h + 1e-9 else f"no ({(outer - h)*1000:+.1f} mm)"
        rows.append((item, f"{inner:.3f}-{outer:.3f}", fits(half_today), fits(half), basis, note))

    for name, w in TYRE_SEC.items():
        row(f"tyre straight, {name} {w*1000:.0f} mm", x_kp - w / 2, x_kp + w / 2,
            "pub" if "Camso" in name or "BKT" in name else "der (328)",
            f"{(half - x_kp - w/2)*1000:+.1f} mm a side at 1.29")
    sw = TYRE_SEC["Camso 10PR"]
    lat = R_WHEEL * math.sin(ENV["steering_lock"]) + sw / 2 * math.cos(ENV["steering_lock"])
    row("tyre steered +-35 deg (Camso)", x_kp - lat, x_kp + lat, "der",
        "outside both bodies: the corners are open to the wheel today (140: 1.60 m swept)")
    row("wheel drive in the rim, motor inboard (327 class)", 0.24, x_kp, "ours",
        "inboard of the tyre's centre plane; swept +-35 deg it reaches 0.24 m from the centre line")
    row("kingpin bearing on the tyre's centre plane, <= 190 mm across", x_kp - 0.095, x_kp + 0.095, "ours",
        "a 300 mm slewing ring (0.700) would fit only 1.40")
    row("steering actuator (162: SHA40A / Helac L10 + gear stage)", 0.25, 0.45, "der (162) / ours",
        "set inboard of the wheel, driving the kingpin through its gear stage")
    row("suspension strut (R2), on the kingpin axis above the tyre", x_kp - 0.045, x_kp + 0.045, "ours",
        "40 mm plunger in a ~90 mm guide")
    row("accumulator, valve block, sensor (R2) a corner", 0.30, 0.46, "pub/ours",
        "SBO 0.75 l is ~0.12 m across; beside the strut, inboard")
    row("side-shift +-0.245 m with the cradle (at the mast head, >= 0.85 m up)", 0.0, 0.245 + 0.15, "der (140) / ours",
        "above the body; cradle half-width 0.15 ours")
    row("battery (R5) between the wheel stations", 0.0, 0.625, "pub/ours",
        "3.4 m x 1.25 m inside the 1.29 m walls; packs 0.67 x 0.47 x 0.17 m (W48)")
    row("mast guide between the two wheels' drives (at hub height)", 0.0, 0.24, "der / open",
        "<= 0.48 m across at the wheel's Y; set by the track, not the body width; the guide is our design (158)")
    row("side wall between the wheel stations, 20 mm", 0.625, 0.645, "ours", "")
    return md(("item", "from the centre line m", "fits 1.40 (0.700)", "fits 1.29 (0.645)", "basis", "note"), rows)


def t_trucks(m2):
    rows = []
    for label, w, m in (("today, 1.40 m", BODY_W, M_ROVER_TODAY), ("2 m/s, 1.40 m", BODY_W, m2),
                        ("2 m/s, 1.29 m (Camso 179 mm tyres)", 1.29, m2),
                        ("2 m/s, least width with BKT 193 mm tyres (1.293 m)", TRACK + TYRE_SEC["BKT Power Trax HD"], m2)):
        r = [label, f"{m:,.0f}", f"{10*m:,.0f}"]
        for car, stack in (("flatbed 53 ft", False), ("flatbed 53 ft", True)):
            _, k, bind = F328.per_load(car, stack, m, width=w)
            r.append(f"{k} a load, {math.ceil(10 / k)} trucks ({bind})")
        rows.append(r)
    return md(("rover", "kg", "10 rovers kg", "F3 drive-on, 53 ft flatbed", "F5 stacked, 53 ft flatbed"), rows)


# ---------------------------------------------------------------- R4: breakover
def t_breakover():
    ramp = F328.ramp_deg(60 * F328.IN, 30 * F328.FT)          # 9.46 deg (328: 36 ft ramp to a 60 in deck)
    target = ramp + 2.0
    c_need = WB / 2 * math.tan(math.radians(target / 2))
    dc = c_need - CLEAR
    bo = lambda c: math.degrees(2 * math.atan(2 * c / WB))
    b9 = bay(9)
    hcg = lambda dh, H: ((M_ROVER_2MS) * (H_ROVER_CG + dh) + b9.mass * (H + b9.z_cg)) / (M_ROVER_2MS + b9.mass)
    tip0 = 1.62
    rows = [
        ("breakover today", f"{bo(CLEAR):.2f} deg at {CLEAR:.3f} m: margin {bo(CLEAR)-ramp:.2f} deg on the {ramp:.2f} deg ramp", "der (328)"),
        ("clearance for a 2 deg margin", f"{c_need:.3f} m (+{dc*1000:.0f} mm): {bo(c_need):.2f} deg", "der"),
        ("mast: cradle lowest", f"0.85 -> {0.85+dc:.3f} m; placing needs 0.906: margin 56 -> {(0.906-0.85-dc)*1000:.0f} mm", "der (140)"),
        ("mast: cradle highest", f"2.20 -> {2.20+dc:.3f} m (stroke 1.35 m unchanged)", "der"),
        ("stowed height", f"0.85 -> {H_STOW+dc:.3f} m: F5 two tiers still fit ({F328.max_tiers(F328.H_LEGAL - 60*F328.IN, H_STOW+dc)} tiers)", "der (328)"),
        ("centre of mass, laden, axis at 1.10 / 1.80 m", f"+{(hcg(dc,1.10)-hcg(0,1.10))*1000:.0f} / +{(hcg(dc,1.80)-hcg(0,1.80))*1000:.0f} mm "
         f"({hcg(0,1.80):.3f} -> {hcg(dc,1.80):.3f} m)", "der"),
        ("tip (140's 1.62 split, scaled by CoG height at 1.80)", f"{tip0*hcg(0,1.80)/hcg(dc,1.80):.2f} (criterion 1.33)", "der"),
        ("or by the suspension's level control", f"raise the body {dc*1000:.0f} mm for the ramp only, lock, drive on: "
         "no cost to the mast or tip; needs that much stroke above ride height (200 mm stroke has it)", "ours"),
    ]
    return md(("item", "figure", "basis"), rows)


# ---------------------------------------------------------------- R5: battery at 2 m/s
def t_battery():
    m_l = M_ROVER_2MS + bay(9).mass
    roll = lambda m: F328.ENV["drive_rolling_resistance"] * m * G
    p1 = (roll(m_l) + roll(M_ROVER_2MS)) / 2 * 1.0 / 0.85            # W at 1 m/s, mean of laden/unladen
    hotel = 71.3 + 150 + 200 + 4 * COIL_W                              # 328's hotel + R2's coils
    rows = []
    reach2 = F328.reach(10, 2.0, F328.CYCLE_J, F328.IN_CELL_J)
    for label, share_fn in (
            ("328's duty (site model: 26.8 % of a shift driving at 1 m/s; same distances at 2 m/s)",
             lambda: (0.268 / 2.0)),
            (f"10 rovers at their 2 m/s reach ({reach2:,.0f} m of path from the cell, line J)",
             lambda: 2 * F328.drive_s(reach2, 2.0) / (10 * F328.CYCLE_J))):
        share = share_fn()
        drive_kwh = p1 * 2.0 * share * 10 / 1000
        kwh = drive_kwh + hotel * 10 / 1000
        need = kwh / 0.8
        n_mod = math.ceil(need / 5.12)
        rows.append([label, f"{share:.1%}", f"{drive_kwh:.1f}", f"{hotel*10/1000:.1f}", f"{kwh:.1f}",
                     f"{need:.1f}", f"{n_mod} x 5.12 kWh = {n_mod*5.12:.1f} kWh, {n_mod*50.5:.0f} kg",
                     f"{n_mod*50.5-100:+.0f}"])
    return md(("duty, 10 h shift", "driving", "drive kWh", "masts, steering, sensors, controls, valves kWh",
               "total kWh", "at 80 % usable kWh", "pack (Rolls S48-100LFP, pub)", "kg vs 328's 100"), rows), rows


# ---------------------------------------------------------------- main
def all_tables():
    cases_u = [(f"unsprung, tyres {k} kN/m", unsprung(k)) for k in (150, 300, 500)]
    cases_u.append(("unsprung, tyres 100 kN/m zeta 0.05 (099's tyre, ours)", unsprung(100)))
    jobs = [(rv, n, h, v) for _, rv in cases_u for n in (9, 8) for h in STEPS for v in SPEEDS]
    jobs += [(sprung(f, z), n, 0.05, v) for f in F_GRID for z in Z_GRID for n in (9, 8)
             for v in SPEEDS if v <= V_TARGET]
    res = run_all(jobs)
    f, z, tr, _ = choose(res)
    cases_s = [(f"suspension {f:g} Hz, zeta {z:g} (least for 2 m/s)", sprung(f, z)),
               ("suspension 1.5 Hz, zeta 0.3 (099's case, 328)", sprung(1.5, 0.3))]
    jobs = [(rv, n, h, v) for _, rv in cases_s for n in (9, 8) for h in STEPS for v in SPEEDS]
    res.update(run_all([j for j in jobs if j not in res]))
    bill, notes = t_susp_bill(f, z, tr)
    batt, brows = t_battery()
    m2 = M_ROVER_2MS + float(brows[0][-1])
    parts = [
        ("inputs", t_inputs()),
        ("speed", t_speed(res, cases_u + cases_s)),
        ("grid", t_grid(res)),
        ("susp_bill", bill),
        ("susp_notes", notes),
        ("layout", t_layout()),
        ("trucks", t_trucks(m2)),
        ("breakover", t_breakover()),
        ("battery", batt),
        ("summary", "\n".join("- " + s for s in (
            f"field speed today (unsprung, 300 kN/m, 50 mm): {field_speed(res, unsprung(300), 0.05)[0]:g} m/s",
            f"least suspension for {V_TARGET:g} m/s on 50 mm: {f:g} Hz, zeta {z:g}, travel {tr*1000:.0f} mm; "
            f"its field speed 25/50/100 mm: " + " / ".join(f"{field_speed(res, sprung(f, z), h)[0]:g}" for h in STEPS) + " m/s",
            f"rover at 2 m/s: {m2:,.1f} kg (suspension {M_SUSP:.1f}, motors 25, battery at 328's duty); 10 rovers {10*m2:,.0f} kg",
            f"trucks for 10 at 1.29 m, drive-on (F3): {math.ceil(10 / F328.per_load('flatbed 53 ft', False, m2, width=1.29)[1])}",
        ))),
    ]
    return parts


def main():
    parts = all_tables()
    text = "\n\n".join(f"<!-- table:{k} -->\n{v}\n<!-- /table:{k} -->" for k, v in parts)
    print(text)
    print("\nSOURCES\n" + "\n".join(f"- **{k}**: {v}" for k, v in SOURCES.items()))
    if "--check" in sys.argv:
        with open(os.path.join(HERE, "README.md")) as fh:
            readme = fh.read()
        bad = [k for k, v in parts if f"<!-- table:{k} -->\n{v}\n<!-- /table:{k} -->" not in readme]
        print("\nCHECK:", "README.md holds every table" if not bad else f"README.md differs: {bad}")
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
