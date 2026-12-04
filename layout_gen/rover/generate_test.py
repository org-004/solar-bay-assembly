"""generate_test.py: the /1 generator without the checker (run 137, R1).

- Every anchor and loose set of sets_1/ gets a layout that keeps every figure
  the set fixes (conform_rover.differences, conform.tool_differences), and the
  same layout when the set's id is changed (it never reads the id).
- Each move shown by a full check (README.md, "Moves") gives, on rv_000
  changed in that figure alone, a layout that conforms, and changes what its
  docstring says.
- Each nominal and tight set gets no layout, and the moves it lacks.
"""

import copy
import glob
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "bench"))

import conform  # noqa: E402
import conform_rover  # noqa: E402
import generate  # noqa: E402
import moves  # noqa: E402

SETS = sorted(glob.glob(os.path.join(HERE, "..", "bench", "sets_1", "rv_*.json")))
ANSWERED = ["rv_%03d" % i for i in range(11)]  # 2 anchors and 9 loose (run 133's survey)
# Sets whose moves are all shown but which need more than restatements: the
# generator builds them and full-checks the combination before writing (run 150).
COMBINED = ["rv_011", "rv_015", "rv_019",
            "rv_012", "rv_013", "rv_025", "rv_027",  # run 156 (rv_025 answered by run 167's split)
            "rv_014", "rv_016", "rv_018", "rv_029"]  # run 164 (rv_029 over its cap: refused)
FAILURES = []


def check(cond, what):
    if not cond:
        FAILURES.append(what)


def load(sid):
    with open(os.path.join(HERE, "..", "bench", "sets_1", sid + ".json"), encoding="utf-8") as f:
        return json.load(f)


def conforms(cs, lay, what):
    diffs = conform_rover.differences(cs, lay) + conform.tool_differences(lay)
    check(not diffs, "%s: %s" % (what, diffs))


def test_answered():
    check(len(SETS) == 30, "30 public sets, found %d" % len(SETS))
    for path in SETS:
        with open(path, encoding="utf-8") as f:
            cs = json.load(f)
        lay, template, used, missing = generate.build(cs)
        if cs["id"] not in ANSWERED + COMBINED:
            check(lay is None and missing, "%s: an open set gets no layout" % cs["id"])
            continue
        if cs["id"] in COMBINED:
            check(lay is not None and generate.combination(used),
                  "%s: built, with moves to check together (%s)" % (cs["id"], missing))
        else:
            check(not generate.combination(used), "%s: restatements only" % cs["id"])
        check(lay is not None, "%s: no layout (%s)" % (cs["id"], missing))
        if lay is None:
            continue
        conforms(cs, lay, cs["id"])
        other = copy.deepcopy(cs)
        other["id"] = "rh_999"
        check(generate.build(other)[0] == lay, "%s: the layout depends on the set's id" % cs["id"])
    # The anchors: their witnesses as they stand.
    check(generate.build(load("rv_000"))[1:3] == ("rover_cell_v2", []), "rv_000: v2 unchanged")
    check(generate.build(load("rv_001"))[1:3] == ("rover_cell_v2_ma2", []), "rv_001: v2_ma2 unchanged")


def changed(**fields):
    cs = load("rv_000")
    for path, value in fields.items():
        d = cs
        keys = path.split("__")
        for k in keys[:-1]:
            d = d[k]
        d[keys[-1]] = value
    return cs


def shown(cs, move):
    lay, template, used, missing = generate.build(cs, allowed=set(generate.SHOWN) | {move},
                                                  only="rover_cell_v2")
    check(lay is not None and move in used, "%s: not applied (%s)" % (move, missing))
    if lay is not None:
        conforms(cs, lay, move)
    return lay or {}


def test_moves():
    v2 = generate.load_template("rover_cell_v2")
    for deg in (8.0, 10.0):
        lay = shown(changed(margins__joint_margin_deg=deg), "joint_margin_more")
        for a in lay.get("arms", []):
            lo, hi = moves.JOINT_LO[a["model"]], moves.JOINT_HI[a["model"]]
            check(all(lo[i] + deg < q < hi[i] - deg for i, q in enumerate(a["wait_joints_deg"])),
                  "joint margin %s: %s's wait pose within the margin" % (deg, a["name"]))
    for c in (0.02, 0.025):
        lay = shown(changed(margins__clearance_m=c), "clearance_more")
        noses = [t["boxes"][-1]["size"] for a in lay.get("arms", []) for t in a["tools"]
                 if t["name"] == "pin_tool"]
        check(noses == [[0.007, 0.007, 0.125]] * 2, "clearance %s: the 7 mm nose" % c)
    lay = shown(changed(ports__rails="+X"), "rails_port +X")
    stock = [t for t in lay.get("stocks", []) if t["name"] == "rails"]
    check(stock and stock[0]["pick_pos"][0] > 1.9 + 2.438, "rails +X: the rack beyond platform b")
    lay = shown(changed(ports__pin_magazines="-X"), "pins_port -X")
    check(not any("lane_floor" in i for i in lay.get("items", [])), "pins -X: no lane-floor pin lane")
    # The stowed pin arms' beams clear the nests on platform a (no checker row holds it).
    for a in lay.get("arms", []):
        if a["name"].startswith("pin_arm"):
            beam = a["track"]["beam"]
            x = beam["pos"][0] + a["lane_floor"]["transit_shift_m"][0]
            nest_hi = moves.PIN_NEST_X + 0.07
            check(x - beam["size"][0] / 2.0 > nest_hi + 0.05,
                  "pins -X: %s's beam stows 50 mm or more clear of the nests" % a["name"])
    # Moves change only what they name: v2's tube, rover and work are kept.
    for k in ("tube", "rover", "work", "staging"):
        check(lay.get(k) == v2[k], "pins -X: %s unchanged" % k)


def test_lane_and_tube():
    """Run 150's moves: the lane at 4.0 m and the tube lowered, each alone."""
    v2 = generate.load_template("rover_cell_v2")
    lay = shown(changed(base__lane_m=4.0, base__lane_lo_m=3.95, base__lane_hi_m=4.05),
                "lane_wider 4.0")
    arm = [a for a in lay.get("arms", []) if a["name"] == "module_arm"]
    v2_arm = [a for a in v2["arms"] if a["name"] == "module_arm"][0]
    check(arm and abs(arm[0]["base_pos"][0] - v2_arm["base_pos"][0] - 0.1) < 1e-9,
          "lane 4.0: the module arm 0.1 m out with platform b")
    check(arm and arm[0]["stops"]["module_set"]
          == [round(y + moves.MODULE_SET_SHIFT, 6) for y in v2_arm["stops"]["module_set"]],
          "lane 4.0: every module_set stop shifted")
    check(arm and arm[0]["stops"]["rail_set"][-1] == moves.RAIL_9_STOP, "lane 4.0: rail 9's stop")
    check([r["approach_m"] for r in lay.get("approaches", []) if r["kind"] == "module_set"]
          == [moves.MODULE_SET_APPROACH_M], "lane 4.0: module_set approach")
    lay = shown(changed(base__lane_m=4.2, base__lane_lo_m=4.15, base__lane_hi_m=4.25),
                "lane_wider 4.2")
    arm = [a for a in lay.get("arms", []) if a["name"] == "module_arm"]
    check(lay.get("tube", {}).get("axis_z") == moves.WIDE_LANE_TUBE_Z, "lane 4.2: the tube at 1.6 m")
    check(arm and abs(arm[0]["base_pos"][2] - v2_arm["base_pos"][2] - 0.02) < 1e-9,
          "lane 4.2: the module arm kept at its height (+0.02 m)")
    _, _, _, missing = generate.build(
        changed(base__lane_m=4.2, base__lane_lo_m=4.15, base__lane_hi_m=4.25,
                tube__axis_z_m=[1.75, 2.05]))
    check(any(m.startswith("lane_wider 4.2 (") for m in missing),
          "lane 4.2 with the tube above 1.6 m is not built: %s" % missing)
    lay = shown(changed(tube__axis_z_m=[1.45, 1.75]), "tube_height")
    check(lay.get("tube", {}).get("axis_z") == 1.75, "tube 1.75 m")
    for a, b in zip(lay.get("arms", []), v2["arms"]):
        check(abs(a["base_pos"][2] - b["base_pos"][2] + 0.1) < 1e-9, "tube: %s 0.1 m lower" % a["name"])
        beam, b0 = a["track"]["beam"], b["track"]["beam"]
        check(abs((beam["pos"][2] - beam["size"][2] / 2) - (b0["pos"][2] - b0["size"][2] / 2)) < 1e-9,
              "tube: %s's beam stands where it stood" % a["name"])
    # rv_011 (lane 4.0, pins -X, tube 1.75 and more, together): the stowed
    # pin arms' beams still clear the nests on platform a (no checker row).
    lay = generate.build(load("rv_011"))[0] or {}
    nest = [b for i in lay.get("items", []) if i["name"] == "pin_lane" for b in i["boxes"]
            if b["name"].startswith("nest")]
    for a in lay.get("arms", []):
        if a["name"].startswith("pin_arm"):
            beam = a["track"]["beam"]
            x = beam["pos"][0] + a["lane_floor"]["transit_shift_m"][0]
            nest_hi = max(b["pos"][0] + b["size"][0] / 2 for b in nest)
            check(x - beam["size"][0] / 2.0 > nest_hi + 0.05,
                  "rv_011: %s's beam stows 50 mm or more clear of the nests" % a["name"])


def test_kr20_bolt_arm():
    """Run 150: a set without a KR 10 or a UR10e gets a KR 20 bolt arm, its
    base 0.5 m lower, its carriage on its beam."""
    lay = shown(changed(arms__models=["kr210_r2700_2", "kr20_r1810_2"]), "no_kr10 kr20")
    bolt = [a for a in lay.get("arms", []) if a["name"] == "bolt_arm"]
    check(bolt and bolt[0]["model"] == "kr20_r1810_2", "kr20: the bolt arm a KR 20")
    if bolt:
        b = bolt[0]
        car = b["track"]["carriage"]
        beam_top = b["track"]["beam"]["pos"][2] + b["track"]["beam"]["size"][2] / 2.0
        check(abs(b["base_pos"][2] + car["pos"][2] - car["size"][2] / 2.0 - beam_top) < 1e-9,
              "kr20: the carriage on the beam's top")
        check(b["base_pos"][2] == moves.KR20_BOLT_ARM_Z, "kr20: the base at 0.35 m")
    _, _, _, missing = generate.build(changed(arms__models=["kr210_r2700_2"]))
    check(any(m.startswith("no_kr10") for m in missing), "no KR 10, UR10e or KR 20: not built")


def test_combination_is_checked():
    """A set needing more than restatements gets a layout only when the full
    check of the whole combination passes; the sidecar counts the call."""
    path = os.path.join(HERE, "..", "bench", "sets_1", "rv_011.json")
    saved = generate.full_check
    try:
        for ok, code in ((False, 1), (True, 0)):
            generate.full_check = lambda cs, lay, ok=ok: (ok, ["stub"])
            with tempfile.TemporaryDirectory() as d:
                check(generate.main(["--set", path, "--out", d]) == code, "rv_011: exit %d" % code)
                with open(os.path.join(d, "generator.json"), encoding="utf-8") as f:
                    check(json.load(f)["checker_calls"] == 1, "rv_011: one checker call")
                check(os.path.exists(os.path.join(d, "layout.json")) == ok,
                      "rv_011: layout written iff the check passes")
    finally:
        generate.full_check = saved


def test_cli():
    with tempfile.TemporaryDirectory() as d:
        for sid, code in (("rv_007", 0), ("rv_011", 1), ("rv_012", 1)):
            out = os.path.join(d, sid)
            p = subprocess.run([sys.executable, "-B", os.path.join(HERE, "generate.py"), "--set",
                                os.path.join(HERE, "..", "bench", "sets_1", sid + ".json"),
                                "--out", out, "--no-check"], stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, text=True)
            check(p.returncode == code, "%s: exit %d, want %d: %s" % (sid, p.returncode, code, p.stderr))
            with open(os.path.join(out, "generator.json"), encoding="utf-8") as f:
                side = json.load(f)
            check(side["dollars"] == 0.0 and side["checker_calls"] == 0, "%s: sidecar" % sid)
            check(os.path.exists(os.path.join(out, "layout.json")) == (code == 0),
                  "%s: layout written iff answered" % sid)


def main():
    test_answered()
    test_moves()
    test_lane_and_tube()
    test_kr20_bolt_arm()
    test_combination_is_checked()
    test_cli()
    for f in FAILURES:
        print("FAIL: " + f)
    print("generate_test.py: %d failures" % len(FAILURES))
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
