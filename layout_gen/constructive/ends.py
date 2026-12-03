r"""ends.py: the pallet, the rail rack and the bays at one end (run 151).

When a set asks bays, modules and rails out over the same end (cs_021: tube
on rack b, tubes in at -Y, bays out at +Y, modules and rails +Y), the port
moves (moves.py) leave the pallet's zone 0.61 m into the bays' zone and the
rail rack's zone inside the pallet's (0.74 m): the checker's port rows "zones
... apart" fail. apart() makes room at that end, in plan, keeping every frame
on the outline and facing its zone:

  bays    the bays' zone drawn in to the bay's own width plus 30 mm on the
          pallet's side (the bay is 2.382 m across; at gap 0 the tube moves
          12.5 mm toward it, so 10 mm failed the way's row there);
  pallet  moved along X away from the tube until its zone, cut to the
          pallet's footprint plus 10 mm, clears the bays' zone by 10 mm;
  rails   the rail rack moved beyond the pallet's zone, to the outer corner
          of the end, its frame at the rack's corner (the zone's centre still
          lies beyond the end).

The pin arm of that cell (a KR 20 on rack a reaching over the gap to the tube
on rack b, moves._pins_far) then needs three changes (full checks at 9748c3b):
its stow pose turned on joint 1 (link 2's housing stood 41.6 mm into the
gap), its track 0.09 m longer at the end (module 3's far holes, else a pose
whose link 3 meets rack b's side rail), and the arm 0.20 m higher and 0.05 m
further from the gap (at gap 0 its link 3 came 37 mm into rack b's side rail;
at 0.10 m higher -7 mm, at 0.20 m it passes at 0 and 50 mm).
"""

import copy

BAY_HALF_X = 1.191      # half the module's length (src/bay_hardware.h)
PALLET_HALF_X = 1.211   # half the pallet's footprint across X, modules along X
BAY_MARGIN = 0.03
ZONE_MARGIN = 0.01
PIN_ARM_UP, PIN_ARM_BACK, PIN_TRACK_MORE = 0.20, 0.05, 0.09


def _port(lay, crosses):
    return next((p for p in lay["ports"] if p.get("crosses") == crosses), None)


def _span(zone, i):
    return (zone["pos"][i] - zone["size"][i] / 2.0, zone["pos"][i] + zone["size"][i] / 2.0)


def _overlap(za, zb):
    """Overlap of two zones in plan, m (> 0 when they overlap)."""
    return min(min(_span(za, i)[1], _span(zb, i)[1]) - max(_span(za, i)[0], _span(zb, i)[0])
               for i in (0, 1))


def _set_span(zone, i, lo, hi):
    zone["size"][i] = round(hi - lo, 4)
    zone["pos"][i] = round((hi + lo) / 2.0, 4)


def crowded(lay):
    """Whether the pallet's zone overlaps the bays' zone at the same end."""
    bays, mods = _port(lay, "bays"), _port(lay, "modules")
    return bool(bays and mods and _overlap(bays["zone"], mods["zone"]) > 0.0)


def apart(lay):
    """The layout with the bays', pallet's and rail rack's zones apart at
    their end, or None when it is not that case or no room is found."""
    if not crowded(lay) or len(lay.get("pallets", [])) != 1:
        return None
    v = copy.deepcopy(lay)
    bays, mods, rails = _port(v, "bays"), _port(v, "modules"), _port(v, "rails")
    pallet = v["pallets"][0]
    if round(pallet["yaw_deg"]) % 180 != 0:
        return None
    ax = v["tube"]["axis_x"]
    sx = 1.0 if pallet["pos"][0] > ax else -1.0   # the pallet's side of the tube
    lo, hi = _span(bays["zone"], 0)
    edge = ax + sx * (BAY_HALF_X + BAY_MARGIN)
    if sx < 0:
        lo = max(lo, edge)
    else:
        hi = min(hi, edge)
    _set_span(bays["zone"], 0, lo, hi)
    bay_edge = lo if sx < 0 else hi
    # The pallet's zone just clears the bays'.
    near = bay_edge + sx * ZONE_MARGIN
    px = near + sx * (ZONE_MARGIN + PALLET_HALF_X)
    if sx * (px - pallet["pos"][0]) < 0.0:
        px = pallet["pos"][0]
    pallet["pos"][0] = round(px, 4)
    _set_span(mods["zone"], 0, *sorted((px - PALLET_HALF_X - ZONE_MARGIN,
                                        px + PALLET_HALF_X + ZONE_MARGIN)))
    mods["frame_pos"][0] = round(px, 4)
    # The rail rack beyond the pallet's zone, at the outer corner.
    if rails and _overlap(rails["zone"], mods["zone"]) > 0.0:
        far = _span(mods["zone"], 0)[0 if sx < 0 else 1]
        half = rails["zone"]["size"][0] / 2.0
        rx = far + sx * (ZONE_MARGIN + half)
        dx = rx - rails["zone"]["pos"][0]
        rails["zone"]["pos"][0] = round(rx, 4)
        for s in v["stocks"]:
            if s["name"] == "rails":
                s["pick_pos"][0] = round(s["pick_pos"][0] + dx, 4)
                for b in s.get("boxes", []):
                    b["pos"][0] = round(b["pos"][0] + dx, 4)
        corner = sx * (2.438 + v["two_flat_racks"]["gap_m"] / 2.0) - sx * 0.05
        rails["frame_pos"][0] = round(corner, 4)
    _pin_arm(v)
    return v


def _pin_arm(v):
    """The pin arm across the gap from the tube (not a KR 210): stowed turned
    on joint 1, raised, drawn back from the gap, its track longer at the end
    toward which the bays leave."""
    tube_rack = v["holder"].get("rack")
    for a in v["arms"]:
        if not any(w["arm"] == a["name"] and w["kind"] == "locate" for w in v["work"]):
            continue
        if a.get("rack") == tube_rack or a["model"] == "kr210_r2700_2" or "track" not in a:
            continue
        a["stow_joints_deg"][0] = 180.0
        back = -1.0 if a["base_pos"][0] < v["tube"]["axis_x"] else 1.0
        t = a["track"]
        a["base_pos"][0] = round(a["base_pos"][0] + back * PIN_ARM_BACK, 4)
        a["base_pos"][2] = round(a["base_pos"][2] + PIN_ARM_UP, 4)
        b = t["beam"]
        b["pos"][0] = round(b["pos"][0] + back * PIN_ARM_BACK, 4)
        b["size"][2] = round(b["size"][2] + PIN_ARM_UP, 4)
        b["pos"][2] = round(b["pos"][2] + PIN_ARM_UP / 2.0, 4)
        bays = _port(v, "bays")
        sy = 1.0 if bays and bays["zone"]["pos"][1] > 0 else -1.0
        y0, y1 = _span(b, 1)
        if sy > 0:
            t["hi"] = round(t["hi"] + PIN_TRACK_MORE, 4)
            y1 += PIN_TRACK_MORE
        else:
            t["lo"] = round(t["lo"] - PIN_TRACK_MORE, 4)
            y0 -= PIN_TRACK_MORE
        _set_span(b, 1, y0, y1)
