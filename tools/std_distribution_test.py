#!/usr/bin/env python3
"""Purpose: Keep the standard library's random distributions out of C++ tests, so that a
test draws the same numbers on every standard library. The distributions differ between
libstdc++, libc++ and Microsoft's for one seed; core/portable_random.h's draws do not.

    bazel test //tools:std_distribution_test

The test reads the whole checkout (git grep where this file really lies), so it is tagged
external: never cached.
"""

import os
import subprocess
import sys

PATTERN = r"std::[a-z_]+_distribution"


def main():
    here = os.path.dirname(os.path.realpath(__file__))
    found = subprocess.run(
        ["git", "grep", "-nE", PATTERN, "--", "*_test.cc", "*_test.h"],
        cwd=subprocess.check_output(
            ["git", "rev-parse", "--show-toplevel"], cwd=here, text=True
        ).strip(),
        stdout=subprocess.PIPE,
        text=True,
    )
    if found.returncode not in (0, 1):
        return found.returncode
    if found.stdout:
        print(found.stdout, end="")
        print(
            "\nA test draws from core/portable_random.h (cell::UniformReal, cell::UniformIndex, "
            "cell::NormalDraw), not from a std:: distribution."
        )
        return 1
    print("std_distribution_test: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
