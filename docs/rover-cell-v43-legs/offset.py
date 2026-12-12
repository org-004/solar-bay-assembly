"""Physics over inverse dynamics, step by step and axis by axis (task 220, R3), split by legs.

Task 268's copy of docs/rover-cell-topp-plan/offset.py: with --plan PLAN, the steps whose
approach or retreat the plan times time-optimally (path_speed on the leg, leg_time_optimal)
are held apart from the others, and each model's limit is printed for both groups. The
legs' limit is 1.0 less the largest excess over the steps holding such a leg (the seam rule
as below), rounded down to 0.01: the gate's LegToppLimitOf (layout/scorecard_torque.h).

Task 240's copy of docs/rover-cell-r1/run228/offset.py: pin_arm_c (v41) named a KR 20, and
each arm's largest physics peak, unclipped (x K), over the vendor's limit: R2's figure.

Task 228's copy of docs/rover-cell-r1/run220/offset.py: the same rule, and
--all-arms, for a record run with every model's forcerange lifted (the KR
210's models/arm.xml as well as the KR 20's and KR 10's).

    python3 -I docs/rover-cell-r1/run228/offset.py RECORD STEPS [--lifted K] [--all-arms]

RECORD is a physics record of bay 0 (`run_physics -- <name> --bay 0 --json`,
task 204): each step it ran holds torque_ratio, |force| over the motor's limit
for joints 1-6 and the track, the worst over the step in physics. STEPS is
`bazel run //layout:torque_steps -- <name> --bay 0`: the same figure by inverse
dynamics along the plan, the gate's own (layout/scorecard_torque.h).

--lifted K: the record was run with the KR 20 and KR 10 joints' forcerange K
times the vendor's (models/kr20_r1810_2.xml, kr10_r1100_2.xml in a scratch
tree), so that their servos never clip; their joints' figures are multiplied
back by K, to be over the vendor's limit as the gate's are.

A step is clipped when a joint read 0.999 or more of the servo's own limit: a
servo at its limit follows another motion than the plan's, and what it reads
says nothing of the excess. run_physics runs an arm's other steps in chains
(physics/physics_arm.cc, BayChains: steps joined unless a wait of kChainWait,
3 s, parts them) and a take with its set; the samples near a seam between two
steps are counted to the second step while the arm still carries the first's
deceleration (the servo lags its target). So each unclipped step's figure is
set against the larger of its own and the step before it in its run (seam).
Without that, `back to wait` steps after a pin or swage read up to +0.74 over
their own inverse dynamics, because the swage's retreat ends in them.

Prints, for each arm, the largest excess (physics - inverse dynamics, seam
allowed) over its unclipped steps where inverse dynamics is at most 1.0 (the
range a passing plan is in) and over all of them, then each model's limit:
1.0 less the largest excess of its arms, rounded down to 0.01.
"""

import argparse
import json
import math

AXES = ["j1", "j2", "j3", "j4", "j5", "j6", "track"]
CLIPPED = 0.999
CHAIN_WAIT = 3.0  # s, physics/physics_arm.h, kChainWait
MODEL = {
    "module_arm": "KR 210",
    "module_arm_a": "KR 210",
    "pin_arm_a": "KR 20",
    "pin_arm_b": "KR 20",
    "pin_arm_c": "KR 20",
    "bolt_arm": "KR 10",
}
SMALL = ("pin_arm_a", "pin_arm_b", "pin_arm_c", "bolt_arm")


def runs(record):
    """The steps as run_physics ran them: each take with its set, each rail
    set, and each chain of an arm's other steps, in order."""
    out = [[s for s in t["steps"] if s.get("torque_ratio")] for t in record.get("takes", [])]
    out += [[r["step"]] for r in record.get("rails", []) if r["step"].get("torque_ratio")]
    by_arm = {}
    for s in record.get("arm_steps", []):
        if s.get("torque_ratio"):
            by_arm.setdefault(s["arm"], []).append(s)
    for steps in by_arm.values():
        steps.sort(key=lambda s: s["start_s"])
        cur, end = [], None
        for s in steps:
            if end is not None and s["start_s"] - end >= CHAIN_WAIT:
                out.append(cur)
                cur = []
            cur.append(s)
            end = s["end_s"]
        out.append(cur)
    return [r for r in out if r]


def topp_steps(plan_path):
    with open(plan_path) as f:
        plan = json.load(f)
    out = set()
    for a in plan["arms"]:
        for s in a["segments"]:
            if s["kind"] in ("approach", "retreat") and s.get("path_speed"):
                out.add((a["name"], s["step"]))
    return out


def main(record_path, steps_path, lifted, all_arms=False, plan_path=None):
    if plan_path is not None:
        legs = topp_steps(plan_path)
        for group, keep in (("steps with a time-optimal leg", True), ("other steps", False)):
            print(f"== {group} ==")
            run_main(
                record_path, steps_path, lifted, all_arms, lambda arm, n: ((arm, n) in legs) == keep
            )
        return
    run_main(record_path, steps_path, lifted, all_arms, lambda arm, n: True)


def run_main(record_path, steps_path, lifted, all_arms, chosen):
    with open(record_path) as f:
        record = json.load(f)
    ident = {}
    with open(steps_path) as f:
        for line in f:
            s = json.loads(line)
            ident[(s["arm"], s["step"])] = s["ratio"]
    arms = {}
    for run in runs(record):
        prev = None
        for s in run:
            arm = s["arm"]
            a = arms.setdefault(
                arm, {"steps": 0, "clipped": 0, "le1": None, "all": None, "peak": None}
            )
            if (arm, s["number"]) not in ident or not chosen(arm, s["number"]):
                prev = s
                continue
            a["steps"] += 1
            k = lifted if lifted and (all_arms or arm in SMALL) else 1.0
            p = [x * (k if j < 6 else 1.0) for j, x in enumerate(s["torque_ratio"])]
            j = max(range(7), key=lambda i: p[i])
            if a["peak"] is None or p[j] > a["peak"][0]:
                a["peak"] = (p[j], s["number"], AXES[j])
            if max(s["torque_ratio"][:6]) >= CLIPPED:
                a["clipped"] += 1
                prev = s
                continue
            mine = ident[(arm, s["number"])]
            before = ident.get((arm, prev["number"]), [0.0] * 7) if prev else [0.0] * 7
            for j in range(7):
                i = max(mine[j], before[j])
                e = (p[j] - i, s["number"], AXES[j], p[j], i)
                if a["all"] is None or e[0] > a["all"][0]:
                    a["all"] = e
                if i <= 1.0 and (a["le1"] is None or e[0] > a["le1"][0]):
                    a["le1"] = e
            prev = s

    def text(e):
        if e is None:
            return "none"
        return f"{e[0]:+.4f} (step {e[1]} {e[2]}: {e[3]:.4f} - {e[4]:.4f})"

    print(
        "arm           model   steps clipped  largest excess, inverse dynamics <= 1.0   largest excess, all"
    )
    models = {}
    for arm in sorted(arms, key=lambda n: (MODEL.get(n, n), n)):
        a = arms[arm]
        print(
            f"{arm:13s} {MODEL.get(arm, '?'):7s} {a['steps']:5d} {a['clipped']:7d}  "
            f"{text(a['le1']):42s} {text(a['all'])}"
        )
        if a["peak"] is not None:
            print(
                f"{'':13s} physics peak over the vendor's limit, unclipped: {a['peak'][0]:.4f} "
                f"(step {a['peak'][1]} {a['peak'][2]})"
            )
        if a["all"] is not None:
            m = MODEL.get(arm, arm)
            models[m] = max(models.get(m, -1.0), a["all"][0])
    for m, e in sorted(models.items()):
        limit = math.floor((1.0 - e) * 100 + 1e-9) / 100
        print(f"{m}: largest excess {e:+.4f}, limit {limit:.2f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("record")
    ap.add_argument("steps")
    ap.add_argument("--lifted", type=float, default=0.0)
    ap.add_argument("--all-arms", action="store_true")
    ap.add_argument("--plan")
    a = ap.parse_args()
    main(a.record, a.steps, a.lifted, a.all_arms, a.plan)
