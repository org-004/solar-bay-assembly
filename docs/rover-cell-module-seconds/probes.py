#!/usr/bin/env python3
"""Writes the probe layouts of task 402 (seconds the module arm can win back on line N): each is
line N (rover_cell/layouts/rover_cell_line_n{,_m8}.json, v55) with one change to the module arm's
work, in both bay types, into DIR (a scratch LAYOUT_DIR; nothing under rover_cell/ changes).

  python3 -I docs/rover-cell-module-seconds/probes.py DIR      (from the repository's root)

Probes (README.md gives each one's reason and basis):
  n         line N as committed (the base, re-planned on the same seeds)
  light     lever 1: the pair gripper at run 392's derived 58.0 kg in place of 90 kg; the
            planner's model spreads a tool's mass_kg over its boxes by volume, as 392's load
            figures did (loaded 122.8 kg, 82.1 kg m2 about the flange axis)
  offaxis   lever 2, its ceiling: the off-axis hold timed at 0.88 like the rest (no 0.86
            segments), what any take order without an off-axis hold could win at most; the
            planner refuses it unless built with no_refusal.patch
  onetack   lever 3a: one tack a module (hole 2) in place of two (holes 2, 3): two tacks a stop
            instead of four; hole 3 becomes a finish set after the arm lets go
  tack2     lever 3b: each tack's set 2.0 s in place of 3.0 s (finishes stay 3.0 s); what a
            faster tack, or letting go 1.0 s into the tack, is worth
  light_tack2  levers 1 and 3b together
  light87   lever 1 re-timed: the light gripper clips in physics at 0.88 (bay of 8, step 95, the
            pair's set, j6), so the module arm's closed-pair and empty moves at 0.87 (the
            off-axis ones stay 0.86)
  wait      lever 4: the module arm's wait pose lowered 60 % of the way toward pallet 0's take
            approach (take 14's in N's plan, seed 1: j1 148, j2 -68, j3 130, j4 61; N's wait j1
            150, j2 -65, j3 155, j4 62): j3 140; the stop's first take starts from it. The whole
            way (j3 130) fails the checker (the beam 50 mm from pallet 0's module frame).
"""
import copy
import json
import os
import sys

SRC = os.path.join("rover_cell", "layouts")
BASE = "rover_cell_line_n"
LIGHT_KG = 58.0     # run 392 (branch org/392-find-a-lighter-way-to-set, 1fdb78c): derived
TACK_S = 2.0
HOLES = 4           # rivets a module


def module_arm(L):
    return next(a for a in L["arms"] if a["name"] == "module_arm")


def light(L):
    for t in module_arm(L)["tools"]:
        if t["name"] == "pair_gripper":
            t["mass_kg"] = LIGHT_KG
            t["basis"] = "derived"
            t["source"] = ("Run 392 (docs/rover-cell-module-station/README.md on its branch): 80/20 "
                           "1530 frames and beam 45.0 kg derived, cups, slide and adapter 13.0 "
                           "kg ours; envelope unchanged")


def offaxis(L):
    module_arm(L)["off_axis_torque_limit"] = 0.88


def onetack(L):
    L["line"]["rivets_held"] = [[2], [2]]


def points(s):
    return [int(x) for x in s.split(",")]


def tack2(L):
    held = L["line"]["rivets_held"]
    out = []
    for w in L["work"]:
        if w["kind"] != "rivet":
            out.append(w)
            continue
        pts = points(w["points"])
        # Module m is at place m % 2; its hole h is point 4m + h.
        tack = [p for p in pts if (p % HOLES) in held[(p // HOLES) % len(held)]]
        fin = [p for p in pts if p not in tack]
        t = copy.deepcopy(w)
        t["points"] = ",".join(map(str, tack))
        t["process_s"] = TACK_S
        t["note"] = "Task 402 probe: the tacks at %.1f s; " % TACK_S + w["note"]
        f = copy.deepcopy(w)
        f["points"] = ",".join(map(str, fin))
        out += [t, f]
    L["work"] = out


def limit87(L):
    a = module_arm(L)
    for k in ("move_torque_limit", "move_time_optimal", "leg_time_optimal"):
        a[k] = 0.87


def wait(L):
    module_arm(L)["wait_joints_deg"] = [148.8, -66.8, 140, 61.4, -76, 246]


PROBES = {
    "n": [],
    "light": [light],
    "offaxis": [offaxis],
    "onetack": [onetack],
    "tack2": [tack2],
    "light_tack2": [light, tack2],
    "wait": [wait],
    "light_wait": [light, wait],
    "light87": [light, limit87],
    "light87_wait": [light, limit87, wait],
}


def name_of(probe, m8):
    n = BASE if probe == "n" else BASE + "_" + probe
    return n + ("_m8" if m8 else "")


def main(argv):
    if len(argv) != 2:
        sys.stderr.write(__doc__)
        return 2
    os.makedirs(argv[1], exist_ok=True)
    for probe, fs in PROBES.items():
        for m8 in (False, True):
            with open(os.path.join(SRC, name_of("n", m8) + ".json")) as f:
                L = json.load(f)
            for fn in fs:
                fn(L)
            L["name"] = name_of(probe, m8)
            path = os.path.join(argv[1], L["name"] + ".json")
            with open(path, "w") as f:
                json.dump(L, f, indent=2, ensure_ascii=False)
                f.write("\n")
    print("wrote %d layouts to %s" % (2 * len(PROBES), argv[1]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
