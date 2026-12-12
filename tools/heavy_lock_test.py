#!/usr/bin/env python3
"""The test of the heavy-process lock in tools/bazel (task 286); core:heavy_lock_test has the C++ half.

    bazel test //tools:heavy_lock_test     (or: python3 tools/heavy_lock_test.py)

A fake memory.max (SBA_MEMORY_MAX_FILE), a fake Bazel (BAZEL_REAL, which prints what it
sees) and a lock file of its own (SBA_HEAVY_LOCK_FILE) stand in for the container; a
`flock -x` holder stands in for a plan_layout started by hand.
"""

import os
import shutil
import subprocess
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
MIB = 1048576


@unittest.skipUnless(shutil.which("flock"), "util-linux flock")
class HeavyLockTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.ws = os.path.join(self.dir.name, "ws")
        os.makedirs(os.path.join(self.ws, "tools"))
        for name in ("bazel", "memory_budget.sh"):
            shutil.copy(os.path.join(HERE, name), os.path.join(self.ws, "tools", name))
        self.lock = os.path.join(self.dir.name, "heavy.lock")
        self.fake = os.path.join(self.dir.name, "real")
        with open(self.fake, "w") as f:
            f.write(
                '#!/bin/sh\necho "ran $* HELD=$SBA_HEAVY_HELD"\n'
                'for fd in /proc/$$/fd/*; do readlink "$fd"; done | grep -c "heavy.lock$" || true\n'
            )
        os.chmod(self.fake, 0o755)
        self.limit = os.path.join(self.dir.name, "memory.max")
        with open(self.limit, "w") as f:
            f.write(str(6656 * MIB) + "\n")
        self.holders = []
        self.addCleanup(lambda: [self.end(h) for h in self.holders])

    @staticmethod
    def end(holder):
        """flock may run its command as a child that keeps the lock: end the group."""
        try:
            os.killpg(holder.pid, 9)
        except ProcessLookupError:
            pass
        holder.wait()

    def env(self, **extra):
        env = {
            k: v
            for k, v in os.environ.items()
            if k not in ("GITHUB_ACTIONS", "SBA_HEAVY_PARALLEL", "SBA_HEAVY_HELD")
        }
        env.update(
            SBA_MEMORY_MAX_FILE=self.limit, BAZEL_REAL=self.fake, SBA_HEAVY_LOCK_FILE=self.lock
        )
        env.update(extra)
        return env

    def hold(self, mode="-x"):
        """A process holding the lock: `flock -x LOCK sleep` (shared with -s)."""
        p = subprocess.Popen(["flock", mode, self.lock, "sleep", "60"], start_new_session=True)
        self.holders.append(p)
        for _ in range(100):  # until it holds
            if subprocess.run(["flock", "-x", "-n", self.lock, "true"]).returncode != 0:
                return p
            time.sleep(0.05)
        self.fail("the holder never took the lock")

    def start(self, *args, **extra):
        return subprocess.Popen(
            [os.path.join(self.ws, "tools", "bazel"), *args],
            env=self.env(**extra),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

    def finishes_within(self, p, seconds):
        try:
            return p.communicate(timeout=seconds)
        except subprocess.TimeoutExpired:
            return None

    def test_light_commands_do_not_wait(self):
        self.hold()
        for args in (
            ["query", "//layout:all"],
            ["info"],
            ["version"],
            ["shutdown"],
            ["--output_base=/x", "query", "//..."],
            ["clean"],
            ["cquery", "//..."],
        ):
            out = self.finishes_within(self.start(*args), 10)
            self.assertIsNotNone(out, args)
            self.assertEqual(out[1], "", args)
            self.assertIn("ran " + " ".join(args), out[0])

    def test_build_waits_for_a_heavy_process_names_it_and_goes_on_when_it_ends(self):
        for command in ("build", "test", "run", "coverage"):
            holder = self.hold()
            p = self.start("--output_base=/x", command, "//layout:plan_layout")
            self.assertIsNone(self.finishes_within_poll(p, 1.0), command + " did not wait")
            line = p.stderr.readline()
            self.assertIn("tools/bazel: waiting for ", line)
            self.assertIn(
                str(holder.pid), line
            )  # flock holds the lock itself, with sleep as its child
            self.assertIn("flock -x " + self.lock + " sleep 60", line)
            self.assertIn("SBA_HEAVY_PARALLEL=1", line)
            self.end(holder)
            out, err = p.communicate(timeout=20)
            self.assertEqual(p.returncode, 0)
            self.assertIn("ran --output_base=/x %s //layout:plan_layout HELD=1" % command, out)
            self.assertEqual(err, "")

    def finishes_within_poll(self, p, seconds):
        """None while p is still running after `seconds`; else its output."""
        time.sleep(seconds)
        if p.poll() is None:
            return None
        return p.communicate()

    def test_the_command_does_not_hold_the_lock_descriptor(self):
        out, _ = self.finishes_within(self.start("build", "//x"), 10)
        self.assertTrue(out.splitlines()[-1] == "0", out)  # flock -o closed it for Bazel

    def test_bazel_commands_do_not_wait_for_each_other(self):
        self.hold("-s")
        out = self.finishes_within(self.start("build", "//x"), 10)
        self.assertIsNotNone(out)
        self.assertEqual(out[1], "")

    def test_a_heavy_process_waits_for_a_bazel_command(self):
        # Bazel's side of the lock is shared: an exclusive taker cannot have it.
        self.hold("-s")
        self.assertNotEqual(subprocess.run(["flock", "-x", "-n", self.lock, "true"]).returncode, 0)

    def test_escapes_and_a_held_parent_do_not_wait(self):
        self.hold()
        for extra in ({"SBA_HEAVY_PARALLEL": "1"}, {"SBA_HEAVY_HELD": "1"}):
            out = self.finishes_within(self.start("build", "//x", **extra), 10)
            self.assertIsNotNone(out, extra)
            self.assertEqual(out[1], "")

    def test_no_memory_limit_or_github_actions_means_no_lock(self):
        self.hold()
        with open(self.limit, "w") as f:
            f.write("max\n")
        self.assertIsNotNone(self.finishes_within(self.start("build", "//x"), 10))
        with open(self.limit, "w") as f:
            f.write(str(6656 * MIB) + "\n")
        self.assertIsNotNone(
            self.finishes_within(self.start("build", "//x", GITHUB_ACTIONS="true"), 10)
        )

    def test_an_unusable_lock_file_runs_bazel(self):
        out = self.finishes_within(
            self.start("build", "//x", SBA_HEAVY_LOCK_FILE="/nonexistent/dir/heavy.lock"), 10
        )
        self.assertIsNotNone(out)
        self.assertIn("ran build //x", out[0])


if __name__ == "__main__":
    unittest.main()
