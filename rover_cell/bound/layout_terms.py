#!/usr/bin/env python3
"""Reads a layout (and its committed plan) for the staged and move terms of
rover_cell/bound/bound.md and prints them as the parameter file's blocks
"staging" and stations.<group>.motion, every value with its basis, and
stations.<group>.leg_time_optimal for a group with an arm that sets it.
Standard library only.

  python3 -I rover_cell/bound/layout_terms.py rover_cell/bound/rover_cell_v1.json \
      rover_cell/layouts/rover_cell_v1.json rover_cell/plans/rover_cell_v1.json [--write]

--write puts the blocks into the parameter file (the first argument); without
it they are printed. Groups and their kinds are the parameter file's; an arm
belongs to the group whose kinds its work rows name.

What is derived and what is assumed (bound.md, "Stages" and "Moves"):
  - stages: rails and modules from the layout's staging; transfer_s from the
    plan's transfer events (their longest is not used: their least).
  - reach: a station reaches a stage when one of its group's points of the
    stage lies within its lever of joint 1 (below) of the line its base can
    travel; counting a station that cannot reach gives a lower term, never a
    higher one.
  - the lever of joint j: the farthest the working point can be from the
    axis of joint j, by the triangle inequality over the model's links
    (models/*.xml): the offset of the next link off the axis, then the full
    length of every link after it, the flange and the tool. The working point
    lies on joint 6's axis (layout/layout.h: the tool's point is on the flange's
    z axis), so joint 6 adds nothing.
  - tool_speed: the sum over joints of datasheet speed (arm/arm_catalog.h)
    times lever; the largest of the group's arms.
  - distances: least over the stage's pairs of distinct visits of the group,
    |P - Q| less the retreat at P and the approach at Q (triangle
    inequality, or exactly from the legs' directions where the layout gives
    them in the world's frame or the tool's z is known); stock to bay: least over stock points (rail rack, every
    module place on the pallet, its glass face) and bay points.
"""

import json
import math
import re
import sys
import xml.etree.ElementTree as ET

PITCH = 1.134 + 0.010           # bay/bay_hardware.h kModulePitch
FIRST_RAIL_Y = 0.100 + 0.060    # kJointLength + kRailEndMargin
RAIL_TOP = 0.124                # kRailTopHeight
MODULE_Z = RAIL_TOP + 0.015     # module centre: rail top + half its thickness
HOLE_X = 0.200                  # kHolePairSpacing / 2
HOLE_INSET = 0.005 + 0.019      # kModuleGap / 2 + kHoleFromLongEdge
BOLT = (0.010, -0.080)          # strap bolt: kStrapEarHalfWidth, kStrapBoltHeight
MODULE_WIDTH, MODULE_THICK = 1.134, 0.030
MODELS = {"kr210_r2700_2": "models/arm.xml"}
# The tool's z axis at a work point (bay/bay_hardware.h, Fastenings: a pin
# from below along +Z, a strap bolt along -X); a kind not here with a leg in
# the tool's frame falls back to the triangle inequality.
TOOL_Z = {"locate": (0.0, 0.0, 1.0), "strap_bolt": (-1.0, 0.0, 0.0)}


def rng(text):
    out = []
    for part in str(text).split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b or a) + 1))
    return out


def rail_y(r):
    return FIRST_RAIL_Y + r * PITCH


def bay_points(kind, rails, modules):
    """Work points in the bay's frame (bay/bay_hardware.h) of one stage."""
    if kind == "rail_set":
        return [(0.0, rail_y(r), RAIL_TOP) for r in rails]
    if kind == "strap_bolt":
        return [(BOLT[0], rail_y(r), BOLT[1]) for r in rails]
    if kind == "module_set":
        return [(0.0, rail_y(m) + PITCH / 2, MODULE_Z) for m in modules]
    if kind == "locate":
        return [(sx * HOLE_X, rail_y(m + i) + (HOLE_INSET if i == 0 else -HOLE_INSET), RAIL_TOP)
                for m in modules for i in (0, 1) for sx in (-1, 1)]
    return []


def levers(model, tool_length):
    path = MODELS.get(model, "models/%s.xml" % model)
    root = ET.parse(path).getroot()
    chain = []
    body = next(b for b in root.iter("body") if b.get("name") == "arm_base")
    while True:
        kids = [b for b in body if b.tag == "body"]
        if not kids:
            break
        body = kids[0]
        pos = [float(x) for x in (body.get("pos") or "0 0 0").split()]
        joint = body.find("joint")
        axis = [float(x) for x in (joint.get("axis") or "0 0 1").split()] if joint is not None else None
        chain.append((body.get("name"), pos, axis))
    # chain: link_1 .. link_6 (each with its joint), then the flange.
    norms = [math.sqrt(sum(c * c for c in p)) for _, p, _ in chain]
    out = []
    for j in range(len(chain)):
        if chain[j][2] is None:
            continue
        a = chain[j][2]
        an = math.sqrt(sum(c * c for c in a))
        a = [c / an for c in a]
        if j + 1 < len(chain):
            p = chain[j + 1][1]
            along = sum(x * y for x, y in zip(p, a))
            perp = math.sqrt(max(0.0, sum(c * c for c in p) - along * along))
            rest = sum(norms[j + 2:])
        else:
            perp, rest = 0.0, 0.0
        last_joint = all(c[2] is None for c in chain[j + 1:])
        out.append(0.0 if last_joint else perp + rest + tool_length)
    return out


def speeds(model):
    text = open("arm/arm_catalog.h").read()
    at = text.index('"%s"' % model)
    m = re.search(r"joint_speed_deg_s = \{([^}]*)\}", text[at:])
    return [float(x) for x in m.group(1).split(",")]


def main(argv):
    if len(argv) < 4:
        print(__doc__)
        return 2
    params_path, layout_path, plan_path = argv[1:4]
    params = json.load(open(params_path))
    layout = json.load(open(layout_path))
    plan = json.load(open(plan_path))
    lname = layout["name"]
    kinds = {k: v["station"] for k, v in params["kinds"].items()}
    approaches = {a["kind"]: a for a in layout["approaches"]}
    tube = layout["tube"]

    # Arms by group: the group whose kinds the arm's work rows name.
    arm_kinds = {}
    for w in layout["work"]:
        arm_kinds.setdefault(w["arm"], set()).add(w["kind"])
    groups = {}
    for arm in layout["arms"]:
        gs = {kinds[k] for k in arm_kinds.get(arm["name"], ()) if k in kinds}
        if len(gs) != 1:
            raise SystemExit("arm %s: groups %s" % (arm["name"], gs))
        groups.setdefault(gs.pop(), []).append(arm)

    def world(p, offset):
        return (tube["axis_x"] + p[0], tube["plain_end_y"] + offset + p[1], tube["axis_z"] + p[2])

    def legs(kind):
        a = approaches.get(kind, {})
        return a.get("approach_m", 0.0), a.get("retreat_m", 0.0)

    def leg_end(kind, p, which):
        """The far end of a leg (approach start or retreat end), or None."""
        a = approaches.get(kind)
        if a is None:
            return p
        frame, d, m = a[which + "_frame"], a[which + "_dir"], a[which + "_m"]
        if frame == "tool":
            if kind not in TOOL_Z or abs(d[0]) + abs(d[1]) > 0:
                return None
            d = [c * d[2] for c in TOOL_Z[kind]]
        return tuple(pc + m * dc for pc, dc in zip(p, d))

    def gap(ka, pa, kb, pb):
        """Least distance from the end of a's retreat to the start of b's approach."""
        ea, sb_ = leg_end(ka, pa, "retreat"), leg_end(kb, pb, "approach")
        if ea is None or sb_ is None:
            return math.dist(pa, pb) - legs(ka)[1] - legs(kb)[0]
        return math.dist(ea, sb_)

    staging = layout["staging"]
    transfers = [e["t1"] - e["t0"] for e in plan["events"] if e["kind"] == "transfer"]
    stages = []
    motion = {}
    least_bb = {g: math.inf for g in groups}
    least_sb = {g: math.inf for g in groups}
    lever_of = {}
    for g, arms in groups.items():
        for arm in arms:
            tool = next(t for t in arm["tools"] if t["name"] == arm["first_tool"])
            lever_of[arm["name"]] = levers(arm["model"], tool["length"])

    stocks = []
    for s in layout.get("stocks", []):
        if s["part"] == "rail":
            stocks.append(("rail_take", tuple(s["pick_pos"])))
    for p in layout.get("pallets", []):
        yaw = math.radians(p["yaw_deg"])
        for j in range(p["modules"]):
            ly = (j - (p["modules"] - 1) / 2.0) * p["pitch"]
            x = p["pos"][0] - ly * math.sin(yaw)
            y = p["pos"][1] + ly * math.cos(yaw)
            z = p["base_height"] + MODULE_WIDTH / 2
            # The glass face toward the cell (-X of the module's place).
            stocks.append(("module_take", (x - MODULE_THICK / 2, y, z)))

    for st in staging["stages"]:
        off = st["tube_offset_m"]
        rails, modules = rng(st["rails"]), rng(st["modules"])
        # The modules whose holes are worked here (staging.stages[].holes, run 131).
        holes = rng(st["holes"]) if "holes" in st else modules
        reach = {}
        for g, arms in groups.items():
            pts = []
            for k in ("rail_set", "strap_bolt", "module_set", "locate"):
                if kinds.get(k) == g:
                    pts += [(k, world(p, off))
                            for p in bay_points(k, rails, holes if k == "locate" else modules)]
            n, why = 0, []
            for arm in arms:
                b, tr = arm["base_pos"], arm.get("track")
                lo, hi = (tr["lo"], tr["hi"]) if tr else (0.0, 0.0)
                d = tr["direction"] if tr else [0, 1, 0]
                r1 = lever_of[arm["name"]][0]
                best = math.inf
                for _, q in pts:
                    # Least horizontal distance from the base's line to q.
                    t = max(lo, min(hi, (q[0] - b[0]) * d[0] + (q[1] - b[1]) * d[1]))
                    bx, by = b[0] + d[0] * t, b[1] + d[1] * t
                    best = min(best, math.hypot(q[0] - bx, q[1] - by))
                if best <= r1:
                    n += 1
                why.append("%s %.3f m of %.3f" % (arm["name"], best, r1))
            reach[g] = {"value": n, "basis": "layout_terms.py: least horizontal distance from the "
                        "base's line to a point of the stage against the lever of joint 1: "
                        + "; ".join(why)}
            # Distances between visits of this stage.
            for i, (k1, p1) in enumerate(pts):
                for k2, p2 in pts[i + 1:]:
                    if p1 == p2:
                        continue
                    least_bb[g] = min(least_bb[g], gap(k1, p1, k2, p2), gap(k2, p2, k1, p1))
            for kt, sp in stocks:
                if kinds.get(kt) != g:
                    continue
                for k, p in pts:
                    least_sb[g] = min(least_sb[g], gap(kt, sp, k, p), gap(k, p, kt, sp))
        stage = {"name": st["name"],
                 "rails": {"value": rails, "basis": "layout: staging.stages[%s].rails" % st["name"]},
                 "modules": {"value": modules, "basis": "layout: staging.stages[%s].modules" % st["name"]}}
        if "holes" in st:
            stage["holes"] = {"value": holes, "basis": "layout: staging.stages[%s].holes" % st["name"]}
        stage["reach"] = reach
        stages.append(stage)

    for g, arms in groups.items():
        best = None
        for arm in arms:
            lv, sp = lever_of[arm["name"]], speeds(arm["model"])
            v = sum(math.radians(s) * r for s, r in zip(sp, lv))
            if best is None or v > best[0]:
                best = (v, arm, lv, sp)
        v, arm, lv, sp = best
        tr = arm.get("track")
        tracks = [a["track"] for a in arms if a.get("track")]
        ts = max((t["speed"] for t in tracks), default=0.0)
        ta = max((t["accel"] for t in tracks), default=0.0)
        bb = max(0.0, least_bb[g]) if least_bb[g] < math.inf else 0.0
        sb = max(0.0, least_sb[g]) if least_sb[g] < math.inf else 0.0
        motion[g] = {
            "tool_speed_m_s": {"value": round(v, 4), "basis": "layout_terms.py: %s (%s), the sum of "
                               "datasheet joint speed x lever, levers %s m (models), speeds %s deg/s "
                               "(arm/arm_catalog.h)" % (arm["name"], arm["model"],
                                                        [round(x, 4) for x in lv], sp)},
            "to_full_speed_s": {"value": plan["figures"].get("to_full_speed_s", 0.3),
                                "basis": "plan.figures.to_full_speed_s (layout/layout_plan_data.h): a joint's "
                                "acceleration limit is its speed / this (layout/layout_motion.cc MotionOf)"},
            "track_speed_m_s": {"value": ts, "basis": "layout: the group's tracks' largest speed"},
            "track_accel_m_s2": {"value": ta if ts > 0 else 1.0,
                                 "basis": "layout: the group's tracks' largest accel"},
            "bay_bay_m": {"value": round(bb, 4), "basis": "layout_terms.py: least distance from the end "
                          "of one visit's retreat to the start of the next's approach over two "
                          "distinct points of the group in one stage"},
            "stock_bay_m": {"value": round(sb, 4), "basis": "layout_terms.py: least distance between "
                            "the legs' ends of a stock point (rail rack, pallet places) and a bay point"
                            if sb > 0 else "layout_terms.py: the group takes nothing"},
        }

    # leg_time_optimal (task 268): a group with one arm that sets it has its
    # legs floored bang-bang within the legs' caps (bound.h LegToppS, task 273).
    topp = {}
    for g, arms in groups.items():
        on = [(a["name"], a["leg_time_optimal"]) for a in arms if a.get("leg_time_optimal", 0) > 0]
        if on:
            topp[g] = {"value": max(v for _, v in on),
                       "basis": "layout: leg_time_optimal of " + ", ".join(
                           "arms[%s] %s" % (n, v) for n, v in on) + "; its legs may be timed by "
                       "TOPP within approach_legs and retreat_legs, floored bang-bang (task 273)"}

    out = {"staging": {"transfer_s": {"value": round(min(transfers), 6),
                                      "basis": "plan: the least of the %d transfer events (%s)" %
                                      (len(transfers), lname)},
                       "stages": stages},
           "motion": motion}
    if topp:
        out["leg_time_optimal"] = topp
    if len(argv) > 4 and argv[4] == "--write":
        params["staging"] = out["staging"]
        for g, m in motion.items():
            params["stations"][g]["motion"] = m
        # order.pin_chain (task 277, layout/pin_chain.h): the bound's bay.pin_chain.
        params["bay"].pop("pin_chain", None)
        chain = layout.get("order", {}).get("pin_chain", "serial")
        if chain != "serial":
            params["bay"]["pin_chain"] = {"value": chain, "basis": "layout: order.pin_chain"}
        for g in groups:
            params["stations"][g].pop("leg_time_optimal", None)
            if g in topp:
                params["stations"][g]["leg_time_optimal"] = topp[g]
        with open(params_path, "w") as f:
            json.dump(params, f, indent=2)
            f.write("\n")
    else:
        print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
