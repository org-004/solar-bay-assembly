"""The KR 210's steps of bay 0 on line L in physics (task 369): per step, what it holds, inverse
dynamics (the gate's, `torque_steps`), physics at vendor limits (the committed record) and
physics with every servo's forcerange x4 (run 228's lifted run, multiplied back), the worst
joint of each, and the excess physics - inverse dynamics at that joint, unclipped.

    python3 -I docs/rover-cell-line-l-physics/steps.py RECORD LIFTED STEPS PLAN

RECORD: rover_cell/physics/<name>.json; LIFTED: `run_physics -- <name> --bay 0 --json` with
docs/rover-cell-r1/run228/lift.py's models; STEPS: `torque_steps -- <name> --bay 0`; PLAN:
rover_cell/plans/<name>.json (what the arm holds). The seam rule of run 228's offset.py (a step
against the larger of its own and its predecessor's inverse dynamics) is offset.py's; this
table is each step on its own.
"""

import gzip
import json
import sys

ARM = "module_arm"
AXES = ["j1", "j2", "j3", "j4", "j5", "j6"]


def opened(path):
    return gzip.open(path, "rt") if path.endswith(".gz") else open(path)


def steps_of(record):
    out = {}
    for t in record.get("takes", []):
        for s in t["steps"]:
            out[s["number"]] = s
    for s in record.get("arm_steps", []):
        out[s["number"]] = s
    return {n: s for n, s in out.items() if s["arm"] == ARM and s.get("torque_ratio")}


def main(record_path, lifted_path, steps_path, plan_path):
    rec = steps_of(json.load(opened(record_path)))
    lif = steps_of(json.load(opened(lifted_path)))
    ident = {}
    for line in opened(steps_path):
        s = json.loads(line)
        if s["arm"] == ARM and s["bay"] == 0:
            ident[s["step"]] = s["ratio"]
    plan = json.load(open(plan_path))
    held = {}
    for a in plan["arms"]:
        if a["name"] == ARM:
            for g in a["segments"]:
                if g["held"]:
                    held.setdefault(g["step"], set()).add(g["held"])
    print(
        "| step | what | holds | ID worst | physics (vendor) worst | lifted x4, at the excess joint | excess | clipped |"
    )
    print("|---|---|---|---|---|---|---|---|")
    worst = None
    for n in sorted(rec):
        s, i = rec[n], ident.get(n)
        if i is None:
            continue
        j = max(range(6), key=lambda k: i[k])
        p = s["torque_ratio"]
        pj = max(range(6), key=lambda k: p[k])
        l4 = [x * 4 for x in lif[n]["torque_ratio"][:6]] if n in lif else None
        ex = max(l4[k] - i[k] for k in range(6)) if l4 else None
        exj = max(range(6), key=lambda k: l4[k] - i[k]) if l4 else None
        if ex is not None and (worst is None or ex > worst[0]):
            worst = (ex, n, AXES[exj])
        hold = ", ".join(sorted(held.get(n, []))) or "-"
        print(
            f"| {n} | {s['what']} | {hold} | {i[j]:.4f} {AXES[j]} | {p[pj]:.4f} {AXES[pj]} | "
            f"{l4[exj]:.4f} {AXES[exj]} | {ex:+.4f} | {'yes' if max(p[:6]) >= 0.999 else 'no'} |"
        )
    print(f"\nlargest excess {worst[0]:+.4f} (step {worst[1]} {worst[2]})")


if __name__ == "__main__":
    main(*sys.argv[1:5])
