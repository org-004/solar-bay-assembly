#!/usr/bin/env python3
"""Task 242 (R3): each variant's floor, bay 0, as s off 234's floor at 9 and at 8 and as s a
module on the mix ((d9 + d8) / 17). Reads the floor files beside this script.

    python3 -I docs/rover-cell-pin-floor/table.py
"""

import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = (
    ("234's floor (pin_arm_c swages only, moves as 234)", "tools234"),
    ("R1: pin_arm_c locates, pins and swages", "c_pins"),
    ("R2: 0 s moves, 234's tools", "tools234_no_moves"),
    ("R2: 0 s moves, R1's tools", "c_pins_no_moves"),
)
SUM = re.compile(
    r"Sum over the stages: free ([\d.]+) \(floor ([\d.]+)\), as set ([\d.]+) "
    r"\(floor ([\d.]+)\); process bound ([\d.]+)"
)


def sums(name, n):
    text = open(os.path.join(HERE, "floor_%s_%s.md" % (n, name))).read()
    best_f, floor_f, best_s, floor_s, proc = (float(x) for x in SUM.search(text).groups())
    return best_f, floor_f, best_s, floor_s, proc


def main():
    figs = {(name, n): sums(name, n) for _, name in ROWS for n in ("v13", "v13_m8")}
    for col, label in ((0, "free"), (2, "as set")):
        print(
            "\n%s (bay 0, Σ of the three stages; every figure a bound, a floor change, not a plan):\n"
            % label
        )
        print(
            "| variant | floor at 9 | Δ9 | floor at 8 | Δ8 | s a module on the mix (Δ9 + Δ8) / 17 | proven |"
        )
        print("|---|---:|---:|---:|---:|---:|---|")
        b9, b8 = figs[(ROWS[0][1], "v13")][col], figs[(ROWS[0][1], "v13_m8")][col]
        for text, name in ROWS:
            f9, f8 = figs[(name, "v13")], figs[(name, "v13_m8")]
            d9, d8 = f9[col] - b9, f8[col] - b8
            proven = f9[col] == f9[col + 1] and f8[col] == f8[col + 1]
            print(
                "| %s | %.2f | %+.2f | %.2f | %+.2f | %+.2f | %s |"
                % (
                    text,
                    f9[col],
                    d9,
                    f8[col],
                    d8,
                    (d9 + d8) / 17.0,
                    "yes, both"
                    if proven
                    else "gap: 9 %.2f, 8 %.2f" % (f9[col] - f9[col + 1], f8[col] - f8[col + 1]),
                )
            )
    print(
        "\nPure process bound (Σ over the stages of the larger of the most process one arm "
        "must do and the total over 3 arms; no moves, no legs):\n"
    )
    print("| tools | at 9 | at 8 |")
    print("|---|---:|---:|")
    for text, name in (
        (ROWS[0][0].split(" (")[0].replace("'s floor", "'s tools"), "tools234"),
        ("R1's tools", "c_pins"),
    ):
        print("| %s | %.2f | %.2f |" % (text, figs[(name, "v13")][4], figs[(name, "v13_m8")][4]))


if __name__ == "__main__":
    main()
