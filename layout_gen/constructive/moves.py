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
    Not for -X: the module arm stands on rack b (x = 1.0 m) and reaches
    2.701 m; rack a's -X side is 3.45 m from its base axis."""
    if side not in ("+Y", "-Y"):
        return []
    out = []
    hx, hy = half(lay)
    sgn = 1.0 if side == "+Y" else -1.0
    for label, xr, dy in (("x1.5", 1.5, 0.30), ("x1.2_out0.45", 1.2, 0.45), ("x1.2", 1.2, 0.30)):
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
    """The pin feeder at rack a's -X side or beyond its -Y end, and the lane and
    nests moved to the strip between the pin arms' tracks and rack a's -X edge,
    so that no lane crosses a track; each pin arm's pins_take stop is set back
    from its nest so that it reaches down beside its base. Not for +X: the pin
    arms stand on rack a and nothing may span the gap."""
    if side not in ("-X", "-Y", "+Y"):
        return []
    port, stocks, feeders, lanes = _pin_parts(lay)
    if not stocks or len(feeders) != 1 or len(lanes) != 1:
        return []
    out = []
    hx, hy = half(lay)
    for label, back in (("back0.6", 0.6), ("back0.45", 0.45), ("back0.8", 0.8)):
        v = copy.deepcopy(lay)
        port, stocks, feeders, lanes = _pin_parts(v)
        xn = -hx + 0.026
        ys = [s["pick_pos"][1] for s in stocks]
        for s in stocks:
            s["pick_pos"] = [round(xn, 4), s["pick_pos"][1], s["pick_pos"][2]]
            s["how"] = ("Magazines of 36 pins and collars come from the feeder at the %s %s "
                        "along a lane at rack a's -X edge to a nest beside a pin arm's track; "
                        "its pin tool takes one for each bay (run 113's port move)."
                        % (side, "side" if side[1] == "X" else "end"))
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
        if side == "-X":
            yf = round(sum(ys) / len(ys), 4)
            fb["size"] = [0.4, 0.4, 0.62]
            fb["pos"] = [round(-hx - 0.27, 4), yf, 0.31]
            set_port(port, [-hx, yf, DECK], side, [1.0, 0.5, 2.4], [-hx - 0.51, yf, 1.2])
        else:
            sgn = 1.0 if side == "+Y" else -1.0
            xf = -hx + 0.14
            fb["size"] = [0.24, 0.5, 0.62]
            fb["pos"] = [round(xf, 4), round(sgn * (hy + 0.3), 4), 0.31]
            set_port(port, [xf, sgn * hy, DECK], side, [0.28, 0.9, 2.4],
                     [xf, sgn * (hy + 0.47), 1.2])
        f["does"] = ("Puts pin magazines on the lane at rack a's -X edge; a separate unit at "
                     "the port on the %s (run 113's port move)." % side)
        port["unit"] = "A feeder at rack a's %s that puts magazines of pins on the lane at its -X edge." % side
        for s, y in zip(stocks, ys):
            k = stocks.index(s)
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
        xp = ax + dx
        label = "dx%.2f_out%.2f_d%.2f" % (dx, extra, reach)
        v = copy.deepcopy(lay)
        pal = v["pallets"][0]
        old_x = pal["pos"][0]
        # As far off the end as the template's pallet is off rack b's side,
        # plus 60 mm for rack b set down along Y (misalign_m up to 50 mm).
        off = old_x - hx + 0.06 + extra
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
