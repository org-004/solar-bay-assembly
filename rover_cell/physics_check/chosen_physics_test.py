#!/usr/bin/env python3
"""Task 385 R5: the chosen rover-cell version has a physics record for its current plan, of each
bay type, and the record shows no clip.

For the newest version of rover_cell/versions.json with status "chosen" and its 8-module type
("m8"), each layout's record rover_cell/physics/<name>.json (run_physics -- <name> --bay 0
--write) must
  1. exist, and name the layout and plan files as they stand (layout_sha256, plan_sha256): a
     re-planned version without a new physics run fails here;
  2. hold the arms' steps (arm_steps, records since task 204), each with its torque_ratio;
  3. show no clip: every torque_ratio of every step (arm steps, module takes, rail sets) below
     1.0, the servo's limit (library physics.md: "A module step at ratio 1.0 fails");
  4. (task 438) set every module within SET_DOWN_ALONG_BOUND_MM of its place along the tube, as
     planned (physics/set_down_test.cc runs one take of each arm again against the same bound).
It also checks that 1, 3 and 4 catch a changed plan, a clip and a module off, on copies of the
record.
Physics is not run here (about 3 min a bay type). Exit 0 when all hold.
"""

import copy
import hashlib
import json
import os
import sys

VERSIONS = os.environ.get("VERSIONS_JSON", "rover_cell/versions.json")
PHYSICS = os.environ.get("PHYSICS_DIR", "rover_cell/physics")
CLIP = 1.0
# The as-planned set-down along the tube, mm (task 438; physics/set_down_test.cc's
# kSetDownAlongBoundMm is the same). Before task 438 it was 0.56-0.75 mm on line P.
SET_DOWN_ALONG_BOUND_MM = 0.15


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def ratios(node, where=""):
    """Every (where, joint, ratio) of a torque_ratio list anywhere in the record."""
    if isinstance(node, dict):
        if isinstance(node.get("torque_ratio"), list):
            label = "%s step %s (%s, %s)" % (
                where,
                node.get("number"),
                node.get("arm", ""),
                node.get("what", ""),
            )
            for j, r in enumerate(node["torque_ratio"]):
                yield label, ("j%d" % (j + 1)) if j < 6 else "track", r
        for k, v in node.items():
            if k != "torque_ratio":
                yield from ratios(v, k)
    elif isinstance(node, list):
        for v in node:
            yield from ratios(v, where)


def faults(record, layout_path, plan_path):
    out = []
    if record.get("layout_sha256") != sha256(layout_path):
        out.append("its layout_sha256 is not %s's" % layout_path)
    if record.get("plan_sha256") != sha256(plan_path):
        out.append("its plan_sha256 is not %s's: re-run physics on the current plan" % plan_path)
    if not record.get("arm_steps"):
        out.append("it holds no arm_steps (run_physics --bay 0)")
    for label, joint, r in ratios(record):
        if r >= CLIP:
            out.append("a clip: %s %s at %.4f" % (label, joint, r))
    if not record.get("takes"):
        out.append("it holds no module takes")
    for t in record.get("takes", []):
        along = t["set_down"]["along_mm"]
        if abs(along) > SET_DOWN_ALONG_BOUND_MM:
            out.append(
                "module %s set %.4f mm along the tube, over the bound %.2f mm"
                % (t["module"], along, SET_DOWN_ALONG_BOUND_MM)
            )
    return out


def worst_along(record):
    """The largest set-down along the tube of the record's takes, mm."""
    return max(abs(t["set_down"]["along_mm"]) for t in record["takes"])


def main():
    with open(VERSIONS) as f:
        versions = json.load(f)["versions"]
    chosen = [
        v for v in versions if v.get("status") == "chosen" and v.get("direction") == "rover-cell"
    ]
    if not chosen:
        print("no chosen rover-cell version")
        return 1
    v = chosen[-1]
    pairs = [(v["layout"]["path"], v["plan"]["path"])]
    if "m8" in v:
        pairs.append((v["m8"]["layout"]["path"], v["m8"]["plan"]["path"]))
    else:
        print("%s: no 8-module type (m8)" % v["id"])
        return 1
    failed = False
    for layout_path, plan_path in pairs:
        name = os.path.splitext(os.path.basename(layout_path))[0]
        path = os.path.join(PHYSICS, name + ".json")
        if not os.path.exists(path):
            print("%s (%s): no physics record %s" % (v["id"], name, path))
            failed = True
            continue
        with open(path) as f:
            record = json.load(f)
        found = faults(record, layout_path, plan_path)
        for x in found:
            print("%s (%s): %s: %s" % (v["id"], name, path, x))
        failed = failed or bool(found)
        if not found:
            worst = max(ratios(record), key=lambda t: t[2])
            print(
                "%s (%s): record of the current plan, no clip; worst %.4f %s %s; "
                "set-down along the tube at most %.4f mm"
                % (v["id"], name, worst[2], worst[0], worst[1], worst_along(record))
            )
        # The check itself: a changed plan and a clip are each caught.
        other = copy.deepcopy(record)
        other["plan_sha256"] = "0" * 64
        if not any("plan_sha256" in x for x in faults(other, layout_path, plan_path)):
            print("the check misses a changed plan")
            failed = True
        clipped = copy.deepcopy(record)
        if clipped.get("arm_steps"):
            clipped["arm_steps"][0]["torque_ratio"][2] = 1.0
            if not any("a clip" in x for x in faults(clipped, layout_path, plan_path)):
                print("the check misses a clip")
                failed = True
        off = copy.deepcopy(record)
        if off.get("takes"):
            off["takes"][-1]["set_down"]["along_mm"] = -(SET_DOWN_ALONG_BOUND_MM + 0.0001)
            if not any("along the tube" in x for x in faults(off, layout_path, plan_path)):
                print("the check misses a module off along the tube")
                failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
