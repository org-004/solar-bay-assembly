"""Physics over inverse dynamics segment by segment (task 268, R2): a leg's own excess.

    python3 -I docs/rover-cell-v43-legs/segments.py PHYSICS_SEGMENTS ID_SEGMENTS [--lifted K]

PHYSICS_SEGMENTS: the lines run_physics -- <name> --bay 0 appends to SBA_SEGMENT_TORQUE (each
segment's peak |force| over the servo's limit, joints 1-6 then the track, run with every servo
lifted K times: docs/rover-cell-r1/run228/lift.py). ID_SEGMENTS: torque_steps <name> --bay 0
--segments (the gate's inverse dynamics, the same segments, with topp_leg). 220's rule on
segments instead of steps: a segment clipped (a joint at 0.999 of its lifted servo) says
nothing; each segment's physics peak (joints x K) is set against the larger of its own inverse
dynamics and that of the arm's segment before it (the servo carries the deceleration across a
seam). Prints each model's largest excess over time-optimal legs, legs on their law, and moves,
where inverse dynamics is at most 1.0, and the limit 1.0 less it rounded down to 0.01.
"""

import argparse
import json
import math

AXES = ["j1", "j2", "j3", "j4", "j5", "j6", "track"]
MODEL = {
    "module_arm": "KR 210",
    "module_arm_a": "KR 210",
    "pin_arm_a": "KR 20",
    "pin_arm_b": "KR 20",
    "pin_arm_c": "KR 20",
    "bolt_arm": "KR 10",
}


def key(s):
    return (s["arm"], s["step"], s["kind"], round(s["t0"], 3))


def main(phys_path, id_path, lifted):
    ident, order = {}, {}
    with open(id_path) as f:
        for line in f:
            s = json.loads(line)
            ident[key(s)] = s
            order.setdefault(s["arm"], []).append(s)
    prev = {}
    for arm, segs in order.items():
        segs.sort(key=lambda s: s["t0"])
        for a, b in zip(segs, segs[1:]):
            prev[key(b)] = a
    worst, count = {}, {}
    seen = set()
    with open(phys_path) as f:
        for line in f:
            p = json.loads(line)
            k = key(p)
            if k not in ident or k in seen:
                continue
            seen.add(k)
            s = ident[k]
            group = (
                "time-optimal legs"
                if s["topp_leg"]
                else (
                    "legs on their law" if s["kind"] in ("approach", "retreat") else s["kind"] + "s"
                )
            )
            m = MODEL.get(p["arm"], p["arm"])
            count[(m, group)] = count.get((m, group), 0) + 1
            if max(p["ratio"][:6]) >= 0.999:
                count[(m, group + " clipped")] = count.get((m, group + " clipped"), 0) + 1
                continue
            before = prev.get(k, {"ratio": [0.0] * 7})["ratio"]
            for j in range(7):
                phys = p["ratio"][j] * (lifted if j < 6 else 1.0)
                i = max(s["ratio"][j], before[j])
                if i > 1.0:
                    continue
                e = (phys - i, p["arm"], p["step"], p["kind"], AXES[j], phys, i)
                if (m, group) not in worst or e[0] > worst[(m, group)][0]:
                    worst[(m, group)] = e
    for (m, group), e in sorted(worst.items()):
        limit = math.floor((1.0 - e[0]) * 100 + 1e-9) / 100
        print(
            f"{m:7s} {group:18s} {count[(m, group)]:4d} segments ({count.get((m, group + ' clipped'), 0)} clipped): "
            f"largest excess {e[0]:+.4f} ({e[1]} step {e[2]} {e[3]} {e[4]}: {e[5]:.4f} - {e[6]:.4f}), limit {limit:.2f}"
        )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("physics")
    ap.add_argument("ident")
    ap.add_argument("--lifted", type=float, default=1.0)
    a = ap.parse_args()
    main(a.physics, a.ident, a.lifted)
