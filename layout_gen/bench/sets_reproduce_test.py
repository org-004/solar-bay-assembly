"""R2 and R3: draw.py with seed 20261203 writes the 30 committed sets byte for
byte; the anchors are what their witnesses answer; held-out sets come from the
same code, in the same tiers, and depend on their seed alone."""

import glob
import os
import sys

import bench_testing as bt
import conform
import draw
import harness


def test_reproduces_the_30_public_sets_byte_for_byte():
    out = bt.tmpdir()
    assert draw.main(["--out", out, "--root", bt.ROOT]) == 0
    made = sorted(os.listdir(out))
    committed = sorted(os.path.basename(p) for p in glob.glob(os.path.join(bt.SETS, "*.json")))
    assert made == committed == ["cs_%03d.json" % i for i in range(30)], (made, committed)
    for n in made:
        with open(os.path.join(out, n), "rb") as a, open(os.path.join(bt.SETS, n), "rb") as b:
            assert a.read() == b.read(), n


def test_tiers_and_fixed_fields():
    tiers = [draw.tier_of("cs_%03d" % i) for i in range(30)]
    assert tiers == ["anchor"] * 6 + ["loose"] * 8 + ["nominal"] * 8 + ["tight"] * 8, tiers
    for i in range(30):
        cs = bt.public_set("cs_%03d" % i)
        assert cs["times"] == draw.TIMES, cs["id"]
        assert cs["checker"]["commit"] == draw.CHECKER_COMMIT
        assert "kr210_r2700_2" in cs["arms"]["models"]
    for i in range(14, 30):
        cs = bt.public_set("cs_%03d" % i)
        if draw.tier_of(cs["id"]) == "tight":
            assert cs["margins"]["clearance_m"] >= 0.020 and cs["racks"]["mass_limit_kg"] == 4000
            assert cs["arms"]["max_arms"] <= 4


def test_each_anchor_is_answered_by_its_witness():
    witnesses = harness.load_witnesses()
    for i, name in enumerate(draw.ANCHORS):
        sid = "cs_%03d" % i
        assert witnesses[sid]["layout"] == name
        assert conform.differences(bt.public_set(sid), bt.layout(name)) == [], sid


def test_held_out_sets_depend_on_their_seed_alone():
    a, b, c = (draw.held_out_sets(s) for s in (7, 7, 8))
    assert [draw.text(x) for x in a] == [draw.text(x) for x in b]
    assert [draw.text(x) for x in a] != [draw.text(x) for x in c]
    assert [x["id"] for x in a] == ["ho_%03d" % i for i in range(10)]
    assert [draw.tier_of(x["id"]) for x in a] == ["loose"] * 3 + ["nominal"] * 4 + ["tight"] * 3
    run = bt.tmpdir()
    sets = harness.load_sets([], 7, run)
    assert [cs["id"] for cs, _ in sets] == [x["id"] for x in a]
    assert all(p.startswith(run) for _, p in sets)
    assert not glob.glob(os.path.join(bt.SETS, "ho_*"))


if __name__ == "__main__":
    sys.exit(bt.run([test_reproduces_the_30_public_sets_byte_for_byte, test_tiers_and_fixed_fields,
                     test_each_anchor_is_answered_by_its_witness,
                     test_held_out_sets_depend_on_their_seed_alone]))
