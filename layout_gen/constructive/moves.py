r"""moves.py: port moves (run 113). A flow whose side the set asks differs from
the template's is moved to that side with what it carries: the port's frame
and zone, the stock or unit that stands in the zone, and the arm's reach to it
(its stop for that work, and the approach where the approach is in the world
frame). Turning a port's frame alone is refused (run 103): it games the side
check.

Each move is a function (layout, side) -> [(label, layout)], the placements
that run 113 found worth a full check, best first; [] when no move is known
for that side (README.md, "Port moves", gives the map of what was shown and
what was not, with the failing rows). moved() composes the moves a set asks.

Geometry of the two-rack base (src/flat_rack.h at 9748c3b): the pair's outer
rectangle is +-(kWidth + gap_m / 2) across X and +-kLength / 2 along Y; a port's
frame stands on it at the deck's height (0.37 m); its zone is off it.
"""

import copy

WIDTH, LENGTH, DECK = 2.438, 6.058, 0.37
YAW = {"+X": 0.0, "+Y": 90.0, "-X": 180.0, "-Y": -90.0}
FLOWS = {"tubes_in": "tubes", "bays_out": "bays", "modules": "modules", "rails": "rails",
         "pin_magazines": "pin_magazines"}


def half(lay):
    """(hx, hy): the pair's outer half sizes at the nominal gap."""
    return WIDTH + lay["two_flat_racks"]["gap_m"] / 2.0, LENGTH / 2.0


def port_of(lay, crosses):
    return next(p for p in lay["ports"] if p.get("crosses") == crosses)


def side_of(port):
    yaw = round(port["frame_yaw_deg"]) % 360
    return {0: "+X", 90: "+Y", 180: "-X", 270: "-Y"}[yaw]


def arm_doing(lay, kind):
    names = [w["arm"] for w in lay["work"] if w["kind"] == kind]
    return [a for a in lay["arms"] if a["name"] in names]


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def set_port(port, frame, side, zone_size, zone_pos):
    port["frame_pos"] = [round(v, 4) for v in frame]
    port["frame_yaw_deg"] = YAW[side]
    port["zone"] = {"size": [round(v, 4) for v in zone_size],
                    "pos": [round(v, 4) for v in zone_pos]}


# ------------------------------------------------------------------ rails

def move_rails(lay, side):
    """The rail rack beyond an end of rack b (+Y or -Y), in the module arm's
    reach past its track's end: the rail still lies along X, picked from above,
    so only the rack's place, the port and the arm's rail_take stop change.
    For the X side across the tube's rack from the arm that takes rails (-X
    with the module arm on rack b), whose base is 3.45 m from that side (it
    reaches 2.701 m), the rails come along a lane instead (_rails_lane, run
    132)."""
    arms = arm_doing(lay, "rail_take")
    if side in ("+X", "-X") and arms and (arms[0]["base_pos"][0] > 0) == (side == "-X"):
        return _rails_lane(lay, side)
    if side not in ("+Y", "-Y"):
        return []
    out = []
    hx, hy = half(lay)
    sgn = 1.0 if side == "+Y" else -1.0
    arms = arm_doing(lay, "rail_take")
    sx = -1.0 if arms and arms[0]["base_pos"][0] < 0 else 1.0
    for label, xr, dy in (("x1.5", 1.5, 0.30), ("x1.2_out0.45", 1.2, 0.45), ("x1.2", 1.2, 0.30)):
        xr = sx * (xr + abs(arms[0]["base_pos"][0]) - 1.0 if arms else xr)
        v = copy.deepcopy(lay)
        stock = next(s for s in v["stocks"] if s["name"] == "rails")
        y = sgn * (hy + dy)
        z = stock["pick_pos"][2]
        stock["pick_pos"] = [xr, round(y, 4), z]
        for b in stock["boxes"]:
            b["pos"] = [xr, round(y, 4), b["pos"][2]]
        stock["how"] = ("Rails with their straps and bolts on, in a rack beyond the %s end of "
                        "rack b (run 113's port move), which presents one rail at a time on two "
                        "pegs, top up, long side along X." % side)
        p = port_of(v, "rails")
        # The zone begins 60 mm off the end: rack b's beam, stowed, ends 3 mm
        # short of the end and may be set down up to 50 mm along Y (misalign_m).
        depth = dy + 0.44
        set_port(p, [xr, sgn * hy, DECK], side, [1.0, depth, 2.4],
                 [xr, sgn * (hy + 0.06 + depth / 2.0), 1.2])
        p["unit"] = "A rail rack beyond the %s end of rack b that presents one rail at a time." % side
        for arm in arm_doing(v, "rail_take"):
            tr = arm.get("track") or {}
            if "rail_take" in arm.get("stops", {}):
                arm["stops"]["rail_take"] = [round(clamp(y, tr.get("lo", y), tr.get("hi", y)), 4)]
        out.append(("rails%s_%s" % (side, label), v))
    return out


# ------------------------------------------------------------------ pins

def _pin_parts(lay):
    port = port_of(lay, "pin_magazines")
    stocks = [s for s in lay["stocks"] if s["name"] == "pins" or s["name"].startswith("pins_")]
    feeders = [i for i in lay["items"] if "item:" + i["name"] in port["hands_over"]]
    lanes = [i for i in lay["items"] if i["name"] == "pin_lane"]
    return port, stocks, feeders, lanes


def move_pins(lay, side):
    """The pin feeder at the pin arms' outer side of the pair (-X when they
    stand on rack a, +X on rack b) or beyond an end, with the lane and nests
    moved to the strip between the pin arms' tracks and that outer edge, so
    that no lane crosses a track; each pin arm's pins_take stop is set back
    from its nest so that it reaches down beside its base. Not for the other
    X side: the pin arms' rack is the far one and nothing may span the gap."""
    port, stocks, feeders, lanes = _pin_parts(lay)
    arms = arm_doing(lay, "pins_take")
    if not stocks or len(feeders) != 1 or len(lanes) != 1 or not arms:
        return []
    sx = -1.0 if arms[0]["base_pos"][0] < 0 else 1.0
    outer = "-X" if sx < 0 else "+X"
    if side == ("+X" if sx < 0 else "-X"):
        if len(arms) == 1 and not _upright(arms[0]):
            return _pins_across(lay, side, sx)
        return _pins_far(lay, side, sx)
    if side not in (outer, "-Y", "+Y"):
        return []
    out = []
    hx, hy = half(lay)
    for label, back in (("back0.6", 0.6), ("back0.45", 0.45), ("back0.8", 0.8)):
        v = copy.deepcopy(lay)
        port, stocks, feeders, lanes = _pin_parts(v)
        xn = sx * (hx - 0.026)
        ys = [s["pick_pos"][1] for s in stocks]
        for s in stocks:
            s["pick_pos"] = [round(xn, 4), s["pick_pos"][1], s["pick_pos"][2]]
            s["how"] = ("Magazines of 36 pins and collars come from the feeder at the %s %s "
                        "along a lane at the pair's %s edge to a nest beside a pin arm's track; "
                        "its pin tool takes one for each bay (run 113's port move)."
                        % (side, "side" if side[1] == "X" else "end", outer))
        lane = lanes[0]
        nests = [b for b in lane["boxes"] if b["name"].startswith("nest_")]
        lane_box = next(b for b in lane["boxes"] if b["name"] == "lane")
        for b, y in zip(nests, ys):
            b["size"] = [0.05, b["size"][1], b["size"][2]]
            b["pos"] = [round(xn, 4), y, b["pos"][2]]
        lo = min(ys) - 0.07
        hi = max(ys) + 0.07
        if side == "-Y":
            lo = -hy + 0.006
        elif side == "+Y":
            hi = hy - 0.006
        lane_box["size"] = [0.05, round(hi - lo, 4), lane_box["size"][2]]
        lane_box["pos"] = [round(xn, 4), round((lo + hi) / 2.0, 4), lane_box["pos"][2]]
        f = feeders[0]
        fb = f["boxes"][0]
        if side == outer:
            yf = round(sum(ys) / len(ys), 4)
            fb["size"] = [0.4, 0.4, 0.62]
            fb["pos"] = [round(sx * (hx + 0.27), 4), yf, 0.31]
            set_port(port, [sx * hx, yf, DECK], side, [1.0, 0.5, 2.4],
                     [sx * (hx + 0.51), yf, 1.2])
        else:
            sgn = 1.0 if side == "+Y" else -1.0
            xf = sx * (hx - 0.14)
            fb["size"] = [0.24, 0.5, 0.62]
            fb["pos"] = [round(xf, 4), round(sgn * (hy + 0.3), 4), 0.31]
            set_port(port, [xf, sgn * hy, DECK], side, [0.28, 0.9, 2.4],
                     [xf, sgn * (hy + 0.47), 1.2])
        f["does"] = ("Puts pin magazines on the lane at the pair's %s edge; a separate unit at "
                     "the port on the %s (run 113's port move)." % (outer, side))
        port["unit"] = ("A feeder on the %s that puts magazines of pins on the lane at the "
                        "pair's %s edge." % (side, outer))
        for k, (s, y) in enumerate(zip(stocks, ys)):
            for arm in arm_doing(v, "pins_take"):
                pts = [w["points"] for w in v["work"] if w["kind"] == "pins_take" and w["arm"] == arm["name"]]
                if str(k) not in [str(p) for p in pts]:
                    continue
                tr = arm.get("track") or {}
                inward = -1.0 if y > 0 else 1.0
                stop = clamp(y + inward * back, tr.get("lo", y), tr.get("hi", y))
                arm.setdefault("stops", {})["pins_take"] = [round(stop, 4)]
        out.append(("pins%s_%s" % (side, label), v))
    return out


def _upright(arm):
    """An arm standing upright, its base turned only about z by +-90 degrees
    (its track along Y): the arms whose poses these moves know how to mirror."""
    r = arm["base_rpy_deg"]
    return abs(r[0]) < 1e-9 and abs(r[1]) < 1e-9 and abs(abs(r[2]) - 90.0) < 1e-9


def _shorten_track(arm, hi_end):
    """Moves the +Y end of an arm's track and beam back so that the beam ends
    at hi_end; its stops and waits are kept within the track."""
    tr = arm["track"]
    beam = tr["beam"]
    over = beam["pos"][1] + beam["size"][1] / 2.0 - tr["hi"]
    lo_end = beam["pos"][1] - beam["size"][1] / 2.0
    tr["hi"] = round(hi_end - over, 4)
    beam["size"][1] = round(hi_end - lo_end, 4)
    beam["pos"][1] = round((hi_end + lo_end) / 2.0, 4)
    for k, v in arm.get("stops", {}).items():
        arm["stops"][k] = [min(x, tr["hi"]) for x in v]
    for k in ("wait_track", "stow_track"):
        arm[k] = min(arm[k], tr["hi"])


# The far-side pin move (run 113, 1-pin-arm cell): the pin arm's x from the
# far rack's edge at the gap, how far the module arm and the pallet move
# away from the gap to make room, the lane's y beyond both beams' +Y ends.
PIN_FAR = {"x": 0.3175, "module_out": 0.25, "lane_y": 2.90, "module_beam_end": 2.80,
           "pin_beam_end": 2.55, "back": 0.60}


def _pins_far(lay, side, sx):
    """Pins across the gap from the pin arm's rack: the one pin arm moves to
    the far rack, between the gap and the module arm's beam, facing the tube
    (its pose mirrored; it waits and stows turned along the track, joint 1 at
    0); the module arm, the pallet and the modules' zone move 0.25 m away from
    the gap to make room; both tracks end short of the far rack's +Y end so
    that a lane runs past them from the feeder on the far side to a nest
    beside the pin arm; the bolt arm waits at the -Y end of its track. A cell
    with more than one pin arm has no room for them: none."""
    pins = arm_doing(lay, "pins_take")
    mods = arm_doing(lay, "module_take")
    if (len(pins) != 1 or len(mods) != 1 or not pins[0].get("track") or not mods[0].get("track")
            or not _upright(pins[0]) or pins[0]["model"] == "kr210_r2700_2"):
        return []
    hx, hy = half(lay)
    f = PIN_FAR
    v = copy.deepcopy(lay)
    port, stocks, feeders, lanes = _pin_parts(v)
    if len(stocks) != 1 or len(feeders) != 1 or len(lanes) != 1:
        return []
    far = -sx
    rack = "b" if far > 0 else "a"
    pa = next(a for a in v["arms"] if a["name"] == pins[0]["name"])
    ma = next(a for a in v["arms"] if a["name"] == mods[0]["name"])
    px = far * (lay["two_flat_racks"]["gap_m"] / 2.0 + f["x"])
    pa["rack"] = rack
    pa["track"]["beam"]["pos"][0] += px - pa["base_pos"][0]
    pa["base_pos"][0] = px
    for k in ("wait_joints_deg", "stow_joints_deg"):
        j = pa[k]
        pa[k] = [0.0, j[1], j[2], -j[3], j[4], -j[5]]
    _shorten_track(pa, f["pin_beam_end"])
    _shorten_track(ma, f["module_beam_end"])
    pa.setdefault("stops", {})["pins_take"] = [round(f["lane_y"] - f["back"], 4)]
    d = far * f["module_out"]
    ma["base_pos"][0] = round(ma["base_pos"][0] + d, 4)
    ma["track"]["beam"]["pos"][0] = round(ma["track"]["beam"]["pos"][0] + d, 4)
    for p in v["pallets"]:
        p["pos"][0] = round(p["pos"][0] + d, 4)
    mp = port_of(v, "modules")
    mp["zone"]["pos"][0] = round(mp["zone"]["pos"][0] + d, 4)
    if side_of(mp)[1] == "Y":
        mp["frame_pos"][0] = round(mp["frame_pos"][0] + d, 4)
    for a in v["arms"]:
        if a["name"] == "bolt_arm" and a.get("track"):
            a["wait_track"] = a["track"]["lo"]
    y = f["lane_y"]
    s = stocks[0]
    s["pick_pos"] = [px, y, s["pick_pos"][2]]
    s["rack"] = rack
    s["how"] = ("Magazines of 36 pins and collars come from the feeder on the %s side along a "
                "lane past the +Y ends of the tracks to a nest beside the pin arm, which stands "
                "on rack %s (run 113's port move)." % (side, rack))
    lane = lanes[0]
    lane["rack"] = rack
    edge = far * (hx - 0.006)
    for b in lane["boxes"]:
        if b["name"] == "lane":
            a0, a1 = sorted((px - far * 0.07, edge))
            b["size"] = [round(a1 - a0, 4), 0.08, b["size"][2]]
            b["pos"] = [round((a0 + a1) / 2.0, 4), y, b["pos"][2]]
        else:
            b["size"] = [0.14, 0.08, b["size"][2]]
            b["pos"] = [px, y, b["pos"][2]]
    fb = feeders[0]["boxes"][0]
    fb["size"] = [0.4, 0.3, 0.62]
    fb["pos"] = [round(far * (hx + 0.27), 4), y, 0.31]
    feeders[0]["does"] = ("Puts pin magazines on the lane at rack %s's %s edge; a separate "
                          "unit at the port there (run 113's port move)." % (rack, side))
    # The zone begins 60 mm off the side: rack b may stand off by the gap band.
    # Around the feeder, 0.05 m beyond the +Y end at most: short of the zone
    # of a pallet there (60 mm off the end).
    set_port(port, [far * hx, y, DECK], side, [0.94, 0.34, 2.4],
             [far * (hx + 0.53), y + 0.01, 1.2])
    port["unit"] = "A feeder on the %s side that puts magazines of pins on a lane on rack %s." % (side, rack)
    return [("pins%s_far" % side, v)]


# Run 132: the pins across the gap for a pin arm on its side (run 106's KR
# 210 at rack a's -X edge): the nest's x from the far rack's edge at the gap,
# the lane's y beyond the module arm's beam end, how far the pin arm's base
# stands back from the nest along Y. With the nest 0.15 m from the gap the
# arm's link 4 came within 3.4 to 6.8 mm of stand 2's column (back 1.0 to 1.8
# m); at 0.30 m it passes (956 rows, cs_014's figures).
PIN_ACROSS = {"nest_x": 0.30, "lane_y": 2.90, "module_beam_end": 2.80, "back": 1.3}


def _pins_across(lay, side, sx):
    """Pins across the gap from a pin arm that stands on its side at the
    outer edge of the tube's rack (run 106's KR 210): it is not moved (it
    cannot stand on the far rack between the gap and the module beam, as the
    upright KR 20 of _pins_far does). The module arm's beam ends short of the
    far rack's +Y end; a lane runs past it from the feeder on the far side to
    a nest on the far rack by the gap, which the arm reaches across the gap,
    its base 1.3 m back along Y."""
    pins = arm_doing(lay, "pins_take")
    mods = arm_doing(lay, "module_take")
    if len(pins) != 1 or len(mods) != 1 or not pins[0].get("track") or not mods[0].get("track"):
        return []
    hx, hy = half(lay)
    f = PIN_ACROSS
    v = copy.deepcopy(lay)
    port, stocks, feeders, lanes = _pin_parts(v)
    if len(stocks) != 1 or len(feeders) != 1 or len(lanes) != 1:
        return []
    far = -sx
    rack = "b" if far > 0 else "a"
    ma = next(a for a in v["arms"] if a["name"] == mods[0]["name"])
    pa = next(a for a in v["arms"] if a["name"] == pins[0]["name"])
    _shorten_track(ma, f["module_beam_end"])
    px = far * (lay["two_flat_racks"]["gap_m"] / 2.0 + f["nest_x"])
    y = f["lane_y"]
    s = stocks[0]
    s["pick_pos"] = [round(px, 4), y, s["pick_pos"][2]]
    s["rack"] = rack
    s["how"] = ("Magazines of 36 pins and collars come from the feeder on the %s side along a "
                "lane past the +Y end of the module arm's beam to a nest on rack %s by the gap, "
                "which the pin arm reaches across the gap (run 132's port move)." % (side, rack))
    lane = lanes[0]
    lane["rack"] = rack
    edge = far * (hx - 0.006)
    for b in lane["boxes"]:
        if b["name"] == "lane":
            a0, a1 = sorted((px - far * 0.07, edge))
            b["size"] = [round(a1 - a0, 4), 0.08, b["size"][2]]
            b["pos"] = [round((a0 + a1) / 2.0, 4), y, b["pos"][2]]
        else:
            b["size"] = [0.14, 0.08, b["size"][2]]
            b["pos"] = [round(px, 4), y, b["pos"][2]]
    fb = feeders[0]["boxes"][0]
    fb["size"] = [0.4, 0.3, 0.62]
    fb["pos"] = [round(far * (hx + 0.27), 4), y, 0.31]
    feeders[0]["does"] = ("Puts pin magazines on the lane at rack %s's %s edge; a separate "
                          "unit at the port there (run 132's port move)." % (rack, side))
    set_port(port, [far * hx, y, DECK], side, [0.94, 0.34, 2.4],
             [far * (hx + 0.53), y + 0.01, 1.2])
    port["unit"] = "A feeder on the %s side that puts magazines of pins on a lane on rack %s." % (side, rack)
    tr = pa["track"]
    pa.setdefault("stops", {})["pins_take"] = [round(clamp(y - f["back"], tr["lo"], tr["hi"]), 4)]
    return [("pins%s_across" % side, v)]


# Run 132: rails along a lane across the tube's rack. The lane's y inside the
# rack's +Y end (beyond stand 2's column and every track there), the pick's
# distance from the tube rack's edge at the gap and its height, the rail
# arm's stop back from the lane along Y. At the -Y end the module arm's
# gripper met the outfeed's bed (-68 mm) and link 2 the built modules (-60
# mm); a pick 0.45 m in from the gap -74 mm; 0.2 m in, the lane crossed the
# gap. Back 0.4 m (the track's end) cost 6.7 s of bay against 1.2 m.
RAIL_LANE = {"in_from_end": 0.05, "pick_in": 0.275, "pick_z": 0.9, "back": 1.2,
             "deck_t": 0.076, "leg": 0.06, "clear_of_beams": 0.06}


def _rails_lane(lay, side):
    """Rails from a feeder outside the tube rack's outer side (the side the
    rail-taking arm cannot reach), along a lane that runs inside the rack's +Y
    end to a pick by the gap, top up, long side along X, from which the arm
    takes them as from the rail rack. The lane is a bridge on two legs, its
    deck 0.70 m above the ground, so that the pin lane (top 0.62 m) passes
    under it at the +Y end. The bolt arm waits at the -Y end of its track.
    None when a beam on the tube's rack reaches the lane (run 106's risers)."""
    arms = arm_doing(lay, "rail_take")
    if len(arms) != 1:
        return []
    f = RAIL_LANE
    hx, hy = half(lay)
    sx = -1.0 if side == "-X" else 1.0
    rack = "a" if sx < 0 else "b"
    y = hy - f["in_from_end"]
    for a in lay["arms"]:
        beam = (a.get("track") or {}).get("beam")
        if beam and a.get("rack") == rack and \
                beam["pos"][1] + beam["size"][1] / 2.0 > y - 0.04 - f["clear_of_beams"]:
            return []
    v = copy.deepcopy(lay)
    stock = next(s for s in v["stocks"] if s["name"] == "rails")
    p = port_of(v, "rails")
    gap = v["two_flat_racks"]["gap_m"] / 2.0
    px = sx * (gap + f["pick_in"])
    top = f["pick_z"] - 0.124  # a rail's top is 0.124 m above what it lies on
    stock["pick_pos"] = [round(px, 4), round(y, 4), f["pick_z"]]
    stock["boxes"] = []
    stock["outside"] = False
    stock["rack"] = rack
    stock["how"] = ("Rails with their straps and bolts on come one at a time from the feeder at "
                    "the %s side along a lane inside rack %s's +Y end to its end by the gap, "
                    "top up, long side along X (run 132's port move)." % (side, rack))
    inner = px - sx * 0.25
    edge = sx * (hx - 0.006)
    a0, a1 = sorted((inner, edge))
    z0 = top - f["deck_t"]
    legs = [(a0 + f["leg"] / 2.0), (a1 - f["leg"] / 2.0)]
    boxes = [{"name": "lane", "size": [round(a1 - a0, 4), 0.08, f["deck_t"]],
              "pos": [round((a0 + a1) / 2.0, 4), round(y, 4), round(z0 + f["deck_t"] / 2.0, 4)]}]
    for k, xl in enumerate(legs):
        boxes.append({"name": "leg_%d" % k, "size": [f["leg"], 0.08, round(z0 - DECK, 4)],
                      "pos": [round(xl, 4), round(y, 4), round((z0 + DECK) / 2.0, 4)]})
    lane = {"name": "rail_lane",
            "does": "Carries rails from the feeder at the %s side to the pick by the gap, on a "
                    "bridge over the pin lane (run 132)." % side,
            "rack": rack, "mass_kg": 30.0, "travels_inside": True, "boxes": boxes,
            "basis": "ours", "source": "Designed here (run 132): envelope and mass."}
    feeder = {"name": "rail_feeder",
              "does": "Puts rails on the lane at rack %s's %s side; a separate unit at the port "
                      "there (run 132)." % (rack, side),
              "mass_kg": 60.0, "travels_inside": False,
              "boxes": [{"name": "feeder", "size": [0.4, 0.3, round(top, 4)],
                         "pos": [round(sx * (hx + 0.27), 4), round(y, 4), round(top / 2.0, 4)]}],
              "basis": "ours", "source": "Designed here (run 132): envelope and mass."}
    v["items"] += [lane, feeder]
    set_port(p, [sx * hx, y, DECK], side, [0.94, 0.34, 2.4], [sx * (hx + 0.53), y, 1.2])
    p["hands_over"] = ["stock:rails", "item:rail_feeder"]
    p["unit"] = "A feeder on the %s side that puts rails on a lane on rack %s." % (side, rack)
    for arm in arm_doing(v, "rail_take"):
        tr = arm.get("track") or {}
        if "rail_take" in arm.get("stops", {}):
            arm["stops"]["rail_take"] = [round(clamp(y - f["back"], tr.get("lo", y),
                                                     tr.get("hi", y)), 4)]
    for arm in arm_doing(v, "strap_bolt"):
        if arm.get("rack") == rack and arm.get("track") and _upright(arm):
            arm["wait_track"] = arm["track"]["lo"]
    return [("rails%s_lane" % side, v)]


# Run 132: two arms that share one beam (run 106's KR 210s on one riser),
# folded into one when the set does not list shares_beam_with: the host keeps
# its base, track and poses, takes the other's work, stops and tools, and
# changes tools in tool_change_s (8 s, as the small arm of layouts/below.json).
# The waiting tools ride on its carriage, in the frame of its base; at
# [0.25, -0.62, 0.15] (in front of the riser) it could not reach them (0.173
# m short), at [0.25, -0.62, 1.0] its link 2 met the infeed's bed (-144 mm).
UNSHARE = {"tool_change_s": 8.0, "waits_at": [0.0, -0.8, 0.8], "step": -0.16,
           "wait_size": [0.12, 0.12, 0.26]}


def unshare_beams(lay):
    """The layout with every arm that shares another's beam folded into that
    arm (same model, base and mount), or None when there is none or the two
    differ. Only arms on their sides are folded (run 106's cell)."""
    v = copy.deepcopy(lay)
    pairs = []
    for a in v["arms"]:
        host = (a.get("track") or {}).get("shares_beam_with")
        if not host:
            continue
        h = next((x for x in v["arms"] if x["name"] == host), None)
        if (h is None or h["model"] != a["model"] or h["base_pos"] != a["base_pos"]
                or h["base_rpy_deg"] != a["base_rpy_deg"] or _upright(h)):
            return None
        pairs.append((a, h))
    if not pairs:
        return None
    u = UNSHARE
    for a, h in pairs:
        tools = copy.deepcopy(a["tools"]) + h["tools"]
        for i, t in enumerate(tools):
            w = list(u["waits_at"])
            w[1] = round(w[1] + u["step"] * i, 4)
            t["waits_at"] = w
            t["wait_size"] = list(u["wait_size"])
        h["tools"] = tools
        h["first_tool"] = a["first_tool"]
        h["tool_change_s"] = u["tool_change_s"]
        for kind, st in a.get("stops", {}).items():
            h.setdefault("stops", {})[kind] = st
        h["does"] = h["does"] + (" Run 132: it also does the work of %s, which shared its "
                                 "beam, changing tools between them." % a["name"])
        for w in v["work"]:
            if w["arm"] == a["name"]:
                w["arm"] = h["name"]
        v["arms"] = [x for x in v["arms"] if x is not a]
    return v


def pallet_out(lay, d):
    """Every pallet moved d m further from the module arm's base along X (run
    101's 10-degree cell: 3.15 -> 3.21 m, so that module_take 0's retreat is
    reached with the joints held 10 degrees off their stops)."""
    mods = arm_doing(lay, "module_take")
    if len(mods) != 1:
        return 0.0
    sx = 1.0 if lay["pallets"] and lay["pallets"][0]["pos"][0] > mods[0]["base_pos"][0] else -1.0
    for p in lay["pallets"]:
        p["pos"][0] = round(p["pos"][0] + sx * d, 4)
    return d


# ------------------------------------------------------------------ modules

# Placements tried, best first: (pallet x from the module arm's base axis, m;
# further off the end, m; carriage back from each module along Y, m).
MODULE_PLACES = {"+Y": [(0.0, 0.15, 1.8), (0.0, 0.1, 1.8), (0.3, 0.15, 1.8)],
                 "-Y": [(0.9, 0.15, 1.8), (0.9, 0.2, 1.8), (1.2, 0.15, 1.8)]}


def move_modules(lay, side):
    """The pallet beyond an end of rack b (+Y or -Y), its glass toward the cell
    (pallet yaw 0 for +Y, 180 for -Y), the stack running away from the end;
    the module arm takes from the end of its track, and module_take's retreat
    (world frame) is turned to draw the module back toward the cell. Beyond -Y
    the pallet stands clear of the bays' zone (x > 0.45 m). Not for -X: rack
    a's -X side is 3.45 m from the module arm's base axis (reach 2.701 m)."""
    if side not in ("+Y", "-Y"):
        return []
    hx, hy = half(lay)
    sgn = 1.0 if side == "+Y" else -1.0
    arm = arm_doing(lay, "module_take")
    if len(arm) != 1 or len(lay["pallets"]) != 1:
        return []
    ax = arm[0]["base_pos"][0]
    out = []
    for dx, extra, reach in MODULE_PLACES[side]:
        xp = ax + (dx if ax > 0 else -dx)
        label = "dx%.2f_out%.2f_d%.2f" % (dx, extra, reach)
        v = copy.deepcopy(lay)
        pal = v["pallets"][0]
        old_x = pal["pos"][0]
        # As far off the end as the template's pallet is off rack b's side,
        # plus 60 mm for rack b set down along Y (misalign_m up to 50 mm).
        off = abs(old_x) - hx + 0.06 + extra
        yp = sgn * (hy + off)
        pal["pos"] = [round(xp, 4), round(yp, 4), pal["pos"][2]]
        pal["yaw_deg"] = 0.0 if side == "+Y" else 180.0
        pal["how"] = ("As the maker packs them: 36 modules standing on their long edge side by "
                      "side, the glass of each toward the cell, the pallet on a dock beyond the "
                      "%s end of rack b (run 113's port move); the module arm takes the nearest "
                      "one by its glass from the end of its track." % side)
        p = port_of(v, "modules")
        zx, zy = p["zone"]["size"][1], p["zone"]["size"][0]
        start = hy + 0.06
        set_port(p, [xp, sgn * hy, DECK], side, [zx, zy + extra, 2.4],
                 [xp, sgn * (start + (zy + extra) / 2.0), 1.2])
        p["unit"] = "A pallet dock beyond the %s end of rack b: one maker's pallet of 36 modules." % side
        a = next(x for x in v["arms"] if x["name"] == arm[0]["name"])
        tr = a.get("track") or {}
        # One stop a module: the carriage `reach` m back from the module along
        # Y, within the track (a KR 210 cannot fold to a module 0.9 m ahead of
        # it, and the module drawn back toward the cell must clear its base).
        pitch, n = pal["pitch"], pal["modules"]
        stops = []
        for j in range(n):
            yj = yp + sgn * (j - (n - 1) / 2.0) * pitch
            stops.append(round(clamp(yj - sgn * reach, tr.get("lo", yj), tr.get("hi", yj)), 4))
        a.setdefault("stops", {})["module_take"] = stops
        for ap in v["approaches"]:
            if ap["kind"] == "module_take" and ap.get("retreat_frame") == "world":
                d = ap["retreat_dir"]
                ap["retreat_dir"] = [0.0, round(-sgn * abs(d[0]), 6), d[2]]
        out.append(("modules%s_%s" % (side, label), v))
    return out


# ------------------------------------------------------------------ the cell

def _mx(p):
    return [-p[0]] + list(p[1:])


def shift_gap(lay, gap_from):
    """Moves each rack's contents by half the change of the nominal gap from
    gap_from to the layout's gap_m (library layouts.md, run 106): everything
    on the -X half by -d, on the +X half by +d (the units outside go with the
    rack they stand against), so that the ports' frames stay on the pair's
    outline. In place; returns d."""
    d = (lay["two_flat_racks"]["gap_m"] - gap_from) / 2.0
    if abs(d) < 1e-12:
        return 0.0

    def sx(x):
        return round(x + (d if x > 0 else -d), 6)

    def box(b):
        b["pos"][0] = sx(b["pos"][0])
    lay["tube"]["axis_x"] = sx(lay["tube"]["axis_x"])
    for b in lay["holder"]["boxes"]:
        box(b)
    for a in lay["arms"]:
        a["base_pos"][0] = sx(a["base_pos"][0])
        if a.get("track"):
            box(a["track"]["beam"])
    for p in lay["pallets"]:
        p["pos"][0] = sx(p["pos"][0])
    for s in lay["stocks"]:
        s["pick_pos"][0] = sx(s["pick_pos"][0])
        for b in s.get("boxes", []):
            box(b)
    for i in lay["items"]:
        for b in i["boxes"]:
            box(b)
    for p in lay["ports"]:
        p["frame_pos"][0] = sx(p["frame_pos"][0])
        box(p["zone"])
    return d


def set_tube_z(lay, window):
    """Brings the tube's axis into the set's window [lo, hi] (None: free) by
    raising or lowering everything that works at the tube's height with it:
    the tube, the holder, the infeed and outfeed units, and every arm that
    does not pin (base and the top of its beam; the beam's foot stays on the
    deck). The pin arms, the stocks and the pallet stay. This is run 101's
    change for 25 mm clearance (a pin nose 30 mm longer, the rest 30 mm up)
    read backwards. In place; returns the change in m."""
    if window is None:
        return 0.0
    z = lay["tube"]["axis_z"]
    dz = round(min(max(z, window[0]), window[1]) - z, 6)
    if abs(dz) < 1e-12:
        return 0.0
    lay["tube"]["axis_z"] = round(z + dz, 6)

    def stand(b):
        # A box standing on the deck or the ground grows; one above it moves.
        if b["pos"][2] - b["size"][2] / 2.0 <= DECK + 1e-3:
            b["size"][2] = round(b["size"][2] + dz, 6)
            b["pos"][2] = round(b["pos"][2] + dz / 2.0, 6)
        else:
            b["pos"][2] = round(b["pos"][2] + dz, 6)
    for b in lay["holder"]["boxes"]:
        stand(b)
    for i in lay["items"]:
        if i["name"] in ("infeed_unit", "outfeed_unit"):
            for b in i["boxes"]:
                stand(b)
    pinning = {w["arm"] for w in lay["work"] if w["kind"] in ("locate", "pin", "swage")}
    for a in lay["arms"]:
        if a["name"] in pinning:
            continue
        a["base_pos"][2] = round(a["base_pos"][2] + dz, 6)
        if a.get("track"):
            stand(a["track"]["beam"])
    return dz


def tube_to_rack_b(lay):
    """The cell turned over in X so that the tube stands on rack b: the
    module arm, the pin arms, the holder, the units, pallet, stocks, items and
    ports mirrored in x = 0 (an arm's pose mirrored is joints 1, 4 and 6
    negated; the pallet's yaw negated, its glass still toward the cell), and
    the bolt arm moved, not mirrored, to stand on the tube's +X side as before:
    the strap's ear is at +X and its bolt is driven along -X (src/bay_hardware.h),
    which a mirror would turn. The pin arms then stand 0.02 m further in (their
    link 2 leans out of the rack's envelope the other way), the pin lane goes
    to the pair's +X edge (move_pins) and the bolt arm waits at the -Y end of
    its track. Rack b is the one the checker sets down off its place (gap band,
    misalign_m) while the infeed and outfeed units stand still: the infeed's
    jaws close on the neck from below and above (the upper one drawn open, as
    the tube comes in), as wide as rack b may stand off in x, and the outfeed's head is drawn back by misalign_m (the hold row
    wants it within the clearance of the plain end's stretch, so a set with
    misalign_m above about 10 mm stays open on it). Returns [(label, layout)]."""
    if lay["holder"].get("rack") != "a" or not all(
            a.get("track") and _upright(a) for a in lay["arms"]):
        return []
    v = copy.deepcopy(lay)
    sw = {"a": "b", "b": "a"}
    tx0 = v["tube"]["axis_x"]
    v["tube"]["axis_x"] = -tx0
    v["holder"]["rack"] = "b"
    for b in v["holder"]["boxes"]:
        b["pos"] = _mx(b["pos"])
    for a in v["arms"]:
        a["rack"] = sw[a["rack"]]
        beam = a["track"]["beam"]
        if a["name"] == "bolt_arm":
            dx = -2.0 * tx0
            a["base_pos"][0] += dx
            beam["pos"][0] += dx
            a["wait_track"] = a["track"]["lo"]
            continue
        a["base_pos"] = _mx(a["base_pos"])
        beam["pos"] = _mx(beam["pos"])
        for k in ("wait_joints_deg", "stow_joints_deg"):
            j = a[k]
            a[k] = [-j[0], j[1], j[2], -j[3], j[4], -j[5]]
        if any(w["arm"] == a["name"] and w["kind"] == "pins_take" for w in v["work"]):
            a["base_pos"][0] -= 0.02
            beam["pos"][0] -= 0.02
    for p in v["pallets"]:
        p["pos"] = _mx(p["pos"])
        p["yaw_deg"] = -p["yaw_deg"]
    for s in v["stocks"]:
        s["pick_pos"] = _mx(s["pick_pos"])
        s["pick_axis"] = _mx(s["pick_axis"])
        for b in s.get("boxes", []):
            b["pos"] = _mx(b["pos"])
        if "rack" in s:
            s["rack"] = sw[s["rack"]]
    for i in v["items"]:
        for b in i["boxes"]:
            b["pos"] = _mx(b["pos"])
        if "rack" in i:
            i["rack"] = sw[i["rack"]]
    for p in v["ports"]:
        p["frame_pos"] = _mx(p["frame_pos"])
        p["frame_yaw_deg"] = {0.0: 180.0, 180.0: 0.0}.get(float(p["frame_yaw_deg"]),
                                                          p["frame_yaw_deg"])
        p["zone"]["pos"] = _mx(p["zone"]["pos"])
    for ap in v["approaches"]:
        for k in ("approach", "retreat"):
            if ap.get(k + "_frame") == "world":
                ap[k + "_dir"] = _mx(ap[k + "_dir"])
    for w in ("tube_in", "bay_out"):
        v[w]["path"] = [_mx(p) for p in v[w]["path"]]
    racks = v["two_flat_racks"]
    open_x = max(racks["gap_m"] - racks["gap_lo_m"], racks["gap_hi_m"] - racks["gap_m"])
    open_y = racks["misalign_m"]
    for i in v["items"]:
        for b in i["boxes"]:
            if b["name"].startswith("jaw_"):
                # Pads above and below the neck, as far from the axis as the
                # jaws were across it, and as much wider as rack b may stand
                # off in x: the tube moves in x and y with rack b, never in z.
                # The upper pad is drawn open by the lift the tube comes in at
                # (tube_in's path, 0.12 m above its place) and 20 mm more.
                r = abs(b["pos"][0] - (-tx0))
                up = 1.0 if b["name"].endswith("_pos") else -1.0
                lift = max(p[2] for p in v["tube_in"]["path"]) + 0.02 if up > 0 else 0.0
                b["pos"] = [-tx0, b["pos"][1], round(b["pos"][2] + up * r + lift, 6)]
                b["size"] = [round(b["size"][2] + 2.0 * open_x, 6), b["size"][1], b["size"][0]]
            if i["name"] == "outfeed_unit" and b["name"] == "head":
                b["pos"][1] = round(b["pos"][1] - open_y, 6)
    pins = move_pins(v, side_of(port_of(v, "pin_magazines")))
    if not pins:
        return []
    v = pins[0][1]
    v["summary"] = (v.get("summary", "") + " Turned over in X so that the tube stands on "
                    "rack b (run 113).").strip()
    return [("tube_b_mirror", v)]


# By what the port crosses (FLOWS values).
MOVES = {"rails": move_rails, "pin_magazines": move_pins, "modules": move_modules}


def asked(cs, lay):
    """The flows (port field names) whose asked side the layout does not face."""
    out = []
    for field, crosses in FLOWS.items():
        ports = [p for p in lay["ports"] if p.get("crosses") == crosses]
        if ports and any(side_of(p) != cs["ports"][field] for p in ports):
            out.append(field)
    return out


def moved(cs, lay, limit=3):
    """[(labels, layout)]: the layout with every flow the set asks elsewhere
    that has a move moved there, composed in FLOWS order, the first
    placements first, at most `limit` compositions. A flow with no move for
    its asked side is left where it is, so that conform.py names it."""
    combos = [([], lay)]
    for field in asked(cs, lay):
        move = MOVES.get(FLOWS[field])
        nxt = []
        for labels, base in combos:
            for label, v in (move(base, cs["ports"][field]) if move else []):
                nxt.append((labels + [label], v))
        combos = nxt[:limit] if nxt else combos
    return combos
