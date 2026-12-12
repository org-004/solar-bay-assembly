"""Task 285, R1: the design case's crest and dip at pile A (the pile behind the joint), per pile top
(1.21, 1.47 m) and bay type, from run 169's geometry (docs/rover-slopes/rover169.py on branch
org/169-the-rover-on-sloped-and, 45ab1d2) with today's envelope (interfaces/rover_envelope.json:
cradle 0.85-2.20 m, pitch +-4.2 deg since 194, option B) and the 8-module bay at hold_2/hold_6 (174).
python3 -I docs/rover-undulation/undulation285.py   (stdlib, < 10 s). Angles printed in degrees.

169's ground, kept: grade 0 behind pile A, a kink of -d (crest) or +d (dip) at pile A, so the rover and
pile B stand on ground tilted d against the placed bay; the rover's wheels under its masts. 169's stages:
entry and hand-over (bay angle free in the pitch range), engage (the plain end at the placed neck,
pitched to it, +-band), release and exit (the seated chord, sag, band, C16). Worst: every end of the
neck rise, sag (propped / simply supported), pile tilt and the 0.10 m band (089); best: low rise,
propped, +-20 mm band. Run 169's own definitions, nothing changed but the bay and the pitch limit.
"""

import json, math, os

D, R = math.degrees, math.radians
g = 9.81
_here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_here, "..", "..", "interfaces", "rover_envelope.json")) as f:
    ENV = {fd["name"]: fd["value"] for fd in json.load(f)["fields"]}
R_TUBE = 0.062
CR_LO = ENV["tube_axis_height_min"] - R_TUBE  # 0.850
CR_HI = ENV["tube_axis_height_max"] - R_TUBE  # 2.200
PITCH_MAX = D(ENV["pitch_max"])  # 4.20 deg (option B, 194)
STRAP_BOTTOM = -0.095
SEAT = 0.0877
SADDLE_TOP = -R_TUBE + 0.10
PILE_TOL_Z = 0.020
Z_RANGE = 0.10
C_V = 0.050
ENTRY_RAISE = 0.154 + PILE_TOL_Z + C_V - STRAP_BOTTOM  # 0.319
HANDOVER_RAISE = 0.180
EI = 4.18e5

# bay: length, mass, near / far cradle from the plain end, placed neck rise (deg, low-high)
BAYS = {
    9: dict(
        L=10.616,
        m=410.3,
        y3=3.020,
        y7=7.596,
        rise=(0.26 * 410.3 * g / 10.616 / 88.0, 0.52 * 410.3 * g / 10.616 / 88.0),
    ),  # 169
    8: dict(
        L=9.472, m=365.3, y3=1.876, y7=6.452, rise=(0.78, 1.56)
    ),  # 174 (field.md), hold_2/hold_6
}


class Bay:
    def __init__(self, n):
        b = BAYS[n]
        self.n, self.L, self.y3, self.y7, self.rise = n, b["L"], b["y3"], b["y7"], b["rise"]
        self.q = b["m"] * g / self.L
        self.mast = self.y7 - self.y3
        self.YA, self.YB = -0.5, self.L - 0.5
        self.droop_ang = D(self.q * self.y3**3 / (6 * EI))
        self.droop = self.q * self.y3**4 / (8 * EI)
        self.eps = D(math.atan(2 * PILE_TOL_Z / self.L))
        Ls = self.YB
        ss = lambda y: self.q * y * (Ls**3 - 2 * Ls * y**2 + y**3) / (24 * EI)
        pp = lambda y: self.q * y**2 * (3 * Ls**2 - 5 * Ls * y + 2 * y**2) / (48 * EI)
        self.sag = {self.y3: (pp(self.y3), ss(self.y3)), self.y7: (pp(self.y7), ss(self.y7))}


class Ground:
    """169's: flat behind pile A, slope delta (deg) from pile A on; delta < 0 a crest, > 0 a dip."""

    def __init__(self, bay, delta):
        self.d, self.yk = R(delta), bay.YA

    def __call__(self, y):
        return (y - self.yk) * math.tan(self.d) if y > self.yk else 0.0


def stages(bay, gr, P, rise, sag_i, eps, band):
    y3, y7 = bay.y3, bay.y7
    z3g, z7g = gr(y3), gr(y7)
    beta = math.atan((z7g - z3g) / bay.mast)
    h_of = lambda y, z: (z - (z3g + (y - y3) * math.tan(beta))) * math.cos(beta)
    zA = gr(bay.YA) + P + SEAT
    a_neck = R(rise) + R(eps * bay.eps)
    z_neck = zA + 0.5 * math.tan(R(rise))
    zB = gr(bay.YB) + P + SEAT
    out = {}

    def record(name, ag, zline, off3=0.0, off7=0.0):
        out[name] = (
            h_of(y3, zline(y3) - R_TUBE - off3),
            h_of(y7, zline(y7) - R_TUBE - off7),
            D(ag - beta),
        )

    for name, raise_ in (("entry", ENTRY_RAISE), ("hand-over", HANDOVER_RAISE)):
        zp = z_neck + raise_
        best = None
        for k in range(-300, 301):
            ag = beta + R(PITCH_MAX * k / 300)
            z0 = zp + bay.droop
            zl = lambda y, z0=z0, ag=ag: z0 + y * math.tan(ag)
            if zl(bay.YB) + STRAP_BOTTOM < zB + SADDLE_TOP + C_V - 1e-9:
                continue
            h3 = h_of(y3, zl(y3) - R_TUBE)
            h7 = h_of(y7, zl(y7) - R_TUBE)
            viol = max(max(h3, h7) - CR_HI, CR_LO - min(h3, h7))
            if best is None or viol < best[0] - 1e-12:
                best = (viol, ag, zl)
        record(name, best[1], best[2])
    ag = a_neck + R(bay.droop_ang)
    z0 = z_neck + eps * band + bay.droop
    record("engage", ag, lambda y: z0 + y * math.tan(ag))
    # Task 285: what 169 did not check. At engage the carried bay lies on the neck's axis, so its far
    # part passes over pile B's open saddle: the tube's bottom there (the grip line less the far
    # overhang's droop at the saddle) must stand above the saddle's floor (the seated tube's bottom),
    # or the far end lands on saddle B before the plain end reaches the neck (the scene's jam).
    # The pile tops' error (+-PILE_TOL_Z each, worst: B high, A low) replaces the 0.10 m band here.
    x, lo_ = bay.YB - y7, bay.L - y7
    far_droop = bay.q * x**2 * (6 * lo_**2 - 4 * lo_ * x + x**2) / (24 * EI)
    zs = z_neck + bay.droop + (bay.YB) * math.tan(ag) - far_droop
    out["saddle B"] = (zs - zB - abs(eps) * (2 * PILE_TOL_Z if band > PILE_TOL_Z else 0.0),) * 2 + (
        0.0,
    )
    a_seat = math.atan((zB - z_neck) / bay.YB)
    zl = lambda y: z_neck + y * math.tan(a_seat)
    s3, s7 = bay.sag[y3][sag_i], bay.sag[y7][sag_i]
    record("release", a_seat, zl, s3 + band + C_V, s7 + band + C_V)
    off = STRAP_BOTTOM + R_TUBE
    record("exit", a_seat, zl, s3 + band + C_V - off, s7 + band + C_V - off)
    return out, D(beta)


def evaluate(bay, gr, P, best):
    hi, lo, pit = {}, {}, {}
    for rise in bay.rise[:1] if best else bay.rise:
        for sag_i in (0,) if best else (0, 1):
            for eps in (-1, 1):
                out, _ = stages(bay, gr, P, rise, sag_i, eps, PILE_TOL_Z if best else Z_RANGE)
                sb = out.pop("saddle B")[0]
                hi.setdefault("saddle B", 9.0)
                hi["saddle B"] = min(hi["saddle B"], sb)
                for k, (h3, h7, rel) in out.items():
                    hi[k] = max(hi.get(k, -9), h3, h7)
                    lo[k] = min(lo.get(k, 9), h3, h7)
                    if k in ("hand-over", "engage"):
                        pit[k] = max(pit.get(k, 0), abs(rel))
    return hi, lo, pit


def binds(bay, delta, P, best):
    hi, lo, pit = evaluate(bay, Ground(bay, delta), P, best)
    out = []
    sb = hi.pop("saddle B")
    lo["saddle B clearance"] = sb
    if sb < 0:
        out.append((-sb, f"saddle B at engage (far end {1000 * sb:.0f} mm into it)"))
    for k, v in hi.items():
        if v > CR_HI + 1e-9:
            out.append((v - CR_HI, f"stroke top ({k}, {v:.3f} m)"))
    for k, v in lo.items():
        if k == "saddle B clearance":
            continue
        if v < CR_LO - 1e-9:
            out.append((CR_LO - v, f"stroke bottom ({k}, {v:.3f} m)"))
    for k, v in pit.items():
        if v > PITCH_MAX + 1e-9:
            out.append((R(v - PITCH_MAX), f"pitch ({k}, {v:.2f} deg)"))
    return out, hi, lo, pit


def limit(bay, sign, P, best, cap=8.0):
    """Largest crest (sign -1) or dip (+1) placeable at pile top P; None if flat fails."""
    ok = lambda d: not binds(bay, sign * d, P, best)[0]
    if not ok(0.0):
        return None
    if ok(cap):
        return cap
    lo, hi = 0.0, cap
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if ok(mid) else (lo, mid)
    return lo


if __name__ == "__main__":
    print(
        f"envelope: cradle {CR_LO:.3f}-{CR_HI:.3f} m, pitch +-{PITCH_MAX:.2f} deg (169 had +-3.00)"
    )
    for n in (9, 8):
        b = Bay(n)
        print(
            f"bay {n}: {b.L} m, holds {b.y3}/{b.y7} m from the plain end, neck rise {b.rise[0]:.2f}-{b.rise[1]:.2f} deg,"
            f" droop {b.droop_ang:.2f} deg"
        )
    print(
        "\n== R1: crest / dip at pile A each pile top and bay can place (deg), worst / best end of the ranges; what binds just past it =="
    )
    print("bay | pile top | crest worst | crest best | dip worst | dip best")
    rows = []
    for n in (9, 8):
        b = Bay(n)
        for P in (1.21, 1.47):
            r = []
            for sign in (-1, 1):
                for best in (False, True):
                    v = limit(b, sign, P, best)
                    why = (
                        "flat fails"
                        if v is None
                        else (
                            "cap"
                            if v >= 8.0
                            else "; ".join(
                                w
                                for _, w in sorted(
                                    binds(b, sign * (v + 0.01), P, best)[0], reverse=True
                                )
                            )
                        )
                    )
                    r.append(f"{'none' if v is None else f'{v:.2f}'} [{why}]")
            print(f"{n} | {P} | " + " | ".join(r))
    print("\n== The scene's points (task 254 flags): 169 at each crest / dip, both ends ==")
    for n in (9, 8):
        b = Bay(n)
        for P in (1.21, 1.47):
            for d in (-3.0, -2.0, -1.5, -1.0, -0.5, 0.75, 1.0, 1.42, 1.5, 2.0):
                for best in (False, True):
                    bad, hi, lo, pit = binds(b, -d, P, best)
                    sb = lo.pop("saddle B clearance")
                    print(
                        f"  bay {n} P {P} crest {d:+.2f} {'best ' if best else 'worst'}: top {max(hi.values()):.3f} ({max(hi, key=hi.get)}),"
                        f" bottom {min(lo.values()):.3f} ({min(lo, key=lo.get)}), pitch {max(pit.values()):.2f}, saddle B {1000 * sb:+.0f} mm -> "
                        f"{'ok' if not bad else '; '.join(w for _, w in sorted(bad, reverse=True))}"
                    )
