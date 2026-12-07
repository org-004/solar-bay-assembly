#!/usr/bin/env python3
"""Task 277: the V1 candidates. v44 (rover_cell_v15_legs) with task 272's
pin_arm_d (rover_cell_v15_legs_pin_d: its arm, pin_arm_c's track cut to 1.60,
its pins_3 stock, its nest and its pins_take row), order.pin_chain
"h0_h2_then_h3_h1" and the hole rows of a split, and the 8-module twin by
rover_cell/bay_count/make_m8.py.

  python3 -I docs/rover-cell-v1-planned/make_v1.py OUT_DIR NAME SPLIT [TITLE] [dwait=J1,..,J6] [dtrack=Y] [wait=ARM:Y[@J1,..,J6]]

SPLIT, per module m of pin_arm_a (0, 1, 3, 4, 6) or pin_arm_b (2, 5, 7, 8),
the owner X keeping v44's h0 and h2 (locate, pin, swage):
  d3   pin_arm_d locates, pins and swages h3, X h1 (and h1's swage);
  d3s1 as d3, and pin_arm_d also swages h1;
  d3n  as d3, but X swages all four (pin_arm_d locates and pins h3 only);
  d1   pin_arm_d locates, pins and swages h1, X h3; but 0/1 and 3/1 (out of
       pin_arm_d's reach, 272) as d3.
A suffix "+c" gives pin_arm_c v44's swage 1/3, "+cc" swages 1/3 and 1/1 (pin_arm_c
must keep a hole: the layout refuses its magazine row without one, and it takes
the magazine before its first hole's stage).
"""
import copy
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "rover_cell", "bay_count"))
import make_m8  # noqa: E402

A_MODS, B_MODS = [0, 1, 3, 4, 6], [2, 5, 7, 8]
NO_D_H1 = {0, 3}  # 272: pin_arm_d reaches h1 of neither (0/1, 3/1).


def fmt(points):
    return make_m8.format_points(sorted(points))


def rows(split):
    base, _, extra = split.partition("+")
    own = {"pin_arm_a": {"lp": [], "sw": []}, "pin_arm_b": {"lp": [], "sw": []},
           "pin_arm_d": {"lp": [], "sw": []}, "pin_arm_c": {"lp": [], "sw": []}}
    for mods, x in ((A_MODS, "pin_arm_a"), (B_MODS, "pin_arm_b")):
        for m in mods:
            d_hole = 1 if base == "d1" and m not in NO_D_H1 else 3  # d3, d3s1, d3n: 3
            x_hole = 4 - d_hole  # 1 <-> 3
            own[x]["lp"] += [4 * m, 4 * m + 2, 4 * m + x_hole]
            own[x]["sw"] += [4 * m, 4 * m + 2]
            own["pin_arm_d"]["lp"].append(4 * m + d_hole)
            if base != "d3n":
                own["pin_arm_d"]["sw"].append(4 * m + d_hole)
            else:
                own[x]["sw"].append(4 * m + d_hole)
            if base == "d3s1" and m not in NO_D_H1:
                own["pin_arm_d"]["sw"].append(4 * m + x_hole)
            else:
                own[x]["sw"].append(4 * m + x_hole)
    if extra == "cidle":
        pass  # pin_arm_c works no hole: its magazine row, stock and stop go (main).
    elif extra:
        # pin_arm_c takes its magazine before its first hole: one in stage 1 keeps the take
        # where v44 has it. "c": swage 1/3 (v44's); "cc": swages 1/3 and 1/1.
        for p in {"c": [7], "cc": [5, 7]}[extra]:
            for arm in own.values():
                if p in arm["sw"]:
                    arm["sw"].remove(p)
            own["pin_arm_c"]["sw"].append(p)
    return own


def main(argv):
    opts = [a for a in argv[1:] if "=" in a]
    argv = [argv[0]] + [a for a in argv[1:] if "=" not in a]
    out, name, split = argv[1], argv[2], argv[3]
    title = argv[4] if len(argv) > 4 else name
    with open(os.path.join(ROOT, "rover_cell/layouts/rover_cell_v15_legs_pin_d.json")) as f:
        lay = json.load(f)
    with open(os.path.join(ROOT, "rover_cell/layouts/rover_cell_v15_legs.json")) as f:
        base = json.load(f)
    own = rows(split)
    work = []
    for w in base["work"]:
        if w["kind"] in ("locate", "pin", "swage"):
            continue
        if w["kind"] == "pins_take" and w["arm"] == "pin_arm_c" and not own["pin_arm_c"]["sw"]:
            continue  # pin_arm_c without holes takes no magazine (it would hold it to the end).
        work.append(w)
    proto = {w["kind"]: w for w in base["work"] if w["kind"] in ("locate", "pin", "swage")}
    at = next(i for i, w in enumerate(work) if w["kind"] == "pins_take")
    new = []
    for kind, key in (("locate", "lp"), ("pin", "lp"), ("swage", "sw")):
        for arm in ("pin_arm_a", "pin_arm_b", "pin_arm_d", "pin_arm_c"):
            pts = own[arm][key]
            if not pts:
                continue
            w = copy.deepcopy(proto[kind])
            w["arm"], w["points"] = arm, fmt(pts)
            new.append(w)
    work[at:at] = new
    d_take = next(w for w in lay["work"] if w["kind"] == "pins_take" and w["arm"] == "pin_arm_d")
    work.append(d_take)
    if split.endswith("+cidle"):
        # pin_arm_c idle at its wait: no magazine (stock pins_2, point 2); pin_arm_d's is point 2.
        work = [w for w in work if not (w["kind"] == "pins_take" and w["arm"] == "pin_arm_c")]
        for w in work:
            if w["kind"] == "pins_take" and w["arm"] == "pin_arm_d":
                w["points"] = "2"
        lay["stocks"] = [st for st in lay["stocks"] if st["name"] != "pins_2"]
        c = next(a for a in lay["arms"] if a["name"] == "pin_arm_c")
        c["stops"] = {}
    lay["work"] = work
    lay["name"] = name
    lay["title"] = title
    lay["summary"] = (
        "Task 277: v44 (rover_cell_v15_legs) with the pin chain relaxed to V1 (order.pin_chain "
        "h0_h2_then_h3_h1, layout/pin_chain.h: h0, then h2, then h3 and h1 located and pinned at once by "
        "two arms, the four swages after both) and task 272's fourth KR 20 pin arm, pin_arm_d, on a second "
        "carriage of pin_arm_c's beam on platform b (x 1.507, track -1.60..2.60; pin_arm_c's track cut to "
        "-2.75..1.60; its magazine on a second nest of pin_lane_b at y +2.3). Split " + split +
        " (docs/rover-cell-v1-planned/make_v1.py): pin_arm_a and pin_arm_b keep their modules' h0 and h2 and "
        "one of h3/h1; pin_arm_d works the other at once." + (" Waits: " + "; ".join(opts) + "." if opts else "") +
        " Everything else is v44's. " + base["summary"])
    lay["order"]["pin_chain"] = "h0_h2_then_h3_h1"
    for o in opts:  # dwait=j1,...,j6 (deg) and dtrack=y: pin_arm_d's wait pose (R5).
        key, val = o.split("=")
        d = next(a for a in lay["arms"] if a["name"] == "pin_arm_d")
        if key == "dwait":
            d["wait_joints_deg"] = [float(x) for x in val.split(",")]
        elif key == "dtrack":
            d["wait_track"] = float(val)
        elif key == "wait":  # wait=ARM:TRACK[@J1,..,J6]: an arm's wait track and joints.
            arm, _, val = val.partition(":")
            b = next(a for a in lay["arms"] if a["name"] == arm)
            track, _, joints = val.partition("@")
            b["wait_track"] = float(track)
            if joints:
                b["wait_joints_deg"] = [float(x) for x in joints.split(",")]
        else:
            raise SystemExit("unknown option " + o)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, name + ".json"), "w") as f:
        json.dump(lay, f, indent=2, ensure_ascii=False)
        f.write("\n")
    m8 = make_m8.make_m8(lay)
    with open(os.path.join(out, name + "_m8.json"), "w") as f:
        json.dump(m8, f, indent=2, ensure_ascii=False)
        f.write("\n")
    for w in lay["work"]:
        if w["kind"] in ("locate", "swage"):
            print(w["kind"], w["arm"], w["points"])
    print("m8 order", m8["order"]["modules"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
