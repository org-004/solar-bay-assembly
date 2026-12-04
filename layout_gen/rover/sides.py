"""sides.py: the side moves of run 164 (README.md, "Moves (run 164)").

- rails_deck: the rails at the same end (+Y or -Y) as the module pallet.
  The pallet's zone covers platform b's whole width beyond that end, and
  zones may not overlap in plan (only the tubes' and bays' may be one), so
  the rail rack stands on platform b's deck at that end, between the module
  arm's beam and the bolt arm's stowed beam, and travels with the platform;
  the rails' port is a zone beside the pallet's dock beyond the same end,
  where a rail cart stands to exchange the rack's cassette of 40 rails.
- modules_plus_x_wide: modules +X (run 156's pallet beside platform b's +X
  side) at the 4.0 m lane, the module arm 0.2 m out from v2 as at the 4.2 m
  lane, so the tube and every other arm go down to 1.6 m with that lane's
  shorter rail_set and module_set legs; the pallet stands the lane's
  tolerance + 15 mm off the platform (the gap rows), its deck at 1.15 m.
- rails_plus_x_beside: the rails at +X with the modules at +X: the rack
  beside platform b's +X side as rails +X has it, moved along Y clear of
  the pallet's zone.
- pins_minus_y_deck: pins at -Y with the bays at -Y: run 156's pins +Y over
  platform a's deck mirrored in y = 0 (the bays' 2.6 m zone covers the
  lane-floor feeder, refuted by 137).

Each registers itself in moves.MOVES; moves.needed names it.
"""

import moves

EPS = 1e-9
HALF_LEN = 6.058 / 2.0  # a platform's half length
WIDTH = 2.438  # a platform's width

# ------------------------------------------------------------ rails on the deck

RACK_OUT_M = 1.00  # the rack's centre this far beyond the module arm's base axis
RACK_SIZE = [0.6, 0.4]  # v2's rack in plan (rails long side along X)
RACK_END_IN_M = 0.03  # the rack's outer face inside the platform's end
RAILS_ZONE_GAP_M = 0.01  # the rails' zone beyond the pallet's, along X
RAILS_ZONE_X_M = 0.8
RAILS_ZONE_Y_M = 0.8


def rails_deck(cs, lay):
    """The rail rack on platform b's deck at the end (+Y or -Y) where the
    module pallet stands (run 164): its centre RACK_OUT_M beyond the module
    arm's base axis (between the arm's beam and the bolt arm's stowed beam),
    its outer face RACK_END_IN_M inside the platform's end, its pick at v2's
    height (0.33 m above the arm's base); the arm takes rails at that end of
    its track. The rails' port: a zone beside the pallet's dock beyond the
    same end (zones apart in plan), its frame on platform b's corner."""
    side = cs["ports"]["rails"]
    if side not in ("+Y", "-Y") or cs["ports"]["modules"] != side:
        raise ValueError("rails_deck: rails at the module pallet's end (+Y or -Y) only")
    s = 1.0 if side == "+Y" else -1.0
    arm = [a for a in lay["arms"] if "rail_take" in a.get("stops", {})][0]
    if arm["base_pos"][0] < 0:
        raise ValueError("rails_deck: built with the module arm on platform b (+X)")
    mz = [q for q in lay["ports"] if q["crosses"] == "modules"][0]["zone"]
    if (mz["pos"][1] - s * HALF_LEN) * s <= 0:
        raise ValueError("rails_deck: the module pallet's zone is not beyond the %s end" % side)
    bx = arm["base_pos"][0]
    x = round(bx + RACK_OUT_M, 6)
    y = round(s * (HALF_LEN - RACK_END_IN_M - RACK_SIZE[1] / 2.0), 6)
    pick_z = round(arm["base_pos"][2] + 0.33, 6)
    top = pick_z - 0.20
    deck = 0.37
    stock = [t for t in lay["stocks"] if t["name"] == "rails"][0]
    stock["pick_pos"] = [x, y, pick_z]
    stock["boxes"] = [{"name": "rack", "size": [RACK_SIZE[0], RACK_SIZE[1], round(top - deck, 6)],
                       "pos": [x, y, round((top + deck) / 2.0, 6)]}]
    stock["outside"] = False
    stock["rack"] = "b"
    stock["how"] = ("Rails with their straps and bolts on, in a rack on platform b's deck at its "
                    "%s end beside the module arm's beam, which presents one rail at a time on two "
                    "pegs, top up, long side along X, its strap hanging open; it travels with the "
                    "platform and its cassette of 40 rails is exchanged from the rails' port "
                    "(run 164)." % side)
    stock["basis"] = "ours"
    stock["source"] = "Designed here (run 164, rails_deck)."
    edge = lay["rover_lane"]["width_m"] / 2.0 + WIDTH
    z_lo = mz["pos"][0] - mz["size"][0] / 2.0
    z_hi = mz["pos"][0] + mz["size"][0] / 2.0
    lo = z_hi + RAILS_ZONE_GAP_M
    zx = round(lo + RAILS_ZONE_X_M / 2.0, 6)
    near = HALF_LEN + lay["rover_lane"]["misalign_m"] + 0.03
    zy = round(s * (near + RAILS_ZONE_Y_M / 2.0), 6)
    port = [p for p in lay["ports"] if p["crosses"] == "rails"][0]
    port["frame_pos"] = [round(min(edge, max(z_lo, edge - 0.05)), 6), round(s * HALF_LEN, 6), 0.37]
    port["frame_yaw_deg"] = moves.YAW[side]
    port["zone"] = {"size": [RAILS_ZONE_X_M, RAILS_ZONE_Y_M, 2.4], "pos": [zx, zy, 1.2]}
    port["unit"] = ("A rail cart beside the module pallet's dock beyond platform b's %s end that "
                    "exchanges the deck rack's cassette of 40 rails (four bays) from the side."
                    % side)
    port["presents"] = ("One rail, top up, long side along X, its top face %.3f m above the ground, "
                        "on the deck rack." % top)
    arm["stops"]["rail_take"] = [round(s * abs(arm["track"]["hi" if s > 0 else "lo"]), 6)]


# ------------------------------------------------------------ modules +X at 4.0 m

MODULES_X_WIDE_TUBE_Z = 1.6  # as the 4.2 m lane (moves.WIDE_LANE_TUBE_Z)
# The pallet's deck (run 156: 1.0 m). With the lane at 3.95 m (platform b and
# the arm 50 mm in, the pallet 65 mm off) module 35's take was not reached
# at 1.0 m; at 1.15 m every gap row passes (1.3 m: the stack over its zone).
MODULES_X_WIDE_DECK = 1.15


def out_gap(cs):
    """A zone beside platform b's +X side stands this far off its nominal
    place: the lane's tolerance outward and 15 mm."""
    return round(cs["base"]["lane_hi_m"] - cs["base"]["lane_m"] + 0.015, 6)


def modules_plus_x_wide(cs, lay):
    """Modules +X at a lane wider than 3.8 m (run 164): run 156's pallet
    beside platform b's +X side, the module arm MODULES_X_ARM_OUT farther
    out on top of the lane's own move, so 0.2 m out from v2 at 4.0 m as at
    the 4.2 m lane: the tube and every arm but the module arm go down to
    1.6 m and the rail_set / module_set legs are the 4.2 m lane's."""
    lane = cs["base"]["lane_m"]
    if lane < 3.8 + EPS or lane > 4.0 + EPS:
        raise ValueError("modules_port: +X wide built at the 4.0 m lane only")
    z = cs["tube"]["axis_z_m"]
    if z is not None and not z[0] - EPS <= MODULES_X_WIDE_TUBE_Z <= z[1] + EPS:
        raise ValueError("modules_port: +X at %.1f m needs the tube at %.2f m, the set asks "
                         "%s to %s m" % (lane, MODULES_X_WIDE_TUBE_Z, z[0], z[1]))
    cs2 = dict(cs, ports=dict(cs["ports"], rails="+Y"), base=dict(cs["base"], lane_m=3.8))
    moves.modules_plus_x(cs2, lay)  # the pallet at platform b's side as it stands now
    # modules_plus_x placed the stops for a 3.8 m lane; lane_wider already
    # shifted them: undo the second shift.
    for a in lay["arms"]:
        if "module_take" in a.get("stops", {}):
            a["stops"]["module_set"] = [round(y - moves.MODULE_SET_SHIFT, 6)
                                        for y in a["stops"]["module_set"]]
    # The gap rows set platform b out by the lane's whole tolerance (50 mm at
    # 3.95 to 4.05 m; 25 mm at 3.8): at 40 mm off it the zone met the stowed
    # cell (-10 mm). The pallet stands the tolerance + 15 mm off; the module
    # arm stays (25 mm farther out with it, rail 0 was 1 mm short with the
    # rover 100 mm toward platform a; the far modules are reached without).
    extra = round(max(0.0, out_gap(cs) - moves.MODULES_X_GAP), 6)
    for pl in lay["pallets"]:
        pl["base_height"] = MODULES_X_WIDE_DECK
        pl["how"] = pl["how"].replace("lifted to 1.0 m (run 156)", "lifted to %.2f m (run 164)"
                                      % MODULES_X_WIDE_DECK)
    for q in lay["ports"]:
        if q["crosses"] == "modules":
            q["presents"] = q["presents"].replace("1.0 m above", "%.2f m above" % MODULES_X_WIDE_DECK)
    if extra > EPS:
        for pl in lay["pallets"]:
            pl["pos"][0] = round(pl["pos"][0] + extra, 6)
        for q in lay["ports"]:
            if q["crosses"] == "modules":
                q["zone"]["pos"][0] = round(q["zone"]["pos"][0] + extra, 6)
    dz = MODULES_X_WIDE_TUBE_Z - lay["tube"]["axis_z"]
    if dz < -EPS:
        moves.lower_tube(lay, dz, keep=("module_arm",))
    for r in lay["approaches"]:
        if r["kind"] in moves.WIDE_LANE_LEGS_M:
            r["approach_m"] = min(r["approach_m"], moves.WIDE_LANE_LEGS_M[r["kind"]])
            r["retreat_m"] = min(r["retreat_m"], moves.WIDE_LANE_LEGS_M[r["kind"]])


RAILS_BESIDE_GAP_M = 0.01  # the rails' zone beyond the pallet's along Y


def rails_plus_x_beside(cs, lay):
    """The rail rack beside platform b's +X side as rails +X builds it, but
    along Y beyond the module pallet's zone (+Y of it), the module arm's
    rail_take stop with it."""
    if cs["ports"]["rails"] != "+X" or cs["ports"]["modules"] != "+X":
        raise ValueError("rails_port: +X beside the modules at +X only")
    cs2 = dict(cs, ports=dict(cs["ports"], rails="+X"))
    moves.rails_port(cs2, lay)
    mz = [q for q in lay["ports"] if q["crosses"] == "modules"][0]["zone"]
    port = [p for p in lay["ports"] if p["crosses"] == "rails"][0]
    y = round(mz["pos"][1] + mz["size"][1] / 2.0 + RAILS_BESIDE_GAP_M + port["zone"]["size"][1] / 2.0, 6)
    stock = [t for t in lay["stocks"] if t["name"] == "rails"][0]
    stock["pick_pos"][1] = y
    stock["boxes"][0]["pos"][1] = y
    port["frame_pos"][1] = y
    port["zone"]["pos"][1] = y
    # rails_port leaves 50 mm off the platform; a lane tolerance of 50 mm
    # (3.95 to 4.05 m) needs the tolerance + 15 mm, rack and pick with it.
    extra = round(max(0.0, out_gap(cs) - 0.05), 6)
    if extra > EPS:
        stock["pick_pos"][0] = round(stock["pick_pos"][0] + extra, 6)
        stock["boxes"][0]["pos"][0] = round(stock["boxes"][0]["pos"][0] + extra, 6)
        port["zone"]["pos"][0] = round(port["zone"]["pos"][0] + extra, 6)
    stock["how"] = stock["how"].replace("at the middle of the module arm's track",
                                        "beside the module pallet's dock, toward +Y")
    for a in lay["arms"]:
        if "rail_take" in a.get("stops", {}):
            a["stops"]["rail_take"] = [y]


# ------------------------------------------------------------ pins -Y over the deck

def pins_minus_y_deck(cs, lay):
    """Pins in at -Y over platform a's deck (run 164): pins_plus_y_deck
    (run 156) mirrored in y = 0. The nests stay at y -2.3 (pin_arm_a) and
    2.3 (pin_arm_b); nest 1 is now the outer one, its conveyor running from
    the -Y end past nest 0."""
    if cs["ports"]["pin_magazines"] != "-Y":
        raise ValueError("pins_port: -Y over the deck only for pins at -Y")
    moves.pins_plus_y_deck(cs, lay)
    outer = moves.PIN_DECK_OUTER
    for it in lay["items"]:
        if it["name"] in ("pin_lane", "pin_feeder"):
            for b in it["boxes"]:
                b["pos"][1] = round(-b["pos"][1], 6)
            it["does"] = it["does"].replace("+Y end", "-Y end").replace("run 156", "run 164")
    for t in lay["stocks"]:
        if t["part"] == "pin magazine":
            k = 0 if t["pick_pos"][1] < 0 else 1
            t["pick_pos"][0] = round(t["pick_pos"][0] + (outer if k == 0 else -outer), 6)
            t["how"] = t["how"].replace("+Y end", "-Y end")
    # the boxes were mirrored, so conveyor/nest k now stands at -y: rename them
    for it in lay["items"]:
        if it["name"] == "pin_lane":
            for b in it["boxes"]:
                if b["name"][-1] in "01":
                    b["name"] = b["name"][:-1] + ("1" if b["name"][-1] == "0" else "0")
    port = [p for p in lay["ports"] if p["crosses"] == "pin_magazines"][0]
    port["frame_pos"][1] = round(-port["frame_pos"][1], 6)
    port["frame_yaw_deg"] = moves.YAW["-Y"]
    port["zone"]["pos"][1] = round(-port["zone"]["pos"][1], 6)
    port["unit"] = port["unit"].replace("+Y end", "-Y end")
    port["presents"] = port["presents"].replace("+Y end", "-Y end")


moves.MOVES.update({
    "rails_port +Y deck": rails_deck,
    "rails_port -Y deck": rails_deck,
    "modules_port +X 4.0": modules_plus_x_wide,
    "rails_port +X beside modules": rails_plus_x_beside,
    "pins_port -Y deck": pins_minus_y_deck,
})
