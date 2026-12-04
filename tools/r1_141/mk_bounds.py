#!/usr/bin/env python3
"""Writes rover_cell/bound/rover_cell_v4_m8.json and rover_cell_v4_m10.json
(run 141): rover_cell_v4's parameter file with the bay of the variant
layouts layouts/rover_cell_v4_m8.json and _m10.json (tools/r1_141/
mk_variants.py), then their stages and moves from layout_terms.py.

What changes against v4's file: the bay's rails and modules; the pins a
magazine holds, so that each pin arm still takes one magazine a bay (two
takes a bay, as v4's 18 gives); the stages (layout_terms.py, from the
variant layout; transfer_s from v4's plan, whose stage offsets the variants
keep). Every other value is v4's: the variants are not planned, so the
exchange (tube in, bay out) and the time model are v4's plan's.
  python3 -I tools/r1_141/mk_bounds.py
"""
import json
import subprocess
import sys

for n in (8, 10):
    name = "rover_cell_v4_m%d" % n
    p = json.load(open("rover_cell/bound/rover_cell_v4.json"))
    p["name"] = name
    p["about"] = (
        "%s (run 141): rover_cell_v4's file (run 130) for the variant layout layouts/%s.json, "
        "v4 with a bay of %d modules (bay_modules), its third stage rails 7-%d and modules 6-%d. "
        "The bay's counts and pins_per_magazine are the variant's, the stages and moves "
        "layout_terms.py's from the variant layout (transfer_s from v4's plan: the variant keeps "
        "v4's stage offsets); every other value is v4's, since the variant is not planned "
        "(tools/r1_141/mk_bounds.py). 'reference_cycle_s' is v4's planned figure at nine modules, "
        "not the variant's." % (name, name, n, n, n - 1))
    p["reference_cycle_s"]["basis"] = (
        "scores/rover_cell_v4.json cycle_s: v4 at nine modules (run 130); the variant is not planned")
    p["bay"]["rails"] = {"value": n + 1, "basis": "layout: bay_modules %d, so %d rails" % (n, n + 1)}
    p["bay"]["modules"] = {"value": n, "basis": "layout: bay_modules %d" % n}
    p["bay"]["pins_per_magazine"] = {
        "value": 2 * n,
        "basis": "layout: pins_take points '0' (pin_arm_a) and '1' (pin_arm_b), one magazine a pin "
                 "arm a bay; %d gives the bound's two takes a bay for %d pins, as 18 does for v4's 36"
                 % (2 * n, 4 * n)}
    path = "rover_cell/bound/%s.json" % name
    with open(path, "w") as f:
        json.dump(p, f, indent=2, ensure_ascii=False)
        f.write("\n")
    subprocess.run([sys.executable, "-I", "rover_cell/bound/layout_terms.py", path,
                    "layouts/%s.json" % name, "plans/rover_cell_v4.json", "--write"], check=True)
    p = json.load(open(path))
    t = p["staging"]["transfer_s"]
    t["basis"] = t["basis"].replace("(%s)" % name, "(plans/rover_cell_v4.json: the variant keeps v4's "
                                    "stage offsets)")
    with open(path, "w") as f:
        json.dump(p, f, indent=2, ensure_ascii=False)
        f.write("\n")
