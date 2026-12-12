#!/usr/bin/env python3
"""Writes line F (task 284; docs/rover-cell-line-floor/, run 281) as a layout:
rover_cell/layouts/<name>.json, a bay of 9. Its twin of 8 is made from it by
rover_cell/bay_count/make_m8.py, as every twin is.

F: the rover indexes the tube two pitches (2.288 m) toward -Y a stop; two rail
places upstream (a KR 20 sets each rail, a hold-down from above holds it, a
KR 10 below drives its strap's bolt) and two module places downstream (a fixed
KR 210 a place, one on each platform, each with its own pallet beside its
platform; four rivet units below, two a place, one from each side, whose two
heads stand at the module's span and its two rails). Every size and place here
is ours unless the text says otherwise.

  python3 -I docs/rover-cell-line/make_line.py [--rivets N] [--name NAME]   (from the root)
"""

import argparse
import copy
import json
import os
import sys

PITCH = 1.144
INDEX = 2 * PITCH
FIRST_RAIL = 0.16  # rail k at plain end + 0.16 + 1.144 k (parts.md)
HOLE_ROW = 0.548  # half of the module's 1,096 mm hole rows (parts.md)
Y_RAIL0 = 0.856  # rail place 0 (rail 2s at stop s)
Y_RAIL1 = Y_RAIL0 + PITCH  # rail place 1 (rail 2s + 1)
Y_MOD0 = Y_RAIL0 - 1.5 * PITCH  # module place 0 (module 2s - 2)
Y_MOD1 = Y_RAIL0 - 2.5 * PITCH  # module place 1 (module 2s - 3)
PLAIN_END = Y_RAIL0 - FIRST_RAIL  # the tube's plain end at the first stop
AXIS_Z = 1.85
DECK = 0.37


def box(name, lo, hi):
    return {
        "name": name,
        "size": [round(h - l, 4) for l, h in zip(lo, hi)],
        "pos": [round((h + l) / 2, 4) for l, h in zip(lo, hi)],
    }


def stages(n):
    """Stop s: rails 2s, 2s+1 at the rail places; modules 2s-2 (place 0) and
    2s-3 (place 1) at the module places."""
    rails, out, s = n + 1, [], 0
    while True:
        r = [k for k in (2 * s, 2 * s + 1) if k < rails]
        m = [k for k in (2 * s - 3, 2 * s - 2) if 0 <= k < n]
        if not r and not m:
            break
        out.append((s, r, m))
        s += 1
    return out


def fmt(pts):
    pts = sorted(pts)
    runs, i = [], 0
    while i < len(pts):
        j = i
        while j + 1 < len(pts) and pts[j + 1] == pts[j] + 1:
            j += 1
        runs.append(str(pts[i]) if i == j else "%d-%d" % (pts[i], pts[j]))
        i = j + 1
    return ",".join(runs)


def take_order(n):
    """The order of the takes: stop by stop, place 0's module (module_arm_a)
    first; it grips first. module_arm_b may set its module before, which the
    planner allows for (LineBeside, layout/layout_ways.h)."""
    out = []
    for _, _, m in stages(n):
        out += sorted(m, key=lambda k: -k)
    return out


def pallet_points(order, arm_of, pallet_size=36, pallets=("a", "b")):
    """Each arm's pallet points: bay after bay the takes follow `order`; the
    k-th take of the plan is point k, from the pallet of the arm that sets
    the module. Points no full bay reaches are dealt out to fill each pallet."""
    pts = {p: [] for p in pallets}
    n = len(order)
    k = 0
    while True:
        need = {p: sum(1 for m in order if arm_of[m] == p) for p in pallets}
        if any(len(pts[p]) + need[p] > pallet_size for p in pallets):
            break
        for m in order:
            pts[arm_of[m]].append(k)
            k += 1
    for p in pallets:
        while len(pts[p]) < pallet_size:
            pts[p].append(k)
            k += 1
    return pts


def kr20(name, x, y, z):
    return {
        "name": name,
        "model": "kr20_r1810_2",
        "does": "A fixed KUKA KR 20 R1810-2 on a pedestal on platform a at a rail place: takes "
        "each rail of its place from the rail magazine beside it and sets it on the tube "
        "from above; the hold-down holds it and the arm leaves before its strap is bolted.",
        "base_pos": [x, y, z],
        "base_rpy_deg": [0, 0, 0],
        "tools": [
            {
                "name": "rail_gripper",
                "does": "Grips a rail's top between two jaws.",
                "mass_kg": 5.0,
                "length": 0.2,
                "boxes": [
                    {"name": "body", "size": [0.09, 0.09, 0.14], "pos": [0, 0, 0.07]},
                    {"name": "jaws", "size": [0.24, 0.09, 0.06], "pos": [0, 0, 0.17]},
                ],
                "waits_at": [0, 0, 0],
                "wait_size": [0, 0, 0],
                "basis": "ours",
                "source": "Designed here: 5 kg, 0.24 m jaws along the rail.",
            }
        ],
        "first_tool": "rail_gripper",
        "stops": {},
        "wait_joints_deg": [-175, -90, 90, 0, 60, 0],
        "wait_track": 0.0,
        "stow_joints_deg": [-175, -90, 90, 0, 0, 0],
        "stow_track": 0.0,
        "stow_tool": "rail_gripper",
        "tool_change_s": 0.0,
        "rack": "a",
        "move_torque_limit": 0.89,
        "move_time_optimal": 0.86,
        "leg_time_optimal": 0.86,
    }


def kr10(name, x, y, z):
    return {
        "name": name,
        "model": "kr10_r1100_2",
        "does": "A fixed KUKA KR 10 R1100-2 on a pedestal on platform b at a rail place: drives "
        "the strap's bolt of each rail of its place along -X under the tube.",
        "base_pos": [x, y, z],
        "base_rpy_deg": [0, 0, 180],
        "tools": [
            {
                "name": "nutrunner",
                "does": "A nutrunner with its socket on the bolt's axis.",
                "mass_kg": 3.0,
                "length": 0.25,
                "boxes": [
                    {"name": "body", "size": [0.07, 0.07, 0.145], "pos": [0, 0, 0.0725]},
                    {"name": "socket", "size": [0.016, 0.016, 0.105], "pos": [0, 0, 0.1975]},
                ],
                "waits_at": [0, 0, 0],
                "wait_size": [0, 0, 0],
                "basis": "ours",
                "source": "As rover_cell_v16_legs' nutrunner.",
            }
        ],
        "first_tool": "nutrunner",
        "stops": {},
        "wait_joints_deg": [0, -170, 150, 0, 60, 0],
        "wait_track": 0.0,
        "stow_joints_deg": [0, -150, 140, 0, 60, 0],
        "stow_track": 0.0,
        "stow_tool": "",
        "tool_change_s": 0.0,
        "rack": "b",
        "move_torque_limit": 0.92,
        "move_time_optimal": 0.89,
        "leg_time_optimal": 0.89,
    }


def kr210(name, x, y, z, yaw, rack, src):
    tool = copy.deepcopy(src["tools"][0])
    return {
        "name": name,
        "model": "kr210_r2700_2",
        "does": "A fixed KUKA KR 210 R2700-2 on a pedestal on platform %s at module place %s: "
        "takes each module of its place from its own pallet beside the platform, sets it "
        "on its two rails and holds it while the rivet units below set its rivets."
        % (rack, "0" if rack == "a" else "1"),
        "base_pos": [x, y, z],
        "base_rpy_deg": [0, 0, yaw],
        "tools": [tool],
        "first_tool": tool["name"],
        "stops": {},
        "wait_joints_deg": [90 if rack == "a" else -90, -130, 150, 0, 15, 0],
        "wait_track": 0.0,
        "stow_joints_deg": [0 if rack == "a" else 180, -140, 150, 0, 15, 0],
        "stow_track": 0.0,
        "stow_tool": tool["name"],
        "tool_change_s": 0.0,
        "rack": rack,
        "move_torque_limit": 0.87,
        "move_time_optimal": 0.87,
        "leg_time_optimal": 0.87,
    }


def pedestal(name, rack, x, y, half, top, mass, does):
    return {
        "name": name,
        "does": does,
        "travels_inside": True,
        "mass_kg": mass,
        "rack": rack,
        "boxes": [box("post", (x - half, y - half, DECK), (x + half, y + half, top))],
        "basis": "ours",
        "source": "Designed here as an envelope: a steel pedestal bolted to "
        "the deck, its top 0.07 m below the arm's base.",
    }


def rivet_unit(place, side, ym, line):
    """A unit's frame on the deck (two posts beyond the module's hole rows) and
    its carriage: a beam from the platform's edge with two heads at x = side *
    span / 2 under the module's two hole rows, lowered (their set pose less
    heads_drop_m). In transit the carriage is drawn back onto the deck between
    the posts (lane_floor)."""
    s = -1 if side == "a" else 1
    hx, hy, hz = line["head_size"]
    xh = s * line["heads_park_x_m"]  # parked out across for the index
    top_set = AXIS_Z + 0.124 - 0.002  # the hat's inside, under its top (parts.md)
    top = top_set - line["heads_drop_m"]
    beam_lo, beam_hi = 1.55, 1.65
    inner = xh + s * hx / 2
    bx = sorted((s * 0.95, inner))
    post_x = sorted((s * 0.95, s * 1.25))
    frame = [
        box(
            "post_%d" % k,
            (post_x[0], ym + d - 0.05, DECK),
            (post_x[1], ym + d + 0.05, beam_hi + 0.1),
        )
        for k, d in enumerate((-0.71, 0.71))
    ]
    frame.append(
        box("rail", (post_x[0], ym - 0.76, beam_hi + 0.1), (post_x[1], ym + 0.76, beam_hi + 0.2))
    )
    carriage = [box("beam", (bx[0], ym - 0.62, beam_lo), (bx[1], ym + 0.62, beam_hi))]
    for k, dy in enumerate((-HOLE_ROW, HOLE_ROW)):
        carriage.append(
            box(
                "head_%d" % k,
                (xh - hx / 2, ym + dy - hy / 2, beam_hi),
                (xh + hx / 2, ym + dy + hy / 2, top),
            )
        )
    shift = [round(s * 0.75, 4), 0.0, round(DECK - beam_lo, 4)]
    src = (
        "Designed here as an envelope (task 284): heads %.3f x %.3f x %.3f m (a robot-fed rivet "
        "head's nose, Gesipa GAV HF class, 282) on a beam from the platform's edge." % (hx, hy, hz)
    )
    return [
        {
            "name": "rivet_frame_%d%s" % (place, side),
            "does": "The frame of the 2-head blind rivet unit under module place %d from platform "
            "%s: two posts and a rail that carry its carriage across the tube." % (place, side),
            "travels_inside": True,
            "mass_kg": 90.0,
            "rack": side,
            "boxes": frame,
            "basis": "ours",
            "source": src,
        },
        {
            "name": "rivet_heads_%d%s" % (place, side),
            "does": "The carriage of the rivet unit under module place %d from platform %s: its "
            "two heads, under the module's two hole rows, move across the tube to the "
            "module's span (x = %+.3f m at 400 mm; 790 and 1,400 mm further out), rise "
            "%.2f m into the rails' hats to set and drop out of them; drawn where they "
            "wait while the tube indexes over them: lowered and parked at x = %+.3f m, "
            "clear of a mast passing with the rover's stop error across. In transit the "
            "carriage lies on the deck."
            % (place, side, s * line["head_span_m"] / 2, line["heads_drop_m"], xh),
            "travels_inside": True,
            "mass_kg": 60.0,
            "rack": side,
            "boxes": carriage,
            "lane_floor": {
                "transit_shift_m": shift,
                "basis": "ours: drawn back off the lane and lowered onto the deck",
            },
            "basis": "ours",
            "source": src,
        },
    ]


def hold_down(place, yr, line):
    y = yr + 0.25
    lo = AXIS_Z + 0.124 + line["hold_down_lift_m"]
    return {
        "name": "hold_down_%d" % place,
        "does": "Holds rail place %d's rail from above while its strap is bolted: a beam "
        "from a post on platform b across the tube 0.25 m beside the rail place (the "
        "rover's stop error along, 0.10 m, the gripper and C16 clear), its pads "
        "reaching over to press the rail's top at x = +/-0.19 m; drawn lifted, its underside %.2f m "
        "above a rail's top, so the bare tube and its rails pass under it. Modules "
        "never reach it (they are set downstream)." % (place, line["hold_down_lift_m"]),
        "travels_inside": True,
        "mass_kg": 60.0,
        "rack": "b",
        "boxes": [
            box("post", (1.90, y - 0.1, DECK), (2.10, y + 0.1, lo + 0.07)),
            box("beam", (-0.30, y - 0.02, lo), (1.90, y + 0.02, lo + 0.07)),
        ],
        "lane_floor": {
            "transit_shift_m": [1.23, 0.0, 0.0],
            "basis": "ours: drawn back over platform b for transit",
        },
        "basis": "ours",
        "source": "Designed here as an envelope (task 284; 281's reading: a "
        "hold-down from above so that the rail arm leaves before the strap).",
    }


def make(n, rivets, name, src):
    line = {
        "pitch_m": PITCH,
        "pitches_a_stop": 2,
        "index_settle_s": 1.487,
        "rivets_a_module": rivets,
        "rivet_heads": 4,
        "rivet_set_s": 3.0,
        "heads_clear_s": 0.265,
        "hold_down_s": 0.3,
        "back_to_back": True,
        "head_span_m": 0.4,
        "heads_park_x_m": 0.34,
        "head_size": [0.04, 0.04, 0.10],
        "heads_drop_m": 0.14,
        "hold_down_lift_m": 0.06,
        "note": "Line F of run 281 (docs/rover-cell-line-floor/): an index of two pitches a stop, "
        "two rails and two modules a stop. index_settle_s: run 139's expected index less "
        "its drive (settling of the along mode and re-sensing); rivet_set_s: 282's GAV HF "
        "start-to-start figure for one set of the four heads (range 2.5-4.5 s); "
        "heads_clear_s: the heads' 0.14 m drop on a Gudel FP-5 Z axis (281); hold_down_s: "
        "ours, a pneumatic hold-down, to engage and again to lift. rivets_a_module %d: "
        "%s."
        % (
            rivets,
            "four rivets at the 400 mm span (today's fastening)"
            if rivets == 4
            else "two sets of the four heads a module (R4 of task 284; 283)",
        ),
        "basis": "ours: every process time (281's figures); derived: the index's drive (run 099)",
    }
    st = stages(n)
    order = take_order(n)
    arm_of = {m: ("a" if m % 2 == 0 else "b") for m in range(n)}
    pts = pallet_points(order, arm_of)
    v16 = src
    arms = [
        kr20("rail_arm_0", -1.30, Y_RAIL0, 1.10),
        kr20("rail_arm_1", -1.30, Y_RAIL1, 1.10),
        kr10("nut_arm_0", 1.12, Y_RAIL0, 0.85),
        kr10("nut_arm_1", 1.12, Y_RAIL1, 0.85),
        kr210(
            "module_arm_a",
            -2.3,
            Y_MOD0,
            1.2,
            -90,
            "a",
            next(a for a in v16["arms"] if a["name"] == "module_arm_a"),
        ),
        kr210(
            "module_arm_b",
            2.3,
            Y_MOD1,
            1.2,
            -90,
            "b",
            next(a for a in v16["arms"] if a["name"] == "module_arm_a"),
        ),
    ]
    pal0 = copy.deepcopy(v16["pallets"][0])
    pallets = []
    for side, x, y, yaw in (("a", -4.45, Y_MOD0, 90.0), ("b", 4.45, Y_MOD1, -90.0)):
        p = copy.deepcopy(pal0)
        p["pos"] = [x, round(y, 4), 0.0]
        p["yaw_deg"] = yaw
        p["points"] = fmt(pts[side])
        p["how"] = (
            "Task 284: the maker's pallet of 36 modules on a dock beside platform %s's "
            "%sX side, opposite module place %s, standing on their long edge, the stack "
            "along X, the glass of each toward the cell; module_arm_%s takes the nearest "
            "one. Its points are the takes of module_arm_%s, bay after bay."
            % (side, "-" if side == "a" else "+", "0" if side == "a" else "1", side, side)
        )
        pallets.append(p)
    stock = {
        "name": "rails",
        "part": "rail",
        "how": "A rail magazine on platform a between the two rail arms, presenting one rail "
        "at a time top up, long side along X, its strap hanging open, its top 1.53 m "
        "above the ground; refilled from the rails' port at platform a's -X side.",
        "pick_pos": [-2.3, round((Y_RAIL0 + Y_RAIL1) / 2, 4), 1.53],
        "pick_axis": [0, 0, -1],
        "holds": 40,
        "mass_kg": 150.0,
        "boxes": [
            box(
                "magazine",
                (-2.6, (Y_RAIL0 + Y_RAIL1) / 2 - 0.25, DECK),
                (-2.0, (Y_RAIL0 + Y_RAIL1) / 2 + 0.25, 1.33),
            )
        ],
        "outside": False,
        "rack": "a",
        "basis": "ours",
        "source": "Designed here.",
    }
    work = [
        {
            "kind": "rail_take",
            "arm": "rail_arm_0",
            "tool": "rail_gripper",
            "points": fmt(range(0, n + 1, 2)),
            "process_s": 2.0,
            "note": "Close on the rail's top.",
            "basis": "ours",
        },
        {
            "kind": "rail_take",
            "arm": "rail_arm_1",
            "tool": "rail_gripper",
            "points": fmt(range(1, n + 1, 2)),
            "process_s": 2.0,
            "note": "Close on the rail's top.",
            "basis": "ours",
        },
        {
            "kind": "rail_set",
            "arm": "rail_arm_0",
            "tool": "rail_gripper",
            "points": fmt(range(0, n + 1, 2)),
            "process_s": 3.0,
            "note": "Tab into its hole (3 s, the cell's); the line adds the hold-down's engage.",
            "basis": "ours",
        },
        {
            "kind": "rail_set",
            "arm": "rail_arm_1",
            "tool": "rail_gripper",
            "points": fmt(range(1, n + 1, 2)),
            "process_s": 3.0,
            "note": "Tab into its hole (3 s, the cell's); the line adds the hold-down's engage.",
            "basis": "ours",
        },
        {
            "kind": "strap_bolt",
            "arm": "nut_arm_0",
            "tool": "nutrunner",
            "points": fmt(range(0, n + 1, 2)),
            "process_s": 6.0,
            "note": "Run down and torque (6 s, the cell's); the line adds the hold-down's lift.",
            "basis": "ours",
        },
        {
            "kind": "strap_bolt",
            "arm": "nut_arm_1",
            "tool": "nutrunner",
            "points": fmt(range(1, n + 1, 2)),
            "process_s": 6.0,
            "note": "Run down and torque (6 s, the cell's); the line adds the hold-down's lift.",
            "basis": "ours",
        },
        {
            "kind": "module_take",
            "arm": "module_arm_a",
            "tool": "module_gripper",
            "points": fmt(pts["a"]),
            "process_s": 2.0,
            "note": "Close the cups on the glass.",
            "basis": "ours",
        },
        {
            "kind": "module_take",
            "arm": "module_arm_b",
            "tool": "module_gripper",
            "points": fmt(pts["b"]),
            "process_s": 2.0,
            "note": "Close the cups on the glass.",
            "basis": "ours",
        },
        {
            "kind": "module_set",
            "arm": "module_arm_a",
            "tool": "module_gripper",
            "points": fmt(range(0, n, 2)),
            "process_s": 3.0,
            "note": "Set within the rivet noses' capture (3 s, the cell's; no separate locate); the "
            "line adds the rivet sets and the heads' drop, the arm holding the module.",
            "basis": "ours",
        },
        {
            "kind": "module_set",
            "arm": "module_arm_b",
            "tool": "module_gripper",
            "points": fmt(range(1, n, 2)),
            "process_s": 3.0,
            "note": "Set within the rivet noses' capture (3 s, the cell's; no separate locate); the "
            "line adds the rivet sets and the heads' drop, the arm holding the module.",
            "basis": "ours",
        },
    ]
    items = [
        pedestal(
            "pedestal_module_a", "a", -2.3, Y_MOD0, 0.5, 1.13, 900.0, "module_arm_a's pedestal."
        ),
        pedestal(
            "pedestal_module_b", "b", 2.3, Y_MOD1, 0.5, 1.13, 900.0, "module_arm_b's pedestal."
        ),
        pedestal(
            "pedestal_rail_0", "a", -1.30, Y_RAIL0, 0.2, 1.03, 150.0, "rail_arm_0's pedestal."
        ),
        pedestal(
            "pedestal_rail_1", "a", -1.30, Y_RAIL1, 0.2, 1.03, 150.0, "rail_arm_1's pedestal."
        ),
        pedestal("pedestal_nut_0", "b", 1.12, Y_RAIL0, 0.15, 0.78, 60.0, "nut_arm_0's pedestal."),
        pedestal("pedestal_nut_1", "b", 1.12, Y_RAIL1, 0.15, 0.78, 60.0, "nut_arm_1's pedestal."),
        *rivet_unit(0, "a", Y_MOD0, line),
        *rivet_unit(0, "b", Y_MOD0, line),
        *rivet_unit(1, "a", Y_MOD1, line),
        *rivet_unit(1, "b", Y_MOD1, line),
        hold_down(0, Y_RAIL0, line),
        hold_down(1, Y_RAIL1, line),
    ]
    ports = [p for p in copy.deepcopy(v16["ports"]) if p["name"] in ("tubes_in", "bays_out")]
    for p in ports:  # The line's tube reaches further along the lane than v16's.
        p["zone"]["size"][1] = 16.0
        p["zone"]["pos"][1] = 11.1 if p["name"] == "tubes_in" else -11.1
    mp = next(p for p in v16["ports"] if p["name"] == "modules")
    for side, y, k in (("a", Y_MOD0, 0), ("b", Y_MOD1, 1)):
        p = copy.deepcopy(mp)
        s = -1 if side == "a" else 1
        p["name"] = "modules_" + side
        p["unit"] = (
            "A pallet dock beside platform %s's %sX side: one maker's pallet of 36 "
            "modules standing on their long edge, exchanged when empty."
            % (side, "-" if s < 0 else "+")
        )
        p["frame_pos"] = [s * 3.3585, round(y, 4), 0.37]
        p["frame_yaw_deg"] = 180.0 if s < 0 else 0.0
        p["zone"] = {"size": [2.061, 2.6, 2.4], "pos": [s * 4.389, round(y, 4), 1.2]}
        p["hands_over"] = ["pallet:%d" % k]
        p["per_bay"] = float(sum(1 for m in range(n) if arm_of[m] == side))
        ports.append(p)
    rp = next(p for p in v16["ports"] if p["name"] == "rails")
    rp = copy.deepcopy(rp)
    ym = round((Y_RAIL0 + Y_RAIL1) / 2, 4)
    rp["unit"] = "A rail feeder that refills the rail magazine on platform a from its -X side."
    rp["frame_pos"] = [-3.3585, ym, 0.37]
    rp["frame_yaw_deg"] = 180.0
    rp["zone"] = {"size": [0.9, 0.8, 2.4], "pos": [-3.8085, ym, 1.2]}
    rp["presents"] = "Rails with their straps and bolts on, into the magazine."
    rp["per_bay"] = float(n + 1)
    ports.append(rp)
    approaches = [
        a
        for a in copy.deepcopy(v16["approaches"])
        if a["kind"] in ("rail_take", "rail_set", "strap_bolt", "module_take", "module_set")
    ]
    for a in approaches:
        if a["kind"] == "module_take":
            a["retreat_frame"] = "tool"
            a["retreat_dir"] = [0.0, -0.7071067811865476, -0.7071067811865476]
            a["note"] = (
                "Onto the glass along the tool's axis; the module is drawn out of the "
                "pack toward the cell and up at 45 degrees (the tool's -y is up at the "
                "take on either pallet)."
            )
    held = "The rover alone, on its cradles at stretches 3 and 7, its roll lock at stretch 3."
    stg = []
    for s, r, m in st:
        stg.append(
            {
                "name": str(s + 1),
                "tube_offset_m": round(-INDEX * s, 4),
                "rails": fmt(r),
                "modules": fmt(m),
                "held_by": held,
                "note": "Stop %d: the plain end at y = %.3f; rails %s at the rail places, "
                "modules %s at the module places."
                % (s + 1, PLAIN_END - INDEX * s, fmt(r) or "none", fmt(m) or "none"),
            }
        )
    rover = copy.deepcopy(v16["rover"])
    L = {
        "name": name,
        "title": "Line F (task 284): the rover indexes the tube two pitches a stop past two rail "
        "places and two module places of fixed arms, rovers back to back, %d rivets a "
        "module set from below" % rivets,
        "summary": "Run 281's arrangement F as a layout: fixed stations along the lane; the rover "
        "indexes the tube 2.288 m toward -Y a stop (one stage a stop) and the next "
        "rover's tube comes up during the last stop. Upstream two rail places (a KR 20 "
        "a place on platform a sets the rail from a shared magazine, a hold-down from "
        "platform b holds it from above, a KR 10 a place on platform b bolts its "
        "strap); downstream two module places 1.144 m apart (a fixed KR 210 a place, "
        "module_arm_a on platform a, module_arm_b on b, each with its own pallet; four "
        "2-head rivet units below set the rivets while the arm holds the module). "
        "Made by docs/rover-cell-line/make_line.py.",
        "small_arms_stand": v16["small_arms_stand"],
        "base": "rover_lane",
        "rover_lane": copy.deepcopy(v16["rover_lane"]),
        "margins": copy.deepcopy(v16["margins"]),
        "tube": {"axis_x": 0.0, "axis_z": AXIS_Z, "plain_end_y": round(PLAIN_END, 4)},
        "rover": rover,
        "arms": arms,
        "pallets": pallets,
        "stocks": [stock],
        "strap_bolts_from": v16["strap_bolts_from"],
        "work": work,
        "rail_order": "each_rail_then_its_bolt",
        "order": {
            "modules": order,
            "modules_start": "take_ahead",
            "module_set_after": "rail_sets",
            "pin_tools": "just_in_time",
            "note": "Stop by stop, module place 0's module first; take_ahead: each module "
            "arm takes its next module as soon as it is free and holds it above "
            "its pallet until its two rails are bolted; module_set_after rail_sets: in a line those rails "
            "were set and bolted at an earlier stop, and no module of a later stage is "
            "in the world of a rail arm's move (run 262's rule).",
            "basis": "ours",
        },
        "items": items,
        "ports": ports,
        "approaches": approaches,
        "staging": {
            "why": "A line: one stage a stop of the index (line.pitches_a_stop pitches), "
            "the stations fixed; the rover holds stretches 3 and 7 throughout.",
            "stages": stg,
            "basis": "ours",
        },
        "line": line,
        "sample_s": 0.01,
        "stowed_apart": True,
        "modules_while_bolting": True,
        "retreat_legs": copy.deepcopy(v16["retreat_legs"]),
        "approach_legs": copy.deepcopy(v16["approach_legs"]),
        "path_tries": 8,
        "ways_when_clear": True,
    }
    return L


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--rivets", type=int, default=4)
    ap.add_argument("--name", default="rover_cell_line_f")
    ap.add_argument("--dir", default=os.path.join("rover_cell", "layouts"))
    a = ap.parse_args(argv[1:])
    with open(os.path.join("rover_cell", "layouts", "rover_cell_v16_legs.json")) as f:
        src = json.load(f)
    L = make(9, a.rivets, a.name, src)
    path = os.path.join(a.dir, a.name + ".json")
    with open(path, "w") as f:
        json.dump(L, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
