#!/usr/bin/env python3
"""Writes run 221's module-side candidates of rover_cell_v11 (v39) and their 8-module twins.

A candidate is v39 with one or more changes joined by "+", named rover_cell_v11_ms_<changes>.
Each change acts on the module side only (rails, strap bolts, module takes and sets); the pin
arms, their holes, process times, legs, margins and move_torque_limit stay v39's.

  Rail and bolt chain at a stage's opening:
    r4     rail 4 set and bolted in stage 1 (its stop there 3.432 m further +Y): stage 2 opens
           with module 3's two rails bolted.
    r47    r4, and rail 7 set and bolted in stage 2 (2.288 m further +Y): stage 3's module 6
           has both rails at the opening, module 7 needs only rail 8.
    o6     stage 3 sets 6, 7, 8 (v39: 7, 6, 8); with r47 module 6 is set without waiting a rail.
    each   rail_order each_rail_then_its_bolt (v39: all_rails_then_all_bolts).
    rkm    the rail rack beyond platform b's -Y end (v39: its +Y end), nearer each stage's first
           rails (stage 1's rail 0 at -2.314 m, stage 2's rail 4 at -1.17 m).
  A second arm that sets modules:
    m2     module_arm (KR 210, combined gripper: rails and modules) also takes and sets the
           last module of each stage, from a second pallet beyond platform b's -Y end, the
           mirror of module_arm_a's; module_arm_a sets the other two of each stage.
    m2s3   as m2 for stage 3's last module only.
  Where modules are taken from:
    pside  module_arm_a's pallet beside platform a's outer (-X) side at y PSIDE_Y, turned so the
           glass faces the cell (+X), the take a turn of joint 1 instead of a run to the -Y end.

Takes and pallets. The planner takes pallet points in order (layout/layout.h, "Pallets"): bay b's
k-th take is point n*b + k (n modules a bay), and the k-th take sets module order[k]. With two
arms taking, each arm's takes come from its own stack, so the points are cut into pallet records
of consecutive points of one arm: one maker's pallet of 36 per stack, drawn as several records
whose modules stand where the full pallet's would (the j-th module of a stack where the j-th of
v39's pallet stands, mirrored to the other side for module_arm), each record GAP (0.07 m) further
along the stack than the one before: a record's deck reaches 0.02 m past its modules, and without
the gap the held module meets the next record's deck and first module (checker, work clearance).
This is a model of one pallet per arm, not a claim of a split pallet: the checker's "allowed
pallet" row (36 a record) and the stowed model (36 on the first record) refuse records of fewer,
so m2 is checked and planned with run 221's patch (patch221.diff, never landed). Three bays of points are
written (27 at 9, 24 at 8: with the gaps a fourth bay's takes are out of reach); the planner starts again at point 0 after them (layout_bays.cc).

The twin <name>_m8 is rover_cell/bay_count/make_m8.py's make_m8 of the candidate before its takes
are split, with v39_m8's order (or v7's rule where make_m8 rewrites a stage), then the split for
8 modules. Files go to OUT_DIR, never rover_cell/layouts/: nothing is registered. Standard
library only:
    python3 -I docs/rover-cell-module-side/make_module_side.py --list
    python3 -I docs/rover-cell-module-side/make_module_side.py OUT_DIR r47 m2 pside ...
"""

import copy
import json
import math
import os
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "rover_cell", "bay_count"))
import make_m8  # noqa: E402

BASE = "rover_cell_v11"
STAGE12, STAGE23 = 3.432, 2.288  # tube travel stage 1 -> 2 and 2 -> 3 (staging offsets)
PSIDE_Y = -0.6  # pside: the pallet's centre along Y (the sets' stops' middle)
PSIDE_X = -4.45  # pside: its centre across (at -3.96 and -4.03 the nearest module is
# 0.03-0.05 m out of module_arm_a's reach, at -4.30 its legs fail)
BAYS = 3  # m2: bays of points written (the planner starts again after)
GAP = 0.07  # m2: between two records of one stack (each record's deck reaches
# 0.02 m past its modules; the held module keeps 0.015 m + pad)

CHANGES = {
    "r4": "rail 4 set and bolted in stage 1",
    "r47": "rail 4 in stage 1 and rail 7 in stage 2",
    "o6": "stage 3 sets modules 6, 7, 8",
    "each": "rail_order each_rail_then_its_bolt",
    "rkm": "rail rack beyond platform b's -Y end",
    "m2": "module_arm sets each stage's last module from a second pallet",
    "m2s3": "module_arm sets stage 3's last module from a second pallet",
    "pside": "module pallet beside platform a's -X side, glass toward the cell",
}


def arm(lay, name):
    return next(a for a in lay["arms"] if a["name"] == name)


def stage(lay, name):
    return next(s for s in lay["staging"]["stages"] if s["name"] == name)


def note(lay, text):
    lay["summary"] = text + " " + lay["summary"]


# ---------------------------------------------------------------- before make_m8


def rails_early(lay, which):
    """Moves rail 4 into stage 1 and, with r47, rail 7 into stage 2, at the stop that puts the
    module arm where it sets that rail in its own stage (the tube is that far further +Y)."""
    stops = arm(lay, "module_arm")["stops"]["rail_set"]
    stage(lay, "1")["rails"] = "0-4"
    stops[4] = round(stops[4] + STAGE12, 3)
    if which == "r47":
        stage(lay, "2")["rails"] = "5-7"
        stage(lay, "3")["rails"] = "8-9"
        stops[7] = round(stops[7] + STAGE23, 3)
    else:
        stage(lay, "2")["rails"] = "5-6"
    note(lay, "Run 221: %s." % CHANGES[which])


def order6(lay):
    o = lay["order"]["modules"]
    lay["order"]["modules"] = o[:6] + [6, 7, 8]
    note(lay, "Run 221: %s." % CHANGES["o6"])


def each(lay):
    lay["rail_order"] = "each_rail_then_its_bolt"
    note(lay, "Run 221: %s." % CHANGES["each"])


def rack_minus_y(lay):
    st = next(s for s in lay["stocks"] if s["name"] == "rails")
    st["pick_pos"][1] = -st["pick_pos"][1]
    for b in st["boxes"]:
        b["pos"][1] = -b["pos"][1]
    st["how"] = st["how"].replace("+Y end", "-Y end")
    arm(lay, "module_arm")["stops"]["rail_take"] = [-2.37]
    port = next(p for p in lay["ports"] if p["name"] == "rails")
    port["frame_pos"][1] = -port["frame_pos"][1]
    port["frame_yaw_deg"] = -port["frame_yaw_deg"]
    port["zone"]["pos"][1] = -port["zone"]["pos"][1]
    note(lay, "Run 221: %s (v39: +Y end), mirrored across the cell's middle." % CHANGES["rkm"])


def module_arm_sets(lay):
    """module_arm's own stops for module takes and sets (module_arm_a's, mirrored across X)."""
    ma, a = arm(lay, "module_arm"), arm(lay, "module_arm_a")
    ma["stops"]["module_take"] = list(a["stops"]["module_take"])
    ma["stops"]["module_set"] = list(a["stops"]["module_set"])
    ma["does"] += (
        " Run 221: it also takes the last module of a stage from a second pallet "
        "beyond platform b's -Y end and sets it, by the glass with its combined gripper."
    )
    pb = copy.deepcopy(next(p for p in lay["ports"] if p["name"] == "modules"))
    pb["name"] = "modules_b"
    pb["frame_pos"][0] = -pb["frame_pos"][0]
    pb["zone"]["pos"][0] = -pb["zone"]["pos"][0]
    pb["unit"] = (
        "A pallet dock beyond platform b's -Y end (run 221), the mirror of the modules "
        "port: one maker's pallet of 36 modules for module_arm, exchanged when empty."
    )
    lay["ports"].append(pb)


def pallet_side(lay):
    p = lay["pallets"][0]
    p["pos"] = [PSIDE_X, PSIDE_Y, 0.0]
    p["yaw_deg"] = 90.0
    p["how"] = (
        "Run 221: the maker's pallet of 36 modules on a dock beside platform a's -X side, "
        "the stack along X, the glass of each toward the cell (+X); module_arm_a turns "
        "to take the nearest one. " + p["how"]
    )
    take = next(x for x in lay["approaches"] if x["kind"] == "module_take")
    take["retreat_dir"] = [0.7071067811865476, 0.0, 0.7071067811865476]
    take["note"] = (
        "Run 221: onto the glass along the tool's axis; the module is drawn out of the "
        "pack toward the cell (+X) and up at 45 degrees."
    )
    a = arm(lay, "module_arm_a")
    a["stops"]["module_take"] = [PSIDE_Y]
    port = next(q for q in lay["ports"] if q["name"] == "modules")
    edge = -0.9205 - 2.438  # platform a's -X edge (lane 1.841 m, deck 2.438 m)
    port["frame_pos"] = [round(edge, 4), PSIDE_Y, 0.37]
    port["frame_yaw_deg"] = 180.0
    port["zone"] = {"size": [2.061, 2.6, 2.4], "pos": [round(edge - 1.0305, 4), PSIDE_Y, 1.2]}
    port["unit"] = (
        "A pallet dock beside platform a's -X side (run 221): one maker's pallet of "
        "36 modules standing on their long edge, the stack along X, exchanged when empty."
    )
    note(lay, "Run 221: %s." % CHANGES["pside"])


BEFORE = {
    "r4": lambda l: rails_early(l, "r4"),
    "r47": lambda l: rails_early(l, "r47"),
    "o6": order6,
    "each": each,
    "rkm": rack_minus_y,
    "m2": module_arm_sets,
    "m2s3": module_arm_sets,
    "pside": pallet_side,
}


# ---------------------------------------------------------------- after make_m8


def stage_last(lay):
    """The last module set in each stage (the layout's staged order)."""
    order = lay["order"]["modules"]
    out = []
    for st in lay["staging"]["stages"]:
        mods = make_m8.parse_points(st["modules"])
        out.append([m for m in order if m in mods][-1])
    return out


def split_takes(lay, b_modules):
    """Gives the takes and sets of modules b_modules to module_arm, the rest to module_arm_a,
    and cuts the two stacks into pallet records of consecutive points (module docstring)."""
    n = lay.get("bay_modules", 9)
    order = lay["order"]["modules"]
    owner = ["module_arm" if order[t % n] in b_modules else "module_arm_a" for t in range(BAYS * n)]
    a_pal = lay["pallets"][0]
    b_pal = copy.deepcopy(a_pal)
    b_pal["pos"] = [-a_pal["pos"][0], a_pal["pos"][1], a_pal["pos"][2]]
    b_pal["how"] = (
        "Run 221: module_arm's pallet beyond platform b's -Y end, the mirror of module_arm_a's. "
        + a_pal["how"]
    )
    full = a_pal["modules"]
    yaw = math.radians(a_pal["yaw_deg"])
    pallets, runs, used = [], [], {"module_arm": 0, "module_arm_a": 0}
    nrec = {"module_arm": 0, "module_arm_a": 0}
    t = 0
    while t < len(owner):
        u = t
        while u + 1 < len(owner) and owner[u + 1] == owner[t]:
            u += 1
        k = u - t + 1
        src = a_pal if owner[t] == "module_arm_a" else b_pal
        s = used[owner[t]]
        used[owner[t]] += k
        off = (
            (s + (k - 1) / 2.0 - (full - 1) / 2.0) * src["pitch"]  # along the pallet's local Y
            + nrec[owner[t]] * GAP
        )
        nrec[owner[t]] += 1
        p = copy.deepcopy(src)
        p["pos"] = [
            round(src["pos"][0] - math.sin(yaw) * off, 6),
            round(src["pos"][1] + math.cos(yaw) * off, 6),
            src["pos"][2],
        ]
        p["modules"] = k
        p["how"] = (
            "Points %d-%d: modules %d-%d of %s's stack of %d, drawn where they stand on "
            "the full pallet, each record GAP further along (run 221). "
            % (t, u, s, s + k - 1, owner[t], full)
        ) + src["how"]
        pallets.append(p)
        runs.append((owner[t], len(pallets) - 1, t, u))
        t = u + 1
    lay["pallets"] = pallets
    for port in lay["ports"]:
        who = {"modules": "module_arm_a", "modules_b": "module_arm"}.get(port["name"])
        if who:
            port["hands_over"] = ["pallet:%d" % i for (o, i, _, _) in runs if o == who]
            port["per_bay"] = float(
                sum(1 for m in order if (m in b_modules) == (who == "module_arm"))
            )
    rows = []
    for w in lay["work"]:
        if w["kind"] in ("module_take", "module_set"):
            for who, tool in (
                ("module_arm_a", "module_gripper"),
                ("module_arm", "combined_gripper"),
            ):
                if w["kind"] == "module_take":
                    pts = [t for t in range(len(owner)) if owner[t] == who]
                else:
                    pts = [m for m in range(n) if (m in b_modules) == (who == "module_arm")]
                r = copy.deepcopy(w)
                r["arm"], r["tool"], r["points"] = who, tool, make_m8.format_points(pts)
                r["note"] = w["note"].split(" By module_arm_a")[0] + " By %s (run 221)." % who
                rows.append(r)
        else:
            rows.append(w)
    lay["work"] = rows


def after(lay, changes):
    if "m2" in changes:
        split_takes(lay, stage_last(lay))
    elif "m2s3" in changes:
        split_takes(lay, stage_last(lay)[-1:])


# ---------------------------------------------------------------- candidates


def make(base, base_m8, spec):
    changes = spec.split("+")
    for c in changes:
        if c not in CHANGES:
            raise KeyError(c)
    lay = copy.deepcopy(base)
    for c in changes:
        BEFORE[c](lay)
    tag = "_".join(changes)
    lay["name"] = BASE + "_ms_" + tag
    lay["title"] = "rover_cell_v11 with the module side's change(s) %s (run 221)" % " + ".join(
        changes
    )
    twin = make_m8.make_m8(lay)
    if "o6" not in changes:
        twin["order"] = copy.deepcopy(base_m8["order"])
    after(lay, changes)
    after(twin, changes)
    return lay, twin


def main(argv):
    if len(argv) >= 2 and argv[1] == "--list":
        for k, v in CHANGES.items():
            print("%-6s %s" % (k, v))
        return 0
    if len(argv) < 3:
        sys.stderr.write(__doc__)
        return 2
    out = argv[1]
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(ROOT, "rover_cell", "layouts", BASE + ".json")) as f:
        base = json.load(f)
    with open(os.path.join(ROOT, "rover_cell", "layouts", BASE + "_m8.json")) as f:
        base_m8 = json.load(f)
    for spec in argv[2:]:
        if spec == "v39":
            pair = (base, base_m8)
        else:
            pair = make(base, base_m8, spec)
        for d in pair:
            with open(os.path.join(out, d["name"] + ".json"), "w") as f:
                json.dump(d, f, indent=2)
                f.write("\n")
        print(pair[0]["name"], pair[1]["name"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
