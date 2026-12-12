"""Fast budget selection and coverage regressions, without nested Bazel."""

import json
import unittest
from unittest.mock import patch

from fast_budgets import check, inventory, main, select, verify_reports


def rule(size="small", extra=""):
    attr = f'<string name="size" value="{size}"/>' if size else ""
    return f'<query><rule name="//pkg:test">{attr}{extra}</rule></query>'


class FastBudgetsTest(unittest.TestCase):
    def test_new_small_is_covered(self):
        self.assertEqual(inventory(rule()), ({"//pkg:test"}, set()))
        self.assertEqual(inventory(rule("large")), (set(), set()))
        with self.assertRaisesRegex(ValueError, "declare size"):
            inventory(rule(None))

    def test_deleting_last_covered_test_skips_bazel_test(self):
        with (
            patch("sys.argv", ["fast_budgets"]),
            patch("fast_budgets.Path.read_text", return_value=""),
            patch("fast_budgets.subprocess.check_output", return_value="<query/>"),
            patch("fast_budgets.subprocess.run") as run,
        ):
            main()
            run.assert_not_called()

    def test_cannot_trade_one_exception_for_another(self):
        with self.assertRaisesRegex(ValueError, "new exception"):
            select(rule("medium"), {"//pkg:test medium"}, {"//pkg:deleted medium"})

    def test_legacy_reasons_only_shrink(self):
        selected, reasons = inventory(rule("medium", '<string name="timeout" value="long"/>'))
        self.assertFalse(selected)
        self.assertEqual(reasons, {"//pkg:test medium", "//pkg:test timeout=long"})
        check(reasons, reasons, reasons)
        check(set(), set(), reasons)
        with self.assertRaisesRegex(ValueError, "new exception"):
            check(reasons, reasons, set())
        with self.assertRaisesRegex(ValueError, "stale"):
            check(set(), reasons, reasons)

    def test_sandbox_bypass_and_resource_overrides(self):
        for tag in ("no-sandbox", "local", "cpu:2", "resources:memory:900", "manual"):
            selected, reasons = inventory(
                rule(extra=f'<list name="tags"><string value="{tag}"/></list>')
            )
            self.assertFalse(selected)
            with self.assertRaisesRegex(ValueError, "unapproved"):
                check(reasons, set(), set())

    def test_memory_exception_must_still_be_needed(self):
        allowed = {"//pkg:test MEMORY"}
        self.assertEqual(select(rule(), allowed, allowed), (set(), {"//pkg:test"}))
        with self.assertRaisesRegex(ValueError, "stale"):
            select(rule("large"), allowed, allowed)
        passed = 'BUDGET {"target":"//pkg:test","size":"small","outcome":"PASS"}'
        with self.assertRaisesRegex(ValueError, "stale"):
            verify_reports({"//pkg:test"}, passed, "MEMORY")
        verify_reports({"//pkg:test"}, passed.replace("PASS", "MEMORY"), "MEMORY")

    def test_missing_or_failed_observer(self):
        targets = {"//pkg:test"}
        output = "BUDGET " + json.dumps(dict(target="//pkg:test", size="small", outcome="PASS"))
        verify_reports(targets, output)
        for bad in (
            "",
            output.replace("PASS", "CPU"),
            output.replace("small", "medium"),
            output.replace("//pkg:test", "//pkg:other"),
        ):
            with self.assertRaises(ValueError):
                verify_reports(targets, bad)


if __name__ == "__main__":
    unittest.main()
