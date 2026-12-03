"""Run 109: how a seated bay is fastened and its roll locked, and what it costs.

Every derived (der) figure of the run's report, from the published (pub) and
assumed (ours) inputs below. Stdlib only:  python3 -I docs/fastening/fastening.py
Output is committed beside it as fastening.out.
"""
import math

IN = 25.4e-3  # m
G = 9.81

# ---- inputs -----------------------------------------------------------------
R_RIM = 0.062          # m, tube outer radius, where run 104 measures the face gap (model)
L_OVERLAP = 0.100      # m, neck length (library field)
EI = 4.18e5            # N m^2, 124 x 3.0 tube (library field, der there)
BAY_KG = 410.3         # finished bay (library parts)
TUBE_KG = 95.16        # bare section (library parts)
CG_ABOVE_AXIS = 0.103  # m (run 100)
WIND_5MS = 112.0       # N m about the axis at 5 m/s (run 100)
FRICTION_ROLL = 75.0   # N m, open saddle (run 100)
GRADE = 0.15           # N-S slope (NX Horizon datasheet, library parts)
MU = 0.3               # steel on steel, ours (library field uses the same)
SADDLE_SHARE = 0.47    # share of the new bay on saddle B at release (run 104 baseline, re-run here)
SPAN_NEW = 10.0        # m, joint to the new bay's pile (pile 0.5 m before each neck; ours/run 104)
SPAN_PLACED = 10.0     # m, the placed bay's span to its pile A (same layout)
OVERHANG = 0.55        # m, pile A to the joint's mid-overlap (run 104 layout)
HOLD3_FROM_JOINT = 3.0  # m, cradle at hold_3 from the plain end (parts: straps every 1.144 m; der, rounded)

# run 104 model, re-run here (docs/fastening/run104_sweeps.txt, 20 draws each, seed 1):
TILT_DEG = {0.5: 0.312, 1.0: 0.617, 2.0: 1.229}     # median joint tilt at P8
SPREAD90 = {0.5: (0.343, 0.353), 1.0: (0.671, 0.694), 2.0: (1.317, 1.379)}  # mm median, max
INSERT_104 = {0.5: (99.5, 6.05), 1.0: (100.0, 5.91), 2.0: (100.0, 5.86)}  # run 104, 200 draws: success %, median s

# fasteners (pub)
MAGNALOK_HOLE = (0.531, 0.563)  # in, library field (run 089's reading)
MAGNALOK_BODY = 0.514           # in
BOM_HOLE = (0.546, 0.581)       # in, Huck BOM 1/2 in, Howmet BOM brochure p.4
BOM_BODY = (0.529, 0.544)       # in, column D of the same table
BOM_SHEAR_LB = 20150            # lb, minimum ultimate shear, 1/2 in BOM, same brochure
BOM_TENSILE_LB = 13000

# 2624 tool and 940 Powerig (pub, see report sources)
P2624_PULL_LB, P2624_AT_PSI = 30356, 6500   # pull capacity at pressure (Huck product release 1999)
P2624_STROKE_IN = 1.687                     # 2624 manual
POWERIG_940_IN3_MIN = 70.0                  # at 5,000 psi

# ours: robot handling around a rivet
T_APPROACH = 0.5   # s, bring the tool to the joint from its park on the machine
T_PRESENT = 1.0    # s, feed one rivet into its hole and slip the nose over the pintail
T_INDEX = 0.5      # s, move between holes round the tube
T_RETRACT = 0.3    # s
LOADED_STROKE_IN = 0.5  # in of the stroke at full pressure (bulb + collar swage); unknown
T_RETURN = 0.5     # s, tool return at low pressure; unknown


def p(*a):
    print(*a)


def allowance_mm(hole_in, body_in):
    """Two equal holes and one body: the holes may be offset by hole - body."""
    return (hole_in - body_in) * 25.4


def main():
    p("== Loads to hold before release (R1)")
    w = BAY_KG * G
    theta_g = math.atan(GRADE)
    pull_bay = w * math.sin(theta_g)
    pull_tube = TUBE_KG * G * math.sin(theta_g)
    p(f"axial pull on a {GRADE:.0%} grade: bare tube {pull_tube:.0f} N (spec's 140 N), finished bay {pull_bay:.0f} N")
    k_grav = w * CG_ABOVE_AXIS
    p(f"roll: wind {WIND_5MS:.0f} N m at 5 m/s; gravity, CG {CG_ABOVE_AXIS} m above axis: {k_grav:.0f} N m/rad "
      f"({k_grav * math.radians(1):.1f} N m per degree of play); saddle friction {FRICTION_ROLL:.0f} N m")
    for v in (5, 10, 15, 20):
        p(f"  wind torque at {v} m/s (scales with v^2): {WIND_5MS * (v / 5) ** 2:.0f} N m")
    # friction against axial pull, no fastener: V-saddle (90 deg) normal = share*W*sqrt2, joint share*W
    fric_ax = MU * (SADDLE_SHARE * math.sqrt(2) + (1 - SADDLE_SHARE)) * w * math.cos(theta_g)
    p(f"axial friction with nothing fastened, mu {MU} (ours): {fric_ax:.0f} N, x{fric_ax / pull_bay:.2f} of the bay's pull;"
      f" at mu 0.15: x{fric_ax / 2 / pull_bay:.2f}")

    p("\n== What each lock holds")
    bom_shear = BOM_SHEAR_LB * 4.448
    p(f"one 1/2 in BOM, ultimate shear {bom_shear / 1e3:.1f} kN: roll {bom_shear * R_RIM / 1e3:.2f} kN m "
      f"(x{bom_shear * R_RIM / WIND_5MS:.0f} the 5 m/s wind), axial {bom_shear / 1e3:.1f} kN (x{bom_shear / pull_bay:.0f})")
    pin_d = 0.010
    pin_shear = 0.6 * 500e6 * math.pi * pin_d ** 2 / 4  # 0.6 x UTS 500 MPa, ours
    v_pin = 5 * math.sqrt(pin_shear * R_RIM / WIND_5MS)
    p(f"spring latch pin, 10 mm steel, single shear {pin_shear / 1e3:.1f} kN (ours, 0.6 x 500 MPa): roll "
      f"{pin_shear * R_RIM / 1e3:.2f} kN m, holds to {v_pin:.0f} m/s of wind; axial {pin_shear / 1e3:.1f} kN")
    t_need = 2 * WIND_5MS
    clamp_n = t_need / (2 * MU * R_RIM)
    p(f"friction clamp at a bearing, two jaws, mu {MU}: {clamp_n / 1e3:.1f} kN clamp force for {t_need:.0f} N m "
      f"(2 x the 5 m/s wind); axial then {2 * MU * clamp_n / 1e3:.1f} kN")

    p("\n== Seconds to set one 1/2 in BOM by machine (der from pub tool data + ours handling)")
    area = P2624_PULL_LB / P2624_AT_PSI
    speed = POWERIG_940_IN3_MIN / 60 / area  # in/s under full pressure
    t_stroke_full = P2624_STROKE_IN / speed
    t_pull = LOADED_STROKE_IN / speed
    t_set = t_pull + T_RETURN
    p(f"2624 piston area {area:.2f} in^2; 940 at 5,000 psi: {speed:.3f} in/s = {speed * 25.4:.1f} mm/s; "
      f"full stroke {P2624_STROKE_IN} in at pressure {t_stroke_full:.1f} s (upper bound)")
    p(f"loaded stroke {LOADED_STROKE_IN} in (ours): pull {t_pull:.2f} s + return {T_RETURN} s = set {t_set:.2f} s")
    one = T_APPROACH + T_PRESENT + t_set + T_RETRACT
    p(f"one rivet before release: approach {T_APPROACH} + present {T_PRESENT} + set {t_set:.2f} + retract "
      f"{T_RETRACT} = {one:.1f} s  (plan's +2.0 s is the tool cycle alone)")
    t_set_hi = t_stroke_full * 0.5 + T_RETURN
    p(f"  range: set 2.0 s (Howmet 'as fast as 2 s', 5/8 in lockbolt) to {t_set_hi:.1f} s (half the stroke at pressure):"
      f" {T_APPROACH + T_PRESENT + 2.0 + T_RETRACT:.1f} to {T_APPROACH + T_PRESENT + t_set_hi + T_RETRACT:.1f} s")
    six = T_APPROACH + 6 * T_PRESENT + 6 * t_set + 5 * T_INDEX + T_RETRACT
    p(f"six rivets, one tool (all placed, then all set, as NX requires): {six:.1f} s; two tools: "
      f"{T_APPROACH + 3 * T_PRESENT + 3 * t_set + 2 * T_INDEX + T_RETRACT:.1f} s")
    two = T_APPROACH + 2 * T_PRESENT + 2 * t_set + T_INDEX + T_RETRACT
    p(f"two rivets, one tool: {two:.1f} s")

    p("\n== Hole allowance: the offset two holes may have and still pass one body (R2)")
    a_ml = allowance_mm(MAGNALOK_HOLE[0], MAGNALOK_BODY)
    a_ml_max = allowance_mm(MAGNALOK_HOLE[1], MAGNALOK_BODY)
    a_bom_w = allowance_mm(BOM_HOLE[0], BOM_BODY[1])
    a_bom_n = allowance_mm(sum(BOM_HOLE) / 2, sum(BOM_BODY) / 2)
    a_bom_b = allowance_mm(BOM_HOLE[1], BOM_BODY[0])
    p(f"Magna-Lok reading (library field): worst {a_ml:.2f} mm, largest holes {a_ml_max:.2f} mm")
    p(f"Huck BOM 1/2 in (what the NX manual names): worst {a_bom_w:.2f} mm, nominal {a_bom_n:.2f} mm, best {a_bom_b:.2f} mm")
    p(f"roll equivalent of the Magna-Lok worst at r {R_RIM * 1e3:.0f} mm: {math.degrees(a_ml * 1e-3 / R_RIM):.2f} deg")

    p("\n== Hole offset in a seated joint: face on the shoulder at the bottom (run 104, 120 of 120 measurements)")
    p("offset at a hole phi from the bottom: r*tilt*(1 - cos phi); 90 deg (sides) r*tilt, 180 deg (top) 2 r*tilt")
    factor = {}
    for c, t in TILT_DEG.items():
        th = math.radians(t)
        factor[c] = th / (c * 1e-3 / L_OVERLAP)
        rt = R_RIM * th * 1e3
        row = [rt * (1 - math.cos(math.radians(ph))) for ph in (0, 40, 45, 90, 120, 180)]
        p(f"c {c} mm: tilt {t:.3f} deg (= {factor[c]:.3f} c/L); offset mm at 0/40/45/90/120/180 deg: "
          + " / ".join(f"{x:.2f}" for x in row)
          + f"; 104's 90 deg median/max {SPREAD90[c][0]:.3f}/{SPREAD90[c][1]:.3f}")
    p("\n-- verdict per c (six rivets, holes where the NX pattern may put them):")
    pats = {"sides only (run 104's reading, 90 deg)": 90, "two rings of three, one at bottom (ours, worst 120 deg)": 120,
            "anywhere round (worst 180 deg)": 180, "bottom only, +-40 deg (proposed)": 40}
    for c, t in TILT_DEG.items():
        rt = R_RIM * math.radians(t) * 1e3
        for name, ph in pats.items():
            off = rt * (1 - math.cos(math.radians(ph)))
            if ph == 90:
                off = max(off, SPREAD90[c][1])  # the measured max
            verdict = lambda a: "yes" if off <= a else "no"
            p(f"c {c}: {name}: worst offset {off:.2f} mm -> Magna-Lok worst {a_ml:.2f}: {verdict(a_ml)} "
              f"(margin {a_ml - off:+.2f}); BOM nominal {a_bom_n:.2f}: {verdict(a_bom_n)}; BOM worst {a_bom_w:.2f}: {verdict(a_bom_w)}")

    p("\n-- largest c for which a pattern aligns when seated (tilt = 1.08 c/L, model)")
    f_mean = sum(factor.values()) / len(factor)
    for name, ph in pats.items():
        g = 1 - math.cos(math.radians(ph))
        for lab, a in (("Magna-Lok worst", a_ml), ("BOM nominal", a_bom_n), ("BOM worst", a_bom_w)):
            cmax = a * 1e-3 / (R_RIM * g * f_mean / L_OVERLAP) * 1e3
            p(f"  {name}, {lab}: c <= {cmax:.2f} mm")

    p("\n== What makes it possible, and its cost")
    k = EI / (SPAN_NEW / 3 + OVERHANG + SPAN_PLACED / 3)
    p(f"joint rotational stiffness, two bays pinned at their far piles (der): k = EI/(Ln/3 + a + Lp/3) = {k:.3g} N m/rad")
    for c, t in TILT_DEG.items():
        th = math.radians(t)
        rt = R_RIM * th * 1e3
        m_full = k * th
        # drift pins at both side holes push the plain end toward the shoulder; lever r about the bottom contact
        d_th_needed = max(0.0, (rt - a_ml) * 1e-3 / R_RIM)
        m_need = k * d_th_needed
        p(f"c {c}: moment to straighten fully {m_full:.0f} N m; side drift pins to reach Magna-Lok worst: "
          f"{m_need:.0f} N m -> {m_need / R_RIM / 1e3:.2f} kN total, {m_need / R_RIM / 2e3:.2f} kN per pin; "
          f"to align fully {m_full / R_RIM / 2e3:.2f} kN per side pin, or {m_full / (2 * R_RIM) / 1e3:.2f} kN on one top pin")
        taper, mu_pin = 0.10, 0.15  # ours: 1:10 taper on the drift, steel friction
        push = (m_full / R_RIM / 2) * (taper + mu_pin) / (1 - taper * mu_pin)
        p(f"       drift push for full alignment, 1:10 taper, mu {mu_pin}: {push / 1e3:.2f} kN per side pin")
        p(f"       machine holds the joint coaxial before release: {m_full / HOLD3_FROM_JOINT:.0f} N at hold_3 "
          f"(Z axis 6 kN, run 104); moment locked in by rivets set there {m_full:.0f} N m, bending "
          f"{m_full / (math.pi * (R_RIM - 0.0015) ** 2 * 0.003) / 1e6:.0f} MPa, per rivet (3 effective) "
          f"{m_full / (R_RIM * 3) / 1e3:.1f} kN of {bom_shear / 1e3:.0f} kN")
    drill_feed, drill_rpm, wall = 0.15e-3, 600, 0.006
    rate = drill_feed * drill_rpm / 60
    t_hole = (wall + 0.004) / rate
    p(f"match-drill after seating, 14 mm through 2 x 3 mm (feed {drill_feed * 1e3} mm/rev, {drill_rpm} rpm, ours): "
      f"{t_hole:.1f} s a hole, six {6 * t_hole:.0f} s, plus cold galvanizing (NX sprays every rivet already)")
    p(f"slotted plain-end holes for c 2 mm, top hole: slot {BOM_HOLE[0] * 25.4 + 2 * R_RIM * math.radians(TILT_DEG[2.0]) * 1e3:.1f} mm "
      f"long against a BOM head of {0.740 * 25.4:.1f} mm: a washer each (6 parts)")
    for c, (s, t) in INSERT_104.items():
        p(f"insertion at c {c} mm (run 104, 200 draws): {s} % success, median {t} s")
    bore = (116.47, 119.53)
    p(f"A500 plain-end bore {bore[0]}-{bore[1]} mm (library field): spread {bore[1] - bore[0]:.2f} mm of c unless the end is sized")


if __name__ == "__main__":
    main()
