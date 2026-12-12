"""Drawing kit for rover look concepts: MuJoCo MJCF built from primitives and convex meshes.

Pictures only: nothing here is a checked box, a mass or a contact.
Frames: X across, Y along the rover, Z up. Metres.
"""

import math

import numpy as np


def Rx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def Ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def Rz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def quat(R):
    t = np.trace(R)
    if t > 0:
        s = math.sqrt(t + 1.0) * 2
        w, x, y, z = (
            0.25 * s,
            (R[2, 1] - R[1, 2]) / s,
            (R[0, 2] - R[2, 0]) / s,
            (R[1, 0] - R[0, 1]) / s,
        )
    elif R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]:
        s = math.sqrt(1.0 + R[0, 0] - R[1, 1] - R[2, 2]) * 2
        w, x, y, z = (
            (R[2, 1] - R[1, 2]) / s,
            0.25 * s,
            (R[0, 1] + R[1, 0]) / s,
            (R[0, 2] + R[2, 0]) / s,
        )
    elif R[1, 1] > R[2, 2]:
        s = math.sqrt(1.0 + R[1, 1] - R[0, 0] - R[2, 2]) * 2
        w, x, y, z = (
            (R[0, 2] - R[2, 0]) / s,
            (R[0, 1] + R[1, 0]) / s,
            0.25 * s,
            (R[1, 2] + R[2, 1]) / s,
        )
    else:
        s = math.sqrt(1.0 + R[2, 2] - R[0, 0] - R[1, 1]) * 2
        w, x, y, z = (
            (R[1, 0] - R[0, 1]) / s,
            (R[0, 2] + R[2, 0]) / s,
            (R[1, 2] + R[2, 1]) / s,
            0.25 * s,
        )
    return w, x, y, z


def f(v):
    return " ".join("%.5g" % x for x in v)


class Frame:
    def __init__(self, R=None, t=None):
        self.R = np.eye(3) if R is None else np.array(R, float)
        self.t = np.zeros(3) if t is None else np.array(t, float)

    def at(self, t=(0, 0, 0), R=None):
        R = np.eye(3) if R is None else R
        return Frame(self.R @ R, self.R @ np.array(t, float) + self.t)

    def p(self, v):
        return self.R @ np.array(v, float) + self.t


W = Frame()


class Scene:
    def __init__(self):
        self.mats = {}
        self.meshes = []
        self.geoms = []
        self.k = 0

    def mat(self, name, rgb, spec=0.35, shin=0.4, emission=0.0, alpha=1.0, tex=None, rep=None):
        self.mats[name] = (rgb, spec, shin, emission, alpha, tex, rep)

    def _g(self, s):
        self.geoms.append(s)

    def begin(self, pos):
        self.geoms.append('<body pos="%s">' % f(pos))

    def end(self):
        self.geoms.append("</body>")

    def box(self, fr, half, pos=(0, 0, 0), mat="body", R=None):
        g = fr.at(pos, R)
        self._g(
            '<geom type="box" size="%s" pos="%s" quat="%s" material="%s"/>'
            % (f(half), f(g.t), f(quat(g.R)), mat)
        )

    def ell(self, fr, half, pos=(0, 0, 0), mat="body", R=None):
        g = fr.at(pos, R)
        self._g(
            '<geom type="ellipsoid" size="%s" pos="%s" quat="%s" material="%s"/>'
            % (f(half), f(g.t), f(quat(g.R)), mat)
        )

    def sph(self, fr, r, pos, mat):
        self._g('<geom type="sphere" size="%.5g" pos="%s" material="%s"/>' % (r, f(fr.p(pos)), mat))

    def cyl(self, fr, r, p0, p1, mat="body"):
        self._g(
            '<geom type="cylinder" size="%.5g" fromto="%s %s" material="%s"/>'
            % (r, f(fr.p(p0)), f(fr.p(p1)), mat)
        )

    def cap(self, fr, r, p0, p1, mat="body"):
        self._g(
            '<geom type="capsule" size="%.5g" fromto="%s %s" material="%s"/>'
            % (r, f(fr.p(p0)), f(fr.p(p1)), mat)
        )

    def tube(self, fr, r, pts, mat):
        for a, b in zip(pts[:-1], pts[1:]):
            self.cap(fr, r, a, b, mat)

    def hull(self, fr, verts, mat="body"):
        """A convex solid: the hull of the points."""
        self.k += 1
        name = "m%d" % self.k
        v = np.array(verts, float)
        self.meshes.append('<mesh name="%s" vertex="%s"/>' % (name, f(v.reshape(-1))))
        self._g(
            '<geom type="mesh" mesh="%s" pos="%s" quat="%s" material="%s"/>'
            % (name, f(fr.t), f(quat(fr.R)), mat)
        )

    def lathe(self, fr, key, loop, mat, n=72):
        """A solid of revolution about X: loop is a closed polygon of (x, r), counter-clockwise seen with x right, r up."""
        if not hasattr(self, "lathes"):
            self.lathes = {}
        if key not in self.lathes:
            self.k += 1
            name = "m%d" % self.k
            M = len(loop)
            v, faces = [], []
            for x, r in loop:
                for k in range(n):
                    a = 2 * math.pi * k / n
                    v.append((x, r * math.cos(a), r * math.sin(a)))
            area = sum(
                loop[j][0] * loop[(j + 1) % M][1] - loop[(j + 1) % M][0] * loop[j][1]
                for j in range(M)
            )
            for j in range(M):
                j2 = (j + 1) % M
                for k in range(n):
                    k2 = (k + 1) % n
                    a_, b_, c_, d_ = j * n + k, j2 * n + k, j2 * n + k2, j * n + k2
                    quad = (
                        [(a_, c_, b_), (a_, d_, c_)] if area < 0 else [(a_, b_, c_), (a_, c_, d_)]
                    )  # normals outward
                    faces += quad
            self.meshes.append(
                '<mesh name="%s" vertex="%s" face="%s"/>'
                % (name, f(np.array(v).reshape(-1)), " ".join("%d %d %d" % t for t in faces))
            )
            self.lathes[key] = name
        self._g(
            '<geom type="mesh" mesh="%s" pos="%s" quat="%s" material="%s"/>'
            % (self.lathes[key], f(fr.t), f(quat(fr.R)), mat)
        )

    def prism(self, fr, sections, mat="body"):
        """Hull of polygons: sections = [(y, [(x, z), ...]), ...]."""
        v = [(x, y, z) for y, poly in sections for x, z in poly]
        self.hull(fr, v, mat)

    def xml(
        self, w=3200, h=1800, fovy=26, sun=(0.5, 0.55, -1.0), ground=(0.62, 0.54, 0.43), extent=9.0
    ):
        a = []
        a.append(
            '<texture type="skybox" builtin="gradient" rgb1="0.78 0.86 0.95" rgb2="0.38 0.58 0.86" '
            'width="512" height="3072"/>'
        )
        a.append(
            '<texture name="soil" type="2d" builtin="flat" rgb1="%s" mark="random" markrgb="%s" random="0.04" '
            'width="1024" height="1024"/>' % (f(ground), f([c * 0.86 for c in ground]))
        )
        a.append(
            '<material name="ground" texture="soil" texrepeat="22 22" texuniform="true" specular="0.02" '
            'shininess="0.02"/>'
        )
        for name, (rgb, spec, shin, em, alpha, tex, rep) in self.mats.items():
            a.append(
                '<material name="%s" rgba="%s %.3g" specular="%.3g" shininess="%.3g" emission="%.3g"/>'
                % (name, f(rgb), alpha, spec, shin, em)
            )
        a += self.meshes
        return """<mujoco>
<compiler angle="radian"/>
<statistic extent="%g" center="0 0 0.9"/>
<visual>
 <global offwidth="%d" offheight="%d" fovy="%g"/>
 <quality shadowsize="16384" offsamples="8"/>
 <headlight ambient="0.46 0.47 0.50" diffuse="0.16 0.16 0.16" specular="0 0 0"/>
 <map znear="0.05" zfar="90" shadowclip="1.0" shadowscale="0.7"/>
 <rgba haze="0.80 0.86 0.94 1"/>
</visual>
<default><geom contype="0" conaffinity="0"/></default>
<asset>
%s
</asset>
<worldbody>
 <light directional="true" pos="0 0 20" dir="%s" castshadow="true" diffuse="0.92 0.90 0.84" specular="0.35 0.35 0.33"/>
 <geom type="plane" size="0 0 1" material="ground"/>
%s
</worldbody>
</mujoco>""" % (extent, w, h, fovy, "\n".join(a), f(sun), "\n".join(self.geoms))


# ---------------------------------------------------------------------------------------------
# Parts
# ---------------------------------------------------------------------------------------------


def tyre_profile(R, Wd, rim_r):
    """Half profile (x >= 0) of a tyre's section as (x, r)."""
    s = 0.22 * Wd
    pts = [(0.0, R)]
    for k in range(7):
        a = math.pi / 2 * (1 - k / 6.0)
        pts.append((Wd / 2 - s + s * math.cos(a), R - s + s * math.sin(a)))
    pts.append((Wd / 2, R - s - 0.25 * (R - s - rim_r)))
    pts.append((0.47 * Wd, rim_r + 0.15 * (R - rim_r)))
    pts.append((0.42 * Wd, rim_r))
    return pts


def wheel(sc, fr, R, Wd, rim_r=None, lugs="ag", rim="rim", fender=None, hubcap="hub", n_seg=72):
    """A wheel in frame fr: origin at its centre, axle along X, +X outboard."""
    rim_r = 0.56 * R if rim_r is None else rim_r
    half = tyre_profile(R, Wd, rim_r)
    loop = [(-x, r) for x, r in reversed(half[1:])] + half
    sc.lathe(fr, ("tyre", R, Wd, rim_r), loop, "tyre", n_seg)
    xd, xo, rb = 0.16 * Wd, 0.43 * Wd, rim_r - 0.016
    rim_loop = [
        (-xo, rim_r + 0.014),
        (-xo, rb),
        (xd - 0.014, rb),
        (xd - 0.014, 0.035),
        (xd, 0.035),
        (xd, rb),
        (xo, rb),
        (xo, rim_r + 0.014),
    ]
    sc.lathe(fr, ("rim", Wd, rim_r), rim_loop, rim, n_seg)
    # Tread.
    if lugs == "ag":
        n = max(14, int(round(2 * math.pi * R / 0.105)))
        h = 0.010
        for k in range(n):
            for side in (-1, 1):
                a = 2 * math.pi * (k + (0.5 if side > 0 else 0.0)) / n
                Rl = Rx(a) @ Rz(side * math.radians(-28))
                pos = Rx(a) @ np.array([side * 0.235 * Wd, 0.0, R + h * 0.35])
                sc.box(fr, (0.27 * Wd, 0.020, h), pos, "lug", Rl)
    # Disc: hand holes, hub, nuts; a motor drum inboard.
    sc.cyl(fr, rim_r * 0.24, (xd, 0, 0), (xd + 0.06, 0, 0), hubcap)
    sc.cyl(fr, rim_r * 0.33, (xd, 0, 0), (xd + 0.012, 0, 0), "bolt")
    sc.cyl(fr, rim_r * 0.52, (-0.36 * Wd, 0, 0), (xd - 0.014, 0, 0), "frame")
    for k in range(6):
        a = 2 * math.pi * k / 6
        y, z = 0.66 * rim_r * math.cos(a), 0.66 * rim_r * math.sin(a)
        sc.cyl(fr, 0.15 * rim_r, (xd - 0.016, y, z), (xd + 0.0015, y, z), "rimdark")
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        y, z = 0.40 * rim_r * math.cos(a), 0.40 * rim_r * math.sin(a)
        sc.cyl(fr, 0.011, (xd, y, z), (xd + 0.022, y, z), "bolt")
    if fender:
        mat, a0, a1, gap = fender
        n = 11
        Rf = R + gap
        seg = Rf * (a1 - a0) / n
        for k in range(n):
            a = a0 + (a1 - a0) * (k + 0.5) / n
            pos = Rx(a) @ np.array([0.0, 0.0, Rf])
            sc.box(fr, (Wd / 2 + 0.03, seg / 2 + 0.004, 0.007), pos, mat, Rx(a))
        for a in (a0 + 0.12, a1 - 0.12):  # stays, inboard only
            p1 = Rx(a) @ np.array([-(Wd / 2 + 0.018), 0.0, Rf])
            sc.cap(fr, 0.010, (-xo, 0, 0), p1, "frame")


def wheel_skid(sc, fr, R, Wd, rim_r, paint="wheelpaint", tread=0.0135, n_seg=96):
    """A skid-steer tyre (12-16.5 class) on its 8-hole steel wheel. Origin at the centre, axle along X, +X outboard.

    Proportions from makers' sheets: square shoulders, deep angled bar lugs (17/32 in), a 9.75 in rim with a deep dish,
    8 nuts on an 8 in circle round a 6 in pilot.
    """
    Rc = R - tread
    s = 0.07 * Wd
    half = [(0.0, Rc), (0.43 * Wd, Rc)]
    for k in range(1, 5):
        a = math.pi / 2 * (1 - k / 4.0)
        half.append((0.43 * Wd + s * math.cos(a), Rc - s + s * math.sin(a)))
    half += [
        (0.5 * Wd, rim_r + 0.55 * (Rc - rim_r)),
        (0.485 * Wd, rim_r + 0.2 * (Rc - rim_r)),
        (0.413 * Wd, rim_r),
    ]
    loop = [(-x, r) for x, r in reversed(half[1:])] + half
    sc.lathe(fr, ("skid", R, Wd, rim_r), loop, "tyre", n_seg)
    n = int(round(2 * math.pi * R / 0.128))
    for k in range(n):
        for side in (-1, 1):
            a = 2 * math.pi * (k + (0.5 if side > 0 else 0.0)) / n
            Rl = Rx(a) @ Rz(side * math.radians(-30))
            # a bar lug from just past the centre line out to the shoulder, built of short pieces that follow the curve
            for j in range(4):
                u = (j + 0.5) / 4.0  # 0 at the centre end, 1 at the shoulder
                x = side * (0.03 + u * 0.44) * Wd
                da = (u - 0.5) * 0.56 * Wd * math.tan(math.radians(30)) / Rc
                Rj = Rx(a - da) @ Rz(side * math.radians(-30))
                sc.box(
                    fr,
                    (0.075 * Wd, 0.032, tread / 2 + 0.002),
                    Rx(a - da) @ np.array([x, 0.0, Rc + tread / 2 - 0.002]),
                    "lug",
                    Rj,
                )
    # steel wheel: flanges, barrel, a deep dish, pilot, hub face and nuts
    xo, xd, rb = 0.413 * Wd, 0.02, rim_r - 0.012
    rim_loop = [
        (-xo, rim_r + 0.018),
        (-xo, rb),
        (xd - 0.012, rb),
        (xd - 0.012, 0.076),
        (xd, 0.076),
        (xd, rb),
        (xo, rb),
        (xo, rim_r + 0.018),
        (xo - 0.012, rim_r + 0.018),
        (xo - 0.012, rim_r),
        (-xo + 0.012, rim_r),
        (-xo + 0.012, rim_r + 0.018),
    ]
    sc.lathe(fr, ("skidrim", Wd, rim_r), rim_loop, paint, n_seg)
    sc.cyl(fr, 0.100, (xd, 0, 0), (xd + 0.008, 0, 0), paint)  # nut circle land
    sc.cyl(fr, 0.074, (xd - 0.03, 0, 0), (xd + 0.03, 0, 0), "frame")  # the hub through the pilot
    sc.cyl(fr, 0.045, (xd + 0.03, 0, 0), (xd + 0.05, 0, 0), "bolt")
    sc.cyl(fr, 0.11, (-0.36 * Wd, 0, 0), (xd - 0.012, 0, 0), "frame")  # wheel drive inboard
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        y, z = 0.1016 * math.cos(a), 0.1016 * math.sin(a)
        sc.cyl(fr, 0.013, (xd, y, z), (xd + 0.026, y, z), "bolt")
    sc.cyl(fr, 0.006, (xd, 0, rb - 0.03), (xd + 0.03, 0, rb - 0.012), "rimdark")  # valve


def hull2d(points):
    pts = sorted(set(points))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def track_pod(sc, fr, length, Wd, top_z, accent="accent"):
    """A delta track unit in frame fr: origin on the ground under its middle, belt along Y, X across."""
    ri, rs = 0.115, 0.15
    wheels = [(-length / 2 + ri, ri, ri), (length / 2 - ri, ri, ri), (0.0, top_z - rs, rs)]
    ring = []
    for y, z, r in wheels:
        for k in range(48):
            a = 2 * math.pi * k / 48
            ring.append((round(y + r * math.cos(a), 5), round(z + r * math.sin(a), 5)))
    poly = hull2d(ring)
    v = [(x, y, z) for x in (-Wd / 2, Wd / 2) for (y, z) in poly]
    sc.hull(fr, v, "tyre")
    # grouser bars along the belt
    per = poly + [poly[0]]
    d, step, acc = 0.0, 0.062, 0.0
    for (y0, z0), (y1, z1) in zip(per[:-1], per[1:]):
        L = math.hypot(y1 - y0, z1 - z0)
        while acc <= L:
            t = acc / L if L > 0 else 0
            y, z = y0 + (y1 - y0) * t, z0 + (z1 - z0) * t
            ang = math.atan2(z1 - z0, y1 - y0)
            sc.box(fr, (Wd / 2, 0.014, 0.012), (0, y, z), "lug", Rx(ang))
            acc += step
        acc -= L
    # side plates and wheels
    for sgn in (-1, 1):
        x0, x1 = sgn * Wd / 2, sgn * (Wd / 2 + 0.012)
        inner = [(y * 0.80, 0.06 + (z - 0.0) * 0.80 + 0.012) for (y, z) in poly]
        sc.hull(fr, [(x, y, z) for x in (x0 * 0.9, x1) for (y, z) in inner], "frame")
        for y, z, r in wheels:
            big = r == rs
            sc.cyl(
                fr,
                r * (0.86 if big else 0.80),
                (x1, y, z),
                (x1 + sgn * 0.012, y, z),
                accent if big else "rim",
            )
            sc.cyl(fr, r * 0.30, (x1, y, z), (x1 + sgn * 0.03, y, z), "hub")
        for y in (-0.14, 0.0, 0.14):
            sc.cyl(fr, 0.055, (x1, y, 0.075), (x1 + sgn * 0.012, y, 0.075), "rim")


def mast(sc, fr, base_z, tube_z, shift=0.0, tube_r=0.062, mat="mast", n_stage=4):
    """A telescoping mast in frame fr (origin on the ground at its axis) with its cradle under the tube."""
    under = tube_z - tube_r - 0.012
    head_z = under - 0.085
    fixed_top = max(base_z + 0.12, min(0.84, head_z - 0.02))
    halves = [0.125, 0.104, 0.084, 0.066][:n_stage]
    tops = [fixed_top + (head_z - fixed_top) * k / (n_stage - 1) for k in range(n_stage)]
    for k, (hw, top) in enumerate(zip(halves, tops)):
        bot = base_z - 0.02 if k == 0 else max(base_z, tops[k - 1] - 0.50)
        if top - bot > 0.01:
            sc.box(fr, (hw, hw, (top - bot) / 2), (0, 0, (top + bot) / 2), mat)
        sc.box(fr, (hw + 0.012, hw + 0.012, 0.018), (0, 0, top - 0.018), "frame")
    # head: side-shift slide across, carriage, V cradle with clamp fingers
    sc.box(fr, (0.36, 0.075, 0.03), (0, 0, head_z + 0.03), "frame")
    sc.box(fr, (0.37, 0.02, 0.012), (0, 0.05, head_z + 0.062), "bolt")
    sc.box(fr, (0.37, 0.02, 0.012), (0, -0.05, head_z + 0.062), "bolt")
    c = fr.at((shift, 0, 0))
    sc.box(c, (0.15, 0.16, 0.016), (0, 0, head_z + 0.078), "cradle")
    for sgn in (-1, 1):
        sc.box(
            c,
            (0.062, 0.15, 0.011),
            (sgn * 0.058, 0, under - 0.004),
            "cradle",
            Ry(sgn * math.radians(38)),
        )
        sc.box(c, (0.012, 0.05, 0.07), (sgn * (tube_r + 0.03), 0.09, tube_z - 0.02), "cradle")
        sc.box(c, (0.012, 0.05, 0.07), (sgn * (tube_r + 0.03), -0.09, tube_z - 0.02), "cradle")
        sc.box(c, (0.02, 0.05, 0.012), (sgn * (tube_r + 0.012), 0.09, tube_z + 0.052), "accent")
        sc.box(c, (0.02, 0.05, 0.012), (sgn * (tube_r + 0.012), -0.09, tube_z + 0.052), "accent")


def bay(sc, fr, tube_z, modules=9, tube_len=10.616):
    """A finished bay centred on the frame: tube along Y at tube_z, rails and modules above."""
    r = 0.062
    y0 = -tube_len / 2
    sc.cyl(fr, r, (0, y0, tube_z), (0, y0 + tube_len, tube_z), "steel")
    sc.cyl(fr, r - 0.004, (0, y0 - 0.10, tube_z), (0, y0, tube_z), "steel")  # swaged neck
    pitch = 1.144
    first = y0 + 0.111
    rail_top = tube_z + r + 0.05
    for k in range(modules + 1):
        y = first + k * pitch
        sc.box(fr, (0.395, 0.022, 0.025), (0, y, tube_z + r + 0.025), "rail")
        sc.box(fr, (0.075, 0.03, 0.004), (0, y, tube_z - r - 0.004), "rail")  # strap
        for sgn in (-1, 1):
            sc.box(fr, (0.003, 0.03, r), (sgn * (r + 0.003), y, tube_z), "rail")
    for k in range(modules):
        y = first + (k + 0.5) * pitch
        sc.box(fr, (1.191, 0.567, 0.015), (0, y, rail_top + 0.015), "alu")
        sc.box(fr, (1.179, 0.555, 0.0155), (0, y, rail_top + 0.0152), "glass")
        sc.box(fr, (1.181, 0.0015, 0.0157), (0, y, rail_top + 0.0152), "cellline")
        for kx in (-0.59, 0.0, 0.59):
            sc.box(fr, (0.0015, 0.556, 0.0157), (kx, y, rail_top + 0.0152), "cellline")


def person(sc, fr, mat="person"):
    """A 1.75 m figure for scale."""
    for sgn in (-1, 1):
        sc.cap(fr, 0.065, (sgn * 0.10, 0, 0.07), (sgn * 0.10, 0, 0.84), "persondark")
        sc.cap(fr, 0.048, (sgn * 0.235, 0, 0.82), (sgn * 0.215, 0, 1.40), mat)
    sc.cap(fr, 0.15, (0, 0, 0.98), (0, 0, 1.33), mat)
    sc.sph(fr, 0.105, (0, 0, 1.64), "skin")
    sc.ell(fr, (0.125, 0.125, 0.07), (0, 0, 1.72), "accent")


def lightbar(sc, fr, half_w, pos, facing):
    sc.box(fr, (half_w, 0.022, 0.022), pos, "frame")
    for k in range(-2, 3):
        x = k * half_w * 0.38
        sc.box(
            fr, (half_w * 0.15, 0.004, 0.014), (pos[0] + x, pos[1] + facing * 0.022, pos[2]), "lamp"
        )


def beacon(sc, fr, pos):
    sc.cyl(fr, 0.035, pos, (pos[0], pos[1], pos[2] + 0.03), "frame")
    sc.cyl(fr, 0.03, (pos[0], pos[1], pos[2] + 0.03), (pos[0], pos[1], pos[2] + 0.09), "beacon")


def sensor_head(sc, fr, pos, facing):
    sc.box(fr, (0.07, 0.045, 0.04), pos, "frame")
    for x in (-0.032, 0.032):
        sc.cyl(
            fr,
            0.02,
            (pos[0] + x, pos[1] + facing * 0.045, pos[2]),
            (pos[0] + x, pos[1] + facing * 0.052, pos[2]),
            "lens",
        )


def tie_eye(sc, fr, pos, across=True):
    d = (0.006, 0, 0) if across else (0, 0.006, 0)
    p0 = (pos[0] - d[0], pos[1] - d[1], pos[2])
    p1 = (pos[0] + d[0], pos[1] + d[1], pos[2])
    sc.cyl(fr, 0.045, p0, p1, "accent")
    sc.cyl(
        fr,
        0.022,
        (p0[0] - d[0] * 0.3, p0[1] - d[1] * 0.3, p0[2]),
        (p1[0] + d[0] * 0.3, p1[1] + d[1] * 0.3, p1[2]),
        "rimdark",
    )


def strut(sc, fr, p_low, p_high, mat="accent"):
    p0, p1 = np.array(p_low, float), np.array(p_high, float)
    mid = p0 + (p1 - p0) * 0.55
    sc.cap(fr, 0.016, p0, p1, "bolt")
    sc.cyl(fr, 0.042, mid, p1, mat)
    sc.cyl(fr, 0.048, p1 - (p1 - p0) * 0.06, p1, "frame")


def pile(sc, fr, top):
    """A driven H pile with a bearing housing on top, in frame fr (origin on the ground)."""
    sc.box(fr, (0.004, 0.075, top / 2), (0, 0, top / 2), "pile")
    for sgn in (-1, 1):
        sc.box(fr, (0.05, 0.004, top / 2), (0, sgn * 0.075, top / 2), "pile")
    sc.box(fr, (0.10, 0.09, 0.012), (0, 0, top + 0.012), "pile")
    sc.box(fr, (0.085, 0.05, 0.04), (0, 0, top + 0.064), "steel")
