r"""generate.py: the constraint-set/1 generator (run 137), rover form, no checker call.

    python3 layout_gen/rover/generate.py --set SET.json --out DIR

Reads a constraint-set/1 set and writes DIR/layout.json and the sidecar
DIR/generator.json (0 dollars, 0 checker calls), as harness.py --bench 1 asks.
It copies a checked template (templates/, rover_cell_v2 and rover_cell_v2_ma2
of main 6ecfbaa with the gripper's cups made to reach their working point),
writes the set's figures into it and applies the moves the set needs from that
template (moves.py). It reads only the set's figures: never its id, an anchor's
name or a held-out seed, and it calls no model and no checker.

It writes a layout only when every move the set needs is one shown on the
pinned checker (SHOWN, with the evidence in README.md, "Moves"); otherwise it
writes none, exits 1 and prints the moves it lacks, so the harness spends no
check on a layout known not to pass.
"""

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "bench"))

import conform  # noqa: E402
import conform_rover  # noqa: E402
import moves  # noqa: E402

# Templates in order of preference (the lower bay time first). needed() skips a
# template with more arms or other models than the set allows.
TEMPLATES = ["rover_cell_v2_ma2", "rover_cell_v2"]
# The moves shown on each template; a template not listed has those of SHOWN.
SHOWN_ON = {"rover_cell_v2_ma2": ["restate_misalign", "restate_clearance"]}

# Moves shown on the pinned checker (a full check passing every row): README.md, "Moves".
SHOWN = [
    # restatements: run 133's probes of v2 (misalign 0, clearance 10 mm, end
    # frames dropped with no order and no one_posture_per_module)
    "restate_misalign",
    "restate_end_frames",
    "restate_clearance",
    "drop_order",
    "drop_one_posture",
    "drop_options",
    # run 137, each alone on v2, a full check passing every row
    "joint_margin_more",
    "clearance_more",
    "misalign_more",
    "no_kr10",
    "rails_port +X",
    "pins_port -X",
    "bays_port +Y",
    "modules_port +Y",
]


def load_template(name):
    with open(os.path.join(HERE, "templates", name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def needed(cs, layout):
    """The moves (moves.MOVES keys) that take the template to the set."""
    return moves.needed(cs, layout)


def build(cs, allowed=None, only=None):
    """(layout or None, template, moves needed, moves missing) for the set:
    the first template whose needed moves are all allowed (by default, those
    shown on it), else the one missing fewest, with no layout."""
    best = None
    for name in TEMPLATES:
        if only and name != only:
            continue
        ok = set(SHOWN_ON.get(name, SHOWN) if allowed is None else allowed)
        lay = load_template(name)
        need = needed(cs, lay)
        missing = [m for m in need if m not in ok]
        for m in need:  # a shown move built only for some sides or models
            if m in ok and missing:
                try:
                    moves.MOVES[m](cs, load_template(name))
                except ValueError as e:
                    missing.append("%s (%s)" % (m, e))
        if missing:
            if best is None or len(missing) < len(best[3]):
                best = (None, name, need, missing)
            continue
        try:
            for m in need:
                moves.MOVES[m](cs, lay)
        except ValueError as e:  # a move built only for some of the sides or models asked
            if best is None or len(best[3]) > 1:
                best = (None, name, need, ["%s (%s)" % (m, e)])
            continue
        return lay, name, need, []
    return best


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--set", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    with open(a.set, encoding="utf-8") as f:
        cs = json.load(f)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "generator.json"), "w", encoding="utf-8") as f:
        json.dump({"generator": "layout_gen/rover", "dollars": 0.0, "checker_calls": 0}, f)
        f.write("\n")
    layout, template, used, missing = build(cs)
    if layout is None:
        print("generate.py: no layout: from %s the set needs moves not shown: %s"
              % (template, ", ".join(missing)), file=sys.stderr)
        return 1
    diffs = conform_rover.differences(cs, layout) + conform.tool_differences(layout)
    print("generate.py: from %s, moves %s" % (template, ", ".join(used) or "none"))
    for d in diffs:
        print("generate.py: still differs: " + d, file=sys.stderr)
    with open(os.path.join(a.out, "layout.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(layout, indent=2) + "\n")
    return 1 if diffs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
