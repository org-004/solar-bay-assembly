"""R6: the harness marks invalid a layout that keeps a name where the name
matters. The checker here (stub_checker.py) keeps a name-keyed exception as
check_layout did until run 085: a non-KUKA arm passes its maker row only under
a listed name. The generator answers with the witness, a pin arm swapped for
a UR10e, under the witness's own name: checked under that name it passes; the
harness renames it bench_<set> and it fails, with the row named. On
constraint-set/1: rv_000 and its witness rover_cell_v2."""

import copy
import json
import os
import sys

import bench_testing as bt

WITNESS = "rover_cell_v2"
SET = "rv_000"


def name_keyed_case():
    cs = copy.deepcopy(bt.public_set(SET))
    cs["arms"]["models"].append("ur10e")
    lay = bt.layout(WITNESS)
    for arm in lay["arms"]:
        if arm["name"] == "pin_arm_a":
            arm["model"] = "ur10e"
    assert lay["name"] == WITNESS
    return cs, lay


def test_under_its_own_name_the_checker_passes_it():
    _, lay = name_keyed_case()
    d = bt.tmpdir()
    os.makedirs(os.path.join(d, "layouts"))
    with open(os.path.join(d, "layouts", WITNESS + ".json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(lay))
    checker = bt.stub_checker()
    code, err, _ = checker.check("x", os.path.join(d, "layouts"), WITNESS, os.path.join(d, "r.json"))
    assert code == 0, err
    assert bt.load(os.path.join(d, "r.json"))["report"]["pass"] is True


def test_the_harness_renames_it_and_it_is_invalid():
    cs, lay = name_keyed_case()
    row = bt.score_set(cs, bt.copy_generator(lay))
    assert row["valid"] == "0", row
    assert row["failing_rows"] == "1" and row["failing_row_names"] == "allowed maker pin_arm_a", row
    assert "checker: 1 rows fail" in row["invalid_because"], row


def test_a_report_of_another_layout_is_invalid():
    os.environ["STUB_REPORT_NAME"] = WITNESS
    try:
        row = bt.score_set(bt.public_set(SET), bt.copy_generator(bt.layout(WITNESS)))
    finally:
        del os.environ["STUB_REPORT_NAME"]
    assert row["valid"] == "0", row
    assert "not of the renamed layout bench_rv_000" in row["invalid_because"], row


if __name__ == "__main__":
    sys.exit(bt.run([test_under_its_own_name_the_checker_passes_it,
                     test_the_harness_renames_it_and_it_is_invalid,
                     test_a_report_of_another_layout_is_invalid]))
