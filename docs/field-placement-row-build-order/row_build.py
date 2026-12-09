#!/usr/bin/env python3
"""Task 416: every figure of docs/field-placement-row-build-order/README.md, printed line by line.

python3 -I docs/field-placement-row-build-order/row_build.py   (stdlib only, < 1 s; exits 1 if a
reproduction of a library figure fails). Frame: y along the row, metres, from the joint plane (the
placed part's end face: a placed bay's plain end, the drive's torque tube adapter (TTA) mouth, or
today's placed shoulder); the new bay lies at y > 0. "ours" marks a number this study chose.
"""
import math
import sys

# --- Inputs, each with its source ------------------------------------------------------------
BODY_HALF = 2.600        # rover body 5.20 m long (rover.md, run 140; envelope `length`)
BAND_REAR = 3.749        # 140's entry band from the rover's centre [-2.600, +3.749] heading toward (field.md)
DRIVE_HOME = 0.40        # 140's drive home after the S-curve (rover.md; envelope pile_free_span basis)
PILE_MARGIN = 0.075 + 0.15  # pile half-face + 0.15 (field.md: "a pile face needs that + 0.075 + 0.15")
PILE_FREE_ENV = 7.20     # envelope pile_free_span (run 140 / 144)
MAST_HALF = 2.288        # envelope mast_y_max (hold_3/hold_7 of the 9, 4.576 m apart)
NECK = 0.100             # joint_model.h kNeckLength
ARRIVAL_GAP = 0.170      # placement_model.h kArrivalGap: end face to neck tip at the hand-over
PILE_BEFORE = 0.5        # placement_model.h kSaddleBeforeEnd: one pile a bay, 0.5 m before each joint
RAIL0 = 0.160            # bay_figures.h: first rail from the plain end (rails symmetric about the bay's middle)
MODULE_GAP_HALF = 0.005  # bay_figures.h: module 1.134 at a pitch of 1.144
C16 = 0.050              # C16: 50 mm between bodies
STOP_ALONG = 0.10 + 0.034  # run 166 design stop error +-0.10 m, and run 215's 34 mm along from stop pitch
ROVER_KG, BAY_KG, TRACK = 2445.1, 450.0, 1.10  # program.md (one rover today), rover.md (load at grip), envelope
START_OFFSET = 1.075     # entry_path.h: start offset across that keeps C16 to the piles
TIP_MIN = 1.33           # run 100's tip criterion (rover.md)
GRIP_MPA, BAY_HZ = 50.5, 6.40  # rover.md (run 099): static stress at the grip, first bending mode at hold_3/7
BAYS = {9: dict(L=10.616, plain_overhang=3.020, neck_overhang=3.020),   # bay_figures.h, placement_model.h
        8: dict(L=9.472, plain_overhang=1.876, neck_overhang=3.020)}    # 8 gripped at hold_2/hold_6
TTA = (0.40, 0.84, 0.91)  # ours: TTA mouth from the drive centre; 0.84 reproduces NX's 1.813 m module gap (section 4)
TTA_DESIGN = 0.84
DRIVE_BODY_HALF = 0.15   # ours: half the slew drive's thickness along the row (motor and SPC within it or behind the mouth)
PUBLISHED = {"NX interior": 9.191, "NX by the motor": 8.875, "NX row end": 8.063,
             "GameChange interior": 9.198, "GameChange by the drive": 7.979, "GameChange row end": 6.90}
# site/README.md (task 400 figures, main 491456a): rover-set, crew-set, site's whole a day; rows, bays
SITE_ROVER, SITE_CREW, SITE_WHOLE = 1332.2, 149, 1481
ROWS, BAYS_A_ROW, ROW_BAYS = 2288, 10, [9, 8, 9, 8, 9, 8, 9, 8, 9, 8]
PEOPLE_SYSTEM, PEOPLE_SITE, PAID_H = 7, 10, 11.00

fails = []


def check(name, ok):
    print(f"  check {name}: {'ok' if ok else 'FAIL'}")
    if not ok:
        fails.append(name)


def zone(c, heading):
    """Pile-free zone (pile centres must lie outside) for a rover finishing with its centre at c.
    toward: the rover faces the joint; the S-curve ends DRIVE_HOME farther from the joint.
    away: the exact mirror (conservative: the 0.40 drive home kept on the joint side)."""
    if heading == "toward":
        return c - BODY_HALF - PILE_MARGIN, c + BAND_REAR + DRIVE_HOME + PILE_MARGIN
    return c - BAND_REAR - DRIVE_HOME - PILE_MARGIN, c + BODY_HALF + PILE_MARGIN


def entry(label, lead_tip, lead_overhang, y_behind, y_ahead):
    c = lead_tip + lead_overhang + MAST_HALF
    out = {}
    for h in ("toward", "away"):
        lo, hi = zone(c, h)
        mb, ma = lo - y_behind, y_ahead - hi
        out[h] = min(mb, ma)
        print(f"  {label:44s} {h:6s} zone [{lo:6.3f}, {hi:6.3f}]  behind {y_behind:6.3f} margin {mb:+.3f}"
              f"  ahead {y_ahead:6.3f} margin {ma:+.3f}  -> {'enters' if min(mb, ma) >= 0 else 'BLOCKED'}")
    print(f"  {'':44s} pile-free c-c {y_ahead - y_behind:.3f} m against {PILE_FREE_ENV} m: {y_ahead - y_behind - PILE_FREE_ENV:+.3f}")
    return c, out


print("1. The rover's pile-free zone (library figures)")
lo, hi = zone(0.0, "toward")
print(f"  band {-BODY_HALF} .. {BAND_REAR} + drive home {DRIVE_HOME} + 2 x {PILE_MARGIN:.3f} = {hi - lo:.3f} m")
check("reproduces the envelope's 7.20 m", abs((hi - lo) - PILE_FREE_ENV) < 0.002)

print("\n2. Today's insertion (plain end leads onto the placed neck), matched pile plan")
_, r9 = entry("9, plain leads", 0.0, BAYS[9]["plain_overhang"], -PILE_BEFORE, BAYS[9]["L"] - PILE_BEFORE)
_, r8 = entry("8 at hold_2/6, plain leads", 0.0, BAYS[8]["plain_overhang"], -PILE_BEFORE, BAYS[8]["L"] - PILE_BEFORE)
_, r8b = entry("8 at hold_3/7, plain leads", 0.0, 3.020, -PILE_BEFORE, BAYS[8]["L"] - PILE_BEFORE)
check("9 enters both ways (field.md)", min(r9.values()) >= 0)
check("8 at hold_2/6 enters both ways (field.md)", min(r8.values()) >= 0)
check("8 at hold_3/7 enters only heading away (field.md)", r8b["away"] >= 0 > r8b["toward"])
print(f"  matched plan slack: {BAYS[9]['L'] - PILE_FREE_ENV:.3f} m (140: 3.42)")

print("\n3. Built out from the drive, Nextracker's convention: every bay's swaged neck leads (inboard)")
print("   placed part = a placed bay's plain end (its pile 0.5 m back) or the drive's TTA (motor pier at -a)")
res = {}
for m in (9, 8):
    b = BAYS[m]
    tip = -NECK                       # the carried neck enters 0.1 m past the joint plane
    pile = b["L"] - NECK - PILE_BEFORE   # own pile 0.5 m before its trailing (outboard) plain end
    res[(m, "interior")] = entry(f"{m}, neck leads, interior", tip, b["neck_overhang"], -PILE_BEFORE, pile)[1]
    if m == 8:
        res[(m, "mirrored")] = entry("8, neck leads, grips mirrored (2/6 from lead)", tip, b["plain_overhang"], -PILE_BEFORE, pile)[1]
    for a in TTA:
        res[(m, a)] = entry(f"{m}, neck leads, onto the drive, TTA a={a:.2f}", tip, b["neck_overhang"], -a, pile)[1]
    if m == 8:
        res[(8, "drive_mirrored")] = entry("8, onto the drive, grips mirrored, a=0.40", tip, b["plain_overhang"], -0.40, pile)[1]
check("every 9 placement enters at least one way", all(max(v.values()) >= 0 for k, v in res.items() if k[0] == 9))
check("every 8 placement enters at least one way", all(max(v.values()) >= 0 for k, v in res.items() if k[0] == 8))

print("\n4. The drive against the rover and the carried bay (TTA mouth at y = 0, drive body at -a +- 0.15)")
for m in (9, 8):
    b = BAYS[m]
    for a in TTA:
        face = -(a - DRIVE_BODY_HALF)                  # the drive body's face nearest the bay
        tip = ARRIVAL_GAP                               # hand-over: carried neck tip 0.170 m short of the mouth
        module_edge = tip + RAIL0 + MODULE_GAP_HALF     # first module edge 0.165 m from the neck tip
        gap_bay = module_edge - face
        c = -NECK + b["neck_overhang"] + MAST_HALF
        body_near = min(c - BODY_HALF, c - BAND_REAR - DRIVE_HOME)  # nearest body point over the entry, either heading
        gap_body = body_near - face
        need = C16 + STOP_ALONG
        print(f"  {m}, a={a:.2f}: carried modules {module_edge:.3f} to drive face {face:+.3f}: {gap_bay:.3f} m"
              f" (need {need:.3f}, margin {gap_bay - need:+.3f}); rover body nearest {body_near:.3f}: {gap_body:.3f} m"
              f" (margin {gap_body - need:+.3f})")
        check(f"C16 at the drive, {m}, a={a}", gap_bay - need >= 0 and gap_body - need >= 0)
for m in (9, 8):
    print(f"  span motor pier -> first pile, {m}: a + L - 0.6 = {TTA_DESIGN + BAYS[m]['L'] - NECK - PILE_BEFORE:.3f} m"
          f" (a {TTA[0]}-{TTA[-1]}: {TTA[0] + BAYS[m]['L'] - 0.6:.3f}-{TTA[-1] + BAYS[m]['L'] - 0.6:.3f});"
          f" pile pitch {BAYS[m]['L'] - NECK:.3f}; NX by the motor {PUBLISHED['NX by the motor']}")
seated_edge = RAIL0 + MODULE_GAP_HALF - NECK   # seated, the neck tip is 0.1 m inside the mouth
print(f"  module-free gap across the drive, seated: 2 x (a + {seated_edge:.3f}) = {2 * (TTA_DESIGN + seated_edge):.3f} m"
      f" at a={TTA_DESIGN}; NX drawing 1.813 m gives a = {1.813 / 2 - seated_edge:.3f}")

print("\n5. Row ends")
for m in (9, 8):
    b = BAYS[m]
    print(f"  last bay {m}: like an interior bay, own pile 0.5 m inside the row end; end span = pitch {b['L'] - NECK:.3f} m,"
          f" overhang {PILE_BEFORE} m")
    for lead, ovh in (("neck lead", b["neck_overhang"]),) + ((("grips mirrored", b["plain_overhang"]),) if m == 8 else ()):
        c = -NECK + ovh + MAST_HALF
        for h in ("toward", "away"):
            lo, hi = zone(c, h)
            if lo < -PILE_BEFORE:
                continue
            span = hi - (-PILE_BEFORE)
            over = (b["L"] - NECK) - hi
            if over < 0:
                print(f"    {m} {lead}, heading {h}: own pile would stand {-over:.3f} m past the row end: not used")
                continue
            print(f"    shortest end span, {m} {lead}, heading {h}: own pile at {hi:.3f} -> span {span:.3f} m,"
                  f" overhang {over:.3f} m; NX end {PUBLISHED['NX row end']} ({span - PUBLISHED['NX row end']:+.3f}),"
                  f" GameChange end {PUBLISHED['GameChange row end']} ({span - PUBLISHED['GameChange row end']:+.3f})")

print("\n6. One-end build (today's site model): the first bay has no placed part behind it")
for m, ovh in ((9, BAYS[9]["plain_overhang"]), (8, BAYS[8]["plain_overhang"])):
    b = BAYS[m]
    c = ovh + MAST_HALF
    own = b["L"] - PILE_BEFORE
    lo, hi = zone(c, "toward")
    print(f"  {m}: own pile {own:.3f}; heading toward the row end, end pile must be at y <= {lo:.3f}:"
          f" end span >= {own - lo:.3f} m (zone ahead margin {own - hi:+.3f})")
    for name in ("NX row end", "GameChange row end"):
        y = own - PUBLISHED[name]
        print(f"     {name} {PUBLISHED[name]}: end pile at {y:.3f} -> {'fits' if y <= lo else 'moves out ' + format(y - lo, '.3f') + ' m'}")
print("  a mid-row drive in a one-end build: the bay south of the drive must slide south into the placed bay and"
      " north into the TTA at once -> no single axial slide does both")

print("\n7. R3: pile-free length each rover change needs, against the published 6.90-8.063 m")
extra = PILE_FREE_ENV - 2 * BODY_HALF
short_body = 2 * 1.144 + 2 * 0.312
cases = [
    ("today's form (body 5.20, parallel park)", PILE_FREE_ENV),
    (f"masts at hold_4/6 (2.288 apart), body {short_body:.3f}", short_body + extra),
    ("crab entry, wheels steered 90 deg", 2 * BODY_HALF + DRIVE_HOME + 2 * PILE_MARGIN),
    ("crab at today's 35 deg lock", 2 * BODY_HALF + START_OFFSET / math.tan(math.radians(35)) + DRIVE_HOME + 2 * PILE_MARGIN),
    ("bay lifted over the pile tops, body still on the line", PILE_FREE_ENV),
    ("side reach from the aisle (body never on the line)", 0.0),
]
for name, need in cases:
    print(f"  {name:52s} needs {need:5.3f} m: GameChange end 6.90 {6.90 - need:+.3f}, NX end 8.063 {8.063 - need:+.3f}")
ovh = 4.164
print(f"  hold_4/6 on the 9: overhang {ovh} vs 3.020 -> grip stress {GRIP_MPA * (ovh / 3.020) ** 2:.1f} MPa"
      f" (x{(ovh / 3.020) ** 2:.2f}), first mode {BAY_HZ * (3.020 / ovh) ** 2:.2f} Hz (from {BAY_HZ})")
reach = START_OFFSET
ratio = ROVER_KG * TRACK / 2 / (BAY_KG * (reach - TRACK / 2))
print(f"  side reach {reach} m: static tip ratio {ROVER_KG} x {TRACK / 2:.2f} / ({BAY_KG:.0f} x {reach - TRACK / 2:.3f})"
      f" = {ratio:.2f} (criterion {TIP_MIN}); side-shift today +-0.245 m")
tc = 2 * math.sqrt(START_OFFSET / 0.578)
print(f"  crab 90 deg: sideways {START_OFFSET} m at the tip-limited 0.578 m/s^2: {tc:.2f} s + 2 x 1.00 s steering"
      f" (90 deg at 90 deg/s) = {tc + 2:.2f} s against today's 5.60 s entry")

print("\n8. R4: share of bays the rover sets")
crew_mod = ROWS * ROW_BAYS[0]
total_mod = ROWS * sum(ROW_BAYS)
print(f"  today: {BAYS_A_ROW - 1} of {BAYS_A_ROW} a row ({(BAYS_A_ROW - 1) / BAYS_A_ROW:.1%});"
      f" site {ROWS * (BAYS_A_ROW - 1)} of {ROWS * BAYS_A_ROW} bays, {total_mod - crew_mod} of {total_mod} modules"
      f" ({(total_mod - crew_mod) / total_mod:.2%}); crew {crew_mod} ({crew_mod / total_mod:.2%})")
print(f"  built out from the drive: {BAYS_A_ROW} of {BAYS_A_ROW} ({1:.0%}); site {ROWS * BAYS_A_ROW} of {ROWS * BAYS_A_ROW}"
      f" bays, {total_mod} modules")
print(f"  site figure (rover-set modules a day): {SITE_ROVER} + {SITE_CREW} = {SITE_ROVER + SITE_CREW:.0f}"
      f" ({SITE_CREW / SITE_ROVER:+.1%}); site's whole {SITE_WHOLE} unchanged (the cell binds)")
print(f"  people a shift: site {PEOPLE_SITE} -> {PEOPLE_SITE - 3}; modules a paid person-hour, site"
      f" {SITE_WHOLE / (PEOPLE_SITE * PAID_H):.1f} -> {SITE_WHOLE / (PEOPLE_SYSTEM * PAID_H):.1f},"
      f" system {SITE_ROVER / (PEOPLE_SYSTEM * PAID_H):.1f} -> {SITE_WHOLE / (PEOPLE_SYSTEM * PAID_H):.1f}")

print(f"\n{len(fails)} check(s) failed" if fails else "\nall checks ok")
sys.exit(1 if fails else 0)
