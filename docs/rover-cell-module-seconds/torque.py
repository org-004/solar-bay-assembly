#!/usr/bin/env python3
"""The KR 210's torque on a task 402 plan: runs torque_steps --segments (inverse dynamics along
every segment of every bay, the gate's figures: layout/scorecard_torque.h) on a full plan and keeps
the module arm's segments with what each holds, so the table can hold each to its own limit
(0.86 holding one module off the flange's axis, 0.88 otherwise: layout/torque_limits.h).

  python3 -I docs/rover-cell-module-seconds/torque.py BIN LAYOUTS PLAN.json OUT.json.gz
"""
import gzip
import json
import os
import subprocess
import sys
import tempfile

OFF_AXIS = ("module", "module pair open")


def main(argv):
    bin_dir, layouts, plan_path, out = argv[1:5]
    with open(plan_path) as f:
        plan = json.load(f)
    name = plan["layout"]
    held = {}
    for a in plan["arms"]:
        if a["name"] == "module_arm":
            for s in a["segments"]:
                held[(s["step"], s["kind"], round(s["t0"], 4))] = s.get("held", "")
    with tempfile.TemporaryDirectory() as d:
        os.symlink(os.path.abspath(plan_path), os.path.join(d, name + ".json"))
        env = dict(os.environ, LAYOUT_DIR=layouts, PLAN_DIR=d)
        r = subprocess.run([os.path.join(bin_dir, "torque_steps"), name, "--segments"], env=env,
                           cwd=os.path.join(bin_dir, "plan_rf", "_main"), capture_output=True,
                           text=True, check=True)
    rows = []
    for line in r.stdout.splitlines():
        s = json.loads(line)
        if s["arm"] != "module_arm":
            continue
        h = held.get((s["step"], s["kind"], round(s["t0"], 4)))
        if h is None:
            sys.exit("no segment of the plan at step %d %s t0 %.6f" % (s["step"], s["kind"], s["t0"]))
        j = max(range(6), key=lambda i: abs(s["ratio"][i]))
        rows.append({"step": s["step"], "bay": s["bay"], "kind": s["kind"], "held": h,
                     "off_axis": h in OFF_AXIS, "ratio": round(abs(s["ratio"][j]), 6), "axis": "j%d" % (j + 1)})
    with gzip.open(out, "wt") as f:
        json.dump({"layout": name, "segments": rows}, f, separators=(",", ":"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
