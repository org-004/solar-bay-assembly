"""records/mix_sweep.txt equal to a fresh run (task 200): placement_sweep --mix --sweep N
with the record's draws and seed, its `measure sweep` lines (each type's draws counted,
within every limit, median and p95 seconds) the same as the record's. The record is what
the KPI placed_ok reads (kpi/field_placement.py); after a change to the placement,
rewrite it from the root of the repository with

    bazel run --config=opt //field_placement:placement_sweep -- --mix --sweep 100 \\
        > field_placement/records/mix_sweep.txt

Run by Bazel in the runfiles tree (weekly, bazel/weekly.bzl).
"""

import os
import re
import subprocess
import sys


def sweep_lines(text):
    return [l for l in text.splitlines() if l.startswith("measure sweep ")]


def main():
    with open(os.path.join("field_placement", "records", "mix_sweep.txt"), encoding="utf-8") as f:
        want = sweep_lines(f.read())
    m = re.match(r"measure sweep bay \d draws (\d+) seed (\d+)", want[0]) if want else None
    if not m:
        print("FAIL: the record has no measure sweep lines")
        return 1
    p = subprocess.run([os.path.join("field_placement", "placement_sweep"), "--mix", "--sweep", m.group(1),
                        "--seed", m.group(2)], stdout=subprocess.PIPE, text=True)
    got = sweep_lines(p.stdout)
    if p.returncode != 0 or got != want:
        print("FAIL: exit %d; the record:\n%s\na fresh run:\n%s" % (p.returncode, "\n".join(want), "\n".join(got)))
        return 1
    print("mix_sweep_weekly_test: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
