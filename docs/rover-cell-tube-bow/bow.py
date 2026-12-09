"""R2 figures for docs/rover-cell-tube-bow/README.md (task 420).

What a torque tube bowed sideways (sweep) does to the module-to-rail joint.

Run:   python3 -I docs/rover-cell-tube-bow/bow.py           # prints the tables
Check: python3 -I docs/rover-cell-tube-bow/bow.py --check   # exit 0 when the README's tables
                                                              # match and the claims hold

Geometry (parts.md, bay/bay_hardware.h, bay/sources.md "Tolerances"): rails at
Y = 160 + 1,144 k along the tube, one per module boundary, each located by its tab in the tube's
hole; a module's four pins at X = +/-200 across and +/-548 along from its centre, i.e. 24 mm
to either side of its two rails' axes; each pin has +/-2.20 of play across the tube and +/-3.65
along it (1.70 and 2.65 once the module's own hole tolerances are taken).

The tube's centreline is y(s): sideways offset at distance s from the plain end, chord 0 at both
ends of the section, largest offset delta (the bow). Three shapes: a parabola (uniform curvature,
what a roll straightener leaves), a half sine, and a kink (all the bend in one 1 m arc, placed at
the worst spot; the shape a local defect gives).

Three ways the cell can set rails and modules (the joint's demand is computed for each):
  blind   rails square to the cell's straight axis, module placed square to it too and centred
          (task 411's model: the rails' offset across the tube must fit 2 x 2.20 = 4.4)
  B       rails square to the cell's axis, module placed at the yaw that best fits its two rails
  A       rails square to the tube where they sit (yaw = the tube's local direction),
          module placed at the yaw that best fits its two rails
"""
import math
import pathlib
import sys

PITCH = 1144.0          # rail and module pitch, mm (parts.md)
FIRST_RAIL = 160.0      # first rail's Y, mm (parts.md)
PIN_U = 200.0           # pins across the tube from the module's centre line, mm
PIN_V = 548.0           # pins along the tube from the module's centre, mm
ACROSS, ALONG = 2.20, 3.65        # pin play, nominal holes (bay/sources.md)
ACROSS_T, ALONG_T = 1.70, 2.65    # the same once the module's own tolerances are taken
GATE_YAW_DEG = 0.15     # cell::PlacementTolerance yaw (bay/sources.md)
SECTION = {8: 9472.0, 9: 10616.0, 10: 11760.0}   # shipped section length by bay size, mm
INCH = 25.4

# Straightness, R1 (README's R1 table gives source and basis for each)
def a500(L):      # ASTM A500 / CSA G40.20: 1/8 in x length in ft / 5
    return 0.125 * INCH * (L / 304.8) / 5.0
def en10219(L):   # EN 10219-2:2019 Table 2, circular: 0.20 % of total length
    return 0.002 * L
def a513(L):      # ASTM A513 round < 8 in OD: 0.030 in per 3 ft, read as cumulative
    return 0.030 * INCH * L / (3 * 304.8)
ALPHA, D_TUBE = 12e-6, 124.0      # steel, tube OD (411 T2)
def sun(L, dT):   # a dT across the tube bows it toward the shade (411 T2)
    return ALPHA * dT / D_TUBE * L * L / 8.0


def shape(kind, L, delta, kink_at=0.5):
    """Return y(s) and y'(s) for a bow of `delta` mm over chord L."""
    if kind == "parabola":
        return (lambda s: 4 * delta * s * (L - s) / L**2,
                lambda s: 4 * delta * (L - 2 * s) / L**2)
    if kind == "sine":
        return (lambda s: delta * math.sin(math.pi * s / L),
                lambda s: delta * math.pi / L * math.cos(math.pi * s / L))
    if kind == "kink":
        # Two straight legs meeting in a 1 m circular arc centred at c; the legs' slopes are
        # chosen so the chord is 0 at both ends and the largest offset is delta.
        c, w = kink_at * L, 1000.0
        a, b = c - w / 2, c + w / 2
        # unit shape: slope m1 before, m2 after, curvature uniform between
        def build(m1, m2):
            k = (m2 - m1) / w
            def y(s):
                if s <= a:
                    return m1 * s
                if s <= b:
                    return m1 * a + m1 * (s - a) + 0.5 * k * (s - a) ** 2
                return m1 * a + m1 * w + 0.5 * k * w * w + m2 * (s - b)
            def yp(s):
                if s <= a:
                    return m1
                if s <= b:
                    return m1 + k * (s - a)
                return m2
            return y, yp
        # choose m2 = -m1 * r so y(L) = 0: y(L) is linear in (m1, m2)
        y1, _ = build(1.0, 0.0)
        y2, _ = build(0.0, 1.0)
        r = y1(L) / y2(L)          # y(L) = m1*y1(L) + m2*y2(L) = 0 -> m2 = -m1*r
        y0, yp0 = build(1.0, -r)
        peak = max(abs(y0(L * i / 2000)) for i in range(2001))
        f = delta / peak
        return (lambda s: f * y0(s)), (lambda s: f * yp0(s))
    raise ValueError(kind)


def rails(n_modules):
    return [FIRST_RAIL + PITCH * k for k in range(n_modules + 1)]


def pin_demand(y, yp, r0, r1, mode, ca=None, cl=None):
    """Across and along demand (mm, largest pin) and the module's yaw (rad, vs the cell axis)
    for the module between rails at r0 and r1."""
    phi = {"blind": (0.0, 0.0), "B": (0.0, 0.0), "A": (math.atan(yp(r0)), math.atan(yp(r1)))}[mode]
    rows = ((r0, phi[0], +1), (r1, phi[1], -1))
    yc = 0.5 * (r0 + r1)
    xc = 0.5 * (y(r0) + y(r1))

    def residuals(th):
        A, Lg = [], []
        for (rv, ph, sgn) in rows:
            cx, cy = y(rv), rv
            eu = (math.cos(ph), -math.sin(ph))      # rail's across axis
            ev = (math.sin(ph), math.cos(ph))       # rail's along axis
            v_rail = 24.0 * sgn                     # pin row 24 mm off the rail's axis
            v_mod = -PIN_V * sgn                    # same row in the module's frame
            for u in (-PIN_U, PIN_U):
                sx = cx + u * eu[0] + v_rail * ev[0]
                sy = cy + u * eu[1] + v_rail * ev[1]
                hx = xc + u * math.cos(th) + v_mod * math.sin(th)
                hy = yc - u * math.sin(th) + v_mod * math.cos(th)
                dx, dy = hx - sx, hy - sy
                A.append(dx * eu[0] + dy * eu[1])
                Lg.append(dx * ev[0] + dy * ev[1])
        return A, Lg

    def demand(th):
        A, Lg = residuals(th)
        return (max(A) - min(A)) / 2, (max(Lg) - min(Lg)) / 2   # best translation centres them

    if mode == "blind":
        a, l = demand(0.0)
        return a, l, 0.0
    # best yaw: minimise the larger utilisation; demand is convex in th, so golden section
    def cost(th):
        a, l = demand(th)
        return max(a / (ca or ACROSS_T), l / (cl or ALONG_T))
    lo, hi = -0.05, 0.05
    g = (math.sqrt(5) - 1) / 2
    for _ in range(120):
        m1, m2 = hi - g * (hi - lo), lo + g * (hi - lo)
        if cost(m1) < cost(m2):
            hi = m2
        else:
            lo = m1
    th = 0.5 * (lo + hi)
    a, l = demand(th)
    return a, l, th


def bay_worst(kind, n, delta, mode, ca=ACROSS_T, cl=ALONG_T):
    """Largest across, along demand and |yaw| over a bay's modules; for a kink, over its place."""
    L = SECTION[n]
    places = [i / 40 for i in range(4, 37)] if kind == "kink" else [0.5]
    worst = [0.0] * 5   # across, along, |yaw|, rails' offset across (411's figure), utilisation
    for kp in places:
        y, yp = shape(kind, L, delta, kp)
        rr = rails(n)
        for r0, r1 in zip(rr, rr[1:]):
            a, l, th = pin_demand(y, yp, r0, r1, mode, ca, cl)
            off = abs(y(r1) - y(r0))
            for i, v in enumerate((a, l, abs(th), off, max(a / ca, l / cl))):
                worst[i] = max(worst[i], v)
    return worst


def tables():
    out = []
    p = out.append
    p("<!-- bow:r1 -->")
    p("| Source of the figure | Rule | Bow, bay of 8 (9.472 m) | bay of 9 (10.616 m) | bay of 10 (11.760 m) |")
    p("|---|---|---|---|---|")
    for name, rule, f in (("ASTM A500 / CSA G40.20 (HSS)", "1/8 in x ft / 5 = L/480", a500),
                          ("EN 10219-2:2019, circular", "0.20 % of L (and 3 mm in any 1 m)", en10219),
                          ("ASTM A513 round < 8 in, read as cumulative", "0.030 in per 3 ft", a513),
                          ("Sun, 2 K across the tube (411 T2, ours)", "a dT L^2 / 8 D", lambda L: sun(L, 2)),
                          ("Sun, 5 K across the tube (411 T2, ours)", "a dT L^2 / 8 D", lambda L: sun(L, 5))):
        p(f"| {name} | {rule} | {f(SECTION[8]):.1f} | {f(SECTION[9]):.1f} | {f(SECTION[10]):.1f} |")
    p("<!-- bow:r1:end -->")
    p("")
    # R2 main table: bay of 9, each bow source, each shape, each mode
    p("<!-- bow:r2 -->")
    p("| Bow (bay of 9) | Shape | Rails' offset across (411) | Blind: across a pin (1.70) | B: across / along a pin (1.70 / 2.65) | A: across / along a pin | Module's yaw to fit (gate 0.15°) |")
    p("|---|---|---|---|---|---|---|")
    L9 = SECTION[9]
    bows = (("A500 22.1", a500(L9)), ("A513 8.8", a513(L9)), ("A500 + sun 5 K 28.9", a500(L9) + sun(L9, 5)))
    for label, d in bows:
        for kind in ("parabola", "sine", "kink"):
            bl = bay_worst(kind, 9, d, "blind")
            b = bay_worst(kind, 9, d, "B")
            a = bay_worst(kind, 9, d, "A")
            p(f"| {label} mm | {kind} | {bl[3]:.2f} | {bl[0]:.2f} | {b[0]:.2f} / {b[1]:.2f} | "
              f"{a[0]:.2f} / {a[1]:.2f} | {math.degrees(max(a[2], b[2])):.3f}° |")
    p("<!-- bow:r2:end -->")
    p("")
    # Limits: bow (bay of 9) at which each criterion is used up; demands scale with the bow
    p("<!-- bow:limits -->")
    p("| Criterion (bay of 9) | parabola | sine | kink | A500 bow 22.1 against the parabola's |")
    p("|---|---|---|---|---|")
    ref = 10.0
    rows = []
    def lim(kind, mode, ca=ACROSS_T, cl=ALONG_T):
        return ref / bay_worst(kind, 9, ref, mode, ca, cl)[4]
    def yaw_lim(kind):
        return ref * math.radians(GATE_YAW_DEG) / bay_worst(kind, 9, ref, "A")[2]
    def off_lim(kind):
        return ref * 4.4 / bay_worst(kind, 9, ref, "blind")[3]
    crit = (
        ("Rails' offset across = 4.4 (411's criterion)", off_lim),
        ("Blind module: joint used up (1.70 across)", lambda k: lim(k, "blind")),
        ("Module's yaw to fit = the gate's 0.15°", yaw_lim),
        ("B: joint used up (1.70 across, 2.65 along)", lambda k: lim(k, "B")),
        ("B: joint used up with 1.41 along (parts.md's least margin)", lambda k: lim(k, "B", ACROSS_T, 1.41)),
        ("A: joint used up (1.70 across, 2.65 along)", lambda k: lim(k, "A")),
        ("A: joint used up with 1.41 along", lambda k: lim(k, "A", ACROSS_T, 1.41)),
    )
    d500 = a500(L9)
    fmt = lambda x: f"{x:+.1f}" if abs(x) < 1000 else "> +1,000"
    for name, fn in crit:
        v = [fn(k) for k in ("parabola", "sine", "kink")]
        p(f"| {name} | " + " | ".join(fmt(x).lstrip("+") for x in v)
          + f" | {'over' if d500 > v[0] else 'within'}, {fmt(v[0] - d500)} mm |")
        rows.append((name, v))
    dk = lim("kink", "A")
    turn = 0.0
    for kp in [i / 40 for i in range(4, 37)]:
        y, yp = shape("kink", L9, dk, kp)
        rr = rails(9)
        turn = max(turn, max(abs(math.atan(yp(r1)) - math.atan(yp(r0))) for r0, r1 in zip(rr, rr[1:])))
    p("")
    p(f"Kink in case A: when the joint is used up ({dk:.1f} mm) the tube turns {math.degrees(turn):.2f}° "
      f"between neighbouring rails; a smooth A500 bow turns it {math.degrees(4 * a500(L9) * 2 / L9**2 * PITCH):.2f}°.")
    p("<!-- bow:limits:end -->")
    p("")
    # Bay sizes at A500, parabola
    p("<!-- bow:bays -->")
    p("| Bay | A500 bow | Rails' offset across (411) | Blind across a pin | B along a pin | A along a pin | Module's yaw |")
    p("|---|---|---|---|---|---|---|")
    for n in (8, 9, 10):
        d = a500(SECTION[n])
        bl, b, a = (bay_worst("parabola", n, d, m) for m in ("blind", "B", "A"))
        p(f"| {n} | {d:.1f} | {bl[3]:.2f} | {bl[0]:.2f} | {b[1]:.2f} | {a[1]:.2f} | "
          f"{math.degrees(max(a[2], b[2])):.3f}° |")
    p("<!-- bow:bays:end -->")
    return out, rows


def claims():
    """The README's prose rests on these; --check fails if one stops holding."""
    L9 = SECTION[9]
    d = a500(L9)
    bl = bay_worst("parabola", 9, d, "blind")
    b = bay_worst("parabola", 9, d, "B")
    a = bay_worst("parabola", 9, d, "A")
    k = bay_worst("kink", 9, d, "A")
    b141 = bay_worst("parabola", 9, d, "B", ACROSS_T, 1.41)
    c = []
    c.append(("A500 bow over 10.616 m is 22.1 mm", round(d, 1) == 22.1))
    c.append(("EN 10219-2 bow over 10.616 m is 21.2 mm", round(en10219(L9), 1) == 21.2))
    c.append(("411's slope-at-the-end figure 9.5 mm reproduced", round(4 * d / L9 * PITCH, 1) == 9.5))
    c.append(("rails' offset at the first module is under 411's 9.5 (rails are inset)", 8.0 < bl[3] < 9.5))
    c.append(("blind placement fails at A500 (across > 2.20)", bl[0] > ACROSS))
    c.append(("A: across < 0.1 mm and along < 0.3 mm at A500 parabola", a[0] < 0.1 and a[1] < 0.3))
    c.append(("B: joint not used up at A500 parabola, even with 1.41 along", b141[4] < 1.0))
    c.append(("A: A500 kink uses more than 1.41 along but stays inside 2.65", 1.41 < k[1] < ALONG_T))
    c.append(("module must be yawed beyond the 0.15 deg gate at A500", math.degrees(a[2]) > GATE_YAW_DEG))
    return c


def main():
    out, _ = tables()
    text = "\n".join(out)
    if "--check" not in sys.argv:
        print(text)
        for name, ok in claims():
            print(f"{'ok  ' if ok else 'FAIL'} {name}")
        return 0
    readme = (pathlib.Path(__file__).parent / "README.md").read_text()
    bad = 0
    for block in text.split("\n\n"):
        if block.strip() not in readme:
            first = block.strip().splitlines()[0]
            print(f"README differs from the script in block {first}")
            bad += 1
    for name, ok in claims():
        if not ok:
            print(f"claim no longer holds: {name}")
            bad += 1
    print("check: ok" if not bad else f"check: {bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
