#!/usr/bin/env python3
"""Task 234 (R4's re-plan): v41's two layouts with one lever each, into a scratch directory.

    python3 -I docs/rover-cell-v41-time/make_replan.py <out dir> fs [c3]

  fs   module_arm_a without move_torque_limit: every move and leg at the KR 210's datasheet
       speed (layout/layout_parts.h: absent means no torque timing). A stand-in for a faster
       module setter (a stronger or lighter arm, a gantry); it fails the torque gate, so it is a
       size, not a candidate.
  c3   stage 3's hole split as pin_floor.py's best "as set" at 9 (pin_floor_v13.md): hole 26
       (6/2) located and pinned by pin_arm_b, not pin_arm_a; pin_arm_c's swages 25 and 27 (6/1,
       6/3) to pin_arm_a, so pin_arm_c swages 31, 33, 35 (7/3, 8/1, 8/3) in stage 3. The twin at
       8 the same, less the holes it has not (pin_arm_c keeps 31).
Writes <out>/rover_cell_v13_<lever>.json and rover_cell_v13_m8_<lever>.json (name fields to
match) and copies the committed layouts beside them.
"""
import json
import shutil
import sys

C3_SWAGES = {25: "pin_arm_a", 27: "pin_arm_a"}  # from pin_arm_c
C3_LP = {26: "pin_arm_b"}  # locate and pin, from pin_arm_a


def points(text):
    out = []
    for part in text.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b or a) + 1))
    return out


def text_of(pts):
    pts = sorted(set(pts))
    runs, i = [], 0
    while i < len(pts):
        j = i
        while j + 1 < len(pts) and pts[j + 1] == pts[j] + 1:
            j += 1
        runs.append(str(pts[i]) if i == j else "%d-%d" % (pts[i], pts[j]))
        i = j + 1
    return ",".join(runs)


def lever(lay, which):
    if which == "fs":
        for a in lay["arms"]:
            if a["name"] == "module_arm_a":
                del a["move_torque_limit"]
    elif which == "c3":
        for kinds, moves in ((("swage",), C3_SWAGES), (("locate", "pin"), C3_LP)):
            for kind in kinds:
                rows = {w["arm"]: w for w in lay["work"] if w["kind"] == kind}
                for p, to in moves.items():
                    frm = [a for a, w in rows.items() if p in points(w["points"])]
                    if len(frm) != 1:
                        raise SystemExit("%s point %d: arms %s" % (kind, p, frm))
                    rows[frm[0]]["points"] = text_of(x for x in points(rows[frm[0]]["points"])
                                                     if x != p)
                    rows[to]["points"] = text_of(points(rows[to]["points"]) + [p])
    else:
        raise SystemExit("unknown lever " + which)
    lay["summary"] = lay.get("summary", "") + " Task 234 scratch: lever %s." % which


def main(argv):
    if len(argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    out = argv[1]
    for base in ("rover_cell_v13", "rover_cell_v13_m8"):
        shutil.copy("rover_cell/layouts/%s.json" % base, out)
        for which in argv[2:]:
            lay = json.load(open("rover_cell/layouts/%s.json" % base))
            lever(lay, which)
            lay["name"] = "%s_%s" % (base, which)
            json.dump(lay, open("%s/%s_%s.json" % (out, base, which), "w"), indent=2)
            print("%s/%s_%s.json" % (out, base, which))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
