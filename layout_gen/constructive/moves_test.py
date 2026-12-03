"""Run 113, without the checker: each template conforms to what templates.json
claims for it (R5), each port move faces its flow where the set asks and
leaves the other flows where they were (R1), the cell adaptations keep what
they claim (gap, tube height, tube on rack b), and the two public sets the
moves answer (cs_016, cs_029) get a conforming layout from generate.py."""

import copy
import json
import math
import os
import subprocess
import sys
import tempfile
import traceback

ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, "layout_gen", "bench"))
sys.path.insert(0, os.path.join(ROOT, "layout_gen", "constructive"))

import conform  # noqa: E402
import construct  # noqa: E402
import ends  # noqa: E402
import moves  # noqa: E402

GEN = os.path.join(ROOT, "layout_gen", "constructive", "generate.py")
SETS = os.path.join(ROOT, "layout_gen", "bench", "sets")
SIDES = {"tubes_in": "+Y", "bays_out": "-Y", "modules": "+X", "rails": "+X",
         "pin_magazines": "+Y"}
# The single-flow moves run 113 showed (full checks at 9748c3b, README.md).
SHOWN = [("rails", "+Y"), ("rails", "-Y"), ("pin_magazines", "-Y"), ("pin_magazines", "-X"),
         ("pin_magazines", "+X"), ("modules", "+Y"), ("modules", "-Y"), ("rails", "-X")]


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def sides(lay):
    return conform.conditions_of(lay)["ports"]


def test_every_template_conforms_to_what_it_claims():
    for t in construct.catalogue():
        lay = construct.template(t["name"])
        c = conform.conditions_of(lay)
        assert conform.tool_differences(lay) == [], t["name"]
        assert abs(c["margins"]["clearance_m"] - t["clearance_m"]) < 1e-9, t["name"]
        assert abs(c["margins"]["joint_margin_deg"] - t["joint_margin_deg"]) < 1e-9, t["name"]
        assert c["ports"] == SIDES, (t["name"], c["ports"])
        assert c["tube_rack"] == "a", t["name"]
        if "kr210_only" in t["name"]:
            assert c["models"] == ["kr210_r2700_2"] and c["max_arms"] == 3, (t["name"], c)
            assert c["options"] == ["staging", "shares_beam_with"], (t["name"], c)


def test_each_shown_move_faces_its_side_and_keeps_the_rest():
    base = construct.write_figures(construct.template("two_flat_racks_1_pin_arm"),
                                   load(os.path.join(SETS, "cs_001.json")))
    for flow, side in SHOWN:
        got = moves.MOVES[flow](base, side)
        assert got, (flow, side)
        field = next(f for f, c in moves.FLOWS.items() if c == flow)
        for label, lay in got:
            want = dict(SIDES, **{field: side})
            assert sides(lay) == want, (label, sides(lay))
            assert conform.tool_differences(lay) == [], label
            assert len(lay["arms"]) == len(base["arms"]), label
    assert sides(base) == SIDES  # the moves copy; the template is untouched


def test_moves_not_known_return_none():
    base = construct.template("two_flat_racks_1_pin_arm")
    for flow, side in (("modules", "-X"),):
        assert moves.MOVES[flow](base, side) == [], (flow, side)
    # Run 132: no rail lane where run 106's risers run the rack's whole length.
    assert moves.MOVES["rails"](construct.template("lg_witness_kr210_only"), "-X") == []
    two = construct.template("two_flat_racks_2_pin_arms_balanced_ordered")
    assert moves.MOVES["pin_magazines"](two, "+X") == []  # no room for two pin arms


def test_the_cell_adaptations():
    lay = construct.template("two_flat_racks_1_pin_arm")
    lay["two_flat_racks"]["gap_m"] = 0.05
    d = moves.shift_gap(lay, 0.025)
    assert abs(d - 0.0125) < 1e-12
    hx, _ = moves.half(lay)
    for p in lay["ports"]:
        if conform.port_side(p) in ("+X", "-X"):
            assert abs(abs(p["frame_pos"][0]) - hx) < 1e-9, p["name"]
    t = construct.template("lg_witness_clearance_25mm")
    assert abs(moves.set_tube_z(t, [1.45, 1.75]) + 0.03) < 1e-9
    assert abs(t["tube"]["axis_z"] - 1.75) < 1e-9
    pin = next(a for a in t["arms"] if a["name"] == "pin_arm")
    assert pin["base_pos"][2] == 0.52  # the pin arm stays
    b = moves.tube_to_rack_b(construct.template("two_flat_racks_1_pin_arm"))[0][1]
    assert b["holder"]["rack"] == "b" and b["tube"]["axis_x"] > 0
    bolt = next(a for a in b["arms"] if a["name"] == "bolt_arm")
    assert bolt["rack"] == "b" and bolt["base_pos"][0] > b["tube"]["axis_x"]  # the strap's ear
    assert bolt["base_rpy_deg"] == [0, 0, -90]
    assert sides(b)["modules"] == "-X" and sides(b)["rails"] == "-X"
    kr = construct.template("lg_witness_kr210_only")
    assert moves.tube_to_rack_b(kr) == []  # arms on their sides: not mirrored


def test_cs_016_and_cs_029_get_a_conforming_layout_without_the_checker():
    for sid, parts in (("cs_016", ["tube_b_mirror", "modules+Y", "tube-30mm", "gap+12.5mm"]),
                       ("cs_029", ["bolt_arm->kr210_r2700_2_side", "pins+X_far", "modules+Y"])):
        path = os.path.join(SETS, sid + ".json")
        out = os.path.join(tempfile.mkdtemp(dir=os.environ.get("TEST_TMPDIR")), "out")
        p = subprocess.run([sys.executable or "python3", "-B", GEN, "--set", path, "--out", out,
                            "--no-check"], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           text=True)
        assert p.returncode == 0, p.stderr
        lay = load(os.path.join(out, "layout.json"))
        cs = load(path)
        assert conform.differences(cs, lay) == [] and conform.tool_differences(lay) == [], sid
        label = load(os.path.join(out, "generator.json"))["candidate"]
        assert all(x in label for x in parts), (sid, label)


def test_run_132_rail_lane_pins_across_and_one_kr210_for_two():
    base = construct.template("two_flat_racks_1_pin_arm")
    (label, lay), = moves.MOVES["rails"](base, "-X")
    assert label == "rails-X_lane" and sides(lay)["rails"] == "-X"
    lane = next(i for i in lay["items"] if i["name"] == "rail_lane")
    deck = next(b for b in lane["boxes"] if b["name"] == "lane")
    pin_lane = next(i for i in lay["items"] if i["name"] == "pin_lane")
    pin_top = max(b["pos"][2] + b["size"][2] / 2.0 for b in pin_lane["boxes"])
    assert deck["pos"][2] - deck["size"][2] / 2.0 > pin_top  # a bridge over the pin lane
    hx, hy = moves.half(lay)
    for b in lane["boxes"]:  # inside rack a, short of the gap
        assert -hx < b["pos"][0] - b["size"][0] / 2.0 and b["pos"][0] + b["size"][0] / 2.0 < -0.0125
        assert b["pos"][1] + b["size"][1] / 2.0 < hy
    stock = next(s for s in lay["stocks"] if s["name"] == "rails")
    assert stock["pick_pos"][0] < 0 and stock["rack"] == "a"
    kr = construct.template("lg_witness_kr210_only")
    one = moves.unshare_beams(kr)
    assert len(one["arms"]) == 2 and moves.unshare_beams(one) is None
    pin = next(a for a in one["arms"] if a["name"] == "pin_arm")
    assert sorted(t["name"] for t in pin["tools"]) == ["nutrunner", "pin_tool"]
    assert {w["arm"] for w in one["work"]} == {"module_arm", "pin_arm"}
    assert "strap_bolt" in pin["stops"] and "locate" in pin["stops"]
    assert not any((a.get("track") or {}).get("shares_beam_with") for a in one["arms"])
    assert moves.unshare_beams(base) is None
    (label, lay), = moves.MOVES["pin_magazines"](one, "+X")
    assert label == "pins+X_across" and sides(lay)["pin_magazines"] == "+X"
    pin = next(a for a in lay["arms"] if a["name"] == "pin_arm")
    assert pin["base_pos"] == kr["arms"][1]["base_pos"]  # not moved
    nest = next(s for s in lay["stocks"] if s["name"] == "pins")
    assert nest["rack"] == "b" and nest["pick_pos"][0] > 0


def test_run_132_sets_get_a_conforming_layout_without_the_checker():
    for sid, parts in (("cs_014", ["lg_witness_kr210_only", "unshared", "pallet+60mm",
                                   "rails-Y", "pins+X_across"]),
                       ("cs_023", ["rails-X_lane"])):
        path = os.path.join(SETS, sid + ".json")
        out = os.path.join(tempfile.mkdtemp(dir=os.environ.get("TEST_TMPDIR")), "out")
        p = subprocess.run([sys.executable or "python3", "-B", GEN, "--set", path, "--out", out,
                            "--no-check"], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           text=True)
        assert p.returncode == 0, p.stderr
        lay = load(os.path.join(out, "layout.json"))
        cs = load(path)
        assert conform.differences(cs, lay) == [] and conform.tool_differences(lay) == [], sid
        label = load(os.path.join(out, "generator.json"))["candidate"]
        assert all(x in label for x in parts), (sid, label)


def test_moves_compose():
    cs = copy.deepcopy(load(os.path.join(SETS, "cs_001.json")))
    cs["ports"].update(rails="-Y", pin_magazines="-X", modules="+Y")
    got = moves.moved(cs, construct.write_figures(construct.template("two_flat_racks_1_pin_arm"),
                                                  cs))
    assert got
    for labels, lay in got:
        assert len(labels) == 3, labels
        assert sides(lay) == dict(SIDES, rails="-Y", pin_magazines="-X", modules="+Y")


def _plan_gap(za, zb):
    """Separation of two zones in plan, m (< 0 when they overlap)."""
    return max(max(za["pos"][i] - za["size"][i] / 2.0 - zb["pos"][i] - zb["size"][i] / 2.0,
                   zb["pos"][i] - zb["size"][i] / 2.0 - za["pos"][i] - za["size"][i] / 2.0)
               for i in (0, 1))


def test_run_151_cs_021_ends_apart_without_the_checker():
    """cs_021 (tube on rack b, tubes -Y, bays, modules and rails +Y): the
    generator's layout has the bays', pallet's and rail rack's zones apart
    (ends.apart), the pallet in its zone, frames facing their zones, and the
    pin arm across the gap stowed turned, raised and drawn back."""
    path = os.path.join(SETS, "cs_021.json")
    out = os.path.join(tempfile.mkdtemp(dir=os.environ.get("TEST_TMPDIR")), "out")
    p = subprocess.run([sys.executable or "python3", "-B", GEN, "--set", path, "--out", out,
                        "--no-check"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    assert p.returncode == 0, p.stderr
    lay = load(os.path.join(out, "layout.json"))
    cs = load(path)
    assert conform.differences(cs, lay) == [] and conform.tool_differences(lay) == []
    assert "ends_apart" in load(os.path.join(out, "generator.json"))["candidate"]
    z = {p["crosses"]: p for p in lay["ports"]}
    names = sorted(z)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            assert _plan_gap(z[a]["zone"], z[b]["zone"]) >= 0.0, (a, b)
    for p in lay["ports"]:
        yaw = math.radians(p["frame_yaw_deg"])
        along = ((p["zone"]["pos"][0] - p["frame_pos"][0]) * math.cos(yaw)
                 + (p["zone"]["pos"][1] - p["frame_pos"][1]) * math.sin(yaw))
        assert along > 0.0, p["name"]
    pallet = lay["pallets"][0]["pos"][0]
    mz = z["modules"]["zone"]
    assert abs(pallet - mz["pos"][0]) < 1e-6
    assert mz["size"][0] / 2.0 >= ends.PALLET_HALF_X
    rails = next(s for s in lay["stocks"] if s["name"] == "rails")
    rz = z["rails"]["zone"]
    assert abs(rails["pick_pos"][0] - rz["pos"][0]) < 1e-6
    pin = next(a for a in lay["arms"] if a["name"] == "pin_arm")
    assert pin["stow_joints_deg"][0] == 180.0 and pin["track"]["hi"] > 2.3
    # A layout whose zones are already apart is left alone.
    assert ends.apart(lay) is None


def main():
    failed = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("PASS", name)
            except Exception:  # noqa: BLE001
                failed += 1
                print("FAIL", name)
                traceback.print_exc()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
