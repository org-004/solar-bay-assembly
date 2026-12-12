#!/usr/bin/env python3
"""Makes the 8-module variant of a rover-beneath layout from its 9-module file
(task 196): rover_cell/layouts/<name>.json -> rover_cell/layouts/<name>_m8.json.

The cell is the same: stations, arms, tracks, tools, stocks, pallets, items,
ports, margins, process times, speeds, legs, stage offsets and the rover's
figures and paths are copied as they are. Only what follows from the bay's
count changes:
  - "bay_modules": 8 (the layout reader then gives 9 rails, 32 holes, a
    9.472 m tube and the 8-module bay's mass; library parts.md).
  - staging: the stage that holds module 8 and rail 9 drops them (rover_cell_v8:
    stage 3 rails 7-8, modules 6-7).
  - work points of the hole kinds (locate, pin, swage, rivet): holes 32-35 (module 8)
    are dropped; of rail or module kinds given as lists: rail 9, module 8.
  - an arm's stops given one per rail or one per module: the last one dropped
    (they are indexed by the part, so the others stay where they were).
  - order.modules: module 8 dropped, then each stage whose modules changed is
    ordered by v7's rule (run 142, docs/rover-cell-order/): first a module of
    the pin arm that has two of the stage's modules, then the other pin arm's,
    then the first arm's second. The rule's reason is that the arm with more
    of the stage's work should not wait for the module arm; so "has two of the
    stage's modules" is read as "has more of the stage's locate, pin and swage
    steps", which gives v7's order in every stage at 9 modules and decides a
    stage of two modules (rover_cell_v8 stage 3 at 8: pin_arm_a has 14 steps on
    module 6 and the swages of holes 28-29, pin_arm_b 10 on module 7: 6, then 7).
    With equal shares, the 9-module file's order of what is left.
  - the rover's grips stay the 9-module bay's, hold_3/hold_7 counted from the
    plain end (task 464, interfaces/rover_envelope.json): hold_2/hold_6
    counted from the neck, which leads into the row in the field. Before task
    464 they moved one hold toward the plain end (hold_2/hold_6, runs 174,
    176, 181), which the field cannot place neck first (task 418).
  - the text that names those (name, title, summary, staging notes, the
    order's notes).
The tube's plain end stays where it was at every stage, so the stops of the
rails and modules that remain, the stage offsets and the rover's paths hold.

  python3 -I rover_cell/bay_count/make_m8.py rover_cell_v8 [--legacy]     (from the root)
"""

import copy
import json
import os
import sys

HOLE_KINDS = ("locate", "pin", "swage", "rivet")  # rivet: a line's rivet arms (run 304)
RAIL_KINDS = ("rail_take", "rail_set", "strap_bolt")
MODULE_KINDS = ("module_take", "module_set")
PIN_KIND = "locate"  # the kind whose points say which pin arm a module is
N9, N8 = 9, 8


def parse_points(s):
    out = []
    if s == "":
        return out
    for part in s.split(","):
        if "-" in part:
            a, b = part.split("-")
            out.extend(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


def format_points(pts):
    pts = sorted(pts)
    runs, i = [], 0
    while i < len(pts):
        j = i
        while j + 1 < len(pts) and pts[j + 1] == pts[j] + 1:
            j += 1
        runs.append(str(pts[i]) if i == j else "%d-%d" % (pts[i], pts[j]))
        i = j + 1
    return ",".join(runs)


def pin_arm_of(layout, module):
    """The arm whose locate points hold the module's first hole."""
    for w in layout["work"]:
        if (
            w["kind"] == PIN_KIND
            and w["points"] != "all"
            and 4 * module in parse_points(w["points"])
        ):
            return w["arm"]
    raise ValueError("no %s row holds module %d's holes" % (PIN_KIND, module))


def hole_steps(layout, arm, mods):
    """The arm's locate, pin and swage steps on the holes of the modules mods."""
    holes = {4 * m + k for m in mods for k in range(4)}
    return sum(
        len(holes & set(parse_points(w["points"])))
        for w in layout["work"]
        if w["arm"] == arm and w["kind"] in HOLE_KINDS and w["points"] != "all"
    )


def stage_order(layout, mods, order9):
    """v7's rule over one stage's modules (run 142): the pin arm with more of the
    stage's hole steps first (at 9 modules the arm with two of the stage's three
    modules), then the other pin arm's module, then the first arm's second.
    With equal shares, the 9-module order of what is left."""
    keep = [m for m in order9 if m in mods]
    if "line" in layout:  # A line fastens as it sets: no pin arms (task 284).
        return keep
    by_arm = {}
    for m in keep:
        by_arm.setdefault(pin_arm_of(layout, m), []).append(m)
    if len(by_arm) != 2:
        return keep
    (a, ma), (b, mb) = sorted(by_arm.items(), key=lambda kv: -hole_steps(layout, kv[0], mods))
    if hole_steps(layout, a, mods) == hole_steps(layout, b, mods):
        return keep
    head = [ma[0], mb[0]]
    return head + [m for m in keep if m not in head]


def retake_line_pallets(L, size=36):
    """Each pallet's points and its arm's module_take points, for the bay's
    order of module sets: the k-th take of the plan is point k, from the
    pallet of the arm that sets the module."""
    takes = {w["arm"]: w for w in L["work"] if w["kind"] == "module_take"}
    if all("frame" in p for p in L["pallets"]):
        return retake_pair_pallets(L, takes, size)
    setter = {}
    for w in L["work"]:
        if w["kind"] == "module_set":
            for m in parse_points(w["points"]):
                setter[m] = w["arm"]
    arm_of_pallet = []
    for p in L["pallets"]:
        pts = parse_points(p["points"])
        arm_of_pallet.append(next(a for a, w in takes.items() if parse_points(w["points"]) == pts))
    order = L["order"]["modules"]
    pts = {a: [] for a in arm_of_pallet}
    k = 0
    while True:
        need = {a: sum(1 for m in order if setter[m] == a) for a in pts}
        if any(len(pts[a]) + need[a] > size for a in pts):
            break
        for m in order:
            pts[setter[m]].append(k)
            k += 1
    for a in arm_of_pallet:
        while len(pts[a]) < size:
            pts[a].append(k)
            k += 1
    for p, a in zip(L["pallets"], arm_of_pallet):
        p["points"] = format_points(pts[a])
        takes[a]["points"] = format_points(pts[a])


def retake_pair_pallets(L, takes, size):
    """A two-module gripper's pallets (task 331): one take row over both
    pallets; a stop's first module in the order is frame 1's, from the
    pallet of frame 1, its second frame 2's. Points as retake_line_pallets."""
    order = L["order"]["modules"]
    frame = {}
    for st in L["staging"]["stages"]:
        ms = parse_points(st["modules"]) if st["modules"] else []
        for i, m in enumerate([m for m in order if m in ms]):
            frame[m] = i + 1
    pts = {1: [], 2: []}
    k = 0
    while True:
        need = {f: sum(1 for m in order if frame[m] == f) for f in pts}
        if any(len(pts[f]) + need[f] > size for f in pts):
            break
        for m in order:
            pts[frame[m]].append(k)
            k += 1
    for f in pts:
        while len(pts[f]) < size:
            pts[f].append(k)
            k += 1
    for p in L["pallets"]:
        p["points"] = format_points(pts[p["frame"]])
    (w,) = takes.values()
    w["points"] = format_points(sorted(pts[1] + pts[2]))


def replace_text(s, pairs):
    for a, b in pairs:
        s = s.replace(a, b)
    return s


def make_m8(src, legacy=False):
    """The 8-module twin of src. legacy: as before task 464, the grips one hold
    nearer the plain end (hold_2/hold_6), the twins of the versions registered
    before it (rover_cell/bay_count/README.md)."""
    L = copy.deepcopy(src)
    name = L["name"]
    if L.get("bay_modules", N9) != N9:
        raise ValueError("%s: not a 9-module layout" % name)
    if L.get("base") != "rover_lane" or "form" in L.get("rover", {}):
        raise ValueError("%s: not a rover-beneath layout (base rover_lane, the body form)" % name)

    # The bay's count, written after "base" as run 141 did.
    out = {}
    for k, v in L.items():
        out[k] = v
        if k == "base":
            out["bay_modules"] = N8
    L = out
    L["name"] = name + "_m8"
    L["title"] = (
        (
            "%s with a bay of 8 modules: the same cell, its rover gripping at hold_2/hold_6 "
            "(task 196; made by rover_cell/bay_count/make_m8.py)" % name
        )
        if legacy
        else (
            "%s with a bay of 8 modules: the same cell, its rover gripping at hold_3/hold_7 "
            "(tasks 196, 464; made by rover_cell/bay_count/make_m8.py)" % name
        )
    )
    L["summary"] = (
        "%s unchanged but for the bay's count: bay_modules 8, so 9 rails, 32 pins and a 9.472 m "
        "tube; the stage that held module 8 and rail 9 drops them; the pin arms' points lose holes "
        "32-35; the rail and module stops lose their last; the order of module sets is v7's rule "
        "(run 142) over what is left; %s. Stations, arms, tools, stocks, margins, process times, speeds and "
        "legs are %s's (rover_cell/bay_count/m8_test.py holds them equal). The 8-module half of "
        "the program's mix (the owner, 2026-12-04)."
        % (
            name,
            "the rover grips stretches 2 and 6 (masts 4.576 m apart as before, runs 176/181)"
            if legacy
            else "the rover grips stretches 3 and 7 as at 9 modules (hold_2/hold_6 counted from the neck, which leads "
            "into the row: task 464, interfaces/rover_envelope.json)",
            name,
        )
    )

    # Stages.
    changed = []
    for st in L["staging"]["stages"]:
        rails = parse_points(st["rails"])
        mods = parse_points(st["modules"])
        if N9 in rails or N8 in mods:
            rails = [r for r in rails if r != N9]
            mods = [m for m in mods if m != N8]
            if (not rails or not mods) and ("line" not in L or (not rails and not mods)):
                raise ValueError("%s: stage %s would be empty" % (name, st["name"]))
            st["rails"], st["modules"] = format_points(rails), format_points(mods)
            changed.append(st)

    # Work points.
    limits = {k: 4 * N8 for k in HOLE_KINDS}
    limits.update({k: N8 + 1 for k in RAIL_KINDS})
    limits.update({k: N8 for k in MODULE_KINDS})
    for w in L["work"]:
        if w["kind"] == "module_take" and "line" in L:
            continue  # A line's pallet points: retake_line_pallets below.
        if w["kind"] in limits and w["points"] != "all":
            pts = [p for p in parse_points(w["points"]) if p < limits[w["kind"]]]
            if not pts:
                raise ValueError("%s: %s by %s keeps no point" % (name, w["kind"], w["arm"]))
            w["points"] = format_points(pts)

    # Stops, one per rail or per module.
    per = {k: N9 + 1 for k in RAIL_KINDS}
    per.update({k: N9 for k in MODULE_KINDS})
    for arm in L["arms"]:
        for kind, stops in arm.get("stops", {}).items():
            if len(stops) <= 1:
                continue
            if kind not in per or len(stops) != per[kind]:
                raise ValueError(
                    "%s: %s's %s stops (%d) are not one per part"
                    % (name, arm["name"], kind, len(stops))
                )
            del stops[-1]

    # Order of module sets.
    if "order" in L and "modules" in L["order"]:
        order9 = [m for m in L["order"]["modules"] if m != N8]
        new = []
        for st in L["staging"]["stages"]:
            mods = parse_points(st["modules"])
            part = [m for m in order9 if m in mods]
            new.extend(stage_order(L, mods, part) if st in changed else part)
        if sorted(new) != list(range(N8)):
            raise ValueError("%s: the order does not set each module once" % name)
        L["order"]["modules"] = new
        L["order"]["note"] = (
            "%s's order for a bay of 8 modules (rover_cell/bay_count/make_m8.py): module 8 dropped "
            "and each changed stage ordered by v7's rule (run 142: first a module of the pin arm "
            "that has more of the stage's locate, pin and swage steps, at 9 modules the one with two "
            "of the stage's modules, then the other pin arm's, then the first arm's second); with "
            "equal shares, %s's order of what is left. %s's note: %s"
            % (name, name, name, src["order"].get("note", ""))
        )

    # A line's pallets (task 284): each module arm's pallet holds its takes,
    # bay after bay, in the order of module sets at 8 (as make_line.py does).
    if "line" in L:
        retake_line_pallets(L)

    # The rover's grips: the 9-module bay's (task 464), so its text stands;
    # legacy, one hold nearer the plain end.
    pairs = []
    if legacy:
        r = L["rover"]
        r["grips"] = [k - 1 for k in r["grips"]]
        r["angle_pin_hold"] = r["angle_pin_hold"] - 1
        g9 = src["rover"]["grips"]
        pairs = [
            ("stretches %d and %d" % tuple(g9), "stretches %d and %d" % tuple(r["grips"])),
            ("hold_%d/hold_%d" % tuple(g9), "hold_%d/hold_%d" % tuple(r["grips"])),
            ("stretch %d" % src["rover"]["angle_pin_hold"], "stretch %d" % r["angle_pin_hold"]),
        ]
        r["does"] = replace_text(r["does"], pairs)
    sg = L["staging"]
    sg["why"] = replace_text(sg["why"], pairs) + (
        " Bay of 8 modules (task 196): the stages keep their offsets; the last stage holds what is "
        "left of its rails and modules, and the tube's neck end lies 1.144 m nearer -Y."
    )
    for st in sg["stages"]:
        st["held_by"] = replace_text(st["held_by"], pairs)
        if st in changed:
            st["note"] = st.get("note", "") + (
                " Bay of 8 modules: rails %s, modules %s; the neck end "
                "1.144 m nearer -Y." % (st["rails"], st["modules"])
            )
    return L


def main(argv):
    legacy = "--legacy" in argv[2:]
    if len(argv) != 2 + legacy:
        sys.stderr.write("usage: make_m8.py <9-module layout name> [--legacy]\n")
        return 2
    d = os.path.join("rover_cell", "layouts")
    with open(os.path.join(d, argv[1] + ".json")) as f:
        L = make_m8(json.load(f), legacy)
    path = os.path.join(d, L["name"] + ".json")
    with open(path, "w") as f:
        json.dump(L, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
