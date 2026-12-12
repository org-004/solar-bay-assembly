#!/usr/bin/env python3
"""Line L's module pallets: how light the presentation can be and what a better placement gives
the module arm (task 382). A paper study from the committed layout and plans; nothing here edits
a layout, a plan or rows.csv.

    python3 -I docs/rover-cell-pallet-presentation/pallets.py            # every table
    python3 -I docs/rover-cell-pallet-presentation/pallets.py --check    # asserts the quoted figures

Run from the repository root. Pure Python 3 (no numpy): reads
rover_cell/layouts/rover_cell_line_l{,_m8}.json, rover_cell/plans/rover_cell_line_l{,_m8}.json
and models/arm.xml (the KR 210 R2700-2's bodies and masses).
"""

import json
import math
import sys
import xml.etree.ElementTree as ET

ARM = "module_arm"
NAMES = ["rover_cell_line_l", "rover_cell_line_l_m8"]
V_DEG_S = [120.0, 115.0, 112.0, 179.0, 172.0, 220.0]  # arm/arm_catalog.h, KR 210 R2700-2
WRIST_TO_FLANGE = 0.215  # models/arm.xml
FLANGE_TO_MODULE = 0.315  # the pair gripper's module centre from the flange (line L README)
FRAME_Y = 0.572  # each frame's centre off the flange axis (tool y)
MODULE = (2.382, 1.134, 0.030)
MODULE_KG = 32.4
GRIPPER_KG = 90.0
DECK_MARGIN = 0.02  # layout/layout_model.cc kPalletDeckMargin
PLATFORM_A = (-3.3585, -0.9205, -3.029, 3.029)  # x0, x1, y0, y1 (ports' frames; lane 1.841 m)
LANE_OUT_X = 1.4  # bays_out zone half width beyond the -Y end
C16 = 0.050
FORKLIFT_DEPTH = 3.0  # clear ground behind a pallet for a forklift (ours)
STOP_FLOOR_S = 21.6  # next station that binds a stop (rail chain + index), from the plan
CHECK = "--check" in sys.argv


def load(path):
    with open(path) as f:
        return json.load(f)


def deg(r):
    return r * 180.0 / math.pi


# ---------------------------------------------------------------- kinematics (models/arm.xml)
def mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def mat_vec(a, v):
    return [sum(a[i][k] * v[k] for k in range(3)) for i in range(3)]


def axis_angle(ax, ang):
    n = math.sqrt(sum(x * x for x in ax))
    x, y, z = (c / n for c in ax)
    c, s, t = math.cos(ang), math.sin(ang), 1 - math.cos(ang)
    return [
        [t * x * x + c, t * x * y - s * z, t * x * z + s * y],
        [t * x * y + s * z, t * y * y + c, t * y * z - s * x],
        [t * x * z - s * y, t * y * z + s * x, t * z * z + c],
    ]


def read_arm(path="models/arm.xml"):
    """The chain base..flange: per body its pos, fixed rotation, joint (local z), CoM and mass."""
    root = ET.parse(path).getroot()
    body = root.find(".//body[@name='arm_base']")
    chain = []
    while body is not None:
        pos = [float(v) for v in body.get("pos", "0 0 0").split()]
        aa = [float(v) for v in body.get("axisangle", "1 0 0 0").split()]
        inert = body.find("inertial")
        com = [float(v) for v in inert.get("pos").split()] if inert is not None else [0, 0, 0]
        mass = float(inert.get("mass")) if inert is not None else 0.0
        chain.append(
            {
                "name": body.get("name"),
                "pos": pos,
                "rot": axis_angle(aa[:3], aa[3]),
                "joint": body.find("joint") is not None,
                "com": com,
                "mass": mass,
            }
        )
        body = body.find("body")
    return chain


def fk(chain, q):
    """World (base frame, z up) frames of each body: list of (origin, R)."""
    p, r, out, k = [0.0, 0.0, 0.0], [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [], 0
    for b in chain:
        p = [p[i] + v for i, v in enumerate(mat_vec(r, b["pos"]))]
        r = mat_mul(r, b["rot"])
        if b["joint"]:
            r = mat_mul(r, axis_angle([0, 0, 1], q[k]))
            k += 1
        out.append((p, r))
    return out


def tool_points(held):
    """Point masses in the flange frame: the gripper's boxes (uniform density) and the modules."""
    boxes = [
        ([0.16, 0.16, 0.2], [0, 0, 0.1]),
        ([0.2, 1.444, 0.04], [0, 0, 0.22]),
        ([1.2, 0.6, 0.04], [0, -FRAME_Y, 0.26]),
        ([1.0, 0.44, 0.018], [0, -FRAME_Y, 0.289]),
        ([1.2, 0.6, 0.04], [0, FRAME_Y, 0.26]),
        ([1.0, 0.44, 0.018], [0, FRAME_Y, 0.289]),
    ]
    vol = sum(s[0] * s[1] * s[2] for s, _ in boxes)
    pts = [(GRIPPER_KG * s[0] * s[1] * s[2] / vol, c) for s, c in boxes]
    for y in held:
        pts.append((MODULE_KG, [0.0, y, FLANGE_TO_MODULE]))
    return pts


def gravity(chain, q, held):
    """Static joint torques (N m) holding pose q with the tool and `held` modules (tool y)."""
    frames = fk(chain, q)
    masses = []
    for b, (p, r) in zip(chain, frames):
        masses.append((b["mass"], [p[i] + v for i, v in enumerate(mat_vec(r, b["com"]))]))
    pf, rf = frames[-1]  # the chain ends at arm_flange: +z out of the flange
    tool = [(m, [pf[i] + v for i, v in enumerate(mat_vec(rf, c))]) for m, c in tool_points(held)]
    out, joint_bodies = [], [i for i, b in enumerate(chain) if b["joint"]]
    for j, bi in enumerate(joint_bodies):
        o, r = frames[bi]
        ax = [r[0][2], r[1][2], r[2][2]]
        tau = 0.0
        for m, c in [x for i, x in enumerate(masses) if i >= bi] + tool:
            d = [c[i] - o[i] for i in range(3)]
            f = [0.0, 0.0, -9.81 * m]
            cr = [d[1] * f[2] - d[2] * f[1], d[2] * f[0] - d[0] * f[2], d[0] * f[1] - d[1] * f[0]]
            tau += sum(cr[i] * ax[i] for i in range(3))
        out.append(tau)
    return out, pf, rf, tool


def flange_pose(chain, q):
    return fk(chain, q)[-1]


def ik_shift(chain, q0, dz):
    """The pose with the flange dz lower, same orientation (damped Gauss-Newton, numeric J)."""
    p0, r0 = flange_pose(chain, q0)
    target = [p0[0], p0[1], p0[2] + dz]
    q = list(q0)
    for _ in range(60):
        p, r = flange_pose(chain, q)
        err = [target[i] - p[i] for i in range(3)]
        # orientation error: 0.5 * sum(r_i x r0_i)
        oe = [0.0, 0.0, 0.0]
        for c in range(3):
            a = [r[i][c] for i in range(3)]
            b = [r0[i][c] for i in range(3)]
            cr = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
            oe = [oe[i] + 0.5 * cr[i] for i in range(3)]
        e = err + oe
        if max(abs(x) for x in e) < 1e-7:
            break
        jac = []
        for k in range(6):
            qq = list(q)
            qq[k] += 1e-6
            pp, rr = flange_pose(chain, qq)
            col = [(pp[i] - p[i]) / 1e-6 for i in range(3)]
            o2 = [0.0, 0.0, 0.0]
            for c in range(3):
                a = [rr[i][c] for i in range(3)]
                b = [r[i][c] for i in range(3)]
                cr = [
                    b[1] * a[2] - b[2] * a[1],
                    b[2] * a[0] - b[0] * a[2],
                    b[0] * a[1] - b[1] * a[0],
                ]
                o2 = [o2[i] + 0.5 * cr[i] / 1e-6 for i in range(3)]
            jac.append(col + o2)
        dq = solve6([[jac[k][i] for k in range(6)] for i in range(6)], e)
        q = [q[k] + dq[k] for k in range(6)]
    return q


def solve6(a, b):
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for c in range(n):
        piv = max(range(c, n), key=lambda i: abs(m[i][c]))
        m[c], m[piv] = m[piv], m[c]
        for i in range(n):
            if i != c:
                f = m[i][c] / m[c][c]
                m[i] = [m[i][k] - f * m[c][k] for k in range(n + 1)]
    return [m[i][n] / m[i][i] for i in range(n)]


# ---------------------------------------------------------------- the committed plans
def module_arm(plan):
    return [a for a in plan["arms"] if a["name"] == ARM][0]["segments"]


def a1_path(seg):
    p = seg.get("path") or []
    return sum(abs(deg(p[i + 1][0] - p[i][0])) for i in range(len(p) - 1))


def a1_net(seg):
    p = seg.get("path") or []
    return abs(deg(p[-1][0] - p[0][0])) if p else 0.0


def move_kind(seg):
    f, t = seg.get("from", ""), seg.get("to", "")
    if f.startswith("module_set") and t == "wait":
        return "back"  # set -> wait over pallet 0, empty
    if f == "wait" and t.startswith("module_take"):
        return "to_take"  # wait -> first take, empty
    if f.startswith("module_take") and t.startswith("module_take"):
        return "swing"  # take 1 -> take 2, one module held off the flange axis
    if f.startswith("module_take") and t.startswith("module_set"):
        return "to_set"  # take -> set, the pair (or one module on a single stop)
    return "other"


def loops(plan):
    """Per module stop of the module arm: its four moves, A1 travel and seconds; the stop's
    length is set to set (the arm binds: idle 0)."""
    segs = module_arm(plan)
    out, cur = [], {"moves": []}
    for s in segs:
        if s["kind"] != "move":
            continue
        k = move_kind(s)
        cur["moves"].append((k, s["t1"] - s["t0"], a1_net(s), a1_path(s), s.get("held", "")))
        if k == "to_set":
            cur["set_t"] = s["t1"]
            out.append(cur)
            cur = {"moves": []}
    for i in range(1, len(out)):
        out[i]["period"] = out[i]["set_t"] - out[i - 1]["set_t"]
    return out


def plan_table(names):
    rows = {}
    for n in names:
        lp = loops(load("rover_cell/plans/%s.json" % n))
        for st in lp[1:]:  # the first set has no loop before it
            pair = any(m[0] == "swing" for m in st["moves"])
            key = "pair stop" if pair else "single stop"
            r = rows.setdefault(key, {"n": 0, "period": 0.0, "by": {}})
            r["n"] += 1
            r["period"] += st.get("period", 0.0)
            for k, t, net, path, _ in st["moves"]:
                b = r["by"].setdefault(k, [0, 0.0, 0.0, 0.0])
                b[0] += 1
                b[1] += t
                b[2] += net
                b[3] += path
    return rows


# ---------------------------------------------------------------- take geometry (A1)
BASE = (-2.3, -1.432)  # module_arm base_pos; base yaw -90: A1 = -90 - bearing (deg)
SET_A1 = -90.0
WRIST_AHEAD = WRIST_TO_FLANGE + FLANGE_TO_MODULE  # wrist centre off the glass, along its normal


def take_points(pallet, j):
    """World x, y of pallet slot j's module centre and its glass normal (toward the cell)."""
    c, yaw, n, pitch = (
        pallet["pos"],
        math.radians(pallet["yaw_deg"]),
        pallet["modules"],
        pallet["pitch"],
    )
    ly = (j - (n - 1) / 2.0) * pitch  # layout_model.cc: slot j at local y
    x = c[0] - math.sin(yaw) * ly
    y = c[1] + math.cos(yaw) * ly
    nx, ny = math.sin(yaw), -math.cos(yaw)  # local -y: the glass faces the cell (+X at yaw 90)
    return x, y, nx, ny


def wrist(pallet, j):
    x, y, nx, ny = take_points(pallet, j)
    return x + WRIST_AHEAD * nx, y + WRIST_AHEAD * ny


def take_a1(pallet, j):
    wx, wy = wrist(pallet, j)
    b = math.degrees(math.atan2(wy - BASE[1], wx - BASE[0]))
    a1 = -90.0 - b
    while a1 > 185.0:
        a1 -= 360.0
    while a1 < -185.0:
        a1 += 360.0
    return a1


def wrist_radius(pallet, j):
    wx, wy = wrist(pallet, j)
    return math.hypot(wx - BASE[0], wy - BASE[1])


def off_radial(pallet, j):
    """Angle between the take's approach (into the glass) and the radial from the arm, deg."""
    wx, wy = wrist(pallet, j)
    _, _, nx, ny = take_points(pallet, j)
    rb = math.atan2(wy - BASE[1], wx - BASE[0])
    ab = math.atan2(-ny, -nx)
    d = math.degrees(ab - rb)
    return (d + 180.0) % 360.0 - 180.0


def plan_take_a1(name):
    """(pallet, slot, A1 of the take's work pose) for every take in the committed plan."""
    lay = load("rover_cell/layouts/%s.json" % name)
    plan = load("rover_cell/plans/%s.json" % name)
    slots = {}
    for pi, p in enumerate(lay["pallets"]):
        idx = []
        for part in p["points"].split(","):
            a, _, b = part.partition("-")
            idx += list(range(int(a), int(b or a) + 1))
        for s, i in enumerate(idx):
            slots[i] = (pi, s)
    out, last_to = [], None
    for s in module_arm(plan):
        if s["kind"] == "move":
            last_to = s.get("to", "")
        if s["kind"] == "work" and last_to and last_to.startswith("module_take"):
            i = int(last_to.split()[1])
            pi, sl = slots[i]
            out.append((pi, sl, deg(s["path"][0][0])))
    return lay, out


# ---------------------------------------------------------------- footprints and clearances
def deck(pallet):
    """Corners of the pallet's deck (the model's box: module length and stack, 20 mm margin)."""
    c, yaw = pallet["pos"], math.radians(pallet["yaw_deg"])
    hx = MODULE[0] / 2 + DECK_MARGIN
    hy = pallet["modules"] * pallet["pitch"] / 2 + DECK_MARGIN
    pts = []
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        lx, ly = sx * hx, sy * hy
        pts.append(
            (
                c[0] + math.cos(yaw) * lx - math.sin(yaw) * ly,
                c[1] + math.sin(yaw) * lx + math.cos(yaw) * ly,
            )
        )
    return pts


def behind(pallet, depth=FORKLIFT_DEPTH):
    """The forklift's ground behind the stack (away from the glass), deck-wide, `depth` deep."""
    c, yaw = pallet["pos"], math.radians(pallet["yaw_deg"])
    hx = MODULE[0] / 2 + DECK_MARGIN
    hy = pallet["modules"] * pallet["pitch"] / 2 + DECK_MARGIN
    pts = []
    for lx, ly in ((hx, hy), (-hx, hy), (-hx, hy + depth), (hx, hy + depth)):
        pts.append(
            (
                c[0] + math.cos(yaw) * lx - math.sin(yaw) * ly,
                c[1] + math.sin(yaw) * lx + math.cos(yaw) * ly,
            )
        )
    return pts


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def seg_dist(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / (ax * ax + ay * ay)))
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)


def inside(p, poly):
    s = 0
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        cr = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        s += 1 if cr > 0 else -1
    return abs(s) == len(poly)


def gap(p1, p2):
    """Least distance between two convex polygons; negative-ish 0 when they overlap."""
    if any(inside(p, p2) for p in p1) or any(inside(p, p1) for p in p2):
        return -1.0
    d = min(seg_dist(p, p2[i], p2[(i + 1) % 4]) for p in p1 for i in range(4))
    return min(d, min(seg_dist(p, p1[i], p1[(i + 1) % 4]) for p in p2 for i in range(4)))


KEEP_OUT = {
    "platform a": rect(PLATFORM_A[0], PLATFORM_A[1], PLATFORM_A[2], PLATFORM_A[3]),
    "platform b": rect(-PLATFORM_A[1], -PLATFORM_A[0], PLATFORM_A[2], PLATFORM_A[3]),
    "bays_out lane": rect(-LANE_OUT_X, LANE_OUT_X, -19.1, PLATFORM_A[2]),
    "tubes_in lane": rect(-0.45, 0.45, PLATFORM_A[3], 19.1),
}


# ---------------------------------------------------------------- placements
def turned(pallet, phi_deg, push=0.0):
    """The pallet turned phi about the arm's A1 axis (CCW from above), pushed `push` m outward:
    each take's pose relative to the arm is unchanged except A1 (A1 - phi)."""
    p = dict(pallet)
    dx, dy = pallet["pos"][0] - BASE[0], pallet["pos"][1] - BASE[1]
    r = math.hypot(dx, dy) + push
    b = math.atan2(dy, dx) + math.radians(phi_deg)
    p["pos"] = [BASE[0] + r * math.cos(b), BASE[1] + r * math.sin(b), pallet["pos"][2]]
    p["yaw_deg"] = pallet["yaw_deg"] + phi_deg
    return p


def loop_a1(p0, p1, j):
    a0, a1 = take_a1(p0, j), take_a1(p1, j)
    return (
        abs(a0 - SET_A1) + abs(a1 - a0) + abs(SET_A1 - a1),
        (a0 - SET_A1),
        abs(a1 - a0),
        abs(SET_A1 - a1),
    )


def margins(p0, p1):
    """Least gaps (m): decks to keep-outs, deck to deck, forklift ground to keep-outs/decks."""
    d0, d1 = deck(p0), deck(p1)
    m = {
        "deck-keepout": min(gap(d, k) for d in (d0, d1) for k in KEEP_OUT.values()),
        "deck-deck": gap(d0, d1),
        "forklift-keepout": min(
            gap(b, k) for b in (behind(p0), behind(p1)) for k in KEEP_OUT.values()
        ),
        "forklift-deck": min(gap(behind(p0), d1), gap(behind(p1), d0)),
    }
    return m


def feasible(m):
    return (
        m["deck-keepout"] >= C16
        and m["deck-deck"] >= C16
        and m["forklift-keepout"] >= 0.0
        and m["forklift-deck"] >= 0.0
    )


def mean_loop(p0, p1, js=range(36)):
    v = [loop_a1(p0, p1, j) for j in js]
    return [sum(x[i] for x in v) / len(v) for i in range(4)]


def search(pallets, push_max=0.0):
    best = []
    for push in [x * 0.05 for x in range(int(push_max / 0.05) + 1)]:
        for f0 in range(0, 121, 1):
            for f1 in range(-30, 91, 1):
                p0, p1 = turned(pallets[0], f0, push), turned(pallets[1], f1, push)
                a = [take_a1(p, j) for p in (p0, p1) for j in (0, 35)]
                if max(a) > 180.0 or min(a) < -180.0:
                    continue
                m = margins(p0, p1)
                if not feasible(m):
                    continue
                best.append((mean_loop(p0, p1)[0], f0, f1, push, m))
    best.sort(key=lambda x: x[0])
    return best


R_RANGE = (1.35, 2.20)  # wrist radius of the takes (L's: 1.404-2.164 m), ours
OFF_MAX = 62.0  # approach off the radial (L's: 35-61.5 deg), ours


def single_ok(p):
    d, b = deck(p), behind(p)
    if min(gap(d, k) for k in KEEP_OUT.values()) < C16:
        return False
    if min(gap(b, k) for k in KEEP_OUT.values()) < 0.0:
        return False
    for j in (0, 35):
        r = wrist_radius(p, j)
        if not R_RANGE[0] <= r <= R_RANGE[1] or abs(off_radial(p, j)) > OFF_MAX:
            return False
        if abs(take_a1(p, j)) > 180.0:
            return False
    return True


def free_search(template, step=0.05, yaws=range(90, 181, 5)):
    """Every single-pallet placement that passes single_ok, with its mean take A1."""
    out = []
    nx = int(round(5.0 / step))
    for ix in range(nx + 1):
        for iy in range(int(round(7.0 / step)) + 1):
            for yaw in yaws:
                p = dict(template)
                p["pos"] = [-6.0 + ix * step, -6.0 + iy * step, 0.0]
                p["yaw_deg"] = float(yaw)
                if single_ok(p):
                    out.append((sum(take_a1(p, j) for j in range(36)) / 36.0, p))
    out.sort(key=lambda x: x[0])
    return out


def pair_search(singles, keep=4000):
    best = None
    cand = singles[:keep]
    for i, (a0, p0) in enumerate(cand):
        for a1, p1 in cand:
            if max(a0, a1) * 2 + 180 >= (best[0] if best else 1e9):
                break
            m = margins(p0, p1)
            if feasible(m):
                v = mean_loop(p0, p1)[0]
                if best is None or v < best[0]:
                    best = (v, p0, p1, m)
    return best


# The recommended placement (found by free_search + pair_search at 0.05 m / 5 deg, R_RANGE
# 1.20-2.45 m; pallet 0 is taken first, so it is the farther one in A1).
RECOMMENDED = [
    {
        "pos": [-4.55, -2.05, 0.0],
        "yaw_deg": 90.0,
    },  # pallet 0: -X side, centred 0.62 m toward -Y of the arm
    {
        "pos": [-2.70, -3.85, 0.0],
        "yaw_deg": 180.0,
    },  # pallet 1: beyond platform a's -Y end, glass toward +Y
]


def placed(pallets, spec=RECOMMENDED):
    out = []
    for p, s in zip(pallets, spec):
        q = dict(p)
        q["pos"], q["yaw_deg"] = list(s["pos"]), s["yaw_deg"]
        out.append(q)
    return out


BED_RETREAT = [0.5, 0.0, math.sqrt(3.0) / 2.0]  # the take's retreat 60 deg up (L: 45) on the bed


PROBE_WAIT = [62, -65, 155, -31, -67, 283]  # module_arm's wait over the new pallet 0 (L: A1 150)


def probe_layout(name, base_height=None, spec=RECOMMENDED, retreat=None):
    """L's layout with the pallets (and their ports) placed per `spec`: for a planner probe in a
    scratch LAYOUT_DIR only (never rover_cell/layouts)."""
    lay = load("rover_cell/layouts/%s.json" % name)
    lay["pallets"] = placed(lay["pallets"], spec)
    for i, p in enumerate(lay["pallets"]):
        if base_height is not None:
            p["base_height"] = base_height
        port = [x for x in lay["ports"] if x["name"] == "modules_%d" % i][0]
        cx, cy = p["pos"][0], p["pos"][1]
        xs = [c[0] for c in deck(p)]
        ys = [c[1] for c in deck(p)]
        if abs(p["yaw_deg"] - 90.0) < 1e-9:  # beside the -X side: the deck and 0.31 m behind
            x0, x1 = min(xs) - 0.31, max(xs) + 0.02
            port["frame_pos"] = [PLATFORM_A[0], cy, 0.37]
            port["frame_yaw_deg"] = 180.0
            port["zone"] = {"size": [x1 - x0, 2.45, 2.4], "pos": [(x0 + x1) / 2, cy, 1.2]}
        else:  # beyond the -Y end: the deck and 0.31 m behind
            y0, y1 = min(ys) - 0.31, max(ys) + 0.02
            port["frame_pos"] = [cx, PLATFORM_A[2], 0.37]
            port["frame_yaw_deg"] = -90.0
            port["zone"] = {"size": [2.45, y1 - y0, 2.4], "pos": [cx, (y0 + y1) / 2, 1.2]}
    [a for a in lay["arms"] if a["name"] == ARM][0]["wait_joints_deg"] = list(PROBE_WAIT)
    if retreat is not None:
        [a for a in lay["approaches"] if a["kind"] == "module_take"][0]["retreat_dir"] = retreat
    lay["name"] = name.replace("rover_cell_line_l", "probe_382" + ("_bed" if base_height else ""))
    return lay


def write_probes(out_dir):
    """The planner probes: the recommended placement on L's stands, and on the bed."""
    for n in NAMES:
        for lay in (probe_layout(n), probe_layout(n, BED_DECK_M, retreat=BED_RETREAT)):
            with open("%s/%s.json" % (out_dir, lay["name"]), "w") as f:
                json.dump(lay, f, indent=1)
            print("wrote %s/%s.json" % (out_dir, lay["name"]))


BED_DECK_M = 0.14  # a maker's module pallet's own deck height on the ground (ours: 120-150 mm)


def last_slots(lay, shift_slots=35):
    """The probe layout with each pallet moved back `shift_slots` pitches (away from the cell):
    its first takes then stand where the full pallet's last ones do (reach of the last module)."""
    for p in lay["pallets"]:
        yaw = math.radians(p["yaw_deg"])
        d = shift_slots * p["pitch"]
        p["pos"] = [p["pos"][0] - math.sin(yaw) * d, p["pos"][1] + math.cos(yaw) * d, p["pos"][2]]
    lay["name"] += "_last"
    return lay


# ---------------------------------------------------------------- seconds
MODULES_MIX = 51  # three bays of 9 and three of 8
STOPS = {"rover_cell_line_l": (4, 1), "rover_cell_line_l_m8": (3, 2)}  # (pair, single) stops a bay


def new_thetas(p0, p1, js=range(36)):
    """Mean A1 (deg) of each move kind of a stop for a placement, over the pallet's 36 slots."""
    back, swing, to_set = 0.0, 0.0, 0.0
    for j in js:
        a0, a1 = take_a1(p0, j), take_a1(p1, j)
        back += abs(a0 - SET_A1)
        swing += abs(a1 - a0)
        to_set += abs(SET_A1 - a1)
    n = float(len(js))
    return {"back": back / n, "swing": swing / n, "to_set": to_set / n, "single": 2.0 * back / n}


def stop_savings(table, th_now, th_new):
    """Seconds a stop saved: upper bound (time linear in A1: a rest-to-rest move's time is concave
    in its length, so no move saves more) and a low estimate (time as sqrt of A1: all
    acceleration); capped by the next station that binds the stop."""
    out = {}
    for key, kinds in (
        ("pair stop", ("back", "swing", "to_set")),
        ("single stop", ("back", "to_set")),
    ):
        by, period = table[key]["by"], table[key]["period"] / table[key]["n"]
        up = lo = 0.0
        for k in kinds:
            t = by[k][1] / by[k][0]
            if key == "single stop":
                now, new = th_now["single"] / 2.0, th_new["single"] / 2.0
            else:
                now, new = th_now[k], th_new[k]
            up += t * (1.0 - new / now)
            lo += t * (1.0 - math.sqrt(new / now))
        cap = period - STOP_FLOOR_S
        out[key] = (min(up, cap), min(lo, cap), period)
    return out


def per_module(sav, which):
    tot = 0.0
    for n in NAMES:
        pair, single = STOPS[n]
        tot += 3 * (pair * sav["pair stop"][which] + single * sav["single stop"][which])
    return tot / MODULES_MIX


# ---------------------------------------------------------------- the pallet on the bed: torque
PEAK_NM = [7290.0, 8910.0, 6843.01, 2173.09, 1398.30, 781.55]  # models/arm.xml forcerange


def bed_statics(base_height=BED_DECK_M):
    """Static joint torques (share of the model's peak) at L's two take poses (step 20: frame 1
    takes, nothing held; step 41: frame 2 takes with frame 1's module held 0.572 m off the axis)
    on L's stands (0.752 m) and with the same poses lowered to a pallet on the bed."""
    chain = read_arm()
    plan = load("rover_cell/plans/rover_cell_line_l.json")
    out = []
    for s in module_arm(plan):
        if s["kind"] == "work" and s["step"] in (20, 41):
            q = s["path"][0][:6]
            held = [] if s["step"] == 20 else [-FRAME_Y]
            held_after = [-FRAME_Y] if s["step"] == 20 else [-FRAME_Y, FRAME_Y + 0.04]
            qb = ik_shift(chain, q, base_height - 0.752)
            pf, _ = flange_pose(chain, qb)
            p0, _ = flange_pose(chain, q)
            for tag, qq in (("stand 0.752 m", q), ("bed %.2f m" % base_height, qb)):
                for h in (held, held_after):
                    t, _, _, _ = gravity(chain, qq, h)
                    out.append(
                        (
                            s["step"],
                            tag,
                            len(h),
                            [abs(x) / pk for x, pk in zip(t, PEAK_NM)],
                            [deg(v) for v in qq],
                        )
                    )
            out.append((s["step"], "lowered by", round(p0[2] - pf[2], 3), None, None))
    return out


# ---------------------------------------------------------------- planner probes (task 382)
# cycle_s = (end of bay 2's bay_out - start of bay 0's tube_in) / 3 of a three-bay plan; one bay
# where "1 bay". Plans made with layout/layout_check.cc patched (probe.patch: a world-frame
# module_take leg turned with its pallet's yaw) from write_probes(); not committed. Inverse
# dynamics of placed 9's bay 0 (torque_steps): module_arm worst 0.870 (j2, step 20; gate 0.88),
# step 41 worst 0.869, its j3 0.854.
PROBES = {
    # name: (layout, seed, bays, cycle_s or one_bay_s, least clearance m)
    "L 9, committed": ("rover_cell_line_l", 1, 3, 153.35, 0.0531),
    "L 8, committed": ("rover_cell_line_l_m8", 1, 3, 150.38, 0.0529),
    "placed 9": ("probe_382", 1, 3, 151.87, 0.0530),
    "placed 8": ("probe_382_m8", 1, 3, 145.31, 0.0530),
    "L 9, seed 2": ("rover_cell_line_l", 2, 3, 157.80, 0.0531),
    "L 8, seed 2": ("rover_cell_line_l_m8", 2, 3, 149.96, 0.0526),
    "placed 9, seed 2": ("probe_382", 2, 3, 152.54, 0.0531),
    "placed 8, seed 2": ("probe_382_m8", 2, 3, 145.47, 0.0530),
    "placed 9 on the bed": ("probe_382_bed", 1, 3, 160.35, 0.0531),
    "placed 8 on the bed": ("probe_382_bed_m8", 1, 3, 151.95, 0.0531),
    "L 9, one bay": ("rover_cell_line_l", 1, 1, 163.54, 0.0531),
    "placed 9, one bay": ("probe_382", 1, 1, 164.82, 0.0531),
    "L 9 on the bed (0.10 m out, retreat 60), one bay": ("l_bed_r60_out10", 1, 1, 167.35, 0.0531),
    "placed 9 on the bed, one bay": ("probe_382_bed", 1, 1, 171.02, 0.0531),
}


# check_layout on the probe layouts (all with probe.patch): failing rows, or "0 failing".
CHECKS = [
    ("recommended, stands (all 36 slots of both pallets reached)", "0 failing of 727"),
    (
        "recommended, pallets moved 35 slots back (reach beyond the last module)",
        "slots up to 47 (pallet 0) and 42 (pallet 1) reached",
    ),
    (
        "L's placement on the bed, retreat 45",
        "approach 0.0370 m, retreat -0.0391 m to platform a's side rail (0.050)",
    ),
    (
        "L's placement on the bed, retreat 60",
        "approach 0.0370 m, retreat 0.0162 m to the side rail",
    ),
    ("L's placement on the bed, 0.10 m out, retreat 60", "0 failing"),
    ("recommended on the bed, retreat 45", "pallet 1 retreat 0.0361 m to platform a's end sill"),
    ("recommended on the bed, pallet 1 20 mm out", "pallet 1 slot 35 not reached, 0.010 m short"),
    (
        "recommended on the bed, retreat 60",
        "0 failing (slot 35 of pallet 1 the last reached when moved back)",
    ),
]
# Mean seconds of each move of a pair stop: L committed against placed (seed 1, both types).
PROBE_MOVES = {
    "back": (4.74, 4.49, 240, 152),
    "swing": (5.40, 4.21, 125, 45),
    "to_set": (4.09, 4.63, 113, 108),
    "pair stop period": (29.19, 28.63, None, None),
}


# The second take's work pose (frame 2 at the glass, frame 1 holding) from each plan, deg.
TAKE2_POSES = [
    ("L (committed, step 41)", [28.5, -69.4, 128.7, -65.0, -75.9, 117.6]),
    ("placed (probe_382, step 41)", [16.4, -70.7, 130.7, -161.3, 61.3, 260.8]),
]


def mix(c9, c8):
    return (c9 + c8) * 3.0 / MODULES_MIX


# ---------------------------------------------------------------- R1: presenting a pallet
LB = 0.45359237
PALLET_FULL_KG = 1300.0  # rows.csv's "~1.3 t": 36 x 32.4 kg = 1,166.4 published + packaging (ours)


def steel_table():
    """A fabricated steel dock for one pallet (derived): 2.45 x 1.15 m top at 0.75 m, S355 RHS;
    section areas from the tube's outline less its bore (7,850 kg/m^3)."""

    def rhs(b, h, t):
        return (b * h - (b - 2 * t) * (h - 2 * t)) * 1e-6 * 7850.0  # kg/m

    parts = [
        ("long beams RHS 100x50x3", 2, 2.45, rhs(100, 50, 3)),
        ("cross beams SHS 50x50x3", 3, 1.15, rhs(50, 50, 3)),
        ("legs SHS 60x60x3", 6, 0.72, rhs(60, 60, 3)),
        ("braces SHS 40x40x3", 4, 1.0, rhs(40, 40, 3)),
    ]
    kg = sum(n * length * m for _, n, length, m in parts) + 6 * 0.8  # six 150x150x5 feet
    # Each long beam spans 1.2 m between legs under half the pallet, uniform: M = w L^2 / 8.
    w = PALLET_FULL_KG * 9.81 / 2.0 / 2.45
    m = w * 1.2**2 / 8.0
    i = (50 * 100**3 - 44 * 94**3) / 12.0  # mm^4
    sigma = m * 1e3 * 50.0 / i  # MPa
    return kg, sigma, parts


R1 = [
    # option, parts, qty a pallet, kg each, basis, source
    (
        "L today: Uline H-2508 steel pallet stand",
        2,
        250 * LB,
        "published",
        "250 lb, 5,000 lb capacity, deck 42 x 40 in, 20/30/35 in",
        "https://www.uline.com/Product/Detail/H-2508/Stackers-and-Positioners/Pallet-Stand-5000-lb-Capacity",
    ),
    (
        "(a) Little Giant SPS-4048-AH-LR stationary pallet stand",
        2,
        123 * LB,
        "published",
        "123 lb, 4,000 lb capacity, deck 40 x 48 in, 27.5-43.5 in adjustable",
        "https://spill911.com/products/little-giant-sps-4048-ah-lr",
    ),
    (
        "(a) Uline H-10612 mobile pallet stand",
        2,
        211 * LB,
        "published",
        "211 lb, 3,600 lb capacity, 24-34 in",
        "https://www.uline.com/Product/Detail/H-10612/Stackers-and-Positioners/Mobile-Pallet-Stand-3600-lb-Capacity",
    ),
    ("(a) fabricated steel dock, one a pallet", 1, None, "derived", "steel_table()", ""),
    ("(b) the pallet on the levelled bed", 0, 0.0, "ours", "no part", ""),
    (
        "(c) a site forklift holds the pallet at take height",
        0,
        0.0,
        "ours",
        "no part carried; a forklift kept at the cell ~36 x 17.9 s = 10.7 min a pallet",
        "",
    ),
    (
        "(c) empty module pallets as dunnage under the full one",
        0,
        0.0,
        "ours",
        "site material, not carried; height in 0.14 m steps, level unsensed",
        "",
    ),
]


def r1_rows():
    out = []
    for name, qty, each, basis, what, url in R1:
        if each is None:
            each = steel_table()[0]
        per = qty * each
        out.append((name, qty, each, per, 2 * per, 453.6 - 2 * per, basis, what, url))
    return out


# ---------------------------------------------------------------- R4: lighter arms (catalogue)
R4 = [
    # arm, mass kg, payload kg, A6 inertia kg m2, reach mm, source
    (
        "KUKA KR 210 R2700-2 (L)",
        1077,
        210,
        105.0,
        2701,
        "arm_catalog.h; inertia: KR QUANTEC prime spec (L README)",
    ),
    (
        "Yaskawa GP180",
        1020,
        180,
        46.3,
        2702,
        "https://a.storyblok.com/f/298593/x/8fe862fd5a/ds_gp180.pdf ; https://www.yaskawaindia.in/products-details.php?slug=gp180",
    ),
]
LOAD_INERTIA = 95.1  # kg m^2 about the flange axis, the pair (L README R3)


# ---------------------------------------------------------------- report
def main():
    figs = {}
    lay = load("rover_cell/layouts/rover_cell_line_l.json")
    now = lay["pallets"]
    rec = placed(now)

    print("== The module arm's loop in L's committed plans (three bays of 9 and of 8)")
    tab = plan_table(NAMES)
    for key, r in tab.items():
        print(
            "%-11s %2d stops, period %.2f s:" % (key, r["n"], r["period"] / r["n"]),
            ", ".join(
                "%s %.2f s / A1 %.0f deg net (%.0f path)"
                % (k, b[1] / b[0], b[2] / b[0], b[3] / b[0])
                for k, b in r["by"].items()
            ),
        )
    pair = tab["pair stop"]["by"]
    swing_s = sum(pair[k][1] / pair[k][0] for k in ("back", "swing", "to_set"))
    figs["swing_s"] = swing_s
    print(
        "swinging between pallets and bay a pair stop: %.2f s of %.2f"
        % (swing_s, tab["pair stop"]["period"] / tab["pair stop"]["n"])
    )

    err = 0.0
    for n in NAMES:
        l2, takes = plan_take_a1(n)
        err = max([err] + [abs(a - take_a1(l2["pallets"][p], s)) for p, s, a in takes])
    figs["a1_err"] = err
    print(
        "take A1 model (wrist centre %.3f m off the glass) against all %d planned takes: max error %.3f deg"
        % (WRIST_AHEAD, 51, err)
    )

    print("\n== Placement: L against the recommended (pallet 0 = first take, frame 1)")
    for tag, ps in (("L", now), ("recommended", rec)):
        for i, p in enumerate(ps):
            print(
                "%-11s pallet %d at (%.2f, %.2f) yaw %.0f: take A1 %.1f..%.1f, wrist radius %.3f..%.3f m, "
                "off radial %.0f..%.0f deg"
                % (
                    tag,
                    i,
                    p["pos"][0],
                    p["pos"][1],
                    p["yaw_deg"],
                    take_a1(p, 0),
                    take_a1(p, 35),
                    wrist_radius(p, 0),
                    wrist_radius(p, 35),
                    off_radial(p, 0),
                    off_radial(p, 35),
                )
            )
        m = margins(*ps)
        print(
            "%-11s gaps: deck to platforms/lanes %.3f m, deck to deck %.3f, forklift ground to platforms/lanes %.3f, "
            "to the other deck %.3f"
            % (tag, m["deck-keepout"], m["deck-deck"], m["forklift-keepout"], m["forklift-deck"])
        )
        figs[tag + " margins"] = m
    for label, js in (
        ("plan window, slots 0-13", range(14)),
        ("pallet life, slots 0-35", range(36)),
    ):
        tn, tw = new_thetas(*now, js=js), new_thetas(*rec, js=js)
        sav = stop_savings(tab, tn, tw)
        a_now = tn["back"] + tn["swing"] + tn["to_set"]
        a_new = tw["back"] + tw["swing"] + tw["to_set"]
        figs["a1 " + label] = (a_now, a_new)
        figs["paper " + label] = (per_module(sav, 0), per_module(sav, 1))
        print(
            "%s: A1 a pair stop %.0f -> %.0f deg (back %.0f->%.0f, swing %.0f->%.0f, to set %.0f->%.0f); "
            "paper seconds a module: upper bound %.2f (time linear in A1), %.2f if time ~ sqrt(A1)"
            % (
                label,
                a_now,
                a_new,
                tn["back"],
                tw["back"],
                tn["swing"],
                tw["swing"],
                tn["to_set"],
                tw["to_set"],
                per_module(sav, 0),
                per_module(sav, 1),
            )
        )
    print(
        "cap: a stop cannot drop below %.1f s (the rail chain and the index), %.1f s under L's pair stop"
        % (STOP_FLOOR_S, tab["pair stop"]["period"] / tab["pair stop"]["n"] - STOP_FLOOR_S)
    )

    print(
        "\n== Planner probes (plan_layout, scratch LAYOUT_DIR; s = cycle_s, or one_bay_s for one bay)"
    )
    for k, (n, seed, bays, c, lc) in PROBES.items():
        print(
            "%-52s %-22s seed %d, %d bay(s): %s s, least clearance %s m"
            % (k, n, seed, bays, "%.2f" % c if c else "-", "%.4f" % lc if lc else "-")
        )
    g = lambda k: PROBES[k][3]
    figs["mix L"] = mix(g("L 9, committed"), g("L 8, committed"))
    figs["mix placed"] = mix(g("placed 9"), g("placed 8"))
    print(
        "mix, seed 1: L %.3f s a module, placed %.3f (%+.3f)"
        % (figs["mix L"], figs["mix placed"], figs["mix placed"] - figs["mix L"])
    )
    if g("L 9, seed 2") and g("placed 9, seed 2"):
        figs["mix L s2"] = mix(g("L 9, seed 2"), g("L 8, seed 2"))
        figs["mix placed s2"] = mix(g("placed 9, seed 2"), g("placed 8, seed 2"))
        print(
            "mix, seed 2: L %.3f s a module, placed %.3f (%+.3f)"
            % (figs["mix L s2"], figs["mix placed s2"], figs["mix placed s2"] - figs["mix L s2"])
        )
    figs["mix bed"] = mix(g("placed 9 on the bed"), g("placed 8 on the bed"))
    print(
        "mix, seed 1: placed on the bed %.3f s a module (%+.3f against L, %+.3f against placed on stands)"
        % (figs["mix bed"], figs["mix bed"] - figs["mix L"], figs["mix bed"] - figs["mix placed"])
    )
    for k, base in (
        ("L 9 on the bed (0.10 m out, retreat 60), one bay", "L 9, one bay"),
        ("placed 9 on the bed, one bay", "placed 9, one bay"),
    ):
        d = g(k) - g(base)
        figs[k] = d
        print(
            "%s: %+.2f s a bay of 9 against %s (%+.2f s a module if every bay moves alike)"
            % (k, d, base, d / 9.0)
        )

    print(
        "\n== R1: presenting one pallet of 36 (full pallet %.0f kg: 36 x 32.4 = 1,166.4 published + packaging, ours)"
        % PALLET_FULL_KG
    )
    for name, qty, each, per, both, saved, basis, what, url in r1_rows():
        print(
            "%-56s %d x %6.1f kg = %6.1f a pallet, %6.1f both, saves %6.1f of 453.6 | %s | %s %s"
            % (name, qty, each, per, both, saved, basis, what, url)
        )
        figs["r1 " + name] = both
    kg, sigma, parts = steel_table()
    print(
        "fabricated dock (derived): %s; %.1f kg with feet; long beam stress %.0f MPa under the full pallet (S355)"
        % ("; ".join("%d x %.2f m %s %.2f kg/m" % (n, l, p, m) for p, n, l, m in parts), kg, sigma)
    )
    print(
        "stand loads: %.0f kg a Little Giant (two a pallet) against %.0f kg rated (%.0f %%)"
        % (PALLET_FULL_KG / 2, 4000 * LB, 100 * PALLET_FULL_KG / 2 / (4000 * LB))
    )

    print("\n== R1(b): static torques at L's take poses, share of each joint's model peak (j1..j6)")
    for step, tag, n, share, q in bed_statics():
        if share is None:
            print("step %d: the take lowered %.3f m" % (step, n))
            continue
        print(
            "step %d %-14s holding %d: %s  q %s"
            % (step, tag, n, " ".join("%.3f" % x for x in share), [round(v) for v in q])
        )
        figs["statics %d %s %d" % (step, tag, n)] = share

    print(
        "pair stop moves, L -> placed (seed 1): "
        + ", ".join(
            "%s %.2f -> %.2f s (%+.2f)%s"
            % (k, v[0], v[1], v[1] - v[0], " A1 %d -> %d" % (v[2], v[3]) if v[2] else "")
            for k, v in PROBE_MOVES.items()
        )
    )
    print("checker screens:")
    for k, v in CHECKS:
        print("  %-75s %s" % (k, v))
    chain = read_arm()
    print(
        "step-41 take (frame 2 takes, frame 1's module held 0.572 m off the axis), static share j1..j6:"
    )
    for tag, q in TAKE2_POSES:
        sh = [
            abs(x) / p
            for x, p in zip(gravity(chain, [math.radians(v) for v in q], [-FRAME_Y])[0], PEAK_NM)
        ]
        print("  %-40s %s  q %s" % (tag, " ".join("%.3f" % x for x in sh), q))
        figs["take2 " + tag] = sh
    print(
        "\n== R4: arms lighter than the KR 210 R2700-2 for the pair (154.8 kg, %.1f kg m^2)"
        % LOAD_INERTIA
    )
    for arm, kg, pay, inertia, reach, src in R4:
        ok = pay >= 154.8 and inertia >= LOAD_INERTIA and reach >= 2700
        print(
            "%-26s %5d kg, %3d kg, A6 inertia %5.1f kg m^2, reach %d mm: %s | %s"
            % (arm, kg, pay, inertia, reach, "carries the pair" if ok else "fails (inertia)", src)
        )
    return figs


if __name__ == "__main__":
    figs = main()
    if CHECK:
        assert figs["a1_err"] < 0.01, figs["a1_err"]
        assert abs(figs["mix L"] - 17.866) < 0.002, figs["mix L"]
        assert abs(figs["r1 (a) Little Giant SPS-4048-AH-LR stationary pallet stand"] - 223.2) < 0.1
        assert figs["recommended margins"]["deck-keepout"] >= C16
        assert abs(figs["mix placed"] - figs["mix L"] + 0.385) < 0.002
        assert abs(figs["mix placed s2"] - figs["mix L s2"] + 0.572) < 0.002
        print("\ncheck: ok")
