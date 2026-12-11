#!/usr/bin/env python3
"""Writes line P (or BASE, task 500) with another tack pattern (task 454, docs/rover-cell-tack-count/README.md):
rover_cell/layouts/<base>_<pattern>.json from <base>.json.

One field changes, line.rivets_held (run 319): the holes whose rivets the module arm holds the
module for (the tack) before it lets go; the others are the finish rivets, set after. Nothing of
the cell changes. Holes 0-3 as line K's record numbers them: 0 and 1 on the module's rail at -y
(place 0's shared rail), 2 and 3 at +y; 0 and 2 at x = -395 mm, 1 and 3 at +395.

  diag   the diagonal: holes 0 and 3 at both places (one tack on each rail, at opposite ends;
         run 319's screen)
  one    one tack on the outer rail: hole 3 at place 0, hole 1 at place 1 (task 443's "one tack")
  held   held through: holes 0-3 at both places (task 500): the module arm holds its module until
         all four of its rivets are set, so there is no tacked stage

Its twin of 8 is made from it by rover_cell/bay_count/make_m8.py.

  python3 -I docs/rover-cell-tack-count/make_tack.py diag|one|held [BASE [TASK]]   (from the root)

TASK names the task in the title and summary (default 454 on line P, else 500; task 520 put held on
rover_cell_line_q_strap, v67).
"""
import json
import os
import sys

PATTERNS = {
    "diag": ([[0, 3], [0, 3]], "a diagonal tack (holes 0 and 3: one on each rail, at opposite ends)"),
    "one": ([[3], [1]], "one tack (hole 3 at place 0, hole 1 at place 1, on the outer rail)"),
    "held": ([[0, 1, 2, 3], [0, 1, 2, 3]],
             "all four rivets set while held (holes 0-3 at both places: no tacked stage)"),
}


def main(argv):
    if len(argv) < 2 or argv[1] not in PATTERNS:
        sys.stderr.write(__doc__)
        return 2
    pattern = argv[1]
    base = argv[2] if len(argv) > 2 else "rover_cell_line_p"
    held, what = PATTERNS[pattern]
    layouts = os.path.join("rover_cell", "layouts")
    with open(os.path.join(layouts, base + ".json")) as f:
        layout = json.load(f)
    name = base + "_" + pattern
    layout["name"] = name
    task = argv[3] if len(argv) > 3 else ("454" if base == "rover_cell_line_p" else "500")
    layout["title"] = layout["title"] + ", " + what.split(" (")[0] + " (task " + task + ")"
    layout["summary"] = layout["summary"] + " Task " + task + ": the module arm lets go after " + what + \
        "; the other rivets are set after it. Made from " + base + \
        " by docs/rover-cell-tack-count/make_tack.py."
    layout["line"]["rivets_held"] = held
    path = os.path.join(layouts, name + ".json")
    with open(path, "w") as f:
        json.dump(layout, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("wrote " + path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
