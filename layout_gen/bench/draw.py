r"""draw.py: writes the benchmark's constraint sets (constraint-set/0).

    python3 layout_gen/bench/draw.py                   # the 30 public sets into sets/
    python3 layout_gen/bench/draw.py --out DIR         # the same, elsewhere
    python3 layout_gen/bench/draw.py --held-out SEED --out DIR   # 10 held-out sets

Public sets, seed 20261203 (run 086, R4):
  cs_000 to cs_005  six anchors: the conditions under which one existing
                    two-rack layout is a valid answer, read from that layout
                    (its witness, in witnesses.json beside this file)
  cs_006 to cs_013  8 drawn, tier loose
  cs_014 to cs_021  8 drawn, tier nominal
  cs_022 to cs_029  8 drawn, tier tight
Held-out sets ho_000 to ho_009 (3 loose, 4 nominal, 3 tight) are drawn by the
same code from a seed given at scoring time and never committed (harness.py
--held-out-seed draws them into its run directory).

Every set fixes the process times at cs_000's witness values (rover cell,
2026-12-02) and pins the checker at CHECKER_COMMIT. Fields are drawn in the
schema's order from TIERS below with Python's random.Random(seed); the files
are JSON with two-space indent and a final newline, so the same seed writes the
same bytes (draw_test.py).
"""

import argparse
import json
import os
import random
import sys

import conform
import schema

HERE = os.path.dirname(os.path.abspath(__file__))
SETS_DIR = os.path.join(HERE, "sets")
WITNESSES = os.path.join(HERE, "witnesses.json")

SEED = 20261203
CHECKER_COMMIT = "9748c3b738330a88e054a0a6ca190b701893aa08"
RACK_M = [6.058, 2.438, 0.370]

# The anchors' witnesses, in set order: cs_000 is run 086's worked example.
ANCHORS = [
    "two_flat_racks_2_pin_arms_balanced_ordered_fast_retreat",
    "two_flat_racks_1_pin_arm",
    "two_flat_racks_2_pin_arms",
    "two_flat_racks_2_pin_arms_balanced",
    "two_flat_racks_2_pin_arms_balanced_ordered",
    "two_flat_racks_2_pin_arms_balanced_ordered_fast_b_paths",
]

# Run 086's grids, shifted by tier: tight draws the upper clearances, the
# lowest mass limit and at most 4 arms; loose the mirror, with the witnesses'
# port sides and every option. A gap band is (gap_m, gap_lo_m, gap_hi_m).
BAND_NARROW = (0.025, 0.0, 0.05)
BAND_WIDE = (0.05, 0.0, 0.10)
WITNESS_PORTS = {"tubes_in": "+Y", "bays_out": "-Y", "modules": "+X", "rails": "+X",
                 "pin_magazines": "+Y"}
SIDES_Y = ["+Y", "-Y"]
SIDES = ["+X", "-X", "+Y", "-Y"]
TIERS = {
    "loose": {
        "bay_time_cap_s": [None],
        "band": [BAND_NARROW], "misalign_m": [0.0, 0.025], "end_frames": ["taken_off"],
        "clearance_m": [0.010, 0.015], "joint_margin_deg": [5.0],
        "mass_limit_kg": [13608, 8000],
        "always_models": ["kr210_r2700_2", "kr20_r1810_2", "kr10_r1100_2"], "max_arms": [5, 6, 7, 8],
        "tube_rack": ["a"], "axis_z_m": [None],
        "ports": None,
        "always_options": conform.OPTIONS,
    },
    "nominal": {
        "bay_time_cap_s": [None],
        "band": [BAND_NARROW, BAND_WIDE], "misalign_m": [0.0, 0.025, 0.05],
        "end_frames": ["taken_off", "dropped"],
        "clearance_m": [0.010, 0.015, 0.020, 0.025], "joint_margin_deg": [5.0, 8.0, 10.0],
        "mass_limit_kg": [4000, 8000, 13608],
        "always_models": ["kr210_r2700_2"], "max_arms": [3, 4, 5, 6, 7, 8],
        "tube_rack": ["a", "b"], "axis_z_m": [None, [1.60, 1.90], [1.45, 1.75]],
        "ports": "drawn",
        "always_options": ["staging"],
    },
    "tight": {
        "bay_time_cap_s": [None, 900.0, 750.0],
        "band": [BAND_WIDE], "misalign_m": [0.025, 0.05], "end_frames": ["taken_off", "dropped"],
        "clearance_m": [0.020, 0.025], "joint_margin_deg": [8.0, 10.0],
        "mass_limit_kg": [4000],
        "always_models": ["kr210_r2700_2"], "max_arms": [3, 4],
        "tube_rack": ["a", "b"], "axis_z_m": [[1.60, 1.90], [1.45, 1.75], [1.75, 2.05]],
        "ports": "drawn",
        "always_options": [],
    },
}
PUBLIC_TIERS = ["loose"] * 8 + ["nominal"] * 8 + ["tight"] * 8
HELD_OUT_TIERS = ["loose"] * 3 + ["nominal"] * 4 + ["tight"] * 3

TIMES = {"process_s": {"rail_take": 2.0, "rail_set": 3.0, "strap_bolt": 6.0, "module_take": 2.0,
                       "module_set": 3.0, "locate": 3.0, "pin": 2.0, "swage": 3.0, "pins_take": 4.0},
         "tube_in_s": 40.0, "bay_out_s": 60.0, "transfer_s": 30.0, "clamp_s": 5.0, "release_s": 5.0}
BAY = {"modules": 9, "rails": 10, "pins": 36,
       "pallet": {"modules": 36, "stands": "on_long_edge"},
       "holder": {"resists_nm": 150.0, "holds_within_deg": 0.8}}


def _set(set_id, cap, base, margins, mass, models, max_arms, tube_rack, axis_z, ports, options):
    return {
        "id": set_id, "schema": "constraint-set/0",
        "checker": {"commit": CHECKER_COMMIT, "bay_time_cap_s": cap},
        "base": {"kind": "two_flat_racks", "rack_m": list(RACK_M), **base},
        "bay": json.loads(json.dumps(BAY)),
        "margins": margins,
        "racks": {"mass_limit_kg": mass, "stow_height_m": 2.896},
        "arms": {"models": models, "max_arms": max_arms},
        "tube": {"rack": tube_rack, "axis_z_m": axis_z},
        "ports": ports,
        "times": json.loads(json.dumps(TIMES)),
        "options": options,
        "keepouts": [],
    }


def anchor(set_id, witness):
    """The set whose conditions the witness layout meets, read from it."""
    c = conform.conditions_of(witness)
    return _set(set_id, None, c["base"], c["margins"], 13608, c["models"], c["max_arms"],
                c["tube_rack"], None, c["ports"], c["options"])


def draw_one(rng, set_id, tier):
    """One drawn set: fields in the schema's order, each from its tier's grid."""
    g = TIERS[tier]
    cap = rng.choice(g["bay_time_cap_s"])
    gap, lo, hi = rng.choice(g["band"])
    base = {"gap_m": gap, "gap_lo_m": lo, "gap_hi_m": hi,
            "misalign_m": rng.choice(g["misalign_m"]), "end_frames": rng.choice(g["end_frames"])}
    margins = {"clearance_m": rng.choice(g["clearance_m"]),
               "joint_margin_deg": rng.choice(g["joint_margin_deg"])}
    mass = rng.choice(g["mass_limit_kg"])
    picked = [m for m in conform.MODELS if m in g["always_models"] or rng.random() < 0.5]
    max_arms = rng.choice(g["max_arms"])
    tube_rack = rng.choice(g["tube_rack"])
    axis_z = rng.choice(g["axis_z_m"])
    if g["ports"] is None:
        ports = dict(WITNESS_PORTS)
    else:
        ports = {"tubes_in": rng.choice(SIDES_Y), "bays_out": rng.choice(SIDES_Y),
                 "modules": rng.choice(SIDES), "rails": rng.choice(SIDES),
                 "pin_magazines": rng.choice(SIDES)}
    options = [o for o in conform.OPTIONS if o in g["always_options"] or rng.random() < 0.5]
    return _set(set_id, cap, base, margins, mass, picked, max_arms, tube_rack,
                list(axis_z) if axis_z else None, ports, options)


def draw(seed, tiers, prefix, first):
    rng = random.Random(seed)
    return [draw_one(rng, "%s_%03d" % (prefix, first + i), t) for i, t in enumerate(tiers)]


def load_layout(root, name):
    with open(os.path.join(root, "layouts", name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def public_sets(root):
    """The 30 public sets: six anchors read from root's layouts/, then 24 drawn."""
    sets = [anchor("cs_%03d" % i, load_layout(root, w)) for i, w in enumerate(ANCHORS)]
    return sets + draw(SEED, PUBLIC_TIERS, "cs", len(ANCHORS))


def held_out_sets(seed):
    """The 10 held-out sets of a seed given at scoring time."""
    return draw(seed, HELD_OUT_TIERS, "ho", 0)


def tier_of(set_id):
    """anchor, loose, nominal or tight, from the set's id."""
    prefix, n = set_id.split("_")
    n = int(n)
    if prefix == "ho":
        return HELD_OUT_TIERS[n]
    return "anchor" if n < len(ANCHORS) else PUBLIC_TIERS[n - len(ANCHORS)]


def text(cs):
    return json.dumps(cs, indent=2) + "\n"


def write(sets, out):
    os.makedirs(out, exist_ok=True)
    for cs in sets:
        problems = schema.validate(cs)
        if problems:
            raise SystemExit("draw.py: %s does not match the schema: %s" % (cs["id"], problems))
        with open(os.path.join(out, cs["id"] + ".json"), "w", encoding="utf-8", newline="\n") as f:
            f.write(text(cs))


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--out", default=None, help="directory to write (default: sets/ beside this file)")
    ap.add_argument("--held-out", type=int, default=None, metavar="SEED",
                    help="write the 10 held-out sets of SEED instead of the public ones")
    ap.add_argument("--root", default=os.path.normpath(os.path.join(HERE, "..", "..")),
                    help="repository root whose layouts/ hold the witnesses")
    a = ap.parse_args(argv)
    if a.held_out is not None:
        if a.out is None:
            raise SystemExit("draw.py: held-out sets are never committed; give --out")
        write(held_out_sets(a.held_out), a.out)
    else:
        write(public_sets(a.root), a.out or SETS_DIR)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
