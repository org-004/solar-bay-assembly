r"""ways.py: the tube's and the bay's ports on the sides a set asks (run 122).

Every template stages one way: the tube comes in over the +Y end, is worked in
three stages moved toward -Y, and the bay leaves over the -Y end. restage()
writes the other three combinations of tubes_in and bays_out (+Y/+Y, -Y/-Y,
-Y/+Y) on the same cell, reading these rules of the form at 9748c3b:

- Stage s puts the tube at "tube" moved by tube_offset_m along +Y; offsets
  may be of either sign and in either order (src/layout_racks.cc ReadStaging
  checks neither). The bay's frame keeps the layout's axes, so the plain end
  always points -Y and the neck +Y.
- Nothing holds the tube outside the cell by rule: "held_by" is words. What is
  checked at each stage is the holder's grips (each gripped stretch inside a
  saddle) and one angle pin at an end stretch (bay_hold_0 or bay_hold_10) by
  the holder or an item (src/layout_stages.cc StageHoldRows; a box within
  clearance_m of the stretch along Y and within radius + clearance_m across).
- Every item that does not travel stands wholly in the zone of the one port
  that names it (src/layout_rows.cc PortRows): a unit can pin an end only
  where that end lies beyond the cell's end on its own port's side.
- The transfer row slides the tube and what is built on it by the offsets'
  difference against the holder (src/layout_stage_rows.cc TransferRow): a set
  rail may never pass a stand, so the stands stand at the end the tube moves
  away from, and an end pinned inside the cell must be the one that trails.

So the built part always goes toward the bays' end: the stages run the
template's offsets in reverse when bays_out is +Y, the stands mirror to the
-Y end, and each end stretch is pinned by the unit of its own end where it
lies beyond the cell: -Y/+Y needs nothing else (shown, 1-pin-arm cell,
975 rows at 9748c3b, bay 750.2 s).

SHARED_END: +Y/+Y and -Y/-Y (staged) have no held construction. The far end
has no unit (a tubes or bays port must hand over its way, which only one port
may name, and hosting a unit in another flow's port is refused), so whatever
is built must never lie beyond the far end: the stages must move the tube
toward the shared end. The stage that works the rail nearest the far end (rail
0 or 9) then has the near end just inside or just beyond the cell, the far
end beyond the far end; its angle pin is at the near end, by the holder or by
the unit's jaws, and every later transfer slides that stage's rails through
the pin's place. A box that pins an end stretch reaches within radius +
clearance_m of the axis (StageHoldRows), so it is within clearance_m - 2.5 mm
of a passing rail's closed strap (a square 64.5 mm from the axis; bay_model.cc
RailBoxes), and the transfer row holds rails to clearance_m (layout_sweep.h:
by design only against the tube). Shown: with every stage 0.65 m toward the
shared end, every row passes but "stage 1 to 2" and "stage 2 to 3", 3.5 mm
(limit 15). Staged toward the far end instead, the checker passes the cell
(974 rows) with up to 5.7 m of built tube unheld beyond the far end: "held_by"
is words, the checker never asks; refused here as physically false.
"""

import copy

import moves

FIRST_RAIL = 0.16     # plain end to rail 0 (bay_hardware.h kFirstRailY)
PITCH = 1.144         # rail to rail
SECTION = 10.616      # plain end to neck end
END = 0.10            # the plain end's joint stretch and the neck stretch
RAILS, MODULES = 10, 9
ZONE_OFF = 3.05       # a ways zone begins this far from y = 0 (the templates'),
                      # and misalign_m further when the tube is on rack b
OUTWARD = 0.04        # jaws drawn this far toward the tube's end from its end
                      # stretch: a rail beside them keeps 80 mm less misalign_m
ZONE_LEN = 12.0
JAW_X = 0.068         # a jaw's inner face from the axis: clear of a passing strap
JAW_W, JAW_H = 0.08, 0.06  # across, high: top at the axis, 44 mm below a rail's feet
LIFT = 0.12


def _r(v, n=4):
    return round(v, n)


def _stages_of(lay):
    """(offsets, rails, modules) of a template's forward staging, or None."""
    st = lay.get("staging", {}).get("stages", [])
    offs = [s["tube_offset_m"] for s in st]
    if len(st) < 2 or any(b >= a for a, b in zip(offs, offs[1:])):
        return None
    return offs


def _points(text, n):
    out = []
    for part in [p for p in text.split(",") if p]:
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b or a) + 1))
    return out if text != "all" else list(range(n))


def _ranges(xs):
    xs, out = sorted(xs), []
    for x in xs:
        if out and x == out[-1][1] + 1:
            out[-1][1] = x
        else:
            out.append([x, x])
    return ",".join("%d" % a if a == b else "%d-%d" % (a, b) for a, b in out)


def _unit_box(name, size, pos):
    return {"name": name, "size": [_r(v) for v in size], "pos": [_r(v) for v in pos]}


def _jaws(name, lay, y):
    """A pair of jaws at y that pin an end stretch. On rack a beside it, their
    tops at the axis (44 mm below a rail's feet, 6 mm off a strap's side); on
    rack b, which the checker sets off in x, a pad under it as wide as the gap
    band and one above drawn open by the lift the tube comes in at (run 113's
    jaws on rack b)."""
    ax, az = lay["tube"]["axis_x"], lay["tube"]["axis_z"]
    if lay["holder"].get("rack") != "b":
        return [_unit_box("%s_%s" % (name, nm), [JAW_W, END, JAW_H],
                          [ax + sx * (JAW_X + JAW_W / 2.0), y, az - JAW_H / 2.0])
                for nm, sx in (("neg", -1.0), ("pos", 1.0))]
    racks = lay["two_flat_racks"]
    open_x = max(racks["gap_m"] - racks["gap_lo_m"], racks["gap_hi_m"] - racks["gap_m"])
    wide = 0.1 + 2.0 * open_x
    return [_unit_box(name + "_neg", [wide, END, JAW_W], [ax, y, az - 0.064 - JAW_W / 2.0]),
            _unit_box(name + "_pos", [wide, END, JAW_W],
                      [ax, y, az + 0.064 + LIFT + 0.02 + JAW_W / 2.0])]


def zone_off(lay):
    """Where the ways zones begin: rack b, set down up to misalign_m along Y,
    must stow clear of them."""
    return ZONE_OFF + (lay["two_flat_racks"].get("misalign_m", 0.0)
                       if lay["holder"].get("rack") == "b" else 0.0)


def plan(lay, tubes, bays):
    """The staging for tubes_in/bays_out at opposite ends, or None:
    {"offsets": offsets from the template's "tube" in the new order,
     "reverse": the tube moves +Y, "pins": [(stage, end stretch, flow)]}.
    One end for both is SHARED_END: None."""
    offs = _stages_of(lay)
    if offs is None or {tubes, bays} != {"+Y", "-Y"}:
        return None
    reverse = bays == "+Y"
    seq = list(reversed(offs)) if reverse else list(offs)
    pe0 = lay["tube"]["plain_end_y"]
    # On rack b the tube moves with the rack, the units stand still.
    need = (lay["two_flat_racks"].get("misalign_m", 0.0)
            if lay["holder"].get("rack") == "b" else 0.0) + 0.01
    units = {tubes: "tubes", bays: "bays"}
    z0 = zone_off(lay)
    pins = []
    for k, o in enumerate(seq):
        pe = pe0 + o
        ne = pe + SECTION
        if min(pe + END, -z0) - pe >= need:
            pins.append((k, 0, units["-Y"]))
        elif ne - max(ne - END, z0) >= need:
            pins.append((k, 10, units["+Y"]))
        else:
            return None
    return {"offsets": seq, "reverse": reverse, "pins": pins}


def restage(lay, tubes, bays):
    """[(label, layout)]: the layout with its tube and bay ports at the sides
    asked and its stages, stands, units, ways and the module arm's stops
    rewritten to match; [] when the cell is not of the templates' form."""
    if tubes == "+Y" and bays == "-Y":
        return [("ways_template", lay)]
    p = plan(lay, tubes, bays)
    if p is None:
        return []
    v = copy.deepcopy(lay)
    st0 = lay["staging"]["stages"]
    pe0 = lay["tube"]["plain_end_y"]
    ax, az = lay["tube"]["axis_x"], lay["tube"]["axis_z"]
    rev, seq = p["reverse"], p["offsets"]
    z0 = zone_off(lay)

    # The places the template's arms work at.
    rail_at, mod_at = set(), set()
    for s in st0:
        for k in _points(s["rails"], RAILS):
            rail_at.add(_r(pe0 + s["tube_offset_m"] + FIRST_RAIL + PITCH * k, 3))
        for m in _points(s["modules"], MODULES):
            mod_at.add(_r(pe0 + s["tube_offset_m"] + FIRST_RAIL + PITCH * (m + 0.5), 3))
    centre = (min(rail_at) + max(rail_at)) / 2.0

    # The stands: mirrored to the other end when the tube moves +Y.
    for b in v["holder"]["boxes"]:
        y = b["pos"][1]
        b["pos"][1] = _r(2.0 * centre - y if rev else y)
    edge = moves.LENGTH / 2.0 - 0.003
    for b in v["holder"]["boxes"]:
        y, h = b["pos"][1], b["size"][1] / 2.0
        if abs(y) + h > edge:     # a stand mirrored to the end keeps on the deck
            b["size"][1] = _r(2.0 * (edge - abs(y)))
    saddle_len = {_r(b["pos"][1]): b["size"][1] for b in v["holder"]["boxes"]
                  if "saddle" in b["name"]}
    saddles = list(saddle_len)
    lo_s, hi_s = min(saddles), max(saddles)

    stages, rail_place, mod_place = [], {}, {}
    done_r, done_m = set(), set()
    for k, o in enumerate(seq):
        pe = pe0 + o
        last = k == len(seq) - 1
        rails = []
        for r in range(RAILS):
            y = _r(pe + FIRST_RAIL + PITCH * r, 3)
            free = y > hi_s + 0.2 if rev else y < lo_s - 0.2
            if r not in done_r and y in rail_at and (free or last):
                rails.append(r)
                rail_place[r] = y
        done_r |= set(rails)
        mods = []
        for m in range(MODULES):
            y = _r(pe + FIRST_RAIL + PITCH * (m + 0.5), 3)
            if m not in done_m and m in done_r and m + 1 in done_r and y in mod_at:
                mods.append(m)
                mod_place[m] = y
        done_m |= set(mods)
        grips = []
        for h in range(1, RAILS):
            c = pe + FIRST_RAIL + PITCH * (h - 0.5)
            for y in saddles:
                if abs(c - y) < 1e-3:
                    grips.append({"hold": h, "length": min(0.3, saddle_len[y])})
        if not rails or not grips:
            return []
        stages.append({"rails": rails, "modules": mods, "grips": grips, "pe": pe})
    if len(done_r) != RAILS or len(done_m) != MODULES:
        return []

    # The units: one per end used (one serves both when they share an end),
    # a bed beyond the end under the tube and a pair of jaws beside each end
    # stretch it pins, inside its zone.
    sides = {tubes: ["tubes"]}
    sides.setdefault(bays, []).append("bays")
    unit_of = {}
    items = [i for i in v["items"] if i["name"] not in ("infeed_unit", "outfeed_unit")]
    for side, flows in sides.items():
        sgn = 1.0 if side == "+Y" else -1.0
        name = "infeed_unit" if "tubes" in flows else "outfeed_unit"
        for f in flows:
            unit_of[f] = name
        boxes = [_unit_box("bed", [0.4, 10.0, _r(az - 0.35)],
                           [ax, sgn * (z0 + 5.05), _r((az - 0.35) / 2.0)])]
        for k, end, by in p["pins"]:
            if by not in flows:
                continue
            pe = stages[k]["pe"]
            mid = pe + END / 2.0 if end == 0 else pe + SECTION - END / 2.0
            mid += OUTWARD if end == 10 else -OUTWARD
            y = sgn * max(abs(mid), z0 + END / 2.0 + 1e-3)
            boxes += _jaws("jaw_%d" % (k + 1), v, y)
        what = " and ".join(flows)
        items.append({
            "name": name,
            "does": ("A separate unit at the %s port beyond the %s end (run 122): a bed under "
                     "the tube and a carriage whose jaws close beside the tube's end stretch "
                     "and pin its angle at the stages it holds that end (one pair drawn at each "
                     "such place); it %s." % (what, side,
                                             "brings the bare tube in and takes the finished bay "
                                             "out" if len(flows) == 2 else
                                             "brings the bare tube in" if flows == ["tubes"] else
                                             "carries the built part and takes the bay out")),
            "travels_inside": False, "mass_kg": 800.0, "boxes": boxes,
            "basis": "ours", "source": "Designed here as an envelope."})
    v["items"] = items

    # The ports: frame on the end's outline under the tube, zone beyond it;
    # a shared end gets one zone (the bays' width) named by both.
    for crosses, field_side in (("tubes", tubes), ("bays", bays)):
        port = moves.port_of(v, crosses)
        sgn = 1.0 if field_side == "+Y" else -1.0
        width, height = (2.6, 2.6) if (crosses == "bays" or tubes == bays) else (0.5, 2.4)
        moves.set_port(port, [ax, sgn * moves.LENGTH / 2.0, moves.DECK], field_side,
                       [width, ZONE_LEN, height], [ax, sgn * (z0 + ZONE_LEN / 2.0),
                                                   height / 2.0])
        other = "bays" if crosses == "tubes" else "tubes"
        port["shares_zone_with"] = moves.port_of(v, other)["name"] if tubes == bays else ""
        mine = unit_of[crosses]
        shared = crosses == "bays" and mine == unit_of["tubes"]
        port["hands_over"] = ([] if shared else ["item:" + mine]) + [
            "way:tube_in" if crosses == "tubes" else "way:bay_out"]
        port["unit"] = ("The %s unit beyond the %s end (run 122's ways move)."
                        % ("in-and-out" if tubes == bays else
                           "infeed" if crosses == "tubes" else "outfeed", field_side))
        if crosses == "tubes":
            port["presents"] = ("The tube level and parallel to Y, its locating holes straight "
                                "up, its plain end toward -Y, wholly beyond the %s end and "
                                "0.12 m above its place." % field_side)
        else:
            port["presents"] = ("The finished bay as it lies at the last stage: level, modules "
                                "up, drawn out over the %s end." % field_side)

    # The tube's place is the first stage's; the stages' offsets from it.
    first = seq[0]
    v["tube"]["plain_end_y"] = _r(pe0 + first)
    pe_f, pe_l = pe0 + first, stages[-1]["pe"]
    if tubes == "+Y":
        d_in = z0 + 0.1 - pe_f
    else:
        d_in = -z0 - 0.1 - (pe_f + SECTION)
    if bays == "+Y":
        d_out = z0 + 0.1 - pe_l
    else:
        d_out = -z0 - 0.1 - (pe_l + SECTION)
    v["tube_in"]["path"] = [[0, _r(d_in), LIFT], [0, 0, LIFT], [0, 0, 0]]
    v["tube_in"]["what"] = ("On the unit beyond the %s end the bare tube lies wholly beyond the "
                            "end, %.2f m above its place, and slides %s through the open saddles "
                            "until it lies at its first stage's place, then is lowered into them."
                            % (tubes, LIFT, "toward -Y" if d_in < 0 else "toward +Y"))
    v["bay_out"]["path"] = [[0, 0, 0], [0, 0, LIFT], [0, _r(d_out), LIFT]]
    v["bay_out"]["what"] = ("At the last stage the unit beyond the %s end, whose jaws pin the "
                            "tube there, lifts the finished bay %.2f m out of the saddles and "
                            "draws it toward %s until it lies wholly beyond the end."
                            % (bays, LIFT, bays))

    for k, s in enumerate(stages):
        o = s["pe"] - pe_f
        pin = next(x for x in p["pins"] if x[0] == k)
        by = unit_of[pin[2]]
        other = "+Y" if pin[1] == 0 else "-Y"
        bare = (rev and other == "-Y") or (not rev and other == "+Y")
        far_end = s["pe"] if other == "-Y" else s["pe"] + SECTION
        inside = abs(far_end) < moves.LENGTH / 2.0
        s.update({"name": str(k + 1), "tube_offset_m": _r(o), "rails": _ranges(s.pop("rails")),
                  "modules": _ranges(s.pop("modules")),
                  "angle_pin_hold": pin[1], "angle_pin_by": "item:" + by,
                  "held_by": ("The %s holds the %s beyond its end and pins the angle there; the "
                              "saddles carry the tube in the cell; what lies beyond the %s end "
                              "is %s." % (by.replace("_", " "),
                                           "neck" if pin[1] == 10 else "plain end", other,
                                           "nothing" if inside else
                                           "bare tube, nothing built on it" if bare else
                                           "carried by the unit there")),
                  "note": "Run 122's ways move: plain end at y = %.3f." % s.pop("pe")})
    v["staging"]["stages"] = [{k: s[k] for k in ("name", "tube_offset_m", "rails", "modules",
                                                 "grips", "angle_pin_hold", "angle_pin_by",
                                                 "held_by", "note")} for s in stages]
    v["staging"]["why"] = ((v["staging"].get("why", "") + " ").lstrip() +
                           "Run 122: the tube moves toward the bays' end (%s) from stage to "
                           "stage, the stands at the other end so that no rail passes one."
                           % bays).strip()
    v["holder"]["grips"] = copy.deepcopy(v["staging"]["stages"][0]["grips"])
    v["holder"]["angle_pin_hold"] = v["staging"]["stages"][0]["angle_pin_hold"]

    # The module arm's stops: each rail and module at its new place; a track
    # runs out to its beam's end if a place lies beyond it.
    for arm in v["arms"]:
        stops = arm.get("stops", {})
        tr = arm.get("track")
        for kind, place, n in (("rail_set", rail_place, RAILS), ("module_set", mod_place, MODULES)):
            if kind not in stops or len(stops[kind]) != n:
                continue
            ys = [place[i] for i in range(n)]
            if tr:
                ys = [moves.clamp(y, tr["lo"], tr["hi"]) for y in ys]
            stops[kind] = [_r(y) for y in ys]
    label = "ways%s%s" % (tubes, bays)
    # A shared zone takes the end: a pin feeder there goes to its corner.
    pin_port = moves.port_of(v, "pin_magazines")
    if moves.side_of(pin_port) == bays:
        corner = moves.move_pins(v, bays)
        if not corner:
            return []
        label += "+" + corner[0][0]
        v = corner[0][1]
    v["summary"] = (v.get("summary", "") + " Tubes in over the %s end, bays out over the %s end "
                    "(run 122)." % (tubes, bays)).strip()
    return [(label, v)]
