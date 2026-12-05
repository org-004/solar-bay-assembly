#!/usr/bin/env python3
"""Run 187: the bound files of rover_cell_v9 (one rover), rover_cell_v9_two (two rovers) and
rover_cell_v10 (two rovers), as bound_v6.py (run 173) made v6's.

    python3 -I docs/rover-cell-r1/bound_torque.py [cycle_s_v9] [cycle_s_v9_two] [cycle_s_v10] [cycle_s_v10_m8]

1. Copies rover_cell/bound/rover_cell_v5.json (v4's stations, parts and process times, which they
   keep) to rover_cell_v9.json, rover_cell_v9_two.json and rover_cell_v10.json and runs layout_terms.py on each
   with its layout and committed plan (--write): stages, reach and moves are their own.
2. The exchange: one rover as v5's (the plan's tube_in, clamp and bay_out: the same rover, paths
   and figures); two rovers by run 163's case (b) as the layout's time model has it
   (layout/layout_rover.h, "Two rovers"): the tube in alongside the bay out, then the align.
3. reference_cycle_s from the arguments (the scorecards' cycle_s).
Then: bazel run //rover_cell/bound:cycle_bound -- rover_cell/bound/rover_cell_v10.json [--levers]
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
B = os.path.join(ROOT, "rover_cell", "bound")


def drive(d, v, a):
    """DriveSeconds of layout/layout_rover.h."""
    return d / v + v / a if d >= v * v / a else 2 * (d / a) ** 0.5


def main(argv):
    cycles = [float(x) for x in argv[1:4]] + [None, None, None]
    for k, name in enumerate(("rover_cell_v9", "rover_cell_v9_two", "rover_cell_v10")):
        layout = os.path.join(ROOT, "rover_cell", "layouts", name + ".json")
        plan = os.path.join(ROOT, "rover_cell", "plans", name + ".json")
        if not os.path.exists(plan):
            print("no committed plan for", name)
            continue
        out = os.path.join(B, name + ".json")
        shutil.copy(os.path.join(B, "rover_cell_v5.json"), out)
        subprocess.run([sys.executable, "-I", os.path.join(B, "layout_terms.py"), out, layout, plan,
                        "--write"], check=True, capture_output=True)
        p = json.load(open(out))
        p["name"] = name
        two = name.endswith("_two") or name == "rover_cell_v10"
        p["about"] = (
            "%s (run 187): rover_cell_v5's file (v4's stations, parts and process times, which it "
            "keeps) with its own stages and moves from layout_terms.py on layouts/%s.json and its "
            "committed plan plans/%s.json, the rover beneath the modules. The moves' tool speeds "
            "are the datasheet's, not the slowed ones: a faster tool gives a lower term, so the "
            "floor stays a lower bound. %s 'reference_cycle_s' is the scorecard's cycle_s."
            % (name, name, name,
               "Two rovers: the exchange of run 163's case (b) as the layout's time model has it."
               if two else "One rover: the exchange is the plan's, as v5's (the same rover and paths)."))
        if two:
            path = drive(5.75, 3.0, 2.0)
            p["exchange"] = {
                "first_in_s": {"value": round(path + 5.0, 6), "basis": "plan: bay 0's tube_in %.6f s (the second rover, its tube gripped at the feeder before, 5.75 m in at 3.0 m/s, 2.0 m/s^2) + clamp 5.000000 s (align_s)" % path},
                "between_s": {"value": round(path + 5.0, 6), "basis": "plan: the next tube_in %.6f s starts with the bay_out %.6f s (no release: the rover keeps the bay) + clamp 5.000000 s; run 163's case (b), layout/layout_rover.h 'Two rovers'" % (path, path)},
                "last_out_s": {"value": round(path, 6), "basis": "plan: bay_out %.6f s, no release in the cell" % path},
            }
        if cycles[k] is not None:
            p["reference_cycle_s"] = {"value": cycles[k], "basis": "scores/%s.json cycle_s: %.2f s a bay over three bays (run 187)" % (name, cycles[k])}
        with open(out, "w") as f:
            json.dump(p, f, indent=2)
            f.write("\n")
        print("wrote", out)
    # The 8-module type of v10 (task 197's mix): rover_cell_v8_m8's file (task 196: the bay's
    # counts and pins_per_magazine of 8 modules, v8's cell) with v10_m8's stages and moves.
    name = "rover_cell_v10_m8"
    plan = os.path.join(ROOT, "rover_cell", "plans", name + ".json")
    if os.path.exists(plan):
        out = os.path.join(B, name + ".json")
        shutil.copy(os.path.join(B, "rover_cell_v8_m8.json"), out)
        subprocess.run([sys.executable, "-I", os.path.join(B, "layout_terms.py"), out,
                        os.path.join(ROOT, "rover_cell", "layouts", name + ".json"), plan, "--write"],
                       check=True, capture_output=True)
        p = json.load(open(out))
        p["name"] = name
        p["about"] = (
            "rover_cell_v10_m8 (run 187): rover_cell_v8_m8's file (task 196: v8's cell with a bay "
            "of 8 modules, its counts and pins_per_magazine) with the stages and moves of "
            "layout_terms.py on layouts/rover_cell_v10_m8.json and its committed plan; every other "
            "value is v8's, whose cell v10 keeps. 'reference_cycle_s' is the variant's scorecard "
            "cycle_s.")
        if len(argv) > 4:
            c = float(argv[4])
            p["reference_cycle_s"] = {"value": c, "basis": "scores/%s.json cycle_s: %.2f s a bay over three bays (run 187, seed 1)" % (name, c)}
        with open(out, "w") as f:
            json.dump(p, f, indent=2)
            f.write("\n")
        print("wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
