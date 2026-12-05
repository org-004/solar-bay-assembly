#!/usr/bin/env python3
"""The table of run 222 from plan files: cycle_s at 9 and 8, the mix
((cycle_s at 8 + cycle_s at 9) / 17) and bay 0's stage spans, for v39 and each
candidate (make_candidates.py) at seeds 1 and 2.

    python3 -B docs/rover-cell-transfer-rules/table.py PLAN_DIR

PLAN_DIR holds <layout>_s<seed>.json for rover_cell_v11, rover_cell_v11_m8 and
the candidates (v39's seed 1 may be rover_cell/plans/'s files, copied).
A stage spans from the clamp's or its transfer's end to the next transfer's
start or the bay_out's start (plan_layout --summary's bay_0_stage_N).
"""

import json
import os
import sys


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


def main():
    d = sys.argv[1]
    rows = []
    base = {}
    for tag, label in (("", "v39 (rover_cell_v11, _m8)"), ("_r1", "first_rail_early"),
                       ("_r2", "ways_when_clear"), ("_r12", "both")):
        for seed in (1, 2):
            f9 = os.path.join(d, f"rover_cell_v11{tag}_s{seed}.json")
            f8 = os.path.join(d, f"rover_cell_v11_m8{tag}_s{seed}.json")
            if not (os.path.exists(f9) and os.path.exists(f8)):
                continue
            c9, s9, ok9 = figures(f9)
            c8, s8, ok8 = figures(f8)
            mix = (c8 + c9) / 17
            if tag == "":
                base[seed] = mix
            gain = base[seed] - mix if seed in base else float("nan")
            rows.append((label, seed, c9, c8, mix, gain, s9, s8, ok9 and ok8))
    print("| layouts | seed | cycle_s at 9 | cycle_s at 8 | mix s/module | gain s/module "
          "| bay 0 stages at 9 (s) | bay 0 stages at 8 (s) | verified |")
    print("|---|---:|---:|---:|---:|---:|---|---|---|")
    for label, seed, c9, c8, mix, gain, s9, s8, ok in rows:
        print(f"| {label} | {seed} | {c9:.2f} | {c8:.2f} | {mix:.2f} | {gain:.2f} | "
              f"{' / '.join(f'{x:.2f}' for x in s9)} | {' / '.join(f'{x:.2f}' for x in s8)} "
              f"| {'yes' if ok else 'no'} |")


if __name__ == "__main__":
    main()
