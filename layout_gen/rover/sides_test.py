"""sides_test.py: run 164's side moves without the checker (README.md, "Moves (run 164)").

- Each move gives, on rv_000 changed in those port figures alone, a layout
  that conforms, names the move, and changes what its docstring says.
- What the pinned checker does not hold: stowed things on one platform are
  not checked against each other in transit. The rail rack on platform b's
  deck stands 50 mm or more clear (in plan) of every arm's beam stowed on
  that platform, in each move alone and in every public set the generator
  builds; the pin conveyors and nests of pins -Y over the deck stand clear
  of the stowed pin arms (arms_test.stowed_clear).
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "bench"))

import arms_test  # noqa: E402
import generate  # noqa: E402
import moves  # noqa: E402
import sides  # noqa: E402

FAILURES = arms_test.FAILURES
check, changed, built, arm = arms_test.check, arms_test.changed, arms_test.built, arms_test.arm
CLEAR_M = 0.05


def plan(box):
    return (box["pos"][0] - box["size"][0] / 2, box["pos"][0] + box["size"][0] / 2,
            box["pos"][1] - box["size"][1] / 2, box["pos"][1] + box["size"][1] / 2)


def gap(a, b):
    return max(b[0] - a[1], a[0] - b[1], b[2] - a[3], a[2] - b[3])


def stowed_beams(lay, rack):
    """(name, plan box) of each arm's beam as it stands in transit on `rack`."""
    out = []
    for a in lay.get("arms", []):
        if a.get("rack") != rack:
            continue
        lo = plan(a["track"]["beam"])
        if "lane_floor" in a:
            sx, sy = a["lane_floor"]["transit_shift_m"][:2]
            lo = (lo[0] + sx, lo[1] + sx, lo[2] + sy, lo[3] + sy)
        out.append((a["name"], lo))
    return out


def rack_clear(lay, what):
    stock = [t for t in lay.get("stocks", []) if t["name"] == "rails"]
    if not stock or stock[0].get("outside", True):
        return
    r = plan(stock[0]["boxes"][0])
    for name, b in stowed_beams(lay, stock[0]["rack"]):
        check(gap(r, b) >= CLEAR_M - 1e-9, "%s: the deck rail rack %.3f m from %s's stowed beam"
              % (what, gap(r, b), name))


def zones(lay):
    return {q["crosses"]: plan(q["zone"]) for q in lay.get("ports", [])}


def test_rails_deck():
    for side, fields in (("+Y", {"ports__modules": "+Y"}), ("-Y", {"ports__rails": "-Y"})):
        what = "rails %s deck" % side
        lay = built(changed(**fields), "rails_port %s deck" % side, what)
        stock = [t for t in lay.get("stocks", []) if t["name"] == "rails"]
        check(stock and stock[0]["outside"] is False and stock[0]["rack"] == "b",
              "%s: the rack travels on platform b" % what)
        if stock:
            r = plan(stock[0]["boxes"][0])
            edge = 1.9 + 2.438
            check(1.9 < r[0] and r[1] < edge and -3.029 < r[2] and r[3] < 3.029,
                  "%s: the rack on platform b's deck" % what)
        z = zones(lay)
        check(gap(z["rails"], z["modules"]) >= 0.0, "%s: the rails' and modules' zones apart" % what)
        m = arm(lay, "module_arm")
        check(m and m["stops"]["rail_take"] == [2.37 if side == "+Y" else -2.37],
              "%s: rail_take at the track's end" % what)
        rack_clear(lay, what)


def test_modules_x_wide_and_rails_beside():
    v2 = generate.load_template("rover_cell_v2")
    v2_arm = arm(v2, "module_arm")
    wide = dict(base__lane_m=4.0, base__lane_lo_m=3.95, base__lane_hi_m=4.05, ports__modules="+X")
    lay = built(changed(**wide), "modules_port +X 4.0", "modules +X 4.0")
    m = arm(lay, "module_arm")
    check(lay.get("tube", {}).get("axis_z") == sides.MODULES_X_WIDE_TUBE_Z, "modules +X 4.0: tube 1.6 m")
    check(m and abs(m["base_pos"][0] - v2_arm["base_pos"][0] - 0.2) < 1e-9,
          "modules +X 4.0: the module arm 0.2 m out")
    pal = lay.get("pallets", [{}])[0]
    z = zones(lay)
    check(abs(z["modules"][0] - (2.0 + 2.438 + sides.out_gap(changed(**wide)))) < 1e-6,
          "modules +X 4.0: the zone the tolerance + 15 mm off platform b (%s)" % (pal,))
    check(m and m["stops"]["module_set"]
          == [round(y + moves.MODULE_SET_SHIFT, 6) for y in v2_arm["stops"]["module_set"]],
          "modules +X 4.0: module_set stops shifted once")
    _, _, _, missing = generate.build(changed(tube__axis_z_m=[1.75, 2.05], **wide))
    check(any(x.startswith("modules_port +X 4.0 (") for x in missing),
          "modules +X 4.0 with the tube above 1.6 m is not built: %s" % missing)
    for fields in ({"ports__modules": "+X", "ports__rails": "+X"},
                   dict(wide, ports__rails="+X")):
        lay = built(changed(**fields), "rails_port +X beside modules", "rails +X beside")
        z = zones(lay)
        check(gap(z["rails"], z["modules"]) >= 0.0, "rails +X beside: zones apart")
        stock = [t for t in lay.get("stocks", []) if t["name"] == "rails"]
        m = arm(lay, "module_arm")
        check(stock and m and m["stops"]["rail_take"] == [stock[0]["pick_pos"][1]],
              "rails +X beside: rail_take at the rack")


def test_pins_minus_y_deck():
    lay = built(changed(ports__pin_magazines="-Y"), "pins_port -Y deck", "pins -Y deck")
    lane = [i for i in lay.get("items", []) if i["name"] == "pin_lane"]
    check(lane and "lane_floor" not in lane[0], "pins -Y deck: the conveyors on the deck")
    feeder = [b for i in lay.get("items", []) if i["name"] == "pin_feeder" for b in i["boxes"]]
    check(feeder and all(b["pos"][1] < -3.029 for b in feeder), "pins -Y deck: the feeder beyond -Y")
    nests = {b["name"]: b["pos"] for b in lane[0]["boxes"]} if lane else {}
    for t in lay.get("stocks", []):
        if t["part"] == "pin magazine":
            k = "nest_0" if t["pick_pos"][1] < 0 else "nest_1"
            check(k in nests and abs(nests[k][0] - t["pick_pos"][0]) < 1e-9
                  and abs(nests[k][1] - t["pick_pos"][1]) < 1e-9,
                  "pins -Y deck: %s's pick over %s" % (t["name"], k))
    check(nests and nests["nest_1"][0] < nests["nest_0"][0], "pins -Y deck: nest 1 the outer one")
    arms_test.stowed_clear(lay, "pins -Y deck")


def test_public():
    for path in arms_test.SETS:
        cs = arms_test.load(os.path.basename(path)[:-5])
        lay = generate.build(cs)[0]
        if lay is not None:
            rack_clear(lay, cs["id"])
            arms_test.stowed_clear(lay, cs["id"])


def main():
    test_rails_deck()
    test_modules_x_wide_and_rails_beside()
    test_pins_minus_y_deck()
    test_public()
    for f in FAILURES:
        print("FAIL: " + f)
    print("sides_test.py: %d failures" % len(FAILURES))
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
