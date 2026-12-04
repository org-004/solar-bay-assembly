"""Run 176, R2 (and R4's figures): the 8-module bay gripped at hold_2/hold_6.

The bay's centre of gravity sits 0.572 m off the masts' midpoint. This gives the
load on each mast and cradle, held and braking at 2 m/s^2, against the SERAPID
LinkLift LL30 (10 kN) and the cradle's grip_force (4.4 kN), and the tip ratio
along and across on a 15 % slope by run 100's criterion (>= 1.33, split-force
form as run 140 gives it in docs/rover-beneath/rover140.py on its branch).

python3 -I docs/r176/bay176.py   (stdlib only, < 1 s). SI units.
Basis of every input: pub (a maker or a standard), der (derived here or by the
run named), ours (assumed). The output prints each figure's basis.
"""
import math

g = 9.81
# ---------------- the bay (bay/bay_hardware.h, library parts.md) ----------------
PITCH = 1.144                 # der: module pitch 1,134 + 10 (parts.md)
RAIL0 = 0.160                 # der: first rail at Y 0.160 m from the plain end
M_MOD, M_RAIL = 32.4, 2.35    # pub (Jinko) / der (rail + strap + pins + bolt)
RHO = 7864.0                  # der: steel density used by parts.md
OD = 0.124                    # pub: tube OD
R_TUBE = OD / 2
MOD_CG_ABOVE_AXIS, RAIL_CG_ABOVE_AXIS = 0.124 + 0.015, 0.08   # run 100 (der)


def hold_y(k):                # bay_hardware.h Holds(): 1.144 k - 0.412 m
    return PITCH * k - 0.412


def tube_kg_m(wall):
    return math.pi * (OD - wall) * wall * RHO


def bay(n_mod, wall):
    """Mass, length and the CG above the tube's axis of an n-module bay."""
    length = 10.616 - (9 - n_mod) * PITCH          # 9.472 m for 8 modules
    m_tube = tube_kg_m(wall) * length
    m_rails, m_mods = (n_mod + 1) * M_RAIL, n_mod * M_MOD
    m = m_tube + m_rails + m_mods
    cg_z = (m_mods * MOD_CG_ABOVE_AXIS + m_rails * RAIL_CG_ABOVE_AXIS) / m
    # Along: tube uniform, rails at 0.160 + 1.144 k (k = 0..n), modules between
    # them; all three are symmetric about length / 2 (the neck's 0.1 m swage
    # is ignored, as parts.md does).
    rails_y = [RAIL0 + PITCH * k for k in range(n_mod + 1)]
    cg_y = (m_tube * length / 2 + M_RAIL * sum(rails_y)
            + M_MOD * sum((rails_y[i] + rails_y[i + 1]) / 2 for i in range(n_mod))) / m
    return {"m": m, "L": length, "cg_y": cg_y, "cg_z": cg_z, "m_tube": m_tube}


# ---------------- the rover (interfaces/rover_envelope.json; runs 140, 158) ----------------
M_ROVER, H_ROVER = 1500.0, 0.45      # ours (140): mass and CG height
TRACK, WB = 1.10, 4.60               # der (140); wheels at the masts' Y
SIDE_SHIFT = 0.245                   # der (140): cradle shift across
LL30_N = 10000.0                     # pub (158): SERAPID LinkLift LL30 rated load
CLAMP_RATED_N = 6500.0               # pub (158): SCHUNK PGN-plus-P 200-2
GRIP_N = 4400.0                      # der (140): grip_force per cradle
M_MAST_MOVING = 80.0                 # ours: mast stages + cradle + clamp + side-shift lifted by one LL30 (no maker's mass; rover.md "mast mass unknown")
MU = 0.3                             # ours: friction, cradle pads on galvanized tube
A_BRAKE = 2.0                        # the task: 2 m/s^2 (099's cell accel; run 100's dynamic term)
A_X = A_Z = 2.0                      # run 100's criterion: 2 m/s^2 outward + 2 m/s^2 vertical on the payload
SLOPE = math.degrees(math.atan(0.15))
TIP_MIN = 1.33                       # run 100's criterion
# Heights in the field (run 140's entry: bay raised over the seat; field.md)
SEAT, MOD_TOP, PILE_TOL_Z, C_V, STRAP_BOTTOM = 0.0877, 0.154, 0.020, 0.05, -0.095   # 140 (ours/pub)
K_TYRES = (None, 100e3, 300e3)       # rigid; 100 kN/m (model, ours); 300 kN/m (pub central, 128)


def stab_split(masses, edge_y, beta_deg, dyn):
    """Run 140's split form of run 100's criterion: weight inside the edge
    restores; lateral forces and weight beyond the edge overturn."""
    b = math.radians(beta_deg)
    rest = over = 0.0
    for m, y, z, pay in masses:
        gz = g * math.cos(b) + (A_Z if (dyn and pay) else 0.0)
        gy = g * math.sin(b) + (A_X if (dyn and pay) else 0.0)
        lever = edge_y - y
        if lever >= 0:
            rest += m * gz * lever
        else:
            over += m * gz * (-lever)
        over += m * gy * z
    return rest / over


def tilt_on_tyres(masses, beta, k_wheel, base):
    """Run 140's roll_angle: the body's extra tilt on its tyres (deg)."""
    phi = 0.0
    for _ in range(8):
        bb = math.radians(beta + phi)
        mom = sum(m * (y * (g * math.cos(bb) + (A_Z if p else 0)) +
                       z * (g * math.sin(bb) + (A_X if p else 0))) for m, y, z, p in masses)
        kz = k_wheel * base * base - sum(m * g * z for m, y, z, p in masses)
        phi = math.degrees(mom / kz)
    return phi


def tip(masses, edge, base):
    out = []
    for k in K_TYRES:
        phi = tilt_on_tyres(masses, SLOPE, k, base) if k else 0.0
        out.append(stab_split(masses, edge, SLOPE + phi, True))
    return out


CASES = [
    # name, modules, wall, grips (hold k), pile tops for tip
    ("8 mod, 124x3.0, hold_2/hold_6", 8, 0.0030, (2, 6)),
    ("8 mod, 124x4.3, hold_2/hold_6", 8, 0.0043, (2, 6)),
    ("9 mod, 124x3.0, hold_3/hold_7 (main)", 9, 0.0030, (3, 7)),
    ("9 mod, 124x4.0, hold_3/hold_7", 9, 0.0040, (3, 7)),
]

print("Run 176 R2: the bay's CG offset from the masts' midpoint; masts, cradles, tip.")
print("Basis: pub = maker/standard, der = derived here or by the run named, ours = assumed.")
print(f"Inputs: LL30 {LL30_N:.0f} N (pub, 158); clamp rated {CLAMP_RATED_N:.0f} N (pub, 158); grip_force {GRIP_N:.0f} N (der, 140);"
      f" moving mast mass {M_MAST_MOVING:.0f} kg (ours); mu {MU} (ours); rover {M_ROVER:.0f} kg at {H_ROVER} m (ours, 140);"
      f" track {TRACK} / wheelbase {WB} m (der, 140); 15 % = {SLOPE:.2f} deg; tip >= {TIP_MIN} (run 100).")
rows = []
for name, n, wall, (ka, kb) in CASES:
    b = bay(n, wall)
    ya, yb = hold_y(ka) - b["cg_y"], hold_y(kb) - b["cg_y"]   # masts from the bay's CG
    span = yb - ya
    mid_off = (ya + yb) / 2                                     # masts' midpoint from the CG
    share_a, share_b = yb / span, -ya / span                    # statics, two supports
    W = b["m"] * g
    print(f"\n== {name} ==")
    print(f"bay {b['m']:.1f} kg (der: tube {b['m_tube']:.1f} = {tube_kg_m(wall):.2f} kg/m x {b['L']:.3f} m, "
          f"{n + 1} rails, {n} modules); payload margin to 450 kg: {450 - b['m']:+.1f} kg")
    print(f"CG at Y {b['cg_y']:.3f} m from the plain end, {b['cg_z']*1000:.0f} mm over the axis (der);"
          f" masts hold_{ka} {ya:+.3f} / hold_{kb} {yb:+.3f} m from the CG, spacing {span:.3f};"
          f" CG {-mid_off:+.3f} m from their midpoint (der)")
    print(f"overhangs beyond the grips: plain end {hold_y(ka):.3f} m, neck end {b['L'] - hold_y(kb):.3f} m (der; the longer one"
          f" sets the grip's bending stress and the first mode, 50.5 MPa / 6.40 Hz at 3.020 m on 124x3.0, run 099)")
    # Held, level: bay shares + the moving mast parts.
    h_c = b["cg_z"] + R_TUBE                                     # CG over the cradle's contact
    fa, fb = W * share_a, W * share_b
    # Braking along at A_BRAKE: horizontal m a at h_c over the cradles, a couple
    # between them; worst sign puts it on the more loaded mast.
    dF = b["m"] * A_BRAKE * h_c / span
    # Run 100's dynamic: + 2 m/s^2 vertical on the payload, with braking.
    dyn = (g + A_Z) / g
    mast = M_MAST_MOVING * g
    for lab, f in ((f"hold_{ka}", fa), (f"hold_{kb}", fb)):
        held = f + mast
        brk = f + dF + mast
        brk_dyn = f * dyn + dF + M_MAST_MOVING * (g + A_Z)
        print(f"  mast at {lab}: bay share {f/W:.3f} = {f:6.0f} N (der); on the LL30 held {held:6.0f} N"
              f" ({held/LL30_N:.2f} of 10 kN); braking {A_BRAKE} m/s^2 {brk:6.0f} N ({brk/LL30_N:.2f});"
              f" braking + 2 m/s^2 up {brk_dyn:6.0f} N ({brk_dyn/LL30_N:.2f}); margin x{LL30_N/brk_dyn:.2f}")
    # Cradle along: the braking force m a is carried by friction at the two
    # cradles. Worst case: the lighter cradle takes half (equal stiffness).
    f_along = b["m"] * A_BRAKE
    f_lite = min(fa, fb) - dF
    cap_lite = MU * (f_lite + 2 * GRIP_N)
    need_grip = max(0.0, (f_along / 2 / MU - f_lite) / 2)
    cap_both = MU * (W + 4 * GRIP_N)
    print(f"  cradles along: braking force {f_along:.0f} N (der); lighter cradle {f_lite:.0f} N down, takes half"
          f" {f_along/2:.0f} N; friction capacity at grip_force {cap_lite:.0f} N (x{cap_lite/(f_along/2):.1f});"
          f" grip needed {need_grip:.0f} N of {GRIP_N:.0f} (ours mu); both cradles {cap_both:.0f} N (x{cap_both/f_along:.1f})")
    # Across: the run-100 lateral 2 m/s^2 on each cradle's share.
    lat = [f / g * A_X for f in (fa, fb)]
    print(f"  cradles across at {A_X} m/s^2: {lat[0]:.0f} / {lat[1]:.0f} N; mast-tip sway at 52 kN/m (der, 158):"
          f" {lat[0]/52e3*1000:.1f} / {lat[1]/52e3*1000:.1f} mm")
    # Clamp: holding the bay down when the cradle unloads (099: rails < 0 g on a
    # 25 mm step at 1.0 m/s). With grip_force per cradle the bay stays seated up to
    # an upward acceleration of g + grip / share.
    up = [g + GRIP_N / (f / g) for f in (fa, fb)]
    print(f"  clamp hold-down: the bay leaves the saddle at an upward {up[0]/g:.2f} g / {up[1]/g:.2f} g"
          f" (grip_force {GRIP_N:.0f} N over each share, der); clamp rated {CLAMP_RATED_N:.0f} N (pub) vs grip {GRIP_N:.0f} N: x{CLAMP_RATED_N/GRIP_N:.2f}")
    # Tip. Rover frame: Y along from the masts' midpoint, rover CG there (ours).
    tips = {}
    for pile in (1.47, 1.66):
        axis = pile + SEAT + MOD_TOP + PILE_TOL_Z + C_V - STRAP_BOTTOM   # entry height (140)
        hb = axis + b["cg_z"]
        across = [(M_ROVER, 0.0, H_ROVER + 0.05, False), (b["m"], SIDE_SHIFT, hb, True)]
        along = [(M_ROVER, 0.0, H_ROVER + 0.05, False), (b["m"], -mid_off, hb, True)]
        t_x = tip(across, TRACK / 2, TRACK)
        t_y = tip(along, WB / 2, WB)
        tips[pile] = (min(t_x), min(t_y))
        print(f"  tip, pile top {pile} m (axis {axis:.3f}, bay CG {hb:.3f} m): across (side-shift {SIDE_SHIFT}) rigid/100/300 kN/m"
              f" {t_x[0]:.2f}/{t_x[1]:.2f}/{t_x[2]:.2f}; along (CG {-mid_off:+.3f} m toward the downhill wheels)"
              f" {t_y[0]:.2f}/{t_y[1]:.2f}/{t_y[2]:.2f}  [>= {TIP_MIN}]")
    rows.append((name, b["m"], max(fa, fb) / W, (max(fa, fb) * dyn + dF + M_MAST_MOVING * (g + A_Z)),
                 tips[1.66 if ka == 2 else 1.47]))

print("\n== summary (worst of each) ==")
print("case | bay kg | near-mast share | worst LL30 load N (x margin) | tip across / along (worst tyres; pile 1.66 for hold_2/6, 1.47 for hold_3/7)")
for name, m, sh, ld, (tx, ty) in rows:
    print(f"{name} | {m:.1f} | {sh:.3f} | {ld:.0f} (x{LL30_N/ld:.2f}) | {tx:.2f} / {ty:.2f}")
