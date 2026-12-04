"""Run 169: the rover beneath the modules on sloped and undulating rows. Arithmetic only.
python3 -I docs/rover-slopes/rover169.py   (stdlib, < 5 s). Units SI, angles printed in degrees.
Basis: pub (published), der (derived here or in a named run), ours (assumed).

Frames: Y along the row from the new bay's plain end (the joint) towards its own neck; Z up (vertical).
The placed bay ends at Y = 0 (its neck); its last pile, pile A, is 0.5 m before the joint (Y = -0.5);
the new bay's pile, pile B, is at Y = 10.116 (one pile per bay, the matched plan, field.md).
Pile tops P are vertical reveals above the local ground; the seated axis is P + SEAT over the pile top.
The rover's wheels stand under hold_3 / hold_7 (wheelbase = mast spacing); a cradle height h is the
distance along the masts (normal to the line through the two wheel contacts) from that line to the
tube's bottom, as the envelope's 0.85-2.20 m is.
"""
import json, math, os

g = 9.81
D = math.degrees
R = math.radians

# ---------------- the envelope (interfaces/rover_envelope.json on main) ----------------
_here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_here, "..", "..", "interfaces", "rover_envelope.json")) as f:
    ENV = {fd["name"]: fd["value"] for fd in json.load(f)["fields"]}
R_TUBE = 0.062
CR_LO = ENV["tube_axis_height_min"] - R_TUBE          # 0.850 cradle (tube bottom) lowest
CR_HI = ENV["tube_axis_height_max"] - R_TUBE          # 2.200 highest
SECTION = 10.616
PITCH_MAX = D(math.atan(ENV["end_height_difference"] / SECTION))   # 3.0 deg
ROLL_MAX = D(ENV["rotation_max"])                     # 10 deg
SIDE_SHIFT = ENV["cradle_side_shift_max"]             # 0.245
WB, TRACK = ENV["wheelbase"], ENV["track"]
GROUND_CLR = ENV["ground_clearance"]
M_ROVER, M_GRIP = ENV["mass"], ENV["payload"]
HOLD3 = SECTION / 2 + ENV["mast_y_min"]               # 3.020
HOLD7 = SECTION / 2 + ENV["mast_y_max"]               # 7.596
MAST = HOLD7 - HOLD3                                  # 4.576
BODY_TOP, BODY_END = 0.70, 0.312                      # rover.md / envelope 'height', 'length' bases (140)
H_ROVER = 0.45                                        # rover CG (140, ours)

# ---------------- the bay and the field (run 140's constants, parts.md, field.md) ----------------
STRAP_BOTTOM, RAIL_FOOT, RAIL_TOP, MOD_TOP = -0.095, 0.044, 0.124, 0.154   # rel. axis (bay_hardware.h)
RAIL_HALF_X, MOD_HALF_X = 0.23, 2.382 / 2
M_BAY = 410.3
BAY_CG_ABOVE_AXIS = (291.6 * (0.124 + 0.015) + 23.5 * 0.08) / M_BAY      # run 100, der
SEAT = 0.0877                     # axis over pile top (placement_model.h, ours)
SADDLE_TOP = -R_TUBE + 0.10       # rel. seated axis (140, ours)
PILE_TOL_Z = 0.020                # pile top +-20 mm (Trina, pub)
Z_RANGE = 0.10                    # joint height correction band (089), used as 140 did
C_V = 0.050                       # C16: 50 mm while driving or moving the masts
ENTRY_RAISE = MOD_TOP + PILE_TOL_Z + C_V - STRAP_BOTTOM       # 0.319 over seated (140)
HANDOVER_RAISE = 0.180            # rover.md (161/162): hand-over pose, axis over seated
Y_A, Y_B = -0.5, SECTION - 0.5    # pile A (placed bay's last), pile B (the new bay's)
PILES = (1.1, 1.8)                # pile tops (envelope basis, 140)
EI = 4.18e5                       # 124 x 3.0 (field.md)
q_bay = M_BAY * g / SECTION       # 379 N/m, finished bay
q_tube = 88.0                     # bare tube (field.md)
QR = q_bay / q_tube
# The placed bay's neck points up: field.md gives 0.26-0.52 deg for a bare tube (q 88 N/m); a finished
# bay carries QR times the load, so its neck rises QR times as much (linear beam, der).
RISE = (0.26 * QR, 0.52 * QR)
# The carried bay, clamped at hold_3, droops over its 3.020 m plain-end overhang (cantilever, der).
DROOP_ANG = D(q_bay * HOLD3 ** 3 / (6 * EI))
DROOP_DISP = q_bay * HOLD3 ** 4 / (8 * EI)
# Pile top error +-20 mm at each of the placed bay's piles tilts its line by up to:
EPS_PILE = D(math.atan(2 * PILE_TOL_Z / SECTION))
# Seated new bay between the joint (Y 0) and pile B: sag at the holds, propped (joint fixed) to simply supported.
L_S = Y_B
def sag_ss(y): return q_bay * y * (L_S ** 3 - 2 * L_S * y ** 2 + y ** 3) / (24 * EI)
def sag_pp(y): return q_bay * y ** 2 * (3 * L_S ** 2 - 5 * L_S * y + 2 * y ** 2) / (48 * EI)
SAG = {HOLD3: (sag_pp(HOLD3), sag_ss(HOLD3)), HOLD7: (sag_pp(HOLD7), sag_ss(HOLD7))}

def hr(t): print("\n== " + t + " ==")

hr("Inputs (envelope from interfaces/rover_envelope.json; bay and field from 140, field.md, parts.md)")
print(f"cradle {CR_LO:.3f}-{CR_HI:.3f} m, pitch +-{PITCH_MAX:.2f} deg, roll +-{ROLL_MAX:.1f} deg, side-shift +-{SIDE_SHIFT}, "
      f"wheelbase {WB}, track {TRACK}, holds {HOLD3:.3f}/{HOLD7:.3f} (masts {MAST:.3f} apart)")
print(f"finished bay q {q_bay:.0f} N/m = {QR:.2f} x bare tube. Placed neck rises {RISE[0]:.2f}-{RISE[1]:.2f} deg (der, field.md x {QR:.2f});"
      f" carried plain end droops {DROOP_ANG:.2f} deg, {1000*DROOP_DISP:.1f} mm (der); pile error tilts the placed line +-{EPS_PILE:.2f} deg")
print(f"seated new bay sags at hold_3 {1000*SAG[HOLD3][0]:.0f}-{1000*SAG[HOLD3][1]:.0f} mm, hold_7 {1000*SAG[HOLD7][0]:.0f}-{1000*SAG[HOLD7][1]:.0f} mm"
      f" (joint fixed - joint pinned, der); entry raise {ENTRY_RAISE:.3f}, hand-over {HANDOVER_RAISE:.3f} over seated")

# ============================== the ground ==============================
class Ground:
    """Grade theta behind pile A; slope theta + delta from pile A on (a kink at pile A, the undulation
    the string takes between the placed bay and the new one), or the kink at pile B (benign); plus an
    optional crest (dg > 0) or dip (dg < 0) between the piles with its peak under the rover's centre,
    kink dg at the peak, piles unmoved."""
    def __init__(self, theta, delta=0.0, at="A", dg=0.0):
        self.t, self.d, self.at, self.dg = R(theta), R(delta), at, R(dg)
        yk = Y_A if at == "A" else Y_B
        self.yk = yk
        ym = SECTION / 2
        self.ym = ym
        self.e = self.dg / (1 / (ym - Y_A) + 1 / (Y_B - ym))     # peak height for a kink dg
    def base(self, y):
        z = y * math.tan(self.t)
        if y > self.yk:
            z += (y - self.yk) * (math.tan(self.t + self.d) - math.tan(self.t))
        return z
    def __call__(self, y):
        z = self.base(y)
        if Y_A < y < Y_B and self.e:
            z += self.e * ((y - Y_A) / (self.ym - Y_A) if y <= self.ym else (Y_B - y) / (Y_B - self.ym))
        return z
    def slope_at_A_back(self): return self.t

def stages(gr, P, rise, sag_i, eps, band=Z_RANGE):
    """Cradle heights (h3, h7), relative pitch (bay grip line - rover) and clearances for each stage.
    rise: placed neck's upward angle (deg); sag_i: 0 (propped) or 1 (simply supported); eps: +-1 pile tilt sign."""
    y3, y7 = HOLD3, HOLD7
    z3g, z7g = gr(y3), gr(y7)
    beta = math.atan((z7g - z3g) / MAST)                    # rover pitch on its wheels
    def h_of(y, z):                                         # normal distance from the wheel-contact line
        return (z - (z3g + (y - y3) * math.tan(beta))) * math.cos(beta)
    th1 = gr.slope_at_A_back()
    zA = gr(Y_A) + P + SEAT
    a_neck = th1 + R(rise) + R(eps * EPS_PILE)
    z_neck = zA + 0.5 * math.tan(th1) + 0.5 * math.tan(R(rise))
    zB = gr(Y_B) + P + SEAT
    out = {}
    def bay_line(zp, ap):                                   # plain end (Y 0) at zp, tangent ap -> grip line
        ag = ap + R(DROOP_ANG)
        z0 = zp + DROOP_DISP
        return ag, (lambda y: z0 + y * math.tan(ag))
    def record(name, ag, zline, off3=0.0, off7=0.0):
        h3 = h_of(y3, zline(y3) - R_TUBE - off3)
        h7 = h_of(y7, zline(y7) - R_TUBE - off7)
        rel = D(ag - beta)
        out[name] = (h3, h7, rel)
    # entry and hand-over: plain end ENTRY_RAISE / HANDOVER_RAISE over the neck; the bay's angle is free within
    # the pitch range (a driving pose), chosen to keep the cradles in range, with the bay's strap ears over
    # pile B's saddle + C_V
    for name, raise_ in (("entry", ENTRY_RAISE), ("hand-over", HANDOVER_RAISE)):
        zp = z_neck + raise_
        best = None
        for k in range(-300, 301):
            rel = PITCH_MAX * k / 300
            ag = beta + R(rel)
            z0 = zp + DROOP_DISP
            zl = (lambda y, z0=z0, ag=ag: z0 + y * math.tan(ag))
            if zl(Y_B) + STRAP_BOTTOM < zB + SADDLE_TOP + C_V - 1e-9:
                continue
            h3 = h_of(y3, zl(y3) - R_TUBE); h7 = h_of(y7, zl(y7) - R_TUBE)
            viol = max(max(h3, h7) - CR_HI, CR_LO - min(h3, h7))
            if best is None or viol < best[0] - 1e-12:
                best = (viol, ag, zl)
        if best is None:
            out[name] = (float("nan"),) * 3
        else:
            record(name, best[1], best[2])
    ag, zl = bay_line(z_neck + eps * band, a_neck)
    record("engage", ag, zl)
    # seated: chord from the neck to pile B's seat, less the sag at the holds
    a_seat = math.atan((zB - z_neck) / Y_B)
    zl = lambda y: z_neck + y * math.tan(a_seat)
    s3, s7 = SAG[HOLD3][sag_i], SAG[HOLD7][sag_i]
    record("release", a_seat, zl, s3 + band + C_V, s7 + band + C_V)
    record("exit", a_seat, zl, s3 + band + C_V - (STRAP_BOTTOM + R_TUBE), s7 + band + C_V - (STRAP_BOTTOM + R_TUBE))
    # ground clearance of the body over its length (wheel-contact line + GROUND_CLR - ground)
    gc = min((z3g + (y - y3) * math.tan(beta) + GROUND_CLR - gr(y)) * math.cos(beta)
             for y in [y3 - BODY_END + i * (MAST + 2 * BODY_END) / 200 for i in range(201)])
    return out, gc, D(beta), D(a_neck)

def clearances(h3, h7, rel, roll=0.0):
    """Body top to the bay's lowest point (strap ears) and to the module underside, over the body's length."""
    hmin = min(h3, h7) - BODY_END * abs(math.tan(R(rel)))
    s = math.sin(R(abs(roll)))
    to_bay = hmin + R_TUBE + STRAP_BOTTOM - BODY_TOP
    to_mod = hmin + R_TUBE + RAIL_TOP - 0.70 * s / 1.0 - BODY_TOP     # body edge at 0.70 m under level modules
    to_rail = hmin + R_TUBE + RAIL_FOOT - RAIL_HALF_X * s - BODY_TOP
    return to_bay, min(to_mod, to_rail)

def evaluate(gr, P, best=False):
    """Over the parameter ranges: worst = every combination of neck rise (both ends), sag (propped, simply
    supported), pile tilt sign, height band +-Z_RANGE (089/140); best = the favourable end of each range
    (rise low, sag propped, band +-PILE_TOL_Z, the published pile top error), pile tilt both signs."""
    hi = {}; lo = {}; pit = 0.0; gcl = 9.0; cb = 9.0; cm = 9.0
    rises = RISE[:1] if best else RISE
    sags = (0,) if best else (0, 1)
    band = PILE_TOL_Z if best else Z_RANGE
    for rise in rises:
        for sag_i in sags:
            for eps in (-1, 1):
                out, gc, beta, an = stages(gr, P, rise, sag_i, eps, band)
                gcl = min(gcl, gc)
                for k, (h3, h7, rel) in out.items():
                    hi[k] = max(hi.get(k, -9), h3, h7)
                    lo[k] = min(lo.get(k, 9), h3, h7)
                    if k in ("hand-over", "engage"):
                        pit = max(pit, abs(rel))
                    b, m = clearances(h3, h7, rel)
                    cb, cm = min(cb, b), min(cm, m)
    return hi, lo, pit, gcl, cb, cm

def window(gr, best=False):
    """Pile tops (0.80-2.20 m) for which every stage fits the stroke and the pitch."""
    ok = []
    for i in range(0, 141):
        P = 0.80 + i * 0.01
        hi, lo, pit, *_ = evaluate(gr, P, best)
        if max(hi.values()) <= CR_HI + 1e-9 and min(lo.values()) >= CR_LO - 1e-9 and pit <= PITCH_MAX + 1e-9:
            ok.append(P)
    return (min(ok), max(ok)) if ok else None

# ============================== R2: the cases along the row ==============================
CASES = [
    ("flat, level (reference)", Ground(0.0)),
    ("grade 7 % (GC std)", Ground(D(math.atan(0.07)))),
    ("grade 15 % (NX, Array, Trina, GC opt)", Ground(D(math.atan(0.15)))),
]
for dl, who in ((0.75, "NX XTR"), (1.0, "Array DT"), (1.5, "Trina V1P"), (1.7, "GC TF"), (2.0, "Array OT, PVH")):
    CASES.append((f"crest {dl} at pile A ({who})", Ground(0.0, -dl, "A")))
    CASES.append((f"dip {dl} at pile A ({who})", Ground(0.0, +dl, "A")))
CASES += [
    ("crest 2.0 at pile B (kink ahead)", Ground(0.0, -2.0, "B")),
    ("15 % + crest 0.75 at A", Ground(D(math.atan(0.15)), -0.75, "A")),
    ("15 % + dip 1.5 at A", Ground(D(math.atan(0.15)), 1.5, "A")),
    ("crest 2.0 under the wheelbase", Ground(0.0, dg=2.0)),
    ("dip 2.0 under the wheelbase", Ground(0.0, dg=-2.0)),
]

hr("R2: cradle heights (m, along the masts), lowest at pile top 1.1, highest at 1.8; worst / best end of the ranges "
   f"(neck rise {RISE[0]:.2f}-{RISE[1]:.2f} deg, sag, band 0.10/0.02); envelope {CR_LO:.2f}-{CR_HI:.2f} m, pitch +-{PITCH_MAX:.1f} deg")
print("case                                  | lowest h worst/best (stage) | margin w/b    | highest h worst/best (stage) | margin w/b    |"
      " pitch w/b  | margin w/b  | body->bay | body->mod | ground | pile tops placeable w / b | fails at 1.1-1.8 (worst)")
SUMMARY = []
for name, gr in CASES:
    W1 = evaluate(gr, 1.1); B1 = evaluate(gr, 1.1, True)
    W8 = evaluate(gr, 1.8); B8 = evaluate(gr, 1.8, True)
    klo = min(W1[1], key=W1[1].get); khi = max(W8[0], key=W8[0].get)
    lw, lb = min(W1[1].values()), min(B1[1].values())
    hw, hb = max(W8[0].values()), max(B8[0].values())
    pw, pb = max(W1[2], W8[2]), max(B1[2], B8[2])
    ww, wb = window(gr), window(gr, True)
    f = lambda w: f"{w[0]:.2f}-{w[1]:.2f}" if w else "none"
    SUMMARY.append((name, lw, hw, pw, ww))
    print(f"{name:37s} | {lw:5.3f}/{lb:5.3f} ({klo:8s}) | {lw-CR_LO:+.3f}/{lb-CR_LO:+.3f} | {hw:5.3f}/{hb:5.3f} ({khi:9s}) | "
          f"{CR_HI-hw:+.3f}/{CR_HI-hb:+.3f} | {pw:4.2f}/{pb:4.2f}  | {PITCH_MAX-pw:+.2f}/{PITCH_MAX-pb:+.2f} |"
          f" {min(W1[4], W8[4]):8.3f}  | {min(W1[5], W8[5]):8.3f}  | {min(W1[3], W8[3]):6.3f} | {f(ww)} / {f(wb)} | "
          + (", ".join(n for n, bad in ((f"stroke top ({khi})", hw > CR_HI + 1e-9), (f"stroke bottom ({klo})", lw < CR_LO - 1e-9),
                                         ("pitch", pw > PITCH_MAX + 1e-9)) if bad) or "none"))

hr("R2 detail: every stage for the flat reference and the worst undulation (dip/crest 2.0 at pile A), "
   "both ends of the neck-rise range, propped/simply-supported sag, pile tilt +")
for name, gr in (CASES[0], ("crest 2.0 at pile A", Ground(0.0, -2.0, "A")), ("dip 2.0 at pile A", Ground(0.0, 2.0, "A"))):
    for P in PILES:
        for rise, sag_i in ((RISE[0], 0), (RISE[1], 1)):
            out, gc, beta, an = stages(gr, P, rise, sag_i, +1)
            s = "  ".join(f"{k} {h3:.3f}/{h7:.3f} ({rel:+.2f})" for k, (h3, h7, rel) in out.items())
            print(f"{name:20s} P {P}  rise {rise:.2f}: rover pitch {beta:+.2f}, neck {an:+.2f} | h3/h7 (rel pitch deg): {s}")

hr("C16 (50 mm) for every pass, as modelled")
print("  carried bay's strap ears over the placed modules at entry: 0.050 (the entry raise is built from C_V, 140)")
print("  carried bay's strap ears over pile B's saddle at entry and hand-over: >= 0.050 (the bay's angle is chosen under that constraint;"
      " no case above lacked a line)")
print("  cradles under the seated bay's straps at release / exit: 0.050 (built in: release, exit stages)")
for pct in (0, 15):
    sh = (CR_HI) * math.sin(math.atan(pct / 100))
    rear = (HOLD3 - BODY_END - 0.40) - (Y_A + 0.075) - sh
    front = (Y_B - 0.075) - (HOLD7 + BODY_END) - sh
    print(f"  along the row, grade {pct} %: body ends to pile faces, rear before the 0.40 m drive home {rear:.3f}, front when home {front:.3f}"
          f" (masts' lean shifts the body {sh:.3f} m)")
print("  body's top edge beside the pile line during the entry on a cross slope: R5 below")

# ============================== R3: limits as sized ==============================
hr("R3: steepest grade and sharpest undulation the envelope places as sized, by pile-top range; worst / best end of the ranges")
def placeable(gr, prange, best):
    for P in prange:
        hi, lo, pit, *_ = evaluate(gr, P, best)
        if max(hi.values()) > CR_HI + 1e-9 or min(lo.values()) < CR_LO - 1e-9 or pit > PITCH_MAX + 1e-9:
            return False
    return True
def search(make, prange, best, cap):
    if not placeable(make(0.0), prange, best): return None
    lo, hi = 0.0, cap
    if placeable(make(cap), prange, best): return cap
    for _ in range(30):
        mid = (lo + hi) / 2
        if placeable(make(mid), prange, best): lo = mid
        else: hi = mid
    return lo
for P in (1.1, 1.3, 1.5, 1.6, 1.7, 1.8):
    W = evaluate(Ground(0.0), P); B = evaluate(Ground(0.0), P, True)
    print(f"  flat, pile top {P}: cradle worst {min(W[1].values()):.3f}-{max(W[0].values()):.3f} ({min(W[1], key=W[1].get)}/{max(W[0], key=W[0].get)}),"
          f" best {min(B[1].values()):.3f}-{max(B[0].values()):.3f}; pitch need {W[2]:.2f} / {B[2]:.2f}")
fm = lambda v: "none" if v is None else f"{v:.2f}"
G15 = D(math.atan(0.15))
for rng in ((1.1, 1.8), (1.2, 1.7), (1.2, 1.6), (1.3, 1.5)):
    for best in (False, True):
        gm = search(lambda t: Ground(t), rng, best, G15)
        cr = search(lambda d: Ground(0.0, -d, "A"), rng, best, 4.0)
        dp = search(lambda d: Ground(0.0, d, "A"), rng, best, 4.0)
        bc = search(lambda d: Ground(0.0, dg=d), rng, best, 6.0)
        bd = search(lambda d: Ground(0.0, dg=-d), rng, best, 6.0)
        print(f"  pile tops {rng[0]}-{rng[1]} {'best ' if best else 'worst'}: steepest grade {fm(gm)} deg (searched to 15 % = {G15:.2f});"
              f" undulation at pile A: crest {fm(cr)}, dip {fm(dp)} deg; under the wheelbase: crest {fm(bc)}, dip {fm(bd)} deg (searched to 4 / 6)")
_R = RISE
RISE = (0.26, 0.52)
cr = search(lambda d: Ground(0.0, -d, "A"), (1.1, 1.8), False, 4.0)
dp = search(lambda d: Ground(0.0, d, "A"), (1.1, 1.8), False, 4.0)
print(f"  for comparison, field.md's bare-tube neck rise 0.26-0.52 deg, pile tops 1.1-1.8 worst: crest {fm(cr)}, dip {fm(dp)} deg")
RISE = _R

# ============================== along the row: loads and tip ==============================
A_X = A_Z = 2.0
def roll_angle(masses, beta, dyn, k_wheel, T, a_all=0.0):         # run 140
    phi = 0.0
    for _ in range(8):
        bb = R(beta + phi)
        mom = sum(m * (y * (g * math.cos(bb) + (A_Z if dyn and p else 0)) +
                       z * (g * math.sin(bb) + (A_X if dyn and p else 0) + a_all)) for m, y, z, p in masses)
        kz = k_wheel * T * T - sum(m * g * z for m, y, z, p in masses)
        phi = D(mom / kz)
    return phi
def stab_split(masses, edge_y, beta_deg, dyn, a_all=0.0):          # run 140 (the split form, >= 1.33)
    b = R(beta_deg); rest = over = 0.0
    for m, y, z, pay in masses:
        gz = g * math.cos(b) + (A_Z if (dyn and pay) else 0.0)
        gy = g * math.sin(b) + (A_X if (dyn and pay) else 0.0) + a_all
        lever = edge_y - y
        if lever >= 0: rest += m * gz * lever
        else: over += m * gz * (-lever)
        over += m * gy * z
    return rest / over
hr("Along the row on a steady grade (der)")
for pct in (7, 15, 17, 20, 26):
    t = math.atan(pct / 100)
    hb = 1.8 + SEAT + ENTRY_RAISE + BAY_CG_ABOVE_AXIS
    ms = [(M_ROVER, 0.0, H_ROVER + 0.05, False), (M_GRIP, 0.0, hb, True)]
    shift = (CR_HI) * math.sin(t)
    print(f"  {pct:2d} % ({D(t):5.2f} deg): bay weight along the row {M_GRIP*g*math.sin(t):5.0f} N ({M_GRIP*g*math.sin(t)/2:4.0f} N a mast,"
          f" tip deflection {1000*M_GRIP*g*math.sin(t)/2/52e3:4.1f} mm at 52 kN/m); masts lean {D(t):.2f} deg, a 2.20 m cradle stands"
          f" {shift:.3f} m along from its wheel; tip along (split, dyn) {stab_split(ms, WB/2, D(t), True):.2f}"
          f"{'  [over 15 %: out of scope]' if pct > 15 else ''}")

# ============================== cross slope: roll, side offset, tip ==============================
hr("Cross slope beside the row (der): roll, where the body stands, tip (run 140's split criterion >= 1.33)")
R0 = (0.40, 5.0)   # placed bay's roll from level: rivet-hole window (field.md) to 089's correction range (ours)
def tip_at(phi_deg, P=1.8, off=SIDE_SHIFT, k=150e3, axis=None):
    ax = axis if axis is not None else P + SEAT + ENTRY_RAISE
    ms = [(M_ROVER, 0.0, H_ROVER + 0.05, False), (M_GRIP, off, ax + BAY_CG_ABOVE_AXIS, True)]
    ph = roll_angle(ms, phi_deg, True, k, TRACK) if k else 0.0
    return stab_split(ms, TRACK / 2, phi_deg + ph, True), ph
r15_100 = tip_at(D(math.atan(0.15)), k=100e3)[0]
print(f"check against 140: 15 %, pile 1.8, offset 0.245, dyn, tyres 100 kN/m: {r15_100:.2f} (140: 1.62)")
for pct in (0, 5, 10, 15):
    phi = D(math.atan(pct / 100))
    ratio, _ = tip_at(phi)
    ms = [(M_ROVER, 0.0, H_ROVER + 0.05, False), (M_GRIP, 0.0, 1.8 + SEAT + BAY_CG_ABOVE_AXIS, True)]
    ph = roll_angle(ms, phi, False, 150e3, TRACK)
    tot = phi + ph
    hreq = 1.8 + SEAT + ENTRY_RAISE - R_TUBE
    d = hreq * math.sin(R(phi))
    rneed = (tot + R0[0], tot + R0[1])
    print(f"  {pct:2d} % ({phi:4.2f} deg) + tyre roll {ph:4.2f} (150 kN/m, static, seated): roll needed {rneed[0]:5.2f}-{rneed[1]:5.2f} deg"
          f" (margin {ROLL_MAX-rneed[0]:+.2f} / {ROLL_MAX-rneed[1]:+.2f}); cradle at entry, pile 1.8, along the mast"
          f" {hreq*math.cos(R(phi)):.3f} if the body stands {d:.3f} m uphill, else side-shift {d:.3f} (+-{SIDE_SHIFT});"
          f" tip {ratio:.2f} (margin {ratio-1.33:+.2f})")
lo, hi = 0.0, 30.0
for _ in range(50):
    mid = (lo + hi) / 2
    if tip_at(mid)[0] >= 1.33: lo = mid
    else: hi = mid
print(f"  tip reaches 1.33 at {lo:.2f} deg = {100*math.tan(R(lo)):.1f} % cross slope (pile 1.8 entry, offset 0.245, tyres 150, dyn)")
for r0 in R0:
    lo, hi = 0.0, 20.0
    for _ in range(50):
        mid = (lo + hi) / 2
        ms = [(M_ROVER, 0.0, H_ROVER + 0.05, False), (M_GRIP, 0.0, 1.8 + SEAT + BAY_CG_ABOVE_AXIS, True)]
        if mid + roll_angle(ms, mid, False, 150e3, TRACK) + r0 <= ROLL_MAX: lo = mid
        else: hi = mid
    print(f"  roll +-{ROLL_MAX:.0f} with the placed bay {r0} deg off level: steepest cross slope {lo:.2f} deg = {100*math.tan(R(lo)):.1f} %")

# ============================== R5: the entry on a sideways slope ==============================
hr("R5: the entry from the aisle on a sideways slope (start offset 1.075 m, C16; rover.md)")
X0 = 1.075
for pct in (5, 10, 15):
    phi = math.atan(pct / 100)
    for P in PILES:
        hreq = P + SEAT + ENTRY_RAISE - R_TUBE
        hdown = (hreq + X0 * math.tan(phi)) / math.cos(phi)
        hup = (hreq - X0 * math.tan(phi)) / math.cos(phi)
        print(f"  {pct:2d} %, pile {P}: entry cradle {hreq:.3f} level; from the downhill aisle {hdown:.3f} (margin {CR_HI-hdown:+.3f}),"
              f" uphill {hup:.3f} (margin {CR_HI-hup:+.3f})")
    lean = BODY_TOP * math.sin(phi) - 0.70 * (1 - math.cos(phi))
    print(f"  {pct:2d} %: the body's top edge leans {lean:.3f} m downhill; from the uphill aisle the pile clearance"
          f" 0.150 (C_PLAN, 140/166) falls to {0.150-lean:.3f} against C16's 0.050 + path 0.100")

# ============================== R4: the smallest envelope change ==============================
hr("R4: the envelope that places every case of two makers (Nextracker NX/XTR + Trina Vanguard 1P: grade 15 %,"
   " undulation 0.75 / 1.5 deg both signs, the two combined, cross slope 15 %)")
PHI15 = math.atan(0.15)
cases2 = [Ground(G15)] + [Ground(0.0, sg * d, "A") for d in (0.75, 1.5) for sg in (-1, 1)] + \
         [Ground(G15, sg * 1.5, "A") for sg in (-1, 1)] + [Ground(0.0, dg=sg * 1.5) for sg in (-1, 1)]
ms = [(M_ROVER, 0.0, H_ROVER + 0.05, False), (M_GRIP, 0.0, 1.8 + SEAT + BAY_CG_ABOVE_AXIS, True)]
roll15 = D(PHI15) + roll_angle(ms, D(PHI15), False, 150e3, TRACK)
for best in (False, True):
    for prng in ((1.1, 1.8), (1.2, 1.7)):
        nh = 0.0; nl = 9.0; npit = 0.0
        for gr in cases2:
            for P in prng:
                hi, lo, pit, *_ = evaluate(gr, P, best)
                nh = max(nh, max(hi.values())); nl = min(nl, min(lo.values())); npit = max(npit, pit)
        nl_x = nl * math.cos(PHI15)          # on the 15 % cross slope the along-mast heights shrink by cos
        add_hi = max(0.0, nh - CR_HI); add_lo = max(0.0, CR_LO - nl_x)
        stroke = CR_HI - CR_LO + add_hi + add_lo
        r_new, _ = tip_at(D(PHI15), axis=CR_HI + add_hi + R_TUBE)
        rneed = roll15 + (R0[0] if best else R0[1])
        print(f"  {'best ' if best else 'worst'}, pile tops {prng[0]}-{prng[1]}: cradle {nl_x:.3f}-{nh:.3f} -> top +{add_hi:.3f}, bottom -{add_lo:.3f},"
              f" stroke {stroke:.3f} (now {CR_HI-CR_LO:.2f}); pitch +-{npit:.2f} (now {PITCH_MAX:.1f}); roll +-{rneed:.2f} (now {ROLL_MAX:.0f});"
              f" tip at 15 % with the bay's axis at the new top {CR_HI+add_hi+R_TUBE:.3f}: {r_new:.2f} (>= 1.33)")
# a collapsed four-stage mast is about stroke / 4 + overlap; it lives inside the body below the cradle
for stroke in (1.35, 1.78):
    for n in (4, 5):
        print(f"  mast, {n} stages, stroke {stroke:.2f}: collapsed about {stroke/n + 0.10:.3f} m (stage overlap 0.10, ours)"
              f" against the body's {BODY_TOP - GROUND_CLR:.2f} m depth under a 0.85 m cradle")
# without a stroke change: pitch alone, pile tops restricted
PM = PITCH_MAX
for pm in (4.2, 5.0):
    PITCH_MAX = pm
    ws = [window(gr) for gr in cases2]
    lo_ = max(w[0] for w in ws) if all(ws) else None; hi_ = min(w[1] for w in ws) if all(ws) else None
    print(f"  pitch +-{pm} and the stroke as sized: every NX + Trina case placeable worst-case for pile tops "
          f"{'none' if lo_ is None or lo_ > hi_ else f'{lo_:.2f}-{hi_:.2f}'}")
PITCH_MAX = PM
