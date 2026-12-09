"""R2 figures for docs/rover-cell-tube-holes/README.md (task 424).

What a torque tube whose rail holes stray from their places does to the rails and the modules.

Run:   python3 -I docs/rover-cell-tube-holes/holes.py           # prints the tables, ~3 s
Check: python3 -I docs/rover-cell-tube-holes/holes.py --check   # exit 0 when the README's tables
                                                                 # match and the claims hold

Geometry (library parts.md, bay/bay_hardware.h, bay/sources.md "Tolerances"): rails at
Y = 160 + 1,144 k, each located by its tab (12 across x 2 along) in the tube's hole (Ø14) on top
of the tube (radius 62); the tab's play in the hole is +/-0.93 across (round the tube, 0.86 deg)
and +/-2.61 along. The rail's saddle is concentric with the tube, so a hole that sits off the
tube's top line by an arc c turns the rail round the tube by c / 62 rad, and the rail's top
(124 above the axis, where the module's pins are) moves across by 124 c / 62 = 2 c. A module
rests on two neighbouring rails; its pins have +/-3.65 of play along and +/-2.20 across
(+/-2.65 and +/-1.70 once the module's own hole tolerance is taken, as in task 420). The tracker
maker asks a module's two rails to be level within 1 deg (NX Horizon manual, bay/sources.md [S7]).

A hole's error has two parts: e along the tube (its pitch) and c round the tube (across).
Two ways the rail station may set a rail:
  P1  the rail follows its hole: tab centred, the rail's place and roll are the hole's
      (the spec's Context: "a rail whose hole is off moves with the hole")
  P2  the rail is held at its nominal place and level, using the tab's play: it moves only by
      what the hole's error exceeds the play by (the NX manual's "level the module rail")
Two ways the module station may set a module:
  fitted  centred on its two rails as sensed: each pin takes half the rails' difference
  blind   at its nominal place: each pin takes its rail's whole error
"""
import math
import pathlib
import sys

PITCH = 1144.0
R_TUBE = 62.0
H_TOP = 124.0
TAB_ALONG = 2.61
TAB_ACROSS = 0.93
ALONG, ACROSS = 3.65, 2.20          # the joint's play a pin, raw
ALONG_N, ACROSS_N = 2.65, 1.70      # net of the module's own hole tolerance (420)
LEVEL_DEG = 1.0                     # NX Horizon: a module's two rails level within 1 deg
L1_CAMERA = 0.34                    # the rail look's share of the tab's 0.93 (398, sensing.md)
ALPHA_STEEL = 11.7e-6               # per K, published
PITCHES = {8: 8, 9: 9, 10: 10}      # first to last hole of a bay of n modules: n pitches


def dead(x, play):
    """What an error leaves once a play of +/-play has taken it (P2)."""
    return math.copysign(max(0.0, abs(x) - play), x)


def tab_play(width, thick=2.0, hole=14.0):
    """The tab's play in its round hole: (along, across), mm. 12 x 2 in Ø14 gives 2.61, 0.93."""
    r = hole / 2
    return math.sqrt(r * r - (width / 2) ** 2) - thick / 2, math.sqrt(r * r - (thick / 2) ** 2) - width / 2


def rail(e, c, policy, tab=(TAB_ALONG, TAB_ACROSS)):
    """A rail's error along (mm), across at its top (mm) and roll (rad) from its hole's e, c."""
    if policy == "P1":
        along, roll = e, c / R_TUBE
    else:
        along, roll = dead(e, tab[0]), dead(c, tab[1]) / R_TUBE
    return along, H_TOP * roll, roll


def module(r1, r2, how):
    """A module on two rails: its worst pin along, across, and the rails' level difference (deg)."""
    if how == "fitted":
        al, ac = abs(r1[0] - r2[0]) / 2, abs(r1[1] - r2[1]) / 2
    else:
        al, ac = max(abs(r1[0]), abs(r2[0])), max(abs(r1[1]), abs(r2[1]))
    return al, ac, math.degrees(abs(r1[2] - r2[2]))


def pair(a, policy, how, kind):
    """Worst pair: neighbouring holes off by +a and -a, along (kind 'e') or round (kind 'c')."""
    h1, h2 = ((a, 0.0), (-a, 0.0)) if kind == "e" else ((0.0, a), (0.0, -a))
    return module(rail(*h1, policy), rail(*h2, policy), how)


def f2(x):
    return f"{x:.2f}"


def verdict(x, raw, net):
    if x <= net:
        return f"within ({f2(raw - x)} spare)"
    if x <= raw:
        return f"within raw, over net by {f2(x - net)}"
    return f"**over by {f2(x - raw)}**"


# ---------------------------------------------------------------- R1: the figures over a bay
def r1_table():
    rows = []
    for n in (8, 9, 10):
        span = PITCHES[n] * PITCH / 1000.0
        rows.append((n, span, 0.05 * span, ALPHA_STEEL * 30 * span * 1000))
    out = ["<!-- holes:r1 -->",
           "| Bay | First to last hole | Laser tube cutter, ±0.05 mm/m, accumulated | per pitch "
           "| Tube 30 K warmer than when drilled, accumulated | per pitch |",
           "|---|---|---|---|---|---|"]
    for n, span, laser, therm in rows:
        out.append(f"| {n} | {span:.3f} m | {f2(laser)} | {f2(laser / PITCHES[n])} | {f2(therm)} "
                   f"| {f2(therm / PITCHES[n])} |")
    out.append("<!-- holes:r1:end -->")
    return out


# ---------------------------------------------------------------- R2: worst pair, per hole
ALONG_ROWS = [(0.5, "half of class 2"), (1.0, "EN 1090-2 class 2 hole"),
              (2.0, "EN 1090-2 class 1 hole; class 2 spacing ±2 split"),
              (2.5, "EN 1090-2 class 1 spacing ±5 split"), (3.65, "the joint's raw play"),
              (5.0, "a gross misdrill")]
ACROSS_ROWS = [(0.25, ""), (0.5, ""), (0.93, "the tab's play across"),
               (1.0, "EN 1090-2 class 2 hole"), (1.5, ""), (2.0, "EN 1090-2 class 1 hole")]


def r2_along():
    out = ["<!-- holes:r2along -->",
           "| Hole off along, each of two neighbours (opposite ways) | Read as | Spacing off "
           "| P1 rail moves | P1 pin, fitted | P1 pin, blind | P2 rail moves | P2 pin, fitted "
           "| P1 fitted against ±3.65 (net 2.65) |",
           "|---|---|---|---|---|---|---|---|---|"]
    for a, what in ALONG_ROWS:
        f1 = pair(a, "P1", "fitted", "e")
        b1 = pair(a, "P1", "blind", "e")
        f2_ = pair(a, "P2", "fitted", "e")
        out.append(f"| {f2(a)} | {what} | {f2(2 * a)} | {f2(a)} | {f2(f1[0])} | {f2(b1[0])} "
                   f"| {f2(abs(dead(a, TAB_ALONG)))} | {f2(f2_[0])} | {verdict(f1[0], ALONG, ALONG_N)} |")
    out.append("<!-- holes:r2along:end -->")
    return out


def r2_across():
    out = ["<!-- holes:r2across -->",
           "| Hole off round the tube (arc), each of two neighbours (opposite ways) | Read as "
           "| P1 rail roll | P1 rail top across | P1 pin, fitted or blind | P1 rails' level "
           "difference (≤ 1°) | P2 rail roll | P2 pin | P2 level difference "
           "| P1 pin against ±2.20 (net 1.70) | P2 pin against ±2.20 (net 1.70) |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for c, what in ACROSS_ROWS:
        f1 = pair(c, "P1", "fitted", "c")
        p2 = pair(c, "P2", "fitted", "c")
        out.append(f"| {f2(c)} | {what} | {math.degrees(c / R_TUBE):.2f}° | {f2(H_TOP * c / R_TUBE)} "
                   f"| {f2(f1[1])} | {f1[2]:.2f}° | {math.degrees(dead(c, TAB_ACROSS) / R_TUBE):.2f}° "
                   f"| {f2(p2[1])} | {p2[2]:.2f}° | {verdict(f1[1], ACROSS, ACROSS_N)} "
                   f"| {verdict(p2[1], ACROSS, ACROSS_N)} |")
    out.append("<!-- holes:r2across:end -->")
    return out


# ---------------------------------------------------------------- R2: accumulated along the tube
def r2_accum():
    cases = [("Laser tube cutter, ±0.05 mm/m (published)", 0.05 * PITCH / 1000),
             ("Tube 30 K warmer than when drilled (derived)", ALPHA_STEEL * 30 * PITCH),
             ("0.25 mm a pitch (ours)", 0.25), ("1.0 mm a pitch (ours)", 1.0)]
    out = ["<!-- holes:accum -->",
           "| Accumulated error, same sign each pitch | Per pitch | Over a bay of 9 (9 pitches) "
           "| Pin, module fitted (P1) | Pin, blind from the first hole (P1) | Pin, blind from the "
           "middle hole (P1) | Pin, blind, P2 from the first hole |",
           "|---|---|---|---|---|---|---|"]
    for name, s in cases:
        n = PITCHES[9]
        out.append(f"| {name} | {s:.3f} | {f2(n * s)} | {f2(s / 2)} | {f2(n * s)} "
                   f"| {f2(n * s / 2)} | {f2(abs(dead(n * s, TAB_ALONG)))} |")
    out.append("<!-- holes:accum:end -->")
    return out


# ---------------------------------------------------------------- R2: the error that uses the joint up
def limits():
    lv = math.radians(LEVEL_DEG) * R_TUBE / 2          # c per hole for a 1 deg level difference
    rows = [
        ("Along, per hole, P1, module fitted or blind", ALONG, ALONG_N, "a"),
        ("Along, per hole, P2 (tab's ±2.61 first)", TAB_ALONG + ALONG, TAB_ALONG + ALONG_N, "a"),
        ("Along, accumulated over a bay of 9, P1 fitted (per pitch x 9)", 9 * 2 * ALONG, 9 * 2 * ALONG_N, "acc"),
        ("Along, accumulated over a bay of 9, P1 blind from the first hole", ALONG, ALONG_N, "acc"),
        ("Across, per hole, P1 (pin = 2 c)", ACROSS / 2, ACROSS_N / 2, "c"),
        ("Across, per hole, P1, rails level within 1°", lv, lv, "c"),
        ("Across, per hole, P2 (tab's ±0.93 first)", TAB_ACROSS + ACROSS / 2, TAB_ACROSS + ACROSS_N / 2, "c"),
        ("Across, per hole, P2, rails level within 1°", TAB_ACROSS + lv, TAB_ACROSS + lv, "c"),
        ("Across, per hole, P2 with the rail look's ±0.34 kept in the tab", TAB_ACROSS - L1_CAMERA + ACROSS / 2,
         TAB_ACROSS - L1_CAMERA + ACROSS_N / 2, "c"),
        ("Across, per hole, P2 with ±0.34 kept, level within 1°", TAB_ACROSS - L1_CAMERA + lv,
         TAB_ACROSS - L1_CAMERA + lv, "c"),
    ]
    out = ["<!-- holes:limits -->",
           "| Criterion | Hole error that uses it up (raw joint) | (net joint) | EN 1090-2 class 2 "
           "(±1 a hole) against raw | class 1 (±2 a hole) against raw |",
           "|---|---|---|---|---|"]
    res = {}
    for name, raw, net, kind in rows:
        if kind == "acc":
            c1 = c2 = "-"
        else:
            c1 = f"{'within' if 1.0 <= raw else 'over'}, {raw - 1.0:+.2f}"
            c2 = f"{'within' if 2.0 <= raw else 'over'}, {raw - 2.0:+.2f}"
        out.append(f"| {name} | {f2(raw)} | {f2(net)} | {c1} | {c2} |")
        res[name] = (raw, net)
    out.append("<!-- holes:limits:end -->")
    return out, res


# ---------------------------------------------------------------- R2: faults per 1,000 modules
def phi(x):
    return math.exp(-x * x / 2) / math.sqrt(2 * math.pi)


def rates(sigma, policy, tab=(TAB_ALONG, TAB_ACROSS), n=601, span=6.0):
    """Faults per 1,000 modules when each hole's e and c are normal(0, sigma), independent.

    Grid integration over the two neighbouring holes' errors (deterministic). Returns
    (along > 3.65, across > 2.20, level > 1 deg, any, hole beyond the P2 limits a tube)."""
    h = 2 * span / (n - 1)
    xs = [-span + i * h for i in range(n)]
    w = [phi(x) * h for x in xs]
    tot = sum(w)
    w = [x / tot for x in w]
    v = [x * sigma for x in xs]
    p_al = 0.0
    p_ac = 0.0
    p_lv = 0.0
    p_any = 0.0
    # along and across are independent: integrate each over the pair, combine "any" from the two
    for i, e1 in enumerate(v):
        r1a = rail(e1, 0.0, policy, tab)
        r1c = rail(0.0, e1, policy, tab)
        for j, e2 in enumerate(v):
            ww = w[i] * w[j]
            if abs(r1a[0] - rail(e2, 0.0, policy, tab)[0]) / 2 > ALONG:
                p_al += ww
            m = module(r1c, rail(0.0, e2, policy, tab), "fitted")
            if m[1] > ACROSS:
                p_ac += ww
            if m[2] > LEVEL_DEG:
                p_lv += ww
            if m[1] > ACROSS or m[2] > LEVEL_DEG:
                p_any += ww
    p_any = 1 - (1 - p_al) * (1 - p_any)
    return p_al * 1000, p_ac * 1000, p_lv * 1000, p_any * 1000


# scenarios: sigma for each hole's e and c (ours, from the published tolerances)
OUT_PER_HOLE = 1 - 0.8 ** (1 / 10)        # pv-tech: 20 % of components (10 holes a tube) off


def z_two_sided(p):
    lo, hi = 0.0, 10.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if math.erfc(mid / math.sqrt(2)) > p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


Z_LOT = z_two_sided(OUT_PER_HOLE)
SCENARIOS = [("EN 1090-2 class 2 held (±1 = 3 σ)", 1.0 / 3),
             ("EN 1090-2 class 1 held (±2 = 3 σ)", 2.0 / 3),
             ("Class 2 lot like pv-tech's (20 % of tubes with a hole beyond ±1)", 1.0 / Z_LOT),
             ("Class 1 lot like pv-tech's (20 % of tubes with a hole beyond ±2)", 2.0 / Z_LOT)]


def reject_rate(sigma, limit_c):
    """Share of tubes (10 holes) with any hole's c beyond limit_c, normal(0, sigma)."""
    p = math.erfc(limit_c / sigma / math.sqrt(2))
    return 1 - (1 - p) ** 10


TAB10 = tab_play(10.0)


def r2_rates():
    lv = TAB_ACROSS + math.radians(LEVEL_DEG) * R_TUBE / 2
    out = ["<!-- holes:rates -->",
           "| Holes made to (σ each way, ours) | σ | P1: along / across / level / any, a 1,000 modules "
           "| P2: along / across / level / any | P2 with a 10 mm tab: along / across / level / any "
           "| Tubes rejected if any hole is off round beyond "
           f"P2's level limit ({f2(lv)}) |",
           "|---|---|---|---|---|---|"]
    res = {}
    for name, s in SCENARIOS:
        a = rates(s, "P1")
        b = rates(s, "P2")
        t = rates(s, "P2", TAB10)
        rj = reject_rate(s, lv)
        res[name] = (a, b, rj, t)
        out.append(f"| {name} | {s:.3f} | {' / '.join(f'{x:.1f}' for x in a)} "
                   f"| {' / '.join(f'{x:.2f}' for x in b)} | {' / '.join(f'{x:.2f}' for x in t)} "
                   f"| {rj * 100:.2f} % |")
    out.append("<!-- holes:rates:end -->")
    return out, res


def tables():
    lim, lres = limits()
    rt, rres = r2_rates()
    out = r1_table() + [""] + r2_along() + [""] + r2_across() + [""] + r2_accum() + [""] + lim \
        + [""] + rt
    return out, (lres, rres)


def claims(res):
    lres, rres = res
    c1, c2, l2, l1 = (rres[n] for n, _ in SCENARIOS)
    c = []
    c.append(("along: a class 1 spacing of ±5 leaves a fitted pin within the raw ±3.65",
              pair(2.5, "P1", "fitted", "e")[0] < ALONG))
    c.append(("along: a module placed blind from the first hole is used up at 3.65 accumulated",
              lres["Along, accumulated over a bay of 9, P1 blind from the first hole"][0] == ALONG))
    c.append(("across: a hole off round by c moves the rail's top by 2 c", abs(rail(0, 1.0, "P1")[1] - 2.0) < 1e-9))
    c.append(("across: P1 used up at 1.10 per hole, under class 1's ±2",
              abs(lres["Across, per hole, P1 (pin = 2 c)"][0] - 1.10) < 1e-9))
    c.append(("across: P1 breaks the 1° level rule from 0.54 per hole",
              round(lres["Across, per hole, P1, rails level within 1°"][0], 2) == 0.54))
    c.append(("across: P2 moves the limit to 2.03 per hole (pin) and 1.47 (level)",
              round(lres["Across, per hole, P2 (tab's ±0.93 first)"][0], 2) == 2.03
              and round(lres["Across, per hole, P2, rails level within 1°"][0], 2) == 1.47))
    c.append(("class 1 held, P1: over 10 faults a 1,000 modules", c2[0][3] > 10))
    c.append(("class 2 held: P1 about 20 a 1,000 (all on the 1° level rule), P2 under 0.01",
              15 < c1[0][3] < 30 and c1[0][1] < 0.1 and c1[1][3] < 0.01))
    c.append(("class 1 held, P2: 1 to 10 a 1,000 (level rule), pins under 0.1", 1 < c2[1][3] < 10 and c2[1][1] < 0.1))
    c.append(("a 10 mm tab: plays 3.90 along, 1.93 across", tuple(round(x, 2) for x in TAB10) == (3.90, 1.93)))
    c.append(("class 1 held, P2 with a 10 mm tab: under 0.05 a 1,000", c2[3][3] < 0.05))
    c.append(("reject at receipt: 24 % of class 1 tubes, under 0.1 % of class 2", 0.2 < c2[2] < 0.3 and c1[2] < 0.001))
    c.append(("tab play reproduced from 12 x 2 in Ø14", tuple(round(x, 2) for x in tab_play(12.0)) == (2.61, 0.93)))
    c.append(("along never binds in any scenario (P1 under 0.1 a 1,000)",
              all(r[0][0] < 0.1 for r in rres.values())))
    c.append(("pv-tech reading: 2.2 % of holes off, z = 2.29", abs(OUT_PER_HOLE - 0.0221) < 0.0005
              and round(Z_LOT, 2) == 2.29))
    return c


def main():
    out, res = tables()
    text = "\n".join(out)
    if "--check" not in sys.argv:
        print(text)
        for name, ok in claims(res):
            print(f"{'ok  ' if ok else 'FAIL'} {name}")
        return 0
    readme = (pathlib.Path(__file__).parent / "README.md").read_text()
    bad = 0
    for block in text.split("\n\n"):
        if block.strip() not in readme:
            print(f"README differs from the script in block {block.strip().splitlines()[0]}")
            bad += 1
    for name, ok in claims(res):
        if not ok:
            print(f"claim no longer holds: {name}")
            bad += 1
    print("check: ok" if not bad else f"check: {bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
