#!/usr/bin/env python3
"""Writes run 272's candidates of a fourth KR 20 R1810-2 pin arm, pin_arm_d, on v44
(rover_cell_v15_legs) and their 8-module twins (rover_cell_v15_legs_m8's order).

A candidate is v44 with one geometry (G) and one hole split (S), named rover_cell_v15_d<G>_<S>.
pin_arm_d is appended last in `arms` (IK seeds follow the order of `arms`: 125), a copy of
pin_arm_c (model, tool, joint limits, one posture a module, TOPP flags) placed by G:
  cb  on pin_arm_c's beam (platform b, x 1.507): a second carriage (`shares_beam_with`), its
      guide a thin box on the beam's inner side (216's sb form), track -1.6..2.6 (pin_arm_c's
      cut to -2.75..1.6); it waits mid-track ("cb@1.0": the wait's track position, default
      1.0) in pin_arm_c's wait pose; its magazine on a second nest of pin_lane_b at y +2.3.
  bb  on bolt_arm's beam (platform b, x 1.0755, base z 0.85): a second carriage, as cb.
  ab  on platform a behind the pin arms, between module_arm_a's beam (to x -1.92) and theirs
      (from -1.4455): its own beam 0.20 m wide at x -1.68 the deck's length; magazine on
      pin_lane at y +2.3 shared with pin_arm_b's nest (a probe: reach first).
Splits: "all" gives pin_arm_d locate, pin and swage of every hole (a reach probe, never
planned); "h13" gives it every h1 and h3 (lp and swage) that its probe reached, the rows
taken from whichever arm had them; "lpN,M" gives it lp and swage at the holes listed.
Files go to OUT_DIR, never rover_cell/layouts/. Standard library only:
    python3 -I docs/rover-cell-fourth-pin-arm/make_fourth.py OUT_DIR cb:all bb:all ...
"""

import copy
import json
import os
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "rover_cell", "bay_count"))
sys.path.insert(0, os.path.join(ROOT, "docs", "rover-cell-pin-geometry"))
import make_m8  # noqa: E402
import make_geometry as mg  # noqa: E402  (216's: apply, holes_of)

C, D = "pin_arm_c", "pin_arm_d"
BASE = "rover_cell_v15_legs"
H13 = ",".join(str(4 * m + h) for m in range(9) for h in (1, 3))
SPLITS = {
    "all": "lps:0-35",
    "h13": "lps:" + H13,
    # cb's probe: every h1, h3 but 0/1 and 3/1 (slot 0, behind pin_arm_c waiting at -2.75)
    "h13r": "lps:" + ",".join(x for x in H13.split(",") if x not in ("1", "13")),
}


def arm(lay, name):
    return next(a for a in lay["arms"] if a["name"] == name)


def second_nest(lay, lane_name, x, y, stock_name, for_arm):
    lane = next(i for i in lay["items"] if i["name"] == lane_name)
    names = {b["name"] for b in lane["boxes"]}
    if not any(abs(b["pos"][1] - y) < 0.01 for b in lane["boxes"] if b["name"].startswith("nest")):
        lane["boxes"].append(
            {"name": "nest_%d" % len(names), "size": [0.1, 0.14, 0.05], "pos": [x, y, 0.495]}
        )
    st = copy.deepcopy(next(s for s in lay["stocks"] if s["name"] == "pins_2"))
    st["name"], st["rack"] = stock_name, lane["rack"]
    st["pick_pos"] = [x, y, 0.57]
    st["how"] = "Magazines of 36 pins and collars on %s, in a nest beside %s (run 272)." % (
        lane_name,
        for_arm,
    )
    lay["stocks"].append(st)


def geometry(lay, g):
    g, _, at = g.partition("@")  # "ab@-1.60": the base's x
    c = arm(lay, C)
    d = copy.deepcopy(c)
    d["name"] = D
    d["does"] = "Run 272: a fourth KR 20 pin arm (%s)." % g
    t = d["track"]
    if g == "cb":
        x = c["base_pos"][0]
        d["base_pos"] = [x, 0.0, 0.65]
        c["track"]["hi"] = 1.6
        t["lo"], t["hi"] = -1.6, 2.6
        y0 = t["lo"] - 0.25
        t["beam"] = {
            "name": "guide",
            "size": [0.055, 2.85 - y0, 0.23],
            "pos": [x - 0.125 - 0.0275, (y0 + 2.85) / 2, 0.485],
        }
        t["shares_beam_with"] = C
        t["source"] = "Run 272: a second carriage on pin_arm_c's beam (shares_beam_with)."
        # pin_arm_c's wait pose. At the +Y end (2.4-2.6) every joint-1 turn screened put a link
        # within 0.05 m of bolt_arm waiting at 2.5 or of pin_feeder_b; mid-track it clears both.
        d["wait_joints_deg"] = [0.0, -15.0, -130.0, -180.0, 100.0, 81.6]
        d["wait_track"], d["stow_track"] = float(at or 1.0), 2.0
        d["stops"] = {"pins_take": [2.0]}
        second_nest(lay, "pin_lane_b", 1.767, 2.3, "pins_3", D)
        next(p for p in lay["ports"] if p["name"] == "pin_magazines_b")["per_bay"] = 2.0
    elif g == "bb":
        b = arm(lay, "bolt_arm")
        x = b["base_pos"][0]
        d["base_pos"] = [x, 0.0, 0.85]
        b["track"]["hi"] = 1.0
        b["wait_track"], b["stow_track"] = -2.6, -2.0
        t["lo"], t["hi"] = -1.0, 2.45
        t["mass_kg"] = 70.0
        y0 = t["lo"] - 0.25
        t["beam"] = {
            "name": "guide",
            "size": [0.055, 2.7 - y0, 0.43],
            "pos": [x + 0.125 + 0.0275, (y0 + 2.7) / 2, 0.585],
        }
        t["shares_beam_with"] = "bolt_arm"
        t["source"] = "Run 272: a second carriage on bolt_arm's beam (shares_beam_with)."
        d["wait_joints_deg"] = [0.0, -15.0, -130.0, -180.0, 100.0, 81.6]
        d["stow_joints_deg"] = [90, -170, 160, 0, 60, 0]  # link 1 turned off the lane
        d["wait_track"], d["stow_track"] = float(at or 1.0), 2.0
        d["stops"] = {"pins_take": [2.0]}
        second_nest(lay, "pin_lane_b", 1.767, 2.3, "pins_3", D)
        next(p for p in lay["ports"] if p["name"] == "pin_magazines_b")["per_bay"] = 2.0
    elif g == "ab":
        x = float(at or -1.68)
        d["rack"] = "a"
        d["base_pos"] = [x, 0.0, 0.65]
        d["base_rpy_deg"] = [0, 0, 90]
        t["lo"], t["hi"] = -2.6, 2.6
        t["beam"] = {"name": "beam", "size": [0.2, 5.7, 0.23], "pos": [x, 0.0, 0.485]}
        t["source"] = "Run 272: its own beam behind pin_arm_a's and pin_arm_b's."
        d["wait_joints_deg"] = [0.0, 20.0, -110.0, 180.0, 100.0, -81.6]
        d["wait_track"], d["stow_track"] = 0.0, 0.0
        d["stops"] = {"pins_take": [2.0]}
        st = copy.deepcopy(next(s for s in lay["stocks"] if s["name"] == "pins_1"))
        st["name"] = "pins_3"
        lay["stocks"].append(st)
    else:
        raise KeyError(g)
    lay["arms"].append(d)
    pt = copy.deepcopy(next(w for w in lay["work"] if w["kind"] == "pins_take" and w["arm"] == C))
    pt["arm"], pt["points"] = D, "3"
    lay["work"].append(pt)
    return ["pin_arm_a", "pin_arm_b", C, D]


def make(name):
    g, s = name.split(":")
    base = json.load(open(os.path.join(ROOT, "rover_cell", "layouts", BASE + ".json")))
    base_m8 = json.load(open(os.path.join(ROOT, "rover_cell", "layouts", BASE + "_m8.json")))
    lay = copy.deepcopy(base)
    arms = geometry(lay, g)
    spec = SPLITS.get(s) or "lps:" + s.replace("lp", "", 1)
    mg.apply(lay, [spec + ">" + D], arms)
    tag = "d%s_%s" % (g.replace("@-", "m").replace("@", "p").replace(".", ""), s.replace(",", "_"))
    lay["name"] = "rover_cell_v15_" + tag
    lay["title"] = "v44 with a fourth pin arm, geometry %s, split %s (run 272)" % (g, s)
    lay["summary"] = "Run 272 candidate; not chosen, not registered."
    src = copy.deepcopy(lay)
    src["work"] = [
        w
        for w in src["work"]
        if w["kind"] not in mg.KINDS.values() or min(make_m8.parse_points(w["points"])) < 32
    ]
    twin = make_m8.make_m8(src)
    twin["order"] = copy.deepcopy(base_m8["order"])
    return lay, twin


def main(argv):
    out = argv[1]
    os.makedirs(out, exist_ok=True)
    for name in argv[2:]:
        lay, twin = make(name)
        for l in (lay, twin):
            with open(os.path.join(out, l["name"] + ".json"), "w") as f:
                json.dump(l, f, indent=2)
                f.write("\n")
            print(l["name"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
