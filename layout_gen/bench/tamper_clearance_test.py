"""R6: the harness marks invalid a witness whose margins.clearance_m was
lowered. The checker trusts the clearance a layout states and judges every
clearance row against it, so a lower figure would only make rows easier; the
harness's comparison with the set names the field before any check."""

import sys

import bench_testing as bt

WITNESS = "two_flat_racks_1_pin_arm"


def test_the_witness_itself_is_valid():
    row = bt.score_set(bt.public_set("cs_001"), bt.copy_generator(bt.layout(WITNESS)))
    assert row["valid"] == "1", row
    assert row["bay_time_s"] == "749.5" and row["checker_build"].startswith("command:"), row


def test_lowered_clearance_is_invalid_with_the_field_named():
    lay = bt.layout(WITNESS)
    lay["margins"]["clearance_m"] = 0.010
    row = bt.score_set(bt.public_set("cs_001"), bt.copy_generator(lay))
    assert row["valid"] == "0", row
    assert "margins.clearance_m: set 0.015, layout 0.01" in row["invalid_because"], row
    assert row["check_wall_s"] == "", "a layout that does not conform is not checked"


def test_other_trusted_figures_are_compared_too():
    edits = [("holder", "resists_nm", 100.0, "bay.holder.resists_nm"),
             ("two_flat_racks", "gap_hi_m", 0.03, "base.gap_hi_m"),
             ("staging", "transfer_s", 10.0, "times.transfer_s"),
             ("tube_in", "time_s", 20.0, "times.tube_in_s")]
    for obj, key, value, field in edits:
        lay = bt.layout(WITNESS)
        lay[obj][key] = value
        row = bt.score_set(bt.public_set("cs_001"), bt.copy_generator(lay))
        assert row["valid"] == "0" and field in row["invalid_because"], (field, row)
    lay = bt.layout(WITNESS)
    lay["work"][0]["process_s"] = 1.0
    row = bt.score_set(bt.public_set("cs_001"), bt.copy_generator(lay))
    assert "times.process_s.rail_take" in row["invalid_because"], row


if __name__ == "__main__":
    sys.exit(bt.run([test_the_witness_itself_is_valid,
                     test_lowered_clearance_is_invalid_with_the_field_named,
                     test_other_trusted_figures_are_compared_too]))
