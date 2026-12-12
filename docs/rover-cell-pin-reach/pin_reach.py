#!/usr/bin/env python3
"""Task 247: the pin side's floor per stage of bay 0 when reach does not bind.

    python3 -I docs/rover-cell-pin-reach/pin_reach.py <plan.json> <layout.json> \
        --reach checker|any [--arms 3|4] [--index-s S] [--no-moves] [--limit S] [--bay N]

242's model (`docs/rover-cell-pin-floor/pin_floor_c.py --c-pins`, imported unchanged, which
imports 234's `pin_floor.py` unchanged): every pin arm locates, pins and swages (242's full tool
set; pin_arm_c's locate-pin legs are its swage legs); locate+pin 5 s, swage 3 s; the plan's least
legs; KR 20 joint trapezoids at datasheet speed after a 0.3 s ramp, track 1.5 m/s and 2 m/s²,
0.3 s settle; a module's locate-pins h0, h2, h3, h1 in turn and its swages after its last pin.
Only reach, the poses that come with it and the number of arms change:

  --reach checker  R1. An arm works a hole where the plan has it at that slot and hole (234's
                   pose map), else where the checker posed it from its present base and track
                   (`reach_poses.json`: `check_layout --report-out` on the probe layout that gives
                   the arm every hole; its approach and retreat poses, with the arm's own
                   least legs).
  --reach any      R2. Also every other hole: the rover indexes the tube along the lane by k
                   module pitches (1.144 m) so that the hole comes to the nearest slot where
                   the arm works the same hole number (plan or checker); the arm's pose is its
                   pose there, its moves from the same model. A step done so needs index k.
  --arms 4         R3. A fourth arm `pin_arm_d`, a KR 20 identical to pin_arm_c (its model,
                   speeds, track, legs, wait pose and poses, R2's reach), not placed: it is
                   given pin_arm_c's poses and nothing collides.
  --index-s S      Seconds an index: each distinct offset k != 0 used in the stage costs one
                   index, and returning to the stage's place one more (n = |offsets| + 1 when any
                   is used), added to the stage's span (no process while the tube moves). With
                   0 (the default) the figure is a relaxation: a true floor of any-reach work,
                   the tube's place shared by the arms left out.
  --no-moves       Every pin-arm move 0 s, its settle included (legs and process kept).

CP-SAT on the whole stage (242's per-arm circuits with each step's arm free), one worker, a
deterministic limit, seed 1: the same command prints the same file (with 242's 2 interleaved
workers an open stage's bound moved by 0.1 s between runs). A figure is
"proven" when the solver proves optimality, else the best span and the solver's bound are both
printed and their difference is the gap.
"""

import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "rover-cell-pin-floor"))
import pin_floor_c as fc  # noqa: E402  (242's, unchanged)

pf, pp = fc.pf, fc.pp
MS = pf.MS
PITCH = 1.144
D = "pin_arm_d"


def slot_poses(path):
    """{arm: {(slot, h, kind): (approach q7, retreat q7)}} from reach_poses.json."""
    raw = json.load(open(path))
    out = {}
    for an, d in raw["arms"].items():
        for k, v in d.items():
            s, h, kind = k.split("/")
            out.setdefault(an, {})[(int(s), int(h), kind)] = (
                v["qa"] + [v["track"]],
                v["qr"] + [v["track"]],
            )
    return out


class Model:
    def __init__(self, plan, layout, reach, n_arms, poses_path):
        fc.configure(True, False)
        self.plan, self.layout = plan, layout
        self.slots, app, ret, leg, wait = fc.gather(plan, layout)
        self.names = list(pp.PIN_ARMS) + ([D] if n_arms == 4 else [])
        self.arms = {
            a["name"]: pf.Arm(a, plan["figures"])
            for a in layout["arms"]
            if a["name"] in pp.PIN_ARMS
        }
        self.leg, self.wait = dict(leg), dict(wait)
        if n_arms == 4:
            self.arms[D] = self.arms["pin_arm_c"]
            self.wait[D] = wait["pin_arm_c"]
            for k in list(leg):
                if k[0] == "pin_arm_c":
                    self.leg[(D,) + k[1:]] = leg[k]
        chk = slot_poses(poses_path) if reach in ("checker", "any") else {}
        if n_arms == 4:
            chk[D] = chk.get("pin_arm_c", {})
        # (arm, slot, h) -> (approach q, retreat q, source); per kind
        self.at = {}
        nslot = 1 + max(self.slots.values())
        for an in self.names:
            src_an = "pin_arm_c" if an == D else an
            for m, s in self.slots.items():
                for h in range(4):
                    for kind in ("lp", "swage"):
                        qa, sa = pf.pose(app, self.slots, src_an, m, h, kind)
                        qr, _ = pf.pose(ret, self.slots, src_an, m, h, kind)
                        if qa is not None and qr is not None:
                            self.at[(an, m, h, kind)] = (qa, qr, "plan", 0)
                        elif (s, h, kind) in chk.get(an, {}):
                            qa, qr = chk[an][(s, h, kind)]
                            self.at[(an, m, h, kind)] = (qa, qr, "checker", 0)
            if reach != "any":
                continue
            for m, s in self.slots.items():
                for h in range(4):
                    for kind in ("lp", "swage"):
                        if (an, m, h, kind) in self.at:
                            continue
                        best = None
                        for s2 in sorted(range(-1, nslot + 1), key=lambda x: (abs(x - s), x)):
                            ms = [
                                m2
                                for m2, x in self.slots.items()
                                if x == s2
                                and (an, m2, h, kind) in self.at
                                and self.at[(an, m2, h, kind)][3] == 0
                            ]
                            if ms:
                                best = (s2, ms[0])
                                break
                        if best is None:
                            raise SystemExit("%s has no pose at hole %d anywhere" % (an, h))
                        qa, qr, src, _ = self.at[(an, best[1], h, kind)]
                        self.at[(an, m, h, kind)] = (
                            qa,
                            qr,
                            "index %+d (%s at slot %d)" % (s - best[0], src, best[0]),
                            s - best[0],
                        )

    def able(self, m, h, kind):
        return [an for an in self.names if (an, m, h, kind) in self.at]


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
        rel = int(round(release.get(m, 0.0) * MS))
        md.Add(start[idx[(m, pf.LOCATE_ORDER[0], "lp")]] >= rel)
        for a, b in zip(pf.LOCATE_ORDER, pf.LOCATE_ORDER[1:]):
            md.Add(start[idx[(m, b, "lp")]] >= end[idx[(m, a, "lp")]])
        last = idx[(m, pf.LOCATE_ORDER[-1], "lp")]
        for h in range(4):
            md.Add(start[idx[(m, h, "swage")]] >= end[last])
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


def process_bound(M, modules):
    forced = {an: 0.0 for an in M.names}
    total = 0.0
    for _, m, h, kind, p in fc.ops_of(modules):
        total += p
        a = M.able(m, h, kind)
        if len(a) == 1:
            forced[a[0]] += p
    who = max(forced, key=lambda a: forced[a])
    return forced[who], who, total / len(M.names)


def main(argv):
    if "--reach" not in argv or len(argv) < 5:
        print(__doc__, file=sys.stderr)
        return 2
    opt = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    reach = opt("--reach", "checker")
    n_arms = int(opt("--arms", "3"))
    index_s = float(opt("--index-s", "0"))
    limit = float(opt("--limit", "60"))
    bay = int(opt("--bay", "0"))
    no_moves = "--no-moves" in argv
    plan, layout = pp.load(argv[1]), pp.load(argv[2])
    M = Model(plan, layout, reach, n_arms, opt("--poses", os.path.join(HERE, "reach_poses.json")))
    if no_moves:
        pf.Arm.move = lambda self, q0, q1: 0.0
    mods = pf.stage_modules(layout, plan)
    windows = pp.stage_windows(plan, bay)
    sets = {}
    for s in plan["steps"]:
        mm = re.match(r"set module (\d+)$", s["what"])
        if mm and s.get("bay", 0) == bay:
            sets[int(mm.group(1))] = s["end"]
    log = lambda text: print(text, file=sys.stderr, flush=True)
    what = {
        "checker": "R1: reach as the checker allows from each arm's present base",
        "any": "R2: any arm at any hole (the rover indexes the tube)",
    }[reach]
    print(
        "# %s, bay %d: the pin side's floor per stage (s); %s; %d pin arms%s; %s; %s\n"
        % (
            plan["layout"],
            bay,
            what,
            n_arms,
            " (pin_arm_d = pin_arm_c's twin, unplaced)" if n_arms == 4 else "",
            "index %.1f s" % index_s if reach == "any" else "no index",
            "every pin-arm move 0 s" if no_moves else "moves as 242",
        )
    )
    print(
        "Every arm locates, pins and swages (242's R1 tools). Solver: CP-SAT, 1 worker, "
        "deterministic limit %.0f.\n" % limit
    )
    rows = []
    for k, ms in enumerate(mods):
        if not ms:
            continue
        o, _ = windows[k]
        rel = {m: sets[m] - o for m in ms}
        res = {}
        for label, r in (("free", {}), ("as set", rel)):
            log("stage %d: %s" % (k + 1, label))
            res[label] = solve(M, ms, r, index_s, limit)
            log(
                "  %.3f >= %.3f %s idx %d"
                % (
                    res[label][0],
                    res[label][1],
                    "proven" if res[label][2] else "open",
                    res[label][4],
                )
            )
        rows.append((k + 1, ms, rel, res, process_bound(M, ms)))

    def fig(r):
        return (
            "%.2f (proven)" % r[0]
            if r[2] or r[1] >= r[0] - 1e-6
            else "%.2f, bound %.2f, gap %.2f" % (r[0], r[1], r[0] - r[1])
        )

    def busiest(r):
        load = {}
        for t0, t1, an, op, src in r[3]:
            load[an] = load.get(an, 0.0) + (t1 - t0)
        an = max(load, key=lambda a: load[a])
        last = max(r[3], key=lambda x: x[1])
        return "%s %.0f s process; last step %s %s" % (an, load[an], last[2], last[3])

    print(
        "| stage | modules (slot) | module sets end | free | as set | indexes free; as set "
        "(offsets) | busiest arm, last step (free) | process: most one arm must do | "
        "process: total / arms |"
    )
    print("|---|---|---|---:|---:|---|---|---:|---:|")
    for k, ms, rel, res, pb in rows:
        print(
            "| %d | %s | %s | %s | %s | %d; %d (%s; %s) | %s | %.2f (%s) | %.2f |"
            % (
                k,
                ", ".join("%d (%d)" % (m, M.slots[m]) for m in ms),
                ", ".join("%d: %.2f" % kv for kv in sorted(rel.items())),
                fig(res["free"]),
                fig(res["as set"]),
                res["free"][4],
                res["as set"][4],
                ",".join("%+d" % x for x in res["free"][5]) or "-",
                ",".join("%+d" % x for x in res["as set"][5]) or "-",
                busiest(res["free"]),
                pb[0],
                pb[1],
                pb[2],
            )
        )
    for label in ("free", "as set"):
        print(
            "\nSum %s: %.2f (bound %.2f)"
            % (label, sum(r[3][label][0] for r in rows), sum(r[3][label][1] for r in rows))
        )
    print("\nSum process bound: %.2f" % sum(max(r[4][0], r[4][2]) for r in rows))
    print("\n## Reach used (arm: holes by slot/hole and where its pose comes from)\n")
    for an in M.names:
        by = {}
        for (a, m, h, kind), v in M.at.items():
            if a == an and kind == "lp":
                by.setdefault(v[2], set()).add("%d/%d" % (M.slots[m], h))
        print(
            "- %s: %s"
            % (
                an,
                "; ".join("%s: %s" % (src, " ".join(sorted(s))) for src, s in sorted(by.items())),
            )
        )
    for k, ms, rel, res, pb in rows:
        for label in ("free", "as set"):
            r = res[label]
            print(
                "\n## Stage %d, %s: %.2f s%s\n"
                % (k, label, r[0], "" if not r[4] else " (%d indexes)" % r[4])
            )
            for t0, t1, an, op, src in r[3]:
                print(
                    "- %7.2f - %7.2f %s %s%s"
                    % (t0, t1, an, op, "" if src == "plan" else " [%s]" % src)
                )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
