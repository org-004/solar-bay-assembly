#!/usr/bin/env python3
"""Task 227: v40 re-timed on the new motors (v40c) and the levers of runs 216, 218 and 221 on it.

    python3 -I docs/rover-cell-v41/make_candidates.py OUT_DIR KR210 KR20 KR10 SPEC [SPEC ...]
    python3 -I docs/rover-cell-v41/make_candidates.py OUT_DIR KR210 KR20 KR10 SPEC --as NAME

KR210, KR20, KR10: each model's move_torque_limit (one hundredth under its gate limit). SPEC is
"base" (v40c) or levers joined by "+":
  ms    run 221's winner r47+o6+rkm+pside (docs/rover-cell-module-side/make_module_side.py),
        applied to v40's layouts (rover_cell_v12, _m8) instead of v39's: stocks, stops, step
        lists and stage membership; timing is v40c's.
  ms47  221's r47+o6 alone (rails 4 and 7 a stage early, stage 3 sets 6, 7, 8).
  c     run 216's third KR 20 pin arm pin_arm_c on platform b's deck
        (docs/rover-cell-pin-geometry/winner.json, t17's hole rows at 9; the twin is make_m8.py's
        of the 9-module layout; --t17 gives the twin t17's own rows at 8 instead, as the screen
        and the finalists' first plans at 8 had them, which the registry refuses).
  pt16  path_tries 16 (run 218, docs/rover-cell-v39-time/make_pt16.py).
Writes OUT_DIR/rover_cell_v12c[_<levers>].json and its _m8 twin (make_m8.py, or 221's twin rule
under ms). Files go to OUT_DIR. --as NAME names the one SPEC's pair NAME and NAME_m8 with a
version's title (task 227 registers rover_cell_v13 so); registering is a copy under
rover_cell/layouts/.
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
LEVER_TEXT = {
    "ms": "run 221's module side (rails 4 and 7 a stage early, stage 3 sets 6, 7, 8, the "
    "rail rack beyond platform b's -Y end, module_arm_a's pallet beside platform a)",
    "ms47": "rails 4 and 7 a stage early and stage 3 setting 6, 7, 8 (run 221)",
    "c": "a third KR 20 pin arm on platform b's deck (run 216)",
    "pt16": "path_tries 16 (run 218)",
}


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
    notes = {(r["kind"], r["arm"]): r.get("note", "") for r in lay["work"]}
    for r in rows:  # winner.json's rows carry no note: the version's row of that kind's note
        r.setdefault(
            "note",
            notes.get((r["kind"], r["arm"]), notes.get((r["kind"], "pin_arm_b"), ""))
            + " Run 216: points as its winner t17.",
        )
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


def make(spec, limits, as_name=None, winner_rows_at_8=False):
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
        note(
            d,
            "Task 227: v40 on the motors from KUKA's data (models/*.xml), each arm's moves "
            "timed one hundredth under its model's re-measured gate limit (KR 210 %.2f, "
            "KR 20 %.2f, KR 10 %.2f)."
            % (limits["kr210_r2700_2"], limits["kr20_r1810_2"], limits["kr10_r1100_2"]),
        )
        tag = as_name or "rover_cell_v12c" + ("_" + "_".join(levers) if levers else "")
        d["name"] = tag + ("_m8" if at8 else "")
        d["title"] = "%s: v40 re-timed on the new motors%s (task 227)" % (
            d["name"],
            (" + " + " + ".join(levers)) if levers else "",
        )
        if as_name:
            d["title"] = (
                "The rover cell, version %s%s: rover_cell_v12 (v40) on the motors from "
                "KUKA's data, each arm timed under its re-measured limit%s (task 227)"
                % (
                    as_name.split("_v")[-1],
                    ", 8 modules" if at8 else "",
                    "".join(", with " + LEVER_TEXT[x] for x in levers),
                )
            )
    if "c" in levers and not winner_rows_at_8:
        # One cell at both types (tools/evolution/bay_types.py): the twin is make_m8.py's output
        # of the 9-module layout, so pin_arm_c keeps its 9-module holes less the bay's last, not
        # run 216's t17 rows at 8 (which the registry refuses as another cell).
        twin = make_m8.make_m8(lay)  # its title is make_m8.py's, as the registry checks
    return lay, twin


def main(argv):
    if len(argv) < 6:
        sys.stderr.write(__doc__)
        return 2
    as_name = None
    t17 = "--t17" in argv
    argv = [x for x in argv if x != "--t17"]
    if "--as" in argv:
        i = argv.index("--as")
        as_name = argv[i + 1]
        argv = argv[:i] + argv[i + 2 :]
    out = argv[1]
    limits = {
        "kr210_r2700_2": float(argv[2]),
        "kr20_r1810_2": float(argv[3]),
        "kr10_r1100_2": float(argv[4]),
    }
    os.makedirs(out, exist_ok=True)
    for spec in argv[5:]:
        for d in make(spec, limits, as_name, t17):
            with open(os.path.join(out, d["name"] + ".json"), "w") as f:
                json.dump(d, f, indent=2)
                f.write("\n")
            print(d["name"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
