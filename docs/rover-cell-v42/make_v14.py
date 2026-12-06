"""Write rover_cell/layouts/rover_cell_v14.json (task 248): rover_cell_v13 (v41) with the
levers of tasks 222 and 240 that pay on v41: ways_when_clear (layout) and move_time_optimal
(each arm, 240's values). Run from the repository's root; then make_m8.py rover_cell_v14.
Arguments: [name] [dir=OUT] [notopp] [nowwc] [nonest] (nonest: without R4, pin_arm_a's magazine pick 1 mm higher)."""
import json
import sys

D = "rover_cell/layouts/"
TOPP = {"module_arm": 0.87, "module_arm_a": 0.87, "pin_arm_a": 0.86, "pin_arm_b": 0.86,
        "pin_arm_c": 0.86, "bolt_arm": 0.89}


def main(argv):
    args = [a for a in argv[1:] if "=" not in a and a not in ("notopp", "nowwc", "nonest")]
    name = args[0] if args else "rover_cell_v14"
    out = [a.split("=", 1)[1] for a in argv[1:] if a.startswith("dir=")]
    d = out[0] + "/" if out else D
    topp = "notopp" not in argv
    wwc = "nowwc" not in argv
    L = json.load(open(D + "rover_cell_v13.json"))
    L["name"] = name
    L["title"] = ("The rover cell, version 14: rover_cell_v13 (v41) with its moves timed "
                  "time-optimally (task 240's move_time_optimal) and each transfer and bay_out "
                  "started once the arms are clear (task 222's ways_when_clear) (task 248)")
    L["summary"] = ("Task 248: rover_cell_v13 (v41) with the levers priced on v41 that gain at least "
                    "0.3 s a module on both seeds: move_time_optimal on every arm (task 240: each move "
                    "timed by TOPP-RA along its own path, smoothed over jerk_rise_s 0.1 s, the track "
                    "held to its acceleration, at most 0.87 (KR 210), 0.86 (KR 20), 0.89 (KR 10) of "
                    "every motor; legs keep move_torque_limit) and ways_when_clear (task 222: a "
                    "transfer and the bay_out start once every arm going back to wait is clear of "
                    "the bay and the rover). pin_arm_a's magazine pick point 0.051 m above its nest "
                    "(was 0.050: physics found the tool nose 0.049984 m from it on v41). first_rail_early (0.00 s on v41, run 234) and "
                    "moves_against_motion (task 230, not on main) are not carried. " + L["summary"])
    seen = set()
    for a in L["arms"]:
        if topp and a["name"] in TOPP:
            a["move_time_optimal"] = TOPP[a["name"]]
            seen.add(a["name"])
    assert not topp or seen == set(TOPP), seen
    if wwc:
        L["ways_when_clear"] = True
    if "nonest" not in argv:  # R4: pin_arm_a's magazine pick point 1 mm higher above its nest
        st = [s for s in L["stocks"] if s["name"] == "pins"]
        assert len(st) == 1 and abs(st[0]["pick_pos"][2] - 0.57) < 1e-9, st
        st[0]["pick_pos"][2] = 0.571
        st[0]["source"] = st[0]["source"].replace(
            "the pick point is 0.05 m above the nest's top",
            "the pick point is 0.051 m above the nest's top (task 248: 0.05 m until v41, where "
            "physics found pin_arm_a's tool nose 0.049984 m from the nest in its servo lag)")
    with open(d + name + ".json", "w") as f:
        json.dump(L, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("wrote", d + name + ".json")


if __name__ == "__main__":
    main(sys.argv)
