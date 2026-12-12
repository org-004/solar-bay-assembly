#!/usr/bin/env python3
"""The test of tools/ci_red.py on Bazel output written here; no network.

bazel test //tools:ci_red_test     (or: python3 tools/ci_red_test.py)
"""

import unittest

import ci_red

LOG = """INFO: Build completed, 2 tests FAILED, 100 total actions
//bay:foo_test                                   (cached) PASSED in 3.1s
//layout:scorecard_test                                   TIMEOUT in 900.0s
  /root/.cache/bazel/x/testlogs/layout/scorecard_test/test.log
//physics:physics_pair_test                               FAILED in 12.3s
//physics:physics_pair_test                               FAILED in 12.3s
//kpi:x_test                                     FAILED TO BUILD
""".splitlines(True)


class CiRedTest(unittest.TestCase):
    def test_failed_tests_once_each_in_order(self):
        self.assertEqual(
            ci_red.failed_tests(LOG),
            [
                ("//layout:scorecard_test", "TIMEOUT"),
                ("//physics:physics_pair_test", "FAILED"),
                ("//kpi:x_test", "FAILED TO BUILD"),
            ],
        )

    def test_off_main_no_range(self):
        out, title = ci_red.report(LOG, {"GITHUB_REF": "refs/pull/1/merge"})
        self.assertEqual(out[0], "Failed tests (3):")
        self.assertEqual(
            title, "Red: //layout:scorecard_test, //physics:physics_pair_test, //kpi:x_test"
        )

    def test_build_error_without_results(self):
        out, title = ci_red.report(["ERROR: /x/BUILD.bazel:3:8: Compiling a.cc failed\n"], {})
        self.assertEqual(out[1], "  ERROR: /x/BUILD.bazel:3:8: Compiling a.cc failed")
        self.assertEqual(title, "Red: the build")

    def test_other_step(self):
        _, title = ci_red.report(["INFO: Build completed successfully\n"], {})
        self.assertEqual(title, "Red: a step other than the tests")


if __name__ == "__main__":
    unittest.main()
