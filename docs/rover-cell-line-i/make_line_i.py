#!/usr/bin/env python3
"""Writes line I (task 303) as a layout: rover_cell/layouts/<name>.json, a bay
of 9. Its twin of 8 is made from it by rover_cell/bay_count/make_m8.py.

I is line H (docs/rover-cell-line-h/make_line_h.py, task 293, v49) without its
two hold-downs (the owner, 2026-12-07): each rail arm sets its rail and keeps
gripping it at its place while the nut arm under the tube bolts its strap,
then lets go and clears before the index (line.rails_held: the planner waits
the rail arm at its work pose until the end of the strap bolt's work; the
line adds no hold-down seconds to any step). Nothing holds the tube but the
rover, as on H.

--supply picks the rail station's supply (task 303, R2):
  one    H's magazine between the rail arms, one rail at a time (screen a);
  lanes  two lanes, one behind each rail arm on its far side from the other
         arm (stocks[].pick_offsets: rail k is picked in lane k % 2), so both
         arms take at once and each turns away from the other (screen b).
Both keep H's takes during the index (line.takes_early). module_arm_b swings
its module over the rail station (G's swap), so each rail set of a stop waits
for the start of that swing (line.held_after_swing; --no-swing-first leaves
it out).

  python3 -I docs/rover-cell-line-i/make_line_i.py [--name NAME] [--supply one|lanes]   (from the root)
"""

import argparse
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "make_line_h", os.path.join(HERE, "..", "rover-cell-line-h", "make_line_h.py")
)
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)

MAGAZINE_X = (-2.85, -1.90)  # G's: 0.95 m along X, the rail's long side.
LANE_Y = (0.70, 2.156)  # Each lane 0.156 m beyond its arm's base from the other arm.
LANE_W = 0.30  # A lane's width across (Y); the rail is 0.10 m wide.


def lanes(L):
    st = L["stocks"][0]
    arms = {a["name"]: a for a in L["arms"]}
    assert abs(arms["rail_arm_0"]["base_pos"][1] - LANE_Y[0]) < 0.2
    assert abs(arms["rail_arm_1"]["base_pos"][1] - LANE_Y[1]) < 0.2
    top, deck = st["pick_pos"][2], None
    for b in st["boxes"]:
        deck = b["pos"][2] - b["size"][2] / 2
        h = b["size"][2]
    xm = round(sum(MAGAZINE_X) / 2, 4)
    ym = st["pick_pos"][1]
    st["boxes"] = [
        {
            "name": "lane_%d" % k,
            "size": [round(MAGAZINE_X[1] - MAGAZINE_X[0], 4), LANE_W, h],
            "pos": [xm, y, round(deck + h / 2, 4)],
        }
        for k, y in enumerate(LANE_Y)
    ]
    st["pick_offsets"] = [[0.0, round(y - ym, 4), 0.0] for y in LANE_Y]
    st["mass_kg"] = 300.0
    st["how"] = (
        "A rail magazine of two lanes 0.95 m long on platform a, one behind each rail arm "
        "on its far side from the other arm (y %.3f and %.3f), each presenting one 850 mm "
        "rail top up, long side along X, its clips on and its strap hanging open, its top "
        "%.2f m above the ground; the even rails in lane 0 for rail_arm_0, the odd in lane 1 "
        "for rail_arm_1, so both arms take at once and each turns away from the other; "
        "refilled from the rails' port at platform a's -X side." % (LANE_Y[0], LANE_Y[1], top)
    )
    st["source"] = (
        "Designed here (task 303): G's 0.95 m magazine split in two lanes of %.2f m, one "
        "for each rail arm (run 297's two-lane reading)." % LANE_W
    )


def make(n, name, src, clip_s=3.0, supply="one", swing=True):
    L = H.make(n, name, src, clip_s)
    L["items"] = [it for it in L["items"] if not it["name"].startswith("hold_down")]
    line = L["line"]
    del line["hold_down_s"]
    del line["hold_down_lift_m"]
    line["rails_held"] = True
    if swing:
        # module_arm_b turns its module through +Y, over the rail station (G's swap): a rail
        # held there, and its nut arm bolting under it, stand in that swing for ~11 s a stop,
        # so each rail set of a stop waits for the swing to have passed (task 303's screens:
        # rail_arm_0 alone 132.28 s a bay of 9 over three bays, both 130.03, neither 145.07).
        line["held_after_swing"] = ["rail_arm_0", "rail_arm_1"]
    line["note"] = (
        "Line I (task 303): line H's stations without hold-downs; each rail arm grips its rail at "
        "its place until the strap bolt's work ends (rails_held). index_settle_s: run 139's "
        "expected index less its drive; rivet_set_s %.1f: 282's GAV HF start-to-start figure for "
        "one set of the four heads (2.5-4.5 s), the clips fitted to the rails at the rail feeder, "
        "off the line; heads_clear_s: the heads' 0.14 m drop on a Gudel FP-5 Z axis (281). Four "
        "rivets at the 790 mm span, a 1.5 mm stainless clip under each (283, 287). takes_early: "
        "each arm's first take of a stop starts with the index to it." % clip_s
    )
    for a in L["arms"]:
        if a["name"].startswith("rail_arm_"):
            a["does"] = (
                "A fixed KUKA KR 20 R1810-2 on a pedestal on platform a at a rail place: takes "
                "each rail of its place from the rail magazine beside it, sets it on the tube "
                "from above and grips it there while the nut arm below tightens its strap "
                "(task 303: no hold-down), then lets go and clears before the index."
            )
    for w in L["work"]:
        if w["kind"] == "rail_set":
            w["note"] = (
                "Tab into its hole (3 s, the cell's); the arm then grips the rail until its "
                "strap bolt is done (line.rails_held), a wait in the plan."
            )
        if w["kind"] == "strap_bolt":
            w["note"] = (
                "Run down and torque (6 s, the cell's), the rail gripped by its setting arm."
            )
    if supply == "lanes":
        lanes(L)
    L["title"] = (
        "Line I (task 303): line H with no hold-downs, each rail gripped by its rail arm "
        "while its strap is bolted"
        + (", from a two-lane rail magazine" if supply == "lanes" else "")
    )
    L["summary"] = (
        "Line H (task 293) with the rail station's two hold-downs removed (the owner, 2026-12-07): "
        "each rail arm sets its rail and keeps gripping it at its place while the nut arm under the "
        "tube bolts its strap, then lets go and clears before the index (line.rails_held); no "
        "hold-down seconds in any step."
        + (
            " The rail magazine has two lanes, one behind each rail arm on its far side from the "
            "other, so both take at once and each turns away from the other."
            if supply == "lanes"
            else ""
        )
        + " Made by docs/rover-cell-line-i/make_line_i.py."
    )
    text = json.dumps(L)
    assert "hold_down" not in text, "a hold_down left in the layout"
    return L


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="rover_cell_line_i")
    ap.add_argument("--clip-s", type=float, default=3.0)
    ap.add_argument("--supply", choices=("one", "lanes"), default="lanes")
    ap.add_argument(
        "--no-swing-first",
        action="store_true",
        help="rail_arm_0's sets do not wait for module_arm_b's swing (screens)",
    )
    ap.add_argument("--dir", default=os.path.join("rover_cell", "layouts"))
    a = ap.parse_args(argv[1:])
    with open(os.path.join("rover_cell", "layouts", "rover_cell_v16_legs.json")) as f:
        src = json.load(f)
    L = make(9, a.name, src, a.clip_s, a.supply, not a.no_swing_first)
    path = os.path.join(a.dir, a.name + ".json")
    with open(path, "w") as f:
        json.dump(L, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
