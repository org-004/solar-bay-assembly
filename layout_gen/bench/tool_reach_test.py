"""R8 (run 103): the harness refuses a layout in which a tool's last box does
not hold its working point (the hole run 097 found in the checker's ReadTool:
a nose that stops short of the work would pass any clearance row). The layout
is refused before the check, with the tool named. On constraint-set/1: rv_000
and its witness rover_cell_v2."""

import sys

import bench_testing as bt

WITNESS = "rover_cell_v2"
SET = "rv_000"


def tool(lay, arm_name, name):
    for a in lay["arms"]:
        if a["name"] != arm_name:
            continue
        for t in a["tools"]:
            if t["name"] == name:
                return t
    raise KeyError((arm_name, name))


def test_a_tool_that_reaches_its_working_point_is_checked():
    row = bt.score_set(bt.public_set(SET), bt.copy_generator(bt.layout(WITNESS)))
    assert row["valid"] == "1", row


def test_a_short_nose_is_refused_with_the_tool_named():
    lay = bt.layout(WITNESS)
    nose = tool(lay, "pin_arm_a", "pin_tool")["boxes"][-1]
    nose["size"][2] -= 0.04
    nose["pos"][2] -= 0.02
    row = bt.score_set(bt.public_set(SET), bt.copy_generator(lay))
    assert row["valid"] == "0", row
    assert "tool reach: tool pin_tool of arm pin_arm_a" in row["invalid_because"], row
    assert row["check_wall_s"] == "", "a refused layout is not checked"


def test_the_committed_witness_is_refused_for_its_cups():
    row = bt.score_set(bt.public_set(SET), bt.copy_generator(bt.as_committed(WITNESS)))
    assert row["valid"] == "0", row
    assert "tool combined_gripper of arm module_arm: its last box cups" in row["invalid_because"]


def test_a_nose_off_the_tool_axis_is_refused():
    lay = bt.layout(WITNESS)
    tool(lay, "bolt_arm", "nutrunner")["boxes"][-1]["pos"][0] = 0.05
    row = bt.score_set(bt.public_set(SET), bt.copy_generator(lay))
    assert row["valid"] == "0" and "tool nutrunner of arm bolt_arm" in row["invalid_because"], row


if __name__ == "__main__":
    sys.exit(bt.run([test_a_tool_that_reaches_its_working_point_is_checked,
                     test_a_short_nose_is_refused_with_the_tool_named,
                     test_the_committed_witness_is_refused_for_its_cups,
                     test_a_nose_off_the_tool_axis_is_refused]))
