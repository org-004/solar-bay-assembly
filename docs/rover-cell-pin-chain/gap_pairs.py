#!/usr/bin/env python3
"""Task 251, R5: for each pair of holes of one module that a floor's schedule works at the same
time with two arms, the least distance between the two arms (links, carriages, pin tools) at the
checker's work poses, against C16's 50 mm.

    python3 -I docs/rover-cell-pin-chain/gap_pairs.py <arm_gap binary> <runfiles dir> <layout.json> \
        <rep_a.json> <rep_b.json> <rep_c.json> <floor file> [<floor file> ...]

Work poses: `check_layout rover_cell_v13_reach_<x> --report-out` (247's probes, each giving one
pin arm every hole of the 9-module bay); the twin's modules 0-7 sit on the same slots at the same
tube offsets, so the 9-module poses serve both types. A locate-pin is the locate's and the pin's
work poses (both measured, the least kept); a swage its swage pose. Two steps are "at the same
time" when their process intervals overlap by more than 0.

    python3 -I docs/rover-cell-pin-chain/gap_pairs.py --exclude <arm_gap> <runfiles dir> \
        <layout.json> <rep_a.json> <rep_b.json> <rep_c.json> > exclude_50mm.json

writes instead every pair of steps of one module (two holes, two arms, each step lp or swage,
modules 0-8) whose least distance is under 50 mm: `pin_chain.py --exclude` keeps them apart in
time.
"""

import json
import re
import subprocess
import sys


def poses(paths):
    out = {}
    for path in paths:
        rep = json.load(open(path))
        arm = "pin_arm_" + re.search(r"_reach_([abc])$", rep["layout"]).group(1)
        for p in rep["report"]["points"]:
            mm = re.match(r"(locate|pin|swage) (\d+)/(\d+)$", p["item"])
            if p["arm"] == arm and mm and p.get("work_reached", True):
                out[(arm, mm.group(1), int(mm.group(2)), int(mm.group(3)))] = (
                    p["work_deg"],
                    p["track"],
                )
    return out


def pairs(path):
    sched, cur = {}, None
    for line in open(path):
        m = re.match(r"## Stage (\d+), (free|as set):", line)
        if m:
            cur = (int(m.group(1)), m.group(2))
            sched[cur] = []
            continue
        m = re.match(r"- +([\d.]+) - +([\d.]+) (\S+) (lp|swage) (\d+)/(\d+)", line)
        if m and cur:
            sched[cur].append(
                (
                    float(m.group(1)),
                    float(m.group(2)),
                    m.group(3),
                    m.group(4),
                    int(m.group(5)),
                    int(m.group(6)),
                )
            )
    out = []
    for (k, label), s in sorted(sched.items()):
        for i, a in enumerate(s):
            for b in s[i + 1 :]:
                if a[2] != b[2] and a[4] == b[4] and min(a[1], b[1]) - max(a[0], b[0]) > 1e-6:
                    out.append((k, label, a, b))
    return out


def measure(gap, run, layout, lines):
    res = subprocess.run(
        [gap, layout],
        input="\n".join(lines) + "\n",
        cwd=run,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    best = {}
    for line in res.splitlines():
        tag, d, pair = line.split("\t")
        key = tag.strip()
        if key not in best or float(d) < best[key][0]:
            best[key] = (float(d), pair)
    return best


def exclude(argv):
    gap, run, layout, reps = argv[2], argv[3], argv[4], argv[5:8]
    P = poses(reps)
    arms = ("pin_arm_a", "pin_arm_b", "pin_arm_c")
    kinds = {"lp": ("locate", "pin"), "swage": ("swage",)}
    lines = []
    for m in range(9):
        for an in arms:
            for bn in arms:
                if an >= bn:
                    continue
                for h in range(4):
                    for h2 in range(4):
                        if h == h2:
                            continue
                        for x in kinds:
                            for y in kinds:
                                for xa in kinds[x]:
                                    for yb in kinds[y]:
                                        pa, pb = P.get((an, xa, m, h)), P.get((bn, yb, m, h2))
                                        if pa is None or pb is None:
                                            continue
                                        lines.append(
                                            "%s %s %.6f %s %s %.6f %s|%s|%d|%d|%s|%s|%d|%d"
                                            % (
                                                an,
                                                " ".join("%.6f" % v for v in pa[0]),
                                                pa[1],
                                                bn,
                                                " ".join("%.6f" % v for v in pb[0]),
                                                pb[1],
                                                an,
                                                x,
                                                m,
                                                h,
                                                bn,
                                                y,
                                                m,
                                                h2,
                                            )
                                        )
    best = measure(gap, run, layout, lines)
    pairs = []
    for key, (d, pair) in sorted(best.items()):
        an, x, m, h, bn, y, m2, h2 = key.split("|")
        if d < 0.050:
            pairs.append([an, x, int(m), int(h), bn, y, int(m2), int(h2), round(d, 4), pair])
    json.dump({"limit_m": 0.050, "measured": len(best), "pairs": pairs}, sys.stdout, indent=1)
    print()
    return 0


def main(argv):
    if argv[1] == "--exclude":
        return exclude(argv)
    gap, run, layout, reps, floors = argv[1], argv[2], argv[3], argv[4:7], argv[7:]
    P = poses(reps)
    lines, tags = [], []
    for f in floors:
        for k, label, a, b in pairs(f):
            ka = ("locate", "pin") if a[3] == "lp" else ("swage",)
            kb = ("locate", "pin") if b[3] == "lp" else ("swage",)
            for x in ka:
                for y in kb:
                    pa, pb = P.get((a[2], x, a[4], a[5])), P.get((b[2], y, b[4], b[5]))
                    if pa is None or pb is None:
                        print(
                            "no pose: %s %s %d/%d or %s %s %d/%d"
                            % (a[2], x, a[4], a[5], b[2], y, b[4], b[5]),
                            file=sys.stderr,
                        )
                        continue
                    tag = "%s|%d|%s|%s %s %d/%d|%s %s %d/%d|%.2f-%.2f" % (
                        f.split("/")[-1],
                        k,
                        label,
                        a[2],
                        a[3],
                        a[4],
                        a[5],
                        b[2],
                        b[3],
                        b[4],
                        b[5],
                        max(a[0], b[0]),
                        min(a[1], b[1]),
                    )
                    lines.append(
                        "%s %s %.6f %s %s %.6f %s"
                        % (
                            a[2],
                            " ".join("%.6f" % v for v in pa[0]),
                            pa[1],
                            b[2],
                            " ".join("%.6f" % v for v in pb[0]),
                            pb[1],
                            tag,
                        )
                    )
    best = measure(gap, run, layout, lines)
    print(
        "| floor file | stage | free / as set | step 1 | step 2 | together (s) | least distance "
        "(m) | nearest pair | under 50 mm |"
    )
    print("|---|---:|---|---|---|---|---:|---|---|")
    for key, (d, pair) in best.items():
        f, k, label, s1, s2, t = key.split("|")
        print(
            "| %s | %s | %s | %s | %s | %s | %.4f | %s | %s |"
            % (f, k, label, s1, s2, t, d, pair, "**yes**" if d < 0.050 else "no")
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
