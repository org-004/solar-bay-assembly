"""Run 112: the fewest seconds to fasten a seated bay before release.

Route 1, a spring latch in the joint's bottom hole; route 2, run 109's single rivet overlapped
with P6/P7. Every derived (der) figure of the run's report, from published (pub), assumed
(ours) and simulated inputs. Stdlib only:  python3 -I docs/fastening/latch.py
Output is committed beside it as latch.out. Run 109's figures: fastening.py on
org/109-how-a-seated-bay-is.
"""
import math

IN = 25.4  # mm

# ---- joint and loads (library field/placement; runs 100, 104, 108, 109) ------------------------
R = 62.0                      # mm, tube outer radius (model, run 109)
WALL = 3.0                    # mm, plain end and neck wall (model; pub range 2.2-4)
C = 1.0                       # mm, diametral clearance (ours, design c, run 109)
LEAD_IN_W = 3.0               # mm, neck lead-in radial width (ours, run 108 model)
LEAD_IN_HALF = 30.0           # deg, its half angle (ours, joint_model.h kLeadInHalfAngle)
HOLE = (0.546 * IN, 0.581 * IN)        # mm, BOM 1/2 in hole (pub, Howmet BOM brochure p.4, via 109)
BOM_BODY = (0.529 * IN, 0.544 * IN)    # mm, BOM body (pub, same)
WIND_5 = 112.0                # N m about the axis at 5 m/s (der, run 100)
K_GRAV = 415.0                # N m/rad, gravity unstable term (der, run 109)
FRIC_ROLL = 75.0              # N m, open saddle (der, run 100)
AXIAL_PULL = 597.0            # N, bay on a 15 % grade (der, run 109)
INSERT_LIMIT = 1500.0         # N, kInsertForce (ours, run 104)
FU_A500 = 400.0               # MPa, A500 grade B ultimate (pub, 58 ksi)
DRIFT_PULL = 3.0              # mm, what a tapered drift pin pulls (library field, ~)

# ---- this run's 200 draws (placement_sweep --sweep 200 --each, seed 1, c 1, lead-in 3, shaped,
# with the LATCH_DIAG diagnostic; run 108's model at 41986be). Summary in latch_sweep.txt.
SIM = dict(
    p6_axial_max=0.110,      # mm, bottom-hole pair axial offset at the end of P6 (max |.|)
    p6_roll_max=0.048,       # deg, roll at the end of P6 (max |.|)
    p7_axial_move=0.113,     # mm, the pair's axial movement from end of P6 to release (max)
    p7_roll_move=0.055,      # deg, roll movement in the same span (max)
    rel_axial_max=0.032,     # mm, at release
    rel_roll_max=0.032,      # deg, at release
    shoulder_peak=1391.0,    # N, net axial, P6.1 (shoulder), max over draws (= run 108)
    cam_axial_max=904.0,     # N, net axial with the face 40-60 mm from the shoulder, max (median 460)
    p6_min=1.532, p7_min=1.002,  # s, shortest P6 and P7 over draws (medians 1.721, 1.286)
)

# ---- the latch (route 1) -----------------------------------------------------------------------
PIN_D = 12.0                  # mm, hardened pin (pub size: Kipp K0338.x412, D 12, M20x1.5)
PIN_TIP = 8.0                 # mm, tip after a 45 deg chamfer (ours)
SPRING_PRE, SPRING_END, STROKE = 45.0, 110.0, 10.0   # N, N, mm (pub: GN 617-10-A; Kipp 12 not read)
MU = 0.3                      # steel on galvanized steel (ours, as 109)
MU_GUIDE = 0.3                # pin in its guide (ours)
PIN_MASS = 0.060              # kg, pin + knob moving (ours)
SHEAR_UTS = 500.0             # MPa, pin steel, shear at 0.6 UTS (ours, as 109; hardened is more)
OMEGA = 2.0                   # safety factor on bearing/shear (ours, AISC-like)
LATCH_PRICE = (80.79, 113.11)  # $, Kipp K0338.03412 (pub, GoVets, single piece)
BAND_PRICE = 20.0             # $, toggle band + saddle (ours)
REUSES = 100                  # cycles a latch survives (ours)
LOSS = 0.02                   # latches lost per bay (ours)
CAMERA_LAT, CAMERA_DT = 0.020, 0.010   # s (ours, run 104: 100 Hz, 20 ms)

# cell fit, arm (ours, sized from library mechanisms: FP-5 1 m on Z 0.81 s)
CELL = dict(pick=1.0, move=1.0, locate_pin=1.5, close_band=1.0, retract=0.8)
# crew (ours)
CREW_REMOVE = dict(pull_knob=2.0, open_toggle=2.0, lift_and_bin=4.0, walk_margin=2.0)
CREW_RIVET = 15.0             # s, one more 1/2 in BOM by hand tool (ours; the 6th, before set by the machine)

# ---- the rivet overlapped (route 2), run 109's pieces -----------------------------------------
T_APPROACH, T_PRESENT, T_RETRACT = 0.5, 1.0, 0.3   # s (ours, run 109)
PULL_940, RETURN_940 = 2.0, 0.5                    # s (der/ours, run 109: 0.5 in at 6.3 mm/s + return)
AREA_2624 = 30356 / 6500                           # in^2 (pub, Huck release, via 109)
LOADED_STROKE = 0.5                                # in (ours, run 109; no published BOM pintail travel)
Q_940 = 0.3 * 231.0                                # in^3/min at 5,000 psi (pub, Huck HK604: .3 gpm/circuit)
Q_918 = 2.0 * 231.0                                # in^3/min per tool (pub, Huck 918/918-5: 2 gpm; pressure not paired)
P_PULL = 5700.0                                    # psi, factory pull setting (pub, HK604: 5,400-5,700)


def p(*a):
    print(*a)


def main():
    import sys
    s = SIM
    p("== Route 1: spring latch, external, on the new bay's plain end, pin up into the placed neck's bottom hole")
    h_lo, h_hi = HOLE
    h_nom = sum(HOLE) / 2
    p(f"hole {h_lo:.2f}-{h_hi:.2f} mm (pub); pin {PIN_D} mm (pub size), tip {PIN_TIP} mm (ours)")

    p("\n-- projection and engagement depth (der)")
    # pin tip must land on the neck's lead-in cone, not its end face: p <= w + c/2 - delta, delta <= c/2
    proj = LEAD_IN_W
    p(f"free projection into the plain end's bore <= w + c/2 - delta = {LEAD_IN_W} + {C / 2} - {C / 2} = {proj:.1f} mm")
    for c in (0.5, 1.0, 2.0, 2.5):
        p(f"  c {c} mm: in P6 (coaxial, bottom gap c/2) {proj - c / 2:.1f} mm into the neck wall; "
          f"seated (bottom gap c) {proj - c:.1f} mm of {WALL:.0f}")

    p("\n-- engagement window at the end of P6 (der): the pin's body enters both holes if their offset <= h - d")
    for lab, h in (("worst holes", h_lo), ("nominal", h_nom), ("largest", h_hi)):
        w = h - PIN_D
        p(f"  {lab}: window {w:.2f} mm = roll {math.degrees(w / R):.2f} deg")
    p(f"  a BOM body (109: worst {h_lo - BOM_BODY[1]:.2f}, nominal {h_nom - sum(BOM_BODY) / 2:.2f} mm) passes only where "
      f"the latch has {BOM_BODY[0] - PIN_D:.2f}-{BOM_BODY[1] - PIN_D:.2f} mm more: wherever a rivet goes in, the latch engages")
    circ = R * math.radians(s['p6_roll_max'])
    off = math.hypot(s['p6_axial_max'], circ)
    p(f"  simulated at the end of P6 (200 draws): axial {s['p6_axial_max']:.3f} mm, roll {s['p6_roll_max']:.3f} deg "
      f"= {circ:.3f} mm; combined {off:.3f} mm -> margin {h_lo - PIN_D - off:.2f} mm (worst holes)")
    p(f"  during P7 the pair moves {s['p7_axial_move']:.3f} mm axially and {s['p7_roll_move']:.3f} deg "
      f"({R * math.radians(s['p7_roll_move']):.3f} mm): inside the play, the pin is not loaded")
    p(f"  tip capture (h - tip)/2 = {(h_lo - PIN_TIP) / 2:.2f} mm: the pin starts to enter this far before the shoulder")

    p("\n-- force added to insertion (der)")
    k_spring = (SPRING_END - SPRING_PRE) / STROKE
    f_dep = SPRING_PRE + k_spring * proj
    a = math.radians(LEAD_IN_HALF)
    k = (math.tan(a) + MU) / (1 - MU * math.tan(a))
    f_cam = k * f_dep / (1 - k * MU_GUIDE)
    f_slide = MU * f_dep
    p(f"spring {SPRING_PRE:.0f}-{SPRING_END:.0f} N over {STROKE:.0f} mm (pub): {k_spring:.1f} N/mm; depressed {proj:.0f} mm: {f_dep:.1f} N")
    p(f"cam on the 30 deg lead-in, mu {MU}, guide mu {MU_GUIDE}: axial {f_cam:.0f} N while the neck's tip passes the pin "
      f"(face 40-60 mm from the shoulder for a hole mid-overlap)")
    p(f"  sim net axial there (200 draws, max): {s['cam_axial_max']:.0f} N -> {s['cam_axial_max'] + f_cam:.0f} N of "
      f"{INSERT_LIMIT:.0f} (margin {INSERT_LIMIT - s['cam_axial_max'] - f_cam:.0f} N)")
    p(f"sliding on the neck afterwards: {f_slide:.0f} N; at the shoulder (P6.1 peak {s['shoulder_peak']:.0f} N) the pin "
      f"is normally already in the hole (0 N, its chamfer pulls toward seat); worst, still sliding: "
      f"{s['shoulder_peak'] + f_slide:.0f} N of {INSERT_LIMIT:.0f} (margin {INSERT_LIMIT - s['shoulder_peak'] - f_slide:.0f} N)")
    t_snap = math.sqrt(2 * proj * 1e-3 * PIN_MASS / SPRING_PRE)
    p(f"snap: {proj:.0f} mm under {SPRING_PRE:.0f} N with {PIN_MASS * 1e3:.0f} g moving: {t_snap * 1e3:.1f} ms")

    p("\n-- what it holds (der)")
    area = math.pi * PIN_D ** 2 / 4
    shear = 0.6 * SHEAR_UTS * area / 1e3
    eng = proj - C
    bear_neck = 2.4 * PIN_D * eng * FU_A500 / 1e3
    bear_plain = 2.4 * PIN_D * WALL * FU_A500 / 1e3
    rn = min(shear, bear_neck, bear_plain)
    allow = rn / OMEGA
    p(f"pin shear {shear:.1f} kN; bearing 2.4 d t Fu: neck at {eng:.1f} mm engagement {bear_neck:.1f} kN, "
      f"plain end {bear_plain:.1f} kN -> nominal {rn:.1f} kN, allowable (/{OMEGA:.0f}) {allow:.1f} kN")
    lever = WALL / 2 + C + eng / 2
    sig = allow * 1e3 * lever / (math.pi * PIN_D ** 3 / 32)
    p(f"pin bending at the allowable, lever {lever:.1f} mm: {sig:.0f} MPa")
    play = (h_lo - PIN_D, h_hi - PIN_D)
    th = (play[0] / R, play[1] / R)
    p(f"play after engagement +-{play[0]:.2f} to +-{play[1]:.2f} mm = +-{math.degrees(th[0]):.2f} to "
      f"+-{math.degrees(th[1]):.2f} deg; gravity at the play's end {K_GRAV * th[1]:.0f} N m (415 N m/rad)")
    p(f"  play against a drift pin's ~{DRIFT_PULL:.0f} mm pull for the crew's other holes: margin {DRIFT_PULL - play[1]:.2f} mm (largest holes)")
    for lab, f in (("nominal", rn), ("allowable", allow)):
        m_roll = f * R  # N m (kN * mm)
        m_wind = m_roll - K_GRAV * th[1]
        v = 5 * math.sqrt(m_wind / WIND_5)
        p(f"  roll {lab}: {m_roll:.0f} N m -> wind to {v:.1f} m/s (wind ~ v^2, 112 N m at 5 m/s; less "
          f"gravity at full play, saddle friction {FRIC_ROLL:.0f} N m not counted); axial {f:.1f} kN = x{f * 1e3 / AXIAL_PULL:.0f} the 597 N pull")
    p(f"  roll x{allow * R / WIND_5:.1f} the 5 m/s wind at the allowable")

    p("\n-- seconds before release (der)")
    t_check = CAMERA_LAT + CAMERA_DT
    p(f"snap {t_snap * 1e3:.1f} ms inside P6; check the knob's drop on the joint camera {t_check:.2f} s, run inside P7 "
      f"(shortest P7 over draws {s['p7_min']:.3f} s) -> 0.00 s on the critical path; {t_check:.2f} s if the check must follow P7")

    p("\n-- costs outside the measure (R2)")
    cell = sum(CELL.values())
    p(f"cell, arm fits it: {' + '.join(f'{k} {v}' for k, v in CELL.items())} = {cell:.1f} s per bay (ours)")
    for price in LATCH_PRICE:
        unit = price + BAND_PRICE
        p(f"  latch ${price:.2f} + band ${BAND_PRICE:.0f} = ${unit:.0f}; per bay over {REUSES} uses with {LOSS:.0%} lost: "
          f"${unit / REUSES + LOSS * unit:.2f}; single-use ${unit:.0f}")
    rem = sum(CREW_REMOVE.values())
    p(f"crew removes it: {rem:.0f} s; then sets the freed bottom hole's BOM (the 6th): +{CREW_RIVET:.0f} s; "
      f"together +{rem + CREW_RIVET:.0f} s per bay against 1,629-3,656 man-s a tube today: "
      f"{(rem + CREW_RIVET) / 3656:.1%}-{(rem + CREW_RIVET) / 1629:.1%}")

    p("\n== Route 2: run 109's rivet overlapped")
    speed_940 = Q_940 / 60 / AREA_2624
    speed_918 = Q_918 / 60 / AREA_2624
    pull_940 = LOADED_STROKE / speed_940
    pull_918 = LOADED_STROKE / speed_918
    p(f"2624 area {AREA_2624:.2f} in^2; 940 {Q_940:.0f} in^3/min at 5,000 psi -> {speed_940:.3f} in/s, pull "
      f"{pull_940:.2f} s (109: {PULL_940})")
    p(f"918 {Q_918:.0f} in^3/min per tool (if at pull pressure; not published) -> {speed_918:.2f} in/s, pull {pull_918:.2f} s;"
      f" hydraulic power {Q_918 / 231 * P_PULL / 1714 * 0.7457:.1f} kW at {P_PULL:.0f} psi")
    rows = [
        ("approach", T_APPROACH, "no", "P6", s['p6_min']),
        ("present", T_PRESENT, "holes aligned axially (end of P6), not seated", "P7", s['p7_min']),
        ("set: pull to pintail break", PULL_940, "yes: the bulb clamps the seated stack", None, 0),
        ("set: tool return", RETURN_940, "no: the joint holds at pintail break", "after release", 0),
        ("retract", T_RETRACT, "no", "after release", 0),
    ]
    crit = 0.0
    for name, t, need, during, room in rows:
        if during in ("P6", "P7"):
            left = max(0.0, t - room)
            p(f"  {name:28s} {t:.1f} s  seated? {need}; overlaps {during} (shortest {room:.3f} s) -> {left:.2f} s left")
        elif during:
            left = 0.0
            p(f"  {name:28s} {t:.1f} s  seated? {need}; runs {during} -> 0.00 s")
        else:
            left = t
            p(f"  {name:28s} {t:.1f} s  seated? {need}; critical -> {left:.2f} s")
        crit += left
    p(f"critical path, 940: {crit:.2f} s (was 4.3); 918: {crit - PULL_940 + pull_918:.2f} s; "
      f"run 109's set range 2.0-3.9 s gives pull {2.0 - RETURN_940:.1f}-{3.9 - RETURN_940:.1f} s")
    p(f"present during P7 needs the pair within the BOM allowance: moves {s['p7_axial_move']:.3f} mm "
      f"against {HOLE[0] - BOM_BODY[1]:.2f} mm worst / {h_nom - sum(BOM_BODY) / 2:.2f} mm nominal")

    p("\n== Totals before release (der)")
    base = 4.912
    p(f"run 108 baseline {base} s + latch 0.00 (check inside P7) = {base:.2f} s; + 0.03 if after P7 = {base + t_check:.2f} s")
    p(f"run 108 baseline + rivet overlapped: 940 {base + crit:.2f} s; 918 {base + crit - PULL_940 + pull_918:.2f} s; "
      f"run 109 serial {base + 4.3:.2f} s")
    sys.stdout.flush()


if __name__ == "__main__":
    main()
