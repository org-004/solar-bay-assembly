"""Write rover_cell/layouts/rover_cell_v15_legs.json (task 268): rover_cell_v15 (v43) with
leg_time_optimal on every arm (approach and retreat legs timed by TOPP-RA where quicker than
their law), and nothing else changed. Run from the repository's root; then
`python3 -I rover_cell/bay_count/make_m8.py rover_cell_v15_legs`.

    python3 -I docs/rover-cell-v43-legs/make_legs.py [KR210 KR20 KR10]

The three figures are leg_time_optimal by model (default: the moves' move_time_optimal, at most the legs' measured limits less 0.01).
"""

import json
import sys

LIMITS = {"kr210_r2700_2": 0.87, "kr20_r1810_2": 0.86, "kr10_r1100_2": 0.89}
if len(sys.argv) == 4:
    LIMITS = dict(zip(["kr210_r2700_2", "kr20_r1810_2", "kr10_r1100_2"], map(float, sys.argv[1:])))
D = "rover_cell/layouts/"
d = json.loads(open(D + "rover_cell_v15.json").read())
d["name"] = "rover_cell_v15_legs"
d["title"] = (
    "The rover cell, version 15 with its legs timed time-optimally: rover_cell_v15 (v43) with "
    "leg_time_optimal on every arm (task 268)"
)
d["summary"] = (
    "Task 268: rover_cell_v15 (v43) with one field added on every arm: leg_time_optimal (%s). Each "
    "approach and retreat leg is timed by TOPP-RA along its own path (the cubic spline physics plays), "
    "smoothed over jerk_rise_s 0.1 s, every motor within that fraction of its limit, the working point "
    "within the legs' caps, and played so where that is quicker than its law. Everything else is v43's. "
    % ", ".join("%s %.2f" % (k, v) for k, v in LIMITS.items())
    + d["summary"]
)
for a in d["arms"]:
    out = {}
    for k, v in a.items():
        out[k] = v
        if k == "move_time_optimal":
            out["leg_time_optimal"] = LIMITS[a["model"]]
    assert "leg_time_optimal" in out, a["name"]
    a.clear()
    a.update(out)
open(D + "rover_cell_v15_legs.json", "w").write(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
