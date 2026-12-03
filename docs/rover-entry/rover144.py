"""Run 144: can the rover enter a row at published pile spacing? Variants of the owner's form.
python3 -I rover144.py   (stdlib only, < 1 min). Units SI. Basis: pub / der / ours.
Builds on run 140 (branch org/140-a-rover-beneath-the-modules, docs/rover-beneath/rover140.py):
its geometry, its tip criterion (stab / roll_angle / stab_split copied unchanged), its pile band
and its share-of-bays test. Frames as 140: row line along Y at X = 0, the aisle on +X.
yaw > 0 = nose toward -X; the body's centre (counter-phase 4WS) follows the path."""
import math

g = 9.81
# ---------------- the bay (src/bay_hardware.h; library parts.md) ----------------
PITCH, RAIL0, HALF_BAY_W = 1.144, 0.160, 2.382 / 2
def bay_len(n_mod): return PITCH * n_mod + 0.32          # 9 modules -> 10.616 (der)
def hold(k): return RAIL0 + PITCH * (k - 0.5)            # hold_3 3.020, hold_7 7.596 (140)
SECTION = bay_len(9)
M_BAY, M_GRIP = 410.3, 450.0
BAY_CG_ABOVE_AXIS = (291.6 * (0.124 + 0.015) + 23.5 * 0.08) / M_BAY   # run 100, der
EI = 4.18e5                                               # 124 x 3.0 (099, der)
I_T = math.pi / 64 * (0.124 ** 4 - 0.118 ** 4); Z_T = I_T / 0.062
FY06 = 174e6                                              # 0.6 Fy, A500 B (ours)
A_Z = A_X = 2.0                                           # run 100's dynamic case
# ---------------- the field (140) ----------------
PILE_HALF, C_PLAN = 0.075, 0.15
BAND = PILE_HALF + C_PLAN                                 # 0.225
DRIVE_HOME = 0.40                                         # 140's stand-off, driven home (ours)
SPACINGS = (8.0, 8.5, 9.1)
# ---------------- the machine (140 unless varied) ----------------
BODY_W, TRACK, TYRE_OD, TYRE_W = 1.40, 1.10, 0.59, 0.18
END_OVER = (5.20 - (hold(7) - hold(3))) / 2              # body beyond each mast, 0.312 (140)
CR_HALF_L, WRIST_R = 0.15, 0.08                           # cradle 0.30 long; arm wrist (140 R6)
M_ROVER, H_ROVER = 1500.0, 0.45
SLOPE = math.degrees(math.atan(0.15))

def sweep_w(lock_deg, track=TRACK):
    lw = TYRE_OD * math.sin(math.radians(lock_deg)) + TYRE_W * math.cos(math.radians(lock_deg))
    return max(BODY_W, math.ceil((track + lw) * 20 - 1e-9) / 20)   # 140: 1.586 -> 1.60

def hr(t): print("\n== " + t + " ==")

# ============================== geometry (140) ==============================
def rect(cx, cy, yaw, L, W):
    c, s = math.cos(yaw), math.sin(yaw)
    return [(cx + dx * c - dy * s, cy + dx * s + dy * c)
            for dy, dx in ((L / 2, W / 2), (L / 2, -W / 2), (-L / 2, -W / 2), (-L / 2, W / 2))]

def clip_x(poly, lo, hi):
    def clip(poly, keep, inter):
        out = []
        for i in range(len(poly)):
            p, q = poly[i], poly[(i + 1) % len(poly)]
            if keep(p):
                out.append(p)
                if not keep(q): out.append(inter(p, q))
            elif keep(q): out.append(inter(p, q))
        return out
    def ix(p, q, x):
        t = (x - p[0]) / (q[0] - p[0]); return (x, p[1] + t * (q[1] - p[1]))
    poly = clip(poly, lambda p: p[0] <= hi, lambda p, q: ix(p, q, hi))
    if poly: poly = clip(poly, lambda p: p[0] >= lo, lambda p, q: ix(p, q, lo))
    return poly

def band_extent(poses, L, W):
    lo, hi = 1e9, -1e9; reach = (L + W) / 2 + BAND
    for x, y, yaw in poses:
        if abs(x) > reach: continue
        for p in clip_x(rect(x, y, yaw, L, W), -BAND, BAND):
            lo, hi = min(lo, p[1]), max(hi, p[1])
    return lo, hi

def bay_xmax(poses):
    return max(abs(px) for x, y, yaw in poses[::3] + poses[-1:] for px, py in rect(x, y, yaw, SECTION, 2 * HALF_BAY_W))

GCR = 0.40                                                # ours (140: GCR 25-45 %, R3)
X_LIM = 2.382 / GCR - HALF_BAY_W - C_PLAN                 # next row's module edge less C_PLAN: 4.613 (140)

# ============================== paths ==============================
def run_segs(segs, start):
    """segs: (kappa, ds); returns sampled poses. Counter-phase 4WS: the centre follows the arc."""
    x, y, yaw = start; poses = [start]
    for kap, ds in segs:
        if abs(ds) < 1e-12: continue
        n = max(2, int(abs(kap * ds) / math.radians(0.25)) + 1, int(abs(ds) / 0.02) + 1)
        x0, y0, yaw0 = x, y, yaw
        for i in range(1, n + 1):
            d = ds * i / n
            if abs(kap) < 1e-12:
                x, y, yaw = x0 - d * math.sin(yaw0), y0 + d * math.cos(yaw0), yaw0
            else:
                yaw = yaw0 + kap * d
                x = x0 + (math.cos(yaw) - math.cos(yaw0)) / kap
                y = y0 + (math.sin(yaw) - math.sin(yaw0)) / kap
            poses.append((x, y, yaw))
    return poses

def shuffle_path(R, th, j, k, d_start):
    """Yaw 0 -> th by j alternating arcs (fwd-left, rev-right), a straight s along the heading,
    th -> 0 by k alternating arcs (fwd-right, rev-left). k = j = 1 is 140's S-curve.
    s and the start offset D >= d_start solve for the final centre on the row line."""
    kap = 1.0 / R
    app = [(kap if i % 2 == 0 else -kap, (R if i % 2 == 0 else -R) * th / j) for i in range(j)]
    rem = [(-kap if i % 2 == 0 else kap, (R if i % 2 == 0 else -R) * th / k) for i in range(k)]
    p = run_segs(app + rem, (0.0, 0.0, 0.0))[-1]
    D = max(d_start, -p[0]); s = (D + p[0]) / math.sin(th)
    segs = app + [(0.0, s)] + rem
    poses = run_segs(segs, (D, 0.0, 0.0))
    xf, yf, _ = poses[-1]
    poses = [(x - xf, y - yf, w) for x, y, w in poses]
    dirs = [1 if ds > 0 else -1 for _, ds in segs if abs(ds) > 1e-9]
    moves = 1 + sum(1 for a, b in zip(dirs, dirs[1:]) if a != b)
    return poses, moves, s, D

def spin_path(th, d_start):
    """Limit of many shuffles: turn in place to th outside the band, drive straight to the line,
    turn in place back to 0 about the centre. Bound on what shuffling can reach."""
    D = d_start; s = D / math.sin(th)
    poses = [(D, 0.0, th * i / 40) for i in range(41)]
    poses += run_segs([(0.0, s)], (D, 0.0, th))[1:]
    xf, yf, _ = poses[-1]
    poses = [(x - xf, y - yf, w) for x, y, w in poses]
    poses += [(0.0, 0.0, th * (1 - i / 120)) for i in range(1, 121)]
    return poses

def best_entry(L, WB, lock, mode, max_moves=1):
    """Least band extent E for a body L x sweep, wheelbase WB, lock; mode 'S', 'shuffle' or 'spin'."""
    W = sweep_w(lock); d0 = W / 2 + BAND + 0.002
    Rmin = (WB / 2) / math.tan(math.radians(lock))
    best = None; cands = []
    def consider(E, info):
        nonlocal best
        if bay_xmax(info[-1]) > X_LIM: return
        cands.append((info[0], info[1]))
        if best is None or E < best[0] - 1e-9: best = (E,) + info
    if mode == "spin":
        for i in range(10, 901, 5):
            th = math.radians(i / 10); poses = spin_path(th, d0)
            lo, hi = band_extent(poses, L, W); consider(hi - lo, (lo, hi, i / 10, 0, 0, "spin", poses))
        return best, Rmin, W, pareto(cands)
    combos = [(1, 1)] if mode == "S" else [(j, k) for j in (1, 2, 3, 4) for k in (1, 2, 3, 4) if j + k - 1 <= max_moves + 1]
    for j, k in combos:
        coarse = None
        for i in range(4, 90, 2):
            th = math.radians(i); poses, mv, s, D = shuffle_path(Rmin, th, j, k, d0)
            if mv > max_moves or bay_xmax(poses) > X_LIM: continue
            lo, hi = band_extent(poses, L, W)
            if coarse is None or hi - lo < coarse[0]: coarse = (hi - lo, i)
        if coarse is None: continue
        for f in range(-20, 21):
            i = coarse[1] + f / 10
            if not 1 <= i <= 89.9: continue
            poses, mv, s, D = shuffle_path(Rmin, math.radians(i), j, k, d0)
            lo, hi = band_extent(poses, L, W)
            if mv <= max_moves: consider(hi - lo, (lo, hi, i, mv, (j, k), "R %.2f s %.2f D %.2f" % (Rmin, s, D), poses))
    return best, Rmin, W, pareto(cands)

def pareto(c):
    c = sorted(set((round(a, 3), round(b, 3)) for a, b in c))
    return [p for p in c if not any(q != p and q[0] >= p[0] and q[1] <= p[1] for q in c)]

# ============================== share of bays (140's test, exact) ==============================
def windows(lo, hi):
    """Pile-free windows relative to the rover's final centre, entry at the stand-off and exit from
    the seated position (140: both), for either heading (sgn)."""
    return [(lo - BAND, hi + BAND + DRIVE_HOME), (-hi - BAND, -lo + BAND + DRIVE_HOME)]

def all_windows(pairs):
    return [w for lo, hi in pairs for w in windows(lo, hi)]

def share(S, wins, offsets=(0.0,), n=20000):
    ok = 0
    for i in range(n):
        ph = S * (i + 0.5) / n
        for off in offsets:
            if any(free(S, ph, a + off, b + off) for a, b in wins): ok += 1; break
    return ok / n

def free(S, ph, a, b):
    if b - a >= S: return False
    p = ph + math.ceil((a - ph) / S) * S      # first pile at or after a
    return p >= b

# ============================== tip (140's criterion, unchanged) ==============================
def stab(masses, edge_y, beta_deg, dyn, a_all=0.0):
    b = math.radians(beta_deg); rest = over = 0.0
    for m, y, z, pay in masses:
        gz = g * math.cos(b) + (A_Z if (dyn and pay) else 0.0)
        gy = g * math.sin(b) + (A_X if (dyn and pay) else 0.0) + a_all
        mom = m * ((edge_y - y) * gz - z * gy)
        if mom >= 0: rest += mom
        else: over -= mom
    return (rest / over if over > 0 else float('inf'))

def stab_split(masses, edge_y, beta_deg, dyn, a_all=0.0):
    b = math.radians(beta_deg); rest = over = 0.0
    for m, y, z, pay in masses:
        gz = g * math.cos(b) + (A_Z if (dyn and pay) else 0.0)
        gy = g * math.sin(b) + (A_X if (dyn and pay) else 0.0) + a_all
        lever = edge_y - y
        if lever >= 0: rest += m * gz * lever
        else: over += m * gz * (-lever)
        over += m * gy * z
    return rest / over

def roll_angle(masses, beta, dyn, k_wheel, T, a_all=0.0):
    phi = 0.0
    for _ in range(8):
        bb = math.radians(beta + phi)
        mom = sum(m * (y * (g * math.cos(bb) + (A_Z if dyn and p else 0)) +
                       z * (g * math.sin(bb) + (A_X if dyn and p else 0) + a_all)) for m, y, z, p in masses)
        kz = k_wheel * T * T - sum(m * g * z for m, y, z, p in masses)
        phi = math.degrees(mom / kz)
    return phi

HB_18 = 1.8 + 0.0877 + 0.154 + 0.020 + 0.05 + 0.095 + BAY_CG_ABOVE_AXIS   # entry CG, pile top 1.8 (140)
def tip(WB, Rmin, track=TRACK, m_r=M_ROVER, v_turn=0.5):
    """Worst of 140's cases: across (15 %, dynamic, tyres 100 kN/m, side shift 0.245, pile 1.8),
    across in the entry turn (static, v^2/R_min), along (15 % N-S, dynamic, rigid). Both forms."""
    ms = [(m_r, 0.0, H_ROVER + 0.05, False), (M_GRIP, 0.245, HB_18, True)]
    phi = roll_angle(ms, SLOPE, True, 100e3, track)
    a_t = v_turn ** 2 / Rmin
    phs = roll_angle(ms, SLOPE, False, 100e3, track, a_t)
    msa = [(m_r, 0.0, H_ROVER + 0.05, False), (M_GRIP, 0.0, HB_18, True)]
    orig = min(stab(ms, track / 2, SLOPE + phi, True), stab(ms, track / 2, SLOPE + phs, False, a_t),
               stab(msa, WB / 2, SLOPE, True))
    split = min(stab_split(ms, track / 2, SLOPE + phi, True), stab_split(ms, track / 2, SLOPE + phs, False, a_t),
                stab_split(msa, WB / 2, SLOPE, True))
    along = stab_split(msa, WB / 2, SLOPE, True)
    return orig, split, along

# ============================== the bay on two grips (099's model as closed forms) ==============================
def bay_on_grips(a, span, n_mod=9):
    """Clamped grips: overhang a is a cantilever, the span between grips clamped-clamped (099)."""
    L = bay_len(n_mod); q = M_BAY / SECTION * g; m = M_BAY / SECTION
    M = max(q * a * a / 2, q * span * span / 12 if span > 0 else 0.0)
    sig = M / Z_T
    f_c = (1.8751 ** 2 / (2 * math.pi)) * math.sqrt(EI / (m * a ** 4))
    f_cc = (4.7300 ** 2 / (2 * math.pi)) * math.sqrt(EI / (m * span ** 4)) if span > 0 else 1e9
    droop = q * a ** 4 / (8 * EI); slope = math.degrees(q * a ** 3 / (6 * EI))
    return sig, sig * (1 + A_Z / g), min(f_c, f_cc), droop, slope

def blocked_fastenings(holds):
    pins = [RAIL0 + PITCH * (m + i // 2) + (0.024 if i // 2 == 0 else -0.024) for m in range(9) for i in range(4)]
    straps = [RAIL0 + PITCH * r for r in range(10)]
    nb = sum(1 for y in pins for h in holds if abs(y - h) - CR_HALF_L < WRIST_R + 0.013)
    ns = sum(1 for y in straps for h in holds if abs(y - h) - CR_HALF_L < 0.0)
    return nb, ns

# ============================== R1: the variants ==============================
hr("Check: the bay on grips at hold_3/hold_7 against run 099 (6.40 Hz, 50.5 MPa) and at 2.44 m (9.8 Hz, 33 MPa)")
s3 = bay_on_grips(hold(3), hold(7) - hold(3)); s244 = bay_on_grips(2.44, SECTION - 4.88)
print(f"  hold_3/7: {s3[0]/1e6:.1f} MPa, {s3[2]:.2f} Hz;  2.44 m: {s244[0]/1e6:.1f} MPa, {s244[2]:.2f} Hz  (closed forms, der)")

VARIANTS = [
    # id, label, hold pair, wheelbase (None = at the masts), lock, path mode, max manoeuvres
    ("V0", "140: hold_3/7, wheels at masts, 35 deg, one S", (3, 7), None, 35, "S", 1),
    ("V1", "hold_4/6, wheels at masts, 35 deg, one S", (4, 6), None, 35, "S", 1),
    ("V2", "hold_2/8, wheels at masts, 35 deg, one S", (2, 8), None, 35, "S", 1),
    ("V3", "hold_3/7, wheelbase 2.40, 35 deg, one S", (3, 7), 2.40, 35, "S", 1),
    ("V4", "hold_3/7, wheelbase 1.20, 35 deg, one S", (3, 7), 1.20, 35, "S", 1),
    ("V5", "hold_3/7, wheels at masts, 45 deg, one S", (3, 7), None, 45, "S", 1),
    ("V6", "hold_3/7, wheels at masts, 35 deg, two moves", (3, 7), None, 35, "shuffle", 2),
    ("V7", "hold_3/7, wheels at masts, 35 deg, <= 4 moves", (3, 7), None, 35, "shuffle", 4),
    ("V8", "hold_3/7, any wheelbase, turn in place (limit)", (3, 7), None, 35, "spin", 0),
    ("V9", "hold_4/6, wheels at masts, 45 deg, one S", (4, 6), None, 45, "S", 1),
    ("V10", "hold_4/6, wheels at masts, 45 deg, two moves", (4, 6), None, 45, "shuffle", 2),
    ("V11", "hold_4/6, wheelbase 1.20, 45 deg, one S", (4, 6), 1.20, 45, "S", 1),
    ("V12", "hold_4/6, wheelbase 1.20, 45 deg, <= 4 moves", (4, 6), 1.20, 45, "shuffle", 4),
    ("V13", "hold_4/6, any wheelbase, turn in place (limit)", (4, 6), None, 45, "spin", 0),
]
print(f"aisle limit: the carried bay stays within |X| <= {X_LIM:.3f} m of the row line (GCR {GCR}, 140)")
hr("R1: variants (span = pile-free centre-to-centre span incl. 0.40 m drive home; shares at uniform spacing, phase uniform)")
print("id   body L  WB    lock  Rmin  sweepW | E body  span   | 8.0   8.5   9.1  % | tip orig split (along split) | path              moves | bay Xmax | grip MPa st/dyn  Hz    droop mm slope deg | blocked pins/straps")
rows = {}
for vid, lab, (h1, h2), wb, lock, mode, mm in VARIANTS:
    sp_m = hold(h2) - hold(h1); L = sp_m + 2 * END_OVER
    WB = wb if wb else sp_m + 0.024                       # 140: 4.60 for masts 4.576 apart
    best, Rmin, W, cands = best_entry(L, WB, lock, mode, mm)
    E, lo, hi, th, moves, jk, info, poses = best
    span = E + 2 * BAND + DRIVE_HOME
    sh = [share(S, windows(lo, hi)) for S in SPACINGS]           # the least-span path, either heading
    sha = [share(S, all_windows(cands)) for S in SPACINGS]        # any path of the family, chosen per bay
    ceil_ = [(S - (L + 2 * BAND + DRIVE_HOME)) / S for S in SPACINGS]
    if mode == "spin":
        to, ts, ta = tip(WB, 0.5)   # turning in place: shuffles at R 0.5 m (ours)
    else:
        to, ts, ta = tip(WB, Rmin)
    bay = bay_on_grips(hold(h1), sp_m)
    nb, ns = blocked_fastenings((hold(h1), hold(h2)))
    bx = bay_xmax(poses)
    rows[vid] = dict(lab=lab, L=L, WB=WB, lock=lock, Rmin=Rmin, W=W, E=E, span=span, sh=sh, sha=sha, ceil=ceil_, tip=(to, ts, ta),
                     bay=bay, nb=nb, ns=ns, th=th, moves=moves, mode=mode, info=info, lo=lo, hi=hi, holds=(h1, h2), bx=bx)
    pth = ("one S %.1f deg" % th) if mode == "S" else (("%d moves %.1f deg" % (moves, th)) if mode == "shuffle" else "in place %.1f deg" % th)
    print(f"{vid:4s} {L:6.3f} {WB:5.2f} {lock:4d} {Rmin:5.2f} {W:5.2f} | {E:6.3f} {span:6.3f} | "
          f"{100*sh[0]:4.1f} {100*sh[1]:5.1f} {100*sh[2]:5.1f} | {to:5.2f} {ts:5.2f} ({ta:5.2f}) | {pth:18s} {moves:2d} | {bx:5.2f} |"
          f" {bay[0]/1e6:6.1f}/{bay[1]/1e6:6.1f} {bay[2]:5.2f} {1000*bay[3]:6.1f} {bay[4]:6.2f} | {nb}/{ns}")
    print(f"     {lab}; {info}; body in the pile band from {lo:+.3f} to {hi:+.3f} m of its final centre")
    print(f"     share with the path chosen per bay ({len(cands)} paths): {' / '.join('%.1f' % (100*x) for x in sha)} %;"
          f" ceiling (S - L - 2 x {BAND:.3f} - {DRIVE_HOME})/S: {' / '.join('%.1f' % (100*x) for x in ceil_)} %")

# ============================== R2: the best variant ==============================
hr("R2: best variant with tip >= 1.33 (split), grip stress <= 174 MPa (static and with 2 m/s^2), no fastening blocked, <= 4 moves")
ok = [v for v, r in rows.items() if r["tip"][1] >= 1.33 and r["bay"][1] <= FY06 and r["nb"] + r["ns"] == 0 and r["mode"] != "spin"]
best_id = max(ok, key=lambda v: (round(rows[v]["sha"][1], 3), -rows[v]["moves"], -rows[v]["span"]))
r = rows[best_id]
print(f"  best: {best_id} ({r['lab']}): span {r['span']:.3f} m; shares (path per bay) {', '.join('%.1f %%' % (100*x) for x in r['sha'])} at {SPACINGS}")
print(f"  body {r['L']:.3f} x {BODY_W:.2f} m, swept width {r['W']:.2f}; wheelbase {r['WB']:.3f}, track {TRACK}; lock +-{r['lock']} deg,"
      f" R_min {r['Rmin']:.3f} m; masts at hold_{r['holds'][0]}/hold_{r['holds'][1]} (Y {hold(r['holds'][0]):.3f}/{hold(r['holds'][1]):.3f},"
      f" {hold(r['holds'][1])-hold(r['holds'][0]):.3f} apart); path: {r['info']}, {r['moves']} moves, entry yaw {r['th']:.1f} deg")
print(f"  pitch +-3 deg by mast difference over {hold(r['holds'][1])-hold(r['holds'][0]):.3f} m: +-{(hold(r['holds'][1])-hold(r['holds'][0]))*math.tan(math.radians(3)):.3f} m"
      f"; across per cradle +-0.10 + (2+1) deg x half spacing = +-{0.10 + (hold(r['holds'][1])-hold(r['holds'][0]))/2*(math.tan(math.radians(2))+math.tan(math.radians(1))):.3f} m")
for S in SPACINGS:
    print(f"  stroke along the row (body against bay) for every bay at {S} m: >= {r['span']:.2f} m (window length; needs span < S: {r['span'] < S})")

# ============================== R3: the bound ==============================
hr("R3: the least pile-free span any machine of the owner's form can enter through")
# least track for tip >= 1.33 (split) at 1,500 kg
T = 0.60
while tip(4.6, 3.0, track=T)[1] < 1.33: T += 0.01
W_min = max(T + TYRE_W, T + 0.01)
sp_min = hold(6) - hold(4)                               # the closest symmetric grip pair on the bay's holds
L_min = sp_min + 2 * CR_HALF_L                           # body no shorter than the cradles' outer ends
bm = bay_on_grips(hold(4), sp_min)
print(f"  least mast spacing: hold_4/hold_6, {sp_min:.3f} m (the closest pair of holds symmetric about the centre; hold_5 alone has no pitch couple)."
      f" Bay there: {bm[0]/1e6:.1f} MPa static, {bm[1]/1e6:.1f} with 2 m/s^2 (limit 174), {bm[2]:.2f} Hz, droop {1000*bm[3]:.1f} mm, slope {bm[4]:.2f} deg")
q = M_BAY / SECTION * g
a_max = math.sqrt(2 * FY06 * Z_T / (q * (1 + A_Z / g)))
print(f"  stress alone would allow overhangs up to {a_max:.2f} m (spacing >= {max(0, SECTION - 2*a_max):.2f} m): the holds, not the stress, set the least spacing")
print(f"  least body: L_min = {sp_min:.3f} + 2 x {CR_HALF_L} (cradle ends) = {L_min:.3f} m; least track for split tip >= 1.33 at 1,500 kg: {T:.2f} m -> width {W_min:.2f} m")
I0 = L_min + 2 * BAND; I0h = I0 + DRIVE_HOME
print(f"  lower bound (rigorous): the body ends in line, so the span is >= L_min + 2 x {BAND:.3f} = {I0:.3f} m; with the 0.40 m drive home {I0h:.3f} m")
best_sp = None
for i in range(10, 901, 5):
    th = math.radians(i / 10); poses = spin_path(th, W_min / 2 + BAND + 0.002)
    if bay_xmax(poses) > X_LIM: continue
    lo, hi = band_extent(poses, L_min, W_min)
    if best_sp is None or hi - lo < best_sp[0]: best_sp = (hi - lo, i / 10, lo, hi)
print(f"  reachable (many shuffles = turn in place about the centre, bay within the aisle limit): E {best_sp[0]:.3f} m at {best_sp[1]:.1f} deg -> span {best_sp[0]+2*BAND:.3f}, with drive home {best_sp[0]+2*BAND+DRIVE_HOME:.3f} m")
print("  any fixed-offset machine: every window contains the final in-line body, so share <= (S - I0)/S:")
for S in SPACINGS:
    print(f"    S {S}: share <= {100*(S-I0h)/S:.1f} % (drive home), <= {100*(S-I0)/S:.1f} % (no drive home); never 100 %")
print("  every bay needs the body's place along the bay to move by at least the window length (>= I0 = %.2f m) per bay, or matched piles" % I0)

# ============================== R5: 8 and 10 modules ==============================
hr("R5: bays of 8, 9, 10 modules: holds symmetric about the centre, and one pile per bay (matched)")
for n in (8, 9, 10):
    Lb = bay_len(n); c = Lb / 2
    pairs = [(a, b) for a in range(1, n + 1) for b in range(a + 1, n + 1) if abs(hold(a) + hold(b) - 2 * c) < 1e-6]
    txt = []
    for a, b in pairs:
        sig, sd, f, dr, sl = bay_on_grips(hold(a), hold(b) - hold(a), n)
        txt.append(f"hold_{a}/{b} {hold(b)-hold(a):.3f} apart, body {hold(b)-hold(a)+2*END_OVER:.2f}: {sig/1e6:.0f}/{sd/1e6:.0f} MPa {f:.1f} Hz")
    print(f"  {n} modules, tube {Lb:.3f} m: " + "; ".join(txt))
    for vid in ("V0", best_id):
        print(f"     one pile per bay ({Lb:.3f} m): {vid} span {rows[vid]['span']:.2f} -> {'fits with %.2f m to spare' % (Lb - rows[vid]['span']) if rows[vid]['span'] < Lb else 'does not fit'};"
              f" two per bay ({Lb/2:.3f} m): {'fits with %.2f m' % (Lb/2 - rows[vid]['span']) if rows[vid]['span'] < Lb/2 else 'does not fit'}")

L8 = hold(6) - hold(3) + 2 * END_OVER
b8, R8, W8, c8 = best_entry(L8, hold(6) - hold(3) + 0.024, 35, "S", 1)
sp8 = b8[0] + 2 * BAND + DRIVE_HOME
print(f"  8 modules with 140's machine shortened to hold_3/hold_6 (body {L8:.3f} m, overhangs 3.020 m as 140's): span {sp8:.3f} m;"
      f" uniform 8.0/8.5/9.1: {' / '.join('%.1f' % (100*share(S, all_windows(c8))) for S in SPACINGS)} %;"
      f" one pile per bay (9.472 m) fits with {bay_len(8) - sp8:.2f} m to spare")
for S in SPACINGS:
    print(f"  uniform {S} m against a matched pile per bay: 9-module bay {SECTION:.3f} m is {SECTION/S:.2f} spacings, 8-module {bay_len(8):.3f} m is {bay_len(8)/S:.2f}")
