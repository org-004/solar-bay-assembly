"""Run 100: how a bay carried centred reaches the pile line.
Static/dynamic tipping of three concepts, 088's 14.3 deg check, the bay's settle term and the
revised floor by run 092's method. python3 -I tip_and_floor.py   (stdlib only, < 1 s)
Units SI. Basis words in comments: pub, der, ours."""
import math
g = 9.81
SLOPE = math.degrees(math.atan(0.15))          # 8.53 deg, 15 % (pub: NX slope limit)
# ---- bay (parts.md, bay_hardware.h) ----
M_BAY = 410.3                 # kg der
M_GRIP = 450.0                # kg at the grips incl. cradles (rover.md)
BAY_CG_ABOVE_AXIS = (291.6 * (0.124 + 0.015) + 23.5 * 0.08) / M_BAY   # der: rail top 0.124
EI = 4.18e5; L_OVER = 3.02   # der; hold_3 centre to plain end
# heights: pile top 1.1-1.8 (pub), saddle puts axis 0.10 above it (ours),
# carried with tube bottom over the saddle rim: +0.10 (ours), +0.10 Z correction up (field.md)
def bay_cg_carry(pile_top): return pile_top + 0.10 + 0.10 + 0.10 + BAY_CG_ABOVE_AXIS
A_X = A_Z = 2.0               # m/s^2, 092's acceleration (ours)
K_TYRE = 100e3                # N/m per wheel (099, ours)
ASME_TYRES, ASME_OUTRIG = 1 / 0.75, 1 / 0.85   # pub (B30.5 via SAE J765 charts)

def stab(masses, edge_y, beta_deg, dyn):
    """masses: list of (m, y, z, is_payload); edge at y=edge_y (tips toward +y).
    beta>0: ground falls toward +y. dyn: add payload inertia (a_y outward, a_z up-decel).
    Returns restoring/overturning ratio and S (N m, >0 stable)."""
    b = math.radians(beta_deg); rest = over = 0.0
    for m, y, z, pay in masses:
        gz = g * math.cos(b) + (A_Z if (dyn and pay) else 0.0)
        gy = g * math.sin(b) + (A_X if (dyn and pay) else 0.0)
        mom = m * ((edge_y - y) * gz - z * gy)   # >0 restoring
        if mom >= 0: rest += mom
        else: over -= mom
    return (rest / over if over > 0 else float('inf')), rest - over

def tip_angle(masses, edge_y, dyn, roll_k=None):
    """Slope (deg, toward the edge) at which it tips; tyre roll adds to the slope."""
    lo, hi = -60.0, 80.0
    def S(beta):
        phi = 0.0
        if roll_k:   # quasi-static roll on tyres from the payload's moment about the centreline
            for _ in range(5):
                bb = math.radians(beta + phi)
                mom = sum(m * ((y) * (g * math.cos(bb) + (A_Z if dyn and p else 0)) +
                               z * (g * math.sin(bb) + (A_X if dyn and p else 0)))
                          for m, y, z, p in masses)
                kz = roll_k - sum(m * g * z for m, y, z, p in masses)
                phi = math.degrees(mom / kz)
        return stab(masses, edge_y, beta + phi, dyn)[1]
    if S(lo) < 0: return lo
    for _ in range(80):
        mid = (lo + hi) / 2
        if S(mid) > 0: lo = mid
        else: hi = mid
    return lo

E_NOM, CORR = 0.38, 0.245    # load beyond near wheel line (ours, below); 092 worst X per end

def concept_a(m_r, T, h_r, pile_top, extra=None, outrigger=None, cw=0.0):
    hb = bay_cg_carry(pile_top)
    d = T / 2 + E_NOM + CORR
    ms = [(m_r, 0.0, h_r, False), (M_GRIP, d, hb, True)]
    if cw: ms.append((cw, -(T / 2 - 0.15), 0.4, False))
    edge = outrigger if outrigger else T / 2
    rk = None if outrigger else K_TYRE * T * T
    return ms, edge, rk, d, hb

def report_concept(name, ms, edge, rk, far_edge=None, wb=None):
    out = {}
    out['lvl_s'] = tip_angle(ms, edge, False, rk)
    out['lvl_d'] = tip_angle(ms, edge, True, rk)
    out['ratio_lvl_d'] = stab(ms, edge, 0, True)[0]
    out['ratio_x15_d'] = stab(ms, edge, SLOPE, True)[0]
    out['ratio_x15_up_d'] = stab(ms, edge, -SLOPE, True)[0]
    return out

def row(label, o):
    print(f"{label:46s} tip s {o['lvl_s']:5.1f}  d {o['lvl_d']:5.1f}  margin@15% d {o['lvl_d']-SLOPE:+5.1f}"
          f"  ratio lvl {o['ratio_lvl_d']:4.2f} x15 {o['ratio_x15_d']:4.2f} x15(line uphill) {o['ratio_x15_up_d']:4.2f}")

print(f"bay CG above axis {BAY_CG_ABOVE_AXIS:.3f} m; bay CG carried {bay_cg_carry(1.1):.2f}-{bay_cg_carry(1.8):.2f} m; 15 % = {SLOPE:.2f} deg")
print("\n== 088 check: 450 kg, rover 1000 kg, track 1.2, bay CG at 1.10 m, static, rigid ==")
for h_r in (0.3, 0.4, 0.5):
    for lab, y in (("0.9 m from centre", 0.9), ("0.9 m beyond wheel line", 1.5)):
        ms = [(1000, 0, h_r, False), (450, y, 1.10, True)]
        print(f"  rover CG {h_r} m, load {lab:24s}: tips at {tip_angle(ms, 0.6, False):5.1f} deg")
# find rover CG height reproducing 14.3 deg
for lab, y in (("from centre", 0.9), ("beyond wheel", 1.5)):
    lo, hi = 0.0, 3.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if tip_angle([(1000, 0, mid, False), (450, y, 1.10, True)], 0.6, False) > 14.3: lo = mid
        else: hi = mid
    print(f"  14.3 deg needs rover CG at {lo:.2f} m ({lab})")
print("  as the centred bay is now placed (track 1.2, rover 1000 kg, CG 0.5, pile top 1.1/1.8, 1.225 m reach):")
for pt in (1.1, 1.8):
    ms, e, rk, d, hb = concept_a(1000, 1.2, 0.5, pt)
    print(f"   pile top {pt}: static rigid {tip_angle(ms, e, False):5.1f}, static on tyres {tip_angle(ms, e, False, rk):5.1f},"
          f" dynamic on tyres {tip_angle(ms, e, True, rk):5.1f} deg")

print("\n== (a) side transfer: tip toward the line, worst pile top 1.8 m and 1.1 m ==")
for pt in (1.8, 1.1):
    for m_r in (600, 1000, 1500):
        for T in (1.0, 1.2, 1.6, 2.0):
            ms, e, rk, d, hb = concept_a(m_r, T, 0.5, pt)
            row(f"pile {pt} m_r {m_r} T {T} reach {d:.2f} CG {hb:.2f}", report_concept('a', ms, e, rk))
print("\n  counterweight (kg, 0.15 m inside far wheel, h 0.4) for ratio >= 1.33 dynamic on 15 % line downhill:")
for m_r in (600, 1000):
    for T in (1.0, 1.2, 1.6):
        need = None
        for cw in range(0, 6001, 10):
            ms, e, rk, d, hb = concept_a(m_r, T, 0.5, 1.8, cw=cw)
            b = math.radians(SLOPE)
            # ratio with roll: evaluate at slope + roll angle
            phi = 0.0
            for _ in range(5):
                bb = math.radians(SLOPE + phi)
                mom = sum(m * (y * (g * math.cos(bb) + (A_Z if p else 0)) + z * (g * math.sin(bb) + (A_X if p else 0))) for m, y, z, p in ms)
                phi = math.degrees(mom / (rk - sum(m * g * z for m, y, z, p in ms)))
            r = stab(ms, e, SLOPE + phi, True)[0]
            if r >= ASME_TYRES: need = (cw, phi); break
        print(f"   m_r {m_r} T {T}: counterweight {need[0] if need else '>6000'} kg (roll {need[1]:.1f} deg)" if need else f"   m_r {m_r} T {T}: >6000")
print("  ratio on tyres incl. roll, m_r 1000 T 1.2, no counterweight:")
for pt in (1.1, 1.8):
    for beta, lab in ((0, 'level'), (SLOPE, '15% line downhill'), (-SLOPE, '15% line uphill')):
        ms, e, rk, d, hb = concept_a(1000, 1.2, 0.5, pt)
        phi = 0.0
        for _ in range(5):
            bb = math.radians(beta + phi)
            mom = sum(m * (y * (g * math.cos(bb) + (A_Z if p else 0)) + z * (g * math.sin(bb) + (A_X if p else 0))) for m, y, z, p in ms)
            phi = math.degrees(mom / (rk - sum(m * g * z for m, y, z, p in ms)))
        print(f"   pile {pt} {lab:18s}: roll {phi:4.1f} deg, ratio {stab(ms, e, beta + phi, True)[0]:.2f}")
print("  slope (line downhill) at which (a) m_r 1000 T 1.2 tips, dynamic on tyres:",
      f"{tip_angle(*concept_a(1000,1.2,0.5,1.8)[:2], True, concept_a(1000,1.2,0.5,1.8)[2]):.1f} deg (pile 1.8),",
      f"{tip_angle(*concept_a(1000,1.2,0.5,1.1)[:2], True, concept_a(1000,1.2,0.5,1.1)[2]):.1f} deg (pile 1.1)")
# along-row slope: longitudinal tip, wheelbase 3.8 (099), bay accelerated along axis (insertion)
def along(m_r, h_r, hb, wb):
    ms = [(m_r, 0, h_r, False), (M_GRIP, 0, hb, True)]
    return tip_angle(ms, wb / 2, True)
print(f"  (a) along-row tip (wb 3.8, dyn insertion 2 m/s^2): {along(1000,0.5,bay_cg_carry(1.8),3.8):.1f} deg vs 8.53")

print("\n== (b) straddle portal: bay centred, +-0.245 correction, track 3.15, portal CG 1.2 ==")
for m_r in (1200, 1800, 2500):
    for T in (2.9, 3.15, 3.4):
        for pt in (1.8,):
            hb = bay_cg_carry(pt) + 0.05   # portal carries over pile tops incl. pile-top hardware (+0.05 ours)
            ms = [(m_r, 0, 1.2, False), (M_GRIP, CORR, hb, True)]
            row(f"pile {pt} m_r {m_r} T {T} CG {hb:.2f}", report_concept('b', ms, T / 2, K_TYRE * T * T))
print(f"  (b) along-row tip (wb 5.0): {along(1800,1.2,bay_cg_carry(1.8)+0.05,5.0):.1f} deg")

print("\n== (c) side transfer + line-side outrigger, foot 0.5 m past the line ==")
for m_r in (600, 1000):
    for pt in (1.8, 1.1):
        ms, e, rk, d, hb = concept_a(m_r, 1.2, 0.5, pt, outrigger=None)
        ms, e, rk, d, hb = concept_a(m_r, 1.2, 0.5, pt, outrigger=d + 0.5)
        row(f"pile {pt} m_r {m_r} T 1.2 foot at {e:.2f}", report_concept('c', ms, e, None))
        # tip away from line about far wheel, payload out: never; check far wheel with payload centred
        ms2 = [(m_r, 0, 0.5, False), (M_GRIP, 0, hb, True)]
        print(f"      away from line (bay centred, far wheel): tips at {tip_angle(ms2, 0.6, True, K_TYRE*1.44):.1f} deg")

print("\n== settle: the bay's overhang (R4) ==")
q = M_BAY * g / 10.616
sag = q * L_OVER**4 / (8 * EI); slope_tip = math.degrees(q * L_OVER**3 / (6 * EI))
f_cant = 1.875**2 / (2 * math.pi) * math.sqrt(EI / (M_BAY / 10.616 * L_OVER**4))
print(f"  q {q:.0f} N/m; tip sag {sag*1e3:.2f} mm, tip slope {slope_tip:.2f} deg; clamped cantilever {f_cant:.2f} Hz (099 FE 6.40; pinned 3.02)")
def waits(sag_g, f, zeta=0.01):
    A0 = sag_g * A_X / g
    w = 2 * math.pi * f
    return A0, {t: max(0.0, math.log(A0 / t) / (zeta * w)) for t in (0.19e-3, 0.5e-3, 1.36e-3)}
for lab, s, f in (("092 bare tube hold_4", 7.92e-3, 6.96), ("bay hold_3/7 clamped", sag, 6.40)):
    A0, w = waits(s, f)
    print(f"  {lab:22s}: residual {A0*1e3:.2f} mm; wait to 0.19 {w[0.19e-3]:.2f} s, 0.5 {w[0.5e-3]:.2f} s, 1.36 {w[1.36e-3]:.2f} s;"
          f" ZV {1/(2*f):.3f} s, ZVD {1/f:.3f} s")
print(f"  pinned grips 3.02 Hz: ZV {1/(2*3.02):.3f} s")
# placed bay's neck: field.md 0.26-0.52 deg up for q = 88 N/m, linear in q
print(f"  placed BAY neck tilts up {0.26*q/88:.2f}-{0.52*q/88:.2f} deg (x{q/88:.2f} of the bare tube); mismatch with new plain end"
      f" {0.26*q/88+slope_tip:.2f}-{0.52*q/88+slope_tip:.2f} deg vs 0.57 rigid / 1.64 compliant")
print(f"  pitch by differential cradle height over 4.576 m: 3 deg -> +-{4.576*math.tan(math.radians(3))/2:.3f} m")
# roll stability of the bay in an open saddle
mu, r = 0.3, 0.062
print(f"  bay in open saddle: friction torque {mu*M_BAY*g*r:.0f} N m; CG {BAY_CG_ABOVE_AXIS:.3f} m above axis -> unstable in roll;"
      f" slips at {math.degrees(math.asin(mu*r/BAY_CG_ABOVE_AXIS)):.1f} deg; wind 5 m/s on 25 m^2 at 0.3 m arm ~ {0.5*1.2*25*25*0.3:.0f} N m")

print("\n== rover roll mode on tyres, excited by the lateral move ==")
def roll_mode(m_r, T, H, h_r, y_b, h_b, zeta=0.05):
    K = K_TYRE * T * T
    I = m_r * (T * T + H * H) / 12 + m_r * h_r**2 + M_GRIP * (y_b**2 + h_b**2) + M_BAY * 2.382**2 / 12
    Keff = K - (m_r * h_r + M_GRIP * h_b) * g
    w = math.sqrt(Keff / I); f = w / (2 * math.pi)
    amp = M_GRIP * A_X * h_b / Keff * h_b
    wait = math.log(amp / 0.19e-3) / (zeta * w)
    return f, amp, wait
for lab, args in (("(a) 1000 kg T1.2", (1000, 1.2, 1.0, 0.5, 1.225, bay_cg_carry(1.8))),
                  ("(b) 1800 kg T3.15", (1800, 3.15, 2.7, 1.2, 0.245, bay_cg_carry(1.8) + 0.05))):
    f, amp, wait = roll_mode(*args)
    print(f"  {lab}: roll mode {f:.2f} Hz, residual at bay {amp*1e3:.1f} mm, unshaped wait to 0.19 mm at zeta 0.05 {wait:.1f} s, ZV {1/(2*f):.2f} s")

print("\n== floor, worst errors, 092 method (acceleration-limited 2 m/s^2) ==")
mv = lambda d: 2 * math.sqrt(d / A_X)
P2_092, P3_092, TOTAL_092 = mv(0.245), 1 / (2 * 6.96), 1.90
REST = TOTAL_092 - P2_092 - P3_092
print(f"  092: P2 {P2_092:.3f}, P3 {P3_092:.3f}, P6 {mv(0.1):.3f}, P7 {mv(0.02):.3f}, rest of P1,P4,P5,P8,P9 {TOTAL_092-P2_092-P3_092-mv(0.1)-mv(0.02):.3f}")
def p2(x, z=0.20, gate=0.05):
    tx = mv(x); t_gate = math.sqrt(2 * gate / A_X)   # last 'gate' m of a bang-bang move
    return max(tx, tx - t_gate + mv(z))
fa_roll = roll_mode(1000, 1.2, 1.0, 0.5, 1.225, bay_cg_carry(1.8))[0]
fb_roll = roll_mode(1800, 3.15, 2.7, 1.2, 0.245, bay_cg_carry(1.8) + 0.05)[0]
P3bay = 1 / (2 * 6.40)
for lab, x, roll_f, extra in (("(a) side transfer, T 1.2", 0.6 + E_NOM + CORR, fa_roll, 0.0),
                              ("(b) straddle", CORR, fb_roll, 0.0),
                              ("(c) outrigger, deploy 2 s", 0.6 + E_NOM + CORR, None, 2.0 - 0.1),
                              ("(c) outrigger, deploy 5 s", 0.6 + E_NOM + CORR, None, 5.0 - 0.1)):
    P2 = p2(x); P3 = P3bay + (1 / (2 * roll_f) if roll_f else 0.0)
    tot = REST + P2 + P3 + extra
    print(f"  {lab:28s}: X {x:.3f} m (peak {math.sqrt(A_X*x):.2f} m/s), P2 {P2:.2f}, P3 {P3:.3f}, extra {extra:.1f} -> floor {tot:.2f} s;"
          f" + roll lock by one rivet (2.0 s) {tot+2.0:.2f} s")

print("\n== (a) at wider tracks (floor and roll) ==")
for T in (1.6, 2.0):
    x = T / 2 + E_NOM + CORR
    f, amp, wait = roll_mode(1000, T, 1.0, 0.5, x, bay_cg_carry(1.8))
    P2 = p2(x); P3 = P3bay + 1 / (2 * f)
    ms, e, rk, d, hb = concept_a(1000, T, 0.5, 1.8)
    phi = 0.0
    for _ in range(5):
        mom = sum(m * (y * (g + (A_Z if p else 0)) + z * (A_X if p else 0)) for m, y, z, p in ms)
        phi = math.degrees(mom / (rk - sum(m * g * z for m, y, z, p in ms)))
    print(f"  T {T}: X {x:.3f} m, roll mode {f:.2f} Hz (residual {amp*1e3:.1f} mm), static+dyn roll on level {phi:.1f} deg,"
          f" P2 {P2:.2f}, P3 {P3:.3f} -> floor {REST+P2+P3:.2f} s")
