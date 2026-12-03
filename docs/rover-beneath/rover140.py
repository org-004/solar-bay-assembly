"""Run 140: a rover beneath the modules, between the piles. Sizing arithmetic.
python3 -I rover140.py   (stdlib only, < 10 s). Units SI. Basis: pub / der / ours.
Frames: row line along Y at X = 0; the aisle (and the next row) on +X; ground level.
Bay frame (bay_hardware.h): Y from the plain end, axis at z = 0."""
import math, sys

g = 9.81
# ---------------- the bay (src/bay_hardware.h at 9978bf4; parts.md) ----------------
SECTION = 10.616; HALF_BAY_W = 2.382 / 2
R_TUBE = 0.062; STRAP_BOTTOM = -0.095; RAIL_TOP = 0.124; MOD_TOP = 0.154
RAIL_FOOT = RAIL_TOP - 0.080           # hat's feet (rail underside), +0.044 over the axis
RAIL_Y = [0.160 + 1.144 * k for k in range(10)]
HOLD3 = (RAIL_Y[2] + 0.05 + RAIL_Y[3] - 0.05) / 2   # 3.020
HOLD7 = (RAIL_Y[6] + 0.05 + RAIL_Y[7] - 0.05) / 2   # 7.596
BAY_C = SECTION / 2
M_BAY, M_GRIP = 410.3, 450.0
BAY_CG_ABOVE_AXIS = (291.6 * (0.124 + 0.015) + 23.5 * 0.08) / M_BAY   # run 100, der
# ---------------- the field (field.md, placement_model.h) ----------------
SEAT = 0.0877            # axis over pile top in the V saddle (placement_model.h, ours)
SADDLE_TOP = -R_TUBE + 0.10   # saddle faces ~0.1 m above the tube's bottom, rel. seated axis
PILE_TOL_Z = 0.020       # pile top height tolerance (Trina, pub)
Z_RANGE = 0.10           # joint height correction range (089)
PITCH_DIFF = 0.120       # +-3 deg over the masts' 4.576 m (ours, = run 100)
C_V = 0.05               # vertical clearance kept (ours)
PILE_HALF = 0.075        # W6 pile, 150 mm square envelope (pub section, ours as envelope)
C_PLAN = 0.15            # plan clearance needed: pile +-0.05 along row (pub) + rover path +-0.10 (ours)
# ---------------- the machine (this run) ----------------
MAST_SPACING = HOLD7 - HOLD3          # 4.576, masts under hold_3 / hold_7
BODY_L, BODY_W = 5.20, 1.40           # masts 0.30 m from each end (ours)
SWEEP_W = 1.60                        # tyres at full lock reach 0.80 m each side (der below)
WB, TRACK = 4.60, 1.10
TYRE_OD, TYRE_W = 0.59, 0.18          # 6.50-10 pneumatic industrial class (ours)
LOCK = 35.0                            # deg, all four wheels, counter-phase (ours)
R_MIN = (WB / 2) / math.tan(math.radians(LOCK))
GROUND_CLR, BODY_TOP = 0.20, 0.70
CRADLE_DEPTH = 0.15                   # cradle + clamp + side-shift above the mast top (ours)
CRADLE_LO = BODY_TOP + CRADLE_DEPTH   # contact (tube bottom) height, masts down
CRADLE_HI = 2.20
SIDE_SHIFT = 0.245                    # per cradle, +-, across (this run, R5)
M_ROVER = 1500.0; H_ROVER = 0.45
PILE_TOPS = (1.1, 1.8)

def hr(t): print("\n== " + t + " ==")

# ============================== R2 heights ==============================
hr("R2: heights (m above ground), level ground")
need_lo, need_hi = 9, 0
for P in PILE_TOPS:
    a = P + SEAT
    placed_top = a + MOD_TOP + PILE_TOL_Z
    # entry: carried bay's lowest point (strap ears) over the placed modules' top, + C_V
    entry_axis = placed_top + C_V - STRAP_BOTTOM
    entry_cradle = entry_axis - R_TUBE
    # engagement: level with the mate, +-Z_RANGE, plus the pitch differential at one mast
    eng_hi = a + Z_RANGE + PITCH_DIFF - R_TUBE
    eng_lo = a - Z_RANGE - PITCH_DIFF - R_TUBE
    # release: cradle C_V below the resting tube's bottom (pile low by the Z range)
    rel = a - Z_RANGE - R_TUBE - C_V
    # exit: cradle below the straps' ears of the placed bay (low by the Z range), - C_V
    exit_ = a - Z_RANGE + STRAP_BOTTOM - C_V
    need_lo = min(need_lo, eng_lo, rel, exit_); need_hi = max(need_hi, entry_cradle, eng_hi)
    print(f"pile top {P}: seated axis {a:.3f}; tube bottom {a-R_TUBE:.3f}; strap ears {a+STRAP_BOTTOM:.3f};"
          f" modules underside {a+RAIL_TOP:.3f}, top {a+MOD_TOP:.3f}; saddle top {a+SADDLE_TOP:.3f}")
    print(f"   cradle (tube-bottom) heights needed: entry {entry_cradle:.3f} (axis {entry_axis:.3f}, raise {entry_axis-a:.3f} over seated);"
          f" engage {eng_lo:.3f}..{eng_hi:.3f}; release <= {rel:.3f}; exit <= {exit_:.3f}")
    print(f"   clearances: entry, carried strap ears over placed module top {entry_axis+STRAP_BOTTOM-(a+MOD_TOP):.3f}"
          f" (over saddle top {entry_axis+STRAP_BOTTOM-(a+SADDLE_TOP):.3f}); exit, lowered cradle {CRADLE_LO:.2f} under placed straps"
          f" {a+STRAP_BOTTOM-CRADLE_LO:.3f} nominal, {a-Z_RANGE+STRAP_BOTTOM-CRADLE_LO:.3f} with the pile 0.10 low;"
          f" body top {BODY_TOP} under placed/next-row modules {a+RAIL_TOP-BODY_TOP:.3f}")
print(f"mast range needed: cradle {need_lo:.3f} .. {need_hi:.3f}; chosen {CRADLE_LO:.2f} .. {CRADLE_HI:.2f}"
      f" (stroke {CRADLE_HI-CRADLE_LO:.2f}); margin low {need_lo-CRADLE_LO:+.3f}, high {CRADLE_HI-need_hi:+.3f}")
stage = (CRADLE_LO - GROUND_CLR - 0.02)
print(f"mast collapsed length {stage:.2f} m in the body; 4 stages, 0.18 m overlap: stroke {3*(stage-0.18):.2f} m"
      f" (need {CRADLE_HI-CRADLE_LO:.2f})")
lock_w = TYRE_OD * math.sin(math.radians(LOCK)) + TYRE_W * math.cos(math.radians(LOCK))
print(f"tyre at {LOCK} deg lock spans {lock_w:.3f} m across: outer edge {TRACK/2+lock_w/2:.3f} m from centre"
      f" -> swept width {2*(TRACK/2+lock_w/2):.2f} (used {SWEEP_W})")
print(f"turning radius (centre, counter-phase 4WS) {R_MIN:.3f} m; outer body corner {math.hypot(R_MIN+SWEEP_W/2, BODY_L/2):.3f} m;"
      f" kerb-to-kerb diameter {2*math.hypot(R_MIN+SWEEP_W/2, BODY_L/2):.2f} m")
wl = (M_ROVER + M_GRIP) / 4
print(f"wheel load static {wl:.0f} kg; x1.5 for slope and dynamics {1.5*wl:.0f} kg")

# ============================== R3 swept path ==============================
def rect(cx, cy, yaw, L, W):
    c, s = math.cos(yaw), math.sin(yaw)
    pts = []
    for dy, dx in ((L/2, W/2), (L/2, -W/2), (-L/2, -W/2), (-L/2, W/2)):
        # body frame: +y forward (along heading), +x to the right (+X when yaw = 0)
        pts.append((cx + dx * c - dy * s, cy + dx * s + dy * c))
    return pts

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

def s_curve(D, R, s, n=240):
    """Centre path from (D, -) to (0, 0), heading +Y, ending at the origin: arc toward -X by th,
    straight s, arc back by th. Counter-phase 4WS: the centre follows the arcs. Returns
    poses (x, y, yaw) from start to end, and th. yaw > 0 = nose toward -X."""
    # D = 2R(1-cos th) + s sin th
    lo, hi = 0.0, math.pi / 2
    for _ in range(80):
        th = (lo + hi) / 2
        if 2 * R * (1 - math.cos(th)) + s * math.sin(th) < D: lo = th
        else: hi = th
    th = (lo + hi) / 2
    # build backwards from the end (0,0,yaw 0); then reverse
    poses = []
    x, y, yaw = 0.0, 0.0, 0.0
    # last arc (turning back to straight), traced backwards: centre of curvature at +X side
    for i in range(n + 1):
        f = th * i / n
        poses.append((R * (1 - math.cos(f)), -R * math.sin(f), f))
    x0, y0, _ = poses[-1]
    for i in range(1, n + 1):
        d = s * i / n
        poses.append((x0 + d * math.sin(th), y0 - d * math.cos(th), th))
    x1, y1, _ = poses[-1]
    # first arc traced backwards: from yaw th to 0, centre of curvature on -X side
    cxc, cyc = x1 - R * math.cos(th), y1 - R * math.sin(th)
    for i in range(1, n + 1):
        f = th * (1 - i / n)
        poses.append((cxc + R * math.cos(f), cyc + R * math.sin(f), f))
    poses.reverse()
    return poses, th

BAND = PILE_HALF + C_PLAN
def band_extent(poses, L=BODY_L, W=SWEEP_W, band=BAND):
    lo, hi = 1e9, -1e9
    for x, y, yaw in poses:
        poly = clip_x(rect(x, y, yaw, L, W), -band, band)
        for p in poly:
            lo, hi = min(lo, p[1]), max(hi, p[1])
    return lo, hi

def bay_extents(poses, raise_ok=True):
    xmax = -1e9; ymax = -1e9
    for x, y, yaw in poses:
        for px, py in rect(x, y, yaw, SECTION, 2 * HALF_BAY_W):
            xmax = max(xmax, px); ymax = max(ymax, py)
    return xmax, ymax   # ymax: furthest forward point of the bay, relative to the final centre

D_START = SWEEP_W / 2 + PILE_HALF + C_PLAN + 0.002    # body beside the pile line, clear of it by C_PLAN
hr(f"R3: entry S-curve, counter-phase 4WS, R_min {R_MIN:.2f} m; start offset D {D_START:.3f} m (body beside the pile line)")
print("R m   s m   th deg  band extent E m  pile gap face-face needed m  centre spacing m  bay max X m")
best = None; rows = []
for R in (R_MIN, 4.0, 5.0, 6.0, 8.0, 10.0, 15.0):
    for s in (0.0, 0.5, 1.0, 2.0):
        poses, th = s_curve(D_START, R, s)
        lo, hi = band_extent(poses)
        E = hi - lo
        bx, _ = bay_extents(poses)
        rows.append((R, s, th, E, lo, hi, bx, poses))
        if s == 0.0 or R == R_MIN:
            print(f"{R:5.2f} {s:4.1f} {math.degrees(th):7.1f} {E:12.3f} {E + 2*C_PLAN:16.3f} {E + 2*BAND:16.3f} {bx:12.3f}")
best = min(rows, key=lambda r: r[3])
R, s, th, E, lo, hi, bx, poses = best
print(f"least gap: R {R:.2f} s {s} th {math.degrees(th):.1f} deg: body in the pile band from Y {lo:.3f} to {hi:.3f}"
      f" (final body {-BODY_L/2:.2f}..{BODY_L/2:.2f}); gap face-face {E+2*C_PLAN:.3f}, centre spacing {E+2*BAND:.3f}")
G_NEED = E + 2 * C_PLAN; S_NEED = E + 2 * BAND
ENTRY = best

# the rover's place in the model's gap: pile A (placed bay) at bay Y -0.5, pile B at 10.116
hr("R3: in the field model's row (one pile per bay: A at bay Y -0.5, B at +10.116; S 10.616 m)")
for g_off in (0.0, 0.40):
    yc = BAY_C + g_off      # rover centre in bay coordinates (stand-off g behind the mate during entry)
    a_face, b_face = -0.5 + PILE_HALF, 10.116 - PILE_HALF
    # the swept band (relative to the final centre) must lie inside the faces
    # entry heading: the rover drives toward +bay Y (away from the placed bay) or toward -bay Y
    for sgn, lab in ((+1, "S-curve ending heading away from the placed bay"), (-1, "S-curve ending heading toward the placed bay")):
        ylo, yhi = (yc + lo, yc + hi) if sgn > 0 else (yc - hi, yc - lo)
        print(f"  stand-off {g_off:.2f}, {lab}: body band {ylo:.3f}..{yhi:.3f};"
              f" clearance to pile A face {ylo - a_face:.3f}, pile B face {b_face - yhi:.3f} (need >= {C_PLAN})")

hr("R3: where the bay (10.616 x 2.382, raised) goes on the least-gap path")
_, fy = bay_extents(ENTRY[7])
print(f"  bay's furthest point forward {fy - SECTION/2:+.3f} m past its final plain end: at stand-off 0.40 the plain-end corners stay {0.40 - (fy - SECTION/2):.3f} m short of the placed bay's end in plan (they pass over it by height anyway)")
print(f"  bay's furthest +X (toward the next row) {bx:.3f} m from our row line")
for gcr in (0.25, 0.35, 0.40, 0.45):
    pitch = 2.382 / gcr
    edge = pitch - HALF_BAY_W
    print(f"  GCR {gcr:.2f}: pitch {pitch:.2f}, aisle beside a flat row {pitch-2.382:.2f}; next row's module edge at X {edge:.2f}:"
          f" plan clearance {edge - bx:+.3f}; aisle needed for a bay in the aisle {2.382 + 2*C_PLAN:.2f}")
# a path that keeps the bay out of the next row in plan: search for the least gap with bay X <= limit
hr("R3: least gap when the bay must stay clear of the next row in plan (clearance C_PLAN)")
for gcr in (0.35, 0.40, 0.45):
    pitch = 2.382 / gcr; lim = pitch - HALF_BAY_W - C_PLAN
    cand = []
    for R in [R_MIN + 0.25 * i for i in range(0, 60)]:
        for s in (0.0, 0.5, 1.0, 2.0, 3.0):
            poses, th = s_curve(D_START, R, s)
            bx2, _ = bay_extents(poses)
            if bx2 <= lim:
                l2, h2 = band_extent(poses); cand.append((h2 - l2, R, s, th, bx2, l2, h2))
    if cand:
        c = min(cand)
        print(f"  GCR {gcr:.2f} (pitch {pitch:.2f}): R {c[1]:.2f}, s {c[2]}, th {math.degrees(c[3]):.1f} deg; bay X max {c[4]:.2f} <= {lim:.2f};"
              f" gap face-face {c[0]+2*C_PLAN:.3f}, centre spacing {c[0]+2*BAND:.3f}")
    else:
        print(f"  GCR {gcr:.2f}: none")

# ASCII plan of the least-gap entry, model row (pile A at bay Y -0.5, B at 10.116), 0.25 m cells
def sketch(poses, title, g_off, sgn, bay_shown=True):
    yc = BAY_C + g_off
    cell = 0.25
    ys = [-2.0 + cell * i for i in range(int(15.0 / cell))]
    xs = [2.75 - cell * j for j in range(17)]
    def inside(poly, px, py):
        n = len(poly); ins = False
        for i in range(n):
            x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
            if (y1 > py) != (y2 > py):
                if px < x1 + (py - y1) * (x2 - x1) / (y2 - y1): ins = not ins
        return ins
    snaps = [poses[0], poses[len(poses) // 2], poses[-1]]
    def to_row(p):  # rover-frame path -> row coordinates (bay Y), mirrored by sgn
        x, y, yaw = p
        return (x, yc + sgn * y, sgn * yaw)
    print("\n" + title)
    print("   bay Y ->  " + "".join("|" if abs(y - round(y)) < 1e-9 and int(round(y)) % 2 == 0 else " " for y in ys))
    for x in xs:
        line = ""
        for y in ys:
            ch = " "
            if abs(x) < cell / 2: ch = "-"
            if bay_shown:
                xo, yo, yw = to_row(snaps[0])
                if inside(rect(xo, yo, yw, SECTION, 2 * HALF_BAY_W), x, y): ch = ":"
                xo, yo, yw = to_row(snaps[-1])
                if inside(rect(xo, yo, 0, SECTION, 2 * HALF_BAY_W), x, y): ch = "." if ch == " " or ch == "-" else ch
            if y > SECTION + 0.0 - SECTION - 0.0 and False: pass
            # placed bay: bay Y < 0 (its neck end at the mate), modules +-1.191
            if y < -0.1 and abs(x) <= HALF_BAY_W: ch = "#"
            for k, sp in enumerate(snaps):
                xo, yo, yw = to_row(sp)
                if inside(rect(xo, yo, yw, BODY_L, SWEEP_W), x, y): ch = "123"[k]
            for py in (-0.5, 10.116):
                if abs(x) <= PILE_HALF + 0.05 and abs(y - py) <= PILE_HALF + 0.05: ch = "P"
            line += ch
        print(f"  X {x:+5.2f}  " + line)
    print("   bay Y:     -2 (marks every 2 m) ... 12.75;  #: placed bay (modules, at or below its own top);"
          " P: piles A (-0.5) and B (10.116); 1/2/3: body (swept width 1.60) at the start, the inflection (yaw 32.5 deg), the end; ':' carried bay at 1, '.' at 3; exit runs 3 -> 2 -> 1")

hr("sketches")
sketch(ENTRY[7], "ENTRY: least-gap S-curve, arriving from the unbuilt end, ending heading toward the placed bay, stand-off 0.40 m", 0.40, -1)
sketch(ENTRY[7], "EXIT: the same path driven back from the seated position (stand-off 0)", 0.0, -1)

# ============================== R4 stability (run 100's criterion) ==============================
SLOPE = math.degrees(math.atan(0.15))
A_X = A_Z = 2.0
def stab(masses, edge_y, beta_deg, dyn, a_all=0.0):
    b = math.radians(beta_deg); rest = over = 0.0
    for m, y, z, pay in masses:
        gz = g * math.cos(b) + (A_Z if (dyn and pay) else 0.0)
        gy = g * math.sin(b) + (A_X if (dyn and pay) else 0.0) + a_all
        mom = m * ((edge_y - y) * gz - z * gy)
        if mom >= 0: rest += mom
        else: over -= mom
    return (rest / over if over > 0 else float('inf'))

def roll_angle(masses, beta, dyn, k_wheel, T, a_all=0.0):
    phi = 0.0
    for _ in range(8):
        bb = math.radians(beta + phi)
        mom = sum(m * (y * (g * math.cos(bb) + (A_Z if dyn and p else 0)) +
                       z * (g * math.sin(bb) + (A_X if dyn and p else 0) + a_all)) for m, y, z, p in masses)
        kz = k_wheel * T * T - sum(m * g * z for m, y, z, p in masses)
        phi = math.degrees(mom / kz)
    return phi

def tip_slope(masses, edge, dyn, k_wheel, T):
    lo, hi = -30.0, 80.0
    for _ in range(80):
        mid = (lo + hi) / 2
        phi = roll_angle(masses, mid, dyn, k_wheel, T) if k_wheel else 0
        if stab(masses, edge, mid + phi, dyn) > 1.0: lo = mid
        else: hi = mid
    return lo

hr("R4: tip by run 100's criterion (ratio >= 1.33; 2 m/s^2 outward + vertical on the bay; 15 % cross slope)")
v_turn = 0.5
a_turn = v_turn ** 2 / R_MIN
print(f"entry/exit turn: {v_turn} m/s on R {R_MIN:.2f} m -> {a_turn:.3f} m/s^2 at the centre (ours: speed)")
print("m_rover  track  pile  bay CG  offset | ratio lvl dyn | 15% dyn rigid | 15% dyn tyres 100/300 kN/m | 15% + turn static | tip slope dyn (tyres 100) | margin")
results = []
for m_r in (1000.0, 1500.0):
    for T in (0.90, 1.10, 1.30):
        for P in PILE_TOPS:
            a = P + SEAT
            entry_axis = a + MOD_TOP + PILE_TOL_Z + C_V - STRAP_BOTTOM
            hb = entry_axis + BAY_CG_ABOVE_AXIS
            for off in (0.0, SIDE_SHIFT):
                ms = [(m_r, 0.0, H_ROVER + 0.05, False), (M_GRIP, off, hb, True)]
                e = T / 2
                r_lvl = stab(ms, e, 0, True)
                r_x15 = stab(ms, e, SLOPE, True)
                r_t = []
                for k in (100e3, 300e3):
                    phi = roll_angle(ms, SLOPE, True, k, T)
                    r_t.append(stab(ms, e, SLOPE + phi, True))
                phi_s = roll_angle(ms, SLOPE, False, 100e3, T, a_turn)
                r_turn = stab(ms, e, SLOPE + phi_s, False, a_turn)
                ts = tip_slope(ms, e, True, 100e3, T)
                results.append((m_r, T, P, off, r_lvl, r_x15, r_t[0], r_t[1], r_turn, ts))
                print(f"{m_r:6.0f} {T:6.2f} {P:5.1f} {hb:6.2f} {off:6.3f} | {r_lvl:12.2f} | {r_x15:13.2f} | {r_t[0]:12.2f} {r_t[1]:12.2f} |"
                      f" {r_turn:17.2f} | {ts:22.1f} | {ts-SLOPE:+.1f} deg")
sel = [r for r in results if r[0] == M_ROVER and r[1] == TRACK]
worst = min(sel, key=lambda r: r[6])
print(f"chosen (m {M_ROVER:.0f}, track {TRACK}): worst ratio on 15 %, dynamic, tyres 100 kN/m: {worst[6]:.2f} (pile {worst[2]}, offset {worst[3]})")
# along the row: wheelbase, 15 % N-S slope, 1.0 m/s^2 braking on everything + 2 m/s^2 on the bay
ms = [(M_ROVER, 0.0, H_ROVER + 0.05, False), (M_GRIP, 0.0, 1.888 + 0.32 + BAY_CG_ABOVE_AXIS, True)]
print(f"along the row (wheelbase {WB}): 15 % slope, dynamic: ratio {stab(ms, WB/2, SLOPE, True):.2f}")
# cell: axis 1.85, 3.0 m/s at 2.0 m/s^2 (run 099), level
ms = [(M_ROVER, 0.0, H_ROVER, False), (M_GRIP, 0.0, 1.85 + BAY_CG_ABOVE_AXIS, True)]
print(f"cell floor, axis 1.85, 2.0 m/s^2 lateral on all masses: ratio {stab(ms, TRACK/2, 0, False, 2.0):.2f};"
      f" level dynamic: {stab(ms, TRACK/2, 0, True):.2f}")

# ============================== R5 joint ==============================
hr("R5: joint ranges (089) against driving, masts, and the additions")
yaw_by_drive = math.radians(2.0) * R_MIN
print(f"yaw +-2 deg by counter-phase steering: {yaw_by_drive:.3f} m of travel along the row (lateral side effect"
      f" {R_MIN*(1-math.cos(math.radians(2))):.4f} m); bay end moves {BAY_C*math.sin(math.radians(2)):.3f} m")
print(f"pitch +-3 deg by mast difference over {MAST_SPACING:.3f} m: +-{MAST_SPACING*math.tan(math.radians(3)):.3f} m")
need_x = 0.10 + MAST_SPACING / 2 * math.tan(math.radians(2.0)) + MAST_SPACING / 2 * math.tan(math.radians(1.0))
print(f"across per cradle: +-0.10 (089) + yaw 2 deg x {MAST_SPACING/2:.3f} + heading error 1 deg x {MAST_SPACING/2:.3f} = +-{need_x:.3f} (chosen +-{SIDE_SHIFT})")
lat_d = 2 * math.sqrt(R_MIN * 0.10)
print(f"across +-0.10 by steering alone (S-curve at R_min): {lat_d:.2f} m of travel, sub-mm not reachable on tyres")
mroll = M_GRIP * g * BAY_CG_ABOVE_AXIS * math.sin(math.radians(5)) + 150.0
print(f"roll +-5 deg: actuator torque {mroll:.0f} N m (gravity at 5 deg + parts.md's 150 N m hold)")

# ============================== R6 the cell ==============================
hr("R6: fastenings near the cradles (print_bay at 9978bf4), cradle 0.30 m long (rover_cell_first grip_length), +-0.12 m across")
CR_HALF_L, CR_HALF_W = 0.15, 0.12
WRIST_R = 0.08
for name, y, x, kind in [("pin", RAIL_Y[r] + d, xx, "pin") for r in range(10) for d in (-0.024, 0.024) for xx in (-0.2, 0.2)
                          if not (r == 0 and d < 0) and not (r == 9 and d > 0)] + [("strap", RAIL_Y[r], 0.0, "strap") for r in range(10)]:
    pass
pins = []
for m in range(9):
    for i in range(4):
        rail = m + i // 2; x = -0.2 if i % 2 == 0 else 0.2
        y = RAIL_Y[rail] + (0.024 if i // 2 == 0 else -0.024)
        pins.append((f"module_{m}_{i}", x, y))
blocked = []
for nm, x, y in pins:
    for hy in (HOLD3, HOLD7):
        dy = abs(y - hy) - CR_HALF_L; dx = abs(x) - CR_HALF_W
        if dy < WRIST_R + 0.013 and dx < WRIST_R + 0.013: blocked.append(nm)
print(f"hold_3 at Y {HOLD3:.3f}, hold_7 at {HOLD7:.3f}; nearest pins to a cradle end: "
      f"{min(abs(y-h) for _,_,y in pins for h in (HOLD3,HOLD7)) - CR_HALF_L:.3f} m along Y")
print(f"pins blocked by a cradle: {blocked or 'none'} of 36; strap bolts: nearest rail to a cradle end"
      f" {min(abs(r-h) for r in RAIL_Y for h in (HOLD3,HOLD7)) - CR_HALF_L:.3f} m along Y -> none of 10")
cr_max = min(abs(y - h) for _, _, y in pins for h in (HOLD3, HOLD7)) - WRIST_R - 0.013
print(f"longest cradle that blocks no pin: {2*cr_max:.2f} m")
for ax in (1.85,):
    print(f"cell, axis {ax}: body top {BODY_TOP} to rail undersides {ax+RAIL_FOOT:.3f}: {ax+RAIL_FOOT-BODY_TOP:.3f} m;"
          f" to strap ears {ax+STRAP_BOTTOM-BODY_TOP:.3f} m; to tube bottom {ax-R_TUBE-BODY_TOP:.3f} m")
print(f"lane: rover width {BODY_W} + 2 x 0.15 (093) = {BODY_W+0.30:.2f} m (landed 1.5; portal 3.8)")

# ============================== checks and the pile phase ==============================
hr("path check")
poses = ENTRY[7]
print(f"start pose x {poses[0][0]:.3f} y {poses[0][1]:.3f} yaw {math.degrees(poses[0][2]):.2f}; end x {poses[-1][0]:.3f} y {poses[-1][1]:.3f} yaw {math.degrees(poses[-1][2]):.2f};"
      f" max yaw {math.degrees(max(p[2] for p in poses)):.1f}")

hr("R3: uniform pile spacing S along a row against the bay's 10.616 m: share of bays whose piles leave the rover room")
def fits(S, phase, lo, hi):
    for g_off_set in ((0.40, 0.0),):
        pass
    ok_any = False
    for sgn in (+1, -1):
        ok = True
        for g_off in (0.0, 0.40):   # entry at the stand-off, exit after the 0.40 m drive home
            yc = BAY_C + g_off
            a, b = (yc + lo, yc + hi) if sgn > 0 else (yc - hi, yc - lo)
            a -= BAND; b += BAND
            k0 = math.floor((a - phase) / S) - 1
            for k in range(k0, k0 + 6):
                yp = phase + k * S
                if a < yp < b: ok = False
        ok_any = ok_any or ok
    return ok_any
lo_, hi_ = ENTRY[4], ENTRY[5]
for S in (5.308, 7.0, 7.5, 8.0, 8.5, 8.9, 9.1, 10.616):
    n = 2000
    share = sum(fits(S, S * i / n, lo_, hi_) for i in range(n)) / n
    print(f"  S {S:6.3f} m: {100*share:5.1f} % of pile phases leave room (least-gap path, either direction)")

hr("R4 again, moments split per force (weight inside the edge restores; lateral forces and weight beyond the edge overturn)")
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
for P in PILE_TOPS:
    a = P + SEAT
    hb = a + MOD_TOP + PILE_TOL_Z + C_V - STRAP_BOTTOM + BAY_CG_ABOVE_AXIS
    for off in (0.0, SIDE_SHIFT):
        ms = [(M_ROVER, 0.0, H_ROVER + 0.05, False), (M_GRIP, off, hb, True)]
        out = []
        for beta in (0.0, SLOPE):
            for k in (None, 100e3, 300e3):
                phi = roll_angle(ms, beta, True, k, TRACK) if k else 0.0
                out.append(stab_split(ms, TRACK / 2, beta + phi, True))
        phi = roll_angle(ms, SLOPE, True, 100e3, TRACK)
        trn = stab_split(ms, TRACK / 2, SLOPE + roll_angle(ms, SLOPE, False, 100e3, TRACK, a_turn), False, a_turn)
        print(f"  pile {P} offset {off:.3f}: level dyn rigid/100/300 {out[0]:.2f}/{out[1]:.2f}/{out[2]:.2f};"
              f" 15 % dyn rigid/100/300 {out[3]:.2f}/{out[4]:.2f}/{out[5]:.2f} (roll on 100 kN/m {phi:.1f} deg); 15 % + turn {a_turn:.3f} static, tyres 100: {trn:.2f}")
ms = [(M_ROVER, 0.0, H_ROVER + 0.05, False), (M_GRIP, 0.0, 1.888 + 0.319 + BAY_CG_ABOVE_AXIS, True)]
print(f"  along the row (wheelbase {WB}), pile 1.8, 15 % slope, dynamic, split form: ratio {stab_split(ms, WB/2, SLOPE, True):.2f}")
ms = [(M_ROVER, 0.0, H_ROVER, False), (M_GRIP, 0.0, 1.85 + BAY_CG_ABOVE_AXIS, True)]
print(f"  cell floor, axis 1.85, level, 2.0 m/s^2 on all masses (099's cell accel), split form: {stab_split(ms, TRACK/2, 0, False, 2.0):.2f}")

hr("R7: the placement floor's terms that change (123's method)")
for F in (2500.0, 5000.0):
    for m, lab in ((640.0, "portal Y carriage (123)"), (M_ROVER + M_GRIP, "whole rover driven")):
        a = F / m
        print(f"  P6 slide 0.100 m bang-bang at {F/1e3:.1f} kN on {m:.0f} kg ({lab}): {2*math.sqrt(0.1/a):.3f} s")
print(f"  arrival rise: the portal's model arrives 0.20 m over the seat (kArrivalRise); this rover arrives 0.319 m over it")
