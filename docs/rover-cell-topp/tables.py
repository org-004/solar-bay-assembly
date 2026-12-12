#!/usr/bin/env python3
"""Task 238's tables from run_all.sh's output (README.md).

    python3 -I docs/rover-cell-topp/tables.py OUT [--plan9 NAME] [--plan8 NAME] [--seed2 TAG]

R2: module_arm_a's bay-0 moves at 8 and 9, three ways (planned, joint-speed floor,
time-optimal), sums. R3: the other arms at 9 (and 8). R4: the physics plays. R5: a bound on
cycle_s at 8 and 9 and on the mix if every arm's moves took their time-optimal times, by
re-timing each stage's critical path (task 218's walk, docs/rover-cell-v39-time/planpath.py):
each move piece on the path shortened by its move's gain, pro rata of the piece; waits,
legs, work, transfers and exchanges held. A re-time, so a bound: other paths may bind and
the scheduler places nothing anew (218 found such bounds overstated a re-planned gain about
tenfold).
"""

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "rover-cell-v39-time"))
import planpath  # noqa: E402

ARMS = ["module_arm_a", "module_arm", "pin_arm_a", "pin_arm_b", "pin_arm_c", "bolt_arm"]
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


def load(path):
    with open(path) as f:
        return json.load(f)


def sums(rows, bay=0):
    r = [x for x in rows if bay is None or x["bay"] == bay]
    return {
        "n": len(r),
        "planned": sum(x["planned_s"] for x in r),
        "settled": sum(x["settled_s"] for x in r),
        "floor": sum(x["floor_s"] for x in r),
        "topp": sum(x["topp_s"] for x in r),
    }


def binds(rows, bay=0):
    """The binding constraints of the moves, by count."""
    c = {}
    for x in rows:
        if bay is None or x["bay"] == bay:
            c[x["binding"]] = c.get(x["binding"], 0) + 1
    return ", ".join("%s %d" % kv for kv in sorted(c.items(), key=lambda kv: -kv[1]))


def retime(plan_path, gains):
    """cycle_s and its re-timed bound; gains: {(arm, t0): planned_s - topp_s}."""
    plan = load(plan_path)
    bays = sorted({e["bay"] for e in plan["events"]})
    one, _ = planpath.bay_events(plan, 0)
    last, _ = planpath.bay_events(plan, bays[-1])
    span = last["bay_out"]["t1"] - one["tube_in"]["t0"]
    by_arm = {}
    on_path = 0.0
    for b in bays:
        for o, c in planpath.stage_windows(plan, b):
            for arm, kind, lo, hi, seg in planpath.stage_path(plan, o, c):
                if kind != "move" or seg is None:
                    continue
                g = gains.get((arm, round(seg["t0"], 6)))
                if g is None:
                    raise RuntimeError(
                        "no time-optimal time for %s's move at %.6f" % (arm, seg["t0"])
                    )
                share = g * (hi - lo) / (seg["t1"] - seg["t0"])
                by_arm[arm] = by_arm.get(arm, 0.0) + share
                on_path += share
    n = len(bays)
    return span / n, (span - on_path) / n, by_arm, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--plan9", default="rover_cell_v13")
    ap.add_argument("--plan8", default="rover_cell_v13_m8")
    ap.add_argument("--seed2", help="tag of a seed-2 plan of 8 run through run_all.sh (R7)")
    a = ap.parse_args()
    out = a.out
    w = sys.stdout.write
    rows = {}
    for tag in [a.plan9, a.plan8] + ([a.seed2] if a.seed2 else []):
        for arm in ARMS:
            p = os.path.join(out, "rows_%s_%s.json" % (tag, arm))
            if os.path.exists(p):
                rows[(tag, arm)] = load(p)
    w("## Sums over bay 0's moves (s; settle 0.3 s a move apart)\n\n")
    w(
        "| plan | arm | gate | moves | planned | planned + settle | joint-speed floor | time-optimal | gain | "
        "time-optimal at 0.87 | binding (moves) |\n|---|---|---|---|---|---|---|---|---|---|---|\n"
    )
    for (tag, arm), r in rows.items():
        s = sums(r["rows"])
        p87 = os.path.join(out, "rows87_%s_%s.json" % (tag, arm))
        t87 = "%.2f" % sums(load(p87)["rows"])["topp"] if os.path.exists(p87) else "-"
        w(
            "| %s | %s | %.2f | %d | %.2f | %.2f | %.2f | %.2f | %.2f | %s | %s |\n"
            % (
                tag,
                arm,
                r["gate"],
                s["n"],
                s["planned"],
                s["settled"],
                s["floor"],
                s["topp"],
                s["planned"] - s["topp"],
                t87,
                binds(r["rows"]),
            )
        )
    w("\n## Physics plays of module_arm_a's bay-0 moves (R4)\n\n")
    w(
        "Peak |force| / limit over the move (worst axis); ID: inverse dynamics every 1 ms; "
        "vendor: physics at the model's limits (1.0 = clipped); lifted: force ranges x4 (unclipped "
        "demand); path: tool point's farthest from the planned path (mm); lag: from the reference "
        "at the same instant (mm); at-limit: s with a motor clipped.\n\n"
    )
    for tag in [a.plan9, a.plan8] + ([a.seed2] if a.seed2 else []):
        p = os.path.join(out, "play_%s_module_arm_a.json" % tag)
        if not os.path.exists(p):
            continue
        play = load(p)
        play.sort(key=lambda x: -(x["planned_s"] - x["topp_s"]))
        w(
            "%s\n\n| step | held | planned s | TOPP s | gain s | plan: ID / physics | TOPP: ID / physics / lifted | "
            "excess (physics - ID) plan / TOPP | TOPP at-limit s | path mm plan / TOPP | lag mm TOPP |\n"
            "|---|---|---|---|---|---|---|---|---|---|---|\n" % tag
        )
        worst = 0.0
        for x in play:
            ip, it = max(x["inverse_planned"]), max(x["inverse_topp"])
            pv, tv, tl = (
                max(x["planned_vendor"]["peak"]),
                max(x["topp_vendor"]["peak"]),
                max(x["topp_lifted"]["peak"]),
            )
            worst = max(worst, tl)
            w(
                "| %d | %s | %.3f | %.3f | %.3f | %.3f / %.3f | %.3f / %.3f / %.3f | %+.3f / %+.3f | %.3f | %.3f / %.3f | %.3f |\n"
                % (
                    x["step"],
                    x["held"] or "-",
                    x["planned_s"],
                    x["topp_s"],
                    x["planned_s"] - x["topp_s"],
                    ip,
                    pv,
                    it,
                    tv,
                    tl,
                    pv - ip,
                    tl - it,
                    x["topp_vendor"]["at_limit_s"],
                    x["planned_vendor"]["path_error_mm"],
                    x["topp_vendor"]["path_error_mm"],
                    x["topp_vendor"]["tip_error_mm"],
                )
            )
        w("\nworst lifted (unclipped) peak on the time-optimal timing: %.3f\n\n" % worst)
    w("## Re-timed critical path (R5): a bound, not a plan\n\n")
    w(
        "| plan | cycle_s | bound if every move were time-optimal | gain s a bay | of it module_arm_a | "
        "module_arm | pin arms | bolt_arm |\n|---|---|---|---|---|---|---|---|\n"
    )
    cyc = {}
    for tag, name in [(a.plan9, a.plan9), (a.plan8, a.plan8)]:
        gains = {}
        for arm in ARMS:
            r = rows.get((tag, arm))
            if r is None:
                raise SystemExit("missing rows for %s %s" % (tag, arm))
            for x in r["rows"]:
                gains[(arm, round(x["t0"], 6))] = x["planned_s"] - x["topp_s"]
        c, b, by_arm, n = retime(os.path.join(ROOT, "rover_cell", "plans", name + ".json"), gains)
        cyc[tag] = (c, b)
        pins = sum(v for k, v in by_arm.items() if k.startswith("pin_arm"))
        w(
            "| %s | %.2f | %.2f | %.2f | %.2f | %.2f | %.2f | %.2f |\n"
            % (
                tag,
                c,
                b,
                c - b,
                by_arm.get("module_arm_a", 0.0) / n,
                by_arm.get("module_arm", 0.0) / n,
                pins / n,
                by_arm.get("bolt_arm", 0.0) / n,
            )
        )
    (c9, b9), (c8, b8) = cyc[a.plan9], cyc[a.plan8]
    w(
        "\nmix (cycle_s at 8 + cycle_s at 9) / 17: %.2f s a module now, bound %.2f (gain at most %.2f s a module)\n"
        % ((c8 + c9) / 17, (b8 + b9) / 17, (c8 + c9 - b8 - b9) / 17)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
