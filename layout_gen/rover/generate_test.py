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
        if cs["id"] not in ANSWERED:
            check(lay is None and missing, "%s: an open set gets no layout" % cs["id"])
            continue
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


def test_cli():
    with tempfile.TemporaryDirectory() as d:
        for sid, code in (("rv_007", 0), ("rv_011", 1)):
            out = os.path.join(d, sid)
            p = subprocess.run([sys.executable, "-B", os.path.join(HERE, "generate.py"), "--set",
                                os.path.join(HERE, "..", "bench", "sets_1", sid + ".json"),
                                "--out", out], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True)
            check(p.returncode == code, "%s: exit %d, want %d: %s" % (sid, p.returncode, code, p.stderr))
            with open(os.path.join(out, "generator.json"), encoding="utf-8") as f:
                side = json.load(f)
            check(side["dollars"] == 0.0 and side["checker_calls"] == 0, "%s: sidecar" % sid)
            check(os.path.exists(os.path.join(out, "layout.json")) == (code == 0),
                  "%s: layout written iff answered" % sid)


def main():
    test_answered()
    test_moves()
    test_cli()
    for f in FAILURES:
        print("FAIL: " + f)
    print("generate_test.py: %d failures" % len(FAILURES))
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
