"""Run 157's variants: the changes each extreme needs beyond generate.py's moves.

Each takes the layout probe.py built (`lay`) and changes it in place; run.py
--patch "import variants; variants.NAME(lay)" applies one. README.md holds
what each was for and what it showed.
"""
import moves

DECK_EDGE_SPARE_M = 0.018  # module arm base 18 mm in: 1 mm of v2's base box left on the deck


def module_arm_in(lay, dx=DECK_EDGE_SPARE_M):
    """The module arm, its base and beam dx nearer the tube's axis (toward -X)."""
    for a in lay["arms"]:
        if a["name"] == "module_arm":
            a["base_pos"][0] = round(a["base_pos"][0] - dx, 6)
            a["track"]["beam"]["pos"][0] = round(a["track"]["beam"]["pos"][0] - dx, 6)


def lane_45(lay, tube_z=1.505):
    """Lane 4.5 m: lane_wider's 4.2 m construction (tube 1.6 m, the module arm
    kept at its height), then the tube and every other arm down to tube_z, and
    the module arm 18 mm in (at 1.6 m it fell 12 mm short of every rail and
    module set, 6 mm at 1.45 m without the 18 mm)."""
    moves.lower_tube(lay, round(tube_z - lay["tube"]["axis_z"], 6), keep=("module_arm",))
    module_arm_in(lay)


def lower_arm(lay, name, dz):
    """One arm dz higher (dz < 0), its base on a beam dz shorter."""
    for a in lay["arms"]:
        if a["name"] == name:
            a["base_pos"][2] = round(a["base_pos"][2] + dz, 6)
            beam = a["track"]["beam"]
            beam["size"][2] = round(beam["size"][2] + dz, 6)
            beam["pos"][2] = round(beam["pos"][2] + dz / 2.0, 6)


def tube_low(lay, tube_z=1.40, keep=("module_arm",), pin_lane_m=1.505, pin_arms_down=False):
    """The tube's axis at tube_z (below 1.505 m): every arm not in `keep`
    down with it as tube_height does, except that the lane-floor pin lane
    stops at 55 mm tall (it would be under the floor). With pin_arms_down
    the pin arms go down with the tube (their nests stand higher to them
    than in v2); else they stand (pin_lane_m - tube_z) higher to the tube."""
    moves.lower_tube(lay, round(pin_lane_m - lay["tube"]["axis_z"], 6), keep=keep)
    dz = round(tube_z - pin_lane_m, 6)
    lay["tube"]["axis_z"] = tube_z
    for a in lay["arms"]:
        if a["name"] not in keep and (pin_arms_down or not a["name"].startswith("pin_arm")):
            lower_arm(lay, a["name"], dz)


def lane_45_low(lay):
    """Lane 4.5 m with the tube at 1.40 m: the module arm 18 mm in and kept
    at v2's height + 0.02 m; at 1.505 m its rail_set and module_set legs
    were not reached (joint 2 at its margin), at 1.40 m they are."""
    tube_low(lay, 1.40, pin_lane_m=1.501)
    module_arm_in(lay)


def rail_9_stop(lay, y):
    """The module arm's last rail_set stop (rail 9) at y; None drops the
    rail_set stops, so that the checker searches the track for each rail at
    each of the rover's places (layouts.md: within 0.6 m of the point)."""
    for a in lay["arms"]:
        st = a.get("stops", {}).get("rail_set")
        if st and y is None:
            del a["stops"]["rail_set"]
        elif st:
            st[-1] = y


def pin_arms_up(lay, dz):
    """Both pin arms dz higher on beams dz taller (their nests stay)."""
    for name in ("pin_arm_a", "pin_arm_b"):
        lower_arm(lay, name, dz)


def lane_wide_low(lay, pin_up=0.0, rail9="keep"):
    """Lane above 4.2 m with the tube at 1.40 m and the pin arms down with it
    (at 4.3 m with them 0.1 m higher to the tube, link 3 came -3.3 mm from a
    C-arm with the rover 100 mm across; nominal 18.6 mm)."""
    tube_low(lay, 1.40, pin_arms_down=True)
    module_arm_in(lay)
    if pin_up:
        pin_arms_up(lay, pin_up)
    if rail9 != "keep":
        rail_9_stop(lay, rail9)


def set_wait(lay, name, joints):
    for a in lay["arms"]:
        if a["name"] == name:
            a["wait_joints_deg"] = list(joints)


def pallet_in(lay, dy):
    """The module pallet beyond platform b's end dy nearer it along Y (its port zone stays)."""
    for p in lay["pallets"]:
        if p["pos"][0] > 0 and abs(p["pos"][1]) > 6.058 / 2.0:
            p["pos"][1] = round(p["pos"][1] + (dy if p["pos"][1] < 0 else -dy), 6)


def jm(lay, bolt_wait=None, bolt_down=0.0, pallet=0.0):
    """A joint margin above 10 deg: the bolt arm's wait pose and height, the pallet nearer."""
    if bolt_wait is not None:
        set_wait(lay, "bolt_arm", bolt_wait)
    if bolt_down:
        lower_arm(lay, "bolt_arm", -bolt_down)
    if pallet:
        pallet_in(lay, pallet)


def pin_nose(lay, w):
    """The pin tool's nose w square (clearance_more makes it 7 mm, 125 mm long)."""
    for a in lay["arms"]:
        for t in a["tools"]:
            if t["name"] == "pin_tool":
                t["boxes"][-1]["size"][0] = w
                t["boxes"][-1]["size"][1] = w


def raise_tube(lay, dz, keep=()):
    """The tube's axis dz higher (dz > 0) and every arm not in `keep` with it,
    each base on a beam dz taller; the lane-floor pin lane's nests and its
    magazines up with the pin arms (the lane's box dz taller)."""
    lay["tube"]["axis_z"] = round(lay["tube"]["axis_z"] + dz, 6)
    for a in lay["arms"]:
        if a["name"] not in keep:
            lower_arm(lay, a["name"], dz)
    if "pin_arm_a" in keep:
        return
    for it in lay["items"]:
        if it["name"] == "pin_lane" and "lane_floor" in it:
            for b in it["boxes"]:
                if b["name"].startswith("nest"):
                    b["pos"][2] = round(b["pos"][2] + dz, 6)
                else:
                    b["size"][2] = round(b["size"][2] + dz, 6)
                    b["pos"][2] = round(b["pos"][2] + dz / 2.0, 6)
    for t in lay["stocks"]:
        if t["part"] == "pin magazine" and "lane_floor" in t:
            t["pick_pos"][2] = round(t["pick_pos"][2] + dz, 6)


def module_stops(lay, shifts):
    """The module arm's module_set stops moved: {module index: dy}."""
    for a in lay["arms"]:
        st = a.get("stops", {}).get("module_set")
        if st:
            for i, dy in shifts.items():
                st[i] = round(st[i] + dy, 6)


def tube_top(lay, stow=(180, -20, 120, 0, 90, 0), dock_up=0.0):
    """Tube at 2.05 m with every arm up with it (raise_tube): the module arm
    stows with its upper arm forward and level (v2's stow pose, upper arm
    leaning back, stood 178 mm above 2.896 m), and the pallet's dock dock_up
    higher with it."""
    for a in lay["arms"]:
        if a["name"] == "module_arm":
            a["stow_joints_deg"] = list(stow)
    for p in lay["pallets"]:
        p["base_height"] = round(p["base_height"] + dock_up, 6)


def composed(lay, pallet=0.06, jm_on=True):
    """Run 157's hardest composition: lane above 4.2 m (lane_wide_low, rail_set
    stops dropped, pin arms 0.05 m up), the 15 deg design's bolt arm, and the
    pallet `pallet` farther in than lane_wider and misalign_more leave it."""
    lane_wide_low(lay, pin_up=0.05, rail9=None)
    if jm_on:
        jm(lay, bolt_wait=[0, -174, 140, 0, 60, 0], bolt_down=0.05, pallet=pallet)


def lane_42_high(lay, tube_z=1.75, module_up=0.0):
    """Lane 4.2 m with the tube at tube_z above lane_wider's 1.6 m (rv_028
    asks 1.75 to 2.05 m): every arm but the module arm up with the tube, the
    module arm 18 mm in and module_up higher, the rail_set stops dropped."""
    raise_tube(lay, round(tube_z - lay["tube"]["axis_z"], 6), keep=("module_arm",))
    module_arm_in(lay)
    if module_up:
        lower_arm(lay, "module_arm", module_up)
        tube_top(lay)  # the level stow pose, so that the higher arm stows under 2.896 m
    rail_9_stop(lay, None)
