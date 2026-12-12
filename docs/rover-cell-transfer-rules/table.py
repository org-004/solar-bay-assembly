#!/usr/bin/env python3
"""The tables of run 222 from plan files: cycle_s at 9 and 8, the mix
((cycle_s at 8 + cycle_s at 9) / 17), the gain against the base version at the
same seed, bay 0's stage spans and, where torque.sh has run, the torque gate.

    python3 -B docs/rover-cell-transfer-rules/table.py PLAN_DIR [BASE]

BASE: rover_cell_v13 (v41, default), rover_cell_v12 (v40) or rover_cell_v11 (v39, 222-r1). PLAN_DIR
holds <layout>_s<seed>.json for BASE, BASE_m8 and the candidates
(make_candidates.py), and <layout>_s<seed>.log, plan_layout --summary's output
(its last line holds the verdict). Seed 1 of BASE may be rover_cell/plans/'s
files, copied. <layout>_s<seed>.torque (torque.sh) holds each gated arm's worst
ratio. A stage spans from the clamp's or its transfer's end to the next
transfer's start or the bay_out's start (plan_layout --summary's bay_0_stage_N).
"""

import json
import os
import sys

# The gate's limits since task 227 (TorqueLimitOf, layout/scorecard_torque.cc).
LIMIT = {"kr210_r2700_2": 0.88, "kr20_r1810_2": 0.90, "kr10_r1100_2": 0.93}


def figures(path):
    p = json.load(open(path))
    ev = [e for e in p["events"] if e.get("bay", 0) == 0]
    get = lambda k: [e for e in ev if e["kind"] == k]
    clamp, tr, out = get("clamp")[0], get("transfer"), get("bay_out")[0]
    marks = [clamp["t1"]] + [x for e in tr for x in (e["t0"], e["t1"])] + [out["t0"]]
    spans = [marks[2 * i + 1] - marks[2 * i] for i in range(len(marks) // 2)]
    outs = [e for e in p["events"] if e["kind"] == "bay_out"]
    cycle = max(e["t1"] for e in outs) / len(outs)
    return cycle, spans, p.get("complete")


def torque(path):
    """(worst ratio, its limit, arm) of the arm nearest its limit, or None."""
    if not os.path.exists(path):
        return None
    worst = None
    for line in open(path):
        arm, model, ratio = line.split()
        r = float(ratio)
        if worst is None or LIMIT[model] - r < worst[1] - worst[0]:
            worst = (r, LIMIT[model], arm)
    return worst


def main():
    d = sys.argv[1]
    b = sys.argv[2] if len(sys.argv) > 2 else "rover_cell_v13"
    rows, base = [], {}
    for tag, label in (
        ("", b),
        ("_r1", "first_rail_early"),
        ("_r2", "ways_when_clear"),
        ("_r12", "both"),
    ):
        for seed in (1, 2):
            f9 = os.path.join(d, f"{b}{tag}_s{seed}.json")
            f8 = os.path.join(d, f"{b}_m8{tag}_s{seed}.json")
            if not (os.path.exists(f9) and os.path.exists(f8)):
                continue
            c9, s9, ok9 = figures(f9)
            c8, s8, ok8 = figures(f8)
            mix = (c8 + c9) / 17
            if tag == "":
                base[seed] = mix
            gain = mix - base[seed] if seed in base else float("nan")
            t = [torque(f[:-5] + ".torque") for f in (f9, f8)]
            gate = " / ".join(
                "-" if x is None else f"{x[0]:.4f} {x[2]} ({'pass' if x[0] <= x[1] else 'FAIL'})"
                for x in t
            )
            rows.append(
                (
                    label,
                    seed,
                    c9,
                    c8,
                    mix,
                    gain,
                    s9,
                    s8,
                    "complete" if ok9 and ok8 else "INCOMPLETE",
                    gate,
                )
            )
    print(
        "| layouts | seed | cycle_s at 9 | cycle_s at 8 | mix s/module | change s/module "
        "| bay 0 stages at 9 (s) | bay 0 stages at 8 (s) | verifier 9 and 8 "
        "| motor_torque_ratio 9 / 8 |"
    )
    print("|---|---:|---:|---:|---:|---:|---|---|---|---|")
    for label, seed, c9, c8, mix, gain, s9, s8, ok, gate in rows:
        print(
            f"| {label} | {seed} | {c9:.2f} | {c8:.2f} | {mix:.2f} | {gain:+.2f} | "
            f"{' / '.join(f'{x:.2f}' for x in s9)} | {' / '.join(f'{x:.2f}' for x in s8)} "
            f"| {ok} | {gate} |"
        )


if __name__ == "__main__":
    main()
