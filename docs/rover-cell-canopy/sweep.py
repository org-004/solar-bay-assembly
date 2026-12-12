"""Swept volumes of line K's arms from its committed plan (task 423).

Forward kinematics of each arm's model (models/*.xml, the vendor's URDF frames as the repository
converted them) over every planned joint path of rover_cell/plans/rover_cell_line_k.json, three
bays. A paper check, not physics: the links are capsules between successive joint frames with a
radius that is ours (below), the held module a 2,382 x 1,134 x 30 mm plate 0.300 m out along the
flange's axis (the gripper's cups), the held rail an 850 mm bar 0.12 m out. Approach and retreat
legs without a stored path are covered by the joint paths that start and end them (short straight
legs, < 0.3 m: ours, swept by the margin).

Standard library only. Imported by canopy.py; run alone it prints each arm's extremes.
"""

import json
import math
import os
import xml.etree.ElementTree as ET

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
LAYOUT = "rover_cell_line_k"

MODEL_FILE = {
    "kr210_r2700_2": "models/arm.xml",
    "kr20_r1810_2": "models/kr20_r1810_2.xml",
    "kr10_r1100_2": "models/kr10_r1100_2.xml",
}
# Capsule radius about the line through the joint frames, m (ours: half the casting's width read
# from the makers' dimension drawings by eye, rounded up: KR 210 upper arm ~0.6 m wide, KR 20
# ~0.25, KR 10 ~0.16).
LINK_RADIUS = {"kr210_r2700_2": 0.30, "kr20_r1810_2": 0.13, "kr10_r1100_2": 0.09}
MODULE = (2.382, 1.134, 0.030)  # published, parts.md (nine makers' agreed size)
GRIP_OUT = 0.300  # flange to cup face, line K's module_gripper (ours, layout)
RAIL = (0.850, 0.080)  # rail length, gripper out (layout: 850 mm rail, 0.12 m tool)


def _mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def _mat_vec(a, v):
    return [sum(a[i][k] * v[k] for k in range(3)) for i in range(3)]


def _axis_angle(ax, ang):
    n = math.sqrt(sum(c * c for c in ax))
    x, y, z = (c / n for c in ax)
    c, s, t = math.cos(ang), math.sin(ang), 1 - math.cos(ang)
    return [
        [t * x * x + c, t * x * y - s * z, t * x * z + s * y],
        [t * x * y + s * z, t * y * y + c, t * y * z - s * x],
        [t * x * z - s * y, t * y * z + s * x, t * z * z + c],
    ]


def _quat(q):
    w, x, y, z = q
    n = math.sqrt(w * w + x * x + y * y + z * z)
    w, x, y, z = w / n, x / n, y / n, z / n
    return [
        [1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
        [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
        [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)],
    ]


def load_chain(model_key):
    """The body chain arm_base .. arm_flange: [(pos, rot, has_joint)]."""
    tree = ET.parse(os.path.join(ROOT, MODEL_FILE[model_key]))
    body = next(b for b in tree.iter("body") if b.get("name") == "arm_base")
    chain = []
    while True:
        kids = [b for b in body.findall("body") if b.get("name", "").startswith("arm_")]
        if not kids:
            break
        body = kids[0]
        pos = [float(v) for v in body.get("pos", "0 0 0").split()]
        rot = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
        if body.get("axisangle"):
            v = [float(c) for c in body.get("axisangle").split()]
            rot = _axis_angle(v[:3], v[3])
        elif body.get("quat"):
            rot = _quat([float(c) for c in body.get("quat").split()])
        joint = body.find("joint")
        if joint is not None and joint.get("axis", "0 0 1").split() != ["0", "0", "1"]:
            raise SystemExit("joint axis not z in %s" % model_key)
        chain.append((pos, rot, joint is not None))
    return chain


def fk(chain, base_pos, yaw_deg, q):
    """World points of each frame origin (base first, flange last) and the flange rotation."""
    yaw = math.radians(yaw_deg)
    rot = _axis_angle([0, 0, 1], yaw)
    p = list(base_pos)
    pts = [tuple(p)]
    j = 0
    for pos, r, has_joint in chain:
        p = [p[i] + _mat_vec(rot, pos)[i] for i in range(3)]
        rot = _mat_mul(rot, r)
        if has_joint:
            rot = _mat_mul(rot, _axis_angle([0, 0, 1], q[j]))
            j += 1
        pts.append(tuple(p))
    return pts, rot


def held_points(flange, rot, what):
    """Corner and edge points of a held module or rail."""
    ex, ey, ez = ([rot[i][k] for i in range(3)] for k in range(3))
    pts = []
    if what == "module":
        a, b, t = MODULE
        c = [flange[i] + ez[i] * GRIP_OUT for i in range(3)]
        for u in (-0.5, -0.25, 0, 0.25, 0.5):
            for v in (-0.5, 0, 0.5):
                for w in (0, t):
                    pts.append(
                        tuple(c[i] + ex[i] * u * a + ey[i] * v * b + ez[i] * w for i in range(3))
                    )
    elif what == "rail":
        c = [flange[i] + ez[i] * RAIL[1] for i in range(3)]
        for u in (-0.5, 0, 0.5):
            pts.append(tuple(c[i] + ex[i] * u * RAIL[0] for i in range(3)))
    return pts


def capsule_points(pts, n=6):
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        for k in range(n + 1):
            s = k / n
            out.append(tuple(a[i] + (b[i] - a[i]) * s for i in range(3)))
    return out


def sweep(layout=LAYOUT, steps_per_edge=12):
    """Per arm: list of (point, radius, what) sampled over every planned path, and stow points."""
    lay = json.load(open(os.path.join(ROOT, "rover_cell/layouts/%s.json" % layout)))
    plan = json.load(open(os.path.join(ROOT, "rover_cell/plans/%s.json" % layout)))
    arms = {a["name"]: a for a in lay["arms"]}
    out = {}
    for pa in plan["arms"]:
        arm = arms[pa["name"]]
        chain = load_chain(arm["model"])
        yaw = arm["base_rpy_deg"][2]
        r = LINK_RADIUS[arm["model"]]
        pts = []
        for seg in pa["segments"]:
            path = seg.get("path") or []
            for qa, qb in zip(path[:-1], path[1:]):
                for k in range(steps_per_edge + 1):
                    s = k / steps_per_edge
                    q = [qa[i] + (qb[i] - qa[i]) * s for i in range(6)]
                    frames, rot = fk(chain, arm["base_pos"], yaw, q)
                    for p in capsule_points(frames[1:]):
                        pts.append((p, r, "link"))
                    for p in held_points(frames[-1], rot, seg.get("held", "")):
                        pts.append((p, 0.0, seg["held"]))
        stow = [math.radians(v) for v in arm["stow_joints_deg"]]
        frames, rot = fk(chain, arm["base_pos"], yaw, stow)
        out[pa["name"]] = {
            "model": arm["model"],
            "rack": arm["rack"],
            "base": arm["base_pos"],
            "points": pts,
            "radius": r,
            "stow": [(p, r) for p in capsule_points(frames[1:])],
        }
    return out


if __name__ == "__main__":
    for name, d in sweep().items():
        P = d["points"]
        top = max(p[2] + rr for p, rr, _ in P)
        xs = [p[0] for p, _, _ in P]
        ys = [p[1] for p, _, _ in P]
        stow_top = max(p[2] + rr for p, rr in d["stow"])
        print(
            "%-13s top %.3f  x %.2f..%.2f  y %.2f..%.2f  stowed top %.3f"
            % (name, top, min(xs), max(xs), min(ys), max(ys), stow_top)
        )
