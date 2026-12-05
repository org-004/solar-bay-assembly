#!/usr/bin/env python3
"""Task 218 (R2): a floor for each stage's pin side on v39's geometry.

    python3 -I docs/rover-cell-v39-time/pin_floor.py <plan.json> <layout.json> [--bay N]

Needs OR-tools (`python3 -m pip install ortools`; CP-SAT solves each stage to optimality).

What it is: the least time from a stage's opening until both pin arms are back at their wait
poses with every hole of the stage located, pinned and swaged, given
  - reach: which arm can work which hole. An arm reaches a hole when the plan has it at that
    hole in any stage (the slot, not the module, decides: stages put modules on the same three
    or four slots, offsets 0 / -3.432 / -5.720 m = 0 / 3 / 5 module pitches). This is 212's
    map: pin_arm_a slot 0, slot 1, slot 2 h0-h1; pin_arm_b slot 1 h2-h3, slot 2, slot 3.
  - process times: locate 3 s + pin 2 s at one visit, swage 3 s at its own visit (the layout's
    work rows); approach and retreat legs as the plan times them (the layout's leg law);
    settle 0.3 s after every move (layout/layout_plan_data.h).
  - the bay's order of holes (bay/bay_hardware.h, needs_of): a module's locate-pins run
    h0, h2, h3, h1 one after another, whichever arm does each (the next locate starts after
    the previous pin ends); every swage after the module's last pin. A swage may follow its
    own hole's pin at the same pose with no move or leg between (the plan does so for h1).
  - moves between holes at full joint speed: per joint a trapezoid with the datasheet speed
    (arm/arm_catalog.h) and acceleration speed / to_full_speed_s (0.3 s,
    layout/layout_motion.cc), the track at its speed and accel (the layout); the move takes
    the slowest joint's time, straight in joint space (no detour, no collision with the other
    arm; any collision-free path is at least as long joint by joint), plus settle.
  - poses: the plan's own (the move into a hole's approach ends at its approach pose; the move
    out of its retreat starts at its retreat pose). Where an arm does not visit a hole in this
    stage, its pose at the same slot and hole from another stage of the same plan.
It leaves out: the other arm (passing waits, shared space), pins_take (stage 1 has time for
it before its first module is set), and the module side.

Three figures per stage:
  free      every module set at the stage's opening: the pin side's own floor.
  as set    each module available when the plan's module_set ends: what the pin side could do
            behind the plan's module side.
  v39 split as set, with v39's assignment of hole steps to arms (the order still free): how
            much of 'as set' is the split and how much the order.
"""

import collections
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import planpath as pp  # noqa: E402

LOCATE_ORDER = (0, 2, 3, 1)
P_LOCATE_PIN = 5.0
P_SWAGE = 3.0
SETTLE = 0.3
TO_FULL = 0.3
MS = 1000


def catalog_speeds(model):
    text = open("arm/arm_catalog.h").read()
    at = text.index('"%s"' % model)
    m = re.search(r"joint_speed_deg_s = \{([^}]*)\}", text[at:])
    return [float(x) for x in m.group(1).split(",")]


def trapezoid(d, v, a):
    if d <= 1e-12:
        return 0.0
    if d >= v * v / a:
        return d / v + v / a
    return 2.0 * math.sqrt(d / a)


class Arm:
    def __init__(self, layout_arm, figures):
        self.name = layout_arm["name"]
        sp = catalog_speeds(layout_arm["model"])
        scale = layout_arm.get("speed_scale", 1.0)
        tf = figures.get("to_full_speed_s", TO_FULL)
        self.v = [math.radians(s) * scale for s in sp]
        self.a = [v / tf for v in self.v]
        tr = layout_arm["track"]
        self.tv, self.ta = tr["speed"] * scale, tr["accel"] * scale * scale

    def move(self, q0, q1):
        t = max(trapezoid(abs(q1[j] - q0[j]), self.v[j], self.a[j]) for j in range(6))
        t = max(t, trapezoid(abs(q1[6] - q0[6]), self.tv, self.ta))
        return t + SETTLE if t > 0 else 0.0


def stage_modules(layout, plan):
    out = []
    for st in layout["staging"]["stages"]:
        a, b = (int(x) for x in st["modules"].split("-"))
        n_mod = len(layout_modules(plan))
        out.append([m for m in range(a, b + 1) if m < n_mod])
    return out


def layout_modules(plan):
    return sorted({int(m.group(1)) for s in plan["steps"]
                   for m in [re.match(r"set module (\d+)$", s["what"])] if m})


def gather(plan, layout):
    """Poses, legs, waits, reach and module slots from the plan."""
    pitch_slots = {}
    mods = stage_modules(layout, plan)
    for k, st in enumerate(layout["staging"]["stages"]):
        off = round(-st["tube_offset_m"] / 1.144)
        for m in mods[k]:
            pitch_slots[m] = m - off
    app, ret, legs, wait = {}, {}, collections.defaultdict(list), {}
    for a in plan["arms"]:
        if a["name"] not in pp.PIN_ARMS:
            continue
        segs = a["segments"]
        for i, s in enumerate(segs):
            if s["kind"] == "move":
                if s["from"] == "wait":
                    wait[a["name"]] = s["path"][0]
                for end, lab, store in ((0, s["from"], ret), (-1, s["to"], app)):
                    m = re.match(r"(locate|pin|swage) (\d+)/(\d+) (approach|retreat)", lab)
                    if m:
                        kind = "swage" if m.group(1) == "swage" else "lp"
                        store.setdefault((a["name"], int(m.group(2)), int(m.group(3)), kind),
                                         s["path"][end])
            if s["kind"] in ("approach", "retreat"):
                st = plan_step(plan, s["step"])
                if not re.match(r"(locate|pin|swage) ", st):
                    continue
                kind = "swage" if st.startswith("swage") else "lp"
                legs[(a["name"], kind, s["kind"])].append(s["t1"] - s["t0"])
    leg = {k: min(v) for k, v in legs.items()}
    return pitch_slots, app, ret, leg, wait


_STEPS = {}


def plan_step(plan, n):
    if id(plan) not in _STEPS:
        _STEPS[id(plan)] = pp.steps_of(plan)
    return _STEPS[id(plan)][n]["what"]


def pose(store, slots, arm, m, h, kind):
    """The arm's pose at module m's hole h: its own, else the other kind's, else another
    module's on the same slot (nearest module first)."""
    for k in (kind, "lp" if kind == "swage" else "swage"):
        if (arm, m, h, k) in store:
            return store[(arm, m, h, k)], "own"
    cands = sorted((abs(m2 - m), m2) for m2 in slots if slots[m2] == slots[m] and m2 != m)
    for _, m2 in cands:
        for k in (kind, "lp" if kind == "swage" else "swage"):
            if (arm, m2, h, k) in store:
                return store[(arm, m2, h, k)], "module %d" % m2
    return None, None


def forced_bound(plan, layout, arms, modules):
    """A floor no schedule beats: for each arm, the holes only it reaches, their process and the
    shortest tour wait -> those visits -> wait (Held-Karp over the visits, the module's order
    of holes and the other arm left out). Returns {arm: (bound, visits)}."""
    slots, app, ret, leg, wait = gather(plan, layout)
    out = {}
    for an in pp.PIN_ARMS:
        other = [x for x in pp.PIN_ARMS if x != an][0]
        nodes = []
        for m in modules:
            for h in range(4):
                for kind, proc in (("lp", P_LOCATE_PIN), ("swage", P_SWAGE)):
                    if pose(app, slots, other, m, h, kind)[0] is None:
                        nodes.append((m, h, kind, proc))
        A, w, n = arms[an], wait[an], len(nodes)
        qa = [pose(app, slots, an, m, h, k)[0] for m, h, k, _ in nodes]
        qr = [pose(ret, slots, an, m, h, k)[0] for m, h, k, _ in nodes]
        lin = [leg[(an, k, "approach")] for _, _, k, _ in nodes]
        lout = [leg[(an, k, "retreat")] for _, _, k, _ in nodes]
        tr = [[0.0] * n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                if i != j:
                    # A swage at its own pin's pose with no move: only after the module's last
                    # pin, so only at the last hole located, or where the other arm can pin it.
                    m, h = nodes[i][:2]
                    same = (nodes[i][:2] == nodes[j][:2] and nodes[i][2] == "lp"
                            and nodes[j][2] == "swage"
                            and (h == LOCATE_ORDER[-1]
                                 or pose(app, slots, other, m, LOCATE_ORDER[-1], "lp")[0]
                                 is not None))
                    tr[i][j] = 0.0 if same else lout[i] + A.move(qr[i], qa[j]) + lin[j]
        INF = float("inf")
        best = [[INF] * n for _ in range(1 << n)]
        for j in range(n):
            best[1 << j][j] = A.move(w, qa[j]) + lin[j]
        for S in range(1, 1 << n):
            row = best[S]
            for j in range(n):
                v = row[j]
                if v == INF:
                    continue
                for k in range(n):
                    if S >> k & 1:
                        continue
                    T = S | (1 << k)
                    c = v + tr[j][k]
                    if c < best[T][k]:
                        best[T][k] = c
        full = (1 << n) - 1
        tour = min(best[full][j] + lout[j] + A.move(qr[j], w) for j in range(n)) if n else 0.0
        out[an] = (tour + sum(x[3] for x in nodes), n)
    return out


def solve_stage(plan, layout, arms, modules, release, assign=None, time_limit=120.0, floor=0.0,
                cap=None, workers=4):
    from ortools.sat.python import cp_model
    slots, app, ret, leg, wait = gather(plan, layout)
    ops = []  # (name, module, hole, kind, process)
    for m in modules:
        for h in LOCATE_ORDER:
            ops.append(("lp %d/%d" % (m, h), m, h, "lp", P_LOCATE_PIN))
        for h in (1, 3, 2, 0):
            ops.append(("swage %d/%d" % (m, h), m, h, "swage", P_SWAGE))
    able = {}
    for i, (_, m, h, kind, _) in enumerate(ops):
        able[i] = []
        for an in pp.PIN_ARMS:
            pa, _ = pose(app, slots, an, m, h, kind)
            pr, _ = pose(ret, slots, an, m, h, kind)
            if pa is not None and pr is not None:
                if assign is None or assign.get((m, h, kind)) == an:
                    able[i].append(an)
        if not able[i]:
            raise SystemExit("no arm for %s" % (ops[i][0],))
    md = cp_model.CpModel()
    horizon = 400 * MS
    start = [md.NewIntVar(0, horizon, "s%d" % i) for i in range(len(ops))]
    end = [md.NewIntVar(0, horizon, "e%d" % i) for i in range(len(ops))]
    for i, op in enumerate(ops):
        md.Add(end[i] == start[i] + int(round(op[4] * MS)))
    pres = {}
    for i in range(len(ops)):
        lits = []
        for an in able[i]:
            pres[(i, an)] = md.NewBoolVar("x%d%s" % (i, an))
            lits.append(pres[(i, an)])
        md.AddExactlyOne(lits)
    idx = {(op[1], op[2], op[3]): i for i, op in enumerate(ops)}
    for m in modules:
        rel = int(round(release.get(m, 0.0) * MS))
        md.Add(start[idx[(m, LOCATE_ORDER[0], "lp")]] >= rel)
        for a, b in zip(LOCATE_ORDER, LOCATE_ORDER[1:]):
            md.Add(start[idx[(m, b, "lp")]] >= end[idx[(m, a, "lp")]])
        last = idx[(m, LOCATE_ORDER[-1], "lp")]
        for h in range(4):
            md.Add(start[idx[(m, h, "swage")]] >= end[last])
    span = md.NewIntVar(int(math.floor(floor * MS)),
                        horizon if cap is None else int(math.floor(cap * MS)), "span")
    for an in pp.PIN_ARMS:
        A = arms[an]
        nodes = [i for i in range(len(ops)) if an in able[i]]
        arcs = []
        w = wait[an]
        # Redundant, for the bound: each op of this arm with the least time that must come
        # before it on the arm (its least incoming transition) and after the last (to wait).
        tin, tout = {}, {}
        for i in nodes:
            _, m, h, kind, _ = ops[i]
            qa, _ = pose(app, slots, an, m, h, kind)
            qr, _ = pose(ret, slots, an, m, h, kind)
            best = A.move(w, qa) + leg[(an, kind, "approach")]
            for j in nodes:
                if j == i:
                    continue
                _, m2, h2, kind2, _ = ops[j]
                if (m2, h2) == (m, h) and kind2 == "lp" and kind == "swage":
                    best = 0.0
                    break
                q2, _ = pose(ret, slots, an, m2, h2, kind2)
                best = min(best, leg[(an, kind2, "retreat")] + A.move(q2, qa)
                           + leg[(an, kind, "approach")])
            tin[i] = int(round(best * MS))
            tout[i] = int(round((leg[(an, kind, "retreat")] + A.move(qr, w)) * MS))
        ivs = []
        for i in nodes:
            pre = md.NewIntVar(-horizon, horizon, "")
            md.Add(pre == start[i] - tin[i])
            ivs.append(md.NewOptionalIntervalVar(pre, tin[i] + int(round(ops[i][4] * MS)), end[i],
                                                 pres[(i, an)], ""))
            md.Add(span >= end[i] + tout[i]).OnlyEnforceIf(pres[(i, an)])
            md.Add(start[i] >= tin[i]).OnlyEnforceIf(pres[(i, an)])
        md.AddNoOverlap(ivs)
        for i in nodes:
            _, m, h, kind, _ = ops[i]
            qa, _ = pose(app, slots, an, m, h, kind)
            qr, _ = pose(ret, slots, an, m, h, kind)
            lin = leg[(an, kind, "approach")]
            lout = leg[(an, kind, "retreat")]
            # depot -> i
            lit = md.NewBoolVar("")
            arcs.append((0, i + 1, lit))
            md.Add(start[i] >= int(round((A.move(w, qa) + lin) * MS))).OnlyEnforceIf(lit)
            # i -> depot
            lit = md.NewBoolVar("")
            arcs.append((i + 1, 0, lit))
            md.Add(span >= end[i] + int(round((lout + A.move(qr, w)) * MS))).OnlyEnforceIf(lit)
            # skip
            arcs.append((i + 1, i + 1, pres[(i, an)].Not()))
            for j in nodes:
                if j == i:
                    continue
                _, m2, h2, kind2, _ = ops[j]
                if (m2, h2) == (m, h) and kind == "lp" and kind2 == "swage":
                    t = 0.0
                else:
                    q2, _ = pose(app, slots, an, m2, h2, kind2)
                    t = lout + A.move(qr, q2) + leg[(an, kind2, "approach")]
                lit = md.NewBoolVar("")
                arcs.append((i + 1, j + 1, lit))
                md.Add(start[j] >= end[i] + int(round(t * MS))).OnlyEnforceIf(lit)
        arcs.append((0, 0, md.NewBoolVar("")))  # an arm with nothing to do
        md.AddCircuit(arcs)
    md.Minimize(span)
    sol = cp_model.CpSolver()
    sol.parameters.max_time_in_seconds = time_limit
    sol.parameters.num_workers = workers
    st = sol.Solve(md)
    if st == cp_model.INFEASIBLE and cap is not None:
        return None
    if st == cp_model.UNKNOWN and cap is not None:
        return (cap + 0.001, sol.BestObjectiveBound() / MS, False, [])
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        raise SystemExit("no solution (status %s)" % sol.StatusName(st))
    sched = []
    for i, op in enumerate(ops):
        an = [a for a in able[i] if sol.Value(pres[(i, a)])][0]
        sched.append((sol.Value(start[i]) / MS, sol.Value(end[i]) / MS, an, op[0]))
    lb = sol.BestObjectiveBound() / MS
    return sol.Value(span) / MS, lb, st == cp_model.OPTIMAL, sorted(sched)


def tour_bound(arm, nodes, merge_ok, app, ret, leg, wait, slots):
    """Held-Karp: the least time arm needs for its visits `nodes` [(m, h, kind, process)] from
    and back to its wait pose, process included, the order of holes left out. merge_ok(m, h)
    says a swage may follow its own hole's pin with no move."""
    an, A, n = arm.name, arm, len(nodes)
    if n == 0:
        return 0.0
    w = wait[an]
    qa = [pose(app, slots, an, m, h, k)[0] for m, h, k, _ in nodes]
    qr = [pose(ret, slots, an, m, h, k)[0] for m, h, k, _ in nodes]
    lin = [leg[(an, k, "approach")] for _, _, k, _ in nodes]
    lout = [leg[(an, k, "retreat")] for _, _, k, _ in nodes]
    tr = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j:
                same = (nodes[i][:2] == nodes[j][:2] and nodes[i][2] == "lp"
                        and nodes[j][2] == "swage" and merge_ok(*nodes[i][:2]))
                tr[i][j] = 0.0 if same else lout[i] + A.move(qr[i], qa[j]) + lin[j]
    INF = float("inf")
    best = [[INF] * n for _ in range(1 << n)]
    for j in range(n):
        best[1 << j][j] = A.move(w, qa[j]) + lin[j]
    for S in range(1, 1 << n):
        row = best[S]
        for j in range(n):
            v = row[j]
            if v == INF:
                continue
            trj = tr[j]
            for k in range(n):
                if S >> k & 1:
                    continue
                c = v + trj[k]
                T = best[S | (1 << k)]
                if c < T[k]:
                    T[k] = c
    full = (1 << n) - 1
    tour = min(best[full][j] + lout[j] + A.move(qr[j], w) for j in range(n))
    return tour + sum(x[3] for x in nodes)


def release_bound(arm, nodes, release, app, ret, leg, wait, slots):
    """A floor for one arm with the modules' sets: for each threshold r (a module's set), r +
    the process of the arm's visits on modules set at r or later + each such visit's least
    way in (from any other of its visits, or its wait pose) + its least way back to wait."""
    an, A = arm.name, arm
    if not nodes:
        return 0.0
    w = wait[an]
    qa = [pose(app, slots, an, m, h, k)[0] for m, h, k, _ in nodes]
    qr = [pose(ret, slots, an, m, h, k)[0] for m, h, k, _ in nodes]
    lin = [leg[(an, k, "approach")] for _, _, k, _ in nodes]
    lout = [leg[(an, k, "retreat")] for _, _, k, _ in nodes]
    best = 0.0
    for r in sorted({release.get(m, 0.0) for m, _, _, _ in nodes}):
        idx = [i for i, x in enumerate(nodes) if release.get(x[0], 0.0) >= r - 1e-9]
        work = 0.0
        for j in idx:
            way = A.move(w, qa[j]) + lin[j]
            for i in range(len(nodes)):
                if i != j:
                    if nodes[i][:2] == nodes[j][:2] and nodes[i][2] == "lp" and nodes[j][2] == "swage":
                        way = 0.0
                        break
                    way = min(way, lout[i] + A.move(qr[i], qa[j]) + lin[j])
            work += nodes[j][3] + way
        back = min(lout[i] + A.move(qr[i], w) for i in idx)
        best = max(best, r + work + back)
    return best


def floor_stage(plan, layout, arms, modules, release, workers=2, per_solve_s=30.0, log=None):
    """The least span over every assignment of the shared hole steps to the two arms. Each
    assignment gets a bound (Held-Karp per arm, the arm's work after each module's set, each
    module's own chain) and, in the order of that bound, its own schedule from CP-SAT with a
    time limit per assignment; an assignment whose bound reaches the best span found is not
    solved. Returns (best span found, a proven floor, schedule, assignments solved, in all):
    the floor is the least over the assignments of what each is proved to need (its optimum
    when CP-SAT proved it, else the larger of its bound and CP-SAT's bound), so the stage's
    true least span lies between the two figures, and equals both when they meet."""
    import itertools
    slots, app, ret, leg, wait = gather(plan, layout)
    ops = [(m, h, kind) for m in modules for h in range(4) for kind in ("lp", "swage")]
    able = {}
    for m, h, kind in ops:
        able[(m, h, kind)] = [an for an in pp.PIN_ARMS
                              if pose(app, slots, an, m, h, kind)[0] is not None]
    shared = [o for o in ops if len(able[o]) == 2]
    fixed = {o: able[o][0] for o in ops if len(able[o]) == 1}
    last = LOCATE_ORDER[-1]
    cands = []
    for choice in itertools.product(pp.PIN_ARMS, repeat=len(shared)):
        assign = dict(fixed)
        assign.update(zip(shared, choice))
        lb = 0.0
        for an in pp.PIN_ARMS:
            nodes = [(m, h, k, P_LOCATE_PIN if k == "lp" else P_SWAGE)
                     for (m, h, k), x in assign.items() if x == an]
            other_pins_last = lambda m, h, an=an: h == last or assign[(m, last, "lp")] != an
            if len(nodes) <= 16:
                lb = max(lb, tour_bound(arms[an], nodes, other_pins_last, app, ret, leg, wait,
                                        slots))
            lb = max(lb, release_bound(arms[an], nodes, release, app, ret, leg, wait, slots))
        for m in modules:  # a module's chain: its four locate-pins after its set, a swage
            lb = max(lb, release.get(m, 0.0) + 4 * P_LOCATE_PIN + P_SWAGE)
        cands.append((lb, choice, assign))
    cands.sort(key=lambda c: c[0])
    best, best_sched, solved, proven = None, None, 0, []
    for lb, choice, assign in cands:
        if best is not None and lb >= best - 1e-3:
            proven.append(lb)
            continue
        r = solve_stage(plan, layout, arms, modules, release, assign, time_limit=per_solve_s,
                        cap=None if best is None else best - 0.001, workers=workers)
        solved += 1
        if r is None:  # proved to need at least the best found
            proven.append(best)
            continue
        proven.append(r[0] if r[2] else max(lb, r[1]))
        if best is None or r[0] < best:
            best, best_sched = r[0], r[3]
            if log:
                log("  best %.3f after %d solved (bound %.3f)" % (best, solved, lb))
    floor = min(min(proven), best)
    return best, floor, best_sched, solved, len(cands)


def main(argv):
    if len(argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    plan = pp.load(argv[1])
    layout = pp.load(argv[2])
    bay = int(argv[argv.index("--bay") + 1]) if "--bay" in argv else 0
    arms = {a["name"]: Arm(a, plan["figures"]) for a in layout["arms"] if a["name"] in pp.PIN_ARMS}
    mods = stage_modules(layout, plan)
    slots, app, ret, leg, wait = gather(plan, layout)
    holes = pp.hole_steps(plan, bay)
    windows = pp.stage_windows(plan, bay)
    sets = {}
    for s in plan["steps"]:
        m = re.match(r"set module (\d+)$", s["what"])
        if m and s.get("bay", 0) == bay:
            sets[int(m.group(1))] = s["end"]
    log = lambda text: print(text, file=sys.stderr, flush=True)
    print("# %s, bay %d: the pin side's floor per stage (s)\n" % (plan["layout"], bay))
    print("Legs (the plan's, least): " + ", ".join(
        "%s %s %s %.3f" % (k[0], k[1], k[2], v) for k, v in sorted(leg.items())))
    print("\nJoint speeds (rad/s) %s, acceleration speed / 0.3 s; track %.2f m/s, %.2f m/s^2; "
          "settle %.1f s.\n" % (", ".join("%.3f" % v for v in arms["pin_arm_a"].v),
                                arms["pin_arm_a"].tv, arms["pin_arm_a"].ta, SETTLE))
    rows, details = [], []
    for k, ms in enumerate(mods):
        if not ms:
            continue
        o, c = windows[k]
        rel = {m: sets[m] - o for m in ms}
        assign = {}
        for (m, h), d in holes.items():
            if m in ms:
                assign[(m, h, "lp")] = d["locate"]
                assign[(m, h, "swage")] = d["swage"]
        log("stage %d: free" % (k + 1))
        free = floor_stage(plan, layout, arms, ms, {}, log=log)
        log("stage %d: as set" % (k + 1))
        asset = floor_stage(plan, layout, arms, ms, rel, log=log)
        v39f = solve_stage(plan, layout, arms, ms, {}, assign, time_limit=120.0, workers=2)
        v39s = solve_stage(plan, layout, arms, ms, rel, assign, time_limit=120.0, workers=2)
        borrowed = []
        for m in ms:
            for h in range(4):
                for an in pp.PIN_ARMS:
                    q, src = pose(app, slots, an, m, h, "swage")
                    if q is not None and src != "own":
                        borrowed.append("%s %d/%d from module %s" % (an[-1], m, h,
                                                                     src.split()[-1]))
        rows.append((k + 1, ms, c - o, rel, free, asset, v39f, v39s, borrowed))
        log("stage %d: free %.3f (floor %.3f), as set %.3f (floor %.3f)" % (
            k + 1, free[0], free[1], asset[0], asset[1]))
        details.append((k + 1, rel, free, asset))
    print("| stage | modules (slot) | plan span | module sets end (plan, from the stage's "
          "opening) | free: best / proven floor | as set: best / proven floor | v39's split, "
          "free | v39's split, as set | plan - best as set | assignments solved (free; as set) "
          "| poses from another stage |")
    print("|---|---|---:|---|---:|---:|---:|---:|---:|---|---|")
    for k, ms, span, rel, free, asset, v39f, v39s, borrowed in rows:
        print("| %d | %s | %.2f | %s | %.2f / %.2f | %.2f / %.2f | %.2f%s | %.2f%s | %.2f | "
              "%d of %d; %d of %d | %s |"
              % (k, ", ".join("%d (%d)" % (m, slots[m]) for m in ms), span,
                 ", ".join("%d: %.2f" % kv for kv in sorted(rel.items())), free[0], free[1],
                 asset[0], asset[1], v39f[0], "" if v39f[2] else " (>= %.2f)" % v39f[1],
                 v39s[0], "" if v39s[2] else " (>= %.2f)" % v39s[1], span - asset[0],
                 free[3], free[4], asset[3], asset[4], "; ".join(borrowed) or "-"))
    print("\nSum over the stages: plan %.2f, floor free %.2f, floor as set %.2f, v39's split as "
          "set %.2f s; proven floors free %.2f, as set %.2f s." % (
              sum(r[2] for r in rows), sum(r[4][0] for r in rows), sum(r[5][0] for r in rows),
              sum(r[7][0] for r in rows), sum(r[4][1] for r in rows), sum(r[5][1] for r in rows)))
    for k, rel, free, asset in details:
        for label, r in (("free", free), ("as set", asset)):
            print("\n## Stage %d, %s: %.2f s\n" % (k, label, r[0]))
            print("Each step's process (s from the stage's opening; lp = locate and pin):\n")
            for t0, t1, an, op in r[2]:
                print("- %7.2f - %7.2f %s %s" % (t0, t1, an, op))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
