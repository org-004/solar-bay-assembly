#!/usr/bin/env python3
"""Every derived figure of the fault-cause study (task 415). Standard library only.

    python3 -I docs/field-placement-fault-causes/derive.py

Inputs carry their basis: pub (published, linked in README.md), lib (the org's library or
`interfaces/rover_envelope.json`, with the run that set it), ours (an assumption, its reason in README.md).
"""
import math

G = 9.81
RHO = 1.20                       # kg/m3, air (ours, ISA near 20 C)
Z0 = 0.03                        # m, roughness of open ground (docs/site-weather, 356)
BAY_L, BAY_W = 10.616, 2.382     # m (lib: parts.md)
BAY_M = 410.0                    # kg, 9-module bay (lib: rover.md)
BAY_A = BAY_L * BAY_W            # m2
BAY_H = 1.8                      # m, height of the carried bay's plane at the hand-over (lib: cradle 1.48 + 0.19 + modules; ours rounded)
SIDE_DEPTH = 0.20                # m, tube 124 + rail + module frame seen edge-on (ours)
CD_SIDE = 2.0                    # drag coefficient of the edge-on bay (ours; flat plate broadside ~2)
CN = (0.3, 1.0)                  # normal-force coefficient of the flat bay in gusty cross-flow (ours; 356 used 0.3-1.0)
CP_OFFSET = 0.25 * BAY_W         # m, centre of pressure at the quarter chord, off the tube's axis (ours; thin-plate theory)
EI = 4.18e5                      # N m2, tube 124 x 3.0 (lib: field.md)
OVERHANG = 3.02                  # m, hold_3 to the bay's end (lib: rover.md, masts at Y 3.020 / 7.596)
W_BAY = BAY_M * G
CRADLE_Z_LIMIT = 3000.0          # N (lib: placement.md, limits)
Z_TIGHTEST = 2996.0              # N, tightest Z6 peak over the ten sweeps (lib: program.md)
MAST_K = {"hand-over (206/640/2,167 kN/m)": (206e3, 640e3, 2167e3),
          "entry, mast at 2.0 m (25/85/340 kN/m)": (25e3, 85e3, 340e3)}   # lib: rover.md (235)
ROVER_LADEN = 2855.4             # kg (lib: rover-speed.md, 379)
TRACK = 1.10                     # m (lib)
CLEARANCE = 0.20                 # m, body above ground (lib: rover.md, 140)
WHEEL_R = 0.364                  # m, AF302 OD 728 (lib)
GUSTS = (8, 10, 12, 15)          # m/s at 10 m


def at(z):
    """Log-law ratio of wind at z to wind at 10 m."""
    return math.log(z / Z0) / math.log(10 / Z0)


def q(v10, z=BAY_H):
    v = v10 * at(z)
    return 0.5 * RHO * v * v


def gust_for_force(force, area_coeff, z=BAY_H):
    """Gust at 10 m whose dynamic pressure at z times area_coeff gives force."""
    qq = force / area_coeff
    return math.sqrt(2 * qq / RHO) / at(z)


def wind():
    print("== Wind on the carried bay (R3 #1) ==")
    print(f"bay {BAY_A:.2f} m2, weight {W_BAY:.0f} N; wind at {BAY_H} m = {at(BAY_H):.3f} x wind at 10 m")
    side = BAY_L * SIDE_DEPTH * CD_SIDE
    for v in GUSTS:
        qq = q(v)
        lift = [qq * BAY_A * c for c in CN]
        roll = [f * CP_OFFSET for f in lift]
        drag = qq * side
        w = [f / BAY_L for f in lift]
        tip = [wi * OVERHANG ** 4 / (8 * EI) * 1e3 for wi in w]
        print(f"gust {v:>2} m/s: q {qq:5.1f} Pa | vertical {lift[0]:5.0f}-{lift[1]:5.0f} N "
              f"({lift[0]/W_BAY:.2f}-{lift[1]/W_BAY:.2f} W), per cradle {lift[0]/2:4.0f}-{lift[1]/2:4.0f} N | "
              f"roll {roll[0]:4.0f}-{roll[1]:4.0f} N m | across drag {drag:4.0f} N | "
              f"end of 3.02 m overhang moves {tip[0]:.2f}-{tip[1]:.2f} mm")
        for name, ks in MAST_K.items():
            d = [drag / 2 / k * 1e3 for k in ks]
            print(f"      across drag per mast {drag/2:4.0f} N -> {d[0]:.2f}/{d[1]:.2f}/{d[2]:.2f} mm at {name}")
    static = W_BAY / 2
    head = CRADLE_Z_LIMIT - static
    print(f"cradle Z: static {static:.0f} N a cradle, limit {CRADLE_Z_LIMIT:.0f}: static headroom {head:.0f} N; "
          f"tightest dynamic peak {Z_TIGHTEST:.0f} N leaves {CRADLE_Z_LIMIT - Z_TIGHTEST:.0f} N")
    for c in CN:
        g_head = gust_for_force(2 * head, BAY_A * c)
        g_100 = gust_for_force(2 * 100.0, BAY_A * c)
        print(f"  Cn {c}: per-cradle wind load reaches the static headroom at a {g_head:.1f} m/s gust, 100 N at {g_100:.1f} m/s")
    for c in CN:
        print(f"  Cn {c}: released bay lifts off (vertical = weight) at a {gust_for_force(W_BAY, BAY_A * c):.1f} m/s gust")
    # Joint capture vs end motion (lib: field.md error budget): bare +-0.5 mm, lead-in +-3.5 mm
    for c in CN:
        for cap in (0.5, 3.5):
            # end motion is linear in q: find q where tip = cap
            w_needed = cap / 1e3 * 8 * EI / OVERHANG ** 4
            g = gust_for_force(w_needed * BAY_L, BAY_A * c)
            print(f"  Cn {c}: the end moves {cap} mm (the joint's capture) at a {g:.1f} m/s gust (beam alone, grips rigid)")
    # Wheel lift on flat ground, crosswind: windward wheels unload when
    # lift*(t/2 + e) + drag*h = W_rover*t/2
    W = ROVER_LADEN * G
    for c in CN:
        lever = BAY_A * c * (TRACK / 2 + CP_OFFSET) + side * BAY_H
        qq = W * TRACK / 2 / lever
        v = math.sqrt(2 * qq / RHO) / at(BAY_H)
        print(f"  Cn {c}: windward wheels of the laden rover lift on flat ground at a {v:.1f} m/s gust")
    print("Site record (356, Wagga Wagga, all hours 2015-2024): gust > 8 / 10 / 12 / 15 m/s in 33.2 / 17.6 / 7.7 / 1.8 % of hours")
    print(f"  so under a 12 m/s stop rule the rover works in 8-12 m/s gusts {33.2 - 7.7:.1f} % of hours, 10-12 m/s {17.6 - 7.7:.1f} %")


def ruts():
    print("\n== Ruts from the rover's own traffic (R3 #2) ==")
    # Abebe multi-pass: S_n = S_1 * n**(1/a), a 1.83-2.51 fitted on soft soil (Wijekoon et al. 2012)
    bays_per_tracker = 76 / 9           # NX tracker of 76 modules (lib: field.md, 416), 9-module bays
    passes = 2 * 2 * bays_per_tracker   # two rows an aisle, in and out (ours: one path)
    print(f"passes at an aisle's mouth: 2 rows x {bays_per_tracker:.1f} bays x in+out = {passes:.0f}")
    for a in (1.83, 2.51):
        f = passes ** (1 / a)
        print(f"  a {a}: rut after {passes:.0f} passes = {f:.2f} x first-pass rut; "
              f"the body (clearance {CLEARANCE*1e3:.0f} mm) grounds on the crown at a first-pass rut of {CLEARANCE/f*1e3:.0f} mm")
        for s1 in (10, 20, 30):
            print(f"     first pass {s1} mm -> {s1*f:.0f} mm")
    for r in (25, 50, 100):
        print(f"  one track in a {r} mm rut: rover roll {math.degrees(math.atan(r/1e3/TRACK)):.2f} deg (the scene draws none)")


def trench():
    print("\n== Open or soft trench across the aisle ==")
    for w in (0.30, 0.45, 0.60):
        drop = WHEEL_R - math.sqrt(WHEEL_R ** 2 - (w / 2) ** 2)
        print(f"  gap {w:.2f} m: the 728 mm wheel drops {drop*1e3:.0f} mm (strut travel 100 mm; 365's design pothole 100 mm)")


def piles():
    print("\n== Piles as built ==")
    for reveal in (1.21, 1.47):
        for lean, name in ((3.0, "N-S (along) 3 deg"), (1.5, "E-W (across) 1.5 deg")):
            print(f"  reveal {reveal} m, Trina plumb {name}: top moves {reveal*math.tan(math.radians(lean))*1e3:.0f} mm "
                  f"(scene draws +-50 along, +-15 across)")
    print("  Trimble customer case: 6 of 244 piles adjusted = %.1f %%" % (600 / 244))


def tube():
    print("\n== The tube: ovality, bore, bow, heat ==")
    od, wall, neck = 124.0, 3.0, 117.0
    bore = od - 2 * wall
    o = 0.02 * od
    print(f"  EN 10219-2 out-of-round 2 % of {od} mm = {o:.2f} mm; least bore {bore - o/2:.2f} mm vs neck {neck} mm "
          f"(clearance {bore - neck:.2f} -> {bore - o/2 - neck:+.2f} mm)")
    print("  A500 bore range 116.47-119.53 mm (lib: field.md) vs neck 117: clearance %.2f to %.2f mm" % (116.47 - neck, 119.53 - neck))
    for bow in (5.5, 11.05, 22.1):
        slope = math.degrees(4 * bow / 1e3 / BAY_L)
        s_grip = (7.596 - 3.020) / 2
        off = bow * (1 - (2 * s_grip / BAY_L) ** 2)
        print(f"  bow {bow} mm over {BAY_L} m: end angle {slope:.2f} deg (joint 0.57 deg at c 1 mm), "
              f"end {off:.1f} mm off the line through the grips")
    for dt in (2, 5):
        k = 12e-6 * dt / 0.124
        print(f"  sun on one side, dT {dt} K: end angle {math.degrees(k * BAY_L / 2):.2f} deg")


if __name__ == "__main__":
    wind()
    ruts()
    trench()
    piles()
    tube()
