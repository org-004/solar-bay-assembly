#!/usr/bin/env python3
"""Writes line M (task 368) as a layout: rover_cell/layouts/<name>.json, a bay of 9. Its twin of
8 is made by rover_cell/bay_count/make_m8.py.

M is line L (docs/rover-cell-line-l/make_line_l.py, task 331, v53) with its rivet station made
lighter by three studies:
  * the four rivet arms are KUKA KR 10 R1100-2 (run 332, branch 7770a96: K's KR 10 placement,
    1.08 m out, base 0.90 m, yaw 0/180, docs/rover-cell-line-k/make_line_k.py --model kr10), the
    load row judged on the data sheet's payload diagram (ArmModel::payload_curves);
  * each carries a twin battery head, two Huck BV4500-118 (run 350, branch 007a90e, option
    BAT2): the tack set by one tool, the finish by the other after an A6 half turn, both noses
    loaded with loose rivets from a bowl presenter beside the arm while it waits; no supply
    unit, hose package or compressed air;
  * a SCHUNK AGE-F-XY-063-1 XY float (run 349, branch 12199c9: +-4 mm, 0.78 kg) is built into the
    head's own mount between the flange and the two tools, not stacked on it.

  python3 -I docs/rover-cell-line-m/make_line_m.py [--name NAME] [--screen "PY"]   (from the root)
"""

import argparse
import copy
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "make_line_l", os.path.join(HERE, "..", "rover-cell-line-l", "make_line_l.py")
)
LL = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(LL)
K = LL.K
J = K.J
F = J.F

ARM_MODEL = "kr10"
# The head (ours, from the makers' tool masses): two BV4500-118 with 5 Ah battery 2 x 2.5 kg
# (published, Boellhoff/Huck), two noses 99-3305 2 x 0.5 (ours), the twin mount 1.5 (ours, 350),
# the AGE-F-XY-063-1 float 0.78 (published, SCHUNK) built into that mount: 8.28 kg.
HEAD_KG = 2 * 2.5 + 2 * 0.5 + 1.5 + 0.78
# Its envelope: the mount with the float (120 mm square, 50 mm: the float's 47 mm inside it),
# the two tools side by side either side of the flange's axis (160 x 100 mm, to 0.20 m, under
# the rail hat's 80 mm as K's head), the working nose on the axis (16 mm square, to 0.30 m).
TWIN_HEAD = {
    "name": "rivet_tool",
    "does": (
        "A twin battery blind-rivet head: two Huck BV4500-118 tools either side of the "
        "flange's axis on one mount with a SCHUNK AGE-F-XY-063-1 XY float (+-4 mm) built "
        "into it; one tool sets the tack, the other the finish after an A6 half turn; "
        "each nose is loaded with a loose rivet at the arm's presenter while it waits, "
        "rises up the hole's axis into the rail's hat and pulls the rivet from below. The "
        "working nose is drawn on the flange's axis."
    ),
    "mass_kg": round(HEAD_KG, 2),
    "length": 0.30,
    "boxes": [
        {"name": "mount_float", "size": [0.12, 0.12, 0.05], "pos": [0, 0, 0.025]},
        {"name": "tools", "size": [0.10, 0.16, 0.15], "pos": [0, 0, 0.125]},
        {"name": "nose", "size": [0.016, 0.016, 0.10], "pos": [0, 0, 0.25]},
    ],
    "waits_at": [0, 0, 0],
    "wait_size": [0, 0, 0],
    "basis": "ours",
    "source": (
        "Task 368 from run 350's BAT2 (two Huck BV4500-118 with 5 Ah battery, 2.5 kg each, "
        "published, media.boellhoff.com huck-battery-tool-en.pdf; noses 99-3305 0.5 kg "
        "each and the twin mount 1.5 kg ours) and run 349's float (SCHUNK AGE-F-XY-063-1, "
        "0.78 kg, 47 mm, published, schunk.com 324940) folded into the mount: 8.28 kg. "
        "Envelope ours."
    ),
}

# One bowl presenter an arm (run 350: RNA SRC-B 200-2 drive, 330 mm bowl, linear feeder,
# controller, nest and bracket, 30.6 kg), beside the arm's pedestal along the platform, away
# from the other place: the arm loads both noses there in its wait. (x out from the lane's
# centre, y offset from the arm's base away from the other place, height of its top.)
PRESENTER = (1.25, 0.42, 0.87)
PRESENTER_KG = 30.6
PRESENTER_HALF = (0.15, 0.15)
RIVET_MOVE_EARLY = True


def presenters(L):
    items = [it for it in L["items"] if not it["name"].startswith("rivet_feed_")]
    for a in L["arms"]:
        if not a["name"].startswith("rivet_arm_"):
            continue
        x0, y0, _ = a["base_pos"]
        s = 1 if x0 > 0 else -1
        place = int(a["name"][len("rivet_arm_")])
        dy = PRESENTER[1] if place == 0 else -PRESENTER[1]
        x, y = s * PRESENTER[0], y0 + dy
        hx, hy = PRESENTER_HALF
        items.append(
            {
                "name": "rivet_presenter_%s" % a["name"][len("rivet_arm_") :],
                "does": (
                    "%s's bowl presenter: a vibratory bowl, linear feeder and escapement that "
                    "hold one loose rivet upright, mandrel up, in a nest; the arm pushes each "
                    "nose of its twin head over a mandrel while it waits (run 350)." % a["name"]
                ),
                "travels_inside": True,
                "mass_kg": PRESENTER_KG,
                "rack": a["rack"],
                "boxes": [F.box("bowl", (x - hx, y - hy, F.DECK), (x + hx, y + hy, PRESENTER[2]))],
                "basis": "ours",
                "source": (
                    "Run 350 (docs/rover-cell-rivet-feed/, branch 007a90e): RNA SRC-B 200-2 "
                    "11.0 kg and 330 mm bowl 2.6 kg published (rnaautomation.com), feeder, "
                    "controller, nest and bracket 17.0 kg ours; envelope ours."
                ),
            }
        )
    L["items"] = items


def make(n, name, src):
    K.MODEL = ARM_MODEL
    J.RIVET_TOOL = copy.deepcopy(TWIN_HEAD)
    L = LL.make(n, name, src)
    maker = K.MODELS[ARM_MODEL]["maker"]
    for a in L["arms"]:
        if a["name"].startswith("rivet_arm_"):
            a["does"] = a["does"].replace(
                "with its robot-fed rivet head",
                "with its twin battery rivet head (tack by one tool, finish by the other)",
            )
    presenters(L)
    # The tack move during the set (task 368, R3): each rivet arm moves to its approach pose while
    # the module arm brings the pair down, and rises into the hole when the set's work ends.
    L["line"]["rivet_move_early"] = RIVET_MOVE_EARLY
    for w in L["work"]:
        if w["kind"] == "rivet":
            w["note"] = (
                "Blind rivets set from below, start to start (3.0 s, K's figure kept: no "
                "maker publishes a battery tool's cycle, run 350), the tack by one tool "
                "of the twin head while the module arm holds the module, the finish by "
                "the other after it lets go (line.rivets_held); both noses loaded at the "
                "arm's presenter in its wait."
            )
    L["title"] = (
        "Line M (task 368): line L with four %s rivet arms, each with a twin battery "
        "rivet head on an XY float, no compressed air" % maker
    )
    L["summary"] = (
        "Line L (task 331, v53: one KR 210 on a 1.2 m pedestal sets both modules of a stop with a "
        "two-module gripper) with its four KR 20 rivet arms replaced by four %s (run 332), each "
        "with two Huck BV4500-118 battery tools on one mount with a SCHUNK AGE-F-XY-063-1 XY float "
        "built into it (8.28 kg; runs 350 and 349) and a bowl presenter beside it for loose rivets "
        "in place of a GAV HF supply unit; no compressor. Made by "
        "docs/rover-cell-line-m/make_line_m.py." % maker
    )
    return L


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="rover_cell_line_m")
    ap.add_argument("--dir", default=os.path.join("rover_cell", "layouts"))
    ap.add_argument(
        "--screen", default="", help="screens: Python assignments to this module's globals"
    )
    a = ap.parse_args(argv[1:])
    if a.screen:
        exec(a.screen, globals())
    with open(os.path.join("rover_cell", "layouts", "rover_cell_v16_legs.json")) as f:
        src = json.load(f)
    L = make(9, a.name, src)
    path = os.path.join(a.dir, a.name + ".json")
    with open(path, "w") as f:
        json.dump(L, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
