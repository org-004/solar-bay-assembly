#!/usr/bin/env python3
"""Task 251: the pin side's floor per stage of bay 0 when a module's chain of holes is relaxed.

    python3 -I docs/rover-cell-pin-chain/pin_chain.py <plan.json> <layout.json> \
        --chain V0|V1|V2|V3 --reach checker|any [--arms 3|4] [any other pin_reach.py flag]

247's floor (`docs/rover-cell-pin-reach/pin_reach.py`, imported unchanged, which imports 242's
`pin_floor_c.py` and 234's `pin_floor.py` unchanged), with only the order inside a module
changed. Its `solve` is copied here with its per-module precedences (pin_reach.py lines 147-154)
replaced by `chain()` below; everything else (model, reach, legs, moves, one worker, the
deterministic limit, seed 1, the output) is 247's. lp = locate and pin, one visit, 5 s.

  V0  247's chain: lp h0, h2, h3, h1 one after another; the four swages after lp h1.
  V1  lp h0 then lp h2 in series (the locating pair); then lp h3 and lp h1 in any order, at the
      same time if two arms reach them; the four swages after both.
  V2  V1, and each hole's swage after its own lp only.
  V3  no order inside a module: every lp from the module's set; each swage after its own lp.
      A ceiling, not a proposal.

With --chain V0 the model is built constraint for constraint as 247's, so the output below the
first two lines is byte-identical to 247's file of the same flags.

  --exclude PATH  R5: pairs of steps of one module (arm, step; arm, step) that may not run at
                  the same time, because the two arms are under C16's 50 mm at the checker's
                  work poses (`gap_pairs.py --exclude`, `exclude_50mm.json`).
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "rover-cell-pin-reach"))
import pin_reach as pr  # noqa: E402  (247's, unchanged)

fc, pf, pp, MS = pr.fc, pr.pf, pr.pp, pr.MS
CHAIN = "V0"
EXCLUDE = []  # (arm, kind, m, h, arm, kind, m, h): --exclude, R5
TEXT = {
    "V0": "V0: the serial chain, lp h0, h2, h3, h1 in turn, swages after lp h1 (247)",
    "V1": "V1: lp h0 then h2 in series, then h3 and h1 in any order and at once; swages after all four lp",
    "V2": "V2: lp h0 then h2 in series, then h3 and h1 in any order and at once; each swage after its own lp",
    "V3": "V3: no order inside a module; each swage after its own lp (a ceiling)",
}


def chain(md, start, end, idx, m, rel, variant):
    """The precedences of module m's eight steps (rel: its release in solver units)."""
    lp = lambda h: idx[(m, h, "lp")]
    sw = lambda h: idx[(m, h, "swage")]
    if variant == "V0":
        o = pf.LOCATE_ORDER  # (0, 2, 3, 1), 234's pin_floor.py line 58
        md.Add(start[lp(o[0])] >= rel)
        for a, b in zip(o, o[1:]):
            md.Add(start[lp(b)] >= end[lp(a)])
        for h in range(4):
            md.Add(start[sw(h)] >= end[lp(o[-1])])
        return
    if variant in ("V1", "V2"):
        md.Add(start[lp(0)] >= rel)
        md.Add(start[lp(2)] >= end[lp(0)])
        md.Add(start[lp(3)] >= end[lp(2)])
        md.Add(start[lp(1)] >= end[lp(2)])
    else:  # V3
        for h in range(4):
            md.Add(start[lp(h)] >= rel)
    for h in range(4):
        if variant == "V1":
            md.Add(start[sw(h)] >= end[lp(3)])
            md.Add(start[sw(h)] >= end[lp(1)])
        else:
            md.Add(start[sw(h)] >= end[lp(h)])


def solve(M, modules, release, index_s=0.0, limit=60.0, workers=1):
    from ortools.sat.python import cp_model

    ops = fc.ops_of(modules)
    able = {i: M.able(m, h, kind) for i, (_, m, h, kind, _) in enumerate(ops)}
    for i in able:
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
        chain(md, start, end, idx, m, int(round(release.get(m, 0.0) * MS)), CHAIN)
    for an, x, m, h, bn, y, m2, h2 in EXCLUDE:  # R5: two arms too near to work these together
        i, j = idx.get((m, h, x)), idx.get((m2, h2, y))
        if i is None or j is None or (i, an) not in pres or (j, bn) not in pres:
            continue
        before = md.NewBoolVar("")
        md.Add(end[i] <= start[j]).OnlyEnforceIf([pres[(i, an)], pres[(j, bn)], before])
        md.Add(end[j] <= start[i]).OnlyEnforceIf([pres[(i, an)], pres[(j, bn)], before.Not()])
    work = md.NewIntVar(0, horizon, "work")
    # Indexes: one per distinct offset used, one more back when any is used.
    offs = sorted(
        {M.at[(an, op[1], op[2], op[3])][3] for i, op in enumerate(ops) for an in able[i]} - {0}
    )
    use = {k: md.NewBoolVar("use%d" % k) for k in offs}
    anyu = md.NewBoolVar("any")
    for i, op in enumerate(ops):
        for an in able[i]:
            k = M.at[(an, op[1], op[2], op[3])][3]
            if k:
                md.AddImplication(pres[(i, an)], use[k])
    for k in offs:
        md.AddImplication(use[k], anyu)
    if not offs:
        md.Add(anyu == 0)
    n_idx = md.NewIntVar(0, len(offs) + 1, "n")
    md.Add(n_idx == sum(use.values()) + anyu)
    ix = int(round(index_s * MS))
    span = md.NewIntVar(0, horizon + ix * (len(offs) + 1), "span")
    md.Add(span == work + ix * n_idx)
    for an in M.names:
        A = M.arms[an]
        nodes = [i for i in range(len(ops)) if an in able[i]]
        if not nodes:
            continue
        w = M.wait[an]
        qa = {i: M.at[(an,) + ops[i][1:4]][0] for i in nodes}
        qr = {i: M.at[(an,) + ops[i][1:4]][1] for i in nodes}
        lin = {i: M.leg[(an, ops[i][3], "approach")] for i in nodes}
        lout = {i: M.leg[(an, ops[i][3], "retreat")] for i in nodes}
        tin, tout = {}, {}
        for i in nodes:
            _, m, h, kind, _ = ops[i]
            best = A.move(w, qa[i]) + lin[i]
            for j in nodes:
                if j == i:
                    continue
                _, m2, h2, kind2, _ = ops[j]
                if (m2, h2) == (m, h) and kind2 == "lp" and kind == "swage":
                    best = 0.0
                    break
                best = min(best, lout[j] + A.move(qr[j], qa[i]) + lin[i])
            tin[i] = int(round(best * MS))
            tout[i] = int(round((lout[i] + A.move(qr[i], w)) * MS))
        ivs = []
        for i in nodes:
            pre = md.NewIntVar(-horizon, horizon, "")
            md.Add(pre == start[i] - tin[i])
            ivs.append(
                md.NewOptionalIntervalVar(
                    pre, tin[i] + int(round(ops[i][4] * MS)), end[i], pres[(i, an)], ""
                )
            )
            md.Add(work >= end[i] + tout[i]).OnlyEnforceIf(pres[(i, an)])
            md.Add(start[i] >= tin[i]).OnlyEnforceIf(pres[(i, an)])
        md.AddNoOverlap(ivs)
        arcs = []
        for i in nodes:
            _, m, h, kind, _ = ops[i]
            lit = md.NewBoolVar("")
            arcs.append((0, i + 1, lit))
            md.Add(start[i] >= int(round((A.move(w, qa[i]) + lin[i]) * MS))).OnlyEnforceIf(lit)
            lit = md.NewBoolVar("")
            arcs.append((i + 1, 0, lit))
            md.Add(work >= end[i] + int(round((lout[i] + A.move(qr[i], w)) * MS))).OnlyEnforceIf(
                lit
            )
            arcs.append((i + 1, i + 1, pres[(i, an)].Not()))
            for j in nodes:
                if j == i:
                    continue
                _, m2, h2, kind2, _ = ops[j]
                if (m2, h2) == (m, h) and kind == "lp" and kind2 == "swage":
                    t = 0.0
                else:
                    t = lout[i] + A.move(qr[i], qa[j]) + lin[j]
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
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        raise SystemExit("no solution within the limit")
    sched = []
    for i, op in enumerate(ops):
        an = [a for a in able[i] if sol.Value(pres[(i, a)])][0]
        sched.append(
            (sol.Value(start[i]) / MS, sol.Value(end[i]) / MS, an, op[0], M.at[(an,) + op[1:4]][2])
        )
    used = [k for k in offs if sol.Value(use[k])]
    return (
        sol.Value(span) / MS,
        max(0.0, sol.BestObjectiveBound() / MS),
        st == cp_model.OPTIMAL,
        sorted(sched),
        sol.Value(n_idx),
        used,
    )


def main(argv):
    global CHAIN
    if "--chain" not in argv:
        print(__doc__, file=sys.stderr)
        return 2
    i = argv.index("--chain")
    CHAIN = argv[i + 1]
    if CHAIN not in TEXT:
        raise SystemExit("--chain V0|V1|V2|V3")
    argv = argv[:i] + argv[i + 2 :]
    note = ""
    if "--exclude" in argv:
        i = argv.index("--exclude")
        ex = json.load(open(argv[i + 1]))
        EXCLUDE.extend(tuple(e[:8]) for e in ex["pairs"])
        note = (
            " R5: %d pairs of steps of one module by two arms whose least distance at the "
            "checker's work poses is under %.3f m may not overlap in time (%s)."
            % (len(EXCLUDE), ex["limit_m"], os.path.basename(argv[i + 1]))
        )
        argv = argv[:i] + argv[i + 2 :]
    print("Chain (task 251): %s.%s\n" % (TEXT[CHAIN], note))
    pr.solve = solve
    return pr.main(argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
