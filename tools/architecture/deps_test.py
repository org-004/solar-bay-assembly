#!/usr/bin/env python3
"""deps_test.py

Shows that tools/architecture/deps.py refuses a dependency against the
directions of ADR 0026: a program's directory may use interfaces/ and the
groups of src/ that deps.json allows it, never another program's directory;
interfaces/ uses nothing of a program or of src/; src/ uses nothing of a
program's directory. Step 4 of tools/architecture/ci.sh runs it.

Each case copies the files deps.py reads (the build files, deps.json, src/,
tests/, the .cc files of tools/ and the package directories) into a fresh git
repository in a temporary directory, makes one wrong edit there, and checks
that deps.analyse() reports the rule it breaks. The copy without an edit must
pass. Nothing is written into the checkout. Needs git and Python 3; about
five seconds.

Exit codes: 0 every case behaved; 1 a case did not (printed).
"""
import sys

if __name__ == "__main__" and sys.path and sys.path[0] == __import__("os").path.dirname(
        __import__("os").path.abspath(__file__)):
    del sys.path[0]

import os
import shutil
import subprocess
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deps  # noqa: E402

# (name, [(path, old text, new text)], words that one problem line of the
# result must all contain).
CASES = [
    ("include from one program's directory into another's",
     [("layout_gen/row_offsets.cc", '#include "core/portable_random.h"\n',
           '#include "core/portable_random.h"\n#include "rover_cell/tube_reach.h"\n')],
     ["layout_gen/row_offsets.cc", "rover_cell/tube_reach.h", "group layout_gen may not include "
      "group rover_cell"]),
    ("Bazel dep from one program's package on another's",
     [("field_placement/BUILD.bazel", 'deps = ["//core:profile"],',
           'deps = ["//core:profile", "//rover_cell:tube_reach"],')],
     ["//field_placement:row_travel", "//rover_cell:tube_reach", "rule j"]),
    ("include from interfaces/ into a program's directory",
     [("interfaces/rover_envelope.cc", '#include "interfaces/rover_envelope.h"\n',
           '#include "interfaces/rover_envelope.h"\n#include "rover_cell/tube_reach.h"\n')],
     ["interfaces/rover_envelope.cc", "group interfaces may not include group rover_cell"]),
    ("include from interfaces/ into src/",
     [("interfaces/rover_envelope.cc", '#include "interfaces/rover_envelope.h"\n',
           '#include "interfaces/rover_envelope.h"\n#include "core/profile.h"\n')],
     ["interfaces/rover_envelope.cc", "group interfaces may not include group base"]),
    ("include from src/ into a program's directory",
     [("core/profile.cc", '#include "core/profile.h"\n',
           '#include "core/profile.h"\n#include "field_placement/row_travel.h"\n')],
     ["core/profile.cc", "group base may not include group field_placement"]),
    ("Bazel dep from the top package on a program's package",
     [("BUILD.bazel", '    name = "profile",\n    srcs = ["core/profile.cc"],\n    hdrs = ["core/profile.h"],\n',
           '    name = "profile",\n    srcs = ["core/profile.cc"],\n    hdrs = ["core/profile.h"],\n'
           '    deps = ["//layout_gen:row_offsets"],\n')],
     ["//core:profile", "//layout_gen:row_offsets", "rule j"]),
]


def copy_tree(dst):
    """The files deps.py reads, into a fresh git repository at dst."""
    rules = deps.load_rules()
    dirs = deps.package_dirs(rules)
    for f in deps.tracked_files():
        if f in ("BUILD.bazel", "tools/architecture/deps.json") or deps.is_source(f, dirs) \
                or deps.in_package_dir(f, dirs):
            os.makedirs(os.path.join(dst, os.path.dirname(f)), exist_ok=True)
            shutil.copyfile(os.path.join(deps.ROOT, f), os.path.join(dst, f))
    subprocess.run(["git", "init", "-q", dst], check=True)
    subprocess.run(["git", "-C", dst, "add", "-A"], check=True)


def edit(root, path, old, new):
    full = os.path.join(root, path)
    with open(full, encoding="utf-8") as f:
        text = f.read()
    if text.count(old) != 1:
        raise SystemExit("deps_test.py: %s does not hold the text to replace once: %r" % (path, old))
    with open(full, "w", encoding="utf-8") as f:
        f.write(text.replace(old, new))


def main():
    failed = []
    with tempfile.TemporaryDirectory() as tmp:
        base = os.path.join(tmp, "base")
        copy_tree(base)
        problems = deps.analyse(base).problems
        if problems:
            failed.append("the copy without an edit: %d problems, the first: %s"
                          % (len(problems), problems[0]))
        else:
            print("ok: the copy without an edit passes")
        for i, (name, edits, words) in enumerate(CASES):
            root = os.path.join(tmp, "case%d" % i)
            shutil.copytree(base, root)
            for path, old, new in edits:
                edit(root, path, old, new)
            problems = deps.analyse(root).problems
            hits = [p for p in problems if all(w in p for w in words)]
            if hits:
                print("ok: %s is refused: %s" % (name, hits[0]))
            else:
                failed.append("%s is not refused as expected (%s); deps.py found: %s"
                              % (name, " / ".join(words), problems or "nothing"))
    for f in failed:
        print("FAILED: " + f)
    print("deps_test.py: %s" % ("ok" if not failed else "FAILED"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
