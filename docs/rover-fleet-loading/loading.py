"""Task 429: how the fleet of 10 rovers rides on trucks with room to drive on and be tied down by people.

python3 -I docs/rover-fleet-loading/loading.py           prints every figure and table (< 1 s, stdlib only)
python3 -I docs/rover-fleet-loading/loading.py --check   also checks README.md holds the tables and the claims

Every input is marked pub (published; key into SOURCES in README.md), der (derived here) or ours (assumed).
Units SI unless a name says lb or in.
"""
import math
import os
import sys

LB = 0.45359237           # kg a lb
IN = 0.0254
FT = 0.3048
g = 9.81

# ---------------- the rover today (interfaces/rover_envelope.json at 324373f; library rover.md) ----------------
BODY_L = 5.20             # pub-in-tree (envelope `length`)
BODY_W = 1.29             # envelope `width` (task 355)
TRACK = 1.10              # envelope `track`
TYRE_W = 0.192            # Trelleborg 180/90-16 AF302 in service (task 379)
TYRE_OD = 0.728           # envelope `tyre_outside_diameter`
WB = 4.60                 # envelope `wheelbase`
GROUND_CLR = 0.20         # envelope `ground_clearance`
LIFT = 0.10               # envelope `suspension_stroke_half`: the level control lifts the body this much (run 352)
M_ROVER = 2445.1          # library rover-speed.md (task 379)
DRIVE_FORCE = 9227.0      # envelope `drive_force_start`: what the four wheel drives deliver at the wheels
ROLL_RES = 0.08           # envelope `drive_rolling_resistance` (on soil; kept on a deck: conservative)
MU_DECK = 0.5             # ours: rubber on a wet steel or wood deck

L_OVER = WB + TYRE_OD                  # 5.328 m over the wheels
W_OVER = max(BODY_W, TRACK + TYRE_W)   # 1.292 m over the tyres

# ---------------- rules (R1) ----------------
C16 = 0.050               # directives/objectives.md (C16): least clearance to the rover beside or ahead
DRIVE_ERR = 0.10          # pub-in-tree (run 166, library rover.md): +-0.10 m driving and stopped
PLAN_GAP = C16 + DRIVE_ERR   # ours: a planned gap that leaves C16 after the worst stop error
WALK_W = 0.60             # pub ISO 14122-2:2016 5.8: clear width of a walkway in occasional use
EYE_UP = 0.35             # ours: the lashing eyes' height above the deck (0.20 clearance + 0.15 up the side)
REACH_H = 1.60            # ours: highest hook point above where a person stands
REACH_X = 0.70            # ours: farthest hook point in from where a person stands (about a 5th-pct arm)
CFR_ARTICLE_FT = BODY_L / FT
CFR_MIN_TIEDOWNS = 2 + math.ceil((CFR_ARTICLE_FT - 10.0) / 10.0)   # pub 49 CFR 393.110(b), not blocked forward
TIEDOWNS = 4              # pub 49 CFR 393.130(c) for >= 10,000 lb machines, adopted here (ours) at 5,391 lb
WLL_CHAIN_LB = 6600.0     # pub 49 CFR 393.108: grade 70 transport chain 3/8 in
AGG_NEED_LB = 0.5 * M_ROVER / LB                                   # pub 393.106(d)
AGG_HAVE_LB = TIEDOWNS * 0.5 * WLL_CHAIN_LB                        # pub 393.106(d)(1): direct tiedowns count half
G_FWD, G_LAT = 0.435, 0.25   # pub 393.102(a)(2): at working load limit
CHAIN_RUN = 0.65          # ours: a chain runs 0.65 m out to the deck's rail and 0.65 m fore or aft
CHAIN_COS = CHAIN_RUN / math.sqrt(2 * CHAIN_RUN ** 2 + EYE_UP ** 2)
T_FWD_N = G_FWD * M_ROVER * g / 2 / CHAIN_COS      # two chains hold forward
T_LAT_N = G_LAT * M_ROVER * g / 2 / CHAIN_COS      # two chains hold to one side

# ---------------- road limits ----------------
STEER_LB, TANDEM_LB, GROSS_LB = 20000.0, 34000.0, 80000.0   # pub 23 CFR 658.17
DECK_W = 2.5908           # pub 23 CFR 658.15, 102 in

# ---------------- the tractor of the semis (ours as named) ----------------
TRACTOR_LB = 8000.0 / LB  # ours (library: run 321, kept by 325, 328)
TRACTOR_STEER = 0.60      # ours (as run 413's chassis)
TRACTOR_WB = 4.8          # ours: steer axle to the drive tandem's centre
FIFTH_AHEAD = 0.30        # ours: fifth wheel ahead of the drive tandem's centre
KINGPIN_FROM_NOSE = 0.91  # ours: 36 in

def crest_margin(angle_deg, clearance):
    """Breakover: wheels either side of a crest of angle a clear it when a <= 2 atan(2 h / WB)."""
    bo = math.degrees(2 * math.atan(2 * clearance / WB))
    return bo - angle_deg, bo

def climb_limit_deg():
    """Steepest deck the rover drives up unladen: by drive force and by traction (all four wheels driven)."""
    by_force = 0.0
    for i in range(3000):
        a = i * 0.01
        r = math.radians(a)
        if M_ROVER * g * (math.sin(r) + ROLL_RES * math.cos(r)) <= DRIVE_FORCE:
            by_force = a
    by_grip = math.degrees(math.atan(MU_DECK - ROLL_RES))
    return min(by_force, by_grip), by_force, by_grip

CLIMB, CLIMB_FORCE, CLIMB_GRIP = climb_limit_deg()

def in_file(deck_len, n):
    """n rovers in one file on a deck: the free length shared evenly by the n + 1 spaces (ends and gaps)."""
    return (deck_len - n * L_OVER) / (n + 1)

def most_in_file(deck_len):
    n = 0
    while in_file(deck_len, n + 1) >= PLAN_GAP - 1e-9:
        n += 1
    return n

def semi_axles(trailer_tare_lb, trailer_len, tandem_from_rear, deck_start, n, deck_len):
    """Static axle loads of a tractor and semitrailer with n rovers spaced evenly on a deck that begins
    deck_start behind the trailer's nose. Returns steer, drive tandem, trailer tandem, gross (lb)."""
    gap = in_file(deck_len, n)
    xs = [deck_start + gap * (i + 1) + L_OVER * (i + 0.5) for i in range(n)]
    xk, xt = KINGPIN_FROM_NOSE, trailer_len - tandem_from_rear
    loads = [(trailer_tare_lb, trailer_len / 2)] + [(M_ROVER / LB, x) for x in xs]
    w = sum(m for m, _ in loads)
    mom = sum(m * (x - xk) for m, x in loads)
    r_t = mom / (xt - xk)
    r_k = w - r_t
    steer = TRACTOR_LB * TRACTOR_STEER + r_k * FIFTH_AHEAD / TRACTOR_WB
    drive = TRACTOR_LB * (1 - TRACTOR_STEER) + r_k * (1 - FIFTH_AHEAD / TRACTOR_WB)
    return steer, drive, r_t, steer + drive + r_t

# ---------------- the ways (R2) ----------------
FB_LEN, FB_H = 53 * FT, 60 * IN                         # pub CHR, OTRF
FB_PAYLOAD_LB = 46000.0                                 # pub CHR (low end of 46,000-48,000)
FB_TARE_LB = GROSS_LB - FB_PAYLOAD_LB - TRACTOR_LB      # der: what the published payload leaves
RAMP_INCLINE = (36 - 8) * FT                            # pub COPPERLOY: 36 ft with an 8 ft level-off
RAMP_USABLE_W = 76 * IN                                 # pub COPPERLOY SYR25-84-36PL8
RAMP_CAP_LB, RAMP_LB = 25000.0, 7130.0                  # pub COPPERLOY
RAMP_ANGLE = math.degrees(math.asin(FB_H / RAMP_INCLINE))
GN_LEN, GN_H = 40 * FT, 38 * IN                         # pub HORIZON FFH 25.9K full tilt
GN_GVWR_LB, GN_AXLES_LB = 25900.0, 24000.0              # pub HORIZON (2 x 12k)
GN_TARE_LB = 8950.0 + 500.0                             # pub BIGTEX 25GN heaviest (40 ft) + 500 lb tilt gear (ours)
GN_TILT = 12.0                                          # ours: no maker publishes a full-tilt gooseneck's angle
GN_TILT_HI = 15.0                                       # ours: the bracket's steep end
PU_GCWR, PU_GN_MAX, PU_GVWR, PU_PAYLOAD = 43500.0, 32900.0, 14000.0, 4473.0  # pub FORD-SD27 (F-450 DRW 4x4 CC 6.7 HO 4.30)
PU_PIN = 0.15                                           # pub FORD-SD27: 15 % of the loaded trailer on the hitch
CREW_LB = 300.0                                         # ours: two people in the cab
RB_LEN, RB_LEN_SHORT, RB_H = 30 * FT, 26 * FT, 47.25 * IN  # pub MILLER-LCG (deck via run 413)
RB_ANGLE = 11.0                                         # pub MILLER-LCG: load angle as low as 11 deg
RB_TARE_LB = 26970.0                                    # der run 413 (RB26 whole tare)
RB_TANDEM_TARE_LB = 33807.0 - (34000.0 - 33807.0) / (108.0 / LB) * (10700.0 / LB)  # der from 413's two points
RB_TANDEM_PER_LB = (34000.0 - 33807.0) / (108.0 / LB)  # der: tandem lb per lb on the deck (413, mid-skid)
LD_LEN, LD_H, LD_ANGLE = 13.1572, 0.9398, 6.5           # pub LAND440 lower deck 518 in, 37 in, 6.5 deg
LD_TARE_LB = 19610.0                                    # pub LAND440
LD_UPPER = 53 * FT - LD_LEN                             # der: the neck ahead of the lower deck

def way_rows():
    rows = []
    climb = CLIMB
    # W1: 53 ft flatbed, in file, up a yard ramp
    for n in (3, 2):
        gap = in_file(FB_LEN, n)
        st, dr, tt, gr = semi_axles(FB_TARE_LB, FB_LEN, 3.05, 0.0, n, FB_LEN)
        m_stock, bo = crest_margin(RAMP_ANGLE, GROUND_CLR)
        m_lift, bo_l = crest_margin(RAMP_ANGLE, GROUND_CLR + LIFT)
        rows.append(dict(id="W1-%d" % n, way="53 ft flatbed, in file, up a 36 ft yard ramp", n=n,
                         trucks=math.ceil(10 / n), extra="+1 flatbed for the ramp, or rent one at each end",
                         gap=gap, edge=(DECK_W - W_OVER) / 2, across=None, deck_h=FB_H,
                         crest="%.2f deg on %.2f (stock %.2f)" % (m_lift, RAMP_ANGLE, m_stock),
                         crest_m=m_lift, climb=climb - RAMP_ANGLE,
                         gross=GROSS_LB - gr, axle=min(STEER_LB - st, TANDEM_LB - dr, TANDEM_LB - tt),
                         minutes=10 + n * 12 + 3, people=3))
    # W2: gooseneck full tilt 40 ft behind a one-ton pickup
    n = most_in_file(GN_LEN)
    trailer = GN_TARE_LB + n * M_ROVER / LB
    pin = PU_PIN * trailer
    truck = PU_GVWR - PU_PAYLOAD + CREW_LB + pin
    rows.append(dict(id="W2", way="40 ft full-tilt gooseneck behind an F-450 pickup", n=n, trucks=math.ceil(10 / n),
                     extra="none", gap=in_file(GN_LEN, n), edge=(DECK_W - W_OVER) / 2, across=None, deck_h=GN_H,
                     crest="none (one plane, ground to deck)", crest_m=None, climb=climb - GN_TILT_HI,
                     gross=min(GN_GVWR_LB - trailer, PU_GCWR - (truck + trailer), PU_GN_MAX - trailer),
                     axle=min(GN_AXLES_LB - (1 - PU_PIN) * trailer, PU_PAYLOAD - CREW_LB - pin),
                     minutes=2 + n * 14 + 3, people=2))
    # W3: the platforms' LCG rollback
    n = most_in_file(RB_LEN)
    tandem = RB_TANDEM_TARE_LB + RB_TANDEM_PER_LB * n * M_ROVER / LB
    gross = RB_TARE_LB + n * M_ROVER / LB
    rows.append(dict(id="W3", way="26-30 ft LCG rollback (the platforms' truck)", n=n, trucks=math.ceil(10 / n),
                     extra="none", gap=in_file(RB_LEN_SHORT, n), edge=(DECK_W - W_OVER) / 2, across=None, deck_h=RB_H,
                     crest="none (deck tilted to the ground)", crest_m=None, climb=climb - RB_ANGLE,
                     gross=STEER_LB + TANDEM_LB - gross, axle=min(TANDEM_LB - tandem, STEER_LB - (gross - tandem)),
                     minutes=6 + n * 12 + 2, people=2))
    # W4: Landoll 440B traveling-axle tilt deck
    n = most_in_file(LD_LEN)
    st, dr, tt, gr = semi_axles(LD_TARE_LB, FB_LEN, 1.3, LD_UPPER, n, LD_LEN)
    rows.append(dict(id="W4", way="53 ft Landoll 440B tilt deck, lower deck", n=n, trucks=math.ceil(10 / n),
                     extra="none", gap=in_file(LD_LEN, n), edge=(DECK_W - W_OVER) / 2, across=None, deck_h=LD_H,
                     crest="none (deck tilted to the ground)", crest_m=None, climb=climb - LD_ANGLE,
                     gross=GROSS_LB - gr, axle=min(STEER_LB - st, TANDEM_LB - dr, TANDEM_LB - tt),
                     minutes=4 + n * 14 + 3, people=2))
    # W0: today's README: two abreast in file on a 53 ft flatbed
    rows.append(dict(id="W0", way="README today: two abreast, 53 ft flatbed", n=6, trucks=2, extra="ramp as W1",
                     gap=in_file(FB_LEN, 3), edge=0.0, across=DECK_W - 2 * W_OVER, deck_h=FB_H,
                     crest="as W1", crest_m=None, climb=climb - RAMP_ANGLE, gross=None, axle=None, minutes=None, people=None))
    for r in rows:
        r["along_worst"] = r["gap"] - DRIVE_ERR
        eye_h = r["deck_h"] + EYE_UP
        if r["across"] is not None and r["across"] < WALK_W:
            r["reach"] = "inner sides: no (%.0f mm between)" % (1000 * r["across"])
            r["reach_ok"] = False
        elif eye_h <= REACH_H and r["edge"] <= REACH_X:
            r["reach"] = "from the ground (eye %.2f m up, %.2f m in)" % (eye_h, r["edge"])
            r["reach_ok"] = True
        elif r["edge"] >= WALK_W:
            r["reach"] = "from the deck strip (%.3f m of %.2f)" % (r["edge"], WALK_W)
            r["reach_ok"] = True
        else:
            r["reach"] = "no"
            r["reach_ok"] = False
        fails = []
        if r["along_worst"] < C16 - 1e-9:
            fails.append("along %.0f mm" % (1000 * r["along_worst"]))
        if r["across"] is not None and r["across"] < C16:
            fails.append("across %.1f mm" % (1000 * r["across"]))
        if not r["reach_ok"]:
            fails.append("tie-down")
        if r["crest_m"] is not None and r["crest_m"] < 0:
            fails.append("crest")
        r["verdict"] = "FAILED: " + ", ".join(fails) if fails else "meets R1"
    return rows

# ---------------- R3: tipping (run 140's criterion and case, split form) ----------------
SEAT = 0.0877; R_TUBE = 0.062; STRAP_BOTTOM = -0.095; MOD_TOP = 0.154; PILE_TOL_Z = 0.020; C_V = 0.05
M_GRIP = 450.0; BAY_CG_ABOVE_AXIS = (291.6 * (0.124 + 0.015) + 23.5 * 0.08) / 410.3
H_ROVER_CG = 0.50          # ours (run 140: 0.45 + 0.05), kept at today's mass
SLOPE = math.degrees(math.atan(0.15)); A_X = A_Z = 2.0
SIDE_SHIFT = 0.245; PILE = 1.8; TIP_CRIT = 1.33
K_LOCKED = 210e3           # envelope `suspension_locked_stiffness_min`: a corner, locked, on the AF302

def _roll(ms, beta, k, T):
    phi = 0.0
    for _ in range(8):
        bb = math.radians(beta + phi)
        mom = sum(m * (y * (g * math.cos(bb) + (A_Z if p else 0)) + z * (g * math.sin(bb) + (A_X if p else 0)))
                  for m, y, z, p in ms)
        kz = k * T * T - sum(m * g * z for m, y, z, p in ms)
        phi = math.degrees(mom / kz)
    return phi

def tip_ratio(m_rover, T, k):
    hb = PILE + SEAT + MOD_TOP + PILE_TOL_Z + C_V - STRAP_BOTTOM + BAY_CG_ABOVE_AXIS
    ms = [(m_rover, 0.0, H_ROVER_CG, False), (M_GRIP, SIDE_SHIFT, hb, True)]
    b = math.radians(SLOPE + _roll(ms, SLOPE, k, T))
    rest = over = 0.0
    for m, y, z, pay in ms:
        gz = g * math.cos(b) + (A_Z if pay else 0.0)
        gy = g * math.sin(b) + (A_X if pay else 0.0)
        lever = T / 2 - y
        if lever >= 0:
            rest += m * gz * lever
        else:
            over += m * gz * (-lever)
        over += m * gy * z
    return rest / over

def narrowest_track(m, k):
    t = 0.50
    while tip_ratio(m, t, k) < TIP_CRIT:
        t = round(t + 0.005, 3)
    return t

def two_abreast(T):
    w = T + TYRE_W
    return DECK_W - 2 * w - 2 * PLAN_GAP   # what is left between two rovers with PLAN_GAP to each deck edge

def r3():
    out = {}
    out["check140"] = tip_ratio(1500.0, 1.10, 100e3)
    out["today"] = tip_ratio(M_ROVER, TRACK, K_LOCKED)
    out["t_min"] = narrowest_track(M_ROVER, K_LOCKED)
    out["t_min_100"] = narrowest_track(M_ROVER, 100e3)
    out["t_090"] = tip_ratio(M_ROVER, 0.90, K_LOCKED)
    t = out["t_min"]
    out["body_min"] = t + TYRE_W
    out["between_min"] = two_abreast(t)
    out["t_person"] = (DECK_W - 2 * PLAN_GAP - WALK_W) / 2 - TYRE_W        # a person between two rovers abreast
    out["t_c16"] = (DECK_W - 2 * PLAN_GAP - C16) / 2 - TYRE_W             # only C16 between them
    out["tip_person"] = tip_ratio(M_ROVER, out["t_person"], K_LOCKED)
    # length: 3 in file on a 53 ft deck
    out["l3_53"] = (FB_LEN - 4 * PLAN_GAP) / 3
    out["wb3_53"] = out["l3_53"] - TYRE_OD
    out["l3_gn"] = (GN_LEN - 4 * PLAN_GAP) / 3
    out["l2_rb"] = (RB_LEN - 3 * PLAN_GAP) / 2
    out["l3_ld"] = (LD_LEN - 4 * PLAN_GAP) / 3
    out["body_min_len"] = 4.576 + 0.30                                     # masts' spacing + one cradle length
    out["bo_short"] = crest_margin(RAMP_ANGLE, GROUND_CLR + LIFT)[1]
    return out

# ---------------- printing ----------------
def f0(x): return "%d" % round(x)
def fmm(x): return "%.0f" % (1000 * x)

def tables():
    rows = way_rows()
    t = {}
    lines = ["| id | way | rovers a load | loads for 10 | on and off | least along mm (planned / worst stop) | to deck side mm | across mm | ramp crest margin | climb margin deg | gross margin lb | axle margin lb | min a truck (ours) | people (ours) | tie-down reach | verdict |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    onoff = {"W1-3": "drives up a Copperloy 36 ft yard ramp, level control up", "W1-2": "as W1-3",
             "W2": "deck tilts to the ground; drives on; winch line as a safety", "W3": "deck tilts and slides to the ground; drives on",
             "W4": "deck tilts to 6.5 deg; drives on", "W0": "as W1"}
    for r in rows:
        lines.append("| %s | %s | %d | %d%s | %s | %s / %s | %s | %s | %s | %.1f | %s | %s | %s | %s | %s | %s |" % (
            r["id"], r["way"], r["n"], r["trucks"], "" if r["extra"] == "none" else " (" + r["extra"] + ")", onoff[r["id"]],
            fmm(r["gap"]), fmm(r["along_worst"]), fmm(r["edge"]), "-" if r["across"] is None else "%.1f" % (1000 * r["across"]),
            r["crest"], r["climb"], "-" if r["gross"] is None else f0(r["gross"]), "-" if r["axle"] is None else f0(r["axle"]),
            "-" if r["minutes"] is None else r["minutes"], "-" if r["people"] is None else r["people"], r["reach"], r["verdict"]))
    t["ways"] = "\n".join(lines)
    o = r3()
    t["tip"] = "\n".join([
        "| case | figure |", "|---|---|",
        "| run 140's case re-run: 1,500 kg, track 1.10, tyre 100 kN/m | %.2f (run 140 printed 1.62) |" % o["check140"],
        "| today: 2,445.1 kg, track 1.10, locked corner 210 kN/m | %.2f (criterion %.2f) |" % (o["today"], TIP_CRIT),
        "| today's mass at track 0.90 | %.2f |" % o["t_090"],
        "| narrowest track passing 1.33 at 210 kN/m (100 kN/m) | %.3f m (%.3f m) |" % (o["t_min"], o["t_min_100"]),
        "| its width over the tyres | %.3f m |" % o["body_min"],
        "| two abreast on 102 in at that track, %.0f mm to each deck side: left between | %s mm |" % (1000 * PLAN_GAP, fmm(o["between_min"])),
        "| widest track with only C16 (50 mm) between two abreast | %.3f m |" % o["t_c16"],
        "| widest track with a person (0.60 m) between two abreast | %.3f m: tip %.2f, fails |" % (o["t_person"], o["tip_person"]),
        "| longest over-wheels for 3 in file: 53 ft / 40 ft gooseneck / 13.16 m Landoll | %.3f / %.3f / %.3f m (today %.3f) |" % (o["l3_53"], o["l3_gn"], o["l3_ld"], L_OVER),
        "| longest over-wheels for 2 on a 30 ft rollback | %.3f m |" % o["l2_rb"],
        "| wheelbase for 3 on a 53 ft flatbed (728 mm wheel) | %.3f m (today %.2f) |" % (o["wb3_53"], WB),
        "| shortest body that keeps the grips at hold_3/hold_7 | %.3f m (today %.2f) |" % (o["body_min_len"], BODY_L)])
    t["rules"] = "\n".join([
        "| rule | figure | basis |", "|---|---|---|",
        "| tiedowns, a 5.20 m (%.1f ft) article not blocked forward | at least %d | pub 49 CFR 393.110(b) |" % (CFR_ARTICLE_FT, CFR_MIN_TIEDOWNS),
        "| tiedowns adopted, one near each corner, four directions | %d | pub 49 CFR 393.130(c) (binding only at >= 10,000 lb; adopted, ours) |" % TIEDOWNS,
        "| aggregate WLL needed / given by 4 x 3/8 in grade 70 (direct ties count half) | %s / %s lb | pub 393.106(d), 393.108 |" % (f0(AGG_NEED_LB), f0(AGG_HAVE_LB)),
        "| chain tension at 0.435 g forward / 0.25 g side (two chains, %.2f of the pull in line) | %s / %s lb of %s | pub 393.102(a)(2); geometry ours |" % (CHAIN_COS, f0(T_FWD_N / g / LB), f0(T_LAT_N / g / LB), f0(WLL_CHAIN_LB)),
        "| least clearance to the rover beside or ahead | %.0f mm | C16, directives/objectives.md |" % (1000 * C16),
        "| driving and stopping error | +-%.0f mm | pub-in-tree run 166 |" % (1000 * DRIVE_ERR),
        "| planned gap (C16 after the worst stop) and planned room to a deck side | %.0f mm | ours |" % (1000 * PLAN_GAP),
        "| clear width a person stands in (deck strip, between rovers) | %.0f mm | pub ISO 14122-2:2016 5.8 (occasional use) |" % (1000 * WALK_W),
        "| hook point a person reaches: up / in from where they stand | %.2f / %.2f m | ours (no free anthropometric table found) |" % (REACH_H, REACH_X),
        "| rover's lashing eyes: 4 on the body sides inboard of each wheel, %.2f m above the deck, WLL >= %s lb | none on today's body | ours; envelope has no tie-down field |" % (EYE_UP, f0(WLL_CHAIN_LB)),
        "| steepest deck the rover drives up unladen: by force / by grip | %.1f / %.1f deg | der (envelope drive_force_start; mu %.1f ours) |" % (CLIMB_FORCE, CLIMB_GRIP, MU_DECK),
        "| breakover at a crest: stock / level control up %.2f m | %.2f / %.2f deg | der 2 atan(2h / wheelbase) |" % (LIFT, crest_margin(0, GROUND_CLR)[1], crest_margin(0, GROUND_CLR + LIFT)[1])])
    rec = [r for r in rows if r["id"] == "W2"][0]
    margins = [
        ("1. tie-down reach in from the deck side, %.3f m of %.2f (ours)" % (rec["edge"], REACH_X), REACH_X - rec["edge"], "m"),
        ("2. F-450 payload (4,473 lb) against the 15 % pin and the crew", PU_PAYLOAD - CREW_LB - PU_PIN * (GN_TARE_LB + rec["n"] * M_ROVER / LB), "lb"),
        ("3. climb: %.1f deg the rover climbs against a %.0f deg tilt (ours; angle unpublished)" % (CLIMB, GN_TILT_HI), rec["climb"], "deg"),
        ("next: trailer GVWR 25,900 lb", GN_GVWR_LB - (GN_TARE_LB + rec["n"] * M_ROVER / LB), "lb"),
        ("next: least gap along after the worst stop, above C16", rec["along_worst"] - C16, "m"),
        ("next: tyre to deck side above the 150 mm planned", rec["edge"] - PLAN_GAP, "m"),
    ]
    t["rec"] = "\n".join(["| margin | value |", "|---|---|"] + ["| %s | %s %s |" % (m, ("%.3f" % v) if u != "lb" else f0(v), u) for m, v, u in margins])
    wide = ["| way | to deck side mm at 1.29 / 1.40 | reach or strip at 1.40 |", "|---|---|---|"]
    for r in rows:
        if r["id"] in ("W0", "W1-3"):
            continue
        e = (DECK_W - 1.40) / 2
        eye_h = r["deck_h"] + EYE_UP
        if eye_h <= REACH_H:
            how = "from the ground, %.3f m in of %.2f: ok" % (e, REACH_X)
        else:
            how = "deck strip %.3f m of %.2f: %s" % (e, WALK_W, "ok" if e >= WALK_W else "short by %.0f mm" % (1000 * (WALK_W - e)))
        wide.append("| %s | %s / %s | %s |" % (r["id"], fmm(r["edge"]), fmm(e), how))
    t["wide"] = "\n".join(wide)
    w2 = rec
    t["move"] = ("load the fleet on the recommended way: %d rigs x %d min x %d people = %.1f person-hours; "
                 "%.2f h elapsed with one rover operator loading rig after rig; the same again to unload" % (
                     w2["trucks"], w2["minutes"], w2["people"], w2["trucks"] * w2["minutes"] * w2["people"] / 60.0,
                     w2["trucks"] * w2["minutes"] / 60.0))
    t["_rows"] = rows
    t["_r3"] = o
    return t

def main():
    t = tables()
    for k in ("rules", "ways", "tip", "rec", "wide"):
        print("<!-- table:%s -->" % k)
        print(t[k])
        print("<!-- /table:%s -->\n" % k)
    rows = {r["id"]: r for r in t["_rows"]}
    print("ramp incline %.2f deg; flatbed tare (der) %s lb; rollback tandem tare (der) %s lb; climb limit %.1f deg" % (
        RAMP_ANGLE, f0(FB_TARE_LB), f0(RB_TANDEM_TARE_LB), CLIMB))
    print("trucks for 10: " + ", ".join("%s %d" % (k, rows[k]["trucks"]) for k in ("W1-2", "W2", "W3", "W4")))
    print(t["move"])
    print("working system on the recommended way (W2 + 2 platform rollbacks): %d vehicles" % (rows["W2"]["trucks"] + 2))
    if "--check" in sys.argv:
        here = os.path.dirname(os.path.abspath(__file__))
        readme = open(os.path.join(here, "README.md")).read()
        bad = []
        for k in ("rules", "ways", "tip", "rec", "wide"):
            a, b = "<!-- table:%s -->" % k, "<!-- /table:%s -->" % k
            if a not in readme or b not in readme:
                bad.append("README lacks table " + k)
                continue
            body = readme.split(a)[1].split(b)[0].strip()
            if body != t[k].strip():
                bad.append("README table %s differs from the script" % k)
        o = t["_r3"]
        claims = [(abs(o["check140"] - 1.62) < 0.005, "run 140's 1.62 reproduced"),
                  (rows["W0"]["verdict"].startswith("FAILED"), "two abreast fails"),
                  (rows["W1-3"]["verdict"].startswith("FAILED"), "3 on a 53 ft flatbed fails"),
                  (all(rows[k]["verdict"] == "meets R1" for k in ("W1-2", "W2", "W3", "W4")), "the four ways meet R1"),
                  (rows["W2"]["trucks"] == 5 and rows["W3"]["trucks"] == 10, "truck counts"),
                  (o["tip_person"] < TIP_CRIT, "a person between two abreast fails tip"),
                  (o["l3_gn"] < L_OVER and o["l3_ld"] < L_OVER and o["l2_rb"] < o["body_min_len"], "length saves no truck but on 53 ft")]
        for ok, what in claims:
            if not ok:
                bad.append("claim fails: " + what)
        for k in ("W1-2", "W2", "W3", "W4", "W1-3"):
            r = rows[k]
            if ("| %s | %s | %d | %d" % (k, r["way"], r["n"], r["trucks"])) not in readme:
                bad.append("README row %s" % k)
        print("check: " + ("OK" if not bad else "FAIL\n  " + "\n  ".join(bad)))
        sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
