"""Write rover_cell/layouts/rover_cell_v16_legs.json (task 278): task 267's move of pin_arm_c's pin
magazine to platform b's +Y end (docs/rover-cell-pin-c-magazine/make_v16.py) on v44's
rover_cell_v15_legs, with its title and summary naming that base. Run from the repository's root;
then `python3 -I rover_cell/bay_count/make_m8.py rover_cell_v16_legs`.
"""

import json
import subprocess
import sys

NAME, PATH = "rover_cell_v16_legs", "rover_cell/layouts/rover_cell_v16_legs.json"
subprocess.run(
    [
        sys.executable,
        "-I",
        "docs/rover-cell-pin-c-magazine/make_v16.py",
        "rover_cell/layouts/",
        "rover_cell_v15_legs",
        NAME,
    ],
    check=True,
)
d = json.loads(open(PATH).read())
d["title"] = (
    "The rover cell, version 16 with legs: rover_cell_v15_legs (v44) with pin_arm_c's pin magazine taken "
    "at platform b's +Y end, clear of the first rails' take, set and bolts (tasks 267, 278)"
)
d["summary"] = (
    d["summary"]
    .replace("Task 267: rover_cell_v15 (v43)", "Tasks 267, 278: rover_cell_v15_legs (v44)")
    .replace("Everything else is v43's.", "Everything else is v44's.", 1)
)
open(PATH, "w").write(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
