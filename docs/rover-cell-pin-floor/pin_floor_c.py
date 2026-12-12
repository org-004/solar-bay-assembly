#!/usr/bin/env python3
"""Task 242: the pin side's floor per stage of bay 0 (task 234's model and pose map), with
pin_arm_c as a full pin station and/or with every pin-arm move taking 0 s.

    python3 -I docs/rover-cell-pin-floor/pin_floor_c.py <plan.json> <layout.json> \
        [--c-pins] [--no-moves] [--bay N] [--limit S]

Imports 234's `docs/rover-cell-v41-time/pin_floor.py` (its poses, legs, reach by slot, move
model, bay order) unchanged and changes only what the flags name:
  --c-pins    pin_arm_c may locate and pin as well as swage, at every hole where the plan gives
              it a pose (234: swage only). Its pose for a locate-pin there is its swage pose at
              that hole (own, else the same slot's from another stage, as 234's swage poses), and
              its locate-pin legs are its own swage legs (approach 0.374, retreat 0.315 s).
  --no-moves  every pin-arm move (joint/track trapezoid and its 0.3 s settle) takes 0 s; the
              plan's approach and retreat legs and the process times (locate + pin 5 s, swage
              3 s) are kept.

How: CP-SAT on the whole stage with the arm of every step left free (234's per-assignment model
with `assign` open: a circuit per arm, moves as transition times, the bay's order as
precedences). Where that does not prove its optimum within the limit and pin_arm_c may pin, the
stage is split by which of pin_arm_c's locate-pins it does (2^n branches, n its pin holes in the
stage); without them (234's tool set) 234's own enumeration proves it instead. Each branch
is solved with a cap just under the best span found, so the stage's floor is the least over the
branches of what each is proved to need. A figure is "proven" when floor and
best meet; else both are printed and their difference is the gap.

The solver runs deterministically (interleaved search, a deterministic time limit), so the same
command prints the same file. 2 workers per solve.

Figures per stage: free (every module set at the stage's opening) and as set (each module from
the plan's module_set end), plus the pure process bound: the most process any one arm must do
(steps only it can do) and the stage's total process over 3 arms, moves and legs left out.
"""

import itertools
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "rover-cell-v41-time"))
import pin_floor as pf  # noqa: E402  (234's, unchanged)
import planpath as pp  # noqa: E402

MS = pf.MS
C = "pin_arm_c"
_gather_234 = pf.gather


def gather(plan, layout):
    """234's gather; pin_arm_c's locate-pin legs are its swage legs (it has none of its own)."""
    slots, app, ret, leg, wait = _gather_234(plan, layout)
    for d in ("approach", "retreat"):
        leg.setdefault((C, "lp", d), leg[(C, "swage", d)])
    return slots, app, ret, leg, wait


def configure(c_pins, no_moves):
    pf.SWAGE_ONLY = () if c_pins else (C,)
    pf.gather = gather
    if no_moves:
        pf.Arm.move = lambda self, q0, q1: 0.0


def ops_of(modules):
    ops = []  # (name, module, hole, kind, process)
    for m in modules:
        for h in pf.LOCATE_ORDER:
            ops.append(("lp %d/%d" % (m, h), m, h, "lp", pf.P_LOCATE_PIN))
        for h in (1, 3, 2, 0):
            ops.append(("swage %d/%d" % (m, h), m, h, "swage", pf.P_SWAGE))
    return ops


def able_of(plan, layout, modules):
    slots, app, ret, _, _ = gather(plan, layout)
    able = {}
    for _, m, h, kind, _ in ops_of(modules):
        able[(m, h, kind)] = [
            an
            for an in pp.PIN_ARMS
            if pf.pose(app, slots, an, m, h, kind)[0] is not None
            and pf.pose(ret, slots, an, m, h, kind)[0] is not None
        ]
    return able


def solve(plan, layout, arms, modules, release, allow=None, limit=60.0, cap=None, workers=2):
    """234's solve_stage with each step's arms limited to allow[(m, h, kind)] (a set) instead of
    one fixed arm, and a deterministic search. Returns None when no span below cap exists, else
    (span found, bound, proven, schedule)."""
    from ortools.sat.python import cp_model

    slots, app, ret, leg, wait = gather(plan, layout)
    ops = ops_of(modules)
    able = {}
    for i, (_, m, h, kind, _) in enumerate(ops):
        able[i] = [
            an
            for an in pp.PIN_ARMS
            if pf.pose(app, slots, an, m, h, kind)[0] is not None
            and pf.pose(ret, slots, an, m, h, kind)[0] is not None
            and (allow is None or an in allow[(m, h, kind)])
        ]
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
        md.Add(start[idx[(m, pf.LOCATE_ORDER[0], "lp")]] >= rel)
        for a, b in zip(pf.LOCATE_ORDER, pf.LOCATE_ORDER[1:]):
            md.Add(start[idx[(m, b, "lp")]] >= end[idx[(m, a, "lp")]])
        last = idx[(m, pf.LOCATE_ORDER[-1], "lp")]
        for h in range(4):
            md.Add(start[idx[(m, h, "swage")]] >= end[last])
    span = md.NewIntVar(0, horizon if cap is None else int(math.floor(cap * MS)), "span")
    for an in pp.PIN_ARMS:
        A = arms[an]
        nodes = [i for i in range(len(ops)) if an in able[i]]
        if not nodes:
            continue
        arcs = []
        w = wait[an]
        tin, tout = {}, {}
        for i in nodes:
            _, m, h, kind, _ = ops[i]
            qa = pf.pose(app, slots, an, m, h, kind)[0]
            qr = pf.pose(ret, slots, an, m, h, kind)[0]
            best = A.move(w, qa) + leg[(an, kind, "approach")]
            for j in nodes:
                if j == i:
                    continue
                _, m2, h2, kind2, _ = ops[j]
                if (m2, h2) == (m, h) and kind2 == "lp" and kind == "swage":
                    best = 0.0
                    break
                q2 = pf.pose(ret, slots, an, m2, h2, kind2)[0]
                best = min(
                    best, leg[(an, kind2, "retreat")] + A.move(q2, qa) + leg[(an, kind, "approach")]
                )
            tin[i] = int(round(best * MS))
            tout[i] = int(round((leg[(an, kind, "retreat")] + A.move(qr, w)) * MS))
        ivs = []
        for i in nodes:
            pre = md.NewIntVar(-horizon, horizon, "")
            md.Add(pre == start[i] - tin[i])
            ivs.append(
                md.NewOptionalIntervalVar(
                    pre, tin[i] + int(round(ops[i][4] * MS)), end[i], pres[(i, an)], ""
                )
            )
            md.Add(span >= end[i] + tout[i]).OnlyEnforceIf(pres[(i, an)])
            md.Add(start[i] >= tin[i]).OnlyEnforceIf(pres[(i, an)])
        md.AddNoOverlap(ivs)
        for i in nodes:
            _, m, h, kind, _ = ops[i]
            qa = pf.pose(app, slots, an, m, h, kind)[0]
            qr = pf.pose(ret, slots, an, m, h, kind)[0]
            lin = leg[(an, kind, "approach")]
            lout = leg[(an, kind, "retreat")]
            lit = md.NewBoolVar("")
            arcs.append((0, i + 1, lit))
            md.Add(start[i] >= int(round((A.move(w, qa) + lin) * MS))).OnlyEnforceIf(lit)
            lit = md.NewBoolVar("")
            arcs.append((i + 1, 0, lit))
            md.Add(span >= end[i] + int(round((lout + A.move(qr, w)) * MS))).OnlyEnforceIf(lit)
            arcs.append((i + 1, i + 1, pres[(i, an)].Not()))
            for j in nodes:
                if j == i:
                    continue
                _, m2, h2, kind2, _ = ops[j]
                if (m2, h2) == (m, h) and kind == "lp" and kind2 == "swage":
                    t = 0.0
                else:
                    q2 = pf.pose(app, slots, an, m2, h2, kind2)[0]
                    t = lout + A.move(qr, q2) + leg[(an, kind2, "approach")]
                lit = md.NewBoolVar("")
                arcs.append((i + 1, j + 1, lit))
                md.Add(start[j] >= end[i] + int(round(t * MS))).OnlyEnforceIf(lit)
        arcs.append((0, 0, md.NewBoolVar("")))
        md.AddCircuit(arcs)
    md.Minimize(span)
    sol = cp_model.CpSolver()
    sol.parameters.num_workers = workers
    sol.parameters.interleave_search = True
    sol.parameters.max_deterministic_time = limit
    sol.parameters.random_seed = 1
    st = sol.Solve(md)
    if st == cp_model.INFEASIBLE:
        if cap is None:
            raise SystemExit("infeasible stage")
        return None
    if st == cp_model.UNKNOWN:
        if cap is None:
            raise SystemExit("no solution within the limit")
        return (cap, sol.BestObjectiveBound() / MS, False, [])
    sched = []
    for i, op in enumerate(ops):
        an = [a for a in able[i] if sol.Value(pres[(i, a)])][0]
        sched.append((sol.Value(start[i]) / MS, sol.Value(end[i]) / MS, an, op[0]))
    return (
        sol.Value(span) / MS,
        sol.BestObjectiveBound() / MS,
        st == cp_model.OPTIMAL,
        sorted(sched),
    )


def floor_stage(plan, layout, arms, modules, release, limit, log):
    """(best span, proven floor, schedule, solves): the whole stage first; if unproven and
    pin_arm_c may pin, every split of pin_arm_c's locate-pins, capped by the best found."""
    r = solve(plan, layout, arms, modules, release, limit=limit)
    best, sched, solves = r[0], r[3], 1
    if r[2]:
        return best, best, sched, solves
    able = able_of(plan, layout, modules)
    split = [o for o, an in sorted(able.items()) if o[2] == "lp" and C in an and len(an) > 1]
    if not split:  # 234's tool set: 234's own proof (Held-Karp bounds, an assignment a solve)
        log("  whole stage %.3f >= %.3f; 234's enumeration" % (best, r[1]))
        b, fl, sc, n, _ = pf.floor_stage(plan, layout, arms, modules, release, workers=2)
        return (
            (b, fl, sc, solves + n) if b < best - 1e-6 else (best, max(fl, r[1]), sched, solves + n)
        )
    log(
        "  whole stage %.3f >= %.3f; %d branches on pin_arm_c's locate-pins"
        % (best, r[1], 2 ** len(split))
    )
    floors = []
    for choice in itertools.product((True, False), repeat=len(split)):
        allow = {o: set(an) for o, an in able.items()}
        for o, c in zip(split, choice):
            allow[o] = {C} if c else set(allow[o]) - {C}
        b = solve(plan, layout, arms, modules, release, allow, limit=limit, cap=best - 0.001)
        solves += 1
        if b is None:
            floors.append(best)
            continue
        if b[3]:
            best, sched = b[0], b[3]
        floors.append(b[0] if b[2] else b[1])
        log(
            "  branch %s: %s %.3f >= %.3f"
            % ("".join("c" if c else "-" for c in choice), "best" if b[3] else "open", b[0], b[1])
        )
    return best, min(min(floors), best), sched, solves


def process_bound(able, modules):
    """(the most process one arm must do, by whom; total process / 3)."""
    forced = {an: 0.0 for an in pp.PIN_ARMS}
    total = 0.0
    for (m, h, kind), an in able.items():
        p = pf.P_LOCATE_PIN if kind == "lp" else pf.P_SWAGE
        total += p
        if len(an) == 1:
            forced[an[0]] += p
    who = max(forced, key=lambda a: forced[a])
    return forced[who], who, total / 3.0


def main(argv):
    if len(argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    c_pins, no_moves = "--c-pins" in argv, "--no-moves" in argv
    configure(c_pins, no_moves)
    limit = float(argv[argv.index("--limit") + 1]) if "--limit" in argv else 60.0
    plan = pp.load(argv[1])
    layout = pp.load(argv[2])
    bay = int(argv[argv.index("--bay") + 1]) if "--bay" in argv else 0
    arms = {
        a["name"]: pf.Arm(a, plan["figures"]) for a in layout["arms"] if a["name"] in pp.PIN_ARMS
    }
    mods = pf.stage_modules(layout, plan)
    slots, app, ret, leg, wait = gather(plan, layout)
    windows = pp.stage_windows(plan, bay)
    sets = {}
    for s in plan["steps"]:
        m = re.match(r"set module (\d+)$", s["what"])
        if m and s.get("bay", 0) == bay:
            sets[int(m.group(1))] = s["end"]
    log = lambda text: print(text, file=sys.stderr, flush=True)
    tools = "pin_arm_c locates, pins and swages (R1)" if c_pins else "pin_arm_c swages only (234)"
    moves = "every pin-arm move 0 s (R2)" if no_moves else "moves as 234"
    print(
        "# %s, bay %d: the pin side's floor per stage (s); %s; %s\n"
        % (plan["layout"], bay, tools, moves)
    )
    print(
        "Legs (the plan's, least%s): " % ("; pin_arm_c lp = its swage legs" if c_pins else "")
        + ", ".join("%s %s %s %.3f" % (k[0], k[1], k[2], v) for k, v in sorted(leg.items()))
    )
    print("\nSolver: CP-SAT, 2 workers, interleaved, deterministic limit %.0f per solve.\n" % limit)
    rows, details = [], []
    for k, ms in enumerate(mods):
        if not ms:
            continue
        o, _ = windows[k]
        rel = {m: sets[m] - o for m in ms}
        log("stage %d: free" % (k + 1))
        free = floor_stage(plan, layout, arms, ms, {}, limit, log)
        log("stage %d: as set" % (k + 1))
        asset = floor_stage(plan, layout, arms, ms, rel, limit, log)
        able = able_of(plan, layout, ms)
        pb = process_bound(able, ms)
        borrowed, nopose = [], []
        for m in ms:
            for h in range(4):
                q, src = pf.pose(app, slots, C, m, h, "swage")
                if q is None:
                    nopose.append("%d/%d" % (m, h))
                elif src != "own":
                    borrowed.append("%d/%d from module %s" % (m, h, src.split()[-1]))
        rows.append((k + 1, ms, rel, free, asset, pb, borrowed, nopose))
        log(
            "stage %d: free %.3f (floor %.3f), as set %.3f (floor %.3f)"
            % (k + 1, free[0], free[1], asset[0], asset[1])
        )
        details.append((k + 1, free, asset))

    def fig(r):
        return (
            "%.2f (proven)" % r[0]
            if r[1] >= r[0] - 1e-6
            else "%.2f, floor %.2f, gap %.2f" % (r[0], r[1], r[0] - r[1])
        )

    print(
        "| stage | modules (slot) | module sets end (plan, from the stage's opening) | free | "
        "as set | process: most one arm must do | process: total / 3 | solves (free; as set) "
        "| pin_arm_c's poses from another stage | holes pin_arm_c has no pose at |"
    )
    print("|---|---|---|---:|---:|---:|---:|---|---|---|")
    for k, ms, rel, free, asset, pb, borrowed, nopose in rows:
        print(
            "| %d | %s | %s | %s | %s | %.2f (%s) | %.2f | %d; %d | %s | %s |"
            % (
                k,
                ", ".join("%d (%d)" % (m, slots[m]) for m in ms),
                ", ".join("%d: %.2f" % kv for kv in sorted(rel.items())),
                fig(free),
                fig(asset),
                pb[0],
                pb[1],
                pb[2],
                free[3],
                asset[3],
                "; ".join(borrowed) or "-",
                ", ".join(nopose) or "-",
            )
        )
    print(
        "\nSum over the stages: free %.2f (floor %.2f), as set %.2f (floor %.2f); process bound "
        "%.2f s (each stage's larger figure)."
        % (
            sum(r[3][0] for r in rows),
            sum(r[3][1] for r in rows),
            sum(r[4][0] for r in rows),
            sum(r[4][1] for r in rows),
            sum(max(r[5][0], r[5][2]) for r in rows),
        )
    )
    for k, free, asset in details:
        for label, r in (("free", free), ("as set", asset)):
            print("\n## Stage %d, %s: %.2f s\n" % (k, label, r[0]))
            print("Each step's process (s from the stage's opening; lp = locate and pin):\n")
            for t0, t1, an, op in r[2]:
                print("- %7.2f - %7.2f %s %s" % (t0, t1, an, op))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
