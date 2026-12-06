#!/usr/bin/env python3
"""Task 227: v40 re-timed on the new motors (v40c) and the levers of runs 216, 218 and 221 on it.

    python3 -I docs/rover-cell-v41/make_candidates.py OUT_DIR KR210 KR20 KR10 SPEC [SPEC ...]

KR210, KR20, KR10: each model's move_torque_limit (one hundredth under its gate limit). SPEC is
"base" (v40c) or levers joined by "+":
  ms    run 221's winner r47+o6+rkm+pside (docs/rover-cell-module-side/make_module_side.py),
        applied to v40's layouts (rover_cell_v12, _m8) instead of v39's: stocks, stops, step
        lists and stage membership; timing is v40c's.
  ms47  221's r47+o6 alone (rails 4 and 7 a stage early, stage 3 sets 6, 7, 8).
  c     run 216's third KR 20 pin arm pin_arm_c on platform b's deck
        (docs/rover-cell-pin-geometry/winner.json, t17: its hole rows at 9 and at 8).
  pt16  path_tries 16 (run 218, docs/rover-cell-v39-time/make_pt16.py).
Writes OUT_DIR/rover_cell_v12c[_<levers>].json and its _m8 twin (make_m8.py, or 221's twin rule
under ms). Files go to OUT_DIR; registering one is a copy under rover_cell/layouts/ by name.
"""
import copy
import json
import os
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "docs", "rover-cell-module-side"))
sys.path.insert(0, os.path.join(ROOT, "rover_cell", "bay_count"))
import make_m8  # noqa: E402
import make_module_side as ms  # noqa: E402

BASE = "rover_cell_v12"
WINNER = os.path.join(ROOT, "docs", "rover-cell-pin-geometry", "winner.json")
HOLE_KINDS = ("locate", "pin", "swage", "pins_take")


def load(name):
    with open(os.path.join(ROOT, "rover_cell", "layouts", name + ".json")) as f:
        return json.load(f)


def note(lay, text):
    lay["summary"] = text + " " + lay["summary"]


def third_pin_arm(lay, at8):
    w = json.load(open(WINNER))
    lay["arms"] += copy.deepcopy(w["arms_append"])  # last: IK seeds follow the order of arms
    lay["stocks"] += copy.deepcopy(w["stocks_append"])
    lay["items"] += copy.deepcopy(w["items_append"])
    lay["ports"] += copy.deepcopy(w["ports_append"])
    rows = copy.deepcopy(w["hole_rows_at_8" if at8 else "hole_rows_at_9"])
    out, done = [], False
    for r in lay["work"]:
        if r["kind"] in HOLE_KINDS:
            if not done:
                out += rows
                done = True
        else:
            out.append(r)
    lay["work"] = out
    note(lay, "Run 216's third KR 20 pin arm pin_arm_c on platform b's deck (winner.json, t17).")


def make(spec, limits):
    levers = [] if spec == "base" else spec.split("+")
    base9, base8 = load(BASE), load(BASE + "_m8")
    if "ms" in levers or "ms47" in levers:
        ms.BASE = BASE
        lay, twin = ms.make(base9, base8, "r47+o6+rkm+pside" if "ms" in levers else "r47+o6")
    else:
        lay, twin = copy.deepcopy(base9), copy.deepcopy(base8)
    for d, at8 in ((lay, False), (twin, True)):
        if "c" in levers:
            third_pin_arm(d, at8)
        if "pt16" in levers:
            d["path_tries"] = 16
            note(d, "Run 218: path_tries 16.")
        for a in d["arms"]:
            a["move_torque_limit"] = limits[a["model"]]
        note(d, "Task 227: v40 on the motors from KUKA's data (models/*.xml), each arm's moves "
                "timed one hundredth under its model's re-measured gate limit (KR 210 %.2f, "
                "KR 20 %.2f, KR 10 %.2f)." % (limits["kr210_r2700_2"], limits["kr20_r1810_2"],
                                               limits["kr10_r1100_2"]))
        tag = "rover_cell_v12c" + ("_" + "_".join(levers) if levers else "")
        d["name"] = tag + ("_m8" if at8 else "")
        d["title"] = "%s: v40 re-timed on the new motors%s (task 227)" % (
            d["name"], (" + " + " + ".join(levers)) if levers else "")
    return lay, twin


def main(argv):
    if len(argv) < 6:
        sys.stderr.write(__doc__)
        return 2
    out = argv[1]
    limits = {"kr210_r2700_2": float(argv[2]), "kr20_r1810_2": float(argv[3]),
              "kr10_r1100_2": float(argv[4])}
    os.makedirs(out, exist_ok=True)
    for spec in argv[5:]:
        for d in make(spec, limits):
            with open(os.path.join(out, d["name"] + ".json"), "w") as f:
                json.dump(d, f, indent=2)
                f.write("\n")
            print(d["name"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
