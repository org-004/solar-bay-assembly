"""Task 276, R2: P6's floor on the rover under the limits as they stand.
Model: the drive moves the wheels (m_w 100 kg, kWheelMass); the body, masts and bay (M_b =
1500 + 60 + bay kg, AboveTyres) ride on the tyres' along spring k = M_b w^2, w the scene's surge
mode (2.29 / 2.92 / 3.44 Hz at 150 / 300 / 500 kN/m). Drive force F = m_w a + k e
(e = wheels - body) with |F| <= 2,500 N (kDriveForce) at every step's start and end. The bay's
end (the body) goes D from rest to rest, never past D, with no residual surge (e = e' = 0 at the
end), its speed <= v_e until it has passed the lead-in's end s2. Piecewise-constant wheel
acceleration on a 5 ms grid; the least feasible time by LP (scipy HiGHS), bisection on N."""
import math
import numpy as np
from scipy.optimize import linprog

def build(N, dt, Mb, w, mw=100.0):
    c, s = math.cos(w * dt), math.sin(w * dt)
    x = np.zeros((N + 1, N)); v = np.zeros((N + 1, N)); e = np.zeros((N + 1, N)); ed = np.zeros((N + 1, N))
    for k in range(N):
        ak = np.zeros(N); ak[k] = 1.0
        x[k + 1] = x[k] + v[k] * dt + ak * dt * dt / 2
        v[k + 1] = v[k] + ak * dt
        p = ak / w**2
        e[k + 1] = p + (e[k] - p) * c + ed[k] / w * s
        ed[k + 1] = -(e[k] - p) * w * s + ed[k] * c
    ks = Mb * w * w
    I = np.eye(N)
    Fs = mw * I + ks * e[:N]          # at each step's start
    Fe = mw * I + ks * e[1:]          # at each step's end
    return x, v, e, ed, Fs, Fe

def feasible(N, K2s, dt, D, s2, ve, Mb, w, F=2500.0, vmax=1.0):
    x, v, e, ed, Fs, Fe = build(N, dt, Mb, w)
    y, yd = x - e, v - ed
    A = np.vstack([Fs, -Fs, Fe, -Fe, y, -v, v])
    b = np.concatenate([np.full(4 * N, F), np.full(N + 1, D), np.zeros(N + 1), np.full(N + 1, vmax)])
    Aeq = np.vstack([y[N], v[N], e[N], ed[N]]); beq = np.array([D, 0, 0, 0])
    for K2 in K2s:
        if K2 >= N: break
        A2 = np.vstack([A, yd[:K2 + 1], -y[K2:K2 + 1]])
        b2 = np.concatenate([b, np.full(K2 + 1, ve), [-s2]])
        r = linprog(np.zeros(N), A_ub=A2, b_ub=b2, A_eq=Aeq, b_eq=beq, bounds=[(None, None)] * N, method="highs")
        if r.status == 0: return True
    return False

def floor(D, s2, ve, Mb, hz, dt=0.005):
    w = 2 * math.pi * hz
    k0 = int(s2 / ve / dt)
    ok = lambda N: feasible(N, range(k0, k0 + 24, 2), dt, D, s2, ve, Mb, w)
    lo, hi = k0, 2 * k0 + 60
    while not ok(hi): lo, hi = hi, hi + 40
    while hi - lo > 1:
        m = (lo + hi) // 2
        if ok(m): hi = m
        else: lo = m
    return hi * dt

def rigid(D, s2, ve, M, F=2500.0):
    a = F / M
    t1 = ve / a
    t_cross = (s2 - ve * t1 / 2) / ve
    vp = math.sqrt(a * (D - s2) + ve * ve / 2)
    return t1 + t_cross + (vp - ve) / a + vp / a

if __name__ == "__main__":
    D, s2 = 0.1025, 0.0085
    sense = 0.010 + 0.005 / 2
    print("D %.1f mm, lead-in end %.1f mm; the sensing lead %.4f s added to the floor" % (D * 1e3, s2 * 1e3, sense))
    print("bay kN/m  Hz    v_e    rigid_s  floor_s")
    for bay, Mb in ((9, 1500 + 60 + 410.3), (8, 1500 + 60 + 365.3)):
        for kn, hz in ((150, 2.29), (300, 2.92), (500, 3.44)):
            for ve in (0.03, 0.06):
                print("%d   %d   %.2f  %.3f  %.3f    %.3f" % (bay, kn, hz, ve, rigid(D, s2, ve, Mb + 100) + sense,
                                                         floor(D, s2, ve, Mb, hz) + sense), flush=True)
