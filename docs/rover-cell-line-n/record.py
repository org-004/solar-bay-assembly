#!/usr/bin/env python3
"""Task 385: a physics record's torque by arm (rover_cell/physics/<name>.json, run_physics --bay 0
--write): each arm's worst torque ratio over every step it runs (arm steps, module takes and sets,
rail sets) with its joint and step, the clips (ratio 1.0, the servo's limit), physics_share as
the record counts it (counted_s) and the module arm's steps one by one.

  python3 -I docs/rover-cell-line-n/record.py NAME [NAME ...] [--steps]    (from the root)
"""

import json
import sys


def steps(node):
    if isinstance(node, dict):
        if isinstance(node.get("torque_ratio"), list) and "number" in node:
            yield node
        for k, v in node.items():
            yield from steps(v)
    elif isinstance(node, list):
        for v in node:
            yield from steps(v)


def main(argv):
    names = [a for a in argv[1:] if not a.startswith("--")]
    for name in names:
        with open("rover_cell/physics/%s.json" % name) as f:
            r = json.load(f)
        seen, worst, clips = set(), {}, []
        rows = []
        for s in steps(r):
            key = (s["number"], s.get("arm", ""), s.get("what", ""))
            if key in seen:
                continue
            seen.add(key)
            tr = s["torque_ratio"]
            m = max(tr)
            j = "j%d" % (tr.index(m) + 1) if tr.index(m) < 6 else "track"
            if m >= 1.0:
                clips.append("%s step %d %s %s" % (s.get("arm"), s["number"], s.get("what"), j))
            a = s.get("arm", "")
            if a not in worst or m > worst[a][0]:
                worst[a] = (m, j, s["number"], s.get("what", ""))
            if a == "module_arm":
                rows.append((s["number"], s.get("what", ""), m, j))
        print(
            "## %s: %d steps, clips %d, counted %.6f s"
            % (name, len(seen), len(clips), r["counted_s"])
        )
        for c in clips:
            print("clip:", c)
        print("| arm | worst ratio | joint | step | what |")
        print("|---|---|---|---|---|")
        for a in sorted(worst):
            m, j, n, w = worst[a]
            print("| %s | %.4f | %s | %d | %s |" % (a, m, j, n, w))
        if "--steps" in argv:
            print("module_arm by step:")
            for n, w, m, j in sorted(rows):
                print("  %3d %-24s %.4f %s" % (n, w, m, j))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
