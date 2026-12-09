#!/usr/bin/env python3
"""Lever 1's gripper (task 402, R2): run 392's light pair gripper, its mass by part with a basis,
the loaded pair's mass and inertia by the planner's rule, and its first bending mode under the pair.

  python3 -I docs/rover-cell-module-seconds/gripper.py      (from the repository's root)

Inertia: the planner's model spreads a tool's mass_kg over its layout boxes by volume
(layout/layout_model.h); the modules are 32.4 kg, 2.382 x 1.134 x 0.030 m (published, parts.md)
at tool y +/-0.572, 0.315 m from the flange (run 392's method, which reproduces line L's 95.1).

Bending mode (method): the beam is two 80/20 1530 bars laid flat (the layout's beam box is 40 mm
deep), each half a cantilever from the standoff's face (0.08 m from the axis) to its frame's
centre (0.572 m), L = 0.492 m, k = 2 x 3 E I / L^3 (weak axis); the tip mass is the frame, its
cups and its module, plus 0.236 of the beam's own mass over L (Rayleigh). Standoff, flange and
adapter taken as rigid (they make the true mode lower). The frame's own first mode (three 1.2 m
members cantilevered 0.5 m each side of the beam, the half-module spread on them) is given too.
The planner's moves rise in jerk over jerk_rise_s 0.1 s and settle in settle_s 0.3 s
(the plans' figures), so their content falls off above 1 / 0.1 s = 10 Hz: a mode above it is not
excited; the residual a ramp of 0.1 s leaves at f is |sin(pi f T) / (pi f T)| of the static
deflection under the move's acceleration.
"""
import math

LIGHT = [  # run 392, branch org/392-find-a-lighter-way-to-set (1fdb78c), docs/rover-cell-module-station
    ("frames, 2 x 4.8 m of 80/20 1530 at 3.60 kg/m", 34.6, "derived"),
    ("cups, hoses, manifold, 2 frames", 4.0, "ours"),
    ("beam, 2 x 1.444 m of 80/20 1530", 10.4, "derived"),
    ("spreading slide, 40 mm", 4.0, "ours"),
    ("flange adapter and standoff", 5.0, "ours"),
]
BOXES = [  # line N's pair_gripper boxes (size, pos), rover_cell/layouts/rover_cell_line_n.json
    ((0.16, 0.16, 0.2), (0.0, 0.0, 0.1)), ((0.2, 1.444, 0.04), (0.0, 0.0, 0.22)),
    ((1.2, 0.6, 0.04), (0.0, -0.572, 0.26)), ((1.0, 0.44, 0.018), (0.0, -0.572, 0.289)),
    ((1.2, 0.6, 0.04), (0.0, 0.572, 0.26)), ((1.0, 0.44, 0.018), (0.0, 0.572, 0.289))]
MODULE_KG, MODULE = 32.4, (2.382, 1.134, 0.030)
PITCH, MODULE_Z = 0.572, 0.315
E = 69.0e9              # 6063-T6, published (80/20's alloy; ASM handbook value)
I_WEAK = 0.4824 * 0.0254 ** 4   # 1530, in^4 -> m^4, published (8020.net, 1530)
I_STRONG = 1.8042 * 0.0254 ** 4
KG_M = 3.60             # 1530, kg/m (2.42 lb/ft, zoro, run 392)
JERK_RISE_S, ACCEL = 0.1, 6.2   # the plans' jerk_rise_s; KR 210's top joint acceleration as m/s2 at the tool (planner.md)


def load(gripper_kg):
    """(kg, Iz about the flange axis kg m2) of the loaded pair."""
    vols = [s[0] * s[1] * s[2] for s, _ in BOXES]
    parts = [(gripper_kg * v / sum(vols), s, p) for v, (s, p) in zip(vols, BOXES)]
    parts += [(MODULE_KG, MODULE, (0.0, y, MODULE_Z)) for y in (-PITCH, PITCH)]
    m = sum(p[0] for p in parts)
    iz = sum(k * ((s[0] ** 2 + s[1] ** 2) / 12.0 + p[0] ** 2 + p[1] ** 2) for k, s, p in parts)
    return m, iz


def mode():
    L = PITCH - 0.08
    frame = LIGHT[0][1] / 2 + LIGHT[1][1] / 2 + MODULE_KG
    m = frame + 0.236 * 2 * KG_M * L
    out = []
    for name, i in (("weak axis (as laid in the layout)", I_WEAK), ("strong axis (on edge)", I_STRONG)):
        k = 2 * 3 * E * i / L ** 3
        f = math.sqrt(k / m) / (2 * math.pi)
        x = math.pi * f * JERK_RISE_S
        out.append((name, k, m, f, m * ACCEL / k, abs(math.sin(x) / x)))
    # The frame: three 1.2 m members, each half a 0.5 m cantilever carrying its share.
    lf = 0.5
    per_m = (MODULE_KG / 2 + LIGHT[1][1] / 4 + LIGHT[0][1] / 4) / lf / 3
    f_frame = 1.875 ** 2 / (2 * math.pi) * math.sqrt(E * I_WEAK / (per_m * lf ** 4))
    return out, f_frame


def main():
    print("| Light pair gripper part | kg | basis |\n|---|---|---|")
    for n, kg, b in LIGHT:
        print("| %s | %.1f | %s |" % (n, kg, b))
    print("| **total** | **%.1f** | derived 45.0, ours 13.0 |" % sum(p[1] for p in LIGHT))
    print()
    print("| Loaded pair | kg | Iz about the flange axis, kg m2 |\n|---|---|---|")
    for label, g in (("line N's 90 kg gripper", 90.0), ("light gripper %.1f kg" % sum(p[1] for p in LIGHT), sum(p[1] for p in LIGHT))):
        m, iz = load(g)
        print("| %s | %.1f | %.1f |" % (label, m, iz))
    print()
    out, f_frame = mode()
    print("| First bending mode under the pair | k, N/m | moving kg | f1, Hz | static deflection at %.1f m/s2, mm | residual of a %.1f s jerk rise |" % (ACCEL, JERK_RISE_S))
    print("|---|---|---|---|---|---|")
    for name, k, m, f, d, r in out:
        print("| beam, %s | %.0f | %.1f | %.1f | %.2f | %.3f |" % (name, k, m, f, d * 1000, r))
    print("| frame, its own (three 1.2 m members, weak axis) | | | %.1f | | |" % f_frame)
    print()
    f1 = out[0][3]
    print("f1 %.1f Hz against %.1f Hz excited (1 / jerk_rise_s): %s" % (
        f1, 1 / JERK_RISE_S, "above" if f1 > 1 / JERK_RISE_S else "BELOW"))


if __name__ == "__main__":
    main()
