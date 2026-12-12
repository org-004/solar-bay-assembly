"""Per arm (task 270, R6): 228's rule as docs/rover-cell-small-tracks/excess.py reads it, keyed by arm
instead of model, with the arm's largest inverse-dynamics figure (the gate's, torque_steps) and its
largest physics figure (servos lifted K, multiplied back) over bay 0's steps, joints only.

    python3 -I docs/rover-cell-v45-small-tracks/excess_arm.py RECORD STEPS K"""

import json, math, os, sys

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rover-cell-r1", "run228")
)
from offset import runs, AXES, MODEL

MODEL = dict(MODEL, pin_arm_c="KR 20")
rec = json.load(open(sys.argv[1]))
K = float(sys.argv[2 + 1])
ident = {}
for line in open(sys.argv[2]):
    s = json.loads(line)
    ident[(s["arm"], s["step"])] = s["ratio"]
worst, gate, phys = {}, {}, {}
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
        for j in range(6):
            if mine[j] > gate.get(arm, (0,))[0]:
                gate[arm] = (mine[j], s["number"], AXES[j])
            if p[j] > phys.get(arm, (0,))[0]:
                phys[arm] = (p[j], s["number"], AXES[j])
            i = max(mine[j], before[j])
            e = p[j] - i
            if not clipped and i <= 1.0 and (arm not in worst or e > worst[arm][0]):
                worst[arm] = (e, s["number"], AXES[j], p[j], i)
        prev = s
print(
    "arm           model   gate ID max (step axis)   physics unclipped max (step axis)   largest excess (step axis: physics - ID)   rule's limit"
)
for arm in sorted(worst):
    g, p, w = gate[arm], phys[arm], worst[arm]
    print(
        f"{arm:13s} {MODEL.get(arm, '?'):7s} {g[0]:.4f} ({g[1]} {g[2]})          {p[0]:.4f} ({p[1]} {p[2]})                  "
        f"{w[0]:+.4f} ({w[1]} {w[2]}: {w[3]:.4f} - {w[4]:.4f})          {math.floor((1 - w[0]) * 100 + 1e-9) / 100:.2f}"
    )
