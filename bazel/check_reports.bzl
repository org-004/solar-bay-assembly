"""check_reports: which one-posture layouts' checker reports a push makes.

A change to the checker (layout/layout_check*.cc, anything check_layout links)
remakes the report of every one-posture layout whose check_report rule a
build reaches, 125 to 310 s of CPU each (bazel/check_report.bzl). Run 225: a
push makes the reports of the chosen version's layouts only, those of the
version whose status in rover_cell/versions.json is "chosen" (its bay of 8
modules included); run 246: the candidates' reports are weekly too, so a
candidate added to versions.json costs a push nothing. Every other one-posture layout's rule is
tagged "manual" on a push (WEEKLY_TAGS, bazel/weekly.bzl) and its report, and
every test case that reads it, runs in the weekly run.

The default is weekly: a layout is made on a push only when it is named in
PER_PUSH_ONE_POSTURE_LAYOUTS, so a layout added to ONE_POSTURE_LAYOUTS alone
costs a push nothing.

When a version becomes the chosen one: add its layouts to
PER_PUSH_ONE_POSTURE_LAYOUTS below (with its version), and drop from the
tests' weekly filters any case of it that should run on every push.
CheckReportFile.EveryInPlayLayoutIsPerPush fails while the chosen version's
one-posture layout is missing here, and while a layout named here is not a
chosen version's. When a version is no longer chosen, take its layouts out of
the list: the cases that read their
reports must then be in a weekly filter (the push's test fails with "no
report" otherwise), and no_weekly_report_on_push's test fails if a target a
push builds still takes a weekly-only report as data.
"""

load("//tools:py3_test.bzl", "py3_test")

# The layouts with "one_posture_per_module", each with its check_report rule
# (layout/BUILD.bazel). A layout with the field and no rule fails
# CheckReportFile.EveryOnePostureLayoutHasItsFile (check_report_file_weekly_test).
ONE_POSTURE_LAYOUTS = [
    "rover_cell_v1",
    "rover_cell_v2",
    "rover_cell_v2_ma2",
    "rover_cell_v3",
    "rover_cell_v2_ma2_follow",
    "rover_cell_v2_ma2_pin3",
    "rover_cell_v4",
    "rover_cell_v4_m8",
    "rover_cell_v4_m10",
    "rover_cell_v5",
    "rover_cell_v5_c16",
    "rover_cell_r1",
    "rover_cell_r1h",
    "rover_cell_v6",
    "rover_cell_v6_two",
    "rover_cell_v7",
    "rover_cell_v8",
    "rover_cell_v8_m8",
    "rover_cell_v8_ta",
    "rover_cell_v8_ta_m8",
    "rover_cell_v9",
    "rover_cell_v9_two",
    "rover_cell_v10",
    "rover_cell_v11",
    "rover_cell_v11_m8",
    "rover_cell_v12",
    "rover_cell_v12_m8",
    "rover_cell_v13",
    "rover_cell_v13_m8",
    "rover_cell_v13_r12",  # run 222, candidate, not registered
    "rover_cell_v13_m8_r12",  # run 222, candidate, not registered
    "rover_cell_v13_topp",  # run 240, candidate, not registered
    "rover_cell_v13_m8_topp",  # run 240, candidate, not registered
    "rover_cell_v14",
    "rover_cell_v14_m8",
    "rover_cell_v15",
    "rover_cell_v15_m8",
    "rover_cell_v15_legs",
    "rover_cell_v15_legs_m8",
    "rover_cell_v15_legs_pin_d",  # task 272 candidate, not chosen
    "rover_cell_v15_legs_pin_d_m8",
    "rover_cell_v16_legs",
    "rover_cell_v16_legs_m8",
    "rover_cell_v17_legs",
    "rover_cell_v17_legs_m8",
]

# The chosen version's layouts (rover_cell/versions.json, 12-06): their
# reports are made on every push. Nothing else is (the candidates' are weekly).
#
# Run 284: the chosen version is a line (rover_cell_line_f, no one-posture
# layout, its report made by the tests themselves); the newest version with a
# one-posture layout, v46, stays per push as the reference of the push's cases.
PER_PUSH_ONE_POSTURE_LAYOUTS = [
    "rover_cell_v17_legs",  # v46, the reference while a line is chosen
    "rover_cell_v17_legs_m8",  # v46 (its bay of 8 modules)
]

WEEKLY_ONE_POSTURE_LAYOUTS = [n for n in ONE_POSTURE_LAYOUTS if n not in PER_PUSH_ONE_POSTURE_LAYOUTS]

def report_files(names):
    """The check_report targets of the layouts named."""
    return ["//layout:check_report_" + n for n in names]

def gtest_name(layout):
    """A layout's name as the tests parameterized by layout print it: rover_cell_v8_ta -> RoverCellV8Ta."""
    return "".join([p.capitalize() for p in layout.split("_")])

def no_weekly_report_on_push(name):
    """A test that fails when a target `bazel test //...` builds on a push takes a weekly-only report.

    Called at the end of a BUILD file whose targets may take check_report
    targets (layout/ and physics/, the only packages check_report's visibility
    admits): every rule of the package so far that a push builds (neither
    "manual" nor "weekly" among its tags) is the scope of a genquery for the
    check_report rules tagged "weekly" in their dependencies, and the test
    fails unless that list is empty (run 225 R4; the leak 675b803 fixed).
    """
    scope = []
    for r in native.existing_rules().values():
        tags = r.get("tags", [])
        if "manual" in tags or "weekly" in tags:
            continue
        scope.append(":" + r["name"])
    native.genquery(
        name = name + "_reaches",
        expression = "attr(tags, '\\bweekly\\b', kind('check_report rule', deps(set(%s))))" % " ".join([
            "//%s%s" % (native.package_name(), s)
            for s in scope
        ]),
        scope = scope,
    )
    py3_test(
        name = name,
        size = "small",
        main = "//bazel:no_weekly_report_test.py",
        data = [":" + name + "_reaches"],
        args = ["$(rootpath :%s_reaches)" % name],
    )
