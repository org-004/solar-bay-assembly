"""Write rover_cell/layouts/<name>.json (task 270): task 264's remedy for the small arms' tracks
(docs/rover-cell-small-tracks/) on v45's rover_cell_v16_legs. Run from the repository's root; then
`python3 -I rover_cell/bay_count/make_m8.py <name>`.
Arguments: NAME VARIANT, VARIANT one of
  r1   the remedy: every track at Guedel's published figures (docs/rover-cell-tracks/make_tracks.py:
       TMF-3 under the KR 210s, TMF-1 under the KR 20s and the KR 10), and on the four small arms
       move_servo_inertia and track.overtravel_m 0.01;
  r2   r1 with pin_arm_b's magazine pick (stock pins_1) 0.051 m above its nest, as pins' (248) and
       pins_2's (267) already are (the registered layout, rover_cell_v17_legs);
  r3   r2 with the KR 210s (module_arm, module_arm_a) opted in to move_servo_inertia too.
Nothing else of v45 changes: stations, nests, stops, legs, limits, order."""

import importlib.util
import json
import sys

BASE = "rover_cell/layouts/rover_cell_v16_legs.json"
spec = importlib.util.spec_from_file_location("mt", "docs/rover-cell-tracks/make_tracks.py")
mt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mt)
OVERTRAVEL = 0.01
TITLE = {
    "r1": (
        "The rover cell, version 17 with legs (variant r1): rover_cell_v16_legs (v45) with every arm's "
        "track at its maker's published figures, followed in physics by task 264's remedy (task 270)"
    ),
    "r2": (
        "The rover cell, version 17 with legs: rover_cell_v16_legs (v45) with every arm's track at its "
        "maker's published figures (Guedel TMF-3 under the KR 210s, TMF-1 under the KR 20s and the "
        "KR 10), the small arms timed with their servos' h kv qdd and their tracks' stops beyond the "
        "stroke (tasks 255, 264, 270)"
    ),
    "r3": (
        "The rover cell, version 17 with legs (variant r3): v17 with the KR 210s also timed with their "
        "servos' h kv qdd (task 270)"
    ),
}
SUMMARY = (
    "Task 270: rover_cell_v16_legs (v45) with task 264's remedy. Every track at its maker's figures "
    "(basis vendor, run 249): the KR 210s' a Guedel TMF-3 (2.5 m/s, 3.0 m/s^2, carriage 380 kg, "
    "drive force 10,545 N; was ours 1.5 m/s, 1.5 m/s^2, 800 kg, 6,000 N), the KR 20s' and the KR 10's "
    "a TMF-1 (3.0 m/s, 8.0 m/s^2, carriage 78 kg, 4,350 N; was ours 1.5 m/s, 2.0 m/s^2, 6,000 N). On "
    "the {who}: move_servo_inertia (moves, legs and the torque gate count the physics servos' "
    "h (kv + damping) qdd). On the small arms' tracks: overtravel_m 0.01 (the stops 10 mm beyond the "
    "stroke in physics; they wait at a stroke's end).{nest} Everything else is v45's. "
)
NEST = (
    " pin_arm_b's magazine pick (stock pins_1) 0.051 m above its nest instead of 0.050, as pins' "
    "(248) and pins_2's (267): all three pin nests now stand 1 mm off."
)


def main(argv):
    name, variant = argv[1], argv[2]
    L = json.load(open(BASE))
    L["name"] = name
    L["title"] = TITLE[variant]
    who = "four small arms" + (" and the two KR 210s" if variant == "r3" else "")
    L["summary"] = SUMMARY.format(who=who, nest=NEST if variant != "r1" else "") + L["summary"]
    seen = set()
    for a in L["arms"]:
        t = a["track"]
        kind = "big" if a["name"] in mt.BIG else "small"
        typ, v, acc, c, f, load, ftext, why = mt.GUDEL[kind]
        beam = t["mass_kg"] / 2.0
        t.update(
            speed=v,
            accel=acc,
            mass_kg=beam + c,
            carriage_kg=c,
            force_n=f,
            basis="vendor",
            source=mt.SRC.format(typ=typ, v=v, a=acc, load=load, c=c, f=ftext, why=why, b=beam),
        )
        if kind == "small":
            t["overtravel_m"] = OVERTRAVEL
            a["move_servo_inertia"] = True
        elif variant == "r3":
            a["move_servo_inertia"] = True
        seen.add(a["name"])
    assert seen == set(mt.BIG + mt.SMALL), seen
    if variant != "r1":
        s = next(s for s in L["stocks"] if s["name"] == "pins_1")
        assert abs(s["pick_pos"][2] - 0.570) < 1e-9, s["pick_pos"]
        s["pick_pos"][2] = 0.571
        s["source"] = (
            "Designed here: the pick point is 0.051 m above the nest's top (task 270, as pins' "
            "since 248 and pins_2's since 267; 0.050 until v45); the lane and its nests are "
            "the item pin_lane."
        )
    path = "rover_cell/layouts/%s.json" % name
    with open(path, "w") as fh:
        fh.write(json.dumps(L, indent=2, ensure_ascii=False) + "\n")
    print("wrote", path, variant)


if __name__ == "__main__":
    main(sys.argv)
