#!/usr/bin/env python3
"""Task 427: a module riveted onto two rails that differ in roll (and yaw).

Prints every R2 table of README.md. With --check, regenerates them, compares each with the
block between its markers in README.md and asserts the page's claims; exit 0 when all hold.
Standard library only.  Units: mm, N, MPa (N/mm^2), degrees where named.
"""
import math
import os
import sys

# ---- inputs (basis: P published, D derived, O ours) -------------------------------------------
A, B = 2382.0, 1134.0           # module length (x, across the tube) and width (y, along it)  P
ROWS = 1096.0                   # hole rows across the width (Jinko)                          P
SPAN400, SPAN790 = 400.0, 790.0  # rivet spans along a long side                               P / O (287)
MASS = 32.4                     # module, kg (Jinko)                                          P
G0 = 9.81
E_GL, NU_GL = 70e3, 0.22        # soda-lime glass                                             P (EN 572-1)
E_AL, G_AL = 69.5e3, 26.0e3     # aluminium 6063                                              P
FY_AL = 110.0                   # 6063-T5 min yield, ASTM B221 (T6: 172)                       P
GLASS_HS, GLASS_FT = 70.0, 120.0  # characteristic bending strength, EN 1863-1 / EN 12150-1     P
CELL_STRAIN = 770e-6            # Si cell: 100 MPa / 130 GPa, a low fracture stress           O
FASTENER_DESIGN = 1621.0        # uplift a rivet at 790/1,400 mm, -2,400 Pa (282)              D
RIVET_PULL = 1000.0             # least pull-together of a 1/4 in stainless bulbing rivet     O
STACK, STACK_HI = 9.7, 10.13    # 790 stack 7.2 (287) + 2.5 caged plate (292); +0.43 tol       D
GRIP_LO, GRIP_HI = 8.8, 10.8    # ABP-4U8-M9 grip range (Howmet 2023)                         P
FLANGE_W = 28.0                 # bottom flange width (Jinko)                                 P
ROLLS = [0.25, 0.5, 1.0, 1.5, 2.0]
KINK = 0.81                     # yaw kink between neighbouring rails (420)                   D
LIMITS = [("Canadian Solar manual v3.3 (2026), single-axis trackers", 0.5),
          ("NX Horizon manual, rails level within", 1.0),
          ("ASTM E1830 / IEC 61215:1993 twist test", 1.2)]

# Laminates: (name, D [N mm], z of the glass surface from the bending neutral plane, z of the cells)
def _d(t):
    return E_GL * t ** 3 / (12 * (1 - NU_GL ** 2))

CORE = 1.2  # cells + two interlayers, glass-glass (O)
LAMS = [
    ("glass-glass 2.0+2.0, plies slide (lower bound)", 2 * _d(2.0), 1.0, 1.0),
    ("glass-glass 2.0+2.0, bonded (upper bound)", E_GL / (12 * (1 - NU_GL ** 2)) * ((4 + CORE) ** 3 - CORE ** 3),
     (4 + CORE) / 2, CORE / 2),
    ("glass-backsheet 3.2", _d(3.2), 1.6, 2.05),
]
# Frame, two short sides twisting by the full roll: Saint-Venant J (O: open 150 mm^4, box 3,000)
FRAME_J = [("open section", 150.0), ("closed box chamber", 3000.0)]
BOX_AREA, BOX_T = 157.0, 1.5    # box chamber 18.5 x 8.5 enclosed, wall 1.5                   O


def twist(theta_deg, lam, j):
    """Ritz pure-twist field w = k x y over the whole module; an upper bound on stiffness."""
    th = math.radians(theta_deg)
    k = math.tan(th) / ROWS                     # twist rate set by the two rails (1/mm)
    name, d, z_gl, z_cell = lam
    u_lam = d * (1 - NU_GL) * k ** 2 * A * B    # bending energy of pure twist
    t_frame = G_AL * j * th / B                 # torque in each short side
    u_frame = 2 * 0.5 * t_frame * th
    u = u_lam + u_frame
    d400 = SPAN400 * math.tan(th)               # out-of-plane mismatch of the 4 rivet points
    d790 = SPAN790 * math.tan(th)
    p400 = 2 * u / d400                         # each rivet's force to pull the module flat
    p790 = 2 * u / d790
    wagner = k ** 2 * B ** 2 / 12               # membrane strain of a twisted strip (edge)
    s_glass = E_GL / (1 + NU_GL) * z_gl * k + E_GL * wagner
    e_cell = z_cell * k + wagner
    tau_frame = t_frame / (2 * BOX_AREA * BOX_T) if j > 1000 else G_AL * 2.0 * th / B
    s_frame = max(math.sqrt(3) * tau_frame, E_AL * wagner)
    return dict(k=k, u=u, d400=d400, d790=d790, p400=p400, p790=p790, s_glass=s_glass,
                e_cell=e_cell, s_frame=s_frame, wagner=wagner)


def worst(theta):
    """Largest force and stresses over the laminates and frames (the conservative case)."""
    rs = [twist(theta, lam, j) for lam in LAMS for _, j in FRAME_J]
    return {key: max(r[key] for r in rs) for key in rs[0]}


def gap_with_weight(theta, p400):
    """Gap left under the 4th rivet when the module lies on its rails under its own weight."""
    kt = p400 / (SPAN400 * math.tan(math.radians(theta)))   # N per mm of mismatch
    w4 = MASS * G0 / 4
    d = SPAN400 * math.tan(math.radians(theta))
    return max(0.0, d - w4 / kt)


def table_geometry():
    out = ["| Relative roll of the two rails | Mismatch at the 4th rivet, 400 span (mm) | at 790 span | "
           "Module corner off the plane of the other three (mm) | Twist by a short edge (°) | by the diagonal (°) |",
           "|---|---|---|---|---|---|"]
    diag = math.hypot(A, B)
    for th in ROLLS:
        t = math.tan(math.radians(th))
        out.append(f"| {th:.2f}° | {SPAN400 * t:.2f} | {SPAN790 * t:.2f} | {A * t:.1f} | "
                   f"{math.degrees(math.atan(A * t / ROWS)):.2f} | {math.degrees(math.atan(A * t / diag)):.2f} |")
    return out


def table_stiffness():
    out = ["| Laminate | Frame | Force a rivet at 1°, 400 span (N) | at 790 span (N) | Energy at 1° (N mm) |",
           "|---|---|---|---|---|"]
    for lam in LAMS:
        for fname, j in FRAME_J:
            r = twist(1.0, lam, j)
            out.append(f"| {lam[0]} | {fname} | {r['p400']:.1f} | {r['p790']:.1f} | {r['u']:.0f} |")
    return out


def table_forces():
    w4 = MASS * G0 / 4
    out = ["| Relative roll | Force a rivet, worst case (N) | / own weight a corner (79.5 N) | "
           "Gap left under its weight (mm) | Gap vs M9 spare (1.10 nominal, 0.67 at the stack's top) | "
           "/ rivet pull 1,000 N | / design uplift 1,621 N | Glass stress (MPa) | Cell strain (µε) | Frame stress (MPa) |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for th in ROLLS:
        r = worst(th)
        g = gap_with_weight(th, r["p400"])
        out.append(f"| {th:.2f}° | {r['p400']:.1f} | {r['p400'] / w4:.2f} | {g:.2f} | "
                   f"{'within' if g <= GRIP_HI - STACK_HI else 'over'} | {r['p400'] / RIVET_PULL:.3f} | "
                   f"{r['p400'] / FASTENER_DESIGN:.3f} | {r['s_glass']:.2f} | {r['e_cell'] * 1e6:.0f} | "
                   f"{r['s_frame']:.2f} |")
    return out


def roll_at(limit_fn):
    """Smallest roll (0.01° steps to 90°) at which limit_fn(roll) is true; None if never."""
    for i in range(1, 9001):
        th = i / 100
        if limit_fn(th):
            return th
    return None


def table_limits():
    w4 = MASS * G0 / 4
    rows = [
        ("Own weight no longer seats the 4th corner (gap opens)", lambda t: worst(t)["p400"] > w4),
        ("Gap under its weight over the M9's spare (rivet set without closing)",
         lambda t: gap_with_weight(t, worst(t)["p400"]) > GRIP_HI - STACK_HI),
        ("A rivet's 1,000 N cannot pull the flange down", lambda t: worst(t)["p400"] > RIVET_PULL),
        ("Twist preload is 10 % of a rivet's design uplift", lambda t: worst(t)["p400"] > 0.1 * FASTENER_DESIGN),
        ("Frame yields (6063-T5, 110 MPa)", lambda t: worst(t)["s_frame"] > FY_AL),
        ("Heat-strengthened glass at its characteristic 70 MPa", lambda t: worst(t)["s_glass"] > GLASS_HS),
        ("Cells at 770 µε (100 MPa, ours)", lambda t: worst(t)["e_cell"] > CELL_STRAIN),
    ]
    out = ["| What fails | Relative roll at which it does (linear, worst laminate and frame) | Basis |",
           "|---|---|---|"]
    for name, fn in rows:
        th = roll_at(fn)
        basis = "D (published limit, our stiffness)" if "70" in name or "6063" in name or "1,621" in name \
            else "D / O"
        out.append(f"| {name} | {('%.2f°' % th) if th else 'never below 90°'} | {basis} |")
    for name, lim in LIMITS:
        out.append(f"| {name} | {lim:.2f}° | P |")
    return out


def table_yaw():
    k = math.radians(KINK)
    out = ["| Kink of 0.81° between a module's two rails | Twist of the module | Gap at the flange (mm) | What uses it |",
           "|---|---|---|---|"]
    out.append(f"| In plan (yaw, a sideways bow) | none: rail tops stay in one plane | 0.00 | "
               f"pins' play across: 1.28 of 1.70 fitted (420); flange slides {SPAN400 / 2 * math.tan(k):.2f} across "
               f"a hat top 80 wide |")
    out.append(f"| In elevation (a sagging bow: each rail turns about its own length) | none | "
               f"{FLANGE_W * math.tan(k):.2f} at the flange's edge, {FLANGE_W / 2 * math.tan(k):.2f} at the rivet | "
               f"within the M9's spare ({GRIP_HI - STACK_HI:.2f}) even if never closed |")
    return out


def rates_table():
    """424's level faults a 1,000 modules, at the 1° rule and at a 0.5° rule (same model as 424)."""
    def phi(x):
        return 0.5 * (1 + math.erf(x / math.sqrt(2)))

    def rate(sig, lim_deg, play):
        lim = math.radians(lim_deg) * 62.0          # mm of hole arc difference (rail turns c/62)
        if play == 0:
            return 2 * phi(-lim / (sig * math.sqrt(2))) * 1000
        n, h = 1601, 8 * sig / 800                  # numeric 2-D integral over c1, c2 in +-8 sigma
        pdf = [math.exp(-0.5 * ((i - 800) * h / sig) ** 2) / (sig * math.sqrt(2 * math.pi)) * h for i in range(n)]
        ex = [math.copysign(max(0.0, abs((i - 800) * h) - play), (i - 800)) for i in range(n)]
        p = 0.0
        for i in range(n):
            if pdf[i] < 1e-14:
                continue
            for j in range(n):
                if abs(ex[i] - ex[j]) > lim:
                    p += pdf[i] * pdf[j]
        return p * 1000

    out = ["| Tube holes (424's σ) | Rail follows its hole (P1): 1° / 0.5° | Rail held level within the tab's ±0.93 (P2): 1° / 0.5° | P2 with a 10 mm tab (±1.93): 1° / 0.5° |",
           "|---|---|---|---|"]
    for name, sig in [("EN 1090-2 class 2 (σ 0.333)", 0.333), ("EN 1090-2 class 1 (σ 0.667)", 0.667)]:
        out.append(f"| {name} | {rate(sig, 1.0, 0):.1f} / {rate(sig, 0.5, 0):.1f} | "
                   f"{rate(sig, 1.0, 0.93):.2f} / {rate(sig, 0.5, 0.93):.2f} | "
                   f"{rate(sig, 1.0, 1.93):.2f} / {rate(sig, 0.5, 1.93):.2f} |")
    return out


TABLES = {"geometry": table_geometry, "stiffness": table_stiffness, "forces": table_forces,
          "limits": table_limits, "yaw": table_yaw, "rates": rates_table}


def check():
    here = os.path.dirname(os.path.abspath(__file__))
    text = open(os.path.join(here, "README.md")).read()
    ok = True
    for key, fn in TABLES.items():
        start, end = f"<!-- roll:{key} -->", f"<!-- roll:{key}:end -->"
        if start not in text:
            print(f"missing block {key}")
            ok = False
            continue
        block = text.split(start, 1)[1].split(end, 1)[0].strip()
        if block != "\n".join(fn()).strip():
            print(f"block {key} differs from the script")
            ok = False
    w4 = MASS * G0 / 4
    claims = [
        ("1° needs under 140 N a rivet (worst case)", worst(1.0)["p400"] < 140),
        ("own weight seats the module at 0.5° in every case", worst(0.5)["p400"] < w4),
        ("no gap under its weight at 0.5°", gap_with_weight(0.5, worst(0.5)["p400"]) == 0.0),
        ("at 1° the stiff case leaves a gap over the M9's spare", gap_with_weight(1.0, worst(1.0)["p400"]) > GRIP_HI - STACK_HI),
        ("glass under 15 MPa at 2°", worst(2.0)["s_glass"] < 15.0),
        ("cells under 200 µε at 2°", worst(2.0)["e_cell"] < 200e-6),
        ("frame under 10 MPa at 2°", worst(2.0)["s_frame"] < 10.0),
        ("damage limits all beyond 4°", min(roll_at(lambda t: worst(t)["s_glass"] > GLASS_HS),
                                           roll_at(lambda t: worst(t)["e_cell"] > CELL_STRAIN),
                                           roll_at(lambda t: worst(t)["s_frame"] > FY_AL)) > 4.0),
        ("M9 holds the stack", GRIP_LO <= STACK <= STACK_HI <= GRIP_HI),
        ("1° = 6.98 mm over 400", abs(SPAN400 * math.tan(math.radians(1)) - 6.98) < 0.01),
        ("Canadian Solar's 0.5° is the strictest published", min(l for _, l in LIMITS) == 0.5),
    ]
    for name, c in claims:
        if not c:
            print("claim fails:", name)
            ok = False
    print("check:", "ok" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.exit(check())
    for key, fn in TABLES.items():
        print(f"<!-- roll:{key} -->")
        print("\n".join(fn()))
        print(f"<!-- roll:{key}:end -->\n")
