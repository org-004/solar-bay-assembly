"""Write rover_cell/layouts/rover_cell_v15.json (task 262): rover_cell_v14 (v42) with
order.module_set_after "rail_sets" (a module's set waits for its two rails' sets, not their
strap bolts), and nothing else changed. Run from the repository's root; then
`python3 -I rover_cell/bay_count/make_m8.py rover_cell_v15`.
"""
import json

D = "rover_cell/layouts/"
raw = open(D + "rover_cell_v14.json").read()
d = json.loads(raw)
d["name"] = "rover_cell_v15"
d["title"] = ("The rover cell, version 15: rover_cell_v14 (v42) with a module's set waiting for its two "
              "rails' sets, not their strap bolts (order.module_set_after \"rail_sets\") (task 262)")
d["summary"] = (
    "Task 262: rover_cell_v14 (v42) with one field changed: order.module_set_after \"rail_sets\". "
    "module_arm_a sets a module once its two rails are set, not once their strap bolts are driven; bolt_arm "
    "bolts the rails while or after the modules go on, and every bolt still ends before its stage's transfer "
    "and the release. Physics basis: tasks 260 and 261 (bay/sources.md, \"Holding the tube\"): modules set "
    "module after module on unclamped rails all locate within the pins' play, with or without the neighbour's "
    "pins in. Run 257 found the lever (docs/rover-cell-v42-time/). Everything else is v42's. " + d["summary"])
order = {}
for k, v in d["order"].items():
    order[k] = v
    if k == "modules_start":
        order["module_set_after"] = "rail_sets"
order["note"] = ("Task 262: module_set_after rail_sets: the set of module m waits for the sets of rails m and "
                 "m+1, not their strap bolts (tasks 260/261: a module may be set on rails not yet strapped). "
                 + d["order"]["note"])
d["order"] = order
open(D + "rover_cell_v15.json", "w").write(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
