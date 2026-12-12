#!/usr/bin/env python3
"""Writes rover_cell/layouts/rover_cell_r1h.json from rover_cell_r1.json (run 166, R4).

r1 with the rover's heading error counted in the lane (lane.py --heading): the lane widened
from 1.750 m to lane.design_width() (across 0.10 m and heading 1.0 deg on the 5.20 x 1.40 m
body, C16's 0.050 m, the 25 mm set-down on platform b), so each platform's lane edge moves out
by half the change, and what stands at each lane edge moves out with it: the bolt arm and its
beam on platform b; the pin arms, their beams, the pin lane, its feeder, the pin stocks and
their port on platform a (kept where they stood, pin_arm_b's stowed arm leaves rack a's
transport envelope by 0.0296 m). The module arms keep their places. The bays_out port's zone widens to hold the bay turned by the heading and off by the across error.
Standard library only:  python3 -I docs/rover-cell-r1/make_r1h.py
"""

import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import lane  # noqa: E402

MOVE_WITH_B = ("bolt_arm",)
MOVE_WITH_A = ("pin_arm_a", "pin_arm_b")
BAY_W, BAY_L = 2.382, 10.616  # the finished bay (library rover.md; bay/bay_hardware.h)


def main():
    src = os.path.join(ROOT, "rover_cell", "layouts", "rover_cell_r1.json")
    out = os.path.join(ROOT, "rover_cell", "layouts", "rover_cell_r1h.json")
    with open(src) as f:
        d = json.load(f)
    w0 = d["rover_lane"]["width_m"]
    w = lane.design_width()
    shift = round((w - w0) / 2, 4)
    # The bay's way out: turned by the heading and off by the across error, the bay spans
    # BAY_W cos h + BAY_L sin h + 2 x across; the port zone it leaves by must hold it.
    h = math.radians(lane.DESIGN_HEADING_DEG)
    need = BAY_W * math.cos(h) + BAY_L * math.sin(h) + 2 * lane.DESIGN_ACROSS
    zone_w = math.ceil(need * 20) / 20  # up to 0.05 m
    d["name"] = "rover_cell_r1h"
    d["title"] = (
        "rover_cell_r1 with the rover's heading error in the lane (run 166): a %.3f m "
        "lane, the stations at its edges out %.4f m with their platforms" % (w, shift)
    )
    d["summary"] = (
        "rover_cell_r1 (run 163) with the lane widened from %.3f to %.3f m by run 166 "
        "(docs/rover-cell-r1/lane.py --heading, make_r1h.py): the 5.20 x 1.40 m body turned by "
        "the design heading error %.1f deg spans %.4f m across, plus 2 x (across %.2f m + C16 "
        "0.050 m + set-down 0.025 m). Each platform's lane edge is %.4f m further out, and what "
        "stands at it moves out with it (the bolt arm on b; the pin arms, pin lane, feeder, "
        "pin stocks and port on a); the module arms keep r1's places; the bays_out port's zone is %.2f m wide (r1 2.60). Not planned."
        % (
            w0,
            w,
            lane.DESIGN_HEADING_DEG,
            lane.body_span(lane.DESIGN_HEADING_DEG),
            lane.DESIGN_ACROSS,
            shift,
            zone_w,
        )
    )
    d["rover_lane"]["width_m"] = w
    d["rover_lane"]["width_lo_m"] = round(w - lane.SET_DOWN_TOL, 4)
    d["rover_lane"]["width_hi_m"] = round(w + lane.SET_DOWN_TOL, 4)
    d["rover_lane"]["note"] = (
        "As r1's, set down %.3f m apart (run 166: lane.py --heading, the body's corners at "
        "1.0 deg heading counted), %.3f to %.3f m."
        % (w, w - lane.SET_DOWN_TOL, w + lane.SET_DOWN_TOL)
    )
    for p in d["ports"]:
        if p["name"] == "bays_out":
            p["zone"]["size"][0] = zone_w
    for a in d["arms"]:
        side = shift if a["name"] in MOVE_WITH_B else -shift if a["name"] in MOVE_WITH_A else 0.0
        if side:
            a["base_pos"][0] = round(a["base_pos"][0] + side, 4)
            a["track"]["beam"]["pos"][0] = round(a["track"]["beam"]["pos"][0] + side, 4)
            a["does"] += " Run 166: %.4f m further out with its platform's lane edge." % abs(side)
    # Platform a's pin lane, its feeder, the pin stocks and their port move out with it.
    for it in d["items"]:
        if it["name"] in ("pin_lane", "pin_feeder"):
            for b in it["boxes"]:
                b["pos"][0] = round(b["pos"][0] - shift, 4)
    for st in d["stocks"]:
        if st["name"] in ("pins", "pins_1"):
            st["pick_pos"][0] = round(st["pick_pos"][0] - shift, 4)
    for p in d["ports"]:
        if p["name"] == "pin_magazines":
            p["frame_pos"][0] = round(p["frame_pos"][0] - shift, 4)
            p["zone"]["pos"][0] = round(p["zone"]["pos"][0] - shift, 4)
    with open(out, "w") as f:
        json.dump(d, f, indent=2)
        f.write("\n")
    print(
        "wrote %s: lane %.3f m (r1 %.3f), %s out %.4f m; bays_out zone %.2f m wide (r1 2.60; "
        "the turned bay needs %.4f m)"
        % (
            out,
            w,
            w0,
            ", ".join(MOVE_WITH_B + MOVE_WITH_A) + " (and a's pin lane)",
            shift,
            zone_w,
            need,
        )
    )


if __name__ == "__main__":
    main()
