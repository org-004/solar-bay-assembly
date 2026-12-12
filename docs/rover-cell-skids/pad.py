#!/usr/bin/env python3
"""The pad's modulus as skid.py uses it, from what a plate on the bed reads (task 386).

skid.py rocks the whole skid on two springs, one a runner: K_PAD x the runner's flange (0.1278 m)
x its length (6.058 m), the runners 1.72 m apart (pad_compliance). What a crew can measure on a
levelled gravel bed is the deformation modulus under a 300 mm plate: Ev2 (DIN 18134, static, the
second loading) or Evd (TP BF-StB B 8.3 / ASTM E2835, a light weight deflectometer). This script
turns one into the other by elastic theory, the published basis of both readings:

  * the plate: DIN 18134 reads Ev = 1.5 r q / s, the rigid plate on an elastic half-space; so
    k(300 mm plate) = q / s = Ev / (1.5 x 0.15 m);
  * the runners: the settlement of a uniformly loaded rectangle on a layer of finite thickness
    (Steinbrenner 1934, as Bowles, Foundation Analysis and Design, 5th ed., eq. 5-16), summed over
    the layers (the bed, the ground under it) and over rectangles by superposition, averaged over
    the loaded area; the two runners loaded +q and -q (the skid rocking: each runner's far field
    cancels the other's), each runner either shimmed its whole length (skid.py's strip) or on
    n steel shim packs of length l at even spacing (the README's procedure: packs every <= 1 m);
  * the same sum under the 300 mm plate (a square of its area) gives the Ev the plate would read
    on that bed, so the ratio k(runners) / Ev holds for layered beds, not only uniform ground.

Poisson's ratio 0.3 (ours; it cancels on uniform ground, and moves a layered bed's ratio little: below). Bed and ground moduli
are cases, not claims: the plate's reading is what decides.

  python3 -I docs/rover-cell-skids/pad.py                       # the tables, markdown
  python3 -I docs/rover-cell-skids/pad.py --check docs/rover-cell-skids/README.md
"""

import argparse
import math
import sys

NU = 0.3
BF, L_SKID, D = 0.1278, 6.058, 1.72  # skid.py: W14x26 flange, runner length, runners at +-0.86 m
PLATE_R = 0.15  # DIN 18134 / TP BF-StB B 8.3 plate, 300 mm
INF = math.inf


def corner(u, v, h, e, nu):
    """Settlement per unit pressure at a corner of a |u| x |v| rectangle, layer from 0 to h."""
    u, v = abs(u), abs(v)
    if u < 1e-12 or v < 1e-12 or h <= 0:
        return 0.0
    b, l = min(u, v), max(u, v)
    m = l / b
    a = math.sqrt(m * m + 1)
    if math.isinf(h):
        i1, i2 = (m * math.log((1 + a) / m) + math.log(m + a)) / math.pi, 0.0
    else:
        n = h / b
        bb, c, d = math.sqrt(m * m + n * n), math.sqrt(m * m + n * n + 1), math.sqrt(1 + n * n)
        i1 = (
            m * math.log((1 + a) * bb / (m * (1 + c))) + math.log((m + a) * d / (m + c))
        ) / math.pi
        i2 = n / (2 * math.pi) * math.atan(m / (n * c))
    return b * (1 - nu * nu) / e * (i1 + (1 - 2 * nu) / (1 - nu) * i2)


def layered(u, v, layers, nu):
    """layers: [(depth of the layer's bottom m, modulus MPa)], the last may reach INF."""
    s, top = 0.0, 0.0
    for bottom, e in layers:
        s += corner(u, v, bottom, e, nu) - corner(u, v, top, e, nu)
        top = bottom
    return s


def at(x, y, rect, layers, nu):
    x1, x2, y1, y2 = rect

    def g(u, v):
        return math.copysign(1, u) * math.copysign(1, v) * layered(u, v, layers, nu)

    return g(x2 - x, y2 - y) - g(x1 - x, y2 - y) - g(x2 - x, y1 - y) + g(x1 - x, y1 - y)


def mean_under(loads, target, layers, nu, nx, ny):
    x1, x2, y1, y2 = target
    tot = 0.0
    for i in range(nx):
        for j in range(ny):
            x, y = x1 + (i + 0.5) * (x2 - x1) / nx, y1 + (j + 0.5) * (y2 - y1) / ny
            tot += sum(sign * at(x, y, r, layers, nu) for r, sign in loads)
    return tot / (nx * ny)


def k_rock(layers, packs=None, nu=NU):
    """MN/m3 over skid.py's strip (flange x length) for the skid rocking: +q on one runner, -q on
    the other; packs = (n, l): n shim packs of length l a runner, evenly spaced, the same total load."""
    if packs is None:
        a = (-BF / 2, BF / 2, -L_SKID / 2, L_SKID / 2)
        b = (D - BF / 2, D + BF / 2, -L_SKID / 2, L_SKID / 2)
        return 1.0 / mean_under([(a, 1), (b, -1)], a, layers, nu, 4, 60)
    n, l = packs
    ys = [-L_SKID / 2 + l / 2 + i * (L_SKID - l) / (n - 1) for i in range(n)]
    pa = [(-BF / 2, BF / 2, y - l / 2, y + l / 2) for y in ys]
    pb = [(D - BF / 2, D + BF / 2, y - l / 2, y + l / 2) for y in ys]
    loads = [(r, 1) for r in pa] + [(r, -1) for r in pb]
    s = sum(mean_under(loads, r, layers, nu, 3, 6) for r in pa) / n
    return (n * l / L_SKID) / s


def k_plate(layers, nu=NU):
    a = math.sqrt(math.pi) * PLATE_R / 2
    p = (-a, a, -a, a)
    return 1.0 / mean_under([(p, 1)], p, layers, nu, 10, 10)


def ev_read(layers, nu=NU):
    """What the 300 mm plate reads on these layers: the uniform ground's modulus it matches."""
    return k_plate(layers, nu) / k_plate([(INF, 1.0)], nu)


PACKS = [(7, 0.15), (7, 0.30)]
CASES = [  # (label, layers): bed thickness m and modulus MPa over the ground's modulus (cases, ours)
    ("ground alone, 45 MPa (ZTV E-StB formation minimum)", [(INF, 45.0)]),
    ("0.25 m at 150 on 30 (CD 225's weakest ground)", [(0.25, 150.0), (INF, 30.0)]),
    ("0.15 m at 200 on 45", [(0.15, 200.0), (INF, 45.0)]),
    ("0.30 m at 200 on 45", [(0.30, 200.0), (INF, 45.0)]),
    ("0.25 m at 300 on 45", [(0.25, 300.0), (INF, 45.0)]),
    ("0.15 m at 200 on 60", [(0.15, 200.0), (INF, 60.0)]),
    ("0.40 m at 300 on 30", [(0.40, 300.0), (INF, 30.0)]),
    ("0.30 m at 300 on 60", [(0.30, 300.0), (INF, 60.0)]),
]


def tables():
    hom = [(INF, 1.0)]
    kp = k_plate(hom)
    out = [
        "<!-- pad-386-uniform -->",
        "| Uniform ground, per MPa of its modulus | k, MN/m³ per MPa | over the 300 mm plate's |",
        "|---|---|---|",
        "| 300 mm plate, DIN 18134's Ev = 1.5 r q / s | %.3f | 1 |" % (1 / (1.5 * PLATE_R)),
        "| 300 mm plate, this sum (flexible, mean) | %.3f | %.3f |" % (kp, 1.0),
    ]
    for label, packs in [
        ("runners shimmed their whole length (skid.py's strip), rocking", None)
    ] + [("runners on %d shim packs of %.2f m, rocking" % p, p) for p in PACKS]:
        k = k_rock(hom, packs)
        out.append("| %s | %.3f | %.3f |" % (label, k, k / kp))
    lay = CASES[3][1]
    r = [k_rock(lay, PACKS[1], nu) / ev_read(lay, nu) for nu in (0.2, 0.3, 0.35)]
    out += [
        "",
        "<!-- pad-386-nu -->",
        "Poisson's ratio cancels on uniform ground; on %s, k on 7 packs of 0.30 m over Ev at 0.2 / 0.3 / 0.35: %.2f / %.2f / %.2f."
        % ((CASES[3][0],) + tuple(r)),
        "",
        "<!-- pad-386-layered -->",
        "| Bed over ground (modulus MPa) | 300 mm plate reads Ev, MN/m² | k shimmed whole length | k on 7 packs of 0.15 m | k on 7 packs of 0.30 m | k / Ev on 7 x 0.15 m |",
        "|---|---|---|---|---|---|",
    ]
    worst = [INF, INF]
    for label, lay in CASES:
        ev = ev_read(lay)
        ks = [k_rock(lay)] + [k_rock(lay, p) for p in PACKS]
        worst = [min(worst[0], ks[1] / ev), min(worst[1], ks[2] / ev)]
        out.append(
            "| %s | %.1f | %.0f | %.0f | %.0f | %.2f |" % ((label, ev) + tuple(ks) + (ks[1] / ev,))
        )
    out += [
        "",
        "<!-- pad-386-bound -->",
        "Least k / Ev over these beds, 7 packs a runner of 0.15 / 0.30 m: %.2f / %.2f; at the acceptance's Ev2 80 MN/m², k %.0f / %.0f MN/m³ (skid.py's design value: 100)."
        % (worst[0], worst[1], worst[0] * 80, worst[1] * 80),
    ]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", default=None, help="README whose tables must match")
    a = ap.parse_args()
    text = tables()
    if a.check:
        readme = open(a.check).read()
        missing = [blk for blk in text.split("\n\n") if blk.strip() not in readme]
        if missing:
            print(text)
            sys.exit(
                "README's pad tables differ from pad.py: %d of %d blocks"
                % (len(missing), len(text.split("\n\n")))
            )
        print("README pad tables: match")
        return
    print(text)


if __name__ == "__main__":
    main()
