#!/usr/bin/env python3
"""Task 272: the placed pin_arm_d against each other pin arm at V1's parallel pair, h3 and h1 of
one module at once, at the checker's poses (251's R5 measure, `arm_gap`).

    python3 -I docs/rover-cell-fourth-pin-arm/pair_gap.py <arm_gap> <runfiles _main> <candidate.json> \
        docs/rover-cell-pin-reach/reach_poses.json docs/rover-cell-fourth-pin-arm/reach_dcb.json

For each slot and each way round (pin_arm_d at h1 and the other arm at h3, and the reverse), the
least distance between the two arms over their lp approach and retreat poses (the two ends of
the leg into and out of the hole), by the checker's own scene and `LeastDistance`. Poses are per
slot (247's map): the other arms' from 247's probes (their bases and tracks are v44's), pin_arm_d's
from its own probe. Prints a table and the least; 1.000 means nothing within a metre.

    ... pair_gap.py --exclude <arm_gap> <runfiles _main> <candidate.json> <reach_poses.json> \
        <reach_dcb.json> docs/rover-cell-pin-chain/exclude_50mm.json > exclude_d_50mm.json

--exclude: every pair of steps of one module (lp or swage, any two holes) of pin_arm_d and
another pin arm, measured the same way, those under 0.050 m written in 251's `exclude_50mm.json`
form, after 251's own pairs (so that `pin_chain.py --exclude` keeps all of them apart in time).
"""

import json
import math
import os
import subprocess
import sys

D = "pin_arm_d"


def load(path, kinds=("lp",)):
    out = {}
    for an, d in json.load(open(path))["arms"].items():
        for k, v in d.items():
            s, h, kind = k.split("/")
            if kind in kinds:
                out.setdefault(an, {})[
                    (int(s), int(h)) if kinds == ("lp",) else (int(s), int(h), kind)
                ] = [[math.degrees(x) for x in v[q]] + [v["track"]] for q in ("qa", "qr")]
    return out


SLOT = {m: m - (0 if m < 3 else 3 if m < 6 else 5) for m in range(9)}  # 247's stage offsets


def exclude(argv):
    gap, run, cand, rp, rd, ex = argv
    poses = load(rp, ("lp", "swage"))
    poses.update(load(rd, ("lp", "swage")))
    lines = []
    for other in ("pin_arm_a", "pin_arm_b", "pin_arm_c"):
        for (s, h, k), dq in sorted(poses[D].items()):
            for (s2, h2, k2), oq in sorted(poses.get(other, {}).items()):
                if s2 != s:
                    continue
                for i, a in enumerate(dq):
                    for j, b in enumerate(oq):
                        lines.append(
                            "%s %s %s %s %s|%d|%d|%s|%d|%s"
                            % (
                                D,
                                " ".join("%.6f" % x for x in a),
                                other,
                                " ".join("%.6f" % x for x in b),
                                other,
                                s,
                                h,
                                k,
                                h2,
                                k2,
                            )
                        )
    res = subprocess.run(
        [gap, cand],
        input="\n".join(lines) + "\n",
        cwd=run,
        text=True,
        capture_output=True,
        check=True,
    )
    least = {}
    for ln in res.stdout.splitlines():
        parts = ln.split()
        if len(parts) < 2 or "|" not in parts[0]:
            continue
        key = tuple(parts[0].split("|"))
        dist = float(parts[1])
        if key not in least or dist < least[key][0]:
            least[key] = (dist, " ".join(parts[2:]))
    out = json.load(open(ex))
    n = 0
    for (other, s, h, k, h2, k2), (dist, what) in sorted(least.items()):
        if dist >= out["limit_m"]:
            continue
        for m in range(9):
            if SLOT[m] == int(s):
                out["pairs"].append([D, k, m, int(h), other, k2, m, int(h2), dist, what])
                n += 1
    out["measured"] += len(least)
    out["note"] = (
        "251's pairs, then task 272's: pin_arm_d (candidate %s) against each other "
        "pin arm, %d slot pairs measured, %d module pairs added"
        % (os.path.basename(cand), len(least), n)
    )
    json.dump(out, sys.stdout, indent=0)
    print()
    return 0


def main(argv):
    if argv[1] == "--exclude":
        return exclude(argv[2:])
    gap, run, cand, *paths = argv[1:]
    poses = {}
    for p in paths:
        poses.update(load(p))
    lines, keys = [], []
    for other in ("pin_arm_a", "pin_arm_b", "pin_arm_c"):
        for (s, h), dq in sorted(poses[D].items()):
            if h not in (1, 3):
                continue
            oh = 4 - h  # h1 <-> h3
            oq = poses.get(other, {}).get((s, oh))
            if not oq:
                continue
            for i, a in enumerate(dq):
                for j, b in enumerate(oq):
                    tag = "%s|%d|%d|%d|%d" % (other, s, h, i, j)
                    lines.append(
                        "%s %s %s %s %s"
                        % (
                            D,
                            " ".join("%.6f" % x for x in a),
                            other,
                            " ".join("%.6f" % x for x in b),
                            tag,
                        )
                    )
                    keys.append(tag)
    res = subprocess.run(
        [gap, cand],
        input="\n".join(lines) + "\n",
        cwd=run,
        text=True,
        capture_output=True,
        check=True,
    )
    least = {}
    for ln in res.stdout.splitlines():
        parts = ln.split()
        if len(parts) < 2 or "|" not in parts[0]:
            continue
        other, s, h, _, _ = parts[0].split("|")
        k = (other, int(s), int(h))
        dist = float(parts[1])
        if k not in least or dist < least[k][0]:
            least[k] = (dist, " ".join(parts[2:]))
    print("| other arm | slot | pin_arm_d at | other at | least (m) | nearest pair |")
    print("|---|---:|---|---|---:|---|")
    for (other, s, h), (dist, what) in sorted(least.items()):
        print("| %s | %d | h%d | h%d | %.3f | %s |" % (other, s, h, 4 - h, dist, what))
    lo = min(least.items(), key=lambda kv: kv[1][0])
    print(
        "\nLeast: %.3f m (%s, slot %d, pin_arm_d at h%d); pairs under 0.050 m: %d of %d"
        % (
            lo[1][0],
            lo[0][0],
            lo[0][1],
            lo[0][2],
            sum(1 for v in least.values() if v[0] < 0.05),
            len(least),
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
