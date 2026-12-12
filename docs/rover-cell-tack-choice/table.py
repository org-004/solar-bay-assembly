#!/usr/bin/env python3
"""R2's table (task 500): each way of holding a module on the chosen line, from its count's record
(count_faults --look-miss 0 --out): the faults at a look miss of 0 (the program's figure), the exact
Poisson 95 % interval, the tacked stage's faults apart, the faults by kind, and the record's total at
the looks table's rates beside.

  python3 -I docs/rover-cell-tack-choice/table.py NAME=RECORD.json[:S1,S2[:MASS]] ...   (from the root)

S1,S2: seconds a module over the mix on planner seeds 1 and 2; MASS: platforms a / b in kg.
"""

import json
import os
import sys

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rover-cell-tack-count")
)
from table import interval  # noqa: E402  (task 454's exact interval)


def main(argv):
    print(
        "| pattern | faults (look miss 0) | per 1,000 (95 %) | tacked stage | by kind | at the table's look rates | "
        "s a module, seed 1 / 2 | platforms a / b kg |"
    )
    print("|---|---|---|---|---|---|---|---|")
    for arg in argv[1:]:
        name, rest = arg.split("=", 1)
        parts = rest.split(":")
        r = json.load(open(parts[0]))
        m = r["modules"]
        zero = [s for s in r["looks"]["sweep"] if s["rate"] == 0.0][0]
        n = zero["faults"]
        kinds = zero["by_kind"]
        nt = sum(v for k, v in kinds.items() if k.startswith("tack_"))
        lo, hi = interval(n)
        print(
            "| %s | %d in %d | %.1f (%.1f-%.1f) | %d | %s | %d | %s | %s |"
            % (
                name,
                n,
                m,
                1000.0 * n / m,
                1000.0 * lo / m,
                1000.0 * hi / m,
                nt,
                ", ".join("%s %d" % kv for kv in sorted(kinds.items())) or "none",
                r["faults_total"],
                parts[1].replace(",", " / ") if len(parts) > 1 else "-",
                parts[2] if len(parts) > 2 else "-",
            )
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
