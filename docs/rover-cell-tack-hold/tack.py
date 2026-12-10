#!/usr/bin/env python3
"""What holds a tacked module still until its finish rivets are set (task 443).

Standard library only.  Prints R1 (the rivet tool's push), R2 (what a set rivet leaves in
the joint, slip loads, slot room) and R3 (margins against slip and lift for three tack
patterns side by side).  `--check` reprints the tables and exits 0 when the headline figures
in README.md still hold.

Tags: pub = published (README gives the link, page or table), der = derived here,
ours = our estimate (README gives the reasoning).  Lengths in m, forces in N.
"""
import math
import sys

G = 9.81

# ---- parts (library/parts.md, docs/rover-cell-rail-790/) ------------------------------------
M_MOD = 32.4                    # kg, pub: Jinko module (parts.md)
W = M_MOD * G                   # N
MOD_X, MOD_Y = 2.382, 1.134     # m, pub: module; x along the rail (across the tube), y along the tube
FRAME_H = 0.030                 # m, pub: frame height (parts.md, Jinko)
HOLE_X = 0.395                  # m, pub/ours: rivets at the 790 mm span (287)
ROW_Y = 1.096                   # m, pub: hole rows 1,096 apart (parts.md)
CY = ROW_Y / 2                  # centroid from the outer rail's row
A_MOD = MOD_X * MOD_Y
# holes: name -> (x, y); rail O (outer, y = 0) holds 2 and 3, the shared rail S (y = 1.096) 0 and 1
HOLES = {0: (-HOLE_X, ROW_Y), 1: (HOLE_X, ROW_Y), 2: (-HOLE_X, 0.0), 3: (HOLE_X, 0.0)}
TWIST = {2: +1, 3: -1, 1: +1, 0: -1}   # the four-point support's self-equilibrated twist mode

PATTERNS = {   # name: (tack holes, finish holes set next by the two rivet arms)
    "outer rail (K, 2+3)": ((2, 3), (0, 1)),
    "diagonal (0+3)": ((0, 3), (1, 2)),
    "one tack (3)": ((3,), (0, 1, 2)),
}

# ---- R1: the tool ---------------------------------------------------------------------------
TOOL_PULL_MAX = 20000.0         # N, pub: Huck BV4500-118, Boellhoff data sheet p. 1
MANDREL_BREAK = 16000.0         # N, pub: GESIPA G-Bulb 6.4 (steel), max; nearest published bulbing 1/4 in
MANDREL_D = 4.25e-3             # m, pub: GESIPA G-Bulb 6.4 x 13, art. 1433928
MANDREL_FREE = 0.040            # m, ours: mandrel in tension, bulb to jaws (rivet 13-20 + nose ~25)
E_STEEL = 193e9                 # Pa, pub: EN 10088-1 Annex E (austenitic stainless 200 GPa; 193 taken low)
TOOL_FRAME_SHARE = 1.0          # ours: the tool's frame and nose store as much again as the mandrel
M_TOOL = 2.5 + 0.78             # kg, pub: BV4500 with 5 Ah battery 2.5; SCHUNK AGE-F-XY-063-1 0.78
T_UNLOAD = (0.5e-3, 2.0e-3)     # s, ours: the nose unloads over the tool frame's release
STRAP_PRELOAD = 11000.0         # N, der (265): M8 strap bolt at 17.6 N m, K 0.20 (parts.md)
FLOAT_F = 25.0                  # N, pub: SCHUNK AGE-F-XY-063-1 return force, top of 12-25 N (349)
FLOAT_FD = 3000.0               # N, pub: SCHUNK AGE-F-XY-063-1 permitted axial force Fd
TIP_ANGLE = 45.0                # deg, pub (381): ABP-4U8's tapered tip, scaled from Howmet's drawing
PUSH = (50.0, 150.0)            # N, ours: the arm's push to seat the nose and rivet before the pull

# ---- R2: the joint --------------------------------------------------------------------------
CLAMP = (0.0, 7120.0)           # N, ours lower bound 0 (no maker publishes it); upper: sleeve tension
                                #   >= 1,600 lbf (pub: Howmet ABP-4U8, 287) caps what can be retained
MU_AL_SS = (0.22, 0.30)         # pub: SIS Handbook Aluminium ed. 3 (2003): hard anodised 0.22, anodised 0.30 v. steel
MU_SS_GALV = (0.20, 0.30)       # pub: EN 1090-2 Table 18 class D (as rolled) 0.20; AASHTO LRFD 8th C6.13.2.8 HDG 0.30
MU_SS_SS = (0.20, 0.32)         # pub: SIROCO D6.2 Table 1/Table 4, 1D stainless (for the plate and head)
MU_PHYSICS = 0.61               # pub: Engineering ToolBox aluminium-mild steel, clean and dry (physics.md)
PULLOUT = 1000.0                # N, pub: ETA-13/0255 via 282: blind rivet pull-out from 1.7 mm Al, low end
BODY_D = 6.60                   # mm, pub: Howmet ABP-4U8 body max (287)
SLOTS = {                       # name: (along the tube, across the tube), mm
    "rail slot 7.1 x 13.5 (292)": (13.5, 7.1),
    "frame slot 10 x 7 (pub)": (7.0, 10.0),
    "clip lower leg 7.0 x 10 (287)": (7.0, 10.0),
    "clip upper leg 7.0 x 9.0 (287)": (7.0, 9.0),
}

# ---- wind (task 437, branch org/437-find-how-hard-the-wind, 976f71c, wind.py and README R1-R3) ----
RHO = 1.20                      # kg/m3 (437, from 415)
GUST_10M = 12.0                 # m/s, 3-s gust at 10 m: the site's work limit (411)
GUST_RATIO = {1.8: 0.781, 2.5: 0.824}   # 437 R2: gust(z)/gust(10 m), EN 1991-1-4 (4.8)
DYN = 1.059                     # 437 R3: buffeting factor, at most
CN_UP = {                       # 437 R1 adopted, upper magnitudes; e = centre of pressure off the centre
    "across, 0 deg": (0.85, (0.25 * MOD_X, 0.0)),
    "across, 5 deg": (0.95, (0.25 * MOD_X, 0.0)),
    "along, end module": (0.92, (0.0, 0.25 * MOD_Y)),   # ASCE windward overhang; d/4 on the module (ours)
}
CF_EDGE = 0.9                   # 437: EN 1991-1-4 Fig. 7.23
CFR = 0.02                      # 437: EN 1991-1-4 Table 7.10, rough end
TILT_DEG = 0.25 + 0.86          # deg: platform_tilt row 0.25 + a rail's round on the tube 0.86 (parts.md)
K_TWIST = (15.0 / 13.79, 136.3 / 13.79)   # N/mm, der from 427 (a658da6): 15-136 N at 1 deg, 13.79 mm at 790
GATE_LIFT = ROW_Y * math.tan(math.radians(0.15)) * 1000   # mm: physics' 0.15 deg gate over the rows


def q_peak(z=1.8):
    return 0.5 * RHO * (GUST_10M * GUST_RATIO[z]) ** 2 * DYN


# ---- statics --------------------------------------------------------------------------------
def bilinear(x, y, fz):
    """Reactions (+ up on the module) at the four holes for a vertical load fz (+ down) at (x, y)."""
    wx = (x + HOLE_X) / (2 * HOLE_X)
    wy = y / ROW_Y
    return {0: fz * (1 - wx) * wy, 1: fz * wx * wy, 2: fz * (1 - wx) * (1 - wy), 3: fz * wx * (1 - wy)}


def add(a, b, k=1.0):
    return {i: a[i] + k * b[i] for i in a}


R_WEIGHT = bilinear(0.0, CY, W)


def uplift_loads(case, sx=1, sy=1, z=1.8):
    cn, (ex, ey) = CN_UP[case]
    lift = q_peak(z) * cn * A_MOD
    return [(sx * ex, CY + sy * ey, -lift)], lift


def lift_factor(tacks, dist, rigid):
    """Factor on the disturbance's vertical loads at which an untacked corner lifts.
    flex: the first untacked corner whose share (bilinear) reaches 0 (the module is twist-soft, 427).
    rigid: no reaction set with the twist mode keeps untacked >= 0 and tacked >= -PULLOUT."""
    rd = {i: 0.0 for i in HOLES}
    for (x, y, fz) in dist:
        rd = add(rd, bilinear(x, y, fz))
    if not rigid:
        lam = math.inf
        for i in HOLES:
            if i not in tacks and rd[i] < 0:
                lam = min(lam, -R_WEIGHT[i] / rd[i])
        return lam

    def ok(lam):
        r = add(R_WEIGHT, rd, lam)
        lo = {i: (-PULLOUT if i in tacks else 0.0) for i in HOLES}
        tmin = max([lo[i] - r[i] for i in HOLES if TWIST[i] > 0], default=-math.inf)
        tmax = min([r[i] - lo[i] for i in HOLES if TWIST[i] < 0], default=math.inf)
        return tmin <= tmax + 1e-9
    if ok(1e4):
        return math.inf
    lo, hi = 0.0, 1e4
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if ok(mid) else (lo, mid)
    return lo


def contacts(tacks, clamp, mu_low, vloads):
    """Friction caps (x, y, cap) at the four holes for a clamp and the vertical loads given.
    A tack slips through the cheaper of two paths with the same normal sum 2P + R:
    flange+clip+rivet over the rail top and the plate (stainless/galvanised) or the flange
    inside its clip (anodised Al/stainless); an untacked corner slides on its clip's lower leg."""
    r = dict(R_WEIGHT)
    for (x, y, fz) in vloads:
        r = add(r, bilinear(x, y, fz))
    mu_t = min(MU_AL_SS[0], MU_SS_GALV[0]) if mu_low else min(MU_AL_SS[1], MU_SS_GALV[1])
    mu_u = MU_SS_GALV[0] if mu_low else MU_SS_GALV[1]
    out = []
    for i, (x, y) in HOLES.items():
        if i in tacks:
            out.append((x, y, mu_t * max(2 * clamp + r[i], 0.0)))
        else:
            out.append((x, y, mu_u * max(r[i], 0.0)))
    return out


def slip_factor(cons, loads):
    """Least factor on the in-plane loads (x, y, fx, fy) at which the module slides: the upper-bound
    theorem over translations and rotations about a grid of centres, refined about the least."""
    def lam_rot(cx, cy, w):
        d = 0.0
        p = 0.0
        for (x, y, c) in cons:
            d += c * math.hypot(x - cx, y - cy)
        for (x, y, fx, fy) in loads:
            p += w * (fx * -(y - cy) + fy * (x - cx))
        return d / p if p > 1e-12 else math.inf
    best = math.inf
    dsum = sum(c for (_, _, c) in cons)
    for k in range(360):
        a = math.radians(k)
        p = sum(fx * math.cos(a) + fy * math.sin(a) for (_, _, fx, fy) in loads)
        if p > 1e-12:
            best = min(best, dsum / p)
    arg = None
    step = 0.1
    for ix in range(-40, 41):
        for iy in range(-30, 42):
            for w in (1, -1):
                v = lam_rot(ix * step, iy * step, w)
                if v < best:
                    best, arg = v, (ix * step, iy * step, w)
    if arg:
        cx0, cy0, w = arg
        for ix in range(-20, 21):
            for iy in range(-20, 21):
                v = lam_rot(cx0 + ix * 0.005, cy0 + iy * 0.005, w)
                best = min(best, v)
    return best


# ---- R1 -------------------------------------------------------------------------------------
def r1():
    a = math.pi * MANDREL_D ** 2 / 4
    k = E_STEEL * a / MANDREL_FREE
    u = MANDREL_BREAK ** 2 / (2 * k) * (1 + TOOL_FRAME_SHARE)
    j = math.sqrt(2 * M_TOOL * u)
    mu = MU_AL_SS[1]
    t = math.radians(TIP_ANGLE)
    vert = FLOAT_F * (math.cos(t) + mu * math.sin(t)) / (math.sin(t) - mu * math.cos(t))
    peaks = [2 * j / tu for tu in T_UNLOAD]   # triangular pulse
    return dict(u=u, j=j, capture_v=vert, capture_h=FLOAT_F, peaks=peaks)


# ---- report ---------------------------------------------------------------------------------
def fmt(v, w=6, d=2):
    if v == math.inf:
        return f"{'inf':>{w}}"
    return f"{v:{w}.{d}f}"


def main():
    check = "--check" in sys.argv
    out = []
    p = out.append
    R1 = r1()
    q = q_peak()
    p("== R1: what the tool does to the stack (setting from below) ==")
    p(f"  push before the pull (arm seats nose and rivet)  {PUSH[0]:.0f}-{PUSH[1]:.0f} N  (ours; float allows Fd {FLOAT_FD:.0f} N)")
    p(f"  into the module while the tip is captured        up {R1['capture_v']:.0f} N, sideways {R1['capture_h']:.0f} N (float-limited, mu {MU_AL_SS[1]})")
    p(f"  peak pull during the set (mandrel break)         <= {MANDREL_BREAK/1000:.0f} kN (tool max {TOOL_PULL_MAX/1000:.0f} kN): reacted inside the tool, nose on head")
    p(f"  net force into joint during the pull             = the arm's push (the pull is internal)")
    p(f"  break: energy {R1['u']:.2f} J, impulse {R1['j']:.1f} N s up into the joint (tool recoils down); "
      f"peak {R1['peaks'][1]/1000:.1f}-{R1['peaks'][0]/1000:.1f} kN against the strap's {STRAP_PRELOAD/1000:.1f} kN")
    p("")
    p("== R2: what a set rivet leaves; slip loads (pure translation, module on 4 clips) ==")
    p(f"  clamp: lower bound {CLAMP[0]:.0f} N (none published), cannot exceed the sleeve's {CLAMP[1]/1000:.2f} kN")
    p(f"  mu anodised Al / stainless {MU_AL_SS[0]}-{MU_AL_SS[1]}; stainless / galvanised {MU_SS_GALV[0]}-{MU_SS_GALV[1]}; physics uses {MU_PHYSICS}")
    p("  slip load = mu x (weight on the clips + 2 x clamp per tack); same along and across (friction is isotropic)")
    p("  tacks | clamp kN | slip load N (mu low) | (mu high) | physics today (0.61, no clamp)")
    for n in (1, 2):
        for c in (0.0, 1.0):
            lo = MU_SS_GALV[0] * W + n * 2 * c * 1000 * min(MU_AL_SS[0], MU_SS_GALV[0])
            hi = MU_SS_GALV[1] * W + n * 2 * c * 1000 * min(MU_AL_SS[1], MU_SS_GALV[1])
            p(f"  {n:5d} | {c:8.1f} | {lo:20.0f} | {hi:9.0f} | {MU_PHYSICS * W:.0f}")
    p(f"  room before the body ({BODY_D:.2f} max) bears, each side of centre (mm): along the tube / across")
    for name, (al, ac) in SLOTS.items():
        p(f"    {name:32s} {max(al - BODY_D, 0)/2:5.2f} / {max(ac - BODY_D, 0)/2:5.2f}")
    al = (SLOTS['rail slot 7.1 x 13.5 (292)'][0] - BODY_D) / 2 + (SLOTS['frame slot 10 x 7 (pub)'][0] - BODY_D) / 2
    ac = (SLOTS['rail slot 7.1 x 13.5 (292)'][1] - BODY_D) / 2 + (SLOTS['clip upper leg 7.0 x 9.0 (287)'][1] - BODY_D) / 2
    p(f"  slip before bearing, centred: along {al:.2f} mm, across {ac:.2f} mm "
      f"(rivet off centre in the 13.5 slot: up to {SLOTS['rail slot 7.1 x 13.5 (292)'][0] - BODY_D + 0.2:.1f} one way)")
    p("")
    # R3
    p(f"== R3: margins (factor on the disturbance at which the hold is lost), gust {GUST_10M:.0f} m/s at 10 m, "
      f"q {q:.1f} Pa at 1.8 m ==")
    names = list(PATTERNS)
    rows = []

    def lift_cases(tacks, fin):
        cases = []
        for case in CN_UP:
            for sx in (1, -1):
                for sy in (1, -1):
                    ld, _ = uplift_loads(case, sx, sy)
                    cases.append(("gust " + case, ld))
        gust = [c for c in cases]
        push_c = [("capture push", [(HOLES[h][0], HOLES[h][1], -R1['capture_v']) for h in fin[:2]])]
        push_m = [("arm push on a miss", [(HOLES[h][0], HOLES[h][1], -PUSH[1])]) for h in fin]
        combo = [("gust + capture push", g[1] + push_c[0][1]) for g in gust]
        return {"lift: gust": gust, "lift: capture push": push_c, "lift: push on a miss (150 N)": push_m,
                "lift: gust + capture push": combo}

    res = {}
    for nm in names:
        tacks, fin = PATTERNS[nm]
        lc = lift_cases(tacks, fin)
        for key, cases in lc.items():
            for rigid in (False, True):
                lab = key + (" (module tips)" if rigid else " (corner unloads)")
                v = min(lift_factor(tacks, ld, rigid) for (_, ld) in cases)
                res.setdefault(lab, {})[nm] = v
        # slip: gust across / along (drag + tilt, normals reduced by the uplift), capture side force
        for clamp in (0.0, 1000.0):
            for key, case, dirn in (("slip: gust across", "across, 5 deg", (1, 0)),
                                    ("slip: gust along", "along, end module", (0, 1))):
                worst = math.inf
                for s in (1, -1):
                    ld, _ = uplift_loads(case, s, s)
                    area = (MOD_Y if dirn[0] else MOD_X) * FRAME_H
                    drag = q * (CF_EDGE * area + CFR * 2 * A_MOD)
                    tilt = W * math.sin(math.radians(TILT_DEG))
                    f = drag + tilt
                    loads = [(ld[0][0], ld[0][1], s * f * dirn[0], s * f * dirn[1])]
                    worst = min(worst, slip_factor(contacts(tacks, clamp, True, ld), loads))
                res.setdefault(f"{key}, clamp {clamp/1000:.0f} kN", {})[nm] = worst
            worst = math.inf
            for dirn in ((1, 0), (0, 1)):
                for s in (1, -1):
                    loads = [(HOLES[h][0], HOLES[h][1], s * FLOAT_F * dirn[0], s * FLOAT_F * dirn[1]) for h in fin[:2]]
                    loads.append((0.0, CY, s * W * math.sin(math.radians(TILT_DEG)) * dirn[0],
                                  s * W * math.sin(math.radians(TILT_DEG)) * dirn[1]))
                    vl = [(HOLES[h][0], HOLES[h][1], -R1['capture_v']) for h in fin[:2]]
                    worst = min(worst, slip_factor(contacts(tacks, clamp, True, vl), loads))
            res.setdefault(f"slip: capture side force, clamp {clamp/1000:.0f} kN", {})[nm] = worst
    p(f"  {'check':54s}" + "".join(f"| {n:>20s} " for n in names))
    for lab, d in res.items():
        p(f"  {lab:54s}" + "".join(f"| {fmt(d[n], 20, 2)} " for n in names))
    tight = {}
    for n in names:
        lab = min(res, key=lambda k: res[k][n])
        tight[n] = (lab, res[lab][n])
    p("  tightest:")
    for n in names:
        p(f"    {n:22s} {tight[n][0]} = {fmt(tight[n][1], 4, 2)}")
    # clamp needed so that every slip case (gust and capture side force) has margin >= 1
    p(f"  clamp a tack must retain for slip margin 1.0 in every slip case (mu low), searched to {CLAMP[1]/1000:.2f} kN:")
    need = {}
    for n in names:
        tacks, fin = PATTERNS[n]

        def worst_slip(clamp):
            w = math.inf
            for case, dirn in (("across, 5 deg", (1, 0)), ("along, end module", (0, 1))):
                for s in (1, -1):
                    ld, _ = uplift_loads(case, s, s)
                    area = (MOD_Y if dirn[0] else MOD_X) * FRAME_H
                    f = q * (CF_EDGE * area + CFR * 2 * A_MOD) + W * math.sin(math.radians(TILT_DEG))
                    w = min(w, slip_factor(contacts(tacks, clamp, True, ld),
                                           [(ld[0][0], ld[0][1], s * f * dirn[0], s * f * dirn[1])]))
            for dirn in ((1, 0), (0, 1)):
                for s in (1, -1):
                    t = W * math.sin(math.radians(TILT_DEG))
                    loads = [(HOLES[h][0], HOLES[h][1], s * FLOAT_F * dirn[0], s * FLOAT_F * dirn[1]) for h in fin[:2]]
                    loads.append((0.0, CY, s * t * dirn[0], s * t * dirn[1]))
                    vl = [(HOLES[h][0], HOLES[h][1], -R1['capture_v']) for h in fin[:2]]
                    w = min(w, slip_factor(contacts(tacks, clamp, True, vl), loads))
            return w
        if worst_slip(0.0) >= 1.0:
            need[n] = 0.0
        elif worst_slip(CLAMP[1]) < 1.0:
            need[n] = math.inf
        else:
            lo, hi = 0.0, CLAMP[1]
            for _ in range(16):
                mid = 0.5 * (lo + hi)
                lo, hi = (lo, mid) if worst_slip(mid) >= 1.0 else (mid, hi)
            need[n] = hi
        txt = f"{need[n]:6.0f} N" if need[n] < math.inf else "not reached: the module turns about its one tack"
        p(f"    {n:22s} {txt}")
    # corner gap where a twist-soft module's corner unloads (427: 15-136 N lift a corner 13.79 mm)
    p("  gap at the unloaded corner at full disturbance, twist-soft module (427: 1.1-9.9 N/mm), mm:")
    for lab in [k for k in res if k.endswith("(corner unloads)")]:
        cells = []
        for n in names:
            lam = res[lab][n]
            if lam >= 1.0:
                cells.append("0")
            else:
                deficit = 79.5 * (1 / lam - 1)   # N beyond the corner's own-weight share at lam = 1
                cells.append(f"{deficit / K_TWIST[1]:.1f}-{deficit / K_TWIST[0]:.1f}")
        p(f"    {lab[:-17]:42s}" + "".join(f"| {c:>12s} " for c in cells))
    # gust speed at which the module tips with the full capture push in place
    p("  3-s gust at 10 m at which the module tips while a finish rivet is captured (push held at full):")
    tipgust = {}
    for n in names:
        tacks, fin = PATTERNS[n]
        push = [(HOLES[h][0], HOLES[h][1], -R1['capture_v']) for h in fin[:2]]
        best = math.inf
        for case in CN_UP:
            for sx in (1, -1):
                for sy in (1, -1):
                    ld, _ = uplift_loads(case, sx, sy)

                    def tips(g):
                        return lift_factor(tacks, [(x, y, fz * g) for (x, y, fz) in ld] + push, True) < 1
                    if not tips(20.0):
                        continue
                    lo, hi = 0.0, 20.0
                    for _ in range(40):
                        mid = 0.5 * (lo + hi)
                        lo, hi = (lo, mid) if tips(mid) else (mid, hi)
                    best = min(best, hi)
        tipgust[n] = GUST_10M * math.sqrt(best)
        p(f"    {n:22s} {tipgust[n]:5.1f} m/s")
    p(f"  break kick (rail, not the module): peak {R1['peaks'][1]/1000:.1f}-{R1['peaks'][0]/1000:.1f} kN against the strap's "
      f"{STRAP_PRELOAD/1000:.1f} kN preload: {STRAP_PRELOAD / R1['peaks'][0]:.2f}-{STRAP_PRELOAD / R1['peaks'][1]:.2f} (ours, upper-bound energy)")
    p(f"  a lift of the untacked corner by physics' 0.15 deg gate is {GATE_LIFT:.2f} mm over the rows")
    print("\n".join(out))
    if check:
        k, d, o = names
        exp = [  # (label, pattern, value printed when README was written, tolerance)
            ("lift: gust (module tips)", k, 1.51, 0.02),
            ("lift: gust (module tips)", d, 6.45, 0.05),
            ("lift: gust (module tips)", o, 0.89, 0.02),
            ("lift: gust (corner unloads)", k, 0.89, 0.02),
            ("lift: capture push (corner unloads)", k, 1.71, 0.02),
            ("lift: gust + capture push (module tips)", k, 0.80, 0.02),
            ("lift: gust + capture push (module tips)", d, 5.13, 0.05),
            ("lift: gust + capture push (module tips)", o, 0.70, 0.02),
            ("slip: gust along, clamp 0 kN", k, 2.27, 0.03),
            ("slip: capture side force, clamp 0 kN", k, 0.46, 0.02),
            ("slip: capture side force, clamp 1 kN", k, 5.54, 0.10),
            ("slip: capture side force, clamp 1 kN", o, 0.49, 0.02),
        ]
        bad = [(lab, n, round(res[lab][n], 3), v) for (lab, n, v, tol) in exp if abs(res[lab][n] - v) > tol]
        for n, v in ((k, 9.5), (d, 29.9), (o, 9.5)):
            if abs(tipgust[n] - v) > 0.1:
                bad.append(("tip gust", n, round(tipgust[n], 2), v))
        if res["lift: capture push (module tips)"][d] < 20:
            bad.append("diagonal no longer holds the capture push rigidly")
        if need[o] != math.inf:
            bad.append("one tack reaches slip margin 1 with a clamp")
        if bad:
            print("CHECK FAILED:", bad)
            return 1
        print("check: headline figures hold")
    return 0


if __name__ == "__main__":
    sys.exit(main())
