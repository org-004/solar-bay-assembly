#!/usr/bin/env python3
"""The test of tools/memory_budget.sh and tools/bazel (task 233).

    bazel test //tools:memory_budget_test     (or: python3 tools/memory_budget_test.py)

A fake memory.max (SBA_MEMORY_MAX_FILE) and a fake Bazel (BAZEL_REAL, which prints
its arguments) stand in for the container and the real binary.
"""

import os
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
MIB = 1048576


class Case(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.fake = os.path.join(self.dir.name, "real")
        with open(self.fake, "w") as f:
            f.write('#!/bin/sh\necho "$@"\n')
        os.chmod(self.fake, 0o755)

    def env(self, limit, **extra):
        env = {
            k: v
            for k, v in os.environ.items()
            if k not in ("GITHUB_ACTIONS", "SBA_MEMORY_MAX_FILE")
        }
        path = os.path.join(self.dir.name, "memory.max")
        if os.path.exists(path):
            os.remove(path)
        if limit is not None:
            with open(path, "w") as f:
                f.write(limit + "\n")
        env["SBA_MEMORY_MAX_FILE"] = path  # absent when limit is None
        env["BAZEL_REAL"] = self.fake
        env.update(extra)
        return env

    def budget(self, limit, **extra):
        return subprocess.run(
            [os.path.join(HERE, "memory_budget.sh")],
            env=self.env(limit, **extra),
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()


class MemoryBudgetTest(Case):
    def test_numeric_limit_less_2048_mib(self):
        self.assertEqual(self.budget(str(6450 * MIB)), "4402")
        self.assertEqual(self.budget(str(6656 * MIB)), "4608")

    def test_floor_is_1024_mib(self):
        self.assertEqual(self.budget(str(3072 * MIB)), "1024")
        self.assertEqual(self.budget(str(3071 * MIB)), "1024")
        self.assertEqual(self.budget(str(1000 * MIB)), "1024")
        self.assertEqual(self.budget(str(3073 * MIB)), "1025")

    def test_no_budget_without_a_limit(self):
        self.assertEqual(self.budget("max"), "")
        self.assertEqual(self.budget(None), "")

    def test_no_budget_on_github_actions(self):
        self.assertEqual(self.budget(str(6450 * MIB), GITHUB_ACTIONS="true"), "")


class BazelWrapperTest(Case):
    """tools/bazel, copied with memory_budget.sh into a scratch workspace."""

    def setUp(self):
        super().setUp()
        self.ws = os.path.join(self.dir.name, "ws")
        os.makedirs(os.path.join(self.ws, "tools"))
        for name in ("bazel", "memory_budget.sh"):
            shutil.copy(os.path.join(HERE, name), os.path.join(self.ws, "tools", name))
        self.rc = os.path.join(self.ws, "bazel-memory.bazelrc")

    def run_bazel(self, limit, *args, **extra):
        return subprocess.run(
            [os.path.join(self.ws, "tools", "bazel"), *args],
            env=self.env(limit, **extra),
            capture_output=True,
            text=True,
            check=True,
        ).stdout.split()

    def read_rc(self):
        with open(self.rc) as f:
            return f.read()

    def test_the_budget_goes_to_an_rc_file_and_the_arguments_pass_unchanged(self):
        args = ["test", "--config=agent", "//tools/..."]
        self.assertEqual(self.run_bazel(str(6450 * MIB), *args), args)
        self.assertEqual(self.read_rc(), "build --local_resources=memory=4402\n")

    def test_the_file_follows_the_limit_and_an_unchanged_file_is_not_rewritten(self):
        self.run_bazel(str(6450 * MIB), "info")
        os.utime(self.rc, (1, 1))
        self.run_bazel(str(6450 * MIB), "info")
        self.assertEqual(os.stat(self.rc).st_mtime, 1)
        self.run_bazel(str(6656 * MIB), "info")
        self.assertEqual(self.read_rc(), "build --local_resources=memory=4608\n")

    def test_no_file_with_no_limit_or_on_ci(self):
        for limit, extra in (
            ("max", {}),
            (None, {}),
            (str(6450 * MIB), {"GITHUB_ACTIONS": "true"}),
        ):
            self.run_bazel(str(6450 * MIB), "info")  # a file left by an earlier command
            self.assertTrue(os.path.exists(self.rc))
            self.assertEqual(self.run_bazel(limit, "test", "//a", **extra), ["test", "//a"])
            self.assertFalse(os.path.exists(self.rc))


if __name__ == "__main__":
    unittest.main()
