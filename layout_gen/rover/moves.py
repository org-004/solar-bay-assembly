"""moves.py: the changes a constraint-set/1 set may need from a rover template.

Each move is a function (cs, layout) -> None that changes the layout in place
toward the set; needed() names the moves a set needs from a template, in the
order they are applied. Which moves are shown on the pinned checker is
generate.SHOWN; the evidence is README.md, "Moves".
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bench"))

import arms  # noqa: E402
import conform  # noqa: E402
import conform_rover  # noqa: E402

EPS = 1e-9
# Platform-borne things move with their platform when the lane widens: platform
# a on -X, b on +X; things on the lane floor stay (layout/layout_rover_rows.cc).
SIDES = ("+X", "-X", "+Y", "-Y")
YAW = {"+X": 0.0, "+Y": 90.0, "-X": 180.0, "-Y": -90.0}


def _eq(a, b):
    return abs(a - b) < EPS


# ---------------------------------------------------------------- restatements

def restate_lane_figures(cs, lay):
    b, lane = cs["base"], lay["rover_lane"]
    lane["width_m"], lane["width_lo_m"], lane["width_hi_m"] = b["lane_m"], b["lane_lo_m"], b["lane_hi_m"]


def misalign(cs, lay):
    lay["rover_lane"]["misalign_m"] = cs["base"]["misalign_m"]


def misalign_more(cs, lay):
    """Platform b up to the set's misalignment along Y (50 mm; v2 25 mm): the
    things that stand beyond platform b's ends (the rail rack, the module
    pallet) and their ports' zones move out along Y by the difference, so
    that platform b's stowed things stay clear of the zones (the gap rows'
    "port stowed clear of zone" bound at 18.8 mm with v2's places)."""
    d = cs["base"]["misalign_m"] - lay["rover_lane"]["misalign_m"]
    misalign(cs, lay)
    if d <= EPS:
        return
    half = 6.058 / 2.0

    def out(y):
        return d if y > 0 else -d

    for t in lay["stocks"]:
        if t.get("outside") and t["pick_pos"][0] > 0 and abs(t["pick_pos"][1]) > half:
            dy = out(t["pick_pos"][1])
            t["pick_pos"][1] += dy
            for b in t.get("boxes", []):
                b["pos"][1] += dy
    for t in lay["pallets"]:
        if t["pos"][0] > 0 and abs(t["pos"][1]) > half:
            t["pos"][1] += out(t["pos"][1])
    for q in lay["ports"]:
        if q["crosses"] in ("modules", "rails") and q["frame_pos"][0] > 0 \
                and abs(q["zone"]["pos"][1]) > half:
            q["zone"]["pos"][1] += out(q["zone"]["pos"][1])


def end_frames(cs, lay):
    lay["rover_lane"]["end_frames"] = cs["base"]["end_frames"]


def clearance(cs, lay):
    lay["margins"]["clearance_m"] = cs["margins"]["clearance_m"]


def clearance_more(cs, lay):
    """A wider clearance (20 or 25 mm): the margin written, and
    - the pin tool's nose made the narrow, long one shown on two racks at
      26 mm (run 097, lg_witness_clearance_26mm: 7 x 7 x 125 mm, the tool
      0.28 m long): at 25 mm v2's 16 mm nose came 20 mm from the modules'
      flanges and its body 21 mm from the rails' webs;
    - the pin lane and its nests 0.2 m nearer the axis (pin_lane_at): with
      the rover 100 mm toward the pin arms, link 3 came within 25 mm of it;
    - both pin arms and their beams 10 mm nearer the axis (1.10 m, inside
      run 115's 1.12 m): their carriages passed the portal's legs at
      24.999 mm with the rover 100 mm the other way;
    - the bolt arm's wait shoulder 2 deg lower (-172): its link 5 passes the
      C-arms at 53 mm instead of 50 mm when the rover sweeps."""
    clearance(cs, lay)
    if cs["margins"]["clearance_m"] <= 0.015 + EPS:
        return
    for a in lay["arms"]:
        for t in a["tools"]:
            if t["name"] == "pin_tool":
                t["length"] = 0.28
                nose = t["boxes"][-1]
                nose["size"] = [0.007, 0.007, 0.125]
                nose["pos"] = [0.0, 0.0, 0.2175]
        if a["name"].startswith("pin_arm") and "lane_floor" in a:
            a["base_pos"][0] = -1.10
            a["track"]["beam"]["pos"][0] = -1.10
        if a["name"] == "bolt_arm":
            a["wait_joints_deg"][1] = min(a["wait_joints_deg"][1], -172.0)
    pin_lane_at(lay, PIN_LANE_IN)


def joint_margin(cs, lay):
    lay["margins"]["joint_margin_deg"] = cs["margins"]["joint_margin_deg"]


# Joint ranges of arm/arm_catalog.h (degrees), for the wait poses.
JOINT_LO = {"kr210_r2700_2": [-185, -140, -120, -350, -125, -350],
            "kr10_r1100_2": [-170, -190, -120, -185, -120, -350],
            "kr20_r1810_2": [-185, -185, -138, -350, -130, -350],
            "ur10e": [-360] * 6}
JOINT_HI = {"kr210_r2700_2": [185, -5, 168, 350, 125, 350],
            "kr10_r1100_2": [170, 45, 156, 185, 120, 350],
            "kr20_r1810_2": [185, 65, 175, 350, 130, 350],
            "ur10e": [360] * 6}


def joint_margin_more(cs, lay):
    """A wider joint margin: the margin written, and each wait pose's joints
    brought 1 deg inside it (the IK clamps working poses at the margin
    itself; the wait poses are the layout's own)."""
    joint_margin(cs, lay)
    m = cs["margins"]["joint_margin_deg"] + 1.0
    for a in lay["arms"]:
        lo, hi = JOINT_LO[a["model"]], JOINT_HI[a["model"]]
        before = list(a["wait_joints_deg"])
        a["wait_joints_deg"] = [min(max(q, lo[i] + m), hi[i] - m) for i, q in enumerate(before)]
        if a["model"] == "kr10_r1100_2":
            # The bolt arm's elbow opened by d lifts link 5 toward the C-arms
            # the rover sweeps past (10 mm at 10 deg): the shoulder goes back by d.
            a["wait_joints_deg"][1] += a["wait_joints_deg"][2] - before[2]
    # The pin arms' 150 mm lift off the magazine nests folds joint 3 to the
    # margin at 10 deg: the pin lane and its nests stand 0.2 m nearer the axis
    # (the feeder and its port stay).
    pin_lane_at(lay, PIN_LANE_IN)


PIN_LANE_IN = -0.5  # v2's pin lane at x -0.7, 0.2 m nearer the tube's axis


def pin_lane_at(lay, x):
    """The pin lane's boxes and its nests' pick points at x (the lane's
    centre line on the lane floor); the feeder beyond the end stays."""
    for it in lay["items"]:
        if "lane_floor" in it and it["name"] == "pin_lane":
            for b in it["boxes"]:
                b["pos"][0] = x
    for s in lay["stocks"]:
        if s["part"] == "pin magazine" and "lane_floor" in s:
            s["pick_pos"][0] = x


def drop_order(cs, lay):
    lay.pop("order", None)


def drop_one_posture(cs, lay):
    for a in lay["arms"]:
        a.pop("one_posture_per_module", None)


def drop_options(cs, lay):
    """Every other opt-in field the set does not list (none of them changes a row)."""
    allowed = set(cs["options"])
    for o in conform_rover.OPTIONS:
        if o in allowed or o in ("order", "one_posture_per_module", "lane_floor"):
            continue
        lay.pop(o, None)
        for a in lay["arms"]:
            a.pop(o, None)
            if "track" in a:
                a["track"].pop(o, None)
            for t in a.get("tools", []):
                t.pop(o, None)


# ---------------------------------------------------------------- the lane

# Every module_set stop 20 mm toward -Y when the lane widens (run 150). At
# 4.0 m the module arm stands 0.1 m farther out and, with the rover 100 mm
# across and 100 mm along toward -Y, the held module's frame (short side b)
# came 13.8 mm from the arm's own link 2 at every module's approach pose (run
# 137 read it as module 8's alone); with the rover 100 mm toward +Y it was
# 20.7 mm. The stops 20 mm toward -Y even the two: 17.3 / 17.8 mm. At a
# 20 or 25 mm clearance that is not enough: the module is lowered the last
# 0.10 m (MODULE_SET_APPROACH_M, v2 0.15) straight onto its rails, and rail
# 9's stop is 2.18 m (at 2.15 m rail 9's approach was not reached with the
# rover 100 mm toward +Y; at 2.2 m link 2 came 24.3 mm from a portal leg with
# it 100 mm toward -Y; at 2.25 m -10.2 mm).
MODULE_SET_SHIFT = -0.02
MODULE_SET_APPROACH_M = 0.10
RAIL_9_STOP = 2.18
# At 4.2 m (run 150) the module arm, 0.2 m farther out, did not reach the
# rail sets with the rover 100 mm away from it (137; 76 rows). With the tube
# at WIDE_LANE_TUBE_Z (1.85 in v2) and the module arm kept at its height,
# the reach comes back; then the rail_set legs are 0.10 m (approach 0.2,
# retreat 0.15 in v2: each not reached at its far end) and the module_set
# legs 0.08 m (0.10 m: 0.14 mm short at 95 mm), the module_set stops as in v2.
# The other arms and the pin lane go down with the tube.
# The module pallet beyond platform b's end stands PALLET_IN_M nearer it when
# the lane widens (run 150; its port zone stays): with lane 4.0 m, a 10 deg
# joint margin and platform b misaligned 50 mm away from it, modules 34 and
# 35 (the pallet's far end) were taken at the joint margin (gap rows; +0.02
# and +0.045 m not enough).
PALLET_IN_M = 0.07
WIDE_LANE_M = 4.2
WIDE_LANE_TUBE_Z = 1.6
WIDE_LANE_LEGS_M = {"rail_set": 0.10, "module_set": 0.08}

def lane_wider(cs, lay):
    """Platforms set down at the set's lane, each moved out by d, half the
    change. Each arm on a platform moves out with it, its beam, the pallet and
    the rail rack it serves and their ports with it (in transit its base must
    stay on the deck); the arm's base and beam stand 0.02 m higher and its
    last rail_set stop is at RAIL_9_STOP instead of 2.0 (137: at 4.2 m the arm
    0.2 m farther out set a module on link 2 and fell 0.9 mm short of rail
    9's approach; 0.02 m keeps the stowed arm under 2.896 m). Lane-floor
    things stay; their transit shift grows so that they stow where they did
    on their platform. Every module_set stop moves MODULE_SET_SHIFT along Y
    and the module_set approach is MODULE_SET_APPROACH_M long (run 150).
    Shown at 4.0 m only: needed() names it "lane_wider 4.0" or "lane_wider 4.2"."""
    d = (cs["base"]["lane_m"] - lay["rover_lane"]["width_m"]) / 2.0
    wide = cs["base"]["lane_m"] > WIDE_LANE_M - EPS
    if wide:
        z = cs["tube"]["axis_z_m"]
        if z is not None and not z[0] - EPS <= WIDE_LANE_TUBE_Z <= z[1] + EPS:
            raise ValueError("lane_wider: at %.1f m the tube's axis must be at %.2f m, the set "
                             "asks %s to %s m" % (cs["base"]["lane_m"], WIDE_LANE_TUBE_Z, z[0], z[1]))
    restate_lane_figures(cs, lay)
    if abs(d) < EPS:
        return

    def side(x):
        return d if x > 0 else -d

    for a in lay["arms"]:
        if "lane_floor" in a:
            sh = a["lane_floor"]["transit_shift_m"]
            sh[0] += side(sh[0])
            continue
        dx = side(a["base_pos"][0])
        a["base_pos"][0] += dx
        a["base_pos"][2] += 0.02
        beam = a["track"]["beam"]
        beam["pos"][0] += dx
        beam["size"][2] += 0.02
        beam["pos"][2] += 0.01
        rail_set = a.get("stops", {}).get("rail_set")
        if rail_set and abs(rail_set[-1] - 2.0) < EPS:
            rail_set[-1] = RAIL_9_STOP
        module_set = a.get("stops", {}).get("module_set")
        if module_set and not wide:
            a["stops"]["module_set"] = [round(y + MODULE_SET_SHIFT, 6) for y in module_set]
        for p in lay["pallets"]:
            if p["pos"][0] * dx > 0:
                p["pos"][0] += dx
        for s in lay["stocks"]:
            if "lane_floor" not in s and s["pick_pos"][0] * dx > 0:
                s["pick_pos"][0] += dx
                for b in s.get("boxes", []):
                    b["pos"][0] += dx
        for p in lay["ports"]:
            if p["crosses"] in ("modules", "rails") and p["frame_pos"][0] * dx > 0:
                p["frame_pos"][0] += dx
                p["zone"]["pos"][0] += dx
    for t in lay["stocks"] + lay["items"]:
        if "lane_floor" in t:
            sh = t["lane_floor"]["transit_shift_m"]
            sh[0] += side(sh[0])
    for r in lay["approaches"]:
        if r["kind"] == "module_set":
            r["approach_m"] = min(r["approach_m"], MODULE_SET_APPROACH_M)
    half = 6.058 / 2.0
    for p in lay["pallets"]:
        if p["pos"][0] > 0 and abs(p["pos"][1]) > half:
            p["pos"][1] -= PALLET_IN_M if p["pos"][1] > 0 else -PALLET_IN_M
    if wide:
        lower_tube(lay, WIDE_LANE_TUBE_Z - lay["tube"]["axis_z"], keep=("module_arm",))
        for r in lay["approaches"]:
            if r["kind"] in WIDE_LANE_LEGS_M:
                r["approach_m"] = min(r["approach_m"], WIDE_LANE_LEGS_M[r["kind"]])
                r["retreat_m"] = min(r["retreat_m"], WIDE_LANE_LEGS_M[r["kind"]])


# ---------------------------------------------------------------- the tube's height

def tube_height(cs, lay):
    """The tube's axis brought down to the top of the set's range (v2: 1.85
    m; a set of 1.45 to 1.75 m gets 1.75), and every arm with it: each base
    stands dz lower on a beam dz shorter, so that every arm keeps its place
    to the tube (run 150). Stocks, pallets and ports stay where they are; the
    rover's cradles hold the tube lower within their stroke (0.85 to 2.20 m,
    run 140); a lane-floor pin lane goes down with the pin arms. Only
    lowering is built."""
    lo, hi = cs["tube"]["axis_z_m"]
    z = lay["tube"]["axis_z"]
    if lo - EPS <= z <= hi + EPS:
        return
    if z < lo:
        raise ValueError("tube_height: only lowering is built, the set asks %s to %s m" % (lo, hi))
    lower_tube(lay, hi - z)


def lower_tube(lay, dz, keep=()):
    """The tube's axis dz higher (dz < 0) and every arm not named in `keep`
    with it, each base on a beam dz shorter; a lane-floor pin lane, its nests
    and the magazines on them go down with the pin arms."""
    if dz > EPS:
        raise ValueError("lower_tube: only lowering is built")
    lay["tube"]["axis_z"] = round(lay["tube"]["axis_z"] + dz, 6)
    for a in lay["arms"]:
        if a["name"] in keep:
            continue
        a["base_pos"][2] = round(a["base_pos"][2] + dz, 6)
        beam = a["track"]["beam"]
        beam["size"][2] = round(beam["size"][2] + dz, 6)
        beam["pos"][2] = round(beam["pos"][2] + dz / 2.0, 6)
    for it in lay["items"]:
        if it["name"] == "pin_lane" and "lane_floor" in it:
            for b in it["boxes"]:
                if b["name"].startswith("nest"):
                    b["pos"][2] = round(b["pos"][2] + dz, 6)
                else:
                    if b["size"][2] + dz < 0.05:
                        raise ValueError("lower_tube: the pin lane would be under 50 mm tall")
                    b["size"][2] = round(b["size"][2] + dz, 6)
                    b["pos"][2] = round(b["pos"][2] + dz / 2.0, 6)
    for t in lay["stocks"]:
        if t["part"] == "pin magazine" and "lane_floor" in t:
            t["pick_pos"][2] = round(t["pick_pos"][2] + dz, 6)


# ---------------------------------------------------------------- ports

PLATFORM_B_PLUS_X = 1.9 + 2.438  # platform b's +X side at v2's 3.8 m lane


def rails_port(cs, lay):
    """The rail rack beside platform b's +X side, at the middle of the module
    arm's track (y 0), standing on the ground as at +Y: its pick 2.34 m from
    the arm's base axis, its zone 0.05 m clear of the platform's side so that
    platform b's 25 mm of lane tolerance keeps it clear (gap rows), and the
    arm's rail_take stop at y 0. Only +X is built (README.md, "Moves")."""
    side = cs["ports"]["rails"]
    if side == "-Y":
        rails_minus_y(cs, lay)
        return
    if side != "+X":
        raise ValueError("rails_port: only +X and -Y are built, the set asks %s" % side)
    edge = PLATFORM_B_PLUS_X + (cs["base"]["lane_m"] - 3.8) / 2.0
    x, y = edge + 0.352, 0.0
    stock = [t for t in lay["stocks"] if t["name"] == "rails"][0]
    stock["pick_pos"] = [x, y, stock["pick_pos"][2]]
    stock["boxes"][0]["pos"][0:2] = [x, y]
    stock["how"] = ("Rails with their straps and bolts on, in a rack beside platform b's +X side "
                    "at the middle of the module arm's track, which presents one rail at a time "
                    "on two pegs, top up, long side along X, its strap hanging open (run 137).")
    port = [p for p in lay["ports"] if p["crosses"] == "rails"][0]
    port["frame_pos"] = [edge, y, port["frame_pos"][2]]
    port["frame_yaw_deg"] = YAW[side]
    port["zone"] = {"size": [0.8, 0.9, 2.4], "pos": [edge + 0.45, y, 1.2]}
    for a in lay["arms"]:
        if "rail_take" in a.get("stops", {}):
            a["stops"]["rail_take"] = [y]


def rails_minus_y(cs, lay):
    """The rail rack beyond platform b's -Y end, v2's +Y place mirrored in
    y = 0 (run 150), with the module pallet not at -Y (it stands there in
    v2): the rack, its port and zone, and the module arm's rail_take stop."""
    if cs["ports"]["modules"] == "-Y":
        raise ValueError("rails_port: -Y only with the module pallet elsewhere")
    stock = [t for t in lay["stocks"] if t["name"] == "rails"][0]
    stock["pick_pos"][1] = -abs(stock["pick_pos"][1])
    for b in stock.get("boxes", []):
        b["pos"][1] = -abs(b["pos"][1])
    stock["how"] = stock["how"].replace("+Y end", "-Y end")
    port = [p for p in lay["ports"] if p["crosses"] == "rails"][0]
    port["frame_pos"][1] = -abs(port["frame_pos"][1])
    port["frame_yaw_deg"] = YAW["-Y"]
    port["zone"]["pos"][1] = -abs(port["zone"]["pos"][1])
    for a in lay["arms"]:
        if "rail_take" in a.get("stops", {}):
            a["stops"]["rail_take"] = [-abs(y) for y in a["stops"]["rail_take"]]


PLATFORM_A_MINUS_X = -(1.9 + 2.438)  # platform a's -X side (it stays when the lane changes)
PIN_NEST_X, PIN_NEST_Y = -2.6, 2.3  # each pin arm's nest on platform a's deck
PIN_ARMS_TRANSIT_X = -1.2  # the pin arms' beams stow at x -2.30 (v2: -3.119)


def pins_port(cs, lay):
    """Pin magazines in over platform a's -X side: v2's lane-floor pin lane
    gives way to two conveyors that travel on platform a's deck, from a
    feeder beyond its -X side (in the port's zone) to a nest for each pin arm
    at x -2.6 (0.30 m beyond the portal's legs, which stood at a nest placed
    behind them at y -2.95), y -2.3 and 2.3, 0.80 m above the ground. The pin
    arms' beams stow 1.2 m (not 2.009 m) toward -X in transit, so that the
    beams stand 70 mm clear of the nests on the deck (a row the checker
    lacks; checked by hand) and the folded arms stay over the deck. Only -X is
    built (README.md, "Moves")."""
    side = cs["ports"]["pin_magazines"]
    if side == "-Y":
        pins_minus_y(cs, lay)
        return
    if side != "-X":
        raise ValueError("pins_port: only -X and -Y are built, the set asks %s" % side)
    # Everything on platform a moves out with it when the lane widens (run 150:
    # at 4.0 m with v2's places the stowed pin arms' links overhung its inner
    # side by 59 mm).
    d = (lay["rover_lane"]["width_m"] - 3.8) / 2.0
    edge, deck, nx, ny = PLATFORM_A_MINUS_X - d, 0.37, PIN_NEST_X - d, PIN_NEST_Y
    conv_lo, conv_hi = edge + 0.03, nx - 0.07
    boxes = []
    for k, y in ((0, -ny), (1, ny)):
        boxes.append({"name": "conveyor_%d" % k, "size": [conv_hi - conv_lo, 0.1, 0.4],
                      "pos": [(conv_lo + conv_hi) / 2.0, y, deck + 0.2]})
        boxes.append({"name": "nest_%d" % k, "size": [0.14, 0.1, 0.05],
                      "pos": [nx, y, deck + 0.425]})
    items = [i for i in lay["items"] if i["name"] not in ("pin_lane", "pin_feeder")]
    items.append({
        "name": "pin_lane",
        "does": "Two conveyors on platform a's deck carry pin magazines from the feeder beyond "
                "its -X side to the nest of each pin arm near its lane edge; they travel with "
                "the platform (run 137).",
        "travels_inside": True, "mass_kg": 60.0, "rack": "a", "boxes": boxes,
        "basis": "ours", "source": "Designed here as an envelope (run 137, pins_port)."})
    items.append({
        "name": "pin_feeder",
        "does": "Puts pin magazines on the two conveyors at platform a's -X side; a separate "
                "unit that stands at the port there.",
        "travels_inside": False, "mass_kg": 60.0,
        "boxes": [{"name": "feeder_%d" % k, "size": [0.5, 0.4, 1.13], "pos": [edge - 0.312, y, 0.565]}
                  for k, y in ((0, -ny), (1, ny))],
        "basis": "ours", "source": "Designed here as an envelope (run 137, pins_port)."})
    lay["items"] = items
    for t in lay["stocks"]:
        if t["part"] == "pin magazine":
            t.pop("lane_floor", None)
            t["pick_pos"] = [nx, -ny if t["pick_pos"][1] < 0 else ny, deck + 0.5]
    for a in lay["arms"]:
        if "pins_take" in a.get("stops", {}):
            a["stops"]["pins_take"] = [-ny if a["stops"]["pins_take"][0] < 0 else ny]
            a["lane_floor"]["transit_shift_m"][0] = PIN_ARMS_TRANSIT_X - d
    port = [p for p in lay["ports"] if p["crosses"] == "pin_magazines"][0]
    port["frame_pos"] = [edge, 0.0, 0.37]
    port["frame_yaw_deg"] = YAW[side]
    port["zone"] = {"size": [0.712, 2 * ny + 0.6, 2.4], "pos": [edge - 0.406, 0.0, 1.2]}
    port["unit"] = "A feeder beside platform a's -X side that puts magazines on two conveyors."
    port["presents"] = "A magazine on each conveyor's outer end at platform a's -X side."


PIN_DECK_OUTER = 0.13  # pins +Y on the deck: nest 0's conveyor this far outside nest 1's


def pins_plus_y_deck(cs, lay):
    """Pin magazines in at +Y over platform a's deck (run 156), so that the
    bays may leave at +Y too: v2's lane-floor pin lane, whose feeder stood in
    the bays' zone (refuted with bays +Y, run 137), gives way to two
    conveyors on platform a's deck from a feeder beyond its +Y end: nest 1
    where pins -X has it (x -2.6, y 2.3), nest 0 at y -2.3 on a conveyor
    PIN_DECK_OUTER farther out that runs past nest 1. The pin arms stow as
    with pins -X (their beams 70 mm from nest 1; the long conveyor 0.22 m
    beyond them: generate_test.py holds both)."""
    d = (lay["rover_lane"]["width_m"] - 3.8) / 2.0
    deck, nx, ny = 0.37, PIN_NEST_X - d, PIN_NEST_Y
    end = 6.058 / 2.0  # platform a's +Y end (platform b is the misaligned one)
    xs = {0: nx - PIN_DECK_OUTER, 1: nx}
    boxes = []
    for k, y in ((0, -ny), (1, ny)):
        lo, hi = y - 0.05, end - 0.03
        boxes.append({"name": "conveyor_%d" % k, "size": [0.1, round(hi - lo, 6), 0.4],
                      "pos": [xs[k], round((lo + hi) / 2.0, 6), deck + 0.2]})
        boxes.append({"name": "nest_%d" % k, "size": [0.1, 0.14, 0.05],
                      "pos": [xs[k], y, deck + 0.425]})
    fx = round((xs[0] + xs[1]) / 2.0, 6)
    items = [i for i in lay["items"] if i["name"] not in ("pin_lane", "pin_feeder")]
    items.append({
        "name": "pin_lane",
        "does": "Two conveyors on platform a's deck carry pin magazines from the feeder beyond "
                "its +Y end to the nest of each pin arm near its lane edge; they travel with "
                "the platform (run 156).",
        "travels_inside": True, "mass_kg": 80.0, "rack": "a", "boxes": boxes,
        "basis": "ours", "source": "Designed here as an envelope (run 156, pins_plus_y_deck)."})
    items.append({
        "name": "pin_feeder",
        "does": "Puts pin magazines on the two conveyors at platform a's +Y end; a separate "
                "unit that stands at the port there, beside the lane.",
        "travels_inside": False, "mass_kg": 60.0,
        "boxes": [{"name": "feeder", "size": [0.4, 0.5, 1.13], "pos": [fx, end + 0.312, 0.565]}],
        "basis": "ours", "source": "Designed here as an envelope (run 156, pins_plus_y_deck)."})
    lay["items"] = items
    for t in lay["stocks"]:
        if t["part"] == "pin magazine":
            t.pop("lane_floor", None)
            k = 0 if t["pick_pos"][1] < 0 else 1
            t["pick_pos"] = [xs[k], -ny if k == 0 else ny, deck + 0.5]
            t["how"] = ("Magazines of 36 pins and collars come along a conveyor on platform a's deck "
                        "from the feeder beyond its +Y end and stop in a nest; the pin arm's tool "
                        "takes one for each bay.")
    for a in lay["arms"]:
        if "pins_take" in a.get("stops", {}):
            a["stops"]["pins_take"] = [-ny if a["stops"]["pins_take"][0] < 0 else ny]
            a["lane_floor"]["transit_shift_m"][0] = PIN_ARMS_TRANSIT_X - d
    port = [p for p in lay["ports"] if p["crosses"] == "pin_magazines"][0]
    port["frame_pos"] = [fx, end, 0.37]
    port["frame_yaw_deg"] = YAW["+Y"]
    port["zone"] = {"size": [0.5, 0.712, 2.4], "pos": [fx, round(end + 0.406, 6), 1.2]}
    port["unit"] = "A feeder beyond platform a's +Y end that puts magazines on two conveyors."
    port["presents"] = "A magazine on each conveyor's end at platform a's +Y end."


def pins_minus_y(cs, lay):
    """The pin feeder at the lane's -Y end, v2's +Y place mirrored in y = 0
    (run 150): the feeder, the lane-floor pin lane's long box (the nests and
    the pin arms' takes stay at y -2.3 / +2.3) and the port. The bays must not
    leave at -Y: their 2.6 m zone would cover the feeder (zones are judged in
    plan, as bays +Y with pins +Y, refuted by run 137); a tube's 0.9 m zone
    passes beside it."""
    if cs["ports"]["bays_out"] == "-Y":
        raise ValueError("pins_port: -Y only with the bays leaving elsewhere")
    for it in lay["items"]:
        if it["name"] == "pin_feeder":
            for b in it["boxes"]:
                b["pos"][1] = -b["pos"][1]
            it["does"] = it.get("does", "").replace("+Y", "-Y")
        if it["name"] == "pin_lane" and "lane_floor" in it:
            for b in it["boxes"]:
                if not b["name"].startswith("nest"):
                    b["pos"][1] = -b["pos"][1]
    port = [p for p in lay["ports"] if p["crosses"] == "pin_magazines"][0]
    port["frame_pos"][1] = -port["frame_pos"][1]
    port["frame_yaw_deg"] = YAW["-Y"]
    port["zone"]["pos"][1] = -port["zone"]["pos"][1]
    port["unit"] = port["unit"].replace("+Y", "-Y")
    port["presents"] = port["presents"].replace("+Y", "-Y")


TUBE_LENGTH_M = 10.616  # bay/sources.md; v2's stage 3 and bay_out give 10.615


def tubes_port(cs, lay):
    """Tubes in at -Y (run 150): the rover takes the bare tube at a feeder
    beyond the -Y end, where the tube's neck end lies 0.25 m beyond the
    platforms' -Y end, and drives it +Y along the lane to the first stage's
    place (v2's feeder at +Y mirrored, the path 11.4 m instead of 5.75). The
    tubes' port zone is v2's mirrored; with the bays leaving at -Y too the
    two ports share the bays' zone, as bays_port does at +Y."""
    side = cs["ports"]["tubes_in"]
    if side != "-Y":
        raise ValueError("tubes_port: only -Y is built, the set asks %s" % side)
    half = 6.058 / 2.0 + cs["base"]["misalign_m"]
    offsets = [st["tube_offset_m"] for st in lay["staging"]["stages"]]
    neck = lay["tube"]["plain_end_y"] + offsets[0] + TUBE_LENGTH_M
    d = -(half + 0.25) - neck
    lay["rover"]["tube_in_path"] = [[0.0, round(d, 3), 0.0], [0.0, 0.0, 0.0]]
    lay["rover"]["feeder"] = ("a tube stand beyond the -Y end of the lane, where the tube's neck "
                              "end lies 0.25 m beyond the platforms' -Y end (run 150)")
    bays = [q for q in lay["ports"] if q["crosses"] == "bays"][0]
    for q in lay["ports"]:
        if q["crosses"] != "tubes":
            continue
        q["frame_pos"] = [0.0, -3.029, 0.37]
        q["frame_yaw_deg"] = YAW[side]
        q["unit"] = q["unit"].replace("+Y", "-Y")
        q["presents"] = q["presents"].replace("+Y end", "-Y end")
        q["zone"]["pos"][1] = -abs(q["zone"]["pos"][1])
        if cs["ports"]["bays_out"] == "-Y":
            q["zone"] = dict(bays["zone"])
            q["shares_zone_with"] = "bays_out"
            bays["shares_zone_with"] = "tubes_in"


def bays_port(cs, lay):
    """Bays out at +Y, the end the tubes come in at: after the last stage the
    rover drives back along the lane and leaves the bay 0.25 m beyond the
    platforms' +Y end (bay_out_path 11.55 m from the last stage's place). The
    tubes' and bays' ports share one zone, as the checker allows one unit for
    both ("shared: one unit serves both"), 2.6 m wide. Zones are judged in
    plan, so nothing else may stand at that end in the lane: the pin feeder
    must not be at +Y (refuted there: the bay's zone covers it and the
    portal's legs sweep the lane floor to the ground at x +/-1.75 m)."""
    side = cs["ports"]["bays_out"]
    lane_pins = any(i["name"] == "pin_lane" and "lane_floor" in i for i in lay["items"])
    if side != "+Y" or cs["ports"]["tubes_in"] not in ("+Y", "-Y") \
            or (cs["ports"]["pin_magazines"] == "+Y" and lane_pins):
        raise ValueError("bays_port: only bays +Y with tubes +Y or -Y and pins not at +Y on "
                         "the lane floor is built")
    shared = cs["ports"]["tubes_in"] == "+Y"
    half = 6.058 / 2.0 + cs["base"]["misalign_m"]
    offsets = [st["tube_offset_m"] for st in lay["staging"]["stages"]]
    d = half + 0.25 - (lay["tube"]["plain_end_y"] + offsets[-1])
    lay["rover"]["bay_out_path"] = [[0.0, 0.0, 0.0], [0.0, round(d, 3), 0.0]]
    lay["rover"]["drop_off"] = ("beyond the +Y end of the lane, where the bay's plain end lies "
                                "0.25 m beyond the platforms' +Y end (run 137)")
    zone = {"size": [2.6, 12.0, 2.6], "pos": [0.0, 9.1, 1.3]}
    for q in lay["ports"]:
        if q["crosses"] == "bays":
            q["frame_pos"] = [0.0, 3.029, 0.37]
            q["frame_yaw_deg"] = YAW[side]
            q["zone"] = dict(zone)
            q["shares_zone_with"] = "tubes_in" if shared else ""
        if q["crosses"] == "tubes" and shared:
            q["zone"] = dict(zone)
            q["shares_zone_with"] = "bays_out"


# The pallet at +Y stands 20 mm nearer platform b than v2's place mirrored
# (run 150): with lane 4.0 m, a 10 deg joint margin, platform b 50 mm in and
# 25 mm toward -Y (a gap row), module 35's take ran out of joint margin.
MODULES_PLUS_Y_IN = 0.02


def modules_port(cs, lay):
    """The module pallet beyond platform b's +Y end, v2's -Y place mirrored:
    the pallet turned to face the cell (the module_take retreat is in the
    world frame, so it turns too), the module arm's take stop at the +Y end
    of its track. The rail rack must not be at +Y (it stands there in v2)."""
    side = cs["ports"]["modules"]
    if side == "+X":
        modules_plus_x(cs, lay)
        return
    if side != "+Y":
        raise ValueError("modules_port: only +Y and +X are built")
    for t in lay["pallets"]:
        t["pos"][1] = abs(t["pos"][1]) - MODULES_PLUS_Y_IN
        t["yaw_deg"] = 0.0
    for a in lay["approaches"]:
        if a["kind"] == "module_take":
            a["retreat_dir"] = [a["retreat_dir"][0], -abs(a["retreat_dir"][1]), a["retreat_dir"][2]]
    for a in lay["arms"]:
        if "module_take" in a.get("stops", {}):
            a["stops"]["module_take"] = [abs(y) for y in a["stops"]["module_take"]]
    for q in lay["ports"]:
        if q["crosses"] == "modules":
            q["frame_pos"][1] = abs(q["frame_pos"][1])
            q["frame_yaw_deg"] = YAW[side]
            q["zone"]["pos"][1] = abs(q["zone"]["pos"][1])


# Modules +X (run 156): the pallet beside platform b's +X side, the stack
# along X, MODULES_X_GAP off the platform, its deck raised to
# MODULES_X_DECK (v2 0.752 m), the module arm MODULES_X_ARM_OUT farther out.
# At v2's places modules 28 to 35 (the far end of the stack) were not
# reached, 14 to 169 mm short; 0.1 m nearer with the arm 0.1 m out, 34 and
# 35 were 2 and 20 mm short; with the deck at 1.0 m every one is reached.
# The zone starts MODULES_X_GAP beyond the platform: at 10 mm the stowed
# things on platform b came 0 mm from it with the lane at 3.825 m (gap rows).
MODULES_X_GAP = 0.04
MODULES_X_DECK = 1.0
MODULES_X_ARM_OUT = 0.10
MODULES_X_RAIL_SET_APPROACH_M = 0.15


def modules_plus_x(cs, lay):
    """The module pallet beside platform b's +X side at the middle of the
    module arm's track, its modules' glass toward -X (yaw -90: the nearest
    first), taken at track 0 and drawn out toward -X and up; the module arm
    0.1 m farther out, with run 150's module_set stops (20 mm toward -Y),
    module_set approach (0.10 m) and rail 9 stop (2.18 m) of the 4.0 m lane.
    Built at the 3.8 m lane only (at 4.0 m the arm would stand 0.2 m out),
    with the rail rack not at +X (its place)."""
    if abs(cs["base"]["lane_m"] - 3.8) > EPS:
        raise ValueError("modules_port: +X here only at the 3.8 m lane (wider: sides.py)")
    edge = lay["rover_lane"]["width_m"] / 2.0 + 2.438
    for p in lay["pallets"]:
        half = p["modules"] * p["pitch"] / 2.0 + 0.05
        p["pos"] = [round(edge + MODULES_X_GAP + half, 6), 0.0, 0.0]
        p["yaw_deg"] = -90.0
        p["base_height"] = MODULES_X_DECK
        p["how"] = ("As the maker packs them: 36 modules standing on their long edge side by side, "
                    "the glass of each toward the cell, the pallet on a dock beside platform b's "
                    "+X side, the stack along X, its deck lifted to 1.0 m (run 156).")
    for a in lay["approaches"]:
        if a["kind"] == "module_take":
            a["retreat_dir"] = [-0.7071067811865476, 0.0, 0.7071067811865476]
        if a["kind"] == "module_set":
            a["approach_m"] = min(a["approach_m"], MODULE_SET_APPROACH_M)
        if a["kind"] == "rail_set":  # 0.2 m: 0.75 mm short with the rover 100 mm away
            a["approach_m"] = min(a["approach_m"], MODULES_X_RAIL_SET_APPROACH_M)
    for a in lay["arms"]:
        if "module_take" in a.get("stops", {}):
            a["stops"]["module_take"] = [0.0]
            a["base_pos"][0] = round(a["base_pos"][0] + MODULES_X_ARM_OUT, 6)
            a["track"]["beam"]["pos"][0] = round(a["track"]["beam"]["pos"][0] + MODULES_X_ARM_OUT, 6)
            a["stops"]["module_set"] = [round(y + MODULE_SET_SHIFT, 6) for y in a["stops"]["module_set"]]
            if abs(a["stops"]["rail_set"][-1] - 2.0) < EPS:
                a["stops"]["rail_set"][-1] = RAIL_9_STOP
    for q in lay["ports"]:
        if q["crosses"] == "modules":
            q["frame_pos"] = [round(edge, 6), 0.0, 0.37]
            q["frame_yaw_deg"] = YAW["+X"]
            q["zone"] = {"size": [2.061, 2.6, 2.4],
                         "pos": [round(edge + MODULES_X_GAP + 1.0305, 6), 0.0, 1.2]}
            q["unit"] = ("A pallet dock beside platform b's +X side: one maker's pallet of 36 modules "
                         "standing on their long edge, the stack along X, exchanged when empty.")
            q["presents"] = ("Modules upright on their long edge, glass toward the cell, the nearest "
                             "one first; the pallet's deck 1.0 m above the ground.")


def no_kr10(cs, lay):
    """The KR 10 bolt arm made a UR10e, where the set allows one: same base,
    beam, tool, poses; else a KR 20 (no_kr10_kr20)."""
    if "ur10e" not in cs["arms"]["models"]:
        no_kr10_kr20(cs, lay)
        return
    for a in lay["arms"]:
        if a["model"] == "kr10_r1100_2":
            a["model"] = "ur10e"


KR20_BOLT_ARM_Z = 0.35  # v2's KR 10 base at 0.85


def no_kr10_kr20(cs, lay):
    """The KR 10 bolt arm made a KR 20 (run 150), its base 0.50 m lower on a
    beam 0.30 m tall, same place, track, tool and poses. At v2's height its
    link 3 met the rover's C-arms in every sweep (-294 mm, 137); 0.5 m lower
    the folded arm passes under them. In transit it stands where v2's bolt
    arm stood, on platform b's deck beyond the module arm's beam, folded in
    its own y-z plane (stowed things are not checked against each other:
    generate_test.py holds its distance to the module arm's beam)."""
    if "kr20_r1810_2" not in cs["arms"]["models"]:
        raise ValueError("no_kr10: the set allows neither a UR10e nor a KR 20")
    for a in lay["arms"]:
        if a["model"] == "kr10_r1100_2":
            a["model"] = "kr20_r1810_2"
            a["base_pos"][2] = KR20_BOLT_ARM_Z
            beam = a["track"]["beam"]
            top = KR20_BOLT_ARM_Z + a["track"]["carriage"]["pos"][2] - a["track"]["carriage"]["size"][2] / 2.0
            beam["size"][2] = round(top, 6)
            beam["pos"][2] = round(top / 2.0, 6)
            a["does"] = a["does"].replace("on a raised beam", "on a low beam (a KR 20, run 150)")


# ---------------------------------------------------------------- which, in order

def needed(cs, lay):
    """The moves a set needs from the layout, in the order they apply."""
    c = conform_rover.conditions_of(lay)
    b, wb = cs["base"], c["base"]
    m, wm = cs["margins"], c["margins"]
    need = []
    if any(not _eq(b[k], wb[k]) for k in ("lane_m", "lane_lo_m", "lane_hi_m")):
        need.append("lane_wider %.1f" % b["lane_m"])
    if b["misalign_m"] > wb["misalign_m"] + EPS:
        need.append("misalign_more")
    elif b["misalign_m"] < wb["misalign_m"] - EPS:
        need.append("restate_misalign")
    if b["end_frames"] != wb["end_frames"]:
        need.append("restate_end_frames")
    if m["clearance_m"] > wm["clearance_m"] + EPS:
        need.append("clearance_more")
    elif m["clearance_m"] < wm["clearance_m"] - EPS:
        need.append("restate_clearance")
    if m["joint_margin_deg"] > wm["joint_margin_deg"] + EPS:
        need.append("joint_margin_more")
    models = cs["arms"]["models"]
    for model, key in (("kr20_r1810_2", "no_kr20"), ("kr10_r1100_2", "no_kr10"),
                       ("ur10e", "no_ur10e")):
        if model in c["models"] and model not in models:
            if key == "no_kr10" and "ur10e" not in models:
                key = "no_kr10 kr20"
            need.append(key)
    if cs["arms"]["max_arms"] < c["max_arms"]:
        need.append("fewer_arms")
    z = cs["tube"]["axis_z_m"]
    if z is not None and not z[0] - EPS <= lay["tube"]["axis_z"] <= z[1] + EPS:
        need.append("tube_height")
    p, wp = cs["ports"], c["ports"]
    for field, key in (("tubes_in", "tubes_port"), ("bays_out", "bays_port"),
                       ("modules", "modules_port"), ("rails", "rails_port"),
                       ("pin_magazines", "pins_port")):
        if p[field] != wp[field]:
            need.append("%s %s" % (key, p[field]))
    # Pins at +Y with the bays at +Y: the magazines over platform a's deck
    # (run 156), before the bays' move, which needs the lane's end clear.
    if p["bays_out"] == "+Y" and p["pin_magazines"] == "+Y" and "bays_port +Y" in need:
        need.insert(need.index("bays_port +Y"), "pins_port +Y deck")
    # Run 164's side moves: the same sides with another port beside them.
    renames = {}
    if p["modules"] == "+X" and b["lane_m"] > 3.8 + EPS:
        renames["modules_port +X"] = "modules_port +X 4.0"
    if p["rails"] == "+X" and p["modules"] == "+X":
        renames["rails_port +X"] = "rails_port +X beside modules"
    if p["rails"] == "-Y" and p["modules"] == "-Y":
        renames["rails_port -Y"] = "rails_port -Y deck"
    if p["pin_magazines"] == "-Y" and p["bays_out"] == "-Y":
        renames["pins_port -Y"] = "pins_port -Y deck"
    need = [renames.get(k, k) for k in need]
    if p["rails"] == "+Y" and p["modules"] == "+Y" and "modules_port +Y" in need:
        need.insert(need.index("modules_port +Y") + 1, "rails_port +Y deck")
    # Run 156's arm moves last: they change the arms the port moves place.
    for key in ("no_kr20", "fewer_arms"):
        if key in need:
            need.remove(key)
            need.append(key)
    if "order" in c["options"] and "order" not in cs["options"]:
        need.append("drop_order")
    if "one_posture_per_module" in c["options"] and "one_posture_per_module" not in cs["options"]:
        need.append("drop_one_posture")
    if any(o not in cs["options"] for o in c["options"]
           if o not in ("order", "one_posture_per_module")):
        need.append("drop_options")
    return need


def _not_built(name):
    """A move with no construction: a no-op, so a probe can patch it by hand;
    generate.py never applies it (it is not in SHOWN)."""
    def f(cs, lay):
        return None
    f.__name__ = name
    return f


MOVES = {
    "lane_wider": lane_wider,
    "lane_wider 4.0": lane_wider,
    "lane_wider 4.2": lane_wider,
    "misalign_more": misalign_more,
    "restate_misalign": misalign,
    "restate_end_frames": end_frames,
    "clearance_more": clearance_more,
    "restate_clearance": clearance,
    "joint_margin_more": joint_margin_more,
    "no_kr20": arms.no_kr20,
    "no_kr10": no_kr10,
    "no_kr10 kr20": no_kr10_kr20,
    "no_ur10e": _not_built("no_ur10e"),
    "fewer_arms": arms.fewer_arms,
    "tube_height": tube_height,
    "rails_port +X": rails_port,
    "rails_port -Y": rails_port,
    "pins_port -Y": pins_port,
    "tubes_port -Y": tubes_port,
    "pins_port -X": pins_port,
    "bays_port +Y": bays_port,
    "modules_port +Y": modules_port,
    "modules_port +X": modules_port,
    "pins_port +Y deck": pins_plus_y_deck,
    "drop_order": drop_order,
    "drop_one_posture": drop_one_posture,
    "drop_options": drop_options,
}
for _key in ("tubes_port", "bays_port", "modules_port", "rails_port", "pins_port"):
    for _side in SIDES:
        MOVES.setdefault("%s %s" % (_key, _side), _not_built("%s %s" % (_key, _side)))
