r"""survey_1.py: R4 of run 133, the constraint-set/1 sets against the rover layouts.

    python3 layout_gen/bench/survey_1.py [--sets SET.json ...] [--run RUN_DIR] [--out DIR]

For each set (default: the drawn public sets of sets_1/): which committed
rover layouts (rover_cell/layouts/rover_cell_*.json, with the witness generator's repair
of the gripper's cups) conform to it as they stand, and of those, which pass:
a conforming layout is judged on the checker's report of its anchor's witness
run (RUN_DIR/<anchor>/report.json of `harness.py run --sets anchors`), with
the set's own limits (the bay-time cap) applied; without a report it is
"conforms, unchecked". For a set no layout answers: the moves a
generator needs from the nearest anchor witness (the one needing fewest), as
MOVES names them. Then the moves ranked by how many sets each blocks.

Writes DIR/survey_1.tsv and DIR/moves_1.tsv when --out is given; prints both.
"""

import argparse
import glob
import json
import os
import sys

import conform
import conform_rover
import draw_1
import harness

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))

# Each move a set may need from a witness, keyed; what it is.
MOVES = {
    "lane_wider": "set the platforms down at a wider lane (4.0 or 4.2 m): platform-borne arms, "
                  "pallet and rails move out with them",
    "misalign_more": "hold every row with platform b 50 mm along Y (the witnesses: 25 mm)",
    "restate_misalign": "state misalign 0 (looser than the witnesses' 25 mm) and check again",
    "restate_end_frames": "state end frames dropped and check again",
    "clearance_more": "clearance 20 or 25 mm: re-space tools, carriages and nests (witnesses 15 mm)",
    "restate_clearance": "state clearance 10 mm (looser than 15 mm) and check again",
    "joint_margin_more": "joint margin 8 or 10 deg: poses within the narrower joint ranges",
    "no_kr20": "pin arms of another model (the set has no kr20_r1810_2)",
    "no_kr10": "a bolt arm of another model (the set has no kr10_r1100_2)",
    "max_arms": "fewer arms than the witness (rover_cell_v2_ma2's second module arm)",
    "three_arms": "three arms: one pin arm for all 36 holes, or pins and bolts on one arm",
    "tube_lower": "the tube's axis at 1.45 to 1.75 m (the witnesses' 1.85 m): every arm's "
                  "heights and the rover's cradles",
    "tubes_minus_y": "tubes in at -Y: the rover takes the tube beyond the -Y end",
    "bays_plus_y": "bays out at +Y: the rover leaves the bay beyond the +Y end",
    "modules_port": "the module pallet on another side (the witnesses: -Y)",
    "rails_port": "the rail rack on another side (the witnesses: +Y)",
    "pins_port": "the pin magazines' feed on another side (the witnesses: +Y)",
    "drop_order": "no `order` field (the set does not allow it)",
    "drop_one_posture": "no one_posture_per_module on the pin arms (the set does not allow it)",
    "bay_time_cap": "a bay time at or under the set's cap (time model)",
}


def moves_from(cs, witness, bay_time_s=None):
    """The MOVES keys that take the witness layout to the set, in MOVES order."""
    c = conform_rover.conditions_of(witness)
    b, wb = cs["base"], c["base"]
    need = set()
    if any(not conform._eq(b[k], wb[k]) for k in ("lane_m", "lane_lo_m", "lane_hi_m")):  # noqa: SLF001
        need.add("lane_wider")
    if b["misalign_m"] > wb["misalign_m"] + 1e-9:
        need.add("misalign_more")
    elif b["misalign_m"] < wb["misalign_m"] - 1e-9:
        need.add("restate_misalign")
    if b["end_frames"] != wb["end_frames"]:
        need.add("restate_end_frames")
    m, wm = cs["margins"], c["margins"]
    if m["clearance_m"] > wm["clearance_m"] + 1e-9:
        need.add("clearance_more")
    elif m["clearance_m"] < wm["clearance_m"] - 1e-9:
        need.add("restate_clearance")
    if m["joint_margin_deg"] > wm["joint_margin_deg"] + 1e-9:
        need.add("joint_margin_more")
    models = cs["arms"]["models"]
    if "kr20_r1810_2" in c["models"] and "kr20_r1810_2" not in models:
        need.add("no_kr20")
    if "kr10_r1100_2" in c["models"] and "kr10_r1100_2" not in models:
        need.add("no_kr10")
    if cs["arms"]["max_arms"] < c["max_arms"]:
        need.add("three_arms" if cs["arms"]["max_arms"] <= 3 else "max_arms")
    z = cs["tube"]["axis_z_m"]
    if z is not None and not z[0] - 1e-9 <= witness["tube"]["axis_z"] <= z[1] + 1e-9:
        need.add("tube_lower")
    p, wp = cs["ports"], c["ports"]
    for field, key in (("tubes_in", "tubes_minus_y"), ("bays_out", "bays_plus_y"),
                       ("modules", "modules_port"), ("rails", "rails_port"),
                       ("pin_magazines", "pins_port")):
        if p[field] != wp[field]:
            need.add(key)
    if "order" in c["options"] and "order" not in cs["options"]:
        need.add("drop_order")
    if "one_posture_per_module" in c["options"] and "one_posture_per_module" not in cs["options"]:
        need.add("drop_one_posture")
    cap = cs["checker"]["bay_time_cap_s"]
    if cap is not None and (bay_time_s is None or bay_time_s > cap):
        need.add("bay_time_cap")
    return [k for k in MOVES if k in need]


def rover_layouts(root):
    names = sorted(os.path.basename(p)[:-5] for p in
                   glob.glob(os.path.join(root, "rover_cell", "layouts", "rover_cell_*.json")))
    out = {}
    for n in names:
        lay = draw_1.load_layout(root, n)
        conform.reach_working_points(lay)
        out[n] = lay
    return out


def reports_of(run_dir):
    """{witness layout: (report, valid)} from an anchors' witness run of the harness."""
    out = {}
    if not run_dir:
        return out
    with open(draw_1.WITNESSES, encoding="utf-8") as f:
        witnesses = json.load(f)["sets"]
    for sid, w in witnesses.items():
        path = os.path.join(run_dir, sid, "report.json")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                file = json.load(f)
            out[w["layout"]] = file["report"]
    return out


def survey(sets, layouts, reports):
    """(rows, ranking): one row per set, and [(move, sets it blocks, set ids)]."""
    rows, blocks = [], {}
    for cs in sets:
        conforming = [n for n, lay in layouts.items()
                      if not conform_rover.differences(cs, lay) and not conform.tool_differences(lay)]
        answered, unchecked = [], []
        for n in conforming:
            rep = reports.get(n)
            if rep is None:
                unchecked.append(n)
            elif rep.get("pass") and not conform_rover.report_differences(cs, rep):
                answered.append(n)
        best = None
        for n in draw_1.ANCHORS:
            bay = (reports.get(n) or {}).get("bay_time_s")
            got = moves_from(cs, layouts[n], bay)
            if best is None or len(got) < len(best[1]):
                best = (n, got)
        status = "answered" if answered else ("unchecked" if unchecked else "open")
        if status == "open":
            for k in best[1]:
                blocks.setdefault(k, []).append(cs["id"])
        rows.append({"set": cs["id"], "tier": draw_1.tier_of(cs["id"]), "status": status,
                     "answered_by": ",".join(answered or unchecked) or "-",
                     "nearest": best[0], "moves": ",".join(best[1]) or "-"})
    ranking = sorted(blocks.items(), key=lambda kv: (-len(kv[1]), list(MOVES).index(kv[0])))
    return rows, [(k, len(v), v) for k, v in ranking]


def text(rows, ranking):
    a = ["set\ttier\tstatus\tanswered_by\tnearest\tmoves"]
    a += ["\t".join(r[k] for k in ("set", "tier", "status", "answered_by", "nearest", "moves"))
          for r in rows]
    b = ["move\tsets_blocked\tsets\twhat"]
    b += ["%s\t%d\t%s\t%s" % (k, n, ",".join(ids), MOVES[k])
          for k, n, ids in ranking]
    return "\n".join(a) + "\n", "\n".join(b) + "\n"


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--sets", nargs="+", default=None, help="set files (default: the drawn /1 sets)")
    ap.add_argument("--run", default=None, help="the anchors' witness run of harness.py")
    ap.add_argument("--root", default=ROOT)
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    sets = [cs for cs, _ in harness.load_sets(a.sets or ["drawn"], None, None)]
    rows, ranking = survey(sets, rover_layouts(a.root), reports_of(a.run))
    s, m = text(rows, ranking)
    if a.out:
        os.makedirs(a.out, exist_ok=True)
        for name, body in (("survey_1.tsv", s), ("moves_1.tsv", m)):
            with open(os.path.join(a.out, name), "w", encoding="utf-8") as f:
                f.write(body)
    print(s + "\n" + m, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
