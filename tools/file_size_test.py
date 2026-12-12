#!/usr/bin/env python3
"""Every tracked .cc is at most 1,000 lines, every .h at most 600, and every .h
opens with a comment (its first non-blank line starts with //).

    bazel test //tools:file_size_test

A file of tools/file_size_exceptions.txt ("<lines> <path>") may be longer, up
to its listed length. The list only goes down: a listed file that grew past
its cap, that is now shorter than its cap, or that is gone fails the test, and
the failure prints the lines the list should hold. The test reads the whole
checkout (git ls-files in the checkout that the exceptions file, its data,
really lies in), so it is tagged external and local: never cached, never
sandboxed.
"""

import os
import subprocess
import sys

LIMITS = {".cc": 1000, ".h": 600}
EXCEPTIONS = "tools/file_size_exceptions.txt"


def workspace():
    """The checkout: the top of the git work tree that holds the real file
    behind the exceptions file's runfile (or behind this file, run by hand)."""
    here = os.path.dirname(os.path.abspath(__file__))
    data = os.path.join(os.path.dirname(here), EXCEPTIONS)
    real = os.path.realpath(data if os.path.exists(data) else __file__)
    return subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=os.path.dirname(real),
        check=True,
        stdout=subprocess.PIPE,
        text=True,
    ).stdout.strip()


def read_exceptions(root):
    caps = {}
    with open(os.path.join(root, EXCEPTIONS)) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                n, path = line.split(None, 1)
                caps[path] = int(n)
    return caps


def check(root, files, caps):
    """(problems, the lines the exceptions list should hold)."""
    problems, should = [], []
    for path in files:
        ext = os.path.splitext(path)[1]
        if ext not in LIMITS:
            continue
        full = os.path.join(root, path)
        if not os.path.isfile(full):
            continue
        with open(full, encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
        n, limit = len(lines), LIMITS[ext]
        if ext == ".h":
            first = next((l.strip() for l in lines if l.strip()), "")
            if not first.startswith("//"):
                problems.append("%s: does not open with a // comment" % path)
        if path in caps and n > limit:
            should.append("%d %s" % (min(n, caps[path]), path))
        if path in caps:
            cap = caps[path]
            if n > cap:
                problems.append(
                    "%s: %d lines, above its cap %d (and the limit %d); shorten it"
                    % (path, n, cap, limit)
                )
            elif n < cap:
                problems.append(
                    "%s: %d lines, below its cap %d: lower or remove its line" % (path, n, cap)
                )
        elif n > limit:
            problems.append(
                "%s: %d lines, above the limit %d; shorten or split it" % (path, n, limit)
            )
    for path in sorted(set(caps) - set(f for f in files if os.path.isfile(os.path.join(root, f)))):
        problems.append("%s: listed but gone: remove its line" % path)
    return problems, should


def main():
    root = workspace()
    files = subprocess.run(
        ["git", "ls-files", "-z"], cwd=root, check=True, stdout=subprocess.PIPE, text=True
    ).stdout.split("\0")
    files = [f for f in files if f]
    problems, should = check(root, files, read_exceptions(root))
    for p in problems:
        print(p)
    if problems:
        print(
            "\n%s should hold (a file that grew keeps its cap; a new one is not added):"
            % EXCEPTIONS
        )
        print("\n".join(should))
        return 1
    print("file_size_test: %d files ok" % len(files))
    return 0


if __name__ == "__main__":
    sys.exit(main())
