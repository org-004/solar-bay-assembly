"""Three-arm floor under the pinned time model (b9927f6, src/layout_check.cc
PhaseTime :1959-2017, stage sum src/layout_stages.cc:175-183), with every step
time measured on rover_cell_v2 (check_layout rover_cell_v2 --checks time --steps).
Searches duty splits; prints the least bay time per split."""
import itertools, sys

TC = float(sys.argv[1]) if len(sys.argv) > 1 else 8.0   # tool_change_s (arms.py:199)
# measured on v2 (--steps):
RAIL_LEAD = [[12.30, 13.08, 11.56, 10.03], [11.54, 11.56, 10.03], [10.78, 10.03, 8.85]]
MOD_LEAD = [[11.82, 11.40, 11.45], [11.85, 11.46, 11.48], [12.45, 12.26, 12.27]]
BOLT_FIRST = [10.26, 9.50, 8.73]; BOLT = 7.81
LOC_FIRST, MOVE = 1.663, 1.422        # mean moves: first locate of a visit; hole to hole
MAG = 6.63                            # take a pin magazine (36 pins, once a bay)
BACK_M, BACK_P = 3.55, 2.07           # back to wait
TUBE_IN, CLAMP, TRANSFER, OUT = 15.66, 5.00, 7.62, 8.42

def chunk(n):   # n holes of one module by one arm: locate+pin each, swage each
    return 0.0 if n == 0 else 8 * n + LOC_FIRST + 2 * MOVE * (n - 1)

def phase(pieces):
    """pieces in step order: (arm, unit, lead, t). PhaseTime's simulation
    (3 arms, or a lead arm that also follows)."""
    free, lead_end = {}, {}
    for arm, k, lead, t in pieces:
        s = free.get(arm, 0.0)
        if not lead: s = max(s, lead_end.get(k, 0.0))
        if lead and k > 0: s = max(s, lead_end.get(k - 1, 0.0))
        free[arm] = s + t
        if lead: lead_end[k] = max(lead_end.get(k, 0.0), s + t)
    return max(free.values())

def stage(si, holes, bolter, first_tool, mods_order, m_holes_last=True):
    """holes: {arm: [n holes of module m of this stage]}; bolter: the arm that
    bolts; first_tool[arm]: 'bolt', 'pin' or 'grip'. Tool changes are charged
    in step order (layout_check.cc:2153-2182) and at the stage end (:2360-2378).
    Returns rails, modules, end."""
    tool = dict(first_tool)
    def run(pieces):            # pieces: (arm, unit, lead, t, tool needed)
        out = []
        for a, k, lead, t, w in pieces:
            if tool[a] != w:
                t += TC; tool[a] = w
            out.append((a, k, lead, t))
        return phase(out)
    R = RAIL_LEAD[si]
    rp = [("M", k, True, R[k], "grip") for k in range(len(R))]
    STAGE_RAILS = [[0, 1, 2, 3], [4, 5, 6], [7, 8, 9]]
    who = [bolter.get(g, "P2") if isinstance(bolter, dict) else bolter for g in STAGE_RAILS[si]]
    rp += [(who[k], k, False, BOLT_FIRST[si] if k == 0 else BOLT, "bolt") for k in range(len(R))]
    if bolter == "M":           # one arm leads and follows: rails then bolts, serial
        rp = [p for p in rp if p[2]] + [p for p in rp if not p[2]]
    rails = run(rp)
    mp, first = [], {a: True for a in holes}
    for j, m in enumerate(mods_order):
        mp.append(("M", j, True, MOD_LEAD[si][j], "grip"))
        for a in holes:
            n = holes[a][m]
            if n:
                t = chunk(n) + (MAG if si == 0 and first[a] else 0.0)
                first[a] = False
                mp.append((a, j, False, t, "pin"))
    if m_holes_last:            # the module arm's holes after all its leads
        mp = [p for p in mp if not (p[0] == "M" and not p[2])] + \
             [p for p in mp if p[0] == "M" and not p[2]]
    mods = run(mp)
    backs = [(BACK_M if a == "M" else BACK_P) + (TC if tool[a] != first_tool[a] else 0.0)
             for a in tool]
    end = max(backs + ([OUT] if si == 2 else []))
    return rails, mods, end

def best(arms_holes, bolter, first_tool):
    """least bay over hole counts per module (0-4 to each hole arm) and order."""
    tot = TUBE_IN + CLAMP + 2 * TRANSFER
    out = []
    for si in range(3):
        bestv = None
        for split in itertools.product(*[[c for c in itertools.product(range(5), repeat=len(arms_holes)) if sum(c) == 4]] * 3):
            holes = {a: [split[m][i] for m in range(3)] for i, a in enumerate(arms_holes)}
            for order in itertools.permutations(range(3)):
              for last in (True, False):
                r, m, e = stage(si, holes, bolter, first_tool, order, last)
                v = (r + m + e, r, m, e, holes, order)
                if bestv is None or v[0] < bestv[0]: bestv = v
        out.append(bestv); tot += bestv[0]
    return tot, out

SPLITS = {
  "a: one pin arm all holes, bolt arm":            (["P"], "B", {"M": "grip", "P": "pin", "B": "bolt"}),
  "b: two pin arms, P1 also bolts (P1 nut first)": (["P1", "P2"], "P1", {"M": "grip", "P1": "bolt", "P2": "pin"}),
  "b': two pin arms, P1 also bolts (P1 pin first)": (["P1", "P2"], "P1", {"M": "grip", "P1": "pin", "P2": "pin"}),
  "b2: two pin arms, bolts split as main's BOLTS_A": (["P1", "P2"], {g: "P1" for g in (0, 1, 2, 4, 5, 7)}, {"M": "grip", "P1": "pin", "P2": "pin"}),
  "d: b' plus the module arm sharing holes":   (["M", "P1", "P2"], "P1", {"M": "grip", "P1": "pin", "P2": "pin"}),
  "c1: module arm shares holes, pin arm, bolt arm": (["M", "P"], "B", {"M": "grip", "P": "pin", "B": "bolt"}),
  "c2: module arm bolts, two pin arms":             (["P1", "P2"], "M", {"M": "grip", "P1": "pin", "P2": "pin"}),
}
if __name__ == "__main__":
    print("tool_change_s =", TC)
    for name, (h, b, ft) in SPLITS.items():
        tot, st = best(h, b, ft)
        print("%-50s bay %.1f" % (name, tot))
        for s in st:
            print("    stage: %.1f = rails %.1f + modules %.1f + end %.2f; holes %s order %s"
                  % (s[0], s[1], s[2], s[3], s[4], s[5]))
