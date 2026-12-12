#!/usr/bin/env python3
"""Task 234 (R3): models directories with the KR 210 (models/arm.xml) as it was before task 227.

    python3 -I docs/rover-cell-v41-time/old_kr210.py <runfiles models dir> <out dir>

Writes two copies of the models directory (symlinks resolved):
  <out>/armature  v41's arm.xml with each joint's armature and damping back at main's pre-227
                  figures (400 400 300 40 40 10 kg m^2; damping 200 200 200 20 20 10), its
                  torque limits (forcerange) kept: the armature's own effect;
  <out>/pre227    arm.xml as it was at 3bb4d61^ whole (armature, damping, gains, torque limits).
Run from the repository root (it reads `git show 3bb4d61^:models/arm.xml`).
"""

import re
import shutil
import subprocess
import sys

NEW = [
    ("874.18", "267"),
    ("658.12", "251"),
    ("559.99", "356"),
    ("99.95", "47.7"),
    ("120.7", "57.5"),
    ("45.12", "37.3"),
]
OLD = [("400", "200"), ("400", "200"), ("300", "200"), ("40", "20"), ("40", "20"), ("10", "10")]


def main(argv):
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    src, out = argv[1], argv[2]
    for name in ("armature", "pre227"):
        dst = "%s/%s" % (out, name)
        shutil.rmtree(dst, ignore_errors=True)
        shutil.copytree(src, dst, symlinks=False)
    path = "%s/armature/arm.xml" % out
    s = open(path).read()
    for (na, nd), (oa, od) in zip(NEW, OLD):
        a = 'armature="%s" damping="%s"' % (na, nd)
        if s.count(a) != 1:
            raise SystemExit("arm.xml: %s not found once" % a)
        s = s.replace(a, 'armature="%s" damping="%s"' % (oa, od))
    open(path, "w").write(s)
    old = subprocess.run(
        ["git", "show", "3bb4d61^:models/arm.xml"], check=True, capture_output=True, text=True
    ).stdout
    open("%s/pre227/arm.xml" % out, "w").write(old)
    print("wrote %s/armature and %s/pre227" % (out, out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
