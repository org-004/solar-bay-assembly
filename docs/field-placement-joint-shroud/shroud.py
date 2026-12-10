#!/usr/bin/env python3
"""Task 441: the joint and far-saddle shrouds against the scene's geometry (README.md).

    python3 -I docs/field-placement-joint-shroud/shroud.py           # R2's clearances, R3's and R4's figures
    python3 -I docs/field-placement-joint-shroud/shroud.py --steps   # and the least clearance of every step

Standard library only. The scene's motion comes from frames/*.txt.gz, which `--scene` rewrites from
the repository's own build (placement_sweep --poses, then field_placement:shroud_frames; ~4 min):
the hand-over to 2 s after release as the scene drives it (neck leading, grips counted from the lead,
heading toward, 215 kN/m), and the entry as planned (entry_path.h; the scene drives that plan).
Basis of every figure: pub (published, cited in README.md), der (derived here), ours (assumed).
"""
import gzip, math, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(HERE, "frames")
CASES = {"9": ["--bay", "9"], "8": ["--bay", "8"], "9drive": ["--bay", "9", "--onto", "drive"]}
SCENE_FLAGS = ["--joint", "neck", "--grips", "lead", "--heading", "toward", "--tyre-k", "215"]

# ---- the scene's geometry (entry_drive.cc, joint_model.h, row_drive.h, placement_model.h; der/ours as there)
R_TUBE = 0.062; MOD_UNDER, MOD_TOP, MOD_HALF = 0.124, 0.154, 1.191
PILE_HALF, SADDLE_HALF, SADDLE_TOP, SEAT_OVER_PILE = 0.075, 0.125, 0.038, 0.0877
# bay_figures.h (der): first rail 0.160 m from the plain end, the last 0.060 m from the shoulder; module edges
# taken 5 mm inside the rails (the 10 mm module gap halved, ours).
PLAIN_MOD_EDGE, NECK_MOD_EDGE, NECK_LEN = 0.155, 0.065, 0.100
TTA_MOUTH, DRIVE_HALF_ALONG, DRIVE_HALF_ACROSS, DRIVE_HALF_H = 0.84, 0.15, 0.20, 0.20
MOTOR_NEAR, MOTOR_FAR, MOTOR_HALF_ALONG, MOTOR_BELOW, MOTOR_ABOVE = 0.20, 0.55, 0.10, 0.25, 0.05
OTHER_MODS_FROM = 0.16
C16_DRIVE, C16_STILL = 0.050, 0.015  # directives/constraints.md
STOP_ERR = (0.10, 0.10, math.radians(1.0))  # 166's design stop error (x, y, heading), the scene's draws

# ---- the shrouds (ours): boxes in the carriage's frame, given as [x0,x1],[y0,y1],[z0,z1] in the hand-over
# pose: x across (+ aisle), y along the row from the placed end's face (the placed bay at -y), z from the
# carried bay's axis at its leading end. "state" says when a part is there.
J = [  # the joint shroud: trough T under and beside the tubes; cap C above the module plane on two posts
    # through the slot between the bays' modules; for P1 three roller skirts and a floor flap; the far side folds down to leave.
    ("J floor", (-0.40, 0.65), (0.16, 0.90), (-0.62, -0.60), "always"),
    ("J aisle wall", (0.63, 0.65), (0.16, 0.90), (-0.60, 0.074), "always"),
    ("J end wall -y, aisle half", (0.120, 0.65), (0.16, 0.18), (-0.60, 0.074), "always"),
    ("J end wall -y, below the tubes", (-0.40, 0.65), (0.16, 0.18), (-0.60, -0.46), "always"),
    ("J end wall +y, below the tube", (-0.40, 0.65), (0.88, 0.90), (-0.60, -0.112), "always"),
    ("J end wall +y, aisle half", (0.120, 0.65), (0.88, 0.90), (-0.112, 0.074), "always"),
    ("J far wall", (-0.40, -0.38), (0.16, 0.90), (-0.60, 0.074), "farup"),
    ("J end wall -y, far half", (-0.40, -0.120), (0.16, 0.18), (-0.46, 0.074), "farup"),
    ("J end wall +y, far half", (-0.40, -0.120), (0.88, 0.90), (-0.112, 0.074), "farup"),
        ("J cap (two roller blinds out)", (-0.40, 0.65), (-0.179, 0.771), (0.240, 0.260), "cap"),
    ("J slot plate, far side", (-0.40, -0.38), (0.175, 0.285), (0.074, 0.240), "cap"),
    ("J slot plate, aisle side", (0.63, 0.65), (0.175, 0.285), (0.074, 0.240), "cap"),
    ("J cap post, far side", (-0.20, -0.14), (0.185, 0.265), (-0.60, 0.240), "cap"),
    ("J cap post, aisle side", (0.14, 0.20), (0.185, 0.265), (-0.60, 0.240), "cap"),
    ("J cassette stowed, far side (drive-off)", (-0.38, -0.14), (0.185, 0.265), (-0.30, -0.22), "capstow"),
    ("J cassette stowed, aisle side (drive-off)", (0.14, 0.63), (0.185, 0.265), (-0.30, -0.22), "capstow"),
    ("J skirt -y (P1)", (-0.40, 0.65), (-0.179, -0.169), (0.010, 0.240), "skirt"),
    ("J skirt far side (P1)", (-0.40, -0.39), (-0.179, 0.30), (0.010, 0.240), "skirt"),
    ("J skirt aisle side (P1)", (0.64, 0.65), (-0.179, 0.30), (0.010, 0.240), "skirt"),
    ("J floor tray (P1)", (-0.40, 0.65), (-0.12, 0.16), (-0.62, -0.60), "skirt"),
    ("J tray side, far (P1)", (-0.40, -0.38), (-0.12, 0.16), (-0.60, 0.010), "skirt"),
    ("J tray side, aisle (P1)", (0.63, 0.65), (-0.12, 0.16), (-0.60, 0.010), "skirt"),
    ("J tray's end wall (P1)", (-0.40, 0.65), (-0.12, -0.10), (-0.60, -0.372), "skirt"),
]
SADDLE_B_HO = None  # set per case: saddle B's y in the hand-over frame of the carriage
def far_parts(yb):
    """The far-saddle shroud F round saddle B (y yb once seated, in the hand-over frame); z from the far axis."""
    y0, y1 = yb - 0.25, yb + 0.25
    lo = -0.075  # 50 mm over saddle B's top in the entry with the stop error (the 8's far end sits lowest)
    h = 0.185    # the floor slot under the tube: saddle B C16 plan +-0.125 + 60 mm, brush-sealed
    return [
        ("F aisle wall", (0.38, 0.40), (y0, y1), (lo, 0.080), "fhome"),
        ("F far wall (Gocator 2380 side)", (-0.65, -0.63), (y0, y1), (lo, 0.080), "fhome"),
        ("F floor ledge, far side", (-0.65, -h), (y0, y1), (lo, lo + 0.02), "fhome"),
        ("F floor ledge, aisle side", (h, 0.40), (y0, y1), (lo, lo + 0.02), "fhome"),
        ("F roof rail, far side", (-0.65, -0.61), (y0, y1), (0.080, 0.088), "fhome"),
        ("F roof rail, aisle side", (0.36, 0.40), (y0, y1), (0.080, 0.088), "fhome"),
        ("F boom and slide rail", (0.42, 0.50), (yb - 2.6, yb + 1.10), (-0.10, -0.02), "always"),
    ]

def tf(p, R, t):
    return [R[0][0]*p[0]+R[0][1]*p[1]+R[0][2]*p[2]+t[0], R[1][0]*p[0]+R[1][1]*p[1]+R[1][2]*p[2]+t[1],
            R[2][0]*p[0]+R[2][1]*p[1]+R[2][2]*p[2]+t[2]]
def mat(m9): return [m9[0:3], m9[3:6], m9[6:9]]
def mm(A, B): return [[sum(A[i][k]*B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def tr(A): return [[A[j][i] for j in range(3)] for i in range(3)]
def rz(a): c, s = math.cos(a), math.sin(a); return [[c, -s, 0], [s, c, 0], [0, 0, 1]]
def sub(a, b): return [a[i]-b[i] for i in range(3)]
def dot(a, b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def norm(a): return math.sqrt(dot(a, a))

class Box:  # oriented box: centre c, rotation R (columns the box's axes), half sizes h
    def __init__(s, c, R, h): s.c, s.R, s.h = c, R, h; s.rad = norm(h)
    def proj(s, p):
        d = sub(p, s.c); q = s.c[:]
        for k in range(3):
            ax = [s.R[0][k], s.R[1][k], s.R[2][k]]
            u = max(-s.h[k], min(s.h[k], dot(d, ax)))
            q = [q[i] + u*ax[i] for i in range(3)]
        return q
class Cyl:  # solid cylinder from p0 along unit a for L, radius r
    def __init__(s, p0, a, L, r):
        s.p0, s.a, s.L, s.r = p0, a, L, r; s.c = [p0[i] + a[i]*L/2 for i in range(3)]; s.rad = math.hypot(L/2, r)
    def proj(s, p):
        d = sub(p, s.p0); u = dot(d, s.a); uc = max(0.0, min(s.L, u))
        rad = [d[i] - u*s.a[i] for i in range(3)]; rn = norm(rad)
        f = 1.0 if rn <= s.r else s.r/rn
        return [s.p0[i] + uc*s.a[i] + f*rad[i] for i in range(3)]

def dist(A, B):
    """Least distance between two convex solids by alternating projections (0 when they meet)."""
    if norm(sub(A.c, B.c)) - A.rad - B.rad > 0.30: return 9.9
    p = A.c
    for _ in range(200):
        q = B.proj(p); p2 = A.proj(q)
        if norm(sub(p2, p)) < 1e-7: p = p2; break
        p = p2
    return norm(sub(B.proj(p), p))

def box_from(local_lim, Rw, tw):
    (x0, x1), (y0, y1), (z0, z1) = local_lim
    c = tf([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2], Rw, tw)
    return Box(c, Rw, [(x1-x0)/2, (y1-y0)/2, (z1-z0)/2])

# ---- frames
def read_frames(case):
    rows, hdr, release = [], None, None
    with gzip.open(os.path.join(FRAMES, case + ".txt.gz"), "rt") as f:
        for line in f:
            if line.startswith("# release"): release = float(line.split()[2]); continue
            if hdr is None: hdr = line.split(); continue
            v = line.split(); r = {"t": float(v[0]), "phase": int(v[1])}; i = 3
            for h in hdr[3:]:
                n, k = h.split(":"); k = int(k); r[n] = [float(x) for x in v[i:i+k]]; i += k
            rows.append(r)
    return rows, release
def read_entry():
    with gzip.open(os.path.join(FRAMES, "entry.txt.gz"), "rt") as f:
        lines = f.read().splitlines()
    return [[float(x) for x in l.split()] for l in lines[1:]]

def obstacles(r, case, bay_len):
    """The scene's fixed obstacles and the placed bay from one frame row (world)."""
    out = []
    for s in ("saddle_a", "saddle_b", "pile_c"):
        p = r[s]
        if any(math.isnan(x) for x in p): continue
        top = p[2] - SEAT_OVER_PILE
        name = {"saddle_a": "pile A", "saddle_b": "pile B", "pile_c": "pile C"}[s]
        out.append((name, Box([p[0], p[1], top/2], [[1,0,0],[0,1,0],[0,0,1]], [PILE_HALF, PILE_HALF, top/2])))
        if s != "pile_c":
            sad = "saddle A" if s == "saddle_a" else "saddle B"
            out.append((sad, Box([p[0], p[1], (top + p[2] + SADDLE_TOP)/2], [[1,0,0],[0,1,0],[0,0,1]],
                                 [SADDLE_HALF, SADDLE_HALF, (p[2] + SADDLE_TOP - top)/2])))
    I = [[1,0,0],[0,1,0],[0,0,1]]
    if case == "9drive":
        tg, dc, mc, om = r["target"], r["drive_centre"], r["drive_motor"], r["other_mouth"]
        out.append(("drive's adapter", Cyl(tg, [0,-1,0], TTA_MOUTH - DRIVE_HALF_ALONG, R_TUBE)))
        out.append(("drive's body", Box(dc, I, [DRIVE_HALF_ACROSS, DRIVE_HALF_ALONG, DRIVE_HALF_H])))
        out.append(("drive's motor", Box(mc, I, [(MOTOR_FAR-MOTOR_NEAR)/2, MOTOR_HALF_ALONG, (MOTOR_BELOW+MOTOR_ABOVE)/2])))
        out.append(("other side's tube", Cyl(om, [0,-1,0], bay_len, R_TUBE)))
        out.append(("other side's modules", Box([om[0], om[1]-OTHER_MODS_FROM-bay_len/2, om[2]+(MOD_UNDER+MOD_TOP)/2], I,
                                                [MOD_HALF, bay_len/2, (MOD_TOP-MOD_UNDER)/2])))
    else:
        e = r["end_face"]; Rp = mat(r["placed_plain"][3:]); a = [Rp[0][1], Rp[1][1], Rp[2][1]]  # into the placed tube
        out.append(("placed tube", Cyl(e, a, 2.0, R_TUBE)))
        L = 3.0; mid = PLAIN_MOD_EDGE + L/2
        c = [e[i] + a[i]*mid for i in range(3)]; c[2] += (MOD_UNDER + MOD_TOP)/2
        out.append(("placed modules", Box(c, Rp, [MOD_HALF, L/2, (MOD_TOP-MOD_UNDER)/2])))
    return out

def carried(r, bay_len):
    """The carried bay (its near overhang's links and its far end) from one frame row (world)."""
    out = []
    lead, n3, n2, car = r["lead"], r["near3"][:3], r["near2"][:3], r["car_roll"][:3]
    pts = [lead, n3, n2, [car[0], car[1], n2[2]]]
    for i in range(3):
        a = sub(pts[i+1], pts[i]); L = norm(a); a = [x/L for x in a]
        out.append(("carried tube", Cyl(pts[i], a, L, R_TUBE)))
    R = mat(r["near_neck"][3:]); R = [[-R[0][0], -R[0][1], R[0][2]], [-R[1][0], -R[1][1], R[1][2]], [-R[2][0], -R[2][1], R[2][2]]]
    s0 = NECK_LEN + NECK_MOD_EDGE; L = 2.0
    c = [lead[i] + (s0 + L/2)*[0, 1, 0][i] for i in range(3)]; c[2] = lead[2] + (MOD_UNDER+MOD_TOP)/2 + (n3[2]-lead[2])*(s0+L/2)/0.755
    out.append(("carried modules", Box(c, [[1,0,0],[0,1,0],[0,0,1]], [MOD_HALF, L/2, (MOD_TOP-MOD_UNDER)/2])))
    fp = r["far_point"]; f3 = r["far3"][:3]
    a = sub(fp, f3); L = norm(a); a = [x/L for x in a]
    end_len = 0.5  # far point (over saddle B) to the far plain end (placement_model.h, 0.5 m)
    out.append(("carried tube (far end)", Cyl(f3, a, L + end_len, R_TUBE)))
    mod_end = L + end_len - PLAIN_MOD_EDGE
    c = [f3[i] + a[i]*mod_end/2 for i in range(3)]; c[2] += (MOD_UNDER+MOD_TOP)/2
    out.append(("carried modules (far end)", Box(c, [[1,0,0],[0,1,0],[0,0,1]], [MOD_HALF, mod_end/2, (MOD_TOP-MOD_UNDER)/2])))
    return out

def run_case(case, steps_out):
    rows, release = read_frames(case)
    entry = read_entry()
    r0 = rows[0]
    bay_len = 10.616 if case != "8" else 9.472
    car0 = r0["car_roll"][:3]; R0 = mat(r0["car_roll"][3:])
    zc = r0["lead"][2] - car0[2]       # the carried axis at its lead, from the carriage's origin
    yo = r0["end_face"][1] if case != "9drive" else r0["target"][1]
    travel = r0["rover"][1] - rows[-1]["rover"][1]  # the drive home (P6), m
    yb, zb = r0["saddle_b"][1] + travel, r0["lead"][2] - r0["saddle_b"][2]
    parts = J + far_parts(yb - yo)  # F centred on saddle B once seated
    zf = r0["far_point"][2] - car0[2]  # the carried axis at its far point
    # carriage-local limits of each part
    def local(lim, z_ref):
        (x0, x1), (y0, y1), (z0, z1) = lim
        off = sub([0, yo, 0], car0)
        return ((x0+off[0], x1+off[0]), (y0+off[1], y1+off[1]), (z0+z_ref, z1+z_ref))
    loc = [(n, local((x, y, z), zf if n.startswith("F") else zc), st) for n, x, y, z, st in parts]
    least = {}  # (shroud, step) -> (clearance, limit, part, obstacle, t)
    def check(step, Rw, tw, obs, limit, states, t, carried_obs=()):
        for n, lim, st in loc:
            if st not in states: continue
            b = box_from(lim, Rw, tw)
            for on, o in list(obs) + [(x, y) for x, y in carried_obs]:
                lim_here = C16_STILL if on.startswith("carried") else limit
                d = dist(b, o)
                key = (n[0], step)
                if key not in least or d - lim_here < least[key][0] - least[key][1]:
                    least[key] = (d, lim_here, n, on, t)
    obs0 = obstacles(r0, case, bay_len)
    drive0 = r0["rover"][:3]
    # 1. the entry, planned (entry_path.h), the rover's error at its stop applied all along the path (the
    # scene's draws): nominal and the eight corners of +-0.10 m, +-0.10 m, +-1 deg. The bay rigid on the carriage.
    corners = [(0, 0, 0)] + [(sx*STOP_ERR[0], sy*STOP_ERR[1], sh*STOP_ERR[2]) for sx in (-1, 1) for sy in (-1, 1) for sh in (-1, 1)]
    T_end = entry[-1][0]
    for ex, ey, eh in corners:
        for k, (t, x, y, yaw, rise) in enumerate(entry):
            if k % 3 and t < T_end - 1.2: continue
            # rover pose: the hand-over pose turned by yaw + heading error about the drive's origin, moved
            A = rz(yaw + eh)
            def place(p, lift):
                d = sub(p, drive0); q = tf(d, A, [drive0[0] + x + ex, drive0[1] + y + ey, drive0[2] + lift])
                return q
            tw = place(car0, rise); Rw = mm(A, R0)
            step = "entry (driving)"
            states = {"always", "cap", "farup", "fhome"}
            check(step, Rw, tw, obs0, C16_DRIVE, states, t - T_end)
    # 2. the end of the motion to the hand-over (the settle, P1's snapshot): skirts out, rover still
    check("settle at the hand-over (P1, skirts out)", R0, car0, obs0, C16_STILL,
          {"always", "cap", "farup", "skirt", "fhome"}, 0.0, carried(r0, bay_len))
    # 3. the placement as the scene drives it, hand-over to 2 s after release
    names = {2: "P2-P5 (carriage moves the bay)", 3: "P2-P5 (carriage moves the bay)", 4: "P2-P5 (carriage moves the bay)",
             5: "P2-P5 (carriage moves the bay)", 6: "P6 drive home (driving)", 7: "P7 set-down", 8: "P8",
             9: "release and 2 s after (rover still)"}
    for r in rows[1:]:
        ph = r["phase"]; step = names.get(ph, "P%d" % ph)
        lim = C16_STILL if ph == 9 else C16_DRIVE
        check(step, mat(r["car_roll"][3:]), r["car_roll"][:3], obstacles(r, case, bay_len), lim,
              {"always", "cap", "farup", "fhome"}, r["t"], carried(r, bay_len) if ph < 9 else ())
    # 4. the drive-off (ours: the scene ends 2 s after release): the cap's blinds in and its cassettes down through the slot, F slid
    # +0.85 m past the tube's end and the carriage 0.20 m further down (rover still), then the entry's path backwards.
    rl = rows[-1]; Rl = mat(rl["car_roll"][3:]); cl = rl["car_roll"][:3]; dl = rl["rover"][:3]
    obsl = obstacles(rl, case, bay_len)
    # the placed new bay is an obstacle now: its tube and modules from its lead (neck) to its far end
    lead = rl["lead"]; far = [lead[0], lead[1] + bay_len, lead[2]]
    obsl.append(("new bay's tube", Cyl(lead, [0, 1, 0], bay_len, R_TUBE)))
    s0 = NECK_LEN + NECK_MOD_EDGE; Lm = bay_len - s0 - PLAIN_MOD_EDGE
    obsl.append(("new bay's modules", Box([lead[0], lead[1] + s0 + Lm/2, lead[2] + (MOD_UNDER+MOD_TOP)/2],
                                          [[1,0,0],[0,1,0],[0,0,1]], [MOD_HALF, Lm/2, (MOD_TOP-MOD_UNDER)/2])))
    slid = []
    for n, lim, st in loc:
        if n.startswith("F") and st == "fhome":
            (x0, x1), (y0, y1), (z0, z1) = lim; lim = ((x0, x1), (y0 + 0.85, y1 + 0.85), (z0, z1))
        slid.append((n, lim, st))
    saved = loc[:]
    loc[:] = slid
    for k in range(0, 21):  # lowering 0.20 m, rover still
        tw = [cl[0], cl[1], cl[2] - 0.01*k]
        check("drive-off: cap stowed, F slid 0.85, carriage down 0.20 (still)", Rl, tw, obsl, C16_STILL,
              {"always", "capstow", "farup", "fhome"}, k*0.01)
    for k, (t, x, y, yaw, rise) in enumerate(reversed(entry)):
        if k % 3: continue
        A = rz(yaw)
        def place(p):
            d = sub(p, dl); return tf(d, A, [dl[0] + x, dl[1] + y, dl[2]])
        tw = place([cl[0], cl[1], cl[2] - 0.20]); Rw = mm(A, Rl)
        check("drive-off: the entry's path backwards (driving)", Rw, tw, obsl, C16_DRIVE,
              {"always", "capstow", "farup", "fhome"}, T_end - t)
    loc[:] = saved
    return least

def main():
    if "--scene" in sys.argv:
        root = subprocess.check_output(["git", "rev-parse", "--show-toplevel"], cwd=HERE, text=True).strip()
        os.makedirs(FRAMES, exist_ok=True)
        tmp = "/tmp/shroud441"; os.makedirs(tmp, exist_ok=True)
        b = ["bazel", "run", "--config=opt", "//field_placement:"]
        for case, flags in CASES.items():
            subprocess.run(b[:-1] + [b[-1] + "placement_sweep", "--", "--baseline"] + flags + SCENE_FLAGS +
                           ["--poses", tmp + "/" + case], cwd=root, check=True, stdout=subprocess.DEVNULL)
            out = subprocess.check_output(b[:-1] + [b[-1] + "shroud_frames", "--", tmp + "/" + case], cwd=root, text=True)
            with gzip.open(os.path.join(FRAMES, case + ".txt.gz"), "wt") as f: f.write(out)
        out = subprocess.check_output(b[:-1] + [b[-1] + "shroud_frames", "--", "--entry"], cwd=root, text=True)
        with gzip.open(os.path.join(FRAMES, "entry.txt.gz"), "wt") as f: f.write(out)
    print("R2: least clearance of each shroud's rigid parts at each step (mm; limit by C16: 50 driving or moving the bay,"
          " 15 with the rover and the bay still; to the carried bay 15, carried together)")
    allrows = []
    for case in CASES:
        least = run_case(case, None)
        print("\n case %s" % {"9": "9-module bay onto a placed bay", "8": "8-module bay onto a placed bay",
                              "9drive": "9-module bay onto the drive's adapter"}[case])
        for (sh, step), (d, lim, part, ob, t) in sorted(least.items(), key=lambda kv: (kv[0][0], kv[1][4])):
            if "--steps" in sys.argv or d - lim < 0.030:
                print("  %s  %-58s %7.1f / %2.0f  %-40s to %-24s t %+.2f s" % (sh, step, 1e3*d, 1e3*lim, part, ob, t))
            allrows.append((d - lim, d, lim, case, sh, step, part, ob, t))
        for sh in "JF":
            m = min((x for x in allrows if x[3] == case and x[4] == sh), key=lambda x: x[0])
            print("  least %s: %.1f mm (limit %.0f) %s to %s, %s" % (sh, 1e3*m[1], 1e3*m[2], m[6], m[7], m[5]))
    allrows.sort()
    print("\nR2: the tightest three (margin over C16's limit)")
    for m, d, lim, case, sh, step, part, ob, t in allrows[:3]:
        print("  %.1f mm (limit %.0f, margin %+.1f): %s to %s, %s, case %s" % (1e3*d, 1e3*lim, 1e3*m, part, ob, step, case))
    bad = [x for x in allrows if x[0] < 0]
    print("  C16 %s" % ("kept at every step" if not bad else "BROKEN in %d step(s)" % len(bad)))
    figures()

# ---- R3 and R4 (figures; basis in brackets)
def daylight(e_deg):
    """439's sun.py daylight(): direct normal and diffuse horizontal (klux) at sun elevation e (ours, a clear-sky form)."""
    e = math.radians(e_deg); m = 1.0/(math.sin(e) + 0.50572*(e_deg + 6.07995)**-1.6364)
    return 127.5*math.exp(-0.21*m), 0.8 + 15.5*math.sqrt(math.sin(e))

def figures():
    print("\nR3: time (the settles are the scene's, der: --baseline, 215 kN/m)")
    settle = {"9": 0.780, "8": 0.737}
    t_close = 0.225/0.5  # ours: skirts 0.225 m on roller motors at 0.5 m/s; the P1 tray 0.30 m at ~1 m/s alongside
    adds = []
    for cap in (0.3, 0.6):  # PRO S capture (pub, 0.3-0.6 s); the Zivid's 0.30 s fitted the settle (P1 0 s, 388)
        add = {k: max(0.0, t_close + cap - v) for k, v in settle.items()}
        adds.append(sum(add.values())/2)
        print("  PRO S %.1f s after skirts %.2f s, in the settle 9 %.3f / 8 %.3f s: +%.3f / +%.3f s a bay, mix +%.3f s"
              % (cap, t_close, settle["9"], settle["8"], add["9"], add["8"], adds[-1]))
    print("  J's trough, cap and F stay closed from the entry to release: 0 s (R2). The skirts retract with P2's lowering,"
          " the tray in P3 (1 s, rover still): 0 s. Cap stowed, F slid, carriage down: after release (not in the clock).")
    print("\nR3: light inside (klux) on the reference site's worst hour (outside from sun.py's forms; bound: every gap at")
    print("  its worst outside light; low: half of it; brush 1 %%-5 %% (ours), skin 0 (claim), interior reflectance 0.05 (ours))")
    dn90, dh90 = daylight(90.0); dn10, dh10 = daylight(10.0)
    E_sun = dn90 + 0.5*dh90     # der: the brightest face, sun overhead (direct + half the sky)
    E_low = dn10 + 0.5*dh10     # der: low sun square to a side opening under the modules
    E_shade = 20.1              # der (439): a face in the bays' shade, sun at 90 deg
    E_ground = 0.20*(dn90 + dh90)  # der: the ground lit at the zenith, albedo 0.20 (439, ours), seen from above it
    tau = (0.01, 0.05); rho = 0.05
    cases = (
        ("J, P3-P8 (joint, both profilers' looks)", 4.7, [
            ("brushes in the notches round the tubes: -y 0.24 x 0.534, +y 0.24 x 0.24, less the tubes", 0.162, "brush", E_shade),
            ("brush strips, slot plates to the module edges, 4 x 0.06 x 0.166", 0.040, "brush", E_sun),
            ("slits, trough walls to the carried modules' undersides, 2 x 0.05 x 0.565", 0.057, "open", E_low),
            ("labyrinth under the cap: 86 mm gap, 0.3-0.4 m overlap, perimeter 3.6 m", 0.307, "laby", E_sun)]),
        ("J, P1 at the hand-over (skirts and tray out)", 6.0, [
            ("window under the placed modules over the tray's end wall, 1.05 x 0.306 less the tube", 0.30, "open", E_shade),
            ("skirts' 30 mm gaps over the module tops, 2.0 m", 0.060, "open", E_low),
            ("slits under the carried modules, 2 x 0.05 x 0.40", 0.040, "open", E_low)]),
        ("F, P6-P8 (far saddle)", 1.6, [
            ("brush strip in the floor slot, 0.37 x 0.50 less pile B (sees the ground)", 0.163, "brush", E_ground),
            ("brush curtain at +y round the tube (open far end), 1.05 x 0.155 less the tube", 0.155, "brush", E_sun),
            ("brush curtain at -y round the tube (under the modules), as +y", 0.155, "brush", E_shade),
            ("slits, roof rails to the carried modules' undersides, 2 x 0.044 x 0.50", 0.044, "open", E_low)]))
    out = {}
    for name, area, gaps in cases:
        lo = hi = 0.0
        for g, a, kind, E in gaps:
            if kind == "brush": lo += a*tau[0]*E; hi += a*tau[1]*E
            elif kind == "open": lo += 0.5*a*E; hi += a*E
            else: f = 0.086/(0.086 + 0.35); lo += a*E*f*0.05; hi += a*E*f*0.20
        out[name] = (lo/(area*(1-rho)), hi/(area*(1-rho)))
        print("  %-46s %.1f-%.1f klux (cavity mean; limit 3, ours)" % (name, out[name][0], out[name][1]))
        for g, a, kind, E in gaps:
            print("      %-86s %.3f m2, %s, outside %.1f klux" % (g, a, kind, E))
    print("  (outside, der: sun overhead %.1f klux, low sun 10 deg %.1f klux, bays' shade %.1f klux, ground %.1f klux)" % (E_sun, E_low, E_shade, E_ground))
    print("\nR4: mass, actuators, price (ours unless marked pub)")
    J_items = [("frame, 25 x 25 x 2 aluminium, 12 m", 12*0.51, 300), ("skin, PVC-coated blackout polyester ~650 g/m2, 6 m2", 6*0.65, 300),
               ("brush strips and holders, 5 m", 5*0.45, 250), ("cap: 2 roller-blind cassettes and telescopic rails", 5.0, 800),
               ("2 telescopic cap posts with linear actuators, 0.54 m stroke", 4.0, 1200), ("3 skirt roller blinds with motors", 4.0, 900),
               ("P1 tray, 0.30 m slide and actuator", 4.0, 700), ("boom from the hold_3 cradle, 80 x 80 profile, 2.6 m", 2.6*2.3, 250)]
    F_items = [("frame, 6 m", 6*0.51, 150), ("skin and floor ledges, 1.8 m2", 1.8*0.65, 100), ("brushes, 3.5 m", 3.5*0.45, 180),
               ("boom and 1.0 m slide rail beside the tube from the hold_7 cradle", 3.6*2.3, 300), ("slide carriage and motor", 3.0, 1200)]
    tot = {}
    for n, items in (("J", J_items), ("F", F_items)):
        kg = 1.10*sum(m for _, m, _ in items); usd = sum(p for _, _, p in items); tot[n] = kg
        print("  %s %.1f kg (+10 %% fasteners, cabling), ~US$%.0fk: %s" % (n, kg, usd/1e3, "; ".join("%s %.1f kg" % (a, m) for a, m, _ in items)))
    print("  actuators: J 8 (2 cassettes, 2 posts, 3 skirts, 1 tray; 24 V, ~0 average power), F 1 (slide); all ours")
    base_s, base_kg, gate_s, gate_kg = 11.921, 2445.1, 15.0, 2600.0
    kg = base_kg + tot["J"] + tot["F"] + 0.6
    print("\nR4: the gates with F1 + F2 on the current base")
    print("  seconds a bay over the mix: %.3f -> %.3f-%.3f s (gate %.1f; margin %.3f s at the top)" % (base_s, base_s + adds[0], base_s + adds[1], gate_s, gate_s - base_s - adds[1]))
    print("  rover without its bay: %.1f -> %.1f kg (J %.1f + F %.1f + PRO S over Zivid 0.6 pub; gate %.0f; margin %.1f kg)"
          % (base_kg, kg, tot["J"], tot["F"], gate_kg, gate_kg - kg))
    print("  on program.md's 2,457.5 kg (434's lashing eyes): %.1f kg, margin %.1f kg" % (2457.5 + kg - base_kg, gate_kg - 2457.5 - kg + base_kg))

if __name__ == "__main__":
    main()
