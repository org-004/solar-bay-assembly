"""The KR 210's wrench on its base on line L: physics with the pair against run 349's inverse
dynamics (task 369, R5).

    python3 -I docs/rover-cell-line-l-physics/wrench.py PHYSICS ID [--merge OUT]

PHYSICS: the B and W lines `run_physics -- rover_cell_line_l --take 0 --take 1 --take 3 --take 5
--take 7` appends with SBA_BASE_WRENCH set (physics/physics_pair.cc, AppendBaseWrench: the
module arm's takes and sets of bay 0 in physics, sampled every 0.01 s of plan time, constraint
forces of the welded modules included); ID: run 349's data/wrench_rover_cell_line_l.csv.gz
(branch org/349-find-whether-the-rivet-arms, docs/rover-cell-rivet-crosstalk/), the same lines by
inverse dynamics along the plan. Both: what the moving arm puts on its base, N and N m about the
base's origin, world axes.

Prints, for each step physics ran, the peak horizontal moment |(Mx, My)|, the peak |Mz| and the
peak vertical force, by inverse dynamics and in physics. --merge writes 349's file (gzip) with
the module arm's W lines inside the spans physics ran replaced by physics', for crosstalk.py.
"""

import argparse
import csv
import gzip
import math


def read(path):
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt") as f:
        return [r for r in csv.reader(f)]


def peaks(rows, arm):
    out = {}
    for r in rows:
        if r[0] != "W" or r[1] != arm:
            continue
        step = int(r[2])
        fx, fy, fz, mx, my, mz = (float(x) for x in r[6:12])
        p = out.setdefault(step, [0.0, 0.0, 0.0, r[4], 0])
        p[4] += 1
        p[0] = max(p[0], math.hypot(mx, my))
        p[1] = max(p[1], abs(mz))
        p[2] = max(p[2], abs(fz))
        if r[4] != "-":
            p[3] = r[4]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("physics")
    ap.add_argument("id")
    ap.add_argument("--merge")
    a = ap.parse_args()
    phys, ident = read(a.physics), read(a.id)
    # The settling after a run's last step samples at its end's plan time again: keep the
    # first line of each instant.
    seen, kept_phys = set(), []
    for r in phys:
        if r[0] == "W" and (r[1], r[5]) in seen:
            continue
        if r[0] == "W":
            seen.add((r[1], r[5]))
        kept_phys.append(r)
    # A run's last sample is at its end's instant, the next step's: not run (the settling).
    phys = kept_phys
    arm = next(r[1] for r in phys if r[0] == "W")
    pp, pi = peaks(phys, arm), peaks(ident, arm)
    bay_of = {int(r[1]): int(r[2]) for r in ident if r[0] == "S"}
    print(f"{arm}: peaks a step, inverse dynamics (349) / physics (369), kN m and kN")
    print(
        "| step | holds | |Mxy| ID | |Mxy| physics | |Mz| ID | |Mz| physics | |Fz| ID | |Fz| physics |"
    )
    print("|---|---|---|---|---|---|---|---|")
    worst = [0.0, 0.0]
    for step in sorted(pp):
        if bay_of.get(step) != 0 or step not in pi or pp[step][4] < 10:  # A run's end, not run.
            continue
        i, p = pi[step], pp[step]
        worst = [max(worst[0], i[0]), max(worst[1], p[0])]
        print(
            f"| {step} | {p[3]} | {i[0] / 1e3:.2f} | {p[0] / 1e3:.2f} | {i[1] / 1e3:.2f} | "
            f"{p[1] / 1e3:.2f} | {i[2] / 1e3:.2f} | {p[2] / 1e3:.2f} |"
        )
    print(
        f"\nlargest |Mxy| over these steps: inverse dynamics {worst[0] / 1e3:.2f} kN m, "
        f"physics {worst[1] / 1e3:.2f} kN m ({worst[1] / worst[0]:.3f}x)"
    )
    if a.merge:
        # Spans physics ran: from each run's first sample to its last (a run's samples are
        # consecutive in the file).
        spans, cur = [], None
        for r in phys:
            if r[0] != "W":
                continue
            t = float(r[5])
            if cur is not None and cur[1] - 1e-9 <= t <= cur[1] + 0.05:
                cur[1] = t
            else:
                cur = [t, t]
                spans.append(cur)
        inside = lambda t: any(s[0] - 1e-9 <= t <= s[1] + 1e-9 for s in spans)
        kept = [r for r in ident if not (r[0] == "W" and r[1] == arm and inside(float(r[5])))]
        new = [r for r in phys if r[0] == "W"]
        w = [r for r in kept if r[0] == "W"] + new
        w.sort(key=lambda r: (r[1], float(r[5])))
        rest = [r for r in kept if r[0] != "W"]
        with gzip.open(a.merge, "wt", newline="") as f:
            out = csv.writer(f, lineterminator="\n")
            for r in [r for r in rest if r[0] == "B"] + w + [r for r in rest if r[0] != "B"]:
                out.writerow(r)
        print(f"merged: {len(new)} physics lines in {len(spans)} spans -> {a.merge}")


if __name__ == "__main__":
    main()
