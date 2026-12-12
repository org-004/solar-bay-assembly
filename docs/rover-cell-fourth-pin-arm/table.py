#!/usr/bin/env python3
"""Task 272: R1's and R3's tables from the floor files here (251's form, on v44's sets).

    python3 -I docs/rover-cell-fourth-pin-arm/table.py

Every figure is a bound (a floor change, not a plan), bay 0, Σ of the three stages, seed 1's
committed plans of rover_cell_v15_legs (9) and rover_cell_v15_legs_m8 (8); s a module on the mix
is (Δ9 + Δ8) / 17. Δ uses the solver's lower bounds (251's and 247's tables); where a floor is
not proven its best span is beside it. What binds is parsed by 251's `table.py` (imported).
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "rover-cell-pin-chain"))
import table as t251  # noqa: E402  (251's: parse, binding)

TYPES = (("v15_legs", "9"), ("v15_legs_m8", "8"))
t251.TYPES = TYPES
F = lambda p: os.path.join(HERE, "floor_%%s_%s.md" % p)
R1 = [
    ("V0: serial chain, three pin arms (247's R1)", F("v0")),
    ("V1: h3 and h1 at once, three pin arms", F("v1")),
    ("V0 + a fourth KR 20 (unplaced, any reach, index 0 s; 247's R3)", F("v0_r3")),
    ("V1 + the same fourth KR 20", F("v1_r3")),
]
R3 = [
    ("V0, three pin arms (R1's base)", F("v0")),
    ("V0 + pin_arm_d placed (cb:h13r)", F("v0_placed")),
    ("V1 + pin_arm_d placed (cb:h13r)", F("v1_placed")),
]
R3C = [
    ("V0, three arms + placed pin_arm_d, C16 pairs apart (base)", F("v0_placed_c16")),
    ("V1 + pin_arm_d placed, C16 pairs apart", F("v1_placed_c16")),
]
R3C0 = [
    ("V0, three pin arms, 251's C16 pairs apart (257's base)", F("v0_c16")),
    ("V1 + pin_arm_d placed, C16 pairs apart", F("v1_placed_c16")),
]
CCAP = [
    ("V0, three pin arms, 251's C16 pairs apart (257's base)", F("v0_c16")),
    ("V0 + pin_arm_d placed, C16, pin_arm_c's track at most 0.4", F("v0_placed_c16_ccap")),
    ("V1 + pin_arm_d placed, C16, pin_arm_c's track at most 0.4", F("v1_placed_c16_ccap")),
]
SPLIT = [
    ("V0 at the plan's split (every step on v44's arm)", F("v0_plan_split")),
    ("V1 alone split between pin_arm_a and pin_arm_d", F("v1_split_a")),
]
SPLITC = [
    ("V0 at the plan's split, C16 pairs apart", F("v0_plan_split_c16")),
    ("V1 alone split between pin_arm_a and pin_arm_d, C16 pairs apart", F("v1_split_a_c16")),
]


def have(rows):
    return all(os.path.exists(p % t) and os.path.getsize(p % t) for _, p in rows for t, _ in TYPES)


def table(rows, title):
    base = {t: t251.parse(rows[0][1] % t)[0] for t, _ in TYPES}
    for label in ("free", "as set"):
        print("\n%s, %s (bay 0, Σ of the three stages, s; a bound, not a plan):\n" % (title, label))
        print(
            "| variant | floor at 9 (bound) | Δ9 | floor at 8 (bound) | Δ8 | s a module on the "
            "mix (Δ9 + Δ8) / 17 | Δ by best span |"
        )
        print("|---|---:|---:|---:|---:|---:|---:|")
        for name, path in rows:
            d, db, cells = {}, {}, []
            for t, n in TYPES:
                st = t251.parse(path % t)[0]
                d[t] = t251.sums(st, label, 1) - t251.sums(base[t], label, 1)
                db[t] = t251.sums(st, label, 0) - t251.sums(base[t], label, 0)
                cells += [
                    t251.fmt(t251.sums(st, label, 0), t251.sums(st, label, 1)),
                    "%+.2f" % d[t],
                ]
            mix = lambda x: (x["v15_legs"] + x["v15_legs_m8"]) / 17.0
            print("| %s | %s | **%+.2f** | %+.2f |" % (name, " | ".join(cells), mix(d), mix(db)))


def main():
    for rows, title, head in (
        (R1, "R1", "R1: 251's R6 on v44's sets, against V0 with three arms (checker's reach)"),
        (R3, "R3", "R3: pin_arm_d placed (its own reach), against V0 with three arms"),
        (
            R3C0,
            "R3, C16",
            "R3 under C16 at one module (251's and pin_arm_d's pairs under "
            "50 mm apart in time), against V0 with three arms so re-solved",
        ),
        (
            R3C,
            "R3, C16, against V0 with the placed arm",
            "R3 under C16: V1's own gain once the arm is placed",
        ),
        (
            CCAP,
            "R3, C16, pin_arm_c capped",
            "R3 under C16 with pin_arm_c kept off pin_arm_d's waiting place (track at most 0.4)",
        ),
        (SPLIT, "R3 split", "R3: V1 alone split between pin_arm_a and the placed arm"),
        (SPLITC, "R3 split, C16", "R3: the same split under C16"),
    ):
        if not have(rows):
            print("\n### %s: not all files yet" % head)
            continue
        print("\n### %s" % head)
        table(rows, title)
        t251.binding(rows[1:])


if __name__ == "__main__":
    main()
