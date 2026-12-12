#!/usr/bin/env python3
"""Task 218 (R3's re-plan): v39's two layouts with path_tries 16 (was 8), into a scratch dir.

    python3 -I docs/rover-cell-v39-time/make_pt16.py <out_dir>

Writes <out_dir>/rover_cell_v11_pt16.json and rover_cell_v11_m8_pt16.json: rover_cell_v11 and
rover_cell_v11_m8 with "path_tries" 16 (layout/layout.h kMaxPathTries) and nothing else changed
but the name. Not a candidate version: a check of the account's "pin moves slower than the time
model" term (README, R3). Plan them from bazel-bin/layout/plan_layout.runfiles/_main with
LAYOUT_DIR=<out_dir> (library planner.md).
"""

import json
import os
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    os.makedirs(argv[1], exist_ok=True)
    for name in ("rover_cell_v11", "rover_cell_v11_m8"):
        with open(os.path.join(ROOT, "rover_cell", "layouts", name + ".json")) as f:
            lay = json.load(f)
        lay["name"] = name + "_pt16"
        lay["path_tries"] = 16
        out = os.path.join(argv[1], name + "_pt16.json")
        with open(out, "w") as f:
            json.dump(lay, f, indent=2)
            f.write("\n")
        print("wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
