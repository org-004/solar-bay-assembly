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
            a.get("track") for a in lay["arms"]):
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
