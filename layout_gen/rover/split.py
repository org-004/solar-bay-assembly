"""split.py: the 2+2 hole split of a three-arm mirrored cell (run 167).

Run 165 showed by hand (branch org/165-a-floor-on-a-three-arm, v3s_opp8c)
that a three-arm cell gets under the 450 s cap when its two pin arms split
each module's four holes 2+2 instead of by modules: pin_arm_a takes holes
4m+0 and 4m+1 and drives every strap bolt; pin_arm_b, with its pin tool
only, stands on the lane floor's -X line (v2's) and takes holes 4m+2 and
4m+3. Both arms then work on every module at once, and the bolts no longer
wait for a tool change on pin_arm_b.

split_holes builds that from the mirrored cell (arms.mirror_x and
arms.bolts_by_pin_arms: the module arm on platform a, both pin arms on the
+X lane floor, the pin lane between them and the tube). It is applied by
generate.build_mirrored when the set caps the bay time (no mirrored cell
without it is under 480 s, run 156). Differences from run 165's layout:

- pin_arm_b takes its magazine from the pin lane's nest 1 as before (on
  the +X side, 1.51 m across, under the tube): run 165 moved that pick to
  x -0.41, where no lane or nest fed it. A full check of rv_025 passes
  every row with the pick where the lane is (994/994, 421.8 s).
- pin_arm_b stows on platform a STOW_GAP_M clear in plan of the module
  arm's beam, carriage included: at run 165's transit shift (-2.009 m) its
  0.5 m carriage overlapped that beam by 11 mm, which the pinned checker
  does not see (stowed units are not checked against each other).
"""

import copy

EPS = 1e-9

SPLIT_A = (0, 1)           # holes 4m+0, 4m+1 to pin_arm_a; 4m+2, 4m+3 to pin_arm_b
HOLES_PER_MODULE = 4
TRACK_A = (-2.6, 1.0)      # pin_arm_a's track (run 165; was -2.6 .. -0.05)
TRACK_B = (-1.2, 2.6)      # pin_arm_b's track (run 165; was 0.47 .. 2.6)
BEAM_BEYOND_M = 0.25       # each beam this far beyond its track's ends (165)
PIN_ARM_B_OUT_M = 0.01     # pin_arm_b at pin_arm_a's mirror image, this much
                           # farther out (v2's -X line, x -1.11 against a's 1.10)
STOW_GAP_M = 0.10          # pin_arm_b stowed, carriage to the module arm's beam in plan
HOLE_KINDS = ("locate", "pin", "swage")


def holes(n_holes, part):
    """The hole indices of one part of the split, as a points string."""
    return ",".join(str(h) for h in range(n_holes)
                    if (h % HOLES_PER_MODULE in SPLIT_A) == (part == "a"))


def _track(arm, lo, hi):
    t = arm["track"]
    t["lo"], t["hi"] = lo, hi
    t["beam"]["size"][1] = round(hi - lo + 2 * BEAM_BEYOND_M, 6)
    t["beam"]["pos"][1] = round((hi + lo) / 2.0, 6)


def stowed_x(lay):
    """pin_arm_b's base x stowed on platform a: STOW_GAP_M outside the module
    arm's beam, its carriage included."""
    arms = {a["name"]: a for a in lay["arms"]}
    m, b = arms["module_arm"], arms["pin_arm_b"]
    face = m["track"]["beam"]["pos"][0] - m["track"]["beam"]["size"][0] / 2.0
    half = max(b["track"]["carriage"]["size"][:2] + [b["track"]["beam"]["size"][0]]) / 2.0
    return round(face - half - STOW_GAP_M, 6)


def split_holes(cs, lay):
    """The mirrored cell's pin arms made the 2+2 split (module docstring)."""
    import arms as arms_mod  # noqa: PLC0415 - arms imports nothing of this module
    arms = {a["name"]: a for a in lay["arms"]}
    if set(arms) != {"module_arm", "pin_arm_a", "pin_arm_b"}:
        raise ValueError("split_holes: built on the three-arm mirrored cell only")
    a, b, m = arms["pin_arm_a"], arms["pin_arm_b"], arms["module_arm"]
    if a["base_pos"][0] < EPS or b["base_pos"][0] < EPS or m.get("rack") != "a":
        raise ValueError("split_holes: built on the mirrored cell (pin arms on +X) only")
    if not any(i["name"] == "pin_lane" and "lane_floor" in i for i in lay["items"]):
        raise ValueError("split_holes: pin_arm_b on -X reaches no magazine on platform b's "
                         "deck (built with the pin lane on the lane floor only)")
    if b["model"] != "kr20_r1810_2":
        raise ValueError("split_holes: built with KR 20 pin arms only")
    n_holes = cs["bay"]["pins"]

    # pin_arm_a: every strap bolt and holes 4m+0, 4m+1, on a longer track.
    _track(a, *TRACK_A)
    a["does"] = ("Stands on the lane's floor inside the portal on the +X side and locates, pins "
                 "and swages holes 4m+0 and 4m+1 of every module from below, and drives every "
                 "strap bolt (the 2+2 split, run 167).")

    # pin_arm_b: pin tool only, on the -X line of the lane floor.
    b["base_pos"][0] = round(-a["base_pos"][0] - PIN_ARM_B_OUT_M, 6)
    b["track"]["beam"]["pos"][0] = b["base_pos"][0]
    b["wait_joints_deg"] = arms_mod._joints(b["wait_joints_deg"], b["model"])
    b["stow_joints_deg"] = arms_mod._joints(b["stow_joints_deg"], b["model"])
    _track(b, *TRACK_B)
    b["wait_track"] = b["stow_track"] = TRACK_B[1]
    b["tools"] = [t for t in b["tools"] if t["name"] == "pin_tool"]
    for t in b["tools"]:
        t["waits_at"] = [0.0, 0.0, 0.0]
        t["wait_size"] = [0.0, 0.0, 0.0]
    b["first_tool"] = "pin_tool"
    b["rack"] = "a"
    shift = b["lane_floor"]["transit_shift_m"]
    shift[0] = round(stowed_x(lay) - b["base_pos"][0], 6)
    b["does"] = ("Stands on the lane's floor inside the portal on the -X side and locates, pins "
                 "and swages holes 4m+2 and 4m+3 of every module from below; its magazine is "
                 "the pin lane's nest 1, under the tube (the 2+2 split, run 167).")
    b["lane_floor"]["basis"] = (
        "ours: on the lane's floor while the cell works; in transit the arm on its beam "
        "stands on platform a's deck, %.2f m in plan outside the module arm's beam "
        "(carriage included; run 167)" % STOW_GAP_M)

    work = []
    for w in lay["work"]:
        if w["kind"] == "strap_bolt":
            if w["arm"] == "pin_arm_a":
                w2 = copy.deepcopy(w)
                w2["points"] = "all"
                work.append(w2)
            continue
        if w["kind"] in HOLE_KINDS and w["arm"] in ("pin_arm_a", "pin_arm_b"):
            w2 = copy.deepcopy(w)
            w2["points"] = holes(n_holes, w["arm"][-1])
            work.append(w2)
            continue
        work.append(w)
    lay["work"] = work
    if "order" in lay:
        lay["order"]["note"] += (" (Run 167: the pin arms split each module's holes 2+2, so "
                                 "both work on every module.)")


# ------------------------------------------------------------ two stages (R4)

TWO_STAGES = [("0-4", "0-3", 0.0), ("5-9", "4-8", -5.25)]  # rails, modules, tube offset
TWO_TRACK = (-2.75, 2.75)   # both pin arms' tracks; beams 6.0 m on a 6.058 m platform
TWO_WAIT = {"pin_arm_a": -2.45, "pin_arm_b": 2.75}
TWO_RAIL_SET_LEGS_M = 0.10  # rail 9 at stage 2 is 0.41 m beyond the module arm's track


def two_stages(cs, lay):
    """The split cell built in two stages instead of three (run 165's v2s
    figures made to pass every row, run 167): rails 0-4 and modules 0-3 at
    offset 0, rails 5-9 and modules 4-8 at TWO_STAGES' offset; one tube drive
    fewer. Binds found on rv_025 and their levers: pin beams past the
    platform (tracks +/-2.75 m, beams 6.0 m); pin_arm_b's wrist into
    pin_arm_a's waiting upper arm at module 4 (a waits at -2.45 m: at -2.2
    -4.8 mm, at -2.6 its tools 13 mm from the rover's leg); rail 9's set
    approach not reached with the rover 100 mm across (legs 0.10 m); the
    bay's way out short by 0.372 m (the path ends where three stages left
    the bay). The offset passes at -5.25 m and fails at -5.23 (rail 9) and
    -5.27 (module 4's hole 3): generate.py falls back to three stages when
    the full check fails."""
    st = lay["staging"]["stages"]
    if len(st) != 3:
        raise ValueError("two_stages: built from the three-stage cell only")
    old = st[-1]["tube_offset_m"]
    new = []
    for i, (rails, modules, off) in enumerate(TWO_STAGES):
        s = copy.deepcopy(st[0] if i == 0 else st[-1])
        s.update(name=str(i + 1), rails=rails, modules=modules, tube_offset_m=off)
        new.append(s)
    new[1]["note"] = ("Driven %.2f m toward -Y: the built part beyond the -Y end; the bay "
                      "leaves from here." % -TWO_STAGES[1][2])
    lay["staging"]["stages"] = new
    lay["staging"]["why"] = (
        "The tube is 10.6 m and a platform 6.058 m long, so the bay is built in sections: two "
        "stages (offsets 0 and %.2f m; rails 0-4, 5-9; modules 0-3, 4-8), one tube drive fewer "
        "than the reference's three (run 167). The rover holds stretches 3 and 7 at every "
        "stage." % TWO_STAGES[1][2])
    lay.pop("order", None)
    arms = {a["name"]: a for a in lay["arms"]}
    for k in ("rail_set", "module_set"):
        arms["module_arm"]["stops"].pop(k, None)
    for n in ("pin_arm_a", "pin_arm_b"):
        a = arms[n]
        a["track"]["lo"], a["track"]["hi"] = TWO_TRACK
        a["track"]["beam"]["size"][1] = round(TWO_TRACK[1] - TWO_TRACK[0] + 2 * BEAM_BEYOND_M, 6)
        a["track"]["beam"]["pos"][1] = 0.0
        a["wait_track"] = TWO_WAIT[n]
        a["stow_track"] = min(max(a["stow_track"], TWO_TRACK[0]), TWO_TRACK[1])
    for r in lay["approaches"]:
        if r["kind"] == "rail_set":
            r["approach_m"] = min(r["approach_m"], TWO_RAIL_SET_LEGS_M)
            r["retreat_m"] = min(r["retreat_m"], TWO_RAIL_SET_LEGS_M)
    path = lay["rover"]["bay_out_path"]
    path[-1][1] = round(path[-1][1] + old - TWO_STAGES[1][2], 6)
