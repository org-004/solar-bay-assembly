#!/usr/bin/env python3
"""Writes line G (task 290) as a layout: rover_cell/layouts/<name>.json, a bay
of 9. Its twin of 8 is made from it by rover_cell/bay_count/make_m8.py, as
every twin is.

G is line F (docs/rover-cell-line/make_line.py, task 284) on the stations of F
with two changes that act on the same stations:

  1. The rail of run 287 (docs/rover-cell-rail-790/): 850 mm across the tube,
     2.5 mm sheet, 5.12 kg with its strap, yaw inertia 0.281 kg m2, rivet
     holes at the 790 mm span. The rivet heads stand at +/-0.395 m (they need
     no move across: at the 790 span they clear a passing mast); the rail
     magazine is 0.95 m long; the KR 20s carry run 289's compact gripper (10 kg,
     120 mm from flange to grip face, 150 x 120 mm); the clip under each rivet
     is fitted to the rail off the line (at the rail feeder), so a set of the
     four heads stays 3.0 s at the module place (287: 5.0 s with the clip
     placed by the heads).
  2. The stop shortened, by two overlaps:
     - line.takes_early: each arm's first take of a stop (each module arm's
       module from its pallet, each rail arm's rail from the magazine) starts
       with the index to that stop and its part is held through it, far from
       the moving bay, instead of after it.
     - the module arms swing away from each other's place. On F module_arm_a
       (platform a, place 0) turned its module through -Y, over module place 1,
       so it could neither come in nor go back while module_arm_b worked there
       (8-9.5 s a stop waiting "for module_arm_b to pass"). Here module_arm_b
       (platform b, base turned to +90 deg) sets place 0, the even modules,
       turning through +Y over platform b's low KR 10s; module_arm_a (platform
       a) sets place 1, the odd modules, turning through -Y, away from place 0.
       Each waits near its pallet (wait pose 0.15-0.3 m back from the pack).
       Adjacent modules cannot be held at once (10 mm apart, C16's 50 mm
       between two arms' parts), so place 0's set goes first and place 1's
       follows it (the planner's LineSetBefore, layout/layout_ways.h): the
       second arm's take and swing overlap the first arm's set.

Thin margins of F widened: the hold-downs stand on the far side of each rail
place from the magazine (place 0 downstream, place 1 upstream), so no held
rail passes over a hold-down beam; the rivet frames' rails are 0.05 m lower;
the KR 10s wait with A3 at 140 degrees, not 150.

  python3 -I docs/rover-cell-line-g/make_line_g.py [--name NAME] [--clip-s S]   (from the root)
"""

import argparse
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "make_line", os.path.join(HERE, "..", "rover-cell-line", "make_line.py")
)
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

RAIL = {
    "length_m": 0.85,
    "sheet_m": 0.0025,
    "mass_kg": 5.12,
    "strap_mass_kg": 0.45,
    "yaw_inertia_kgm2": 0.281,
    "rivet_span_m": 0.79,
    "source": "Run 287 (docs/rover-cell-rail-790/README.md, R1): hat 100/80/10 in 2.5 mm "
    "S350GD with saddle plate, 850 mm across the tube, 4.67 kg rail + 0.45 kg strap, "
    "pins and bolt; yaw inertia m L^2/12 of the rail; slots 7.0 x 9.0 at X = +/-0.395.",
    "basis": "derived (run 287's design arithmetic, rail.py)",
}
MAGAZINE_X = (-2.85, -1.90)  # 0.95 m along X, the rail's long side (parts.md: >= 0.95 m)


def swap_module_places(L, n):
    """module_arm_a (platform a) to module place 1 and the odd modules;
    module_arm_b (platform b, base turned to +90 deg) to place 0 and the even
    ones; each pallet, dock and pedestal with its arm."""
    y_of = {"a": round(F.Y_MOD1, 4), "b": round(F.Y_MOD0, 4)}
    place = {"a": 1, "b": 0}
    arm_of = {m: ("b" if m % 2 == 0 else "a") for m in range(n)}
    pts = F.pallet_points(F.take_order(n), arm_of)
    for a in L["arms"]:
        if not a["name"].startswith("module_arm_"):
            continue
        side = a["name"][-1]
        a["base_pos"][1] = y_of[side]
        a["wait_joints_deg"] = [90, -45, 150, 0, -105, 90]
        a["stow_joints_deg"][0] = 180 if side == "a" else 0
        if side == "b":
            a["base_rpy_deg"] = [0, 0, 90]
        a["does"] = (
            "A fixed KUKA KR 210 R2700-2 on a pedestal on platform %s at module place %d: "
            "takes each module of its place from its own pallet beside the platform, "
            "turning through %sY, away from the other module place, sets it on its two "
            "rails and holds it while the rivet units below set its rivets."
            % (side, place[side], "-" if side == "a" else "+")
        )
    for k, side in enumerate(("a", "b")):
        p = L["pallets"][k]
        p["pos"][1] = y_of[side]
        p["points"] = F.fmt(pts[side])
        p["how"] = (
            "Task 290: the maker's pallet of 36 modules on a dock beside platform %s's %sX "
            "side, opposite module place %d, standing on their long edge, the stack along "
            "X, the glass of each toward the cell; module_arm_%s takes the nearest one. Its "
            "points are the takes of module_arm_%s, bay after bay."
            % (side, "-" if side == "a" else "+", place[side], side, side)
        )
    for p in L["ports"]:
        if p["name"] in ("modules_a", "modules_b"):
            side = p["name"][-1]
            p["frame_pos"][1] = y_of[side]
            p["zone"]["pos"][1] = y_of[side]
            p["per_bay"] = float(sum(1 for m in range(n) if arm_of[m] == side))
    for it in L["items"]:
        if it["name"] in ("pedestal_module_a", "pedestal_module_b"):
            for b in it["boxes"]:
                b["pos"][1] = y_of[it["name"][-1]]
    for w in L["work"]:
        if w["arm"].startswith("module_arm_"):
            side = w["arm"][-1]
            if w["kind"] == "module_take":
                w["points"] = F.fmt(pts[side])
            if w["kind"] == "module_set":
                w["points"] = F.fmt([m for m in range(n) if arm_of[m] == side])
    L["order"]["note"] = (
        "Stop by stop, module place 0's module (module_arm_b's) first, then place 1's "
        "(module_arm_a's), whose set waits for the start of place 0's (LineSetBefore); take_ahead "
        "and takes_early: each module arm takes its next module as the tube indexes and holds it "
        "by its pallet; module_set_after rail_sets: in a line those rails were set and bolted at an "
        "earlier stop (run 262's rule)."
    )


def make(n, name, src, clip_s=3.0):
    L = F.make(n, 4, name, src)
    line = L["line"]
    line["rail"] = RAIL
    line["takes_early"] = True
    line["head_span_m"] = RAIL["rivet_span_m"]
    line["heads_park_x_m"] = RAIL["rivet_span_m"] / 2
    line["rivet_set_s"] = clip_s
    line["note"] = (
        "Line G (task 290): line F's stations (run 284) with run 287's rail and each stop's takes "
        "during the index. index_settle_s: run 139's expected index less its drive; rivet_set_s %.1f: "
        "282's GAV HF start-to-start figure for one set of the four heads (2.5-4.5 s)%s; "
        "heads_clear_s: the heads' 0.14 m drop on a Gudel FP-5 Z axis (281); hold_down_s: ours. "
        "Four rivets at the 790 mm span, a 1.5 mm stainless clip under each (283, 287). "
        "takes_early: each arm's first take of a stop starts with the index to it."
        % (
            clip_s,
            ", the clips fitted to the rails at the rail feeder, off the line"
            if clip_s <= 3.0
            else ", with the clip placed by the heads (287's 5.0 s)",
        )
    )
    L["title"] = (
        "Line G (task 290): line F's stations with run 287's 850 mm rail (790 mm rivet "
        "span, clips fitted off the line) and each stop's takes during the index"
    )
    L["summary"] = (
        "Line F (task 284) with two changes on the same stations: run 287's rail (850 mm, 5.12 kg "
        "with its strap, rivets at the 790 mm span, a 0.95 m magazine, run 289's 10 kg compact "
        "gripper on the KR 20s) and a shorter stop: each module arm takes its next module from its "
        "pallet, and each rail arm its next rail from the magazine, while the tube indexes "
        "(line.takes_early), and the module arms swap places (module_arm_b sets place 0 turning "
        "through +Y, module_arm_a place 1 turning through -Y), so neither swings over the other's "
        "place. Made by docs/rover-cell-line-g/make_line_g.py."
    )
    swap_module_places(L, n)
    for a in L["arms"]:
        if a["model"] == "kr20_r1810_2":
            a["tools"] = [
                {
                    "name": "rail_gripper",
                    "does": "Grips a rail's top between two jaws: run 289's compact gripper for the 850 mm rail.",
                    "mass_kg": 10.0,
                    "length": 0.12,
                    "boxes": [
                        {"name": "body", "size": [0.12, 0.10, 0.08], "pos": [0, 0, 0.04]},
                        {"name": "jaws", "size": [0.15, 0.12, 0.04], "pos": [0, 0, 0.10]},
                    ],
                    "waits_at": [0, 0, 0],
                    "wait_size": [0, 0, 0],
                    "basis": "ours",
                    "source": "Run 289: at most 10 kg, 120 mm from flange to grip face and 150 x 120 mm "
                    "keep the rail and gripper at 0.351 kg m2 of the KR 20's rated 0.36.",
                }
            ]
        if a["model"] == "kr10_r1100_2":
            a["wait_joints_deg"] = [0, -170, 140, 0, 60, 0]
    st = L["stocks"][0]
    ym = round((F.Y_RAIL0 + F.Y_RAIL1) / 2, 4)
    st["boxes"] = [
        F.box("magazine", (MAGAZINE_X[0], ym - 0.25, F.DECK), (MAGAZINE_X[1], ym + 0.25, 1.33))
    ]
    st["pick_pos"] = [round(sum(MAGAZINE_X) / 2, 4), ym, 1.53]
    st["mass_kg"] = 250.0
    st["how"] = (
        "A rail magazine 0.95 m long on platform a between the two rail arms, presenting "
        "one 850 mm rail at a time top up, long side along X, its clips on and its strap "
        "hanging open, its top 1.53 m above the ground; refilled from the rails' port at "
        "platform a's -X side."
    )
    st["source"] = "Designed here (task 290): run 287's rail needs a magazine at least 0.95 m long."
    for it in L["items"]:
        if it["name"] in ("hold_down_0", "hold_down_1"):
            place = int(it["name"][-1])
            yr = F.Y_RAIL0 if place == 0 else F.Y_RAIL1
            y = yr - 0.25 if place == 0 else yr + 0.25
            for b in it["boxes"]:
                b["pos"][1] = round(y, 4)
            it["does"] = it["does"].replace(
                "0.25 m beside the rail place",
                "0.25 m beside the rail place on the far side from the magazine",
            )
    for p in L["ports"]:
        if p["name"] == "rails":
            p["presents"] = (
                "Rails of 850 mm with their clips, straps and bolts on, into the magazine."
            )
    return L


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="rover_cell_line_g")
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
