"""constraint-set/1 (run 133): draw_1.py with seed 20261203 writes the 30
committed sets byte for byte; every set validates and asks something new; the
anchors are what their witnesses answer; held-out sets depend on their seed
alone; constraint-set/0's sets still validate; and the harness refuses the
ways a rover layout could game its set (R6): another rover, a rover figure
changed or taken from the envelope, a tube brought in from inside the cell, a
bay left inside it, and an envelope from the environment."""

import glob
import json
import os
import sys

import bench_testing as bt
import conform
import conform_rover
import draw_1
import harness
import schema
import survey_1

SETS_1 = os.path.join(bt.BENCH, "sets_1")


def rover_set(set_id):
    return bt.load(os.path.join(SETS_1, set_id + ".json"))


def test_reproduces_the_30_public_sets_byte_for_byte():
    out = bt.tmpdir()
    assert draw_1.main(["--out", out, "--root", bt.ROOT]) == 0
    made = sorted(os.listdir(out))
    committed = sorted(os.path.basename(p) for p in glob.glob(os.path.join(SETS_1, "*.json")))
    assert made == committed == ["rv_%03d.json" % i for i in range(30)], (made, committed)
    for n in made:
        with open(os.path.join(out, n), "rb") as a, open(os.path.join(SETS_1, n), "rb") as b:
            assert a.read() == b.read(), n


def test_every_set_validates_and_is_distinct():
    files = sorted(glob.glob(os.path.join(SETS_1, "*.json")))
    seen = set()
    for p in files:
        cs = bt.load(p)
        assert schema.validate(cs) == [], (p, schema.validate(cs))
        key = json.dumps(dict(cs, id=""), sort_keys=True)
        assert key not in seen, p
        seen.add(key)
        assert cs["rover"] == draw_1.ROVER and cs["times"] == draw_1.TIMES
        assert cs["platforms"] == {"mass_limit_kg": 13608, "stow_height_m": 2.896}
        assert cs["checker"]["commit"] == draw_1.CHECKER_COMMIT
        assert "kr210_r2700_2" in cs["arms"]["models"]
        assert {"staging", "lane_floor"} <= set(cs["options"])
        assert cs["margins"]["clearance_m"] <= 0.025 and cs["base"]["lane_lo_m"] >= 3.775 - 1e-9
    tiers = [draw_1.tier_of("rv_%03d" % i) for i in range(30)]
    assert tiers == ["anchor"] * 2 + ["loose"] * 9 + ["nominal"] * 10 + ["tight"] * 9, tiers


def test_constraint_set_0_still_validates_and_refuses_a_rover_field():
    for p in glob.glob(os.path.join(bt.SETS, "cs_*.json")):
        assert schema.validate(bt.load(p)) == [], p
    cs = bt.public_set("cs_000")
    cs["schema"] = "constraint-set/1"
    assert schema.validate(cs), "a /0 set is not a /1 set"
    rv = rover_set("rv_000")
    rv["base"]["lane_m"] = 3.7
    assert any("lane_m" in x for x in schema.validate(rv))
    rv = rover_set("rv_000")
    rv["arms"]["models"] = ["kr20_r1810_2"]
    assert any("no item matches" in x for x in schema.validate(rv))


def test_each_anchor_is_answered_by_its_witness():
    witnesses = harness.load_witnesses()
    for i, name in enumerate(draw_1.ANCHORS):
        sid = "rv_%03d" % i
        assert witnesses[sid]["layout"] == name
        lay = bt.layout(name)
        assert conform_rover.differences(rover_set(sid), lay) == [], sid
        assert conform.tool_differences(lay) == [], sid
    assert witnesses["cs_000"]["layout"].startswith("two_flat_racks"), "both files are read"


def test_held_out_sets_depend_on_their_seed_alone():
    a, b, c = (draw_1.held_out_sets(s) for s in (7, 7, 8))
    assert [draw_1.text(x) for x in a] == [draw_1.text(x) for x in b]
    assert [draw_1.text(x) for x in a] != [draw_1.text(x) for x in c]
    assert [x["id"] for x in a] == ["rh_%03d" % i for i in range(10)]
    assert [draw_1.tier_of(x["id"]) for x in a] == ["loose"] * 3 + ["nominal"] * 4 + ["tight"] * 3
    run = bt.tmpdir()
    sets = harness.load_sets([], 7, run, 1)
    assert [cs["id"] for cs, _ in sets] == [x["id"] for x in a]
    assert not glob.glob(os.path.join(SETS_1, "rh_*"))
    assert [cs["id"] for cs, _ in harness.load_sets(["anchors"], None, run, 1)] == ["rv_000", "rv_001"]


def _row(lay, set_id="rv_000", checker=None):
    return bt.score_set(rover_set(set_id), bt.copy_generator(lay), checker)


def test_the_witness_is_valid_and_gamed_rovers_are_not():
    row = _row(bt.layout("rover_cell_v2"))
    assert row["valid"] == "1" and row["tier"] == "anchor", row
    edits = []
    lay = bt.layout("rover_cell_v2")
    lay["rover"]["form"] = "body"
    edits.append((lay, "rover.form: set 'portal'"))
    lay = bt.layout("rover_cell_v2")
    lay["rover"]["figures"]["position_error_across_m"]["value"] = 0.05
    edits.append((lay, "rover.figures.position_error_across_m: set 0.1"))
    lay = bt.layout("rover_cell_v2")
    lay["rover"]["figures"]["width_m"] = {"value": 1.2, "basis": "ours", "source": "x"}
    edits.append((lay, "the set has no width_m"))
    lay = bt.layout("rover_cell_v2")
    lay["rover"]["grips"] = [2, 8]
    edits.append((lay, "rover.grips"))
    lay = bt.layout("rover_cell_v2")
    lay["rover"]["tube_in_path"] = [[0.0, 0.0, 0.0]]
    edits.append((lay, "ports.tubes_in (rover paths)"))
    lay = bt.layout("rover_cell_v2")
    lay["rover"]["bay_out_path"] = [[0.0, 0.0, 0.0], [0.0, -0.4, 0.0]]
    edits.append((lay, "ports.bays_out (rover paths)"))
    lay = bt.layout("rover_cell_v2")
    lay["rover_lane"]["width_m"] = 3.7
    edits.append((lay, "base.lane_m: set 3.8"))
    lay = bt.layout("rover_cell_v2")
    lay["margins"]["clearance_m"] = 0.010
    edits.append((lay, "margins.clearance_m"))
    for lay, why in edits:
        row = _row(lay)
        assert row["valid"] == "0" and why in row["invalid_because"], (why, row)
        assert row["check_wall_s"] == "", "a layout that does not conform is not checked"


def test_the_ports_and_the_paths_agree():
    """A set with tubes in at -Y: turning the port alone is refused, because
    the rover's path still brings the tube from beyond +Y."""
    cs = rover_set("rv_000")
    cs["ports"]["tubes_in"] = "-Y"
    lay = bt.layout("rover_cell_v2")
    for p in lay["ports"]:
        if p["crosses"] == "tubes":
            p["frame_yaw_deg"] = -90.0
    why = conform_rover.differences(cs, lay)
    assert why and all("ports.tubes_in (rover paths)" in w for w in why), why


def test_the_envelope_is_the_checker_commits():
    d = bt.tmpdir()
    script = os.path.join(d, "guard.py")
    with open(script, "w", encoding="utf-8") as f:
        f.write("import os, runpy, sys\n"
                "if 'ROVER_ENVELOPE' in os.environ: sys.exit(5)\n"
                "sys.argv = [%r] + sys.argv[1:]\n"
                "runpy.run_path(%r, run_name='__main__')\n"
                % (os.path.join(bt.BENCH, "stub_checker.py"), os.path.join(bt.BENCH, "stub_checker.py")))
    os.environ["ROVER_ENVELOPE"] = os.path.join(d, "a_wider_rover.json")
    try:
        row = _row(bt.layout("rover_cell_v2"), checker=harness.CommandChecker([bt.PY, script]))
    finally:
        del os.environ["ROVER_ENVELOPE"]
    assert row["valid"] == "1", row


def test_the_survey_names_the_moves():
    cs = rover_set("rv_000")
    cs["id"] = "rv_021"
    cs["base"].update({"lane_m": 4.0, "lane_lo_m": 3.95, "lane_hi_m": 4.05})
    cs["margins"]["clearance_m"] = 0.020
    cs["arms"]["max_arms"] = 3
    cs["ports"]["bays_out"] = "+Y"
    lays = {n: bt.layout(n) for n in draw_1.ANCHORS}
    reports = {n: {"pass": True, "rows": [], "bay_time_s": 700.0} for n in draw_1.ANCHORS}
    rows, ranking = survey_1.survey([cs, rover_set("rv_000")], lays, reports)
    assert rows[0]["status"] == "open" and rows[0]["nearest"] == "rover_cell_v2", rows
    assert rows[0]["moves"] == "lane_wider,clearance_more,three_arms,bays_plus_y", rows
    assert rows[1]["status"] == "answered" and rows[1]["answered_by"] == "rover_cell_v2", rows
    assert [k for k, _, _ in ranking] == ["lane_wider", "clearance_more", "three_arms", "bays_plus_y"]


if __name__ == "__main__":
    sys.exit(bt.run([test_reproduces_the_30_public_sets_byte_for_byte,
                     test_every_set_validates_and_is_distinct,
                     test_constraint_set_0_still_validates_and_refuses_a_rover_field,
                     test_each_anchor_is_answered_by_its_witness,
                     test_held_out_sets_depend_on_their_seed_alone,
                     test_the_witness_is_valid_and_gamed_rovers_are_not,
                     test_the_ports_and_the_paths_agree,
                     test_the_envelope_is_the_checker_commits,
                     test_the_survey_names_the_moves]))
