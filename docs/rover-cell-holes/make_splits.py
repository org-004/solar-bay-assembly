#!/usr/bin/env python3
"""Writes run 212's hole-split candidates of rover_cell_v8_ta (v35) and their 8-module twins.

A candidate is rover_cell_v8_ta with only the points of its pin arms' locate, pin and swage
rows changed (layout data: no station, order, process time or flag changed), named
rover_cell_v8_ta_h<name>. Its twin <name>_m8 is made by rover_cell/bay_count/make_m8.py's
make_m8, then given v35_m8's module order (0,2,1, 3,5,4, 6,7), since the module order is not
this task's lever. Files go to OUT_DIR, not to rover_cell/layouts/: none is registered.

Holes: module m has holes 4m..4m+3 (located in the order h0,h2,h3,h1, swaged h1,h3,h2,h0).
v35's split: pin_arm_a locates and pins modules 0,1,3,4,6, pin_arm_b 2,5,7,8; swages a
0-5,12-17,24-29, b 6-11,18-23,30-35 (each stage's second module of the two-module arm has its
h2,h3 swaged by the other arm; in stage 3 module 7's h0,h1 by pin_arm_a).

A move "kinds:holes>arm" sets which arm does those kinds at those holes; kinds are letters
l (locate), p (pin), s (swage). A candidate combining stages joins names with '+'.
Standard library only, from the root:
    python3 -I docs/rover-cell-holes/make_splits.py OUT_DIR s1r5+s2r5+s3r5 s2s4b ...
    python3 -I docs/rover-cell-holes/make_splits.py --list
"""

import json
import os
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "rover_cell", "bay_count"))
import make_m8  # noqa: E402

A, B = "pin_arm_a", "pin_arm_b"
KINDS = {"l": "locate", "p": "pin", "s": "swage"}
# Per stage, the arm 208 named as gating (G) has two modules: F set first, S set third;
# the other arm (L) has M, set second. Stage 1: G=a F=0 S=1 M=2; stage 2: G=a F=3 S=4 M=5;
# stage 3: G=b F=7 S=8 M=6.
SPLITS = {
    # Stage 1 (pin_arm_a gates: modules 0 and 1, then pin_arm_b's swages of 1).
    "s1r5": (["s:0-3>" + B], "142 R5: pin_arm_b swages all of module 0, pin_arm_a's first"),
    "s1h": (["s:2-3>" + B], "pin_arm_b swages module 0's h2,h3"),
    "s1s1b": (["s:4-5>" + B], "pin_arm_b swages all of module 1 (a swages only module 0)"),
    "s1m1b": (["lp:4-7>" + B], "pin_arm_b locates and pins module 1 (swages as v35)"),
    # Stage 2 (pin_arm_a gates: modules 3 and 4, then pin_arm_b's swages of 4).
    "s2r5": (["s:12-15>" + B], "142 R5: pin_arm_b swages all of module 3, pin_arm_a's first"),
    "s2h": (["s:14-15>" + B], "pin_arm_b swages module 3's h2,h3"),
    "s2s4b": (["s:16-17>" + B], "pin_arm_b swages all of module 4 (a swages only module 3)"),
    "s2r5s4b": (
        ["s:12-17>" + B],
        "pin_arm_b swages modules 3 and 4: pin_arm_a only locates and pins",
    ),
    "s2m4b": (["lp:16-19>" + B], "pin_arm_b locates and pins module 4 (swages as v35)"),
    # Stage 3 (pin_arm_b gates: modules 7 and 8, 95.8 s after 7's set).
    "s3r5": (["s:30-31>" + A], "142 R5: pin_arm_a swages all of module 7, pin_arm_b's first"),
    "s3h8": (["s:32-33>" + A], "pin_arm_a swages module 8's h0,h1 too"),
    "s3r5h8": (["s:30-33>" + A], "pin_arm_a swages all of module 7 and module 8's h0,h1"),
    "s3s8a": (["s:32-35>" + A], "pin_arm_a swages all of module 8 (and 7's h0,h1 as v35)"),
    "s3m8a": (["lp:32-35>" + A], "pin_arm_a locates and pins module 8 (swages as v35)"),
    # The shared rail (found by the checker above): pin_arm_b reaches no hole of slot 0 and
    # only h2,h3 of slot 1; pin_arm_a no hole of slot 3 and only h0,h1 of slot 2. Slot 1 is
    # module 1 / 4 / 6 and slot 2 module 2 / 5 / 7 in stages 1 / 2 / 3, so each stage has four
    # holes both arms reach: 6-9, 18-21, 26-29.
    "s1lp67b": (["lp:6-7>" + B], "pin_arm_b locates and pins module 1's h2,h3 (off pin_arm_a)"),
    "s1s67a": (
        ["s:6-7>" + A],
        "pin_arm_a swages all of module 1 (pin_arm_b's back to wait off the path)",
    ),
    "s1lp89a": (
        ["lp:8-9>" + A],
        "pin_arm_a locates and pins module 2's h0,h1; pin_arm_b swages all of it",
    ),
    "s2lp1819b": (["lp:18-19>" + B], "pin_arm_b locates and pins module 4's h2,h3 (off pin_arm_a)"),
    "s2s1819a": (["s:18-19>" + A], "pin_arm_a swages all of module 4"),
    "s2lp2021a": (
        ["lp:20-21>" + A],
        "pin_arm_a locates and pins module 5's h0,h1; pin_arm_b swages all of it",
    ),
    "s3lp2829a": (
        ["lp:28-29>" + A],
        "pin_arm_a locates, pins and swages module 7's h0,h1 (off pin_arm_b)",
    ),
    "s3lp29a": (["lp:29>" + A], "pin_arm_a locates and pins module 7's h1 (off pin_arm_b)"),
    "s3lp2829as": (
        ["lp:28-29>" + A, "s:28-29>" + B],
        "pin_arm_a locates and pins module 7's h0,h1, pin_arm_b swages all of 7",
    ),
    "s3s2829b": (["s:28-29>" + B], "pin_arm_b swages all of module 7 (nothing lent in stage 3)"),
}


def holes_of(spec):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out.extend(range(int(a), int(b or a) + 1))
    return out


def apply(lay, moves):
    """Moves holes between the two pin arms' rows of each hole kind."""
    rows = {(w["kind"], w["arm"]): w for w in lay["work"] if w["kind"] in KINDS.values()}
    for mv in moves:
        kinds, rest = mv.split(":")
        holes, arm = rest.split(">")
        other = B if arm == A else A
        for k in kinds:
            kind = KINDS[k]
            mine = set(make_m8.parse_points(rows[(kind, arm)]["points"]))
            theirs = set(make_m8.parse_points(rows[(kind, other)]["points"]))
            for h in holes_of(holes):
                theirs.discard(h)
                mine.add(h)
            rows[(kind, arm)]["points"] = make_m8.format_points(mine)
            rows[(kind, other)]["points"] = make_m8.format_points(theirs)
    return lay


def make(base, base_m8, name):
    lay = json.loads(json.dumps(base))
    moves, why = [], []
    for part in name.split("+"):
        if part not in SPLITS:
            raise KeyError(part)
        moves += SPLITS[part][0]
        why.append("%s (%s)" % (part, SPLITS[part][1]))
    apply(lay, moves)
    for w in lay["work"]:
        if w["kind"] in KINDS.values():
            w["note"] = (
                w.get("note", "")
                + " Run 212 candidate %s: holes moved between the pin arms." % name
            )
    lay["name"] = "rover_cell_v8_ta_h" + name.replace("+", "_")
    lay["title"] = (
        "rover_cell_v8_ta with its pin arms' holes split anew: " + "; ".join(why) + " (run 212)"
    )
    twin = make_m8.make_m8(lay)
    got = twin["order"]["modules"]
    twin["order"]["modules"] = list(base_m8["order"]["modules"])
    return lay, twin, got, moves


def main(argv):
    if len(argv) >= 2 and argv[1] == "--list":
        for k, (mv, why) in SPLITS.items():
            print("%-8s %-22s %s" % (k, " ".join(mv), why))
        return 0
    if len(argv) < 3:
        sys.stderr.write(__doc__)
        return 2
    out = argv[1]
    with open(os.path.join(ROOT, "rover_cell", "layouts", "rover_cell_v8_ta.json")) as f:
        base = json.load(f)
    with open(os.path.join(ROOT, "rover_cell", "layouts", "rover_cell_v8_ta_m8.json")) as f:
        base_m8 = json.load(f)
    for name in argv[2:]:
        lay, twin, got, moves = make(base, base_m8, name)
        for d in (lay, twin):
            with open(os.path.join(out, d["name"] + ".json"), "w") as f:
                json.dump(d, f, indent=2)
                f.write("\n")
        rows = [
            "%s %s %s" % (w["arm"][-1], w["kind"], w["points"])
            for w in lay["work"]
            if w["kind"] in KINDS.values()
        ]
        note = "" if got == twin["order"]["modules"] else " (make_m8's rule gave %s)" % got
        print(lay["name"], "|", "; ".join(rows), "| m8 order", twin["order"]["modules"], note)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
