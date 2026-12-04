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
