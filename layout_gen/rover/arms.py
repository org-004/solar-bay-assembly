"""arms.py: the rover generator's moves that change v2's arms (run 156).

- fewer_arms: three arms from v2's four, pin_arm_b's holes and magazine
  given to pin_arm_a on one beam the length of both (shown at 984/984,
  618.6 s; the bay time binds every set capped at 480 or 450 s).
- no_kr20: the two KR 20 pin arms made UR10e's where the set allows one,
  0.42 m nearer the tube's axis and 0.30 m higher, the pin lane 0.36 m
  inside them (shown at 1,001/1,001). KR 10 pin arms are refuted by the load
  row (pin tool and magazine 8.5 kg, rated 5 kg); KR 210 pin arms were not
  found (README.md, "Moves").
- mirror_x and bolts_by_pin_arms: the whole cell mirrored in x = 0, so that
  a port on -X/+X of a shown move faces +X/-X; the strap bolts' heads still
  face +X (the bay's), and no bolt arm on -X reaches them, so the two pin
  arms (now on +X) drive the bolts of the rails in their halves, with a tool
  change: three arms (shown at 981 rows passing on a screen, every row by a
  full check in README.md).

Each is applied by generate.build after the moves of moves.py; the
combination is full-checked as every other.
"""

import copy

EPS = 1e-9

# ------------------------------------------------------------ fewer arms

def fewer_arms(cs, lay):
    """v2's four arms to three: pin_arm_b removed, its holes, its magazine
    (pins_take point 1 and its stop) and its track given to pin_arm_a, whose
    beam runs from its low end to pin_arm_b's high end. Only four to three
    with two pin arms is built."""
    n = cs["arms"]["max_arms"]
    if len(lay["arms"]) <= n:
        return
    arms = {a["name"]: a for a in lay["arms"]}
    if n != len(lay["arms"]) - 1 or "pin_arm_a" not in arms or "pin_arm_b" not in arms:
        raise ValueError("fewer_arms: only one pin arm for two (four arms to three) is built")
    a, b = arms["pin_arm_a"], arms["pin_arm_b"]
    lay["arms"] = [x for x in lay["arms"] if x["name"] != "pin_arm_b"]
    a["track"]["hi"] = b["track"]["hi"]
    lo, hi = a["track"]["lo"], a["track"]["hi"]
    half = a["track"]["carriage"]["size"][1] / 2.0
    beam = a["track"]["beam"]
    beam["size"][1] = round(hi - lo + 2 * half, 6)
    beam["pos"][1] = round((hi + lo) / 2.0, 6)
    a["stops"]["pins_take"] = a["stops"].get("pins_take", []) + b["stops"].get("pins_take", [])
    for w in lay["work"]:
        if w["arm"] == "pin_arm_a" and w["kind"] in ("locate", "pin", "swage", "pins_take"):
            w["points"] = "all"
    lay["work"] = [w for w in lay["work"] if w["arm"] != "pin_arm_b"]
    if "order" in lay:
        lay["order"]["note"] = lay["order"]["note"] + " (Run 156: one pin arm does every hole.)"


# ------------------------------------------------------------ no KR 20

UR10E_PINS_IN_M = 0.42   # pin arms' bases nearer the tube's axis
UR10E_PINS_UP_M = 0.30   # and higher, on beams as much taller
UR10E_NEST_IN_M = 0.36   # the pin lane this far inside the pin arms' bases
UR10E_B_STOW_TRACK = 2.3  # v2's 2.6: the folded UR10e overhung platform a's end by 0.24 m


def no_kr20(cs, lay):
    """The KR 20 pin arms made UR10e's (12.5 kg payload, reach 1.30 m) where
    the set allows one. Where v2's KR 20s stand they fall 0.19 to 0.25 m
    short of the far holes (1 and 3 of each module); 0.42 m nearer the axis
    and 0.30 m higher they reach every hole with the rover 100 mm away in
    either direction (at 0.35 / 0.25 m, 0.0 mm at locate 2/1 with the rover
    100 mm across and along). The lane-floor pin lane and its nests stand
    0.36 m inside the bases and 0.30 m higher (0.16 m inside: 9 mm short of
    the nest). Pin magazines on platform a's deck (pins -X) are out of a
    UR10e's reach: not built."""
    pins = [a for a in lay["arms"] if a["name"].startswith("pin_arm") and a["model"] == "kr20_r1810_2"]
    if not pins:
        return
    if "ur10e" not in cs["arms"]["models"]:
        raise ValueError("no_kr20: only UR10e pin arms are built (KR 10 refuted by its load, "
                         "KR 210 not found), the set allows no UR10e")
    deck = cs["ports"]["pin_magazines"] == "-X" and not any(
        i["name"] == "pin_lane" and "lane_floor" in i for i in lay["items"])
    if cs["ports"]["pin_magazines"] == "-X" and not deck:
        raise ValueError("no_kr20: UR10e pin arms with pins -X need the deck nests of pins_port -X")
    if deck:
        ur10e_deck_nests(cs, lay, pins)
        return
    x = None
    for a in pins:
        a["model"] = "ur10e"
        a["base_pos"][0] = round(a["base_pos"][0] + UR10E_PINS_IN_M, 6)
        a["base_pos"][2] = round(a["base_pos"][2] + UR10E_PINS_UP_M, 6)
        beam = a["track"]["beam"]
        beam["pos"][0] = round(beam["pos"][0] + UR10E_PINS_IN_M, 6)
        beam["size"][2] = round(beam["size"][2] + UR10E_PINS_UP_M, 6)
        beam["pos"][2] = round(beam["size"][2] / 2.0, 6)
        if a["name"] == "pin_arm_b":
            a["stow_track"] = min(a["stow_track"], UR10E_B_STOW_TRACK)
        a["does"] = a["does"] + " A UR10e (run 156)." if "does" in a else "A UR10e (run 156)."
        x = a["base_pos"][0]
    lane_x = round(x + UR10E_NEST_IN_M, 6)
    for it in lay["items"]:
        if it["name"] == "pin_lane" and "lane_floor" in it:
            for b in it["boxes"]:
                b["pos"][0] = lane_x
                if b["name"] == "lane":
                    b["size"][2] = round(b["size"][2] + UR10E_PINS_UP_M, 6)
                    b["pos"][2] = round(b["pos"][2] + UR10E_PINS_UP_M / 2.0, 6)
                else:
                    b["pos"][2] = round(b["pos"][2] + UR10E_PINS_UP_M, 6)
    for s in lay["stocks"]:
        if s["part"] == "pin magazine" and "lane_floor" in s:
            s["pick_pos"][0] = lane_x
            s["pick_pos"][2] = round(s["pick_pos"][2] + UR10E_PINS_UP_M, 6)


# UR10e pin arms with the magazines on platform a's deck (pins -X, run 164):
# the arms UR10E_DECK_IN_M nearer the axis (not 0.42: 0.35 still reaches every
# hole with the rover 100 mm across and along) and UR10E_PINS_UP_M higher;
# the nests at platform a's inner edge, UR10E_NEST_OFF_M beyond it (x -1.97 at
# the 3.8 m lane, 1.21 m from the arms' axes: reached at every corner; at
# pins -X's x -2.6 they are 1.84 m off, beyond a UR10e's 1.30 m). The
# portal's legs pass outside x +/-1.75 (+0.10 m rover error): the nests'
# inner face stands 50 mm beyond that. The conveyors run along X at the
# platform's ends (UR10E_CONVEYOR_Y), clear of the stowed beams, and along Y
# at the inner edge to each nest; the beams stow UR10E_BEAMS_IN_M beyond the
# nests' column (x -2.31 at 3.8 m, as pins -X's).
UR10E_DECK_IN_M = 0.35
UR10E_NEST_OFF_M = 0.07
UR10E_CONVEYOR_Y = 2.96
UR10E_BEAMS_IN_M = 0.34


def ur10e_deck_nests(cs, lay, pins):
    d = (lay["rover_lane"]["width_m"] - 3.8) / 2.0
    edge_in = -(1.9 + d)  # platform a's inner (lane) side
    edge_out = edge_in - 2.438
    nx = round(edge_in - UR10E_NEST_OFF_M, 6)
    deck = 0.37
    for a in pins:
        a["model"] = "ur10e"
        a["base_pos"][0] = round(a["base_pos"][0] + UR10E_DECK_IN_M, 6)
        a["base_pos"][2] = round(a["base_pos"][2] + UR10E_PINS_UP_M, 6)
        beam = a["track"]["beam"]
        beam["pos"][0] = round(beam["pos"][0] + UR10E_DECK_IN_M, 6)
        beam["size"][2] = round(beam["size"][2] + UR10E_PINS_UP_M, 6)
        beam["pos"][2] = round(beam["size"][2] / 2.0, 6)
        if a["name"] == "pin_arm_b":
            a["stow_track"] = min(a["stow_track"], UR10E_B_STOW_TRACK)
        a["lane_floor"]["transit_shift_m"][0] = round(nx - UR10E_BEAMS_IN_M - a["base_pos"][0], 6)
        a["does"] = a["does"] + " A UR10e (run 164)." if "does" in a else "A UR10e (run 164)."
    lane = [i for i in lay["items"] if i["name"] == "pin_lane"][0]
    boxes = []
    for k, sgn in ((0, -1.0), (1, 1.0)):
        ny = [s["pick_pos"][1] for s in lay["stocks"] if s["part"] == "pin magazine"
              and (s["pick_pos"][1] > 0) == (sgn > 0)][0]
        cy = sgn * UR10E_CONVEYOR_Y
        lo, hi = edge_out + 0.03, nx + 0.05
        boxes.append({"name": "conveyor_%d" % k, "size": [round(hi - lo, 6), 0.08, 0.4],
                      "pos": [round((lo + hi) / 2.0, 6), cy, deck + 0.2]})
        ylo, yhi = sorted((ny - sgn * 0.05, cy - sgn * 0.04))
        boxes.append({"name": "conveyor_%d_in" % k, "size": [0.1, round(yhi - ylo, 6), 0.4],
                      "pos": [nx, round((ylo + yhi) / 2.0, 6), deck + 0.2]})
        boxes.append({"name": "nest_%d" % k, "size": [0.14, 0.1, 0.05], "pos": [nx, ny, deck + 0.425]})
    lane["boxes"] = boxes
    lane["does"] = ("Two conveyors on platform a's deck carry pin magazines from the feeder beyond "
                    "its -X side along its ends, then along its lane edge to the nest of each UR10e "
                    "pin arm; they travel with the platform (run 164).")
    for f in [i for i in lay["items"] if i["name"] == "pin_feeder"]:
        for b in f["boxes"]:
            b["pos"][1] = (-1.0 if b["pos"][1] < 0 else 1.0) * UR10E_CONVEYOR_Y
    for s in lay["stocks"]:
        if s["part"] == "pin magazine":
            s["pick_pos"][0] = nx
    for q in lay["ports"]:
        if q["crosses"] == "pin_magazines":
            q["zone"]["size"][1] = round(2 * (UR10E_CONVEYOR_Y + 0.25), 6)


# ------------------------------------------------------------ the cell mirrored in x = 0

def mirror_set(cs):
    """The set with its ports' -X and +X swapped: what mirror_x turns back."""
    m = copy.deepcopy(cs)
    swap = {"+X": "-X", "-X": "+X"}
    for k, v in m["ports"].items():
        m["ports"][k] = swap.get(v, v)
    return m


def _yaw_out(y):
    """A frame whose x points outward (an arm's, a port's), mirrored."""
    r = 180.0 - y
    while r > 180.0 + EPS:
        r -= 360.0
    while r <= -180.0 + EPS:
        r += 360.0
    return r


def _mx(v):
    v[0] = round(-v[0], 6) if v[0] else 0.0


def _joints(q, model):
    """A wait or stow pose mirrored through the arm's own vertical plane: the
    joints about axes in that plane change sign (1, 4, 6 of a KUKA; 1, 5, 6 of
    a UR10e, whose wrist 1 is parallel to its elbow)."""
    flip = (0, 4, 5) if model == "ur10e" else (0, 3, 5)
    return [(-v if v else 0.0) if i in flip else v for i, v in enumerate(q)]


def _rack(o):
    if "rack" in o:
        o["rack"] = {"a": "b", "b": "a"}[o["rack"]]
    if "lane_floor" in o:
        _mx(o["lane_floor"]["transit_shift_m"])


def mirror_x(lay):
    """Every place, box, direction in the world frame and side mirrored in
    x = 0; platform a and b swap. An arm's base yaw (+/-90 in v2) is kept and
    its wait and stow poses mirrored; a pallet (symmetric in its own x) gets
    -yaw; a port's frame, whose x points out of the cell, 180 - yaw. The
    rover, the tube and the bay are the checker's and stay: the C-arms still
    come from +X and the strap bolts' heads still face +X."""
    for a in lay["arms"]:
        _mx(a["base_pos"])
        a["base_rpy_deg"][2] = _yaw_out(a["base_rpy_deg"][2])
        if "track" in a:
            _mx(a["track"]["beam"]["pos"])
            _mx(a["track"]["carriage"]["pos"])
        for k in ("wait_joints_deg", "stow_joints_deg"):
            a[k] = _joints(a[k], a["model"])
        _rack(a)
    for p in lay["pallets"]:
        _mx(p["pos"])
        if "yaw_deg" in p:
            p["yaw_deg"] = _yaw_out(180.0 + p["yaw_deg"])  # -yaw
        _rack(p)
    for s in lay["stocks"]:
        _mx(s["pick_pos"])
        _mx(s["pick_axis"])
        for b in s.get("boxes", []):
            _mx(b["pos"])
        _rack(s)
    for it in lay["items"]:
        for b in it["boxes"]:
            _mx(b["pos"])
        _rack(it)
    for q in lay["ports"]:
        _mx(q["frame_pos"])
        q["frame_yaw_deg"] = _yaw_out(q["frame_yaw_deg"])
        _mx(q["zone"]["pos"])
    for ap in lay["approaches"]:
        for k in ("approach", "retreat"):
            if ap.get(k + "_frame") == "world":
                _mx(ap[k + "_dir"])


# The rails whose strap bolts pin_arm_a drives (the rest: pin_arm_b), by
# where v2's stages set them: stage 1 rails 0-3 at y -2.31, -1.17, -0.03,
# 1.12; stage 2 rails 4-6 at -1.17, -0.03, 1.12; stage 3 rails 7-9 at
# -0.03, 1.12, 2.18 (pin_arm_a's track ends at -0.05, pin_arm_b's starts at
# 0.47, each tried 0.6 m either way).
BOLTS_A = (0, 1, 2, 4, 5, 7)
BOLT_TOOL_CHANGE_S = 8.0  # as the retired cells' arms with two tools
# Where each pin arm's two tools wait, in its carriage's frame (x along the
# track, y away from the axis, z down): the tool change pose is the flange
# 0.32 m over them, at the wait track, checked with the bay as at each
# stage's end and the rover anywhere within 100 mm. Tools 0.3 to 0.45 m from
# the carriage: links 2 and 3 met the bay or the C-arms (to -125 mm); 0.8 m
# along: pin_arm_b's link 1 or 2 met the portal's +Y leg with the rover
# 100 mm across and along (-42.5 mm, a full check) and, with pin_arm_b's
# wait track at 1.7 to 2.5 m, C-arm 7 (to -69 mm). As built: pin_arm_a waits
# at -2.2 (not -2.6: its link 1 met the -Y leg), pin_arm_b at 2.6, 0.10 m
# nearer the axis (PIN_ARM_B_IN), its tools 1.2 m toward the middle.
TOOL_WAITS = {"pin_arm_a": [1.00, -0.20, -0.20], "pin_arm_b": [-1.20, 0.00, -0.15]}
WAIT_TRACK = {"pin_arm_a": -2.2}
PIN_ARM_B_IN = 0.10
# A lane-floor pin lane goes PIN_ARM_B_IN nearer the axis with pin_arm_b (at
# 0.31 m from it the 150 mm lift off nest 1 held joint 3 at its margin).
# The module arm, now on platform a, sets rail 0 at RAIL_0_STOP (v2 -2.314):
# with the rover 100 mm across and along its link 2 came -21.4 mm from the
# portal's -Y leg on that side (the rover is not symmetric in x).
RAIL_0_STOP = -2.25


# Magazines on the deck, mirrored: pin_arm_a's nest NEST_0_IN nearer the
# middle (y -2.3 -> -2.2), its conveyor shorter and its pins_take stop with
# it: at -2.3 its link 2 came 11.3 to 17.4 mm from the portal's -Y leg on
# the +X side with the rover 100 mm across and along (clearance 15 / 20 mm).
NEST_0_IN = 0.10


def nest_0_in(lay):
    for it in lay["items"]:
        if it["name"] != "pin_lane":
            continue
        for b in it["boxes"]:
            if b["name"] == "nest_0":
                b["pos"][1] = round(b["pos"][1] + NEST_0_IN, 6)
            if b["name"] == "conveyor_0" and b["size"][0] < b["size"][1]:  # along Y (pins +Y)
                lo = b["pos"][1] - b["size"][1] / 2 + NEST_0_IN
                hi = b["pos"][1] + b["size"][1] / 2
                b["size"][1], b["pos"][1] = round(hi - lo, 6), round((lo + hi) / 2, 6)
            elif b["name"] == "conveyor_0":  # across X (pins -X): it moves with its nest
                b["pos"][1] = round(b["pos"][1] + NEST_0_IN, 6)
    for f in [i for i in lay["items"] if i["name"] == "pin_feeder"]:
        for b in f["boxes"]:
            if b["name"] == "feeder_0":
                b["pos"][1] = round(b["pos"][1] + NEST_0_IN, 6)
    for t in lay["stocks"]:
        if t["part"] == "pin magazine" and t["pick_pos"][1] < 0:
            t["pick_pos"][1] = round(t["pick_pos"][1] + NEST_0_IN, 6)
    for a in lay["arms"]:
        st = a.get("stops", {}).get("pins_take")
        if a["name"] == "pin_arm_a" and st:
            a["stops"]["pins_take"] = [round(y + NEST_0_IN, 6) if y < 0 else y for y in st]


# Magazines on the deck, mirrored: pin_arm_b's nest DECK_NEST_1_IN nearer the
# axis (x 2.6 -> 2.55), as pin_arm_b is PIN_ARM_B_IN nearer it: at 2.6 the
# lowered arms of the 4.2 m lane fell 17 mm short of it.
DECK_NEST_1_IN = 0.08
# With the tube DECK_LOW_TUBE_DROP or more below v2's (the 4.2 m lane's 1.6 m)
# the deck conveyors, nests and picks stand DECK_NEST_DOWN lower, as the
# lane-floor arms went down with the tube: at the 4.25 m gap (platform b,
# carrying the nests, 25 mm farther out) pins_take 1 was not reached and
# pins_take 0's approach failed (gap rows, rv_027); 0.15 m lower every row
# passed (1,002/1,002).
DECK_LOW_TUBE_DROP = 0.2
DECK_NEST_DOWN = 0.15
V2_TUBE_Z = 1.85
# And the lift off the deck nests 0.10 m (v2 0.15): with the 4.2 m lane's
# lowered arms pin_arm_b lost the lift 80 mm up (0.17 mm off).
DECK_PINS_TAKE_M = 0.10


def nest_1_in(lay):
    for it in lay["items"]:
        if it["name"] != "pin_lane":
            continue
        for b in it["boxes"]:
            s = -1.0 if b["pos"][0] > 0 else 1.0
            if b["name"] == "nest_1":
                b["pos"][0] = round(b["pos"][0] + s * DECK_NEST_1_IN, 6)
            elif b["name"] == "conveyor_1" and b["size"][0] > b["size"][1]:  # across X: longer
                b["size"][0] = round(b["size"][0] + DECK_NEST_1_IN, 6)
                b["pos"][0] = round(b["pos"][0] + s * DECK_NEST_1_IN / 2, 6)
            elif b["name"] == "conveyor_1":  # along Y: moves with its nest
                b["pos"][0] = round(b["pos"][0] + s * DECK_NEST_1_IN, 6)
    for t in lay["stocks"]:
        if t["part"] == "pin magazine" and t["pick_pos"][1] > 0:
            s = -1.0 if t["pick_pos"][0] > 0 else 1.0
            t["pick_pos"][0] = round(t["pick_pos"][0] + s * DECK_NEST_1_IN, 6)


def deck_nests_down(lay):
    for it in lay["items"]:
        if it["name"] == "pin_lane" and "lane_floor" not in it:
            for b in it["boxes"]:
                if b["name"].startswith("conveyor"):
                    b["size"][2] = round(b["size"][2] - DECK_NEST_DOWN, 6)
                    b["pos"][2] = round(b["pos"][2] - DECK_NEST_DOWN / 2, 6)
                else:
                    b["pos"][2] = round(b["pos"][2] - DECK_NEST_DOWN, 6)
    for t in lay["stocks"]:
        if t["part"] == "pin magazine" and "lane_floor" not in t:
            t["pick_pos"][2] = round(t["pick_pos"][2] - DECK_NEST_DOWN, 6)


def bolts_by_pin_arms(lay):
    """The bolt arm removed; each pin arm takes a nutrunner as its second
    tool and drives the strap bolts of the rails in its half (BOLTS_A)."""
    arms = {a["name"]: a for a in lay["arms"]}
    if not {"pin_arm_a", "pin_arm_b", "bolt_arm"} <= set(arms):
        raise ValueError("mirror_x: the bolts by the pin arms need v2's two pin arms")
    nut = [t for t in arms["bolt_arm"]["tools"] if t["name"] == "nutrunner"][0]
    lane_pins = any(i["name"] == "pin_lane" and "lane_floor" in i for i in lay["items"])
    lay["arms"] = [a for a in lay["arms"] if a["name"] != "bolt_arm"]
    for n, w in TOOL_WAITS.items():
        a = arms[n]
        a["tools"].append(copy.deepcopy(nut))
        a["tool_change_s"] = BOLT_TOOL_CHANGE_S
        if n in WAIT_TRACK:
            a["wait_track"] = WAIT_TRACK[n]
        if n == "pin_arm_b":
            s = -1.0 if a["base_pos"][0] > 0 else 1.0
            a["base_pos"][0] = round(a["base_pos"][0] + s * PIN_ARM_B_IN, 6)
            a["track"]["beam"]["pos"][0] = round(a["track"]["beam"]["pos"][0] + s * PIN_ARM_B_IN, 6)
            # It stows where it did (its link 1 then overhangs no deck edge),
            # DECK_NEST_1_IN nearer the axis with its nest on the deck.
            back = PIN_ARM_B_IN - (0.0 if lane_pins else DECK_NEST_1_IN)
            a["lane_floor"]["transit_shift_m"][0] = round(
                a["lane_floor"]["transit_shift_m"][0] - s * back, 6)
        for i, t in enumerate(a["tools"]):
            t["waits_at"] = [w[0], round(w[1] + 0.15 * i, 6), w[2]]
            t["wait_size"] = [0.12, 0.12, round(t["length"], 6)]
    for it in lay["items"] + lay["stocks"]:
        if "lane_floor" not in it or not (it.get("name") == "pin_lane" or it.get("part") == "pin magazine"):
            continue
        for v in [b["pos"] for b in it.get("boxes", [])] + ([it["pick_pos"]] if "pick_pos" in it else []):
            v[0] = round(v[0] - PIN_ARM_B_IN if v[0] > 0 else v[0] + PIN_ARM_B_IN, 6)
    if not lane_pins:
        nest_0_in(lay)
        nest_1_in(lay)
        for r in lay["approaches"]:
            if r["kind"] == "pins_take":
                r["approach_m"] = min(r["approach_m"], DECK_PINS_TAKE_M)
                r["retreat_m"] = min(r["retreat_m"], DECK_PINS_TAKE_M)
        if lay["tube"]["axis_z"] <= V2_TUBE_Z - DECK_LOW_TUBE_DROP + EPS:
            deck_nests_down(lay)
    m = arms.get("module_arm")
    if m and m.get("stops", {}).get("rail_set"):
        m["stops"]["rail_set"][0] = max(m["stops"]["rail_set"][0], RAIL_0_STOP)
    work = []
    for w in lay["work"]:
        if w["arm"] != "bolt_arm":
            work.append(w)
            continue
        for n, pts in (("pin_arm_a", [r for r in range(10) if r in BOLTS_A]),
                       ("pin_arm_b", [r for r in range(10) if r not in BOLTS_A])):
            w2 = copy.deepcopy(w)
            w2["arm"] = n
            w2["points"] = ",".join(str(p) for p in pts)
            work.append(w2)
    lay["work"] = work
