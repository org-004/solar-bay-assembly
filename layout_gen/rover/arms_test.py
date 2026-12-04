"""arms_test.py: run 156's moves without the checker.

- fewer_arms, no_kr20 (UR10e), mirror_x, pins +Y over the deck and modules +X
  each give, on rv_000 changed in that figure alone, a layout that conforms
  and changes what the move's docstring says.
- mirror_x twice is the identity on both templates.
- What the pinned checker does not hold (README.md, "What the checker does
  not hold here"): stowed things on one platform are not checked against
  each other in transit. The stowed pin arms' beams and their waiting tools
  stand 50 mm or more clear of the pin conveyors and nests on the deck, in
  every built public set and in each move alone.
"""

import copy
import glob
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "bench"))

import arms  # noqa: E402
import conform  # noqa: E402
import conform_rover  # noqa: E402
import generate  # noqa: E402

SETS = sorted(glob.glob(os.path.join(HERE, "..", "bench", "sets_1", "rv_*.json")))
FAILURES = []
STOWED_CLEAR_M = 0.05


def check(cond, what):
    if not cond:
        FAILURES.append(what)


def load(sid):
    with open(os.path.join(HERE, "..", "bench", "sets_1", sid + ".json"), encoding="utf-8") as f:
        return json.load(f)


def changed(**fields):
    cs = load("rv_000")
    for path, value in fields.items():
        d = cs
        keys = path.split("__")
        for k in keys[:-1]:
            d = d[k]
        d[keys[-1]] = value
    return cs


def built(cs, move, what):
    lay, _, used, missing = generate.build(cs, only="rover_cell_v2")
    check(lay is not None and move in used, "%s: %s not applied (%s)" % (what, move, missing))
    if lay is None:
        return {}
    diffs = conform_rover.differences(cs, lay) + conform.tool_differences(lay)
    check(not diffs, "%s: %s" % (what, diffs))
    return lay


def arm(lay, name):
    got = [a for a in lay.get("arms", []) if a["name"] == name]
    return got[0] if got else None


def stowed_boxes(lay):
    """(name, x_lo, x_hi, y_lo, y_hi) in plan of each pin arm's beam and
    waiting tools as stowed, and of each pin conveyor and nest standing on a
    platform's deck (not on the lane floor)."""
    out = []
    for a in lay.get("arms", []):
        if not a["name"].startswith("pin_arm") or "lane_floor" not in a:
            continue
        sx = a["lane_floor"]["transit_shift_m"][0]
        beam = a["track"]["beam"]
        bx, by = beam["pos"][0] + sx, beam["pos"][1]
        out.append(("%s beam" % a["name"], bx - beam["size"][0] / 2, bx + beam["size"][0] / 2,
                    by - beam["size"][1] / 2, by + beam["size"][1] / 2))
        if len(a["tools"]) < 2:
            continue
        yaw = math.radians(a["base_rpy_deg"][2])
        for t in a["tools"]:
            lx, ly = t["waits_at"][0], t["waits_at"][1]
            x = a["base_pos"][0] + sx + math.cos(yaw) * lx - math.sin(yaw) * ly
            y = a["stow_track"] + math.sin(yaw) * lx + math.cos(yaw) * ly
            h = max(t["wait_size"][0], t["wait_size"][1]) / 2
            out.append(("%s waiting %s" % (a["name"], t["name"]), x - h, x + h, y - h, y + h))
    for it in lay.get("items", []):
        if it["name"] != "pin_lane" or "lane_floor" in it:
            continue
        for b in it["boxes"]:
            out.append(("pin_lane %s" % b["name"], b["pos"][0] - b["size"][0] / 2,
                        b["pos"][0] + b["size"][0] / 2, b["pos"][1] - b["size"][1] / 2,
                        b["pos"][1] + b["size"][1] / 2))
    return out


def stowed_clear(lay, what):
    boxes = stowed_boxes(lay)
    arm_boxes = [b for b in boxes if not b[0].startswith("pin_lane")]
    lane = [b for b in boxes if b[0].startswith("pin_lane")]
    for a in arm_boxes:
        for b in lane:
            gap = max(b[1] - a[2], a[1] - b[2], b[3] - a[4], a[3] - b[4])
            check(gap >= STOWED_CLEAR_M - 1e-9, "%s: stowed %s %.3f m from %s (want %.2f)"
                  % (what, a[0], gap, b[0], STOWED_CLEAR_M))


def test_fewer_arms():
    lay = built(changed(arms__max_arms=3), "fewer_arms", "fewer arms")
    a = arm(lay, "pin_arm_a")
    check(len(lay.get("arms", [])) == 3 and arm(lay, "pin_arm_b") is None and a, "fewer arms: 3 arms")
    if a:
        t = a["track"]
        check((t["lo"], t["hi"]) == (-2.6, 2.6), "fewer arms: pin_arm_a's track over both")
        beam = t["beam"]
        check(abs(beam["pos"][1] - beam["size"][1] / 2 - (t["lo"] - 0.25)) < 1e-9 and
              abs(beam["pos"][1] + beam["size"][1] / 2 - (t["hi"] + 0.25)) < 1e-9,
              "fewer arms: the beam under the whole track")
        check(len(a["stops"]["pins_take"]) == 2, "fewer arms: both nests")
    check(all(w["arm"] != "pin_arm_b" for w in lay.get("work", [])), "fewer arms: no work for pin_arm_b")
    # With the magazines on platform a's deck (pins -X): the longer beam stows clear.
    lay = built(changed(arms__max_arms=3, ports__pin_magazines="-X"), "fewer_arms", "fewer arms, pins -X")
    stowed_clear(lay, "fewer arms, pins -X")
    _, _, _, missing = generate.build(changed(arms__max_arms=2))
    check(any(m.startswith("fewer_arms") for m in missing), "two arms: not built")


def test_no_kr20():
    models = ["kr210_r2700_2", "kr10_r1100_2", "ur10e"]
    lay = built(changed(arms__models=models), "no_kr20", "no KR 20")
    v2 = generate.load_template("rover_cell_v2")
    for n in ("pin_arm_a", "pin_arm_b"):
        a, b = arm(lay, n), arm(v2, n)
        check(a and a["model"] == "ur10e", "no KR 20: %s a UR10e" % n)
        if a:
            check(abs(a["base_pos"][0] - b["base_pos"][0] - arms.UR10E_PINS_IN_M) < 1e-9 and
                  abs(a["base_pos"][2] - b["base_pos"][2] - arms.UR10E_PINS_UP_M) < 1e-9,
                  "no KR 20: %s nearer and higher" % n)
            car = a["track"]["carriage"]
            top = a["track"]["beam"]["pos"][2] + a["track"]["beam"]["size"][2] / 2
            check(abs(a["base_pos"][2] + car["pos"][2] - car["size"][2] / 2 - top) < 1e-9,
                  "no KR 20: %s's carriage on its beam" % n)
    lay, _, _, missing = generate.build(changed(arms__models=["kr210_r2700_2", "kr10_r1100_2"]))
    check(lay is None and any(x.startswith("no_kr20 (") for x in missing),
          "no KR 20 without a UR10e: not built")
    lay, _, _, missing = generate.build(changed(arms__models=["kr210_r2700_2"]))
    check(lay is None and missing, "KR 210s only: not built")


def same(a, b):
    """Equal, numbers to 1e-9 (an int and its float are the same)."""
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) < 1e-9
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


def test_mirror():
    for name in generate.TEMPLATES:
        lay = generate.load_template(name)
        twice = copy.deepcopy(lay)
        arms.mirror_x(twice)
        arms.mirror_x(twice)
        check(same(twice, lay), "%s: mirror_x twice is the identity" % name)
    for field, side in (("pin_magazines", "+X"), ("rails", "-X"), ("modules", "-X")):
        cs = changed(**{"ports__" + field: side})
        lay = built(cs, "mirror_x", "%s %s" % (field, side))
        check(len(lay.get("arms", [])) == 3 and arm(lay, "bolt_arm") is None,
              "%s %s: three arms, no bolt arm" % (field, side))
        bolts = sorted(int(p) for w in lay.get("work", []) if w["kind"] == "strap_bolt"
                       for p in w["points"].split(","))
        check(bolts == list(range(10)), "%s %s: every strap bolt once" % (field, side))
        m = arm(lay, "module_arm")
        check(m and m["base_pos"][0] < 0 and m["rack"] == "a",
              "%s %s: the module arm on platform a" % (field, side))
        stowed_clear(lay, "%s %s" % (field, side))


def test_deck_pins_and_modules_x():
    lay = built(changed(ports__bays_out="+Y"), "pins_port +Y deck", "pins +Y deck")
    check(not any("lane_floor" in i for i in lay.get("items", []) if i["name"] == "pin_lane"),
          "pins +Y deck: no lane-floor pin lane")
    stowed_clear(lay, "pins +Y deck")
    lay = built(changed(ports__modules="+X"), "modules_port +X", "modules +X")
    p = lay.get("pallets", [{}])[0]
    check(p.get("yaw_deg") == -90.0 and p.get("base_height") == 1.0, "modules +X: the pallet")
    _, _, used, _ = generate.build(changed(ports__modules="+X", ports__rails="+X"))
    check("rails_port +X beside modules" in used, "modules +X with rails +X: run 164's move")


def test_public_stowed():
    """Every public set the generator builds: stowed things clear."""
    for path in SETS:
        with open(path, encoding="utf-8") as f:
            cs = json.load(f)
        lay = generate.build(cs)[0]
        if lay is not None:
            stowed_clear(lay, cs["id"])


def main():
    test_fewer_arms()
    test_no_kr20()
    test_mirror()
    test_deck_pins_and_modules_x()
    test_public_stowed()
    for f in FAILURES:
        print("FAIL: " + f)
    print("arms_test.py: %d failures" % len(FAILURES))
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
