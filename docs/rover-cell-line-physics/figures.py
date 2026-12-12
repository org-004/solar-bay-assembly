#!/usr/bin/env python3
"""Line F in physics (run 291): each arm type's figures from a physics record, beside the
inverse dynamics of the same steps. Standard library only.

  bazel run //layout:torque_steps -- rover_cell_line_f --bay 0 --smooth-legs > /tmp/id.jsonl
  python3 -I docs/rover-cell-line-physics/figures.py rover_cell/physics/rover_cell_line_f.json \
      /tmp/id.jsonl

Per arm type (model): the worst motor ratio in physics (1.0 = the servo clipped) and the
inverse dynamics' (the gate's figure) on the steps run, the largest excess physics - ID on a
step not clipped, the steps clipped; the worst joint tracking and Cartesian errors; the least
clearance (against 0.050 m, 0.015 m in a working zone with its relief, C16); the steps that do
not count. Then the share.
"""

import json
import sys

MODEL = {"module_arm": "KR 210", "rail_arm": "KR 20", "nut_arm": "KR 10"}
LIMIT = {"KR 210": 0.88, "KR 20": 0.90, "KR 10": 0.93}


def kind(arm):
    return next(v for k, v in MODEL.items() if arm.startswith(k))


def main(argv):
    rec = json.load(open(argv[1]))
    ident = {}
    if len(argv) > 2:
        for line in open(argv[2]):
            d = json.loads(line)
            ident[(d["arm"], d["step"])] = d["ratio"]
    steps = [s for t in rec["takes"] for s in t["steps"]]
    steps += [r["step"] for r in rec["rails"]] + rec["arm_steps"]
    rows = {}
    for s in steps:
        k = kind(s["arm"])
        r = rows.setdefault(
            k,
            {
                "n": 0,
                "phys": (0, ""),
                "id": (0, ""),
                "excess": (-9, ""),
                "clipped": [],
                "joint": (0, ""),
                "frame": (0, ""),
                "clear": (9, ""),
                "fail": [],
            },
        )
        r["n"] += 1
        tag = "%s step %d (%s)" % (s["arm"], s["number"], s["what"])
        tr = s["torque_ratio"][:6]
        j = max(range(6), key=lambda i: tr[i])
        if tr[j] > r["phys"][0]:
            r["phys"] = (tr[j], "%s j%d" % (tag, j + 1))
        if tr[j] >= 0.9999:
            r["clipped"].append(s["number"])
        idr = ident.get((s["arm"], s["number"]))
        if idr:
            ji = max(range(6), key=lambda i: idr[i])
            if idr[ji] > r["id"][0]:
                r["id"] = (idr[ji], "%s j%d" % (tag, ji + 1))
            for i in range(6):
                if tr[i] < 0.9999 and tr[i] - idr[i] > r["excess"][0]:
                    r["excess"] = (
                        tr[i] - idr[i],
                        "%s j%d %.4f - %.4f" % (tag, i + 1, tr[i], idr[i]),
                    )
        if s["max_joint_error_mrad"] > r["joint"][0]:
            r["joint"] = (s["max_joint_error_mrad"], tag)
        if s["max_frame_error_mm"] > r["frame"][0]:
            r["frame"] = (s["max_frame_error_mm"], tag)
        if s["least_clearance_m"] < r["clear"][0]:
            r["clear"] = (s["least_clearance_m"], "%s: %s" % (tag, s["least_clearance_pair"]))
        if not s["counted"]:
            r["fail"].append(s["number"])
    for k in ("KR 210", "KR 20", "KR 10"):
        r = rows.get(k)
        if not r:
            continue
        print("%s (gate limit %.2f): %d steps run" % (k, LIMIT[k], r["n"]))
        print("  physics motor ratio, worst  %.4f  %s" % r["phys"])
        if ident:
            print("  inverse dynamics, worst     %.4f  %s" % r["id"])
            print("  excess physics - ID, unclipped, largest %+.4f  %s" % r["excess"])
        print("  steps clipped (ratio 1.0): %d %s" % (len(r["clipped"]), r["clipped"]))
        print("  joint tracking error, worst %.4f mrad  %s" % r["joint"])
        print("  Cartesian error, worst      %.4f mm    %s" % r["frame"])
        print("  least clearance             %.6f m  %s" % r["clear"])
        print("  steps that do not count: %d %s" % (len(r["fail"]), r["fail"]))
    print("counted %.3f s" % rec["counted_s"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
