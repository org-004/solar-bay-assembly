"""R8 (run 103): the harness refuses a layout in which a tool's last box does
not hold its working point (the hole run 097 found in the checker's ReadTool:
a nose that stops short of the work would pass any clearance row). The layout
is refused before the check, with the tool named."""

import sys

import bench_testing as bt

WITNESS = "two_flat_racks_1_pin_arm"


def tool(lay, name):
    for a in lay["arms"]:
        for t in a["tools"]:
            if t["name"] == name:
                return t
    raise KeyError(name)


def test_a_tool_that_reaches_its_working_point_is_checked():
    row = bt.score_set(bt.public_set("cs_001"), bt.copy_generator(bt.layout(WITNESS)))
    assert row["valid"] == "1", row


def test_a_short_nose_is_refused_with_the_tool_named():
    lay = bt.layout(WITNESS)
    nose = tool(lay, "pin_tool")["boxes"][-1]
    nose["size"][2] -= 0.04
    nose["pos"][2] -= 0.02
    row = bt.score_set(bt.public_set("cs_001"), bt.copy_generator(lay))
    assert row["valid"] == "0", row
    assert "tool reach: tool pin_tool of arm pin_arm" in row["invalid_because"], row
    assert row["check_wall_s"] == "", "a refused layout is not checked"


def test_the_committed_witness_is_refused_for_its_cups():
    row = bt.score_set(bt.public_set("cs_001"), bt.copy_generator(bt.as_committed(WITNESS)))
    assert row["valid"] == "0", row
    assert "tool combined_gripper of arm module_arm: its last box cups" in row["invalid_because"]


def test_a_nose_off_the_tool_axis_is_refused():
    lay = bt.layout(WITNESS)
    tool(lay, "nutrunner")["boxes"][-1]["pos"][0] = 0.05
    row = bt.score_set(bt.public_set("cs_001"), bt.copy_generator(lay))
    assert row["valid"] == "0" and "tool nutrunner of arm bolt_arm" in row["invalid_because"], row


if __name__ == "__main__":
    sys.exit(bt.run([test_a_tool_that_reaches_its_working_point_is_checked,
                     test_a_short_nose_is_refused_with_the_tool_named,
                     test_the_committed_witness_is_refused_for_its_cups,
                     test_a_nose_off_the_tool_axis_is_refused]))
