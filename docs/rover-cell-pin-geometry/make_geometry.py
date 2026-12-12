#!/usr/bin/env python3
"""Writes run 216's pin-side geometry candidates of rover_cell_v8_ta (v35) and their 8-module twins.

A candidate is v35 with one geometry (G) and one hole split (S), named rover_cell_v8_ta_g<G>_<S>.
Geometries change only the pin side's arms, tracks, beams, pin stocks and pin lane:
  sb  both pin arms on one beam on platform a's deck (pin_arm_b shares_beam_with pin_arm_a):
      the beam runs the deck's length, pin_arm_a's track -2.60..+HI_A, pin_arm_b's LO_B..+2.60.
  pb  pin_arm_b moved to platform b's deck at x +XB on its own beam (-2.60..+2.60), its pin
      magazine nest beside it there; pin_arm_a's track lengthened to the deck (-2.60..+2.60).
  c3  a third KR 20 R1810-2 pin arm, pin_arm_c, on platform b's deck at x +XB on its own beam
      (-2.60..+2.60), appended last in `arms`, with its own pin magazine nest and lane.
Splits start from v35's rows; a move "kinds:holes>arm" gives those kinds at those holes to
the arm (kinds l locate, p pin, s swage), taken from whichever arm had them. A split "all<arm>"
gives every hole to one arm: a reach probe, never planned.
The twin <name>_m8 is rover_cell/bay_count/make_m8.py's make_m8 with v35_m8's module order.
Files go to OUT_DIR, never rover_cell/layouts/: nothing is registered. Standard library only:
    python3 -I docs/rover-cell-pin-geometry/make_geometry.py OUT_DIR c3:s3a ...
    python3 -I docs/rover-cell-pin-geometry/make_geometry.py --list
"""

import copy
import json
import os
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "rover_cell", "bay_count"))
import make_m8  # noqa: E402

A, B, C = "pin_arm_a", "pin_arm_b", "pin_arm_c"
KINDS = {"l": "locate", "p": "pin", "s": "swage"}
# x of a pin arm on platform b's deck, between bolt_arm's beam (to x 1.2005) and module_arm's
# (from 1.92): at 1.53 its link 2 at wait is 0.031 m from module_arm's beam, at 1.50 0.061 m.
XB = 1.507
LO_C = -2.75  # its track's lo and wait, the deck's -Y end, out of bolt_arm's way to strap bolt 0
Z = 0.65  # base height of every pin arm (pin_arm_a's)
SPAN = 5.70  # a beam the deck's length (platform 6.058 m), y -2.85..+2.85
HI_A, LO_B = 2.0, -2.0  # sb's track ends: each arm reaches past the deck's middle

SPLITS = {
    "v35": ([], "v35's split"),
    # Two pin arms (sb, pb): each stage's lag of the gating arm behind the last module's set.
    "lag": (
        ["s:12>" + B, "s:30-31>" + A],
        "pin_arm_b swages module 3's h0 (stage 2), pin_arm_a module 7's h2,h3 (stage 3)",
    ),
    "s3": (["s:30>" + A], "pin_arm_a swages module 7's h2 too (off pin_arm_b's stage-3 lag)"),
    "r5": (
        ["s:0-3>" + B, "s:12-15>" + B, "s:30-31>" + A],
        "142 R5 now in reach: pin_arm_b swages modules 0 and 3, pin_arm_a all of module 7",
    ),
    # A third pin arm (c3): pin_arm_c takes swages off each stage's tail and gating arm.
    "t1": (
        ["s:6,12,18,28-32,34>" + C],
        "pin_arm_c swages 1/2, 3/0, 4/2, all of module 7 and 8/0, 8/2",
    ),
    "t3": (["s:28-32,34>" + C], "stage 3 only: pin_arm_c swages all of module 7 and 8/0, 8/2"),
    "t4": (
        ["lp:32-35>" + C, "s:32,34>" + C, "s:28-29>" + B],
        "pin_arm_c locates and pins module 8 and swages 8/0, 8/2; pin_arm_b swages all of 7",
    ),
    "t5": (
        ["s:4-7,12-15,18,28-32,34>" + C],
        "pin_arm_c swages all of modules 1, 3 and 7, 4/2, 8/0, 8/2",
    ),
    # pin_arm_c on platform b passes the rover-offset and lane-gap rows only at the holes on
    # its own side of the tube (h1, h3, x +0.2 m); at h0, h2 it fails them (t1, t3, t4, t5).
    "t6": (
        ["s:7,13,15,19,29,31,33,35>" + C],
        "pin_arm_c swages h1/h3 only: 1/3, 3/1, 3/3, 4/3, 7/1, 7/3, 8/1, 8/3",
    ),
    "t7": (
        ["s:7,13,15,19,29,31,33,35>" + C, "s:30>" + A],
        "t6, and pin_arm_a swages 7/2 too (off pin_arm_b)",
    ),
    # pb: pin_arm_b on platform b keeps to h1, h3 as pin_arm_c does; pin_arm_a takes h0, h2.
    "side": (
        [
            "lps:" + ",".join(str(4 * m + h) for m in range(9) for h in (0, 2)) + ">" + A,
            "lps:" + ",".join(str(4 * m + h) for m in range(9) for h in (1, 3)) + ">" + B,
        ],
        "pin_arm_a works every h0, h2 (x -0.2 m), pin_arm_b every h1, h3 (x +0.2 m)",
    ),
    # t6 blocked (stage 2): pin_arm_c parks at 3/3 until module 4's pins and holds pin_arm_a off
    # 4/2. So one burst a stage, the last module's tail, then back to wait.
    "t8": (["s:7,19,29,31>" + C], "pin_arm_c swages 1/3, 4/3 and module 7's h1, h3"),
    "t10": (
        ["s:7,19,25,27,33,35>" + C],
        "pin_arm_c swages 1/3, 4/3, module 6's and module 8's h1, h3",
    ),
    "t11": (["s:7,19,33,35>" + C], "pin_arm_c swages 1/3, 4/3 and module 8's h1, h3"),
    "t12": (
        ["s:7,19,25,27,31,33,35>" + C],
        "t10 and module 7's h3 (pin_arm_b's lag before module 8 in stage 3)",
    ),
    "t15": (
        ["s:7,13,15,25,27,31,33,35>" + C],
        "t12 with module 3's h1, h3 instead of 4/3 (off pin_arm_a before module 4 in stage 2)",
    ),
    # A third element: moves applied to the 8-module twin only, after make_m8 (stage 3 holds
    # modules 6, 7 there and module 7 is the last set).
    "t16": (
        ["s:7,19,25,27,31,33,35>" + C],
        "t12; at 8 modules pin_arm_b swages 7/1 right after its pin (off pin_arm_a's tail)",
        ["s:29>" + B],
    ),
    "t17": (
        ["s:7,19,25,27,31,33,35>" + C],
        "t12; at 8 modules stage 3 as v35_m8 (pin_arm_c's 6/1, 6/3 back to pin_arm_a, 7/3 to "
        "pin_arm_b): there pin_arm_c's 6/3 waits on pin_arm_b at module 7's rail (t12, t16)",
        ["s:25,27>" + A, "s:31>" + B],
    ),
    "alla": (["lps:0-35>" + A], "probe: pin_arm_a does every hole"),
    "allb": (["lps:0-35>" + B], "probe: pin_arm_b does every hole"),
    "allc": (["lps:0-35>" + C], "probe: pin_arm_c does every hole"),
}


def holes_of(spec):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out.extend(range(int(a), int(b or a) + 1))
    return out


def hole_rows(lay):
    return [w for w in lay["work"] if w["kind"] in KINDS.values()]


def apply(lay, moves, arms):
    """Gives holes to arms; rewrites the hole rows as one row per kind and arm that has any."""
    own = {}  # (kind, hole) -> arm
    proto, mine = {}, {}
    for w in hole_rows(lay):
        proto.setdefault(w["kind"], w)
        mine[(w["kind"], w["arm"])] = w
        for h in make_m8.parse_points(w["points"]):
            own[(w["kind"], h)] = w["arm"]
    for mv in moves:
        kinds, rest = mv.split(":")
        holes, arm = rest.split(">")
        for k in kinds:
            for h in holes_of(holes):
                own[(KINDS[k], h)] = arm
    rows = []
    for kind in ("locate", "pin", "swage"):
        for arm in arms:
            pts = sorted(h for (k, h), a in own.items() if k == kind and a == arm)
            if not pts:
                continue
            w = copy.deepcopy(mine.get((kind, arm), proto[kind]))
            w["arm"] = arm
            w["points"] = make_m8.format_points(pts)
            rows.append(w)
    rest = [w for w in lay["work"] if w["kind"] not in KINDS.values()]
    first = next(i for i, w in enumerate(lay["work"]) if w["kind"] in KINDS.values())
    lay["work"] = rest[:first] + rows + rest[first:]


def arm(lay, name):
    return next(a for a in lay["arms"] if a["name"] == name)


def platform_b_arm(src, name, why):
    """A copy of pin_arm_a on platform b's deck at x +XB, the mirror of it, on a full beam."""
    a = copy.deepcopy(src)
    a["name"] = name
    a["does"] = why
    a["rack"] = "b"
    a["base_pos"] = [XB, 0.0, Z]
    a["track"]["lo"], a["track"]["hi"] = LO_C, 2.6
    a["track"]["beam"] = {"name": "beam", "size": [0.25, 5.85, 0.23], "pos": [XB, -0.075, 0.485]}
    a["track"]["carriage"] = {
        "name": "carriage",
        "size": [0.4, 0.4, 0.05],
        "pos": [0.0, 0.0, -0.025],
    }
    a["track"]["mass_kg"] = 110.0
    a["track"]["source"] = (
        "Designed here as an envelope (run 216): a belt-driven axis on a low beam "
        "the length of platform b's deck, between bolt_arm's beam and module_arm's."
    )
    # pin_arm_a's wait (0, 20, -110) put the elbow at z 0.90 beside bolt_arm's carriage and
    # link 1 (0.0529 m, bolt_arm's move to strap bolt 0 not found); shoulder back 35 deg and
    # elbow 20 deg more fold keep joint 3's family with the elbow at z 1.37, wrist at 1.74.
    a["wait_joints_deg"] = [0.0, -15.0, -130.0, -180.0, 100.0, 81.6]
    a["wait_track"] = LO_C
    a["stow_track"] = -2.0
    a["stops"] = {"pins_take": [-2.0]}
    return a


def nest_b(lay, stock_name, for_arm):
    """A pin magazine stock and lane on platform b's deck beside the arm at +XB."""
    x = XB + 0.26
    st = copy.deepcopy(next(s for s in lay["stocks"] if s["name"] == "pins"))
    st["name"] = stock_name
    st["rack"] = "b"
    st["pick_pos"] = [x, -2.3, 0.57]
    st["how"] = (
        "Magazines of 36 pins and collars come along a lane on platform b's deck from a "
        "feeder at the +Y end and stop in a nest beside %s; its pin tool takes one for each bay."
        % for_arm
    )
    lane = {
        "name": "pin_lane_b",
        "does": "Carries pin magazines along platform b's deck from the "
        "feeder at its +Y end to the nest of %s, between its track and module_arm's beam; travels "
        "with the cell (run 216)." % for_arm,
        "travels_inside": True,
        "mass_kg": 60.0,
        "rack": "b",
        "boxes": [
            {"name": "lane", "size": [0.1, 5.723, 0.1], "pos": [x, 0.1615, 0.42]},
            {"name": "nest_0", "size": [0.1, 0.14, 0.05], "pos": [x, -2.3, 0.495]},
        ],
        "basis": "ours",
        "source": "Designed here as an envelope, as pin_lane (run 216).",
    }
    feeder = copy.deepcopy(next(i for i in lay["items"] if i["name"] == "pin_feeder"))
    feeder["name"] = "pin_feeder_b"
    feeder["boxes"][0]["pos"] = [x, 3.5, 0.565]
    port = copy.deepcopy(next(p for p in lay["ports"] if p["name"] == "pin_magazines"))
    port["name"] = "pin_magazines_b"
    port["frame_pos"] = [x, 3.029, 0.37]
    port["zone"]["pos"] = [x, 3.5, 1.2]
    port["hands_over"] = ["item:pin_feeder_b"]
    port["unit"] = (
        "A feeder that stands against the +Y end of rack b and puts magazines of 36 pins "
        "and collars on the lane's outer end, at the rack's edge (run 216)."
    )
    port["presents"] = (
        "A magazine set upright on pin_lane_b's outer end, 6 mm inside rack b's +Y edge, 0.25 m above the deck."
    )
    port["per_bay"] = 1.0  # one magazine a bay, for one arm (pin_magazines: 2.0 for two)
    lay["ports"].append(port)
    return st, lane, feeder


def geometry(lay, g):
    a, b = arm(lay, A), arm(lay, B)
    if g == "v35":
        return [A, B]
    if g == "sb":
        a["track"]["hi"] = HI_A
        a["track"]["beam"] = {
            "name": "beam",
            "size": [0.3, SPAN, 0.23],
            "pos": [-1.2955, 0.0, 0.485],
        }
        b["track"]["lo"] = LO_B
        # pin_arm_b's own "beam" is its guide on the outer side of the shared beam, deck to the
        # beam's top, from its lo less half a carriage to the beam's +Y end: the checker wants
        # each beam on the deck and each carriage on its own beam's top, and a copy of the
        # whole beam where pin_arm_a's is fails the stowed-apart row (pin_arm_a stows at -2.0).
        y0 = LO_B - 0.25
        b["track"]["beam"] = {
            "name": "guide",
            "size": [0.055, SPAN / 2 - y0, 0.23],
            "pos": [-1.473, (y0 + SPAN / 2) / 2, 0.485],
        }
        b["base_pos"] = [-1.2955, 0.0, Z]
        b["track"]["shares_beam_with"] = A
        b["track"]["source"] = (
            "Run 216: a carriage on pin_arm_a's beam (shares_beam_with), the beam drawn again where pin_arm_a's is."
        )
        a["track"]["source"] = (
            "Run 216: one belt-driven beam the length of platform a's deck for both pin arms' carriages."
        )
        return [A, B]
    if g == "pb":
        a["track"]["hi"] = 2.6
        a["track"]["beam"] = {
            "name": "beam",
            "size": [0.3, SPAN, 0.23],
            "pos": [-1.2955, 0.0, 0.485],
        }
        nb = platform_b_arm(
            a,
            B,
            "Run 216: pin_arm_b moved to platform b's deck, the mirror of "
            "pin_arm_a across the lane, on a beam the deck's length.",
        )
        lay["arms"][lay["arms"].index(b)] = nb
        st, lane, feeder = nest_b(lay, "pins_1", B)
        i = next(k for k, s in enumerate(lay["stocks"]) if s["name"] == "pins_1")
        lay["stocks"][i] = st
        lay["items"] += [lane, feeder]
        pl = next(i for i in lay["items"] if i["name"] == "pin_lane")
        pl["boxes"] = [bx for bx in pl["boxes"] if bx["name"] != "nest_1"]
        return [A, B]
    if g == "c3":
        nc = platform_b_arm(
            a,
            C,
            "Run 216: a third pin arm on platform b's deck, the mirror of "
            "pin_arm_a across the lane, on a beam the deck's length.",
        )
        lay["arms"].append(nc)
        st, lane, feeder = nest_b(lay, "pins_2", C)
        lay["stocks"].append(st)
        lay["items"] += [lane, feeder]
        pt = copy.deepcopy(
            next(w for w in lay["work"] if w["kind"] == "pins_take" and w["arm"] == A)
        )
        pt["arm"], pt["points"] = C, "2"
        lay["work"].append(pt)
        return [A, B, C]
    raise KeyError(g)


def make(base, base_m8, name):
    g, s = name.split(":")
    lay = copy.deepcopy(base)
    arms = geometry(lay, g)
    moves, moves8 = [], []
    for part in s.split("+"):
        moves += SPLITS[part][0]
        moves8 += SPLITS[part][2] if len(SPLITS[part]) > 2 else []
    apply(lay, moves, arms)
    tag = "g%s_%s" % (g, s.replace("+", "_"))
    lay["name"] = "rover_cell_v8_ta_" + tag
    lay["title"] = "rover_cell_v8_ta with the pin side's geometry %s and split %s (run 216)" % (
        g,
        s,
    )
    # make_m8 refuses a hole row left empty by dropping module 8: drop such rows first.
    src = copy.deepcopy(lay)
    src["work"] = [
        w
        for w in src["work"]
        if w["kind"] not in KINDS.values() or min(make_m8.parse_points(w["points"])) < 32
    ]
    twin = make_m8.make_m8(src)
    twin["order"] = copy.deepcopy(base_m8["order"])
    if moves8:
        apply(twin, moves8, arms)
    return lay, twin


def main(argv):
    if len(argv) >= 2 and argv[1] == "--list":
        for k, v in SPLITS.items():
            print(
                "%-10s %-30s %s%s"
                % (k, " ".join(v[0]), v[1], " | at 8: " + " ".join(v[2]) if len(v) > 2 else "")
            )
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
        lay, twin = make(base, base_m8, name)
        for d in (lay, twin):
            with open(os.path.join(out, d["name"] + ".json"), "w") as f:
                json.dump(d, f, indent=2)
                f.write("\n")
        rows = ["%s %s %s" % (w["arm"][-1], w["kind"], w["points"]) for w in hole_rows(lay)]
        print(lay["name"], "|", "; ".join(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
