r"""draw_1.py: writes the constraint sets of constraint-set/1, the lane-and-rover form.

    python3 layout_gen/bench/draw_1.py                   # the 30 public sets into sets_1/
    python3 layout_gen/bench/draw_1.py --out DIR         # the same, elsewhere
    python3 layout_gen/bench/draw_1.py --held-out SEED --out DIR   # 10 held-out sets

Public sets, seed 20261203 (run 133, as draw.py does for constraint-set/0):
  rv_000, rv_001    two anchors: the conditions under which rover_cell_v2 and
                    rover_cell_v2_ma2 (the portal cells that pass every row at
                    CHECKER_COMMIT) are a valid answer, read from those layouts
                    (witnesses_1.json beside this file)
  rv_002 to rv_010  9 drawn, tier loose
  rv_011 to rv_020  10 drawn, tier nominal
  rv_021 to rv_029  9 drawn, tier tight
Held-out sets rh_000 to rh_009 (3 loose, 4 nominal, 3 tight) are drawn by the
same code from a seed given at scoring time and never committed (harness.py
--bench 1 --held-out-seed draws them into its run directory).

What a set fixes and why is in schema_1.json and the README ('constraint-set/1').
Fields are drawn in the schema's order from TIERS below with Python's
random.Random(seed). A drawn set equal to an earlier one of the same draw (or to
an anchor), id aside, is drawn again, so that every set asks something new.
The files are JSON with two-space indent and a final newline, so the same seed
writes the same bytes (rover_sets_test.py).
"""

import argparse
import json
import os
import random
import sys

import conform
import conform_rover
import schema

HERE = os.path.dirname(os.path.abspath(__file__))
SETS_DIR = os.path.join(HERE, "sets_1")
WITNESSES = os.path.join(HERE, "witnesses_1.json")

SEED = 20261203
SCHEMA = conform_rover.SCHEMA
# A main commit at which both anchors pass every row (run 133, full check).
CHECKER_COMMIT = "b9927f6ee98422618abbc12850d6de008ed41cf4"
PLATFORM_M = [6.058, 2.438, 0.370]

# The anchors' witnesses, in set order. rover_cell_first and rover_cell_v1 are
# not anchors: their rover is the body form of run 088's proposal, not the
# shared portal the owner fixed (interfaces/rover_envelope.json, run 105).
ANCHORS = ["rover_cell_v2", "rover_cell_v2_ma2"]

# The rover the owner fixed and the figures a layout writes for it, at
# rover_cell_v2's values (schema_1.json, "rover").
ROVER = {"form": "portal", "grips": [3, 7], "grip_length_m": 0.3, "angle_pin_hold": 3,
         "figures": {"lift_speed_m_s": 0.1, "holds_within_deg": 0.2, "resists_nm": 150.0,
                     "position_error_across_m": 0.1, "position_error_along_m": 0.1,
                     "heading_error_deg": 1.0, "grip_close_s": 5.0, "grip_release_s": 5.0,
                     "align_s": 5.0, "crossbeam_depth_m": 0.2, "side_member_bottom_m": 0.15,
                     "side_member_top_m": 0.55, "c_arm_depth_m": 0.1}}
PLATFORMS = {"mass_limit_kg": 13608, "stow_height_m": 2.896}
TIMES = {"process_s": {"rail_take": 2.0, "rail_set": 3.0, "strap_bolt": 6.0, "module_take": 2.0,
                       "module_set": 3.0, "locate": 3.0, "pin": 2.0, "swage": 3.0, "pins_take": 4.0}}
BAY = {"modules": 9, "rails": 10, "pins": 36, "pallet": {"modules": 36, "stands": "on_long_edge"}}

# Lane bands (lane_m, lane_lo_m, lane_hi_m): the witnesses' 3.8 m +-25 mm
# (run 105's least lane), and wider lanes set down within +-50 mm.
LANE_38 = (3.8, 3.775, 3.825)
LANE_40 = (4.0, 3.95, 4.05)
LANE_42 = (4.2, 4.15, 4.25)
WITNESS_PORTS = {"tubes_in": "+Y", "bays_out": "-Y", "modules": "-Y", "rails": "+Y",
                 "pin_magazines": "+Y"}
SIDES_Y = ["+Y", "-Y"]
SIDES = ["+X", "-X", "+Y", "-Y"]
# The form's own means, allowed in every set: staging (a 10.6 m bay on 6.058 m
# platforms; every rover layout builds in stages) and the lane floor (where a
# KR 20 pin arm stands within 1.12 m of the tube's axis, run 115).
FORM_OPTIONS = ["staging", "lane_floor"]
# Bay-time caps of the tight tier (time model, # bay time at CHECKER_COMMIT):
# 480 s, which both witnesses meet (rover_cell_v2 478.1 s, rover_cell_v2_ma2
# 472.7 s), and 450 s, which neither does.
CAP_WITNESSES = 480.0
CAP_FASTER = 450.0
TIERS = {
    "loose": {
        "bay_time_cap_s": [None],
        "band": [LANE_38], "misalign_m": [0.0, 0.025], "end_frames": ["taken_off"],
        "clearance_m": [0.010, 0.015], "joint_margin_deg": [5.0],
        "always_models": ["kr210_r2700_2", "kr20_r1810_2", "kr10_r1100_2"], "max_arms": [4, 5, 6, 7, 8],
        "axis_z_m": [None],
        "ports": None,
        "always_options": conform_rover.OPTIONS,
    },
    "nominal": {
        "bay_time_cap_s": [None],
        "band": [LANE_38, LANE_40], "misalign_m": [0.0, 0.025, 0.05],
        "end_frames": ["taken_off", "dropped"],
        "clearance_m": [0.010, 0.015, 0.020, 0.025], "joint_margin_deg": [5.0, 8.0, 10.0],
        "always_models": ["kr210_r2700_2"], "max_arms": [3, 4, 5, 6, 7, 8],
        "axis_z_m": [None, [1.60, 1.90], [1.45, 1.75]],
        "ports": "drawn",
        "always_options": FORM_OPTIONS,
    },
    "tight": {
        "bay_time_cap_s": [None, CAP_WITNESSES, CAP_FASTER],
        "band": [LANE_40, LANE_42], "misalign_m": [0.025, 0.05], "end_frames": ["taken_off", "dropped"],
        "clearance_m": [0.020, 0.025], "joint_margin_deg": [8.0, 10.0],
        "always_models": ["kr210_r2700_2"], "max_arms": [3, 4],
        "axis_z_m": [[1.60, 1.90], [1.45, 1.75], [1.75, 2.05]],
        "ports": "drawn",
        "always_options": FORM_OPTIONS,
    },
}
PUBLIC_TIERS = ["loose"] * 9 + ["nominal"] * 10 + ["tight"] * 9
HELD_OUT_TIERS = ["loose"] * 3 + ["nominal"] * 4 + ["tight"] * 3
PREFIX, HELD_OUT_PREFIX = "rv", "rh"


def _copy(x):
    return json.loads(json.dumps(x))


def _set(set_id, cap, base, margins, models, max_arms, axis_z, ports, options):
    return {
        "id": set_id, "schema": SCHEMA,
        "checker": {"commit": CHECKER_COMMIT, "bay_time_cap_s": cap},
        "base": {"kind": "rover_lane", "platform_m": list(PLATFORM_M), **base},
        "bay": _copy(BAY),
        "rover": _copy(ROVER),
        "margins": margins,
        "platforms": dict(PLATFORMS),
        "arms": {"models": models, "max_arms": max_arms},
        "tube": {"axis_z_m": axis_z},
        "ports": ports,
        "times": _copy(TIMES),
        "options": options,
        "keepouts": [],
    }


def anchor(set_id, witness):
    """The set whose conditions the witness layout meets, read from it."""
    c = conform_rover.conditions_of(witness)
    return _set(set_id, None, c["base"], c["margins"], c["models"], c["max_arms"], None,
                c["ports"], c["options"])


def draw_one(rng, set_id, tier):
    """One drawn set: fields in the schema's order, each from its tier's grid."""
    g = TIERS[tier]
    cap = rng.choice(g["bay_time_cap_s"])
    lane, lo, hi = rng.choice(g["band"])
    base = {"lane_m": lane, "lane_lo_m": lo, "lane_hi_m": hi,
            "misalign_m": rng.choice(g["misalign_m"]), "end_frames": rng.choice(g["end_frames"])}
    margins = {"clearance_m": rng.choice(g["clearance_m"]),
               "joint_margin_deg": rng.choice(g["joint_margin_deg"])}
    picked = [m for m in conform.MODELS if m in g["always_models"] or rng.random() < 0.5]
    max_arms = rng.choice(g["max_arms"])
    axis_z = rng.choice(g["axis_z_m"])
    if g["ports"] is None:
        ports = dict(WITNESS_PORTS)
    else:
        ports = {"tubes_in": rng.choice(SIDES_Y), "bays_out": rng.choice(SIDES_Y),
                 "modules": rng.choice(SIDES), "rails": rng.choice(SIDES),
                 "pin_magazines": rng.choice(SIDES)}
    options = [o for o in conform_rover.OPTIONS if o in g["always_options"] or rng.random() < 0.5]
    return _set(set_id, cap, base, margins, picked, max_arms, list(axis_z) if axis_z else None,
                ports, options)


def _key(cs):
    return text(dict(cs, id=""))


def draw(seed, tiers, prefix, first, earlier=()):
    """Sets of the tiers in order; one equal to an earlier set is drawn again."""
    rng = random.Random(seed)
    seen = {_key(cs) for cs in earlier}
    out = []
    for i, t in enumerate(tiers):
        cs = draw_one(rng, "%s_%03d" % (prefix, first + i), t)
        while _key(cs) in seen:
            cs = draw_one(rng, cs["id"], t)
        seen.add(_key(cs))
        out.append(cs)
    return out


def load_layout(root, name):
    with open(os.path.join(root, "layouts", name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def public_sets(root):
    """The 30 public sets: the anchors read from root's layouts/, then 28 drawn."""
    sets = [anchor("%s_%03d" % (PREFIX, i), load_layout(root, w)) for i, w in enumerate(ANCHORS)]
    return sets + draw(SEED, PUBLIC_TIERS, PREFIX, len(ANCHORS), sets)


def held_out_sets(seed):
    """The 10 held-out sets of a seed given at scoring time."""
    return draw(seed, HELD_OUT_TIERS, HELD_OUT_PREFIX, 0)


def tier_of(set_id):
    """anchor, loose, nominal or tight, from the set's id."""
    prefix, n = set_id.split("_")
    n = int(n)
    if prefix == HELD_OUT_PREFIX:
        return HELD_OUT_TIERS[n]
    return "anchor" if n < len(ANCHORS) else PUBLIC_TIERS[n - len(ANCHORS)]


def text(cs):
    return json.dumps(cs, indent=2) + "\n"


def write(sets, out):
    os.makedirs(out, exist_ok=True)
    for cs in sets:
        problems = schema.validate(cs)
        if problems:
            raise SystemExit("draw_1.py: %s does not match the schema: %s" % (cs["id"], problems))
        with open(os.path.join(out, cs["id"] + ".json"), "w", encoding="utf-8", newline="\n") as f:
            f.write(text(cs))


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--out", default=None, help="directory to write (default: sets_1/ beside this file)")
    ap.add_argument("--held-out", type=int, default=None, metavar="SEED",
                    help="write the 10 held-out sets of SEED instead of the public ones")
    ap.add_argument("--root", default=os.path.normpath(os.path.join(HERE, "..", "..")),
                    help="repository root whose layouts/ hold the witnesses")
    a = ap.parse_args(argv)
    if a.held_out is not None:
        if a.out is None:
            raise SystemExit("draw_1.py: held-out sets are never committed; give --out")
        write(held_out_sets(a.held_out), a.out)
    else:
        write(public_sets(a.root), a.out or SETS_DIR)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
