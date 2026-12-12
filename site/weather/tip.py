"""Task 356's weather study (docs/site-weather/report.md, Appendix B), committed by task 358 unchanged
but for this header: the wind limits' arithmetic (tip, lift-off, a module on the arm, a crane).
Run: python3 -I site/weather/tip.py (no data); its output is the report's "tip.py output".

Wind on a rover carrying a 9-module bay: gust (10 m, 3 s) at which the tip ratio across falls to 1.33.
Stdlib only. Inputs from interfaces/rover_envelope.json (main b814f0b) unless marked ours."""

import math

g = 9.81
M_R, M_B = 1500 + 120, 450.0  # rover + drive max (327), bay at the grip (objectives) kg
TRACK = 1.10
B2 = TRACK / 2  # track (140)
SHIFT = 0.245  # side-shift toward the low side (140)
L, W = 10.616, 2.382  # bay plan (envelope 'bays')
A = L * W  # 25.29 m2 plan area
E = 0.25 * W  # centre of pressure off the tube axis, flat plate (quarter chord), ours
RHO = 1.2


def ratio(v10, cross, acc, zb, cn, h_r, z0=0.03):
    """tip ratio = restoring / overturning about the low (leeward) wheel line, each force counted on its own"""
    th = math.atan(cross)
    k = lambda z: (
        math.log(max(z, 0.2) / z0) / math.log(10 / z0)
    )  # log-law gust profile, open terrain (ours)
    qb = 0.5 * RHO * (v10 * k(zb)) ** 2
    qr = 0.5 * RHO * (v10 * k(0.45)) ** 2
    m = M_R + M_B
    restore = (
        m * g * math.cos(th) * B2 - M_B * g * math.cos(th) * SHIFT
    )  # bay shifted 0.245 m toward the low side
    over = (M_R * h_r + M_B * zb) * (g * math.sin(th) + acc)
    over += (
        cn * qb * A * (B2 - SHIFT + E)
    )  # uplift at the quarter chord on the windward side, lever to the low wheel line
    over += (
        qb * 2.0 * L * 0.20 * zb + qr * 1.2 * 5.2 * 0.5 * 0.45
    )  # edge drag of bay (Cd 2.0 x 0.20 m deep, ours), body side
    return restore / over if over > 0 else 99.0


# calibrate the rover's own CoG height so that the design case (15 % cross, 2 m/s2, no wind, cradle 2.145 m) gives 1.62 (run 140)
zb_entry = 2.145 + 0.062
lo, hi = 0.1, 2.0
for _ in range(60):
    mid = (lo + hi) / 2
    if ratio(0, 0.15, 2.0, zb_entry, 0, mid) > 1.62:
        lo = mid
    else:
        hi = mid
H_R = lo
print(f"rover CoG height calibrated to 1.62 at the design case: {H_R:.3f} m")


def limit(cross, acc, zb, cn):
    lo, hi = 0.0, 80.0
    if ratio(0, cross, acc, zb, cn, H_R) < 1.33:
        return 0.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if ratio(mid, cross, acc, zb, cn, H_R) > 1.33:
            lo = mid
        else:
            hi = mid
    return lo


print("case | cross | accel m/s2 | tube axis m | Cn | gust at 10 m for tip 1.33 (m/s)")
for name, c, a, z in [
    ("flat, standing at the pile", 0.0, 0.0, zb_entry),
    ("flat, driving (turn/brake 0.5)", 0.0, 0.5, 1.6),
    ("5 % cross, 0.5 m/s2", 0.05, 0.5, zb_entry),
    ("design case 15 %, 2 m/s2", 0.15, 2.0, zb_entry),
]:
    print(
        name,
        "|",
        c,
        "|",
        a,
        "|",
        round(z, 3),
        "|",
        " / ".join(f"Cn {cn}: {limit(c, a, z, cn):.1f}" for cn in (0.5, 1.0)),
    )
# setting: uplift on the released flat bay against its weight (before it is fastened), 0.9 G vs 1.5 W (AS/NZS 1170.0 style factors, ours)
for cn in (0.3, 0.5, 1.0):
    q = 0.9 * 410.3 * g / (1.5 * cn * A)
    print(
        f"bay lifts off its saddles at Cn {cn}: gust {math.sqrt(2 * q / RHO) / (math.log(1.6 / 0.03) / math.log(10 / 0.03)):.1f} m/s at 10 m (z 1.6 m)"
    )
# the module the cell's arm carries: wind force against its weight at 2 m
mod_A, mod_m = 2.382 * 1.134, 291.6 / 9  # parts.md: 291.60 kg of modules a bay of 9
for v in (8, 10, 12, 15, 20):
    vz = v * math.log(2 / 0.03) / math.log(10 / 0.03)
    F = 0.5 * RHO * vz**2 * mod_A * 1.2
    print(
        f"cell: gust {v} m/s at 10 m -> {vz:.1f} m/s at 2 m -> {F:.0f} N on a module = {F / (mod_m * g):.2f} of its weight"
    )
# crane (Liebherr, EN 13000 constant 1.2 m2/t): v_max = v_tab * sqrt(1.2 * m_H / A_W)
mH, AW = 0.45 + 0.15, A * 1.2
print(
    f"crane lifting one bay flat-on to the wind: {9.0 * math.sqrt(1.2 * mH / AW):.1f} m/s (v_tab 9.0), {11.2 * math.sqrt(1.2 * mH / AW):.1f} (v_tab 11.2)"
)
