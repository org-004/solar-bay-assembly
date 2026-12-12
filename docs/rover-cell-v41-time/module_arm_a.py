#!/usr/bin/env python3
"""Task 234 (R3): module_arm_a's seconds in bay 0 by kind, its torque-limited moves, and the same
moves timed at the KR 210 as it was before task 227. Reads the plan and torque_moves' output
(layout/torque_moves.cc); plans nothing.

    python3 -I docs/rover-cell-v41-time/module_arm_a.py <plan.json> <torque_moves now> \
        <torque_moves, old armature> <torque_moves, pre-227 arm.xml> [--arm module_arm_a]

Kinds: take (approach, work, retreat at the pallet), carry (a move holding a module), set
(approach, work, retreat at the rails), return (a move holding nothing: set -> next take, to
or from wait), wait. A move or leg is torque-limited when the planner ran it under speed scale
1 (Segment.speed_scale; the arm's speed_scale is 1), the joint the one whose demand over its
limit is the worst at the plan's timing (torque_moves' "plan" columns). The old timings are
torque_moves' "at limit" figures: each move at the largest speed scale (0.30 to 1 by 0.01)
whose inverse dynamics ask at most the limit of every motor, the arm's own move_torque_limit
(0.87) with the old armature, 0.90 (v40's) with the pre-227 file. Legs are not re-timed by
torque_moves: they stay at the plan's timing in the old columns (said in the output).
"""

import collections
import json
import re
import sys


def moves_of(path, arm):
    """{step: (scale, plan_s, worst joint, full_s, limit scale, limit s)} of arm's moves."""
    out, on = {}, False
    for line in open(path):
        if re.match(r"^\S+ \S+ \(speed_scale", line):
            on = line.startswith(arm + " ")
            continue
        if not on:
            continue
        m = re.match(r"^\s*(\d+) move ", line)
        if not m:
            continue
        parts = line.split("|")
        head = parts[0].split()
        scale, plan_s = float(head[-2]), float(head[-1])
        worst = parts[1].split()[-1]
        full_s = float(parts[2].split()[0])
        lim = parts[3].split()
        out.setdefault(int(m.group(1)), []).append(
            (scale, plan_s, worst, full_s, float(lim[0]), float(lim[1]))
        )
    return out


def kind_of(seg, steps):
    w = steps.get(seg["step"], "")
    if seg["kind"] == "wait":
        return "wait"
    if seg["kind"] == "move":
        return "carry" if seg.get("held") else "return"
    return "take" if w.startswith("take") else "set"


def main(argv):
    if len(argv) < 5:
        print(__doc__, file=sys.stderr)
        return 2
    arm = argv[argv.index("--arm") + 1] if "--arm" in argv else "module_arm_a"
    plan = json.load(open(argv[1]))
    steps = {s["number"]: s["what"] for s in plan["steps"]}
    bay_of = {s["number"]: s.get("bay", 0) for s in plan["steps"]}
    now, old, pre = (moves_of(p, arm) for p in argv[2:5])
    segs = [
        s
        for a in plan["arms"]
        if a["name"] == arm
        for s in a["segments"]
        if bay_of.get(s["step"], 0) == 0
    ]
    end = next(e["t0"] for e in plan["events"] if e.get("bay", 0) == 0 and e["kind"] == "bay_out")
    segs = [s for s in segs if s["t0"] < end - 1e-9]
    by = collections.defaultdict(lambda: [0, 0.0, 0.0, 0.0, 0.0, 0])  # n, s, old, pre, full, lim
    joints = collections.Counter()
    seen = collections.defaultdict(int)
    rows = []
    for s in segs:
        k = kind_of(s, steps)
        d = min(s["t1"], end) - s["t0"]
        r = by[k]
        r[0] += 1
        r[1] += d
        if s["kind"] == "move":
            i = seen[s["step"]]
            seen[s["step"]] += 1
            a, b, c = now[s["step"]][i], old[s["step"]][i], pre[s["step"]][i]
            if abs(a[1] - s["planned_s"]) > 0.002 or abs(a[5] - a[1]) > 0.002:
                raise SystemExit(
                    "step %d: torque_moves %.3f / %.3f, plan %.3f"
                    % (s["step"], a[1], a[5], s["planned_s"])
                )
            # The segment's span is the planned move (planned_s, its settle included in the plan).
            r[2] += d - a[5] + b[5]
            r[3] += d - a[5] + c[5]
            r[4] += d - a[5] + a[3]
            if a[0] < 0.995:
                r[5] += 1
                joints[a[2]] += 1
            rows.append(
                (
                    s["step"],
                    k,
                    steps.get(s["step"]),
                    d,
                    a[0],
                    a[2],
                    a[5],
                    b[4],
                    b[5],
                    c[4],
                    c[5],
                    a[3],
                )
            )
        else:
            r[2] += d
            r[3] += d
            r[4] += d
            sc = s.get("speed_scale") or 1.0
            if s["kind"] in ("approach", "retreat") and sc < 0.995:
                r[5] += 1
                joints["leg"] += 1
    print("# %s, %s, bay 0: seconds by kind (tube in to bay out's start)\n" % (plan["layout"], arm))
    print(
        "| kind | segments | plan s | torque-limited (scale < 1) | old armature, limit 0.87 | "
        "pre-227 arm.xml, limit 0.90 | datasheet speed (scale 1) |"
    )
    print("|---|---:|---:|---:|---:|---:|---:|")
    tot = [0, 0.0, 0.0, 0.0, 0.0, 0]
    for k in ("take", "carry", "set", "return", "wait"):
        r = by[k]
        print(
            "| %s | %d | %.2f | %d | %.2f | %.2f | %.2f |" % (k, r[0], r[1], r[5], r[2], r[3], r[4])
        )
        for j in range(6):
            tot[j] += r[j]
    print(
        "| **all** | %d | **%.2f** | %d | %.2f | %.2f | %.2f |"
        % (tot[0], tot[1], tot[5], tot[2], tot[3], tot[4])
    )
    mv = [r for r in rows]
    print(
        "\nMoves: %d, plan %.3f s; old armature %.3f s (%+.3f); pre-227 %.3f s (%+.3f); "
        "datasheet %.3f s (%+.3f)."
        % (
            len(mv),
            sum(r[6] for r in mv),
            sum(r[8] for r in mv),
            sum(r[8] - r[6] for r in mv),
            sum(r[10] for r in mv),
            sum(r[10] - r[6] for r in mv),
            sum(r[11] for r in mv),
            sum(r[11] - r[6] for r in mv),
        )
    )
    print(
        "Torque-limited segments by the joint that binds at the plan's timing: "
        + ", ".join("%s %d" % kv for kv in sorted(joints.items()))
        + " (legs: the planner's leg scale; "
        "their joint is in torque_moves' leg rows)."
    )
    print("Legs (take and set approach/retreat) are at the plan's timing in every column.\n")
    print(
        "| step | kind | what | span s | scale | binding joint | plan s | old arm. scale | "
        "old arm. s | pre-227 scale | pre-227 s | datasheet s |"
    )
    print("|---:|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|")
    for r in rows:
        print("| %d | %s | %s | %.2f | %.2f | %s | %.3f | %.2f | %.3f | %.2f | %.3f | %.3f |" % r)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
