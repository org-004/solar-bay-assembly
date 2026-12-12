#!/usr/bin/env python3
"""The figures of a mixed run from plan_layout --summary (run 295).

  python3 -I docs/rover-cell-line-mixed/six.py SUMMARY.txt...

For each summary: its bays' counts and intervals, the steady interval of each
count, the changeover each way (ChangeoverOf, run 206), the least clearances,
the exit code, and the six-bay seconds a module: bay 0's tube_in start to the
last bay's bay_out end over all modules (the scorecard's s_per_module_six,
layout/scorecard_mix.cc), beside the two-plan figure (cycle_s at 9 + at 8,
over 17 modules).
"""

import re
import sys


def read(path):
    keys, events = {}, {}
    for line in open(path, encoding="utf-8"):
        m = re.match(r"bay_(\d+)_(tube_in|bay_out): ([-\d.]+) to ([-\d.]+) s", line)
        if m:
            events[(int(m.group(1)), m.group(2))] = (float(m.group(3)), float(m.group(4)))
            continue
        m = re.match(r"([a-z_0-9]+): (.*)", line.strip())
        if m:
            keys.setdefault(m.group(1), m.group(2))
    return keys, events


def main():
    for path in sys.argv[1:]:
        keys, events = read(path)
        bays = int(keys["bays"])
        counts = [int(keys["bay_%d_modules" % b]) for b in range(bays)]
        span = events[(bays - 1, "bay_out")][1] - events[(0, "tube_in")][0]
        print(path)
        print("  bays:", ",".join(map(str, counts)), " exit:", keys.get("exit"))
        print("  intervals:", " ".join(keys["bay_%d_interval_s" % b] for b in range(bays)))
        for k in sorted(keys):
            if k.startswith(("steady_s_", "changeover_s_", "least_")):
                print("  %s: %s" % (k, keys[k]))
        print(
            "  span_s: %.2f over %d modules: %.3f s a module"
            % (span, sum(counts), span / sum(counts))
        )


if __name__ == "__main__":
    main()
