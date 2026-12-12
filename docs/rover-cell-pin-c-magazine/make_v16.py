"""Write rover_cell/layouts/rover_cell_v16.json (task 267): rover_cell_v15 (v43) with pin_arm_c's pin
magazine nest moved from platform b's -Y end (y -2.3) to its +Y end (y +2.3, the mirror of pins_1 on
platform a), its pick point 1 mm higher (0.571, as pins' since task 248), and pin_arm_c's pins_take
stop from -2.0 to +2.0; nothing else changed. Run from the
repository's root; then `python3 -I rover_cell/bay_count/make_m8.py rover_cell_v16`.
"""

import json
import sys

# make_v16.py [OUT_DIR [BASE NAME]]: the same change on another base layout (e.g. rover_cell_v15_legs).
D = sys.argv[1] if len(sys.argv) > 1 else "rover_cell/layouts/"
BASE, NAME = (
    (sys.argv[2], sys.argv[3]) if len(sys.argv) > 3 else ("rover_cell_v15", "rover_cell_v16")
)
d = json.loads(open("rover_cell/layouts/" + BASE + ".json").read())
d["name"] = NAME
d["title"] = (
    "The rover cell, version 16: rover_cell_v15 (v43) with pin_arm_c's pin magazine taken at "
    "platform b's +Y end, clear of the first rails' take, set and bolts (task 267)"
)
d["summary"] = (
    "Task 267: rover_cell_v15 (v43) with pin_arm_c's magazine nest (stock pins_2, item pin_lane_b's nest_0) "
    "at y +2.3 instead of -2.3 (its pick point 0.051 m above the nest, as pins' since task 248) and pin_arm_c's "
    "pins_take stop at +2.0 instead of -2.0. At -2.3 the take met "
    "module_arm's takes and sets of rails 0 and 1 and bolt_arm's bolts of them, so pin_arm_c waited 25.0 s to "
    "take it, and stage 1's first module set waits for that take and its park (the staged magazine rule). "
    "Everything else is v43's. " + d["summary"]
)
for s in d["stocks"]:
    if s["name"] == "pins_2":
        s["pick_pos"][1] = 2.3
        s["pick_pos"][2] = 0.571
        s["source"] = (
            "Task 267: at platform b's +Y end (was y -2.3), the pick point 0.051 m above the nest's top "
            "(was 0.050: physics found pin_arm_c's tool nose 0.049991 m from it there, as task 248 found "
            "for pin_arm_a's). " + s["source"]
        )
for it in d["items"]:
    if it["name"] == "pin_lane_b":
        for b in it["boxes"]:
            if b["name"] == "nest_0":
                b["pos"][1] = 2.3
for a in d["arms"]:
    if a["name"] == "pin_arm_c":
        a["stops"]["pins_take"] = [2.0]
open(D + NAME + ".json", "w").write(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
