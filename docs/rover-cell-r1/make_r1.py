#!/usr/bin/env python3
"""Writes rover_cell/layouts/rover_cell_r1.json from rover_cell_v4.json (run 163).

The rover cell re-based on the rover beneath the modules (interfaces/rover_envelope.json,
run 145): v4's five arms and schedule, the platforms brought in to the lane the new rover
needs under C16 (lane.py), every station that stood on the portal's lane floor moved onto a
platform's deck, the rover in the layout's body form with the envelope's figures.
Standard library only:  python3 -I docs/rover-cell-r1/make_r1.py [--pin-x X] [--out PATH]
"""

import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import lane  # noqa: E402

DECK = 0.370  # bay/flat_rack.h kDeckHeight
BOLT_X = 1.03  # v4: 1.00


def env_fields():
    with open(os.path.join(ROOT, "interfaces", "rover_envelope.json")) as f:
        return {x["name"]: x for x in json.load(f)["fields"]}


def fig(value, basis, source):
    return {"value": value, "basis": basis, "source": source}


def rover_block(v4_rover):
    e = env_fields()
    src = "interfaces/rover_envelope.json (run 145, set 2026-12-03), field "
    der = "derived"
    own = v4_rover["figures"]
    f = {
        "width_m": fig(e["width"]["value"], der, src + "width (run 140): the body over its wheels"),
        "length_m": fig(
            e["length"]["value"],
            der,
            src + "length (run 140): masts hold_3 to hold_7 + 0.312 m each end",
        ),
        "height_m": fig(
            0.70,
            der,
            src
            + "height's basis: the body is 0.70 m tall (the envelope's 0.85 m is the lowered cradle, which the layout draws as the masts and cradles)",
        ),
        "mass_kg": fig(e["mass"]["value"], "ours", src + "mass (run 140, ours)"),
        "payload_kg": fig(
            e["payload"]["value"], der, src + "payload (the owner, 2026-12-02: the finished bay)"
        ),
        "speed_unladen_m_s": fig(
            e["speed_cell"]["value"], der, src + "speed_cell (run 099): 3.0 m/s on the cell's floor"
        ),
        "speed_tube_m_s": fig(e["speed_cell"]["value"], der, src + "speed_cell (run 099)"),
        "speed_bay_m_s": fig(e["speed_cell"]["value"], der, src + "speed_cell (run 099)"),
        "accel_m_s2": fig(e["accel_cell"]["value"], der, src + "accel_cell (run 099)"),
        "lift_speed_m_s": own["lift_speed_m_s"],
        "tube_axis_min_m": fig(
            e["tube_axis_height_min"]["value"], der, src + "tube_axis_height_min (run 140)"
        ),
        "tube_axis_max_m": fig(
            e["tube_axis_height_max"]["value"], der, src + "tube_axis_height_max (run 140)"
        ),
        "rotation_max_deg": fig(
            10.0, der, src + "rotation_max, 0.1745 rad = 10 deg (runs 088/089, kept by 140)"
        ),
        "holds_within_deg": own["holds_within_deg"],
        "resists_nm": own["resists_nm"],
        "deck_below_axis_m": fig(
            round(e["tube_axis_height_min"]["value"] - 0.70, 3),
            der,
            src
            + "tube_axis_height_min 0.912 m less the body's 0.70 m: the masts hold the axis at least 0.212 m over the body's top",
        ),
        "position_error_across_m": own["position_error_across_m"],
        "position_error_along_m": own["position_error_along_m"],
        "heading_error_deg": own["heading_error_deg"],
        "grip_close_s": own["grip_close_s"],
        "grip_release_s": own["grip_release_s"],
        "align_s": own["align_s"],
    }
    r = {
        "does": (
            "The owner's rover beneath the modules (interfaces/rover_envelope.json, run 145; "
            "run 140's machine): a body 5.20 x 1.40 x 0.70 m in the lane under the tube, two "
            "four-stage masts at hold_3/hold_7 whose cradles grip the tube from below at "
            "stretches 3 and 7; nothing of it beside or over the bay. It takes a bare tube at "
            "the feeder beyond the +Y end, holds it at 1.85 m (range 0.912-2.262 m) with its "
            "locating holes up while the bay is built on it, its roll locked at stretch 3, "
            "drives it from stage to stage, and carries the finished bay out beyond the -Y "
            "end and on to the field (the owner, 2026-12-02). The layout draws it in the "
            'body form (no "form": the reader takes "portal" or none, and the body form '
            "is this rover's shape: a body under the tube and a mast at each grip)."
        ),
        "figures": f,
        "grips": [3, 7],
        "grip_length_m": 0.3,
        "angle_pin_hold": 3,
        "tube_in_path": v4_rover["tube_in_path"],
        "bay_out_path": v4_rover["bay_out_path"],
        "feeder": v4_rover["feeder"],
        "drop_off": (
            "beyond the -Y end of the lane, where the bay's neck end lies 0.30 m beyond "
            "the platforms' -Y end; the rover keeps the bay and drives on to the field "
            "(grip_release_s is v4's 5 s, kept for comparison)"
        ),
        "basis": "derived: interfaces/rover_envelope.json (run 145) for size, mass, payload, speeds, axis range and roll; position errors, roll lock and grip times as rover_cell_v4 (ours/provisional)",
        "source": "interfaces/rover_envelope.json and interfaces/rover_envelope.md (run 145; run 140's rover140.py); cradles as src/layout_rover.h",
    }
    return r


def main(argv):
    pin_x = -1.25
    out = os.path.join(ROOT, "rover_cell", "layouts", "rover_cell_r1.json")
    i = 1
    while i < len(argv):
        if argv[i] == "--pin-x":
            pin_x = float(argv[i + 1])
            i += 2
        elif argv[i] == "--out":
            out = argv[i + 1]
            i += 2
        else:
            raise SystemExit("usage: make_r1.py [--pin-x X] [--out PATH]")
    with open(os.path.join(ROOT, "rover_cell", "layouts", "rover_cell_v4.json")) as f:
        v4 = json.load(f)
    d = copy.deepcopy(v4)
    w = lane.nominal_width()
    half = w / 2.0
    d["name"] = "rover_cell_r1"
    d["title"] = (
        "The rover cell re-based on the rover beneath the modules (run 163): v4's arms "
        "and schedule beside a %.3f m lane" % w
    )
    d["summary"] = (
        "rover_cell_v4 (run 130) re-based on the owner's rover beneath the modules "
        "(interfaces/rover_envelope.json, run 145) by run 163 (docs/rover-cell-r1/, "
        "make_r1.py): the lane narrowed from 3.8 m to %.3f m (lane.py: the body 1.40 m, the "
        "position error 0.10 m and C16's 50 mm each side, the set-down tolerance 25 mm on "
        "platform b), so the platforms' long sides stand at x = +/-%.4f m; the module arms keep "
        "v4's places (x = +/-2.35 m), now %.3f m inside their platforms' lane edges; the pin "
        "arms, the bolt arm, the pin lane, its feeder and nests, which stood on the portal's "
        "lane floor, stand on the platforms' decks (pin arms at x = %.3f m, bolt arm at x = "
        "%.2f m, their heights over the ground as v4's), because the lane floor now holds "
        "the rover's body (+/-0.80 m with its position error). Work, stops, order and staging "
        "are v4's. Not planned: an input for the build task (run 163's report)."
        % (w, half, 2.35 - half, pin_x, BOLT_X)
    )
    d["rover_lane"] = {
        "end_frames": "taken_off",
        "width_m": w,
        "width_lo_m": w - lane.SET_DOWN_TOL,
        "width_hi_m": w + lane.SET_DOWN_TOL,
        "misalign_m": 0.025,
        "note": (
            "Both platforms alone while they work: end frames taken off. Set down %.3f m "
            "apart (docs/rover-cell-r1/lane.py: the rover's 1.40 m body, 0.10 m position "
            "error and C16's 0.05 m driving clearance on each side, and the 25 mm set-down "
            "tolerance), long sides parallel, %.3f to %.3f m, platform b up to 25 mm either "
            "way along Y; the rover drives along the lane, open at both ends."
            % (w, w - lane.SET_DOWN_TOL, w + lane.SET_DOWN_TOL)
        ),
    }
    d["margins"] = dict(v4["margins"])
    d["margins"]["reason"] = (
        "As v4: 0.015 m (the checker holds one clearance; C16's 0.05 m while the rover drives is "
        "checked on the drive-out by run 163's clear.py and lane.py, and enters the checker with "
        "task 149)."
    )
    d["rover"] = rover_block(v4["rover"])
    # Stations that stood on the lane floor stand on the decks.
    for a in d["arms"]:
        if a["name"] in ("pin_arm_a", "pin_arm_b"):
            a.pop("lane_floor", None)
            bz = a["base_pos"][2]
            a["base_pos"][0] = pin_x
            top = bz - 0.05  # carriage 0.05 m under the base
            b = a["track"]["beam"]
            b["size"][2] = round(top - DECK, 4)
            b["pos"] = [pin_x, b["pos"][1], round(DECK + (top - DECK) / 2, 4)]
            a["does"] = (
                "Stands on platform a's deck beside the lane on a raised axis, %.2f m from "
                "the tube's axis and %.2f m below it (v4's height), and locates, pins and "
                "swages from below %s part of the work, its forearm over the rover's body "
                "to the holes above it."
                % (-pin_x, 1.85 - bz, "the -Y" if a["name"] == "pin_arm_a" else "the +Y")
            )
            a["stops"]["pins_take"] = [-2.0] if a["name"] == "pin_arm_a" else [2.0]
            # Folded along the track over the deck, not over the lane (v4's leant over the mast's path).
            a["wait_joints_deg"] = (
                [0, -170, 160, 0, 60, 0] if a["name"] == "pin_arm_a" else [180, -170, 160, 0, 60, 0]
            )
            a["track"]["source"] = (
                "Designed here as an envelope; a belt-driven axis on a low beam "
                "on platform a's deck (run 163; v4's stood on the portal's lane floor)."
            )
        if a["name"] == "bolt_arm":
            a.pop("lane_floor", None)
            bz = a["base_pos"][2]
            top = bz - 0.05
            b = a["track"]["beam"]
            b["size"][2] = round(top - DECK, 4)
            b["pos"][2] = round(DECK + (top - DECK) / 2, 4)
            a["base_pos"][0] = BOLT_X  # link 1 (0.14 m radius) inside platform b's lane edge
            b["pos"][0] = BOLT_X
            a["track"]["carriage"]["size"] = [
                0.4,
                0.25,
                0.05,
            ]  # in the base frame (yaw -90): 0.25 m across, as its beam
            a["does"] = (
                "Stands on platform b's deck at its lane edge on a raised beam, 1.03 m from "
                "the tube's axis (v4: 1.00 m on the lane floor) at v4's height, and drives each strap bolt along "
                "-X from the tube's +X side, above the rover's body."
            )
            a["track"]["source"] = (
                "Designed here as an envelope; a belt-driven axis on a beam on "
                "platform b's deck at its lane edge (run 163)."
            )
    lane_x = round(pin_x + 0.15 + 0.06 + 0.05, 4)  # beside the pin beam, toward the lane
    for it in d["items"]:
        if it["name"] == "pin_lane":
            it.pop("lane_floor", None)
            it["boxes"] = [
                {"name": "lane", "size": [0.1, 5.723, 0.1], "pos": [lane_x, 0.1615, DECK + 0.05]},
                {"name": "nest_0", "size": [0.1, 0.14, 0.05], "pos": [lane_x, -2.3, DECK + 0.125]},
                {"name": "nest_1", "size": [0.1, 0.14, 0.05], "pos": [lane_x, 2.3, DECK + 0.125]},
            ]
            it["does"] = (
                "Carries pin magazines along platform a's deck from the feeder at its +Y "
                "end to the nest of each pin arm, between the pin arms' track and the "
                "lane; travels with the cell."
            )
            it["source"] = (
                "Designed here as an envelope: a lane 0.10 m wide and 0.10 m high on the deck, a nest 0.05 m high on it at each pick point (run 163)."
            )
        if it["name"] == "pin_feeder":
            it["boxes"] = [
                {"name": "feeder", "size": [0.2, 0.5, 1.13], "pos": [lane_x, 3.5, 0.565]}
            ]
            it["does"] = (
                "Puts pin magazines on the pin lane at its +Y end, beside the rover's "
                "path; a separate unit that stands at the port there."
            )
    for s in d["stocks"]:
        if s["name"] in ("pins", "pins_1"):
            s.pop("lane_floor", None)
            s["pick_pos"] = [lane_x, s["pick_pos"][1], DECK + 0.2]
    for p in d["ports"]:
        if p["name"] == "pin_magazines":
            p["frame_pos"] = [lane_x, 3.029, DECK]
            p["zone"] = {"size": [0.2, 0.9, 2.4], "pos": [lane_x, 3.5, 1.2]}
    with open(out, "w") as f:
        json.dump(d, f, indent=2)
        f.write("\n")
    print("wrote %s: lane %.3f m, pin arms x %.3f, pin lane x %.3f" % (out, w, pin_x, lane_x))


if __name__ == "__main__":
    main(sys.argv)
