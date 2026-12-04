"""R4: the harness's run of one set: the witness generator on an anchor, the
CSV's columns, the cap, the sidecar, the set's limits judged on the report
(platform mass, bay-time cap), a set the generator cannot answer, and the
refusal of a malformed set, on constraint-set/1's sets (sets_1/). The checker
is stub_checker.py; the real one is run by hand (README.md)."""

import copy
import csv
import json
import os
import sys

import bench_testing as bt
import harness


def witness_generator():
    return "%s %s --set {set} --out {out} --root %s" % (
        bt.PY, os.path.join(bt.BENCH, "witness_gen.py"), bt.ROOT)


def test_witness_generator_answers_an_anchor():
    w = harness.load_witnesses()
    assert w["rv_000"]["layout"] == "rover_cell_v2" and w["rv_000"]["bay_time_s"] == 478.1, w
    row = bt.score_set(bt.public_set("rv_000"), witness_generator(), witnesses=w)
    assert row["valid"] == "1", row
    assert (row["dollars"], row["checker_calls"], row["witness_ratio"]) == ("0.0000", "0", "1.0000")
    assert row["tier"] == "anchor" and row["group"] == "public"
    assert float(row["wall_s"]) >= 0 and float(row["check_wall_s"]) >= 0


def test_a_drawn_set_without_witness_is_invalid():
    row = bt.score_set(bt.public_set("rv_020"), witness_generator())
    assert row["valid"] == "0" and row["invalid_because"].startswith("layout: none"), row
    assert row["tier"] == "nominal"


def test_the_cap_stops_the_generator():
    gen = "%s -c \"import time; time.sleep(30)\"" % bt.PY
    row = bt.score_set(bt.public_set("rv_000"), gen, cap_s=1.0)
    assert row["valid"] == "0" and "timeout" in row["invalid_because"], row
    assert float(row["wall_s"]) >= 1.0, row


def test_no_sidecar_is_invalid():
    d = bt.tmpdir()
    src = os.path.join(bt.ROOT, "rover_cell", "layouts", "rover_cell_v2.json")
    script = os.path.join(d, "gen.py")
    with open(script, "w", encoding="utf-8") as f:
        f.write("import shutil, sys\nshutil.copy(%r, sys.argv[1] + '/layout.json')\n" % src)
    row = bt.score_set(bt.public_set("rv_000"), "%s %s {out}" % (bt.PY, script))
    assert row["valid"] == "0" and "sidecar" in row["invalid_because"], row
    assert row["dollars"] == ""


def test_the_sets_own_limits_are_judged_on_the_report():
    cs = copy.deepcopy(bt.public_set("rv_000"))
    cs["platforms"]["mass_limit_kg"] = 2500
    row = bt.score_set(cs, bt.copy_generator(bt.layout("rover_cell_v2")))
    assert row["valid"] == "0", row
    assert "platforms.mass_limit_kg: set 2500, rack b mass 2713" in row["invalid_because"], row
    cs = copy.deepcopy(bt.public_set("rv_000"))
    cs["checker"]["bay_time_cap_s"] = 450.0
    row = bt.score_set(cs, bt.copy_generator(bt.layout("rover_cell_v2")))
    assert row["valid"] == "0" and "checker.bay_time_cap_s: set 450.0" in row["invalid_because"]


def test_more_arms_or_another_model_or_an_option_not_allowed():
    lay = bt.layout("rover_cell_v2_ma2")
    row = bt.score_set(bt.public_set("rv_020"), bt.copy_generator(lay))
    why = row["invalid_because"]
    assert row["valid"] == "0", row
    assert "arms.max_arms: set 4, layout has 5 arms" in why, why
    assert "layout's arm bolt_arm is 'kr10_r1100_2'" in why, why
    assert "options: set ['staging', 'lane_floor', 'one_posture_per_module', 'shares_beam_with'], " \
        "layout uses order" in why, why


def test_run_writes_the_csv_and_refuses_a_malformed_set():
    run = bt.tmpdir()
    args = ["run", "--generator", witness_generator(), "--out", run, "--repo", bt.ROOT,
            "--generator-commit", "test", "--checker-command",
            "%s %s" % (bt.PY, os.path.join(bt.BENCH, "stub_checker.py")),
            "--sets", os.path.join(bt.SETS, "rv_000.json"), os.path.join(bt.SETS, "rv_001.json")]
    assert harness.main(args) == 0
    with open(os.path.join(run, "results.csv"), encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
        assert list(rows[0].keys()) == harness.COLUMNS
    assert [(r["set"], r["valid"]) for r in rows] == [("rv_000", "1"), ("rv_001", "1")], rows
    assert harness.main(args + ["--bench", "1", "--out", bt.tmpdir()]) == 0, "--bench 1 is kept"
    bad = os.path.join(run, "bad.json")
    cs = bt.public_set("rv_000")
    cs["times"]["tube_in_s"] = 20.0
    with open(bad, "w", encoding="utf-8") as f:
        json.dump(cs, f)
    try:
        harness.main(args[:-2] + [bad])
    except SystemExit as e:
        assert "do not match constraint-set/1" in str(e) and "tube_in_s" in str(e), e
    else:
        raise AssertionError("a malformed set was run")


def test_held_out_sets_alone():
    run = bt.tmpdir()
    sets = harness.load_sets(["none"], 20261205, run)
    assert [cs["id"] for cs, _ in sets] == ["rh_%03d" % i for i in range(10)], sets
    assert harness.load_sets(["none"], None, run) == []


def test_held_out_ids_are_labelled_held_out():
    """/1's held-out sets are rh_ (run 150): they score as held-out, rv_ as public."""
    run = bt.tmpdir()
    nothing = "%s -c \"import sys; sys.exit(1)\"" % bt.PY
    drawn = harness.load_sets(["none"], 150150, run)
    assert [cs["id"] for cs, _ in drawn] == ["rh_%03d" % i for i in range(10)], drawn
    public_1 = copy.deepcopy(drawn[1][0])
    public_1["id"] = "rv_029"
    for cs, group in ((drawn[0][0], "held-out"), (public_1, "public")):
        row = bt.score_set(cs, nothing)
        assert (row["set"], row["group"], row["valid"]) == (cs["id"], group, "0"), row

if __name__ == "__main__":
    sys.exit(bt.run([test_witness_generator_answers_an_anchor,
                     test_a_drawn_set_without_witness_is_invalid, test_the_cap_stops_the_generator,
                     test_no_sidecar_is_invalid, test_the_sets_own_limits_are_judged_on_the_report,
                     test_more_arms_or_another_model_or_an_option_not_allowed,
                     test_run_writes_the_csv_and_refuses_a_malformed_set,
                     test_held_out_sets_alone,
                     test_held_out_ids_are_labelled_held_out]))
