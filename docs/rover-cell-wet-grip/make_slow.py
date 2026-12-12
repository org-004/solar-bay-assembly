"""Task 471, R3 (c): line P with its module arms' torque capped lower, the held module's acceleration capped with
it. Writes <DIR>/rover_cell_line_p_slow<NN>.json from rover_cell/layouts/rover_cell_line_p.json (run from the
root); its twin of 8 by rover_cell/bay_count/make_m8.py (count_option.sh does both).

    python3 -I docs/rover-cell-wet-grip/make_slow.py NN DIR      NN: the limit in hundredths (70, 65)

Only module_arm_a's and module_arm_b's move_torque_limit, move_time_optimal and leg_time_optimal change (0.86 on
P): every move and leg of the module arms is timed to that share of the motors' torque. 0.65 is the least that
plans: below it the take's legs ask 0.60-0.63 of axis 2's limit at speed scale 0.3 (the module's weight).
"""

import json
import os
import sys


def main(argv):
    nn, out = int(argv[0]), argv[1]
    lim = nn / 100.0
    with open(os.path.join("rover_cell", "layouts", "rover_cell_line_p.json")) as f:
        layout = json.load(f)
    name = "rover_cell_line_p_slow%d" % nn
    layout["name"] = name
    layout["title"] += ", module arms at %.2f of torque" % lim
    for a in layout["arms"]:
        if a["name"].startswith("module_arm"):
            for k in ("move_torque_limit", "move_time_optimal", "leg_time_optimal"):
                a[k] = lim
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, name + ".json")
    with open(path, "w") as f:
        json.dump(layout, f, indent=2, ensure_ascii=False)
    print("wrote " + path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
