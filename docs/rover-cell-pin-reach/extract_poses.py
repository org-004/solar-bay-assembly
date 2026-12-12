#!/usr/bin/env python3
"""Task 247: reach_poses.json from the three probe reports (`check_layout <probe> --report-out`).

    python3 -I docs/rover-cell-pin-reach/extract_poses.py /tmp/rep_a.json /tmp/rep_b.json \
        /tmp/rep_c.json > docs/rover-cell-pin-reach/reach_poses.json

For each probe's arm and each hole of the bay (module m, hole h at its stage): the checker's
approach and retreat poses of its locate and of its swage, and whether the hole counts. A hole
counts when its work, approach and retreat poses were reached and every nominal row that names
it (reach, clearance, approach of `locate m/h`, `pin m/h`, `swage m/h`) passes. The rover's and
the lane gap's tolerance rows are summary rows that name only their least item; they are listed
per probe under "tolerance_rows". Poses are kept per slot (234's pose map: a module's slot is its
pitch from the stage's tube offset) from the lowest module at that slot whose hole counts.
"""

import json
import math
import re
import sys

OFFS = {"1": 0, "2": 3, "3": 5}  # the stages' tube offsets, in module pitches (1.144 m)


def main(paths):
    out = {"arms": {}, "holes": {}, "tolerance_rows": {}}
    for path in paths:
        rep = json.load(open(path))
        r = rep["report"]
        arm = re.search(r"_reach_([abc])$", rep["layout"]).group(1)
        arm = "pin_arm_" + arm
        stage_of = {}
        for s in r["steps"]:
            mm = (
                re.match(r"(locate|swage) (\d+)/(\d+)$", s["what"]) if s.get("arm") == arm else None
            )
            if mm:
                stage_of[(int(mm.group(2)), int(mm.group(3)))] = s["stage"]
        bad = {}
        for row in r["rows"]:
            mm = re.search(r"(locate|pin|swage) (\d+)/(\d+)", row["item"])
            if mm and row["check"] in ("reach", "clearance", "approach") and not row["pass"]:
                bad.setdefault((int(mm.group(2)), int(mm.group(3))), []).append(
                    "%s %s %.4f" % (row["check"], row["item"], row["figure"])
                )
        out["tolerance_rows"][arm] = [
            "%s %s: %.4f %s (limit %.4f) %s; %s"
            % (
                row["check"],
                row["item"],
                row["figure"],
                row["unit"],
                row["limit"],
                "pass" if row["pass"] else "fail",
                row["detail"].split(";")[0],
            )
            for row in r["rows"]
            if row["check"] in ("rover", "gap")
        ]
        poses = {}
        for p in r["points"]:
            mm = re.match(r"(locate|swage) (\d+)/(\d+)$", p["item"])
            if p["arm"] != arm or not mm:
                continue
            m, h = int(mm.group(2)), int(mm.group(3))
            kind = "lp" if mm.group(1) == "locate" else "swage"
            slot = m - OFFS[stage_of[(m, h)]]
            ok = (
                p["work_reached"]
                and p["approach_reached"]
                and p["retreat_reached"]
                and (m, h) not in bad
            )
            out["holes"].setdefault(arm, {})["%d/%d" % (m, h)] = (
                "counts" if ok else "fails: " + "; ".join(bad.get((m, h), ["not reached"]))
            )
            key = "%d/%d/%s" % (slot, h, kind)
            if ok and key not in poses:
                poses[key] = {
                    "module": m,
                    "track": p["track"],
                    "qa": [math.radians(x) for x in p["approach_deg"]],
                    "qr": [math.radians(x) for x in p["retreat_deg"]],
                }
        out["arms"][arm] = dict(sorted(poses.items()))
    json.dump(out, sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main(sys.argv[1:])
