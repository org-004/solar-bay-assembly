#!/usr/bin/env python3
"""Each model's worst tracking error in a physics record of bay 0 (task 227, R1).

    python3 -I docs/rover-cell-v41/tracking.py LAYOUT.json RECORD.json [RECORD.json ...]

For every step the record ran (arm_steps, takes, rails: max_joint_error_mrad, max_frame_error_mm),
the worst per catalogue model of the layout's arms, with the step. Prints one line per model.
"""

import json
import sys


def steps(node):
    if isinstance(node, dict):
        if "arm" in node and "max_joint_error_mrad" in node:
            yield node
        for v in node.values():
            yield from steps(v)
    elif isinstance(node, list):
        for v in node:
            yield from steps(v)


def main(argv):
    lay = json.load(open(argv[1]))
    model = {a["name"]: a["model"] for a in lay["arms"]}
    for path in argv[2:]:
        rec = json.load(open(path))
        worst = {}
        for s in steps(rec):
            m = model[s["arm"]]
            for key in ("max_joint_error_mrad", "max_frame_error_mm"):
                w = worst.setdefault((m, key), (-1.0, None))
                if s[key] > w[0]:
                    worst[(m, key)] = (s[key], "%s step %d %s" % (s["arm"], s["number"], s["what"]))
        print(path)
        for (m, key), (v, where) in sorted(worst.items()):
            print("  %-14s %-22s %9.4f  (%s)" % (m, key, v, where))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
