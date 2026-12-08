#!/usr/bin/env python3
"""The rivet chain of line K's binding place, planned and derived, by rivet arm (task 332).

  python3 -I docs/rover-cell-rivet-arm/timing.py REPORT_K REPORT_X MODEL_X [PLAN_X]

REPORT_*: check_layout --report-out files of rover_cell_line_k and of a candidate layout (each
point's approach, work and retreat joint poses). MODEL_X: the candidate's catalogue key.

Planned (from K's committed plan, bay 2 stage 4, the steady stop of README "The steady stop"):
the moves of rivet_arm_1a, the arm at place 1 whose chain binds the stop: its move from the wait
to the tack's approach, from the tack's retreat to the finish's approach, and back to the wait.

Derived: each of those moves re-timed with the candidate's catalogue joint speeds by the
checker's move law (1.5 x the largest |change| / speed over the six joints, + 0.3 s settle)
on the candidate's own poses (its report) against K's on K's poses: candidate move = K's planned
move x law(candidate) / law(K). The legs (approach, retreat: Cartesian, capped by the layout's
approach_legs / retreat_legs) and the 3.0 s rivets are the same for every arm. The chain at
place 1 is: module set ends -> move to the tack -> tack -> move to the finish -> finish; so the
stop changes by the change in those two moves, and the mix of three bays of 9 (5 module stops
each) and three of 8 (4) changes by that x 9 / 17 a module.
"""
import json
import sys

SPEEDS = {  # arm/arm_catalog.h, deg/s
    "kr20_r1810_2": (200.0, 175.0, 190.0, 430.0, 430.0, 630.0),
    "kr10_r1100_2": (300.0, 225.0, 330.0, 360.0, 360.0, 433.0),
    "ur10e": (120.0, 120.0, 180.0, 180.0, 180.0, 180.0),
}
K_PLAN = "rover_cell/plans/rover_cell_line_k.json"
K_S_PER_MODULE = 15.58  # README, line K (v52)
ARM = "rivet_arm_1a"
STOP = (331.13, 356.59)  # bay 2 stage 4 of K's plan


def law(a, b, model):
    if a is None or b is None:
        return 0.0
    d = max(abs(x - y) / v for x, y, v in zip(a, b, SPEEDS[model]))
    return 1.5 * d + 0.3 if d > 0 else 0.0


def poses(report_path, layout_path):
    rep = json.load(open(report_path))["report"]
    lay = json.load(open(layout_path))
    wait = [a for a in lay["arms"] if a["name"] == ARM][0]["wait_joints_deg"]
    pts = [p for p in rep["points"] if p.get("arm") == ARM and p["kind"] == "rivet"]
    return wait, pts


def moves(wait, pts, model, held):
    """Law times of wait->tack, tack->finish, finish->wait over the arm's modules (mean)."""
    by_mod = {}
    for p in pts:
        m, h = (int(x) for x in p["item"].split()[-1].split("/"))
        by_mod.setdefault(m, {})[h] = p
    out = []
    for m, hs in sorted(by_mod.items()):
        tack = [hs[h] for h in hs if h in held]
        fin = [hs[h] for h in hs if h not in held]
        if not tack or not fin:
            continue
        t, f = tack[0], fin[0]
        out.append((law(wait, t["approach_deg"], model), law(t["retreat_deg"], f["approach_deg"], model),
                    law(f["retreat_deg"], wait, model)))
    n = len(out)
    return tuple(sum(o[i] for o in out) / n for i in range(3))


def planned(plan_path, arm, stop):
    p = json.load(open(plan_path))
    segs = [g for g in [a for a in p["arms"] if a["name"] == arm][0]["segments"]
            if g["t0"] >= stop[0] - 1e-6 and g["t1"] <= stop[1] + 1e-6 and g["kind"] == "move"]
    return [(g["from"], g["to"], g["t1"] - g["t0"]) for g in segs]


def main(argv):
    rep_k, rep_x, model = argv[1], argv[2], argv[3]
    held_k = [0, 1]  # place 1's tack holes (line.rivets_held)
    lk = json.load(open(rep_k))["layout"]
    lx = json.load(open(rep_x))["layout"]
    wk, pk = poses(rep_k, "rover_cell/layouts/%s.json" % lk)
    wx, px = poses(rep_x, "rover_cell/layouts/%s.json" % lx)
    law_k = moves(wk, pk, "kr20_r1810_2", held_k)
    law_x = moves(wx, px, model, held_k)
    mv = planned(K_PLAN, ARM, STOP)
    print("K's planned moves of %s in the steady stop:" % ARM)
    for f, t, d in mv:
        print("  %-28s -> %-28s %.2f s" % (f, t, d))
    names = ("wait -> tack approach", "tack retreat -> finish approach", "finish retreat -> wait")
    # K's planned moves in the order above (the first three moves of the stop).
    kp = [d for _, _, d in mv][:3]
    print("| move | K planned s | law K (KR 20) s | law %s s | derived %s s |" % (model, model))
    print("|---|---|---|---|---|")
    der = []
    for i, nm in enumerate(names):
        d = kp[i] * law_x[i] / law_k[i] if law_k[i] > 0 else kp[i]
        der.append(d)
        print("| %s | %.2f | %.2f | %.2f | %.2f |" % (nm, kp[i], law_k[i], law_x[i], d))
    delta = (der[0] - kp[0]) + (der[1] - kp[1])
    print("chain at place 1 changes by %+.2f s a stop; mix %+.2f s a module -> derived %.2f s a module"
          % (delta, delta * 9 / 17, K_S_PER_MODULE + delta * 9 / 17))
    if len(argv) > 4:
        mx = planned(argv[4], ARM, (0, 1e9))
        print("candidate's plan: %d moves of %s, mean %.2f s" % (len(mx), ARM, sum(d for *_, d in mx) / len(mx)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
