r"""construct.py: the constructive generator's candidates, without the checker.

A candidate is a copy of a checked witness cell (a template in templates/,
listed in templates.json) with the constraint set's own figures written in and
adapted to what the set changes. Everything here is deterministic and reads no
checker: generate.py prunes and checks what candidates() returns.

What is written from the set (conform.py compares each of them):
  base.gap_m, gap_lo_m, gap_hi_m, misalign_m, end_frames -> two_flat_racks.*
  bay.holder.resists_nm, holds_within_deg                -> holder.*
  margins.clearance_m, joint_margin_deg                  -> margins.*
  times.process_s (by work kind), tube_in_s, bay_out_s,
  transfer_s, clamp_s, release_s                         -> work[], ways, staging, holder
Adaptations (each a candidate of its own when it changes the cell):
  options   an opt-in field the set does not list is taken out where it can be
            (order, retreat_legs, path_tries, one_posture_per_module)
  models    an arm whose model the set does not list is given an allowed model
            of the same base and poses (SUBSTITUTES), one candidate per choice
  end_frames, misalign_m, margins: written as they are; templates built for
            wider margins (run 101) are tried when the set's margins need them
  ways      tubes_in -Y with bays_out +Y: the stages run the other way
            (ways.py, run 122); +Y/+Y and -Y/-Y have no held construction
            (ways.SHARED_END)
  ends      bays, pallet and rail rack asked out over one end (cs_021): their
            zones drawn apart and the pin arm across the gap adapted
            (ends.apart, run 151)
  beams     arms sharing a beam (run 106's KR 210s) folded into one arm with
            both tools where the set does not list shares_beam_with (run 132)
  pallet    60 mm further out on run 106's KR 210 cells above 5 degrees
            of joint margin (run 132, as run 101's 10-degree cell)
Not adapted (the set stays open with the field named): port sides other than
those of moves.py and ways.py, the tube's rack, staging off (run 151:
refuted for a held layout under 9748c3b, README.md), more arms
than max_arms, a pin arm the set does not list other than by the KR 210 cells
(README.md gives the trials that failed).

Proven infeasible (verdict "infeasible", rule named), library layout-gen:
  no_kr210        the module arm must carry 68.4 kg (36 kg tool + 32.4 kg
                  module); only kr210_r2700_2 carries more than 20 kg (run 087)
  clearance_29_6  clearance above 29.6 mm: the neighbouring module's frame is
                  29 mm across and 6 mm above the working point at 32 of 36
                  holes, never exempt (run 097, K2)
"""

import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bench"))

import conform  # noqa: E402
import ends  # noqa: E402
import moves  # noqa: E402
import ways  # noqa: E402

TEMPLATES_DIR = os.path.join(HERE, "templates")
CATALOGUE = os.path.join(HERE, "templates.json")

# Models an arm may be given in place of one the set does not list, by the
# template's arm name, as run 103's trials found them (1-pin-arm cell, full
# checks at 9748c3b): the bolt arm's KR 10 -> ur10e passes (963 rows); -> KR 20
# fails 13 rows (rack a envelope -97 mm, link 3 into the gripper at rail_set 9);
# -> KR 210 on its side (run 106's arm, SIDE_ARM) passes with pins moved to the
# far side (run 113).
# The pin arm has none: a KR 10 cannot carry the pin tool (8.5 kg on 5 kg), a
# ur10e left one hole row 27 to 280 mm short in 3 placements, and a KR 210 in
# the KR 20's place is open (run 101, 14 placements). A KR 210 pin arm comes
# with run 106's KR 210 cells (templates marked last): run 132 showed them at
# 8 and 10 degrees (963 rows each, pallet 60 mm out, PALLET_OUT_M), folded
# into one arm doing pins and bolts where the set does not list
# shares_beam_with (moves.unshare_beams, 956 rows), with pins across the gap
# (moves._pins_across) and rails -Y (cs_014: 956 rows, 777.2 s).
SUBSTITUTES = {
    "bolt_arm": ["ur10e", "kr210_r2700_2"],
}

# Run 101's 10-degree cell moved the pallet from 3.15 to 3.21 m (module_take
# 0's retreat unreached at 375 of 400 mm with the joints 10 degrees off their
# stops); run 106's KR 210 cells need the same above 5 degrees (run 132: at 10
# degrees that row and 8 gap rows fail without it, at 8 degrees 3 gap rows).
PALLET_OUT_M = 0.06

# The KR 210 bolt arm is not the same arm in the same place: it is run 106's,
# on its side on a riser at rack a's -X edge (lg_witness_kr210_only), which
# needs that strip clear, so it is only tried where a pin move (pins on the
# far side, moves.py) has taken the pin arm away (run 113, cs_029).
SIDE_ARM = {"kr210_r2700_2": ("lg_witness_kr210_only", "bolt_arm", "pin_arm")}


def side_mounted(lay, arm_name, model):
    """The layout with arm_name replaced by the side-mounted arm of SIDE_ARM:
    its base, riser (its own, not shared), poses and stops copied, moved with
    the tube's axis; it waits at the +Y end of its riser with joint 3 at 160
    degrees (at the -Y end its link 3 comes within 16 mm of the outfeed's bed;
    run 113)."""
    src, name, beam_of = SIDE_ARM[model]
    w = template(src)
    arm = copy.deepcopy(next(a for a in w["arms"] if a["name"] == name))
    arm["track"] = copy.deepcopy(next(a for a in w["arms"] if a["name"] == beam_of)["track"])
    arm["track"].pop("shares_beam_with", None)
    dx = lay["tube"]["axis_x"] - w["tube"]["axis_x"]
    dz = lay["tube"]["axis_z"] - w["tube"]["axis_z"]
    arm["base_pos"][0] += dx
    arm["base_pos"][2] += dz
    beam = arm["track"]["beam"]
    beam["pos"][0] += dx
    beam["size"][2] += dz
    beam["pos"][2] += dz / 2.0
    arm["wait_track"] = round(arm["track"]["hi"] - 0.2, 4)
    arm["wait_joints_deg"] = [90, -20, 160, 0, 60, 0]
    arm["name"] = arm_name
    v = copy.deepcopy(lay)
    v["arms"] = [arm if a["name"] == arm_name else a for a in v["arms"]]
    return v

RULES = {
    "no_kr210": "the set has no kr210_r2700_2: the module arm carries 68.4 kg (36 kg "
                "gripper + 32.4 kg module) and no other catalogue arm carries over 20 kg",
    "clearance_29_6": "clearance_m above 0.0296: the neighbouring module's frame is 29 mm "
                      "across and 6 mm above the pin's working point at 32 of 36 holes",
}


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def catalogue(cs=None):
    """The templates in the order they are tried for the set: those whose own
    margins cover the set's first; among them the least excess margin (mm of
    clearance plus degrees of joint margin over the set's), then the fastest
    bay time, then the name. A template built for a looser figure than it
    needs (a narrower nose, a moved pallet) is tried after the plain one. One
    marked "last" (run 106's KR 210 cells, 733.4 s, kept for sets whose
    models leave nothing else) comes after all the others that cover (run 113:
    at 10 mm it would otherwise take cs_008 and cs_010 from the 599.7 s cell)."""
    cat = load_json(CATALOGUE)["templates"]
    if cs is None:
        return sorted(cat, key=lambda t: (t["bay_time_s"], t["name"]))

    def key(t):
        cl = (t["clearance_m"] - cs["margins"]["clearance_m"]) * 1000.0
        jm = t["joint_margin_deg"] - cs["margins"]["joint_margin_deg"]
        covers = cl > -1e-6 and jm > -1e-6
        return (not covers, bool(t.get("last")), round(abs(cl) + abs(jm), 3), t["bay_time_s"],
                t["name"])
    return sorted(cat, key=key)


def template(name):
    return load_json(os.path.join(TEMPLATES_DIR, name + ".json"))


def infeasible_rule(cs):
    """The proven rule that rules the set out, or None."""
    if "kr210_r2700_2" not in cs["arms"]["models"]:
        return "no_kr210"
    if cs["margins"]["clearance_m"] > 0.0296 + 1e-9:
        return "clearance_29_6"
    return None


def write_figures(lay, cs, set_id=None):
    """Writes every figure the set fixes into the layout, in place."""
    racks = lay["two_flat_racks"]
    for k in ("gap_m", "gap_lo_m", "gap_hi_m", "misalign_m", "end_frames"):
        racks[k] = cs["base"][k]
    for k in ("resists_nm", "holds_within_deg"):
        lay["holder"][k] = cs["bay"]["holder"][k]
    for k in ("clearance_m", "joint_margin_deg"):
        lay["margins"][k] = cs["margins"][k]
    for p in lay.get("pallets", []):
        p["modules"] = cs["bay"]["pallet"]["modules"]
        p["stands"] = cs["bay"]["pallet"]["stands"]
    t = cs["times"]
    for w in lay.get("work", []):
        if w.get("kind") in t["process_s"]:
            w["process_s"] = t["process_s"][w["kind"]]
    lay["tube_in"]["time_s"] = t["tube_in_s"]
    lay["bay_out"]["time_s"] = t["bay_out_s"]
    if "staging" in lay:
        lay["staging"]["transfer_s"] = t["transfer_s"]
    lay["holder"]["clamp_s"] = t["clamp_s"]
    lay["holder"]["release_s"] = t["release_s"]
    lay["name"] = "lg_constructive_" + (set_id or cs["id"])
    return lay


def strip_options(lay, allowed):
    """Takes out the opt-in fields the set does not list, where the field can
    go without changing the cell; returns the names taken out."""
    gone = []
    for k in ("order", "retreat_legs", "path_tries"):
        if k in lay and k not in allowed:
            del lay[k]
            gone.append(k)
    if "one_posture_per_module" not in allowed:
        for a in lay.get("arms", []):
            if a.pop("one_posture_per_module", None) is not None:
                gone.append("one_posture_per_module " + a["name"])
    return gone


def model_choices(lay, models):
    """For each arm whose model the set does not list: the allowed models it
    may take (empty when none); arms in their order in the layout."""
    out = []
    for a in lay["arms"]:
        if a["model"] in models:
            continue
        out.append((a["name"], [m for m in SUBSTITUTES.get(a["name"], []) if m in models]))
    return out


def candidates(cs):
    """Every candidate for the set, in the order generate.py tries them:
    templates fastest first, each with its racks' contents moved for the
    set's nominal gap (moves.shift_gap) and turned over for a tube on rack b
    (moves.tube_to_rack_b), then their model substitutions, then the port
    moves the set asks (moves.moved). Each is
    (label, layout, differences): differences are conform.py's lines, empty
    when the candidate keeps every figure the set fixes."""
    out = []
    for t in catalogue(cs):
        raw = template(t["name"])
        gap_from = raw["two_flat_racks"]["gap_m"]
        base = write_figures(raw, cs)
        notes = strip_options(base, cs["options"])
        cell = []
        if "shares_beam_with" not in cs["options"]:
            folded = moves.unshare_beams(base)
            if folded is not None:
                base = folded
                cell.append("unshared")
        if t.get("last") and cs["margins"]["joint_margin_deg"] > t["joint_margin_deg"] + 1e-9:
            if moves.pallet_out(base, PALLET_OUT_M):
                cell.append("pallet+%.0fmm" % (PALLET_OUT_M * 1000.0))
        d = moves.shift_gap(base, gap_from)
        if d:
            cell.append("gap%+.1fmm" % (d * 1000.0))
        dz = moves.set_tube_z(base, cs["tube"]["axis_z_m"])
        if dz:
            cell.append("tube%+.0fmm" % (dz * 1000.0))
        if cs["tube"]["rack"] != base["holder"].get("rack"):
            turned = moves.tube_to_rack_b(base) if cs["tube"]["rack"] == "b" else []
            if turned:
                cell.append(turned[0][0])
                base = turned[0][1]
        choices = model_choices(base, cs["arms"]["models"])
        variants = [(cell, base)]
        for arm, models in choices:
            nxt = []
            for subs, lay in variants:
                for m in models:
                    if m in SIDE_ARM:
                        v = side_mounted(lay, arm, m)
                        if not any(x in moves.asked(cs, v) for x in ("pin_magazines",)):
                            continue
                        nxt.append((subs + ["%s->%s_side" % (arm, m)], v))
                        continue
                    v = copy.deepcopy(lay)
                    for a in v["arms"]:
                        if a["name"] == arm:
                            a["model"] = m
                    nxt.append((subs + ["%s->%s" % (arm, m)], v))
            variants = nxt or variants
        for subs, lay in variants:
            ways_label, lay = ways_moved(cs, lay)
            for moved, v in moves.moved(cs, lay):
                spaced = ends.apart(v)
                if spaced is not None:
                    v, moved = spaced, moved + ["ends_apart"]
                label = "+".join([t["name"]] + subs + ways_label + moved +
                                 (["-" + n for n in notes] if notes else []))
                out.append((label, v, conform.differences(cs, v) + conform.tool_differences(v)))
    return out


def ways_moved(cs, lay):
    """([label], layout): the tube's and the bay's ports moved to the sides
    the set asks with the staging run the way they need (ways.restage, run
    122), or ([], layout) as it is when they already face them or no
    construction is known (conform.py then names the field)."""
    asked = (cs["ports"]["tubes_in"], cs["ports"]["bays_out"])
    have = (moves.side_of(moves.port_of(lay, "tubes")),
            moves.side_of(moves.port_of(lay, "bays")))
    if asked == have:
        return [], lay
    got = ways.restage(lay, *asked)
    return ([got[0][0]], got[0][1]) if got else ([], lay)


def best_conforming(cs):
    """The first candidate that conforms, or None."""
    for label, lay, diffs in candidates(cs):
        if not diffs:
            return label, lay
    return None
