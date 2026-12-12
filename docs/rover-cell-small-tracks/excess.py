"""Physics over inverse dynamics per step and axis (task 264), offset.py's rule (task 228: a step
against the larger of its own and its predecessor's inverse dynamics; clipped steps left out), with
the track multiplied back as well, and pin_arm_c counted as a KR 20.

    python3 -I docs/rover-cell-small-tracks/excess.py RECORD STEPS K [step ...]

RECORD: run_physics --bay 0 --json; STEPS: torque_steps --bay 0 --smooth-legs; K: the factor the
joints' and the track's force limits were lifted by in RECORD (1: none). Prints the named steps'
axes (physics / inverse dynamics), then per model and axis group the largest excess and the
limit offset.py's rule gives (1.0 less it, rounded down)."""

import json, math, os, sys

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rover-cell-r1", "run228")
)
from offset import runs, AXES, MODEL

MODEL = dict(MODEL, pin_arm_c="KR 20")
rec = json.load(open(sys.argv[1]))
K = float(sys.argv[3])
ident = {}
for line in open(sys.argv[2]):
    s = json.loads(line)
    ident[(s["arm"], s["step"])] = s["ratio"]
show = set(int(x) for x in sys.argv[4:])
worst = {}  # (model, axis) -> (excess, step, arm, phys, id)
for run in runs(rec):
    prev = None
    for s in run:
        arm = s["arm"]
        if (arm, s["number"]) not in ident:
            prev = s
            continue
        p = [x * K for x in s["torque_ratio"]]
        clipped = max(s["torque_ratio"]) >= 0.999
        mine = ident[(arm, s["number"])]
        before = ident.get((arm, prev["number"]), [0.0] * 7) if prev else [0.0] * 7
        if s["number"] in show:
            print(
                f"step {s['number']} {arm} {s.get('what', '')}: "
                + " ".join(
                    f"{AXES[j]} {p[j]:.4f}/{mine[j]:.4f}(prev {before[j]:.4f})" for j in range(7)
                )
                + (" CLIPPED" if clipped else "")
            )
        if not clipped:
            for j in range(7):
                i = max(mine[j], before[j])
                e = p[j] - i
                key = (MODEL.get(arm, arm), AXES[j] if j == 6 else "joints")
                if i <= 1.0 and (key not in worst or e > worst[key][0]):
                    worst[key] = (e, s["number"], arm, AXES[j], p[j], i)
        prev = s
for k, v in sorted(worst.items()):
    print(
        f"{k[0]:7s} {k[1]:6s} excess {v[0]:+.4f} step {v[1]} {v[2]} {v[3]}: physics {v[4]:.4f} ID {v[5]:.4f}  limit {math.floor((1 - v[0]) * 100 + 1e-9) / 100:.2f}"
    )
