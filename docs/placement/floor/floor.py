"""Run 123: a floor for P3, P6 and P7 of the bay's placement under the force limits.

    python3 -I docs/placement/floor/floor.py > docs/placement/floor/floor.out

Pure Python 3 (no packages). Every figure is read from field_placement/ at 0dd54e2
(cited by name) or measured there by run 117; floor.md explains each bound and why no
controller within the limits and the model can beat it. Output is deterministic.
"""

import math

# --- The model (field_placement/, 0dd54e2) -------------------------------------------
G = 9.81
M_BAY = 410.3                    # kBayMass
L_BAY = 10.616                   # kBayLength
EI = 4.18e5                      # kBayEI
EA = 2.0e11 * 1.1404e-3          # kTubeEA
L_HOLD = 2.288                   # kHoldHalfSpan
R_FAR = L_BAY - 0.5              # end face to far point (kFarY - kEndY)
R3 = L_BAY / 2 - L_HOLD          # end face to hold_3
R7 = L_BAY / 2 + L_HOLD          # end face to hold_7
R_CG = L_BAY / 2
L_OH = L_BAY / 2 - L_HOLD        # an overhang, 3.020 m
M_OH = M_BAY / L_BAY * L_OH      # its mass
CAR = {"Y": 230.0, "X": 130.0, "Z": 80.0}   # kCarriageMass behind each axis
W = M_BAY * G
I_C = M_BAY * L_BAY ** 2 / 12    # pitch inertia about the centre (LinkInertial)
I_E = M_BAY * L_BAY ** 2 / 3     # about the end face
NECK = 0.100                     # kNeckLength
KV = 6.0e4                       # ServoOf: kv of the Y, X, Z servos (pitch: kv * 2 l^2)

# Limits as they stand (R1): label, value, basis.
F_AX = 1500.0     # net axial joint force (ours, run 104)
F_CR = 3000.0     # each cradle, X and Z (the model's choice)
F_Y = 2500.0      # Y servo (ServoOf(0), the model's choice)
F_XS = 6000.0     # X servo (ServoOf(1))

# Sensors (placement_run.cc)
SIG_NECK = 0.00005   # kNeckSigma, m per frame
SIG_SADDLE = 0.0005  # kSaddleSigma
FRAME = 0.010        # kFramePeriod
SIG_INCL = 1e-5      # inclinometer, rad
SIG_F = 5.0          # kForceSigma
H_CAR = 1.79 + 0.2   # carriage height over the portal's pivot (carriage_height + arrival rise)

# Run 117 (0dd54e2), zero errors, measured with placement_sweep --baseline --trace.
R117 = {"P2": 0.580, "P3": 0.750, "P6": 1.552, "P7": 1.350, "rest": 0.121}
R100 = {"P2": 1.110, "P3": 0.359, "P6": 0.447, "P7": 0.200, "rest": 0.481}
FAR_ZERO = 0.3438        # far point over its seat at P6's end (trace, t = 3.00 s)
PITCH_P2_ZERO = 0.0317   # P2's pitch move, rad (trace: q4 0 -> 0.0317)
SADDLE_SHARE = 0.46      # saddle B's share of the bay, zero errors (--baseline)
TILT_ZERO = 2.06         # neck tilt at arrival, deg (--baseline)

# Draw bounds (SampleDraw) for the 200-draw worst case.
DRAW = {"portal_y": 0.10, "portal_x": 0.15, "heading": math.radians(1.0),
        "pitch": math.radians(1.1), "pile_z": 0.02, "pile_x": 0.015}

K_SIGMA = 3.0   # the seat's and the landing's bands: +-3 sigma of what the camera can know


def rest_to_rest(d, a_acc, a_dec, v_end=0.0):
    """Least time to cover d from rest, accelerating at most a_acc and braking at most a_dec,
    arriving at v_end (the bang-bang bound)."""
    vp = math.sqrt((2 * d + v_end ** 2 / a_dec) / (1 / a_acc + 1 / a_dec))
    return vp / a_acc + (vp - v_end) / a_dec, vp


def oscillator_transfer(r):
    """Least normalised time (radians of the mode) to move an undamped mode from rest at its
    equilibrium under the force r (|r| <= 1 of the force bound) to rest at its equilibrium
    under none, with the force bounded by 1: two bang-bang arcs in the phase plane."""
    x = (r * r + 2 * r) / 4
    y = math.sqrt(max(0.0, 1 - (x - 1) ** 2))
    return math.atan2(y, x + 1) + math.acos(1 - x)


# --- A beam model of the two bays on their supports (for P7.2's mode) -----------------
def solve(a, b):
    n = len(a)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(m[r][c]))
        m[c], m[p] = m[p], m[c]
        for r in range(c + 1, n):
            f = m[r][c] / m[c][c]
            if f:
                for k in range(c, n + 1):
                    m[r][k] -= f * m[c][k]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (m[r][n] - sum(m[r][k] * x[k] for k in range(r + 1, n))) / m[r][r]
    return x


def supported_mode(fixity):
    """First vertical mode (rad/s) of the placed and the new bay as one continuous beam
    (the seated joint taken rigid: the stiffest reading, so the shortest time), the placed
    bay's plain end on a pitch spring of fixity u (placement_model.cc), saddle A 0.5 m before
    the shoulder, saddle B 0.5 m before the new bay's far end, the new bay's span between
    the grips rigid (EI x 1000). The carriage's masses are left out (lighter: faster)."""
    xs = [-L_BAY + i * L_BAY / 40 for i in range(41)] + [i * L_BAY / 40 for i in range(1, 41)]
    for extra in (-0.5, R3, R7, R_FAR):
        xs.append(extra)
    xs = sorted(set(round(x, 6) for x in xs))
    n = 2 * len(xs)
    K = [[0.0] * n for _ in range(n)]
    M = [[0.0] * n for _ in range(n)]
    mu = M_BAY / L_BAY
    for e in range(len(xs) - 1):
        le = xs[e + 1] - xs[e]
        mid = (xs[e + 1] + xs[e]) / 2
        ei = EI * (1000.0 if R3 < mid < R7 else 1.0)
        k = [[12, 6 * le, -12, 6 * le], [6 * le, 4 * le * le, -6 * le, 2 * le * le],
             [-12, -6 * le, 12, -6 * le], [6 * le, 2 * le * le, -6 * le, 4 * le * le]]
        mm = [[156, 22 * le, 54, -13 * le], [22 * le, 4 * le * le, 13 * le, -3 * le * le],
              [54, 13 * le, 156, -22 * le], [-13 * le, -3 * le * le, -22 * le, 4 * le * le]]
        dof = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]
        for i in range(4):
            for j in range(4):
                K[dof[i]][dof[j]] += ei / le ** 3 * k[i][j]
                M[dof[i]][dof[j]] += mu * le / 420 * mm[i][j]
    u = min(fixity, 0.98)
    K[1][1] += u / (1 - u) * 3 * EI / (L_BAY - 0.5)
    fixed = {0, 2 * xs.index(-0.5), 2 * xs.index(round(R_FAR, 6))}
    free = [i for i in range(n) if i not in fixed]
    Kf = [[K[i][j] for j in free] for i in free]
    Mf = [[M[i][j] for j in free] for i in free]
    v = [1.0] * len(free)
    lam = 0.0
    for _ in range(60):  # inverse iteration
        mv = [sum(Mf[i][j] * v[j] for j in range(len(free))) for i in range(len(free))]
        w = solve(Kf, mv)
        num = sum(w[i] * mv[i] for i in range(len(free)))
        mw = [sum(Mf[i][j] * w[j] for j in range(len(free))) for i in range(len(free))]
        den = sum(w[i] * mw[i] for i in range(len(free)))
        lam = num / den
        s = math.sqrt(den)
        v = [x / s for x in w]
    return math.sqrt(lam)


def p6(f_y=F_Y, f_ax=F_AX, m_car_y=CAR["Y"], m_car_seat=CAR["Y"], label="limits as they stand"):
    """P6: the slide over the neck and the seat."""
    m_y = M_BAY + m_car_y
    a_acc = f_y / m_y
    a_dec = (f_y + f_ax) / m_y          # the servo and, at most, the joint's axial force
    t_slide, v_peak = rest_to_rest(NECK, a_acc, a_dec)
    k_oh = EA / L_OH                    # the near overhang's axial stiffness (run 117)
    k_imp = k_oh
    # The least mass behind it (117: ~520-640 kg); a series spring in the Y carriage leaves
    # the carriage's mass behind the spring, out of the seat's impact.
    m_min = M_BAY - M_OH + m_car_seat
    z = math.sqrt(k_imp * m_min)        # seat force per contact speed, N s/m
    v_seat = math.sqrt(f_ax ** 2 + 2 * f_ax * f_y) / z   # braking at the servo limit
    n_frames = 5 + t_slide / FRAME
    sig = math.sqrt(SIG_NECK ** 2 / n_frames + (SIG_INCL * H_CAR) ** 2 + (SIG_F / k_oh) ** 2)
    t_band = 2 * K_SIGMA * sig / v_seat
    t_touch = 0.5 * math.pi / math.sqrt(k_imp / m_min)
    return {"label": label, "a_acc": a_acc, "a_dec": a_dec, "v_peak": v_peak, "t_slide": t_slide,
            "z": z, "v_seat": v_seat, "sigma": sig, "t_band": t_band, "t_touch": t_touch,
            "floor": t_slide + t_band + t_touch}


def p7(far, f_cr=F_CR, share=SADDLE_SHARE, omega=None, label="limits as they stand"):
    """P7: the turn about the end onto saddle B, then the cradles' unload."""
    phi = far / R_FAR
    m_joint = W * R_CG - share * W * R_FAR       # the seated joint's moment (static, 117)
    a_acc = (W * R_CG + f_cr * (R3 + R7)) / I_E                 # cradles pull down
    a_dec = (f_cr * (R3 + R7) + max(0.0, m_joint) - W * R_CG) / I_E
    # Landing: a sudden stop of the far point loads the far cradle through the servos'
    # damping: dZ7 = kv (r_cg + l * 2 l / (2 l)) / 2 / r_far per m/s of the far point.
    dz7 = KV * (R_CG + 2 * L_HOLD) / 2 / R_FAR
    v_land = 2 * f_cr / dz7
    n_frames = 3 + 0.3 / FRAME
    band = 2 * K_SIGMA * SIG_SADDLE / math.sqrt(n_frames)
    t_turn, w_peak = rest_to_rest(phi, a_acc, a_dec, v_land / R_FAR)
    t_band = band / v_land
    r = share * W / (2 * f_cr)                   # saddle B's share leaves the two cradles
    t_unload = oscillator_transfer(min(r, 1.0)) / omega
    return {"label": label, "phi": phi, "m_joint": m_joint, "a_acc": a_acc, "a_dec": a_dec,
            "v_land": v_land, "t_turn": t_turn, "w_peak": w_peak, "t_band": t_band,
            "r": r, "t_unload": t_unload, "floor": t_turn + t_band + t_unload}


def p23(d_y, d_x, pitch, f_y=F_Y, f_cr=F_CR):
    """P2 + P3 together: the coarse move to rest (its momentum bounds per axis)."""
    t = {}
    t["Y"] = 2 * math.sqrt(d_y * (M_BAY + CAR["Y"]) / f_y)
    t["X"] = 2 * math.sqrt(d_x * max(M_BAY / (2 * f_cr), (M_BAY + CAR["X"]) / F_XS))
    alpha = 2 * (f_cr - W / 2) * L_HOLD / I_C
    t["pitch"] = 2 * math.sqrt(pitch / alpha)
    return t, alpha


def main():
    out = []
    p = out.append
    p("Run 123: floors for P3, P6 and P7 under the force limits (field_placement/ at 0dd54e2)")
    p("")
    p("Model: bay %.1f kg, I about the centre %.0f kg m^2, about the end %.0f; overhang %.3f m,"
      " %.1f kg, EA/L %.3g N/m" % (M_BAY, I_C, I_E, L_OH, M_OH, EA / L_OH))
    p("Limits: axial %.0f N (ours, 104); cradle X/Z %.0f N, Y servo %.0f N, X servo %.0f N (model)"
      % (F_AX, F_CR, F_Y, F_XS))

    # P6
    p("")
    p("P6, the slide and the seat (same at zero errors and at the worst draw: the neck is 100 mm)")
    a = p6()
    p("  slide: %.3f m, accel <= %.3f m/s^2 (Y servo / %.1f kg), brake <= %.3f (servo + axial),"
      " peak %.3f m/s: %.3f s" % (NECK, a["a_acc"], M_BAY + CAR["Y"], a["a_dec"], a["v_peak"],
                                  a["t_slide"]))
    p("  seat: %.0f N s/m (run 117 measured 219,000 at 640 kg), contact <= %.4f m/s at %.0f N"
      % (a["z"], a["v_seat"], F_AX))
    p("  band +-%.0f sigma of %.4f mm: %.4f s; force rise (quarter period): %.4f s"
      % (K_SIGMA, a["sigma"] * 1e3, a["t_band"], a["t_touch"]))
    p("  floor P6 = %.3f s   (117: %.3f s; 100: %.3f s)" % (a["floor"], R117["P6"], R100["P6"]))
    p6f = a["floor"]

    # P7
    p("")
    w1 = {u: supported_mode(u) for u in (0.0, 0.95)}
    for u, w in sorted(w1.items()):
        p("Bays on their supports, seated joint rigid, fixity %.2f: first mode %.2f Hz" % (u, w / 2 / math.pi))
    omega = max(w1.values())   # the stiffer: the shorter bound
    far_worst = R_FAR * math.tan(math.radians(TILT_ZERO) + 2 * DRAW["pile_z"] / (L_BAY - 0.5)) \
        * FAR_ZERO / (R_FAR * math.tan(math.radians(TILT_ZERO))) + 2 * DRAW["pile_z"]
    p7f = {}
    for name, far in (("zero errors", FAR_ZERO), ("worst draw", far_worst)):
        b = p7(far, omega=omega)
        p("P7, %s: far point %.3f m over its seat, turn %.4f rad about the end" % (name, far, b["phi"]))
        p("  turn: accel <= %.3f rad/s^2 (gravity + cradles pulling), brake <= %.3f (cradles at"
          " %.0f N, the joint's %.0f N m helping), land <= %.3f m/s: %.3f s"
          % (b["a_acc"], b["a_dec"], F_CR, b["m_joint"], b["v_land"], b["t_turn"]))
        p("  landing band +-%.0f sigma of the saddle: %.4f s" % (K_SIGMA, b["t_band"]))
        p("  unload: %.0f%% of the bay to saddle B, %.3f of the cradles' bound, mode %.2f Hz: %.3f s"
          % (100 * SADDLE_SHARE, b["r"], omega / 2 / math.pi, b["t_unload"]))
        p("  floor P7 = %.3f s   (117: %.3f s; 100: %.3f s)" % (b["floor"], R117["P7"], R100["P7"]))
        p7f[name] = b["floor"]

    # P3 (with P2)
    p("")
    d_y0 = 0.15                     # kArrivalGap: the end face to the neck's tip
    t0, alpha = p23(d_y0, 0.0, PITCH_P2_ZERO)
    d_yw = d_y0 + DRAW["portal_y"]
    d_xw = DRAW["portal_x"] + DRAW["pile_x"] + R_CG * math.tan(DRAW["heading"])
    pitch_w = math.radians(TILT_ZERO) + DRAW["pitch"] + 2 * DRAW["pile_z"] / (L_BAY - 0.5)
    tw, _ = p23(d_yw, d_xw, pitch_w)
    p("P2+P3, the coarse move to rest (pitch accel <= %.3f rad/s^2 at the cradles' Z limit)" % alpha)
    p("  zero errors: Y %.3f m %.3f s, pitch %.4f rad %.3f s -> %.3f s"
      % (d_y0, t0["Y"], PITCH_P2_ZERO, t0["pitch"], max(t0.values())))
    p("  worst draw:  Y %.3f m %.3f s, X %.3f m %.3f s, pitch %.4f rad %.3f s -> %.3f s"
      % (d_yw, tw["Y"], d_xw, tw["X"], pitch_w, tw["pitch"], max(tw.values())))
    p3_zero = max(0.0, max(t0.values()) - R117["P2"])
    p("  floor P3 = max(0, P2+P3 floor - 117's P2 %.3f) = %.3f s   (117: %.3f s; 100: %.3f s)"
      % (R117["P2"], p3_zero, R117["P3"], R100["P3"]))

    # Totals
    p("")
    p("Totals at zero errors (s)")
    floors = {"P3": p3_zero, "P6": p6f, "P7": p7f["zero errors"]}
    p("  %-6s %8s %8s %8s %8s" % ("phase", "117", "floor", "gap", "100"))
    for k in ("P3", "P6", "P7"):
        p("  %-6s %8.3f %8.3f %8.3f %8.3f" % (k, R117[k], floors[k], R117[k] - floors[k], R100[k]))
    s117 = sum(R117[k] for k in floors)
    sfl = sum(floors.values())
    p("  %-6s %8.3f %8.3f %8.3f %8.3f" % ("sum", s117, sfl, s117 - sfl,
                                         sum(R100[k] for k in floors)))
    total = R117["P2"] + R117["rest"] + sfl
    p("  total with 117's P2 and rest: %.3f s (117 4.352 measured, run 100's floor 2.600)" % total)
    p("  total with P2+P3 floored together: %.3f s" % (max(t0.values()) + p6f + p7f["zero errors"]
                                                         + R117["rest"]))
    p("  P2+P3 together: floor %.3f s against 117's %.3f s" % (max(t0.values()), R117["P2"] + R117["P3"]))

    # R3: levers
    p("")
    p("R3: seconds off the floor of P3+P6+P7 at zero errors, per lever")
    base6, base7 = p6f, p7f["zero errors"]

    def lever(name, f6, f7):
        p("  %-52s P6 %+.3f  P7 %+.3f  sum %+.3f" % (name, f6 - base6, f7 - base7,
                                                     (f6 - base6) + (f7 - base7)))
    lever("Y carriage series spring (its 230 kg off the seat)",
          p6(m_car_seat=0.0)["floor"], base7)
    lever("axial limit 1.5 -> 3.0 kN (reacted on the placed tube)",
          p6(f_ax=3000)["floor"], base7)
    lever("axial limit 1.5 -> 11.5 kN (placed bay latched, 112's latch)",
          p6(f_ax=11500)["floor"], base7)
    lever("axial limit 1.5 -> 1.427 kN (saddle friction, mu 0.3)",
          p6(f_ax=1427)["floor"], base7)
    lever("portal pitch 2.66 Hz stiffer or damped (any figure)", base6, base7)
    lever("cradle Z 3.0 -> 4.5 kN", base6, p7(FAR_ZERO, f_cr=4500, omega=omega)["floor"])
    t4, _ = p23(d_y0, 0.0, PITCH_P2_ZERO, f_cr=4500)
    p("  cradle Z 4.5 kN: P2+P3's pitch bound from %.3f to %.3f s (Y still binds at %.3f)"
      % (t0["pitch"], t4["pitch"], t4["Y"]))
    lever("Y servo 2.5 -> 5.0 kN", p6(f_y=5000)["floor"], base7)
    lever("lower arrival: far point 0.1 m lower over its seat", base6,
          p7(FAR_ZERO - 0.1, omega=omega)["floor"])
    t2, _ = p23(d_y0, 0.0, PITCH_P2_ZERO, f_y=5000)
    p("  Y servo 5.0 kN also takes P2+P3's floor from %.3f to %.3f s" % (max(t0.values()), max(t2.values())))
    print("\n".join(out))


if __name__ == "__main__":
    main()
