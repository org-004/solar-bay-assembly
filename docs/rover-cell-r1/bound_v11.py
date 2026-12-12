#!/usr/bin/env python3
"""Task 209: the bound files of rover_cell_v11 and rover_cell_v11_m8, as run 192 made v8_ta's.

    python3 -I docs/rover-cell-r1/bound_v11.py <cycle_s v11> <cycle_s v11_m8>

Copies rover_cell/bound/rover_cell_v8_ta.json (and _m8) to rover_cell_v11.json (and _m8) and runs
layout_terms.py on each with its layout and committed plan (--write). v11 differs from v8_ta only
in the KR 210s' timing (move_torque_limit 0.90 for speed_scale 0.80/0.75); the bound's move terms
use the datasheet's tool speeds, not the slowed ones, so the floor stays v8_ta's lower bound.
Then: bazel run //rover_cell/bound:cycle_bound -- rover_cell/bound/rover_cell_v11.json
"""

import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
B = os.path.join(ROOT, "rover_cell", "bound")


def main(argv):
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    for name, src, cycle in (
        ("rover_cell_v11", "rover_cell_v8_ta", float(argv[1])),
        ("rover_cell_v11_m8", "rover_cell_v8_ta_m8", float(argv[2])),
    ):
        layout = os.path.join(ROOT, "rover_cell", "layouts", name + ".json")
        plan = os.path.join(ROOT, "rover_cell", "plans", name + ".json")
        out = os.path.join(B, name + ".json")
        shutil.copy(os.path.join(B, src + ".json"), out)
        subprocess.run(
            [
                sys.executable,
                "-I",
                os.path.join(B, "layout_terms.py"),
                out,
                layout,
                plan,
                "--write",
            ],
            check=True,
            capture_output=True,
        )
        p = json.load(open(out))
        p["name"] = name
        p["about"] = (
            "%s (task 209): %s's file with its stages and moves from layout_terms.py on "
            "layouts/%s.json and its committed plan plans/%s.json. It differs from %s only in "
            "move_torque_limit 0.90 on the two KR 210s (for speed_scale 0.80 / 0.75); the moves' "
            "tool speeds are the datasheet's, not the slowed ones, so the floor stays a lower bound. "
            "'reference_cycle_s' is the scorecard's cycle_s." % (name, src, name, name, src)
        )
        p["reference_cycle_s"] = {
            "value": cycle,
            "basis": "scores/%s.json cycle_s: %.2f s a bay over three bays (task 209, seed 1)"
            % (name, cycle),
        }
        with open(out, "w") as f:
            json.dump(p, f, indent=2)
            f.write("\n")
        print("wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
