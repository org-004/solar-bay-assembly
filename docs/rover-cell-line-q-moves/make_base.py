#!/usr/bin/env python3
"""Writes the base line of task 476: rover_cell/layouts/rover_cell_line_q_shaded_dock.json, a bay of 9.

It is line Q docked (task 490, v62: rover_cell/layouts/rover_cell_line_q_dock.json, read as committed)
without its "canopy" and so without the arms' 3.45 m ceiling, as task 493 took them off v61 (the owner,
2026-12-10: the cell is assumed shaded). That is task 493's shaded line (rover_cell_line_q_shaded) with
task 490's docks and re-planned takes: the two differ from v61 in nothing else. The tack stays the
outer-rail tack (task 454 kept it). Nothing else of v62 changes.

The four levers are then added by the makers of their own studies, in this order (from the root):

  python3 -I docs/rover-cell-line-q-moves/make_base.py
  python3 -I docs/rover-cell-fasten-at-seat/make_seat.py rover_cell_line_q_shaded_dock
  python3 -I docs/rover-cell-rail-take/make_rail_take.py rover_cell_line_q_shaded_dock_seat
  python3 -I docs/rover-cell-move-rounding/make_round.py rover_cell_line_q_shaded_dock_seat_rails
  python3 -I docs/rover-cell-wait-at-approach/make_hover.py rover_cell_line_q_shaded_dock_seat_rails_round
  python3 -I docs/rover-cell-move-rounding/make_round.py rover_cell_line_q_shaded_dock

and each twin of 8 by rover_cell/bay_count/make_m8.py.
"""
import copy
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
BASE = "rover_cell_line_q_dock"
NAME = "rover_cell_line_q_shaded_dock"


def main():
    with open(os.path.join(ROOT, "rover_cell/layouts/%s.json" % BASE)) as f:
        L = copy.deepcopy(json.load(f))
    if "canopy" not in L:
        raise SystemExit("%s carries no canopy" % BASE)
    del L["canopy"]
    L["name"] = NAME
    L["title"] = ("Shaded docked line (task 476): line Q docked (v62) without its canopy or the arms' ceiling; "
                  "the cell works in shade set up on site")
    L["summary"] = ("Line Q docked (task 490, v62: line Q with SAXM cups, each opened pallet leaned back 15 deg "
                    "on a dock against a plate) without task 430's canopy (masts, roof and skirts) and without "
                    "the arms' 3.45 m ceiling it brought, as task 493 took them off v61: the cell is assumed to "
                    "work in shade set up on site (the owner, 2026-12-10). Re-planned without the ceiling. "
                    "Nothing else of v62 changes; the tack is the outer-rail tack. Made by "
                    "docs/rover-cell-line-q-moves/make_base.py.")
    path = os.path.join(ROOT, "rover_cell/layouts/%s.json" % NAME)
    with open(path, "w") as f:
        json.dump(L, f, indent=2)
        f.write("\n")
    print("wrote", path)


if __name__ == "__main__":
    main()
