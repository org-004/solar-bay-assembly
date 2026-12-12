#!/usr/bin/env python3
"""Writes line H (task 293) as a layout: rover_cell/layouts/<name>.json, a bay
of 9. Its twin of 8 is made from it by rover_cell/bay_count/make_m8.py.

H is line G (docs/rover-cell-line-g/make_line_g.py, task 290, v48) with its
small arms timed and gated as physics runs them on a fixed base: the two KR 20
rail arms and the two KR 10 nut arms opt in to move_servo_inertia
(layout/layout_parts.h, task 264). Their moves and legs are then timed, and
their torque gate read, by inverse dynamics plus the h (kv + damping) qdd that
MuJoCo's implicitfast integrator asks of each position servo at the physics
run's 0.5 ms step. Run 291 found that on line F the KR 20s and KR 10s clip in
physics (ratio 1.0) on 33 of their 50 steps at the plan's joint accelerations,
though inverse dynamics put them at 0.86 and 0.89 of their motors. The KR 210
module arms hold their 0.88 limit in physics (+0.117 of +0.118) and are left as
they are. Nothing else changes.
"""

import argparse
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SMALL = ("kr20_r1810_2", "kr10_r1100_2")


def load_g():
    path = os.path.join(HERE, "..", "rover-cell-line-g", "make_line_g.py")
    spec = importlib.util.spec_from_file_location("make_line_g", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def make(n, name, src, clip_s):
    G = load_g()
    L = G.make(n, name, src, clip_s)
    opted = []
    for a in L["arms"]:
        if a["model"] in SMALL:
            assert a.get("move_torque_limit", 0) > 0, a["name"]
            a["move_servo_inertia"] = True
            opted.append(a["name"])
    assert len(opted) == 4, opted
    L["title"] = (
        "Line H (task 293): line G with its KR 20 rail arms and KR 10 nut arms timed "
        "and gated as physics runs them on a fixed base (move_servo_inertia)"
    )
    L["summary"] = (
        "Line G (task 290) with one change: the two KR 20 rail arms and the two KR 10 nut arms "
        "opt in to move_servo_inertia, so their moves and legs are timed, and their torque gate "
        "read, with the h (kv + damping) qdd that the physics run's servos ask besides inverse "
        "dynamics. On a fixed base those arms clipped at their motors in physics (run 291) though "
        "the gate passed them. Made by docs/rover-cell-line-h/make_line_h.py."
    )
    return L


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="rover_cell_line_h")
    ap.add_argument("--clip-s", type=float, default=3.0)
    ap.add_argument("--dir", default=os.path.join("rover_cell", "layouts"))
    a = ap.parse_args(argv[1:])
    with open(os.path.join("rover_cell", "layouts", "rover_cell_v16_legs.json")) as f:
        src = json.load(f)
    L = make(9, a.name, src, a.clip_s)
    path = os.path.join(a.dir, a.name + ".json")
    with open(path, "w") as f:
        json.dump(L, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
