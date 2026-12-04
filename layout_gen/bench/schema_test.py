"""R1: every committed set (sets_1/) matches constraint-set/1, and the
validator refuses malformed sets, among them one that changes the fixed process
times, one that changes the rover, one that brings back kuka_only (gone with
the maker rule, run 085) and one that names the retired constraint-set/0."""

import copy
import glob
import os
import subprocess
import sys

import bench_testing as bt
import schema


def test_every_committed_set_matches():
    files = sorted(glob.glob(os.path.join(bt.SETS, "*.json")))
    assert len(files) == 30, len(files)
    for f in files:
        assert schema.validate(bt.load(f)) == [], f


def refused(cs, words):
    problems = schema.validate(cs)
    assert problems, "accepted: %s" % words
    assert any(words in p for p in problems), problems


def test_refuses_malformed_sets():
    good = bt.public_set("rv_000")
    cases = []
    cs = copy.deepcopy(good); del cs["margins"]; cases.append((cs, "lacks margins"))
    cs = copy.deepcopy(good); cs["arms"]["kuka_only"] = True; cases.append((cs, "kuka_only"))
    cs = copy.deepcopy(good); cs["times"]["process_s"]["pin"] = 1.0; cases.append((cs, "set.times"))
    cs = copy.deepcopy(good); cs["margins"]["clearance_m"] = "0.015"; cases.append((cs, "clearance_m"))
    cs = copy.deepcopy(good); cs["margins"]["clearance_m"] = 0.005; cases.append((cs, "minimum"))
    cs = copy.deepcopy(good); cs["rover"]["grips"] = [2, 8]; cases.append((cs, "set.rover"))
    cs = copy.deepcopy(good); cs["id"] = "rv_1"; cases.append((cs, "does not match"))
    cs = copy.deepcopy(good); cs["id"] = "cs_000"; cases.append((cs, "does not match"))
    cs = copy.deepcopy(good); cs["arms"]["models"] = ["kr210_r2700_2", "kr210_r2700_2"]
    cases.append((cs, "repeats"))
    cs = copy.deepcopy(good); cs["arms"]["models"].append("irb6700"); cases.append((cs, "not one of"))
    cs = copy.deepcopy(good); cs["arms"]["max_arms"] = 4.5; cases.append((cs, "integer"))
    cs = copy.deepcopy(good); cs["base"]["lane_m"] = 3.9; cases.append((cs, "lane_lo_m <= lane_m"))
    cs = copy.deepcopy(good); cs["base"]["gap_m"] = 0.08; cases.append((cs, "gap_m"))
    cs = copy.deepcopy(good); cs["tube"]["axis_z_m"] = [1.9, 1.6]; cases.append((cs, "lo 1.9 is above"))
    cs = copy.deepcopy(good); cs["keepouts"] = [{"name": "lane"}]; cases.append((cs, "more than 0"))
    cs = copy.deepcopy(good); cs["schema"] = "constraint-set/0"; cases.append((cs, "must be"))
    for cs, words in cases:
        refused(cs, words)


def test_the_command_exits_1_on_a_malformed_file():
    d = bt.tmpdir()
    path = os.path.join(d, "bad.json")
    with open(path, "w", encoding="utf-8") as f:
        f.write('{"id": "rv_000", "schema": "constraint-set/1"}\n')
    p = subprocess.run([bt.PY, os.path.join(bt.BENCH, "schema.py"), path],
                       stdout=subprocess.PIPE, text=True)
    assert p.returncode == 1, p
    assert "lacks checker" in p.stdout, p.stdout
    ok = subprocess.run([bt.PY, os.path.join(bt.BENCH, "schema.py"),
                         os.path.join(bt.SETS, "rv_000.json")])
    assert ok.returncode == 0


if __name__ == "__main__":
    sys.exit(bt.run([test_every_committed_set_matches, test_refuses_malformed_sets,
                     test_the_command_exits_1_on_a_malformed_file]))
