"""Task 471, R2: task 419's cup-load model against task 442's held loads, on the same physics run. Stdlib only.

    python3 -I grip_models.py GRIP_TRACE HELD_CSV

GRIP_TRACE: SBA_GRIP_TRACE of a count (physics/physics_wind.cc; every 4th held tick in free air):
  module body t step kind fx fy fz mx my mz exact peel sum419 exact_now
  - the weld's force on the module (N, module frame: z out of the glass toward the tool) and moment about the
    weld's anchor (N m), averaged over grip_window (20 ms);
  - exact: the friction the cups need, the exact limit of a rigid plate on its 16 cups (physics/grip_limit.h),
    each cup holding its force less its own pull; sum419: task 419's (|F| + |Mz| sum r / sum r^2) / (n F - pull);
    exact_now: the exact limit on the tick's load alone (no window).
HELD_CSV: SBA_HELD_LOADS of the same run (task 442, physics/physics_held.cc): Newton-Euler at the tool's point,
  one line a sample (10 ms) with the peaks of its ticks. 442's figure: the friction shear / (n F - pull), no twist,
  no window.
Prints, over every take, the largest friction each model needs, and what each difference is worth.
"""

import sys
from collections import defaultdict

N, F = 16, 190.0


def main(argv):
    worst = defaultdict(lambda: defaultdict(float))  # (module, body) -> measure -> max
    twist_part = []
    n = 0
    for line in open(argv[0]):
        p = line.split()
        if len(p) < 15:
            continue
        key = (p[0], p[1], p[3]) if False else (p[0], p[1])
        fx, fy, fz, mx, my, mz, exact, peel, s419, now = map(float, p[5:15])
        shear = (fx * fx + fy * fy) ** 0.5
        no_twist = shear / max(1e-9, N * F - fz)
        w = worst[key]
        for name, v in (
            ("exact", exact),
            ("sum419", s419),
            ("exact_now", now),
            ("no_twist_avg", no_twist),
            ("twist_Nm", abs(mz)),
            ("shear_N", shear),
        ):
            w[name] = max(w[name], v)
        n += 1
    held = []
    for line in open(argv[1]):
        if not line.startswith("H,"):
            continue
        p = line.strip().split(",")
        if p[5] != "0":
            continue
        pk_shear, pk_pull, pk_twist, pk_acc = float(p[16]), float(p[17]), float(p[20]), float(p[21])
        held.append((pk_shear / max(1e-9, N * F - pk_pull), pk_shear, pk_twist, pk_acc))
    measures = ("exact", "sum419", "exact_now", "no_twist_avg")
    vals = {m: sorted(w[m] for w in worst.values()) for m in measures + ("twist_Nm", "shear_N")}
    med = lambda v: v[len(v) // 2]
    print("takes %d, ticks judged %d" % (len(worst), n))
    print("%-44s %8s %8s" % ("friction the cups need, over the takes", "median", "max"))
    labels = dict(
        exact="exact limit, 20 ms window (the count, task 471)",
        sum419="task 419's sum, 20 ms window",
        exact_now="exact limit, no window",
        no_twist_avg="no twist (442's form), 20 ms window",
    )
    for m in measures:
        print("%-44s %8.4f %8.4f" % (labels[m], med(vals[m]), vals[m][-1]))
    h = sorted(x[0] for x in held)
    print(
        "%-44s %8s %8.4f"
        % ("task 442's held loads (Newton-Euler, no twist, no window)", "", h[-1] if h else 0)
    )
    print(
        "largest twist %.1f N m, shear %.1f N (20 ms); 442 peaks: shear %.1f N, twist %.1f N m, accel %.2f m/s2"
        % (
            vals["twist_Nm"][-1],
            vals["shear_N"][-1],
            max(x[1] for x in held),
            max(x[2] for x in held),
            max(x[3] for x in held),
        )
    )
    # Per take, the ratios of the models to the count's.
    r = lambda a, b: sorted(w[a] / w[b] for w in worst.values() if w[b] > 0)
    for a in ("sum419", "exact_now", "no_twist_avg"):
        v = r(a, "exact")
        print("%-14s / exact, per take: min %.3f median %.3f max %.3f" % (a, v[0], med(v), v[-1]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
