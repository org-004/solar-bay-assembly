"""Run 122, without the checker: tubes_in -Y with bays_out +Y is restaged on
the cell (ways.restage) so that every rail and module is set at a place the
template's arms work at, the tube moves toward +Y from stage to stage, no set
rail passes a stand, each stage's end stretch is pinned by jaws standing in
their own unit's zone, and the generator's layout conforms on rack a and on
rack b; one end for both ports gets no candidate (ways.SHARED_END). The full
checks at 9748c3b are in README.md."""

import copy
import json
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
import moves  # noqa: E402
import ways  # noqa: E402

GEN = os.path.join(ROOT, "layout_gen", "constructive", "generate.py")
SETS = os.path.join(ROOT, "layout_gen", "bench", "sets")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def cell(rack="a"):
    cs = load(os.path.join(SETS, "cs_001.json"))
    lay = construct.write_figures(construct.template("two_flat_racks_1_pin_arm"), cs)
    return moves.tube_to_rack_b(lay)[0][1] if rack == "b" else lay


def inside(box, zone):
    for i in range(3):
        lo = zone["pos"][i] - zone["size"][i] / 2.0
        hi = zone["pos"][i] + zone["size"][i] / 2.0
        if box["pos"][i] - box["size"][i] / 2.0 < lo - 1e-9:
            return False
        if box["pos"][i] + box["size"][i] / 2.0 > hi + 1e-9:
            return False
    return True


def check_restaged(base):
    got = ways.restage(base, "-Y", "+Y")
    assert len(got) == 1, got
    label, lay = got[0]
    assert label.startswith("ways-Y+Y"), label
    sides = conform.conditions_of(lay)["ports"]
    assert sides["tubes_in"] == "-Y" and sides["bays_out"] == "+Y", sides
    st = lay["staging"]["stages"]
    offs = [s["tube_offset_m"] for s in st]
    assert offs[0] == 0.0 and all(b > a for a, b in zip(offs, offs[1:])), offs
    rails = sorted(r for s in st for r in ways._points(s["rails"], 10))
    mods = sorted(m for s in st for m in ways._points(s["modules"], 9))
    assert rails == list(range(10)) and mods == list(range(9)), (rails, mods)
    # Every place is one the template's arms work at.
    old = base["staging"]["stages"]
    pe0 = base["tube"]["plain_end_y"]
    places = {round(pe0 + s["tube_offset_m"] + 0.16 + 1.144 * k, 3)
              for s in old for k in ways._points(s["rails"], 10)}
    pe = lay["tube"]["plain_end_y"]
    saddles = [b for b in lay["holder"]["boxes"] if "saddle" in b["name"]]
    lo = min(b["pos"][1] - b["size"][1] / 2.0 for b in saddles)
    hi = max(b["pos"][1] + b["size"][1] / 2.0 for b in saddles)
    assert hi < 0.0, "the stands stand at the -Y end"
    for b in lay["holder"]["boxes"]:
        assert abs(b["pos"][1]) + b["size"][1] / 2.0 <= moves.LENGTH / 2.0, b["name"]
    built = []
    for k, s in enumerate(st):
        at = pe + s["tube_offset_m"]
        for r in ways._points(s["rails"], 10):
            assert round(at + 0.16 + 1.144 * r, 3) in places, (k, r)
        # No rail set so far passes a stand in the move to the next stage.
        built += ways._points(s["rails"], 10)
        if k + 1 < len(st):
            for r in built:
                y = at + 0.16 + 1.144 * r
                assert y - 0.06 > hi + 0.015 or y + 0.06 + (
                    st[k + 1]["tube_offset_m"] - s["tube_offset_m"]) < lo - 0.015, (k, r)
        assert s["grips"], k
        # The pinned end stretch has its jaws in its own unit's zone.
        unit = next(i for i in lay["items"] if "item:" + i["name"] == s["angle_pin_by"])
        port = next(p for p in lay["ports"] if "item:" + unit["name"] in p["hands_over"])
        jaws = [b for b in unit["boxes"] if b["name"].startswith("jaw_%d_" % (k + 1))]
        assert len(jaws) == 2, (k, unit["boxes"])
        for b in unit["boxes"]:
            assert inside(b, port["zone"]), (unit["name"], b["name"])
        end = at if s["angle_pin_hold"] == 0 else at + ways.SECTION - ways.END
        assert any(min(end + ways.END, b["pos"][1] + 0.05) - max(end, b["pos"][1] - 0.05) > 0.0
                   for b in jaws), (k, end, jaws)
    return lay


def test_minus_y_plus_y_on_rack_a_and_rack_b():
    for rack in ("a", "b"):
        lay = check_restaged(cell(rack))
        assert lay["holder"]["rack"] == rack


def test_one_end_for_both_has_no_candidate():
    base = cell()
    for side in ("+Y", "-Y"):
        assert ways.restage(base, side, side) == [], side
    assert ways.restage(base, "+Y", "-Y")[0][1] is base  # the templates' way


def test_the_generator_writes_a_conforming_layout():
    cs = load(os.path.join(SETS, "cs_001.json"))
    for rack, extra in (("a", {}), ("b", {"modules": "-X", "rails": "-X"})):
        s = copy.deepcopy(cs)
        s["id"] = "cs_001_ways_" + rack
        s["ports"].update(tubes_in="-Y", bays_out="+Y", **extra)
        s["tube"]["rack"] = rack
        d = tempfile.mkdtemp(dir=os.environ.get("TEST_TMPDIR"))
        path = os.path.join(d, "set.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(s, f)
        out = os.path.join(d, "out")
        p = subprocess.run([sys.executable or "python3", "-B", GEN, "--set", path, "--out", out,
                            "--no-check"], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           text=True)
        assert p.returncode == 0, p.stderr
        lay = load(os.path.join(out, "layout.json"))
        assert conform.differences(s, lay) == [] and conform.tool_differences(lay) == [], rack
        label = load(os.path.join(out, "generator.json"))["candidate"]
        assert "ways-Y+Y" in label and label.startswith("two_flat_racks_1_pin_arm"), label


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
