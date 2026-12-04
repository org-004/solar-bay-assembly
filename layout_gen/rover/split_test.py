"""split_test.py: run 167's 2+2 hole split without the checker.

- rv_025 (three arms, cap 450 s, rails -X: the mirrored cell) gets the
  split: every hole of every module once per kind, 4m+0 and 4m+1 by
  pin_arm_a, 4m+2 and 4m+3 by pin_arm_b; every strap bolt by pin_arm_a;
  pin_arm_b on the -X lane floor with its pin tool alone; the layout
  conforms to the set.
- Mirrored sets without a cap (rv_012, rv_027) keep run 156's cell.
- A capped mirrored set whose pins are on platform b's deck (rv_027 given a
  cap) gets no layout: pin_arm_b on -X reaches no magazine there.
- What the pinned checker does not hold (stowed things on one platform are
  not checked against each other): pin_arm_b stowed on platform a, its beam
  and carriage, stands at least the set's clearance and 50 mm in plan from
  every other thing stowed there (the module arm's beam and carriage), in
  every public set the generator builds with the split. (Main's checker's
  "stowed_apart" row measured 0.100 m on rv_025, links included; run
  165's transit shift gave -0.011 m.)
"""

import copy
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "bench"))

import arms_test  # noqa: E402
import conform  # noqa: E402
import conform_rover  # noqa: E402
import generate  # noqa: E402
import split  # noqa: E402

FAILURES = arms_test.FAILURES
check, load, arm = arms_test.check, arms_test.load, arms_test.arm
CLEAR_M = 0.05


def points(spec, n):
    if spec == "all":
        return list(range(n))
    out = []
    for part in spec.split(","):
        lo, _, hi = part.partition("-")
        out += list(range(int(lo), int(hi or lo) + 1))
    return out


def plan(size, pos, yaw_deg=0.0):
    """(x_lo, x_hi, y_lo, y_hi) of a box turned by a multiple of 90 deg."""
    sx, sy = size[0], size[1]
    if abs(math.sin(math.radians(yaw_deg))) > 0.5:
        sx, sy = sy, sx
    return (pos[0] - sx / 2, pos[0] + sx / 2, pos[1] - sy / 2, pos[1] + sy / 2)


def gap(a, b):
    return max(b[0] - a[1], a[0] - b[1], b[2] - a[3], a[2] - b[3])


def stowed(lay, rack):
    """{thing: [plan boxes]} of what stands on `rack` in transit: each arm's
    beam and its carriage at stow_track, each stock and travelling item."""
    out = {}
    for a in lay["arms"]:
        if a.get("rack") != rack:
            continue
        sx, sy = (a["lane_floor"]["transit_shift_m"][:2] if "lane_floor" in a else (0.0, 0.0))
        t = a["track"]
        d = t["direction"]
        base = [a["base_pos"][0] + d[0] * a["stow_track"] + sx,
                a["base_pos"][1] + d[1] * a["stow_track"] + sy]
        beam = plan(t["beam"]["size"], [t["beam"]["pos"][0] + sx, t["beam"]["pos"][1] + sy])
        carriage = plan(t["carriage"]["size"], base, a["base_rpy_deg"][2])
        out["arm " + a["name"]] = [beam, carriage]
    for it in lay.get("stocks", []) + lay.get("items", []):
        if it.get("rack") != rack or it.get("outside") or not it.get("travels_inside", True):
            continue
        sx, sy = (it["lane_floor"]["transit_shift_m"][:2] if "lane_floor" in it else (0.0, 0.0))
        out[it["name"]] = [plan(b["size"], [b["pos"][0] + sx, b["pos"][1] + sy])
                           for b in it.get("boxes", [])]
    return out


def pin_arm_b_clear(cs, lay, what):
    b = arm(lay, "pin_arm_b")
    things = stowed(lay, b["rack"])
    mine = things.pop("arm pin_arm_b")
    need = max(cs["margins"]["clearance_m"], CLEAR_M)
    check(things, "%s: pin_arm_b stowed alone on its platform" % what)
    for name, boxes in things.items():
        g = min(gap(p, q) for p in mine for q in boxes) if boxes else 1.0
        check(g >= need - 1e-9, "%s: pin_arm_b stowed %.3f m in plan from %s (need %.3f)"
              % (what, g, name, need))
    return min(min(gap(p, q) for p in mine for q in boxes) for boxes in things.values() if boxes)


THREE = [m for m in generate.SHOWN if m != "split_two_stages"]


def test_rv_025(allowed=None):
    cs = load("rv_025")
    lay, _, used, missing = generate.build_mirrored(cs, allowed=allowed)
    check(lay is not None and "split_holes" in used, "rv_025: split_holes applied (%s)" % missing)
    if lay is None:
        return
    two = allowed is None
    check(("split_two_stages" in used) == two, "rv_025: two stages iff shown (%s)" % used)
    stages = lay["staging"]["stages"]
    check(len(stages) == (2 if two else 3), "rv_025: %d stages" % len(stages))
    for kind in ("rails", "modules"):
        got = sorted(p for s in stages for p in points(s[kind], 10 if kind == "rails" else 9))
        check(got == list(range(10 if kind == "rails" else 9)), "rv_025: every %s once" % kind)
    for n in ("pin_arm_a", "pin_arm_b"):
        t = arm(lay, n)["track"]
        check(t["beam"]["size"][1] <= 6.058 + 1e-9, "rv_025: %s's beam fits a platform" % n)
        for k in ("wait_track", "stow_track"):
            check(t["lo"] - 1e-9 <= arm(lay, n)[k] <= t["hi"] + 1e-9, "rv_025: %s %s" % (n, k))
    check(not conform_rover.differences(cs, lay) + conform.tool_differences(lay),
          "rv_025: conforms")
    n = cs["bay"]["pins"]
    for kind in split.HOLE_KINDS:
        got = {}
        for w in lay["work"]:
            if w["kind"] == kind:
                for p in points(w["points"], n):
                    got.setdefault(p, []).append(w["arm"])
        check(sorted(got) == list(range(n)), "rv_025: %s covers every hole" % kind)
        for h, who in got.items():
            want = "pin_arm_a" if h % 4 in (0, 1) else "pin_arm_b"
            check(who == [want], "rv_025: %s hole %d by %s, want %s" % (kind, h, who, want))
    bolts = [w for w in lay["work"] if w["kind"] == "strap_bolt"]
    check([(w["arm"], w["points"]) for w in bolts] == [("pin_arm_a", "all")],
          "rv_025: every strap bolt by pin_arm_a (%s)" % [(w["arm"], w["points"]) for w in bolts])
    a, b = arm(lay, "pin_arm_a"), arm(lay, "pin_arm_b")
    check(a["base_pos"][0] > 0 > b["base_pos"][0], "rv_025: pin arms on +X and -X")
    check([t["name"] for t in b["tools"]] == ["pin_tool"], "rv_025: pin_arm_b's pin tool alone")
    check(abs(b["base_pos"][0] + 1.11) < 1e-9, "rv_025: pin_arm_b at run 165's x -1.11")
    for t in (a["track"], b["track"]):
        check(t["beam"]["size"][1] >= t["hi"] - t["lo"] + 0.5 - 1e-9, "rv_025: beams cover the tracks")
    picks = {s["name"]: s["pick_pos"] for s in lay["stocks"] if s.get("part") == "pin magazine"}
    lane = [i for i in lay["items"] if i["name"] == "pin_lane"][0]
    nests = [bx["pos"][:2] for bx in lane["boxes"] if bx["name"].startswith("nest")]
    for name, p in picks.items():
        check(any(abs(p[0] - q[0]) < 1e-9 and abs(p[1] - q[1]) < 1e-9 for q in nests),
              "rv_025: %s's pick is on a nest of the pin lane" % name)
    g = pin_arm_b_clear(cs, lay, "rv_025")
    check(abs(g - split.STOW_GAP_M) < 1e-6, "rv_025: stowed %.3f m from the module arm" % g)


def test_uncapped_and_refused():
    for sid in ("rv_012", "rv_027"):
        cs = load(sid)
        lay, _, used, _ = generate.build(cs)
        check(lay is not None and "mirror_x" in used and "split_holes" not in used,
              "%s: run 156's mirrored cell kept (%s)" % (sid, used))
    cs = load("rv_027")
    cs["checker"]["bay_time_cap_s"] = 450.0
    check(generate.build(cs)[0] is None, "rv_027 capped: no layout")
    lay, _, used, missing = generate.build_mirrored(cs)
    check(lay is None and any(m.startswith("split_holes (") for m in missing),
          "rv_027 capped (pins on platform b's deck): no layout (%s)" % missing)
    cs = copy.deepcopy(load("rv_025"))
    check(generate.build(cs, allowed=[m for m in generate.SHOWN if m != "split_holes"])[0]
          is None, "rv_025 without the move: no layout")
    lay, _, used, missing = generate.build_mirrored(cs, allowed=[m for m in generate.SHOWN
                                                        if m != "split_holes"])
    check(lay is None and missing == ["split_holes"], "rv_025 without the move: %s" % missing)


def test_public():
    for path in arms_test.SETS:
        cs = load(os.path.basename(path)[:-5])
        lay, _, used, _ = generate.build(cs)
        if lay is not None and "split_holes" in used:
            pin_arm_b_clear(cs, lay, cs["id"])
            pin_arm_b_clear(cs, generate.build_mirrored(cs, THREE)[0], cs["id"] + " (3 stages)")


def test_fallback():
    """Two stages failing their full check, generate.py checks three."""
    import tempfile  # noqa: PLC0415
    saved = generate.full_check
    calls = []

    def stub(cs, lay):
        calls.append(len(lay["staging"]["stages"]))
        return len(calls) > 1, ["stub"]
    try:
        generate.full_check = stub
        with tempfile.TemporaryDirectory() as d:
            code = generate.main(["--set", os.path.join(os.path.dirname(arms_test.SETS[0]),
                                                        "rv_025.json"), "--out", d])
            check(code == 0 and calls == [2, 3], "rv_025: fallback to three stages (%s)" % calls)
            with open(os.path.join(d, "generator.json"), encoding="utf-8") as f:
                check(json.load(f)["checker_calls"] == 2, "rv_025: two checker calls")
            with open(os.path.join(d, "layout.json"), encoding="utf-8") as f:
                check(len(json.load(f)["staging"]["stages"]) == 3, "rv_025: three stages written")
    finally:
        generate.full_check = saved


def main():
    test_rv_025()
    test_rv_025(THREE)
    test_fallback()
    test_uncapped_and_refused()
    test_public()
    for f in FAILURES:
        print("FAIL: " + f)
    print("split_test.py: %d failures" % len(FAILURES))
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
