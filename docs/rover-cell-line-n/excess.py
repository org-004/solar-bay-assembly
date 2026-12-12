#!/usr/bin/env python3
"""Task 385: the module arm's physics excess over inverse dynamics, step by step, by what it holds.

Reads a physics record (rover_cell/physics/<name>.json, run_physics --bay 0 --write), the inverse
dynamics of the same plan step by step (bazel run //layout:torque_steps -- <name> --bay 0 >
STEPS.jsonl) and the plan (rover_cell/plans/<name>.json) for what each step's segments hold. A
step's excess is the largest over joints of physics' ratio less inverse dynamics' (run 228's
offset, at vendor limits: valid where physics does not clip). A step holds one module off the
flange's axis when any of its moving segments holds "module" (frame 1's alone) or "module pair
open" (frame 2 taking). The limit a class allows is 1.0 less its largest excess, rounded down to
0.01 (layout/torque_limits.h).

  python3 -I docs/rover-cell-line-n/excess.py NAME STEPS.jsonl [ARM]     (from the root)
"""

import json
import math
import sys


def phys_steps(node):
    if isinstance(node, dict):
        if isinstance(node.get("torque_ratio"), list) and "number" in node:
            yield node
        for v in node.values():
            yield from phys_steps(v)
    elif isinstance(node, list):
        for v in node:
            yield from phys_steps(v)


def main(argv):
    name, steps_path = argv[1], argv[2]
    arm = argv[3] if len(argv) > 3 else "module_arm"
    rec = json.load(open("rover_cell/physics/%s.json" % name))
    plan = json.load(open("rover_cell/plans/%s.json" % name))
    ident = {}
    for line in open(steps_path):
        r = json.loads(line)
        if r["arm"] == arm and r["bay"] == 0:
            ident[r["step"]] = r["ratio"]
    held = {}
    for a in plan["arms"]:
        if a["name"] != arm:
            continue
        for s in a["segments"]:
            if s["kind"] in ("move", "approach", "retreat", "work"):
                held.setdefault(s["step"], set()).add(s.get("held", ""))
    phys = {}
    for s in phys_steps(rec):
        if s.get("arm") == arm:
            phys[s["number"]] = (s["torque_ratio"], s.get("what", ""))
    worst = {}
    print("| step | what | holds | ID worst | physics worst | excess | at |")
    print("|---|---|---|---|---|---|---|")
    for n in sorted(phys):
        p, what = phys[n]
        i = ident.get(n)
        if i is None:
            continue
        ex = max(range(6), key=lambda j: p[j] - i[j])
        hs = held.get(n, set())
        off = bool(hs & {"module", "module pair open"})
        cls = "off-axis" if off else ("pair" if "module pair" in hs else "nothing")
        print(
            "| %d | %s | %s | %.4f | %.4f j%d | %+.4f | j%d |"
            % (
                n,
                what,
                ", ".join(sorted(h or "-" for h in hs)),
                max(i[:6]),
                max(p[:6]),
                p[:6].index(max(p[:6])) + 1,
                p[ex] - i[ex],
                ex + 1,
            )
        )
        if cls not in worst or p[ex] - i[ex] > worst[cls][0]:
            worst[cls] = (p[ex] - i[ex], n, ex + 1, max(p[:6]) >= 1.0)
    for cls, (e, n, j, clip) in sorted(worst.items()):
        print(
            "%s: largest excess %+.4f (step %d, j%d)%s, limit it allows %.2f"
            % (
                cls,
                e,
                n,
                j,
                " CLIPPED: a lower bound" if clip else "",
                math.floor((1.0 - e) * 100 + 1e-9) / 100,
            )
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
