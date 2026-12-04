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

A move is shown alone; moves together are not shown because each is (run
150). So when a set needs any move beyond restating its figures (RESTATE),
the generator applies them all and checks the layout once with every row
(probe.check: check_layout built from the set's checker commit, as the
harness builds it), and writes it only when every row passes; the sidecar
counts the call. --no-check writes no such layout instead.
"""

import argparse
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "bench"))

import arms  # noqa: E402
import conform  # noqa: E402
import conform_rover  # noqa: E402
import moves  # noqa: E402
import sides  # noqa: E402,F401 - registers run 164's moves in moves.MOVES
import split  # noqa: E402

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
    # run 150: a full check passing every row
    "lane_wider 4.0",
    "lane_wider 4.2",
    "rails_port -Y",
    "tubes_port -Y",
    "pins_port -Y",
    "no_kr10 kr20",
    "tube_height",
    "no_kr10",
    "rails_port +X",
    "pins_port -X",
    "bays_port +Y",
    "modules_port +Y",
    # run 156 (README.md, "Moves")
    "fewer_arms",
    "no_kr20",
    "mirror_x",
    "pins_port +Y deck",
    "modules_port +X",
    # run 164 (README.md, "Moves (run 164)")
    "rails_port +Y deck",
    "rails_port -Y deck",
    "modules_port +X 4.0",
    "rails_port +X beside modules",
    "pins_port -Y deck",
    # run 167 (README.md, "Moves (run 167)")
    "split_holes",
    "split_two_stages",
]


# Moves that only restate the set's figures or drop options it does not
# allow (run 133's probes, run 137): a layout with no other move is written
# without a check, as run 137 did for the anchors and loose sets.
RESTATE = ("restate_misalign", "restate_end_frames", "restate_clearance",
           "drop_order", "drop_one_posture", "drop_options")


def combination(used):
    """The moves of `used` beyond restatements: what a full check must hold."""
    return [m for m in used if m not in RESTATE]


def full_check(cs, layout):
    """(passes, summary lines) of one check of every row of the layout."""
    import probe  # noqa: PLC0415 - probe imports this module
    report, wall, err = probe.check(layout, cs["checker"]["commit"], name="generated")
    rows = report.get("rows", [])
    failing = [r for r in rows if not r.get("pass")]
    lines = ["full check: %d rows, %d failing, bay time %s s, %.1f s"
             % (len(rows), len(failing), report.get("bay_time_s"), wall)]
    # The set's cap on the bay time is the harness's (the checker never fails
    # on it): a layout over it is not written (run 156).
    cap = cs["checker"].get("bay_time_cap_s")
    over = cap is not None and rows and (report.get("bay_time_s") or 0.0) > cap
    if over:
        lines.append("  bay time %s s over the set's cap %s s" % (report.get("bay_time_s"), cap))
    groups = collections.Counter((r["check"], r.get("arm", "")) for r in failing)
    lines += ["  failing %s %s: %d rows" % (c, a, n) for (c, a), n in groups.items()]
    if not rows:
        lines.append("  no report: %s" % (report.get("error") or err[-500:]))
    return bool(rows) and not failing and not over, lines


def load_template(name):
    with open(os.path.join(HERE, "templates", name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def needed(cs, layout):
    """The moves (moves.MOVES keys) that take the template to the set."""
    return moves.needed(cs, layout)


def build(cs, allowed=None, only=None):
    """(layout or None, template, moves needed, moves missing) for the set:
    the first template whose needed moves are all allowed (by default, those
    shown on it), else the one missing fewest, with no layout. When none is,
    and a port faces -X or +X, the cell built for the set mirrored in x = 0
    and then mirrored (run 156, build_mirrored)."""
    best = build_direct(cs, allowed, only)
    if best[0] is not None or not any(v in ("-X", "+X") for v in cs["ports"].values()):
        return best
    ok = set(SHOWN if allowed is None else allowed)
    if "mirror_x" not in ok:
        return best
    got = build_mirrored(cs, allowed, only)
    return got if got[0] is not None or len(got[3]) < len(best[3]) else best


def build_mirrored(cs, allowed=None, only=None):
    """The set's ports' -X and +X swapped, built by build_direct with four
    arms and a bolt arm of any model (it goes), then mirror_x: the cell
    mirrored back and the strap bolts given to the pin arms, three arms.
    When the set caps the bay time, then split.split_holes (run 167)."""
    if cs["arms"]["max_arms"] < 3:
        return None, "rover_cell_v2", ["mirror_x"], ["mirror_x (three arms at least)"]
    m = arms.mirror_set(cs)
    m["arms"]["max_arms"] = max(m["arms"]["max_arms"], 4)
    if "kr10_r1100_2" not in m["arms"]["models"]:
        m["arms"]["models"] = list(m["arms"]["models"]) + ["kr10_r1100_2"]
    lay, name, need, missing = build_direct(m, allowed, only="rover_cell_v2")
    need = list(need) + ["mirror_x"]
    if lay is None:
        return None, name, need, ["mirror_x of %s" % m for m in missing]
    try:
        arms.mirror_x(lay)
        arms.bolts_by_pin_arms(lay)
    except ValueError as e:
        return None, name, need, ["mirror_x (%s)" % e]
    # Run 167: a capped set gets the 2+2 hole split (no mirrored cell
    # without it is under 480 s, 156).
    if cs["checker"].get("bay_time_cap_s") is not None:
        need.append("split_holes")
        if "split_holes" not in set(SHOWN if allowed is None else allowed):
            return None, name, need, ["split_holes"]
        try:
            split.split_holes(cs, lay)
        except ValueError as e:
            return None, name, need, ["split_holes (%s)" % e]
        # Two stages when shown and not refused (main() falls back to three
        # when the full check of two fails).
        if "split_two_stages" in set(SHOWN if allowed is None else allowed):
            split.two_stages(cs, lay)
            need.append("split_two_stages")
    return lay, name, need, []


def build_direct(cs, allowed=None, only=None):
    """build() without the mirror."""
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
    ap.add_argument("--no-check", action="store_true",
                    help="write no layout whose moves would need a full check")
    a = ap.parse_args(argv)
    with open(a.set, encoding="utf-8") as f:
        cs = json.load(f)
    os.makedirs(a.out, exist_ok=True)

    def sidecar(calls):
        with open(os.path.join(a.out, "generator.json"), "w", encoding="utf-8") as f:
            json.dump({"generator": "layout_gen/rover", "dollars": 0.0, "checker_calls": calls}, f)
            f.write("\n")

    sidecar(0)
    layout, template, used, missing = build(cs)
    if layout is None:
        print("generate.py: no layout: from %s the set needs moves not shown: %s"
              % (template, ", ".join(missing)), file=sys.stderr)
        return 1
    diffs = conform_rover.differences(cs, layout) + conform.tool_differences(layout)
    print("generate.py: from %s, moves %s" % (template, ", ".join(used) or "none"))
    for d in diffs:
        print("generate.py: still differs: " + d, file=sys.stderr)
    if diffs:
        return 1
    combo = combination(used)
    if combo:
        if a.no_check:
            print("generate.py: no layout: moves %s together are not checked (--no-check)"
                  % ", ".join(combo), file=sys.stderr)
            return 1
        ok, lines = full_check(cs, layout)
        sidecar(1)
        for line in lines:
            print("generate.py: " + line)
        if not ok and "split_two_stages" in used:
            # Run 167: two stages pass on a narrow window of the tube's
            # offset; three stages are the split as run 165 showed it.
            layout, template, used, missing = build(
                cs, allowed=[m for m in SHOWN if m != "split_two_stages"])
            print("generate.py: two stages fail: the split in three stages")
            ok, lines = (False, ["no layout: %s" % missing]) if layout is None \
                else full_check(cs, layout)
            sidecar(2)
            for line in lines:
                print("generate.py: " + line)
            combo = combination(used)
        if not ok:
            print("generate.py: no layout: moves %s together fail the check"
                  % ", ".join(combo), file=sys.stderr)
            return 1
    with open(os.path.join(a.out, "layout.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(layout, indent=2) + "\n")
    return 1 if diffs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
