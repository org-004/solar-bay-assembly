#!/usr/bin/env python3
"""The held module's motion and the grip's loads in a physics run, per carry (task 442).

Reads the H lines that run_physics appends to $SBA_HELD_LOADS (physics/physics_held.cc) and the
plan they were run from, and prints, for each module of bay 0, by the segment kind the arm was in
while it held the module (retreat: the lift off the pallet; move: the carry; approach: down to
the place; work: held while its tack rivets go in):
  - a: the centre of mass's acceleration less gravity, from its velocity at the 0.01 s samples
    (a 10 ms difference), m/s^2, and jerk from successive such accelerations, m/s^3;
  - a_tick: the largest acceleration of any 0.5 ms tick, m/s^2;
  - the grip's loads at the cups on ticks where the module touches nothing: shear in the glass's
    plane (N), pull off the glass (N), peel and twist moments (N m).
Then the vacuum force the cups would need not to slip, F = shear / mu + pull at the same sample
(0.01 s; ticks touching nothing), at its largest, at 411's dry mu 0.5 and wet 0.25 (task 411's
fault causes, G1: dry glass 0.5, wet 0.2-0.3).

  python3 -I docs/rover-cell-line-p-round/held.py PLAN.json HELD.csv [--json OUT]
"""

import json
import sys
from collections import defaultdict

DT = 0.01


def main(argv):
    plan_path, held_path = argv[1], argv[2]
    out = argv[argv.index("--json") + 1] if "--json" in argv else None
    with open(plan_path) as f:
        plan = json.load(f)
    what = {s["number"]: s["what"] for s in plan["steps"]}
    runs, last_t = [], None
    with open(held_path) as f:
        for line in f:
            p = line.strip().split(",")
            if p[0] != "H":
                continue
            r = dict(
                arm=p[1],
                step=int(p[2]),
                kind=p[3],
                t=float(p[4]),
                contact=p[5] == "1",
                need=(0.0, 0.0)
                if p[5] == "1"
                else (
                    float(p[12]) / 0.5 + max(0.0, float(p[13])),
                    float(p[12]) / 0.25 + max(0.0, float(p[13])),
                ),
                v=tuple(map(float, p[6:9])),
                shear=float(p[12]),
                pull=float(p[13]),
                pk=tuple(map(float, p[16:22])),
            )
            if last_t is None or r["t"] < last_t - 1e-9 or r["t"] > last_t + 1.5 * DT:
                runs.append([])
            runs[-1].append(r)
            last_t = r["t"]
    rows = defaultdict(
        lambda: defaultdict(
            lambda: dict(
                a=0.0,
                jerk=0.0,
                a_tick=0.0,
                shear=0.0,
                pull=0.0,
                press=0.0,
                peel=0.0,
                twist=0.0,
                s=0.0,
                need_dry=0.0,
                need_wet=0.0,
            )
        )
    )
    for run in runs:
        acc = [None] * len(run)
        for k in range(1, len(run)):
            if abs(run[k]["t"] - run[k - 1]["t"] - DT) < 1e-6:
                acc[k] = [(run[k]["v"][i] - run[k - 1]["v"][i]) / DT for i in range(3)]
        sets = [r["step"] for r in run if what.get(r["step"], "").startswith("set module")]
        module = what[sets[0]].split()[-1] if sets else "?"
        for k, r in enumerate(run):
            row = rows[module][r["kind"]]
            row["arm"] = r["arm"]
            row["s"] += DT
            if acc[k] is not None:
                row["a"] = max(row["a"], sum(x * x for x in acc[k]) ** 0.5)
                if k > 0 and acc[k - 1] is not None:
                    row["jerk"] = max(
                        row["jerk"],
                        sum((acc[k][i] - acc[k - 1][i]) ** 2 for i in range(3)) ** 0.5 / DT,
                    )
            row["need_dry"] = max(row["need_dry"], r["need"][0])
            row["need_wet"] = max(row["need_wet"], r["need"][1])
            pk = r["pk"]
            row["shear"] = max(row["shear"], pk[0])
            row["pull"] = max(row["pull"], pk[1])
            row["press"] = min(row["press"], pk[2])
            row["peel"] = max(row["peel"], pk[3])
            row["twist"] = max(row["twist"], pk[4])
            row["a_tick"] = max(row["a_tick"], pk[5])
    keys = ["a", "jerk", "a_tick", "shear", "pull", "peel", "twist", "need_dry", "need_wet"]
    print(
        "module arm          kind      held_s    a m/s2  jerk m/s3  a_tick  shear N  pull N  peel Nm  twist Nm"
    )
    worst = defaultdict(lambda: dict((k, 0.0) for k in keys))
    for module in sorted(rows, key=lambda m: int(m) if m.isdigit() else 99):
        for kind in ("retreat", "move", "approach", "work"):
            if kind not in rows[module]:
                continue
            r = rows[module][kind]
            print(
                "%-6s %-12s %-9s %6.2f %9.2f %10.1f %7.2f %8.1f %7.1f %8.1f %9.1f"
                % (
                    module,
                    r["arm"],
                    kind,
                    r["s"],
                    r["a"],
                    r["jerk"],
                    r["a_tick"],
                    r["shear"],
                    r["pull"],
                    r["peel"],
                    r["twist"],
                )
            )
            for k in keys:
                worst[kind][k] = max(worst[kind][k], r[k])
    print("worst by kind:")
    for kind, w in worst.items():
        print("  %-9s " % kind + "  ".join("%s %.2f" % (k, w[k]) for k in keys))
    print(
        "vacuum force the cups need not to slip, at its largest: dry (mu 0.5) %.0f N, wet (mu 0.25) %.0f N"
        % (max(w["need_dry"] for w in worst.values()), max(w["need_wet"] for w in worst.values()))
    )
    if out:
        with open(out, "w") as f:
            json.dump({"by_module": rows, "worst": worst}, f, indent=1, sort_keys=True)
            f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
